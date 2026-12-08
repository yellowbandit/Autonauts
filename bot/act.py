"""Actor: game actions driven by bridge sense data (no screenshots needed)."""

import math
import time

from bot.bridge import Bridge
from bot.io import FRAME_H, FRAME_W, Game


class Actor:
    def __init__(self):
        self.g = Game()
        self.b = Bridge()
        self.g.focus()

    def close(self):
        try:
            self.b.close()
        except Exception:
            pass

    # ---------------- sense ----------------

    def state(self):
        d = {"hands": [], "bag": [], "state": "?", "energy": 0.0}
        for ln in self.b.lines("State"):
            p = ln.split("|")
            t = p[0]
            if t == "P":
                d["wx"], d["wz"], d["sx"], d["sy"] = (float(p[1]), float(p[2]),
                                                      float(p[3]), float(p[4]))
            elif t == "E":
                d["energy"] = float(p[1])
            elif t == "S":
                d["state"] = p[1]
            elif t == "C":
                d["hands_used"], d["hands_cap"] = int(p[1]), int(p[2])
                d["hands"] = [x for x in "+".join(p[3:]).split("+") if x]
            elif t == "I":
                d["bag_cap"] = int(p[1])
                d["bag"] = [x for x in p[2:] if x]
        return d

    def near(self, name, radius=30.0):
        rows = []
        for ln in self.b.lines("NearP", ("i64", self.b._cstr(name)), float(radius)):
            p = ln.split("|")
            if p[0] in ("N", "P") or len(p) < 5:
                continue
            wx, wz = p[2].split(",")
            sx, sy = p[3].split(",")
            rows.append({"type": p[0], "uid": int(p[1]), "wx": float(wx), "wz": float(wz),
                         "sx": float(sx), "sy": float(sy), "dist": float(p[4])})
        rows.sort(key=lambda o: o["dist"])
        return rows

    def count(self, name):
        out = self.b.lines("CountP", ("i64", self.b._cstr(name)))[0]
        return int(out) if out.isdigit() else 0

    def screen(self, wx, wz):
        p = self.b.lines("Project", float(wx), float(wz))[0].split("|")
        return float(p[0]), float(p[1])

    @staticmethod
    def onscreen(x, y, pad=6):
        return pad <= x < FRAME_W - pad and pad <= y < FRAME_H - pad

    def idle(self, timeout=20.0, settle=0.2):
        end = time.time() + timeout
        time.sleep(settle)
        while time.time() < end:
            if self.state()["state"] == "None":
                return True
            time.sleep(0.1)
        return False

    # ---------------- act ----------------

    def click_at(self, x, y, button="left"):
        if not self.onscreen(x, y):
            return False
        self.g.focus()
        self.g.click(x, y, button=button)
        return True

    def drop_at(self, x=960, y=700):
        self.click_at(x, y, button="right")

    def walk_to(self, wx, wz, tol=4.0, tries=40):
        for _ in range(tries):
            st = self.state()
            dx, dz = wx - st["wx"], wz - st["wz"]
            d = math.hypot(dx, dz)
            if d <= tol:
                return True
            step = min(max(d - 2.0, 0.0), 9.0)
            tx, tz = wx - dx / d * step, wz - dz / d * step
            sx, sy = self.screen(tx, tz)
            if not self.onscreen(sx, sy, 40):
                # aim at the edge of the screen in that direction
                sx = min(max(sx, 60), FRAME_W - 60)
                sy = min(max(sy, 60), FRAME_H - 200)
            self.click_at(sx, sy)
            time.sleep(0.45)
            if self.idle(timeout=6, settle=0):
                pass
        return False

    def center(self, tol=140, limit=30):
        """Pan the camera until the player is near the middle of the screen."""
        if not hasattr(self, "_kx"):
            a = self.state()
            self.g.key("a", 180)
            time.sleep(0.3)
            b = self.state()
            self._kx = b["sx"] - a["sx"]
            self.g.key("w", 180)
            time.sleep(0.3)
            c = self.state()
            self._ky = c["sy"] - b["sy"]
        for _ in range(limit):
            st = self.state()
            dx, dy = 960 - st["sx"], 540 - st["sy"]
            if abs(dx) < tol and abs(dy) < tol:
                return True
            if abs(dx) >= tol:
                key = "a" if (dx > 0) == (self._kx > 0) else "d"
                self.g.key(key, 120)
            elif abs(dy) >= tol:
                key = "w" if (dy > 0) == (self._ky > 0) else "s"
                self.g.key(key, 120)
            time.sleep(0.18)
        return False

    def pick(self, name, radius=28.0, timeout=25.0):
        """Click the nearest visible instance and confirm via the carry slots.

        Carried objects are still live instances sitting at the player's feet,
        so they show up in near(); anything within 2 units is skipped.
        """
        ground = [o for o in self.near(name, radius) if o["dist"] > 2.0]
        if not ground:
            return None
        vis = [o for o in ground if self.onscreen(o["sx"], o["sy"])]
        if not vis:
            self.center()
            vis = [o for o in self.near(name, radius)
                   if o["dist"] > 2.0 and self.onscreen(o["sx"], o["sy"])]
            if not vis:
                return None
        t = vis[0]
        before = len(self.state()["hands"])
        if not self.click_at(t["sx"], t["sy"]):
            return None
        end = time.time() + timeout
        while time.time() < end:
            st = self.state()
            if len(st["hands"]) > before:
                self.idle(timeout=5)
                return t
            time.sleep(0.1)
        return None

    def use(self, obj, timeout=25.0):
        """Click a known object (dict from near()) and wait until the player is idle."""
        sx, sy = obj["sx"], obj["sy"]
        if not self.onscreen(sx, sy):
            sx, sy = self.screen(obj["wx"], obj["wz"])
        self.click_at(sx, sy)
        time.sleep(0.3)
        self.idle(timeout=timeout)

    def key(self, spec, hold_ms=0):
        self.g.focus()
        self.g.key(spec, hold_ms)

    def save(self, path):
        return self.g.save(path)

    def is_paused(self):
        """The pause screen paints a cyan banner across the top-left."""
        rgb = self.g.grab()
        band = rgb[25:55, 25:400].reshape(-1, 3).mean(axis=0)
        return bool(band[2] > 150 and band[1] > 120 and band[0] < 90)

    def resume(self, tries=4):
        """Escape out of any open menu until the world view is back."""
        for _ in range(tries):
            if not self.is_paused():
                return True
            self.key("escape")
            time.sleep(1.2)
        return not self.is_paused()

    def walk(self, wx, wz, tol=2.5, max_steps=90, hop=6.0):
        """Click short hops toward a world point, re-reading position each step."""
        last = None
        for i in range(max_steps):
            st = self.state()
            dx, dz = wx - st["wx"], wz - st["wz"]
            d = math.hypot(dx, dz)
            if d <= tol:
                return True
            pos = (st["wx"], st["wz"])
            if pos == last and i > 1:
                return d <= tol + 3.0
            last = pos
            stepd = min(hop, d)
            sx, sy = self.screen(st["wx"] + dx / d * stepd, st["wz"] + dz / d * stepd)
            if not self.onscreen(sx, sy, 30):
                sx = min(max(sx, 80), FRAME_W - 80)
                sy = min(max(sy, 80), FRAME_H - 240)
            if not self.click_at(sx, sy):
                return False
            time.sleep(0.55)
        st = self.state()
        return math.hypot(wx - st["wx"], wz - st["wz"]) <= tol + 3.0

    def pick_near(self, name, radius=600.0, timeout=12.0):
        """Walk to a nearby instance of name, click it, confirm a carry."""
        before = len(self.state()["hands"])
        cands = [c for c in self.near(name, radius) if c["dist"] > 2.5][:4]
        if not cands:
            return None
        for t in cands:
            st = self.state()
            d = math.hypot(t["wx"] - st["wx"], t["wz"] - st["wz"])
            sx, sy = self.screen(t["wx"], t["wz"])
            if d > 14 or not self.onscreen(sx, sy, 10):
                self.walk(t["wx"], t["wz"], tol=6.0)
                continue
            self.click_at(sx, sy)
            end = time.time() + timeout
            while time.time() < end:
                if len(self.state()["hands"]) > before:
                    self.idle(timeout=6)
                    return t
                time.sleep(0.1)
            time.sleep(0.5)
        return None

    def gather(self, want, radius=600.0, rounds=10):
        """Fill hands until the dict {type: count} is satisfied."""
        for _ in range(rounds):
            st = self.state()
            have = {}
            for h in st["hands"]:
                have[h] = have.get(h, 0) + 1
            need = {k: v - have.get(k, 0) for k, v in want.items() if have.get(k, 0) < v}
            if not need:
                return True, have
            if len(st["hands"]) >= st["hands_cap"]:
                return False, have
            target = max(need, key=lambda k: need[k])
            got = self.pick_near(target, radius)
            if got is None:
                return False, have
        return False, have
