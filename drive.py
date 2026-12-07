"""Shell driver for autonauts-screen: capture, click, key, type, drag.

Usage:
    python drive.py capture [out.jpg] [max_edge]
    python drive.py click X Y [button] [clicks]
    python drive.py move X Y
    python drive.py key SPEC [hold_ms]
    python drive.py type TEXT
    python drive.py drag X1 Y1 X2 Y2 [duration_ms]
    python drive.py scroll up|down [clicks] [X Y]
    python drive.py focus

Coordinates are pixels of the LAST captured picture (the saved JPEG), so
they can be read straight off the image.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from autonauts_mcp import config, screen

STATE = Path("shots/state.json")


def target():
    entries, problem = config.load_allowlist()
    window, problems = config.find_target(entries)
    if window is None:
        raise SystemExit(f"no window: {problem} {problems}")
    return window


def load_scale() -> float:
    if STATE.exists():
        return float(json.loads(STATE.read_text())["scale"])
    return 1.0


def save_scale(scale: float) -> None:
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps({"scale": scale}))


def focused(window) -> None:
    if not screen.ensure_focused(window):
        raise SystemExit("could not focus the game window")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    cmd = sys.argv[1].lower()
    window = target()

    if cmd == "capture":
        out = Path(sys.argv[2] if len(sys.argv) > 2 else "shots/shot.jpg")
        edge = int(sys.argv[3]) if len(sys.argv) > 3 else 1568
        frame = screen.capture(window)
        scale = min(1.0, edge / max(frame.width, frame.height))
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(screen.encode(frame, edge))
        save_scale(scale)
        print(f"saved {out} full={frame.width}x{frame.height} "
              f"scale={scale:.4f} mode={frame.mode}")
        return

    scale = load_scale()

    if cmd == "click":
        x, y = int(sys.argv[2]), int(sys.argv[3])
        button = sys.argv[4] if len(sys.argv) > 4 else "left"
        clicks = int(sys.argv[5]) if len(sys.argv) > 5 else 1
        focused(window)
        screen.click(window, round(x / scale), round(y / scale), button, clicks)
        print(f"click {button} x{clicks} at image {x},{y}")
    elif cmd == "move":
        x, y = int(sys.argv[2]), int(sys.argv[3])
        focused(window)
        screen.move(window, round(x / scale), round(y / scale))
        print(f"move to image {x},{y}")
    elif cmd == "key":
        spec = sys.argv[2]
        hold = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        focused(window)
        screen.press_key(spec, hold)
        print(f"key {spec} hold={hold}ms")
    elif cmd == "type":
        text = sys.argv[2]
        focused(window)
        screen.type_text(text)
        print(f"typed {len(text)} chars")
    elif cmd == "drag":
        x1, y1, x2, y2 = (int(value) for value in sys.argv[2:6])
        duration = int(sys.argv[6]) if len(sys.argv) > 6 else 400
        focused(window)
        screen.drag(window, round(x1 / scale), round(y1 / scale),
                    round(x2 / scale), round(y2 / scale), "left", duration)
        print(f"drag image {x1},{y1} -> {x2},{y2}")
    elif cmd == "scroll":
        direction = sys.argv[2]
        clicks = int(sys.argv[3]) if len(sys.argv) > 3 else 3
        amount = -clicks if direction == "down" else clicks
        focused(window)
        if len(sys.argv) > 5:
            screen.scroll(window, amount, round(int(sys.argv[4]) / scale),
                          round(int(sys.argv[5]) / scale))
        else:
            screen.scroll(window, amount)
        print(f"scroll {direction} x{clicks}")
    elif cmd == "focus":
        focused(window)
        print("focused")
    else:
        raise SystemExit(f"unknown command {cmd}")

    time.sleep(0.15)


if __name__ == "__main__":
    main()
