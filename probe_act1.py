"""First autonomous action: pick up a stick using pure memory-driven sensing."""

import time

from bot.act import Actor

t0 = time.time()
a = Actor()
s = a.state()
print(f"start  pos=({s['wx']},{s['wz']}) screen=({s['sx']:.0f},{s['sy']:.0f}) "
      f"state={s['state']} hands={s['hands']} energy={s['energy']}")

t = a.pick("Stick", 30)
print(f"pick   -> {t['uid'] if t else None}  ({time.time() - t0:.1f}s)")

s = a.state()
print(f"after  hands={s['hands']} state={s['state']} energy={s['energy']}")
print(f"total  {time.time() - t0:.1f}s")
a.close()
