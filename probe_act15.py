"""Grab a stick, then try to pick up a rock while holding it."""

import time

from bot.act import Actor

a = Actor()
print("start:", a.state()["hands"], a.state()["wx"], a.state()["wz"])

for name in ("Stick", "Rock"):
    cands = a.near(name, 45.0)
    print(f"{name}: {len(cands)} nearby; first 3:",
          [(round(c["dist"], 1), a.onscreen(c["sx"], c["sy"])) for c in cands[:3]])
    got = a.pick(name, 45.0, timeout=30)
    print(f"  picked -> {got['uid'] if got else None}  hands={a.state()['hands']} state={a.state()['state']}")

time.sleep(0.5)
print("final:", a.state())
a.save("shots/78_stick_rock.jpg")
a.close()
