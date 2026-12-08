"""Gather 2 Log + 2 Stick for a Crude Workbench."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
s = a.state()
print(f"start  hands={s['hands']} cap={s['hands_cap']} wx={s['wx']:.1f} wz={s['wz']:.1f}")
t0 = time.time()
ok, have = a.gather({"Log": 2, "Stick": 2})
print(f"gather ok={ok} have={have} elapsed={time.time() - t0:.0f}s")
s = a.state()
print(f"end    hands={s['hands']} at wx={s['wx']:.1f} wz={s['wz']:.1f}")
a.save("shots/89_gather.jpg")
a.close()
