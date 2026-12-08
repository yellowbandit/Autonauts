"""Plant 3 tree seeds: pick a seed, click open ground, repeat."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
if a.state()["hands"]:
    a.drop_at()
    time.sleep(1.2)
print("hands:", a.state()["hands"])
print("TreeSeed count:", a.count("TreeSeed"))

planted = 0
for i in range(8):
    st = a.state()
    if not st["hands"]:
        s = a.pick_near("TreeSeed", 500.0)
        print(f"  seed pickup -> {None if s is None else s['uid']} hands={a.state()['hands']}")
        if s is None:
            break
    st = a.state()
    if not st["hands"]:
        break
    sx, sy = a.screen(st["wx"] + 4, st["wz"] + 4)
    print(f"  plant at ({sx:.0f},{sy:.0f})")
    a.click_at(sx, sy)
    for _ in range(12):
        time.sleep(0.7)
        if a.state()["state"] == "None":
            break
    planted += 1
    print(f"   -> state={a.state()['state']} hands={a.state()['hands']}")
    if planted >= 4:
        break
print("planted attempts:", planted)
a.save("shots/96_plant.jpg")
a.close()
