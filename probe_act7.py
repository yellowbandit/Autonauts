"""Verify camera centring works, then retry a rock pickup."""

import time

from bot.act import Actor

a = Actor()
st = a.state()
print(f"before  sx={st['sx']:.0f} sy={st['sy']:.0f}")
ok = a.center()
st = a.state()
print(f"center  ok={ok} sx={st['sx']:.0f} sy={st['sy']:.0f}")

rocks = [o for o in a.near("Rock", 30) if o["dist"] > 2][:5]
for o in rocks:
    vis = a.onscreen(o["sx"], o["sy"])
    print(f"rock uid={o['uid']} dist={o['dist']:.1f} s=({o['sx']:.0f},{o['sy']:.0f}) vis={vis}")

before = len(a.state()["hands"])
r = a.pick("Rock", 30)
print(f"pick -> {bool(r)} hands={a.state()['hands']} ({len(a.state()['hands']) - before:+d})")
a.save("shots/72_rock.jpg")
a.close()
