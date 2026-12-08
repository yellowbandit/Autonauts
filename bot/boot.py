"""Bring the game from cold start to a loaded world, verified through the bridge.

Verification is by world size: the menu's demo scene has ~32 plots, a real
Settlement world has 300+. Menu/splash state is otherwise indistinguishable.
"""

import subprocess
import sys
import time

from bot.bridge import Bridge
from bot.io import Game

EXE = r"D:\SteamLibrary\steamapps\common\Autonauts\Autonauts.exe"
SPLASH = (955, 845)
CONTINUE = (958, 983)


def wait_window(timeout=90):
    end = time.time() + timeout
    while time.time() < end:
        try:
            return Game()
        except Exception:
            time.sleep(1.0)
    raise SystemExit("game window never appeared")


def plots():
    try:
        b = Bridge()
    except Exception:
        return -1
    try:
        return int(b.lines("CountP", ("i64", b._cstr("Plot")))[0])
    except Exception:
        return -1
    finally:
        b.close()


def boot(reuse=False, tries=3):
    if not reuse:
        subprocess.Popen([EXE])
    g = wait_window()
    for attempt in range(tries):
        if plots() > 300:
            print("world ready")
            return g
        g.focus()
        g.click(*SPLASH)
        time.sleep(4)
        g.click(*CONTINUE)
        for _ in range(12):
            time.sleep(2)
            if plots() > 300:
                print(f"world ready (attempt {attempt + 1})")
                return g
    raise SystemExit("world did not load")


if __name__ == "__main__":
    boot(reuse="--reuse" in sys.argv)
