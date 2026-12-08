"""Gather 2 Logs with empty hands, then 2 Sticks (sticks last)."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
if a.state()["hands"]:
    a.drop_at()
    time.sleep(1.5)
print("start hands:", a.state()["hands"])

t0 = time.time()
for want in ({"Log": 2}, {"Stick": 2}):
    ok, have = a.gather(want, radius=500.0, rounds=6)
    print(f"gather {want} -> ok={ok} have={have} t={time.time() - t0:.0f}s")
    if not ok:
        break
s = a.state()
print(f"final hands={s['hands']} cap={s['hands_cap']} at ({s['wx']:.1f},{s['wz']:.1f})")
a.save("shots/92_gathered.jpg")
a.close()
