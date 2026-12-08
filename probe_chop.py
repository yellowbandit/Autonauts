"""Pick up a Rock with empty hands, then click a tree to chop it."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
if a.state()["hands"]:
    a.drop_at()
    time.sleep(1.5)
print("hands:", a.state()["hands"])

r = a.pick_near("Rock", 700.0)
print("rock pickup ->", None if r is None else f"uid={r['uid']} d={r['dist']:.1f}")
print("hands:", a.state()["hands"])

trees = [t for t in a.near("TreePine", 400) if a.onscreen(*a.screen(t["wx"], t["wz"]), 10)]
print(f"visible trees: {len(trees)}")
if not trees:
    trees = a.near("TreePine", 400)[:1]
t = trees[0]
sx, sy = a.screen(t["wx"], t["wz"])
print(f"chopping TreePine uid={t['uid']} d={t['dist']:.1f} screen=({sx:.0f},{sy:.0f})")
a.click_at(sx, sy)
for i in range(25):
    time.sleep(1.0)
    st = a.state()
    if i % 3 == 0:
        print(f"  t+{i + 1:2d}s state={st['state']:12s} hands={st['hands']}")
    if "Log" in st["hands"]:
        break
print("final hands:", a.state()["hands"])
a.save("shots/93_chop.jpg")
a.close()
