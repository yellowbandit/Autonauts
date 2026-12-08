"""Click the workbench ghost while holding a log."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
s = a.state()
print(f"player ({s['wx']:.1f},{s['wz']:.1f}) hands={s['hands']}")
for gx, gy in ((1017, 585), (1017, 560), (1017, 610)):
    a.click_at(gx, gy)
    time.sleep(2.0)
    st = a.state()
    print(f"click ({gx},{gy}) -> state={st['state']} hands={st['hands']} pos=({st['wx']:.1f},{st['wz']:.1f})")
    if not st["hands"]:
        break
a.save("shots/111_deliver.jpg")
a.close()
