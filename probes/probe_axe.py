"""Hold a stick, click a rock, see whether a Crude Axe appears."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
s = a.state()
print(f"player wx={s['wx']:.1f} wz={s['wz']:.1f} sx={s['sx']:.1f} sy={s['sy']:.1f} hands={s['hands']}")

rocks = a.near("Rock", 45)
print(f"rocks within 45: {len(rocks)}")
for r in rocks[:5]:
    print(f"   uid={r['uid']} d={r['dist']:.1f} wx={r['wx']:.1f} wz={r['wz']:.1f} sx={r['sx']:.1f} sy={r['sy']:.1f} on={a.onscreen(r['sx'], r['sy'])}")

vis = [r for r in rocks if a.onscreen(r["sx"], r["sy"])]
if not vis:
    print("no rock on screen")
else:
    t = vis[0]
    print(f"clicking rock uid={t['uid']} at {t['sx']:.0f},{t['sy']:.0f}")
    a.click_at(t["sx"], t["sy"])
    for i in range(12):
        time.sleep(1.0)
        st = a.state()
        if st["state"] == "None" and i >= 1:
            break
    print("hands now:", a.state()["hands"])
a.save("shots/85_axe.jpg")
a.close()
