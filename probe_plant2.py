"""Carry seeds away from the pile, then click bare ground to plant."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
s = a.state()
print(f"hands={s['hands']} at ({s['wx']:.1f},{s['wz']:.1f})")

if len(s["hands"]) > 1:
    a.drop_at(x=960, y=640)
    time.sleep(1.2)
    s = a.state()
    print(f"after drop hands={s['hands']}")

if not s["hands"]:
    g = a.pick_near("TreeSeed", 500.0)
    print("reseed:", None if g is None else g["uid"])
    s = a.state()

a.walk(s["wx"] + 16, s["wz"] + 16)
s = a.state()
print(f"moved to ({s['wx']:.1f},{s['wz']:.1f}) hands={s['hands']}")

for i in range(3):
    st = a.state()
    if not st["hands"]:
        break
    sx, sy = a.screen(st["wx"] + 3, st["wz"] + 3)
    print(f"  plant {i + 1} click ({sx:.0f},{sy:.0f})")
    a.click_at(sx, sy)
    for j in range(14):
        time.sleep(0.6)
        cur = a.state()
        if j % 3 == 0:
            print(f"     t+{0.6 * (j + 1):.1f}s state={cur['state']} hands={cur['hands']}")
        if cur["state"] == "None" and j > 2:
            break
    print(f"   result state={a.state()['state']} hands={a.state()['hands']}")
a.save("shots/97_plant2.jpg")
a.close()
