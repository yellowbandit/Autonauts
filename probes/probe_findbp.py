"""Find the blueprint object type so deliveries can be aimed at it."""

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
for filt in ("Blueprint", "Floor", "Workbench", "Plan", "Structure"):
    out = a.b.lines("ListTypes", ("i64", a.b._cstr(filt)))
    print(f"{filt}: {out[:12]}")
st = a.state()
print(f"player ({st['wx']:.1f},{st['wz']:.1f}) hands={st['hands']}")
a.close()
