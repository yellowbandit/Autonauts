"""Place the workbench ghost, then look for the resulting structure/plan object."""

import time

from bot.act import Actor

a = Actor()
a.g.click(1010, 600)
time.sleep(1.5)
a.save("shots/101_placed.jpg")
print("types with Workbench:")
for t in a.b.lines("ListTypes", ("i64", a.b._cstr("Workbench")))[:20]:
    name = t.split("|")[0]
    try:
        c = a.count(name)
    except Exception:
        c = -1
    if c:
        print(f"   {name:24s} {c}")
print("near player (12u):")
for line in a.b.lines("NearP", ("i64", a.b._cstr("Workbench")), 20.0)[:6]:
    print("   ", line)
s = a.state()
print(f"player ({s['wx']:.1f},{s['wz']:.1f}) hands={s['hands']}")
a.close()
