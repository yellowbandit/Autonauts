"""Click a rock that is NOT under the player, holding a stick."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
s = a.state()
print(f"hands={s['hands']} wx={s['wx']:.1f} wz={s['wz']:.1f}")

rocks = a.near("Rock", 10)
for r in rocks:
    sx, sy = a.screen(r["wx"], r["wz"])
    print(f"rock uid={r['uid']} d={r['dist']:.1f} sx={sx:.1f} sy={sy:.1f}")

far = [r for r in rocks if r["dist"] > 1.5]
if far:
    r = far[0]
    sx, sy = a.screen(r["wx"], r["wz"])
    for dy in (-18, -28, -38):
        print(f"click {sx:.0f},{sy + dy:.0f}")
        a.click_at(sx, sy + dy)
        time.sleep(1.5)
        st = a.state()
        print(f"   state={st['state']} hands={st['hands']}")
        if len(st["hands"]) != len(s["hands"]) or "Axe" in "+".join(st["hands"]):
            break
a.save("shots/87_axe2.jpg")
a.close()
