"""Window capture (occluded windows included) and game input orchestration."""

from __future__ import annotations

import ctypes
import time
from ctypes import wintypes
from io import BytesIO

from PIL import Image

from . import keys as keymap
from . import win32 as w

_cached_frame: "Frame | None" = None


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [
        ("bmiHeader", BITMAPINFOHEADER),
        ("bmiColors", wintypes.DWORD * 3),
    ]


class Frame:
    """One picture of the game window plus the mapping back to the screen."""

    __slots__ = ("hwnd", "title", "image", "left", "top", "width", "height",
                 "mode", "captured_at")

    def __init__(self, hwnd, title, image, left, top, mode):
        self.hwnd = hwnd
        self.title = title
        self.image = image
        self.left = left
        self.top = top
        self.width, self.height = image.size
        self.mode = mode
        self.captured_at = time.monotonic()

    @property
    def age(self) -> float:
        return time.monotonic() - self.captured_at

    def to_dict(self) -> dict:
        return {
            "hwnd": self.hwnd,
            "title": self.title,
            "width": self.width,
            "height": self.height,
            "origin": [self.left, self.top],
            "mode": self.mode,
            "age_seconds": round(self.age, 2),
            "stale": self.age > 60.0,
        }


def _looks_blank(image: Image.Image) -> bool:
    low, high = image.convert("L").resize((64, 64)).getextrema()
    return high < 8 or (high - low) < 3


def _grab(hwnd, left: int, top: int, width: int, height: int,
          use_print: bool) -> Image.Image:
    window_dc = w.user32.GetWindowDC(hwnd)
    if not window_dc:
        raise OSError("GetWindowDC failed")
    mem_dc = w.gdi32.CreateCompatibleDC(window_dc)
    bitmap = w.gdi32.CreateCompatibleBitmap(window_dc, width, height)
    if not mem_dc or not bitmap:
        raise OSError("could not create a capture surface")
    previous = w.gdi32.SelectObject(mem_dc, bitmap)
    try:
        if use_print:
            ok = w.user32.PrintWindow(hwnd, mem_dc, w.PW_RENDERFULLCONTENT)
        else:
            screen_dc = w.user32.GetDC(None)
            ok = w.gdi32.BitBlt(mem_dc, 0, 0, width, height, screen_dc,
                                left, top, w.SRCCOPY)
            w.user32.ReleaseDC(None, screen_dc)
        if not ok:
            raise OSError("window capture returned nothing")

        info = BITMAPINFO()
        header = info.bmiHeader
        header.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        header.biWidth = width
        header.biHeight = -height
        header.biPlanes = 1
        header.biBitCount = 32
        header.biCompression = 0  # BI_RGB
        buffer = ctypes.create_string_buffer(width * height * 4)
        got = w.gdi32.GetDIBits(mem_dc, bitmap, 0, height, buffer,
                                ctypes.byref(info), w.DIB_RGB_COLORS)
        if not got:
            raise OSError("GetDIBits failed")
        return Image.frombuffer("RGB", (width, height), buffer, "raw", "BGRX", 0, 1)
    finally:
        w.gdi32.SelectObject(mem_dc, previous)
        w.gdi32.DeleteObject(bitmap)
        w.gdi32.DeleteDC(mem_dc)
        w.user32.ReleaseDC(hwnd, window_dc)


def capture(window: w.WindowInfo) -> Frame:
    """Capture the window frame, cropping off the invisible resize border."""
    if window.minimized:
        w.user32.ShowWindow(window.hwnd, 9)  # SW_RESTORE
        time.sleep(0.2)

    left, top, right, bottom = w.window_rect(window.hwnd)
    width, height = right - left, bottom - top
    if width <= 0 or height <= 0:
        raise OSError("window has no size")

    image = _grab(window.hwnd, left, top, width, height, use_print=True)
    mode = "printwindow"
    if _looks_blank(image):
        fallback = _grab(window.hwnd, left, top, width, height, use_print=False)
        if not _looks_blank(fallback):
            image = fallback
            mode = "screen"

    frame_left, frame_top, frame_right, frame_bottom = w.frame_rect(window.hwnd)
    offset_x = max(0, frame_left - left)
    offset_y = max(0, frame_top - top)
    crop_width = min(width - offset_x, max(1, frame_right - frame_left))
    crop_height = min(height - offset_y, max(1, frame_bottom - frame_top))
    if (offset_x, offset_y, crop_width, crop_height) != (0, 0, width, height):
        image = image.crop((offset_x, offset_y, offset_x + crop_width,
                            offset_y + crop_height))

    global _cached_frame
    _cached_frame = Frame(window.hwnd, window.title, image,
                          left + offset_x, top + offset_y, mode)
    return _cached_frame


