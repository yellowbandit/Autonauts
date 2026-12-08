"""Close the Academy and watch whether the camera recentres on its own."""

import time

from bot.act import Actor

a = Actor()
a.g.focus()
a.g.key("escape")
for i in range(4):
    time.sleep(1.5)
    s = a.state()
    print(f"t+{(i + 1) * 1.5:4.1f}s  sx={s['sx']:7.1f} sy={s['sy']:7.1f}  wx={s['wx']:.1f} wz={s['wz']:.1f}  {s['state']}")
a.save("shots/75_recenter.jpg")
a.close()
