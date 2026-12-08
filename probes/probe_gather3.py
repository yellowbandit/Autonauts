"""Get 1 Log + 1 Stick in hand, then arm the workbench blueprint and capture."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")


def usable(cands, lo=4.0, hi=40.0):
    return [c for c in cands if lo < c["dist"] < hi and a.onscreen(*a.screen(c["wx"], c["wz"]), 10)]


if a.state()["hands"]:
    a.drop_at()
    time.sleep(1.2)
print("hands:", a.state()["hands"])

# 1. chop with a rock
if not usable(a.near("TreePine", 40)):
    print("no visible tree")
else:
    r = a.pick_near("Rock", 600.0)
    print("rock:", None if r is None else r["uid"], a.state()["hands"])
    trees = usable(a.near("TreePine", 40))
    t = trees[0]
    sx, sy = a.screen(t["wx"], t["wz"])
    a.click_at(sx, sy)
    for _ in range(16):
        time.sleep(0.8)
        if a.state()["state"] == "None":
            break
    print("after chop:", a.state()["hands"], "logs near 12:", len(a.near("Log", 12)))

# 2. pick the log with empty hands
if a.state()["hands"]:
    a.drop_at()
    time.sleep(1.2)
logs = usable(a.near("Log", 60))
print("usable logs:", [(l["uid"], round(l["dist"], 1)) for l in logs[:3]])
if logs:
    t = logs[0]
    for _ in range(4):
        sx, sy = a.screen(t["wx"], t["wz"])
        a.click_at(sx, sy)
        time.sleep(1.6)
        if a.state()["hands"]:
            break
print("hands after log:", a.state()["hands"])

# 3. add a stick
if len(a.state()["hands"]) < 2:
    st = a.pick_near("Stick", 400.0)
print("hands:", a.state()["hands"], "slots")

# 4. arm blueprint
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
a.save("shots/105_ghost2.jpg")
a.close()