def last_frame(hwnd: int | None = None) -> Frame | None:
    if _cached_frame is None:
        return None
    if hwnd is not None and _cached_frame.hwnd != hwnd:
        return None
    return _cached_frame


def encode(frame: Frame, max_edge: int = 1568, quality: int = 80) -> bytes:
    image = frame.image.convert("RGB")
    longest = max(image.size)
    if longest > max_edge:
        scale = max_edge / longest
        size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
        image = image.resize(size, Image.LANCZOS)
    out = BytesIO()
    image.save(out, format="JPEG", quality=quality, optimize=True)
    return out.getvalue()


def _ensure_frame(window: w.WindowInfo) -> Frame:
    frame = last_frame(window.hwnd)
    if frame is None or frame.age > 120.0:
        frame = capture(window)
    else:
        left, top, right, bottom = w.frame_rect(window.hwnd)
        if (right - left, bottom - top) != (frame.width, frame.height):
            frame = capture(window)
    return frame


def _screen_point(window: w.WindowInfo, x: int, y: int) -> tuple[int, int]:
    frame = _ensure_frame(window)
    if not (0 <= x < frame.width and 0 <= y < frame.height):
        raise ValueError(
            f"({x}, {y}) is outside the {frame.width}x{frame.height} picture; "
            "take a fresh capture and use its pixel coordinates"
        )
    return frame.left + x, frame.top + y


def ensure_focused(window: w.WindowInfo) -> bool:
    if w.foreground_is(window.hwnd):
        return True
    return w.focus_window(window.hwnd)


def click(window, x: int, y: int, button: str = "left", clicks: int = 1) -> None:
    sx, sy = _screen_point(window, x, y)
    w.move_pointer(sx, sy)
    for index in range(clicks):
        if index:
            time.sleep(0.06)
        w.mouse_button(button, True, sx, sy)
        time.sleep(0.02)
        w.mouse_button(button, False)


def move(window, x: int, y: int) -> None:
    sx, sy = _screen_point(window, x, y)
    w.move_pointer(sx, sy)


def scroll(window, clicks: int, x: int | None = None, y: int | None = None) -> None:
    if x is not None and y is not None:
        sx, sy = _screen_point(window, x, y)
        w.wheel_at(clicks, sx, sy)
    else:
        w.wheel(clicks)


def drag(window, from_x: int, from_y: int, to_x: int, to_y: int,
         button: str = "left", duration_ms: int = 400) -> None:
    start = _screen_point(window, from_x, from_y)
    end = _screen_point(window, to_x, to_y)
    w.move_pointer(*start)
    time.sleep(0.03)
    w.mouse_button(button, True)
    steps = max(4, min(40, duration_ms // 16))
    for step in range(1, steps + 1):
        time.sleep(duration_ms / 1000.0 / steps)
        x = round(start[0] + (end[0] - start[0]) * step / steps)
        y = round(start[1] + (end[1] - start[1]) * step / steps)
        w.move_pointer(x, y)
    time.sleep(0.03)
    w.mouse_button(button, False)


def press_key(spec: str, hold_ms: int = 0) -> None:
    modifiers, vk = keymap.parse(spec)
    extended = keymap.is_extended(vk)
    for modifier in modifiers:
        w.key_down(modifier, keymap.is_extended(modifier))
    try:
        if hold_ms > 0:
            w.key_down(vk, extended)
            time.sleep(hold_ms / 1000.0)
            w.key_up(vk, extended)
        else:
            w.key_down(vk, extended)
            time.sleep(0.02)
            w.key_up(vk, extended)
    finally:
        for modifier in reversed(modifiers):
            w.key_up(modifier, keymap.is_extended(modifier))


def _flush(buffer: list[str]) -> None:
    if buffer:
        w.type_unicode("".join(buffer))
        buffer.clear()


def type_text(text: str) -> None:
    """Type text; newlines become Enter presses, tabs become Tab presses."""
    buffer: list[str] = []
    for char in text:
        if char in "\r\n":
            _flush(buffer)
            press_key("enter")
        elif char == "\t":
            _flush(buffer)
            press_key("tab")
        else:
            buffer.append(char)
    _flush(buffer)
