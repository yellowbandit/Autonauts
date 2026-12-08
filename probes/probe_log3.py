"""Drop the held stick, then click a log to pick it up."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
st = a.state()
print(f"before hands={st['hands']}")
if st["hands"]:
    a.drop_at()
    time.sleep(1.5)
    print(f"after drop hands={a.state()['hands']}")

cands = [c for c in a.near("Log", 60) if c["dist"] > 4]
t = cands[0]
sx, sy = a.screen(t["wx"], t["wz"])
print(f"clicking log uid={t['uid']} at ({sx:.0f},{sy:.0f})")
a.click_at(sx, sy)
for i in range(20):
    time.sleep(0.8)
    s2 = a.state()
    if s2["hands"]:
        print(f"  t+{0.8 * (i + 1):.1f}s hands={s2['hands']} state={s2['state']}")
        break
    if i % 4 == 0:
        print(f"  t+{0.8 * (i + 1):.1f}s state={s2['state']} hands={s2['hands']}")
print("final:", a.state()["hands"], "wx/wz", a.state()["wx"], a.state()["wz"])
a.save("shots/91_logpick.jpg")
a.close()
