"""Inspect the aftermath of the chop, then keep chopping until a log drops."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
s = a.state()
print(f"player ({s['wx']:.1f},{s['wz']:.1f}) hands={s['hands']} state={s['state']}")
for name in ("Log", "TreeStump", "TreePine"):
    print(f"{name}: {a.count(name)}")
near_logs = a.near("Log", 12)
print("logs within 12:", [(l["uid"], round(l["dist"], 1)) for l in near_logs])

trees = a.near("TreePine", 60)
if trees:
    t = trees[0]
    print(f"nearest tree uid={t['uid']} d={t['dist']:.1f}")
    for i in range(4):
        sx, sy = a.screen(t["wx"], t["wz"])
        print(f"  chop {i + 1}: click ({sx:.0f},{sy:.0f})")
        a.click_at(sx, sy)
        for _ in range(10):
            time.sleep(0.7)
            if a.state()["state"] == "None":
                break
        st = a.state()
        print(f"    state={st['state']} hands={st['hands']} logs_near12={len(a.near('Log', 12))} stumps={a.count('TreeStump')}")
print("final hands:", a.state()["hands"])
a.save("shots/94_chop2.jpg")
a.close()
