"""Measure which keys pan the camera and by how much."""

import time

from bot.act import Actor

a = Actor()
a.g.focus()
for key in ("a", "d", "w", "s"):
    s0 = a.state()
    a.g.key(key, 500)
    time.sleep(0.5)
    s1 = a.state()
    print(f"{key}: dx={s1['sx'] - s0['sx']:+8.1f} dy={s1['sy'] - s0['sy']:+8.1f}"
          f"  pwx={s1['wx']:.1f} pwz={s1['wz']:.1f}")
a.save("shots/73_pan.jpg")
a.close()
