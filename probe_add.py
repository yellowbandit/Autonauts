"""Right-click the workbench blueprint while holding a log (RMB = drop/add)."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
s = a.state()
print(f"player ({s['wx']:.1f},{s['wz']:.1f}) hands={s['hands']}")
if not s["hands"]:
    print("nothing in hand")
for gx, gy in ((1017, 585), (1017, 560)):
    a.click_at(gx, gy, button="right")
    time.sleep(2.0)
    st = a.state()
    print(f"rclick ({gx},{gy}) -> state={st['state']} hands={st['hands']}")
a.save("shots/112_add.jpg")
a.close()
