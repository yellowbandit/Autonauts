"""Click open ground far from any object, then check for movement."""

import time

from bot.act import Actor

a = Actor()
a.g.focus()
time.sleep(0.3)
print("before:", a.state()["wx"], a.state()["wz"], a.state()["state"])
a.g.click(960, 700)
for i in range(6):
    time.sleep(0.5)
    s = a.state()
    print(f"  t+{(i + 1) * 0.5:.1f} wx={s['wx']:.1f} wz={s['wz']:.1f} st={s['state']}")
a.save("shots/80_groundclick.jpg")
a.close()
