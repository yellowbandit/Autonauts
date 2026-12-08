"""Leave plan mode and look at the world."""

import time

from bot.act import Actor

a = Actor()
a.key("escape")
time.sleep(1.5)
a.save("shots/110_world.jpg")
s = a.state()
print(f"player ({s['wx']:.1f},{s['wz']:.1f}) hands={s['hands']}")
print("paused:", a.is_paused())
a.close()
