"""Key-name parsing for the key and batch tools."""

from __future__ import annotations

_NAMED = {
    "backspace": 0x08,
    "tab": 0x09,
    "enter": 0x0D,
    "return": 0x0D,
    "shift": 0x10,
    "ctrl": 0x11,
    "control": 0x11,
    "alt": 0x12,
    "menu": 0x12,
    "pause": 0x13,
    "capslock": 0x14,
    "esc": 0x1B,
    "escape": 0x1B,
    "space": 0x20,
    "pageup": 0x21,
    "pgup": 0x21,
    "pagedown": 0x22,
    "pgdn": 0x22,
    "end": 0x23,
    "home": 0x24,
    "left": 0x25,
    "up": 0x26,
    "right": 0x27,
    "down": 0x28,
    "printscreen": 0x2C,
    "insert": 0x2D,
    "delete": 0x2E,
    "del": 0x2E,
    "win": 0x5B,
    "lwin": 0x5B,
    "rwin": 0x5C,
    "apps": 0x5D,
    "numlock": 0x90,
    "scrolllock": 0x91,
    "semicolon": 0xBA,
    "equal": 0xBB,
    "plus": 0xBB,
    "comma": 0xBC,
    "minus": 0xBD,
    "period": 0xBE,
    "dot": 0xBE,
    "slash": 0xBF,
    "grave": 0xC0,
    "backtick": 0xC0,
    "lbracket": 0xDB,
    "backslash": 0xDC,
    "rbracket": 0xDD,
    "quote": 0xDE,
}

for _index in range(1, 25):
    _NAMED[f"f{_index}"] = 0x6F + _index

_EXTENDED = {
    0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2C, 0x2D, 0x2E,
    0x5B, 0x5C, 0x5D, 0x6F, 0x90, 0xA3, 0xA5,
}


class KeyError(ValueError):
    """Raised when a key name is not recognised."""


def vk_for(name: str) -> int:
    token = name.strip().lower()
    if token in _NAMED:
        return _NAMED[token]
    if len(token) == 1:
        char = token.upper()
        if "A" <= char <= "Z" or "0" <= char <= "9":
            return ord(char)
        if token == " ":
            return 0x20
    raise KeyError(f"unknown key name: {name!r}")


def is_extended(vk: int) -> bool:
    return vk in _EXTENDED


def parse(spec: str) -> tuple[list[int], int]:
    """Parse "ctrl+shift+s" into ([modifier vks], base vk)."""
    parts = [part.strip() for part in spec.split("+") if part.strip()]
    if not parts:
        raise KeyError("empty key spec")
    modifiers: list[int] = []
    for part in parts[:-1]:
        vk = vk_for(part)
        if vk not in (0x10, 0x11, 0x12, 0x5B, 0x5C):
            raise KeyError(f"{part!r} is not a modifier (use shift, ctrl, alt or win)")
        modifiers.append(vk)
    return modifiers, vk_for(parts[-1])
