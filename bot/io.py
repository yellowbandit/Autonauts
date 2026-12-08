"""Fast, long-lived I/O for the Autonauts bot.

`drive.py` restarts Python for every action, which is fine for poking at the
game by hand but hopeless for a bot that needs a perceive -> act cycle every
few hundred milliseconds. This module keeps one handle on the window for the
whole run.

All coordinates are FULL FRAME pixels (1920x1080). Perception works on the
full resolution frame so nothing has to be scaled back and forth.
"""

from __future__ import annotations

import time

import numpy as np
from PIL import Image

from autonauts_mcp import config, screen

FRAME_W, FRAME_H = 1920, 1080


def find_window():
    entries, problem = config.load_allowlist()
    window, problems = config.find_target(entries)
    if window is None:
        raise RuntimeError(f"no Autonauts window: {problem} {problems}")
    return window


class Game:
    """A persistent handle on the game window."""

    def __init__(self):
        self.window = find_window()
        self.width = FRAME_W
        self.height = FRAME_H
        self.captures = 0
        self.actions = 0
        self.t0 = time.monotonic()
        self._last_grab = 0.0
        self._cache = None

    # ------------------------------------------------------------------ look

    def grab(self, force: bool = True) -> np.ndarray:
        """Current frame as an RGB uint8 array, shape (H, W, 3)."""
        if not force and self._cache is not None and time.monotonic() - self._last_grab < 0.05:
            return self._cache
        frame = screen.capture(self.window)
        self.captures += 1
        self.width, self.height = frame.width, frame.height
        rgb = np.asarray(frame.image.convert("RGB"))
        self._cache = rgb
        self._last_grab = time.monotonic()
        return rgb

    def save(self, path, rgb: np.ndarray | None = None, max_edge: int = 1568) -> str:
        rgb = self.grab(force=False) if rgb is None else rgb
        im = Image.fromarray(rgb)
        if max_edge and max(im.size) > max_edge:
            k = max_edge / max(im.size)
            im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        path = str(path)
        im.save(path)
        return path

    # ------------------------------------------------------------------ act

    def focus(self) -> bool:
        return screen.ensure_focused(self.window)

    def click(self, x: float, y: float, button: str = "left", clicks: int = 1) -> None:
        screen.click(self.window, int(round(x)), int(round(y)), button=button, clicks=clicks)
        self.actions += 1

    def move(self, x: float, y: float) -> None:
        screen.move(self.window, int(round(x)), int(round(y)))
        self.actions += 1

    def key(self, spec: str, hold_ms: int = 0) -> None:
        screen.press_key(spec, hold_ms=hold_ms)
        self.actions += 1

    def type(self, text: str) -> None:
        screen.type_text(text)
        self.actions += 1

    def scroll(self, clicks: int, x=None, y=None) -> None:
        screen.scroll(self.window, clicks, x=x, y=y)
        self.actions += 1

    def wait(self, seconds: float) -> None:
        time.sleep(seconds)

    # ------------------------------------------------------------------ info

    def stats(self) -> dict:
        return {
            "captures": self.captures,
            "actions": self.actions,
            "seconds": round(time.monotonic() - self.t0, 1),
        }
