"""Call the game's own camera recentre and see if the player comes back on screen."""

import time

from bot.act import Actor

a = Actor()
print("before:", a.state())
print("recentre:", a.b.lines("Recentre"))
for i in range(3):
    time.sleep(0.8)
    s = a.state()
    print(f"  t+{(i + 1) * 0.8:.1f}s sx={s['sx']:8.1f} sy={s['sy']:7.1f} wx={s['wx']:.1f} wz={s['wz']:.1f}")
a.save("shots/76_recentre.jpg")
a.close()
