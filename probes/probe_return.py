"""Return to the forest clearing, chop a log, then arm the workbench blueprint."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
s = a.state()
print(f"start ({s['wx']:.1f},{s['wz']:.1f}) hands={s['hands']}")
if s["hands"]:
    a.drop_at()
    time.sleep(1.2)

t0 = time.time()
ok = a.walk(742, -340, tol=12, max_steps=140)
s = a.state()
print(f"walk ok={ok} -> ({s['wx']:.1f},{s['wz']:.1f}) in {time.time() - t0:.0f}s")
print(f"trees within 60: {len(a.near('TreePine', 60))}  logs: {len(a.near('Log', 60))}  sticks: {len(a.near('Stick', 60))}")


def usable(cands, lo=4.0, hi=42.0):
    return [c for c in cands if lo < c["dist"] < hi and a.onscreen(*a.screen(c["wx"], c["wz"]), 10)]


r = a.pick_near("Rock", 500.0)
print("rock:", None if r is None else r["uid"], a.state()["hands"])
trees = usable(a.near("TreePine", 45))
if trees:
    t = trees[0]
    sx, sy = a.screen(t["wx"], t["wz"])
    print(f"chop tree {t['uid']} at ({sx:.0f},{sy:.0f})")
    a.click_at(sx, sy)
    for _ in range(18):
        time.sleep(0.8)
        if a.state()["state"] == "None":
            break
    print("after chop hands:", a.state()["hands"], "logs<12:", len(a.near("Log", 12)))
else:
    print("no visible tree")

if a.state()["hands"]:
    a.drop_at()
    time.sleep(1.2)
logs = usable(a.near("Log", 60))
print("logs:", [(l["uid"], round(l["dist"], 1)) for l in logs[:3]])
if logs:
    t = logs[0]
    for _ in range(4):
        sx, sy = a.screen(t["wx"], t["wz"])
        a.click_at(sx, sy)
        time.sleep(1.6)
        if a.state()["hands"]:
            break
print("hands:", a.state()["hands"])

a.key("tab")
time.sleep(1.2)
a.g.click(1056, 86)
time.sleep(1.0)
a.g.click(1641, 88)
time.sleep(0.4)
a.g.type("Crude Workbench")
time.sleep(1.2)
a.g.click(1469, 122)
time.sleep(1.2)
a.g.click(203, 355)
time.sleep(0.8)
a.key("tab")
time.sleep(1.2)
a.g.move(1010, 600)
time.sleep(0.9)
a.save("shots/106_ghost3.jpg")
a.close()
