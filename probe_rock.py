"""Walk toward the nearest rock in short hops, then try the stick+rock craft."""

import math
import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")

rocks = a.near("Rock", 800)
if not rocks:
    print("no rocks at all")
    a.close()
    raise SystemExit
t = rocks[0]
print(f"target Rock uid={t['uid']} d={t['dist']:.1f} wx={t['wx']:.1f} wz={t['wz']:.1f}")


def dist(px, pz, tx, tz):
    return math.hypot(tx - px, tz - pz)


for step in range(40):
    s = a.state()
    d = dist(s["wx"], s["wz"], t["wx"], t["wz"])
    if step % 5 == 0 or d < 4:
        print(f"  step {step:2d} d={d:6.1f} wx={s['wx']:8.1f} wz={s['wz']:8.1f} sx={s['sx']:7.1f}")
    if d < 3.0:
        break
    ux = (t["wx"] - s["wx"]) / d
    uz = (t["wz"] - s["wz"]) / d
    hop = min(6.0, d)
    px, pz = s["wx"] + ux * hop, s["wz"] + uz * hop
    sx, sy = a.screen(px, pz)
    if not a.onscreen(sx, sy, pad=50):
        print(f"  hop off-screen at {sx:.0f},{sy:.0f}")
        break
    a.click_at(sx, sy)
    time.sleep(0.9)

s = a.state()
print(f"arrived wx={s['wx']:.1f} wz={s['wz']:.1f} sx={s['sx']:.1f} sy={s['sy']:.1f} hands={s['hands']}")

near = a.near("Rock", 8)
print(f"rocks within 8: {[(r['uid'], round(r['dist'], 1)) for r in near]}")
if near:
    r = near[0]
    sx, sy = a.screen(r["wx"], r["wz"])
    print(f"clicking rock at {sx:.0f},{sy:.0f} (on={a.onscreen(sx, sy)})")
    a.click_at(sx, sy)
    for i in range(15):
        time.sleep(1.0)
        if a.state()["state"] == "None" and i >= 2:
            break
    print("hands after:", a.state()["hands"])
a.save("shots/86_rock.jpg")
a.close()
