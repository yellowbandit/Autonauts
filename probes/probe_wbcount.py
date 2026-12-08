"""Are the ghost/blueprint instances plain `Workbench` / `FlooringCrude` objects?"""

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
for name in ("Workbench", "FlooringCrude", "Floor"):
    n = a.b.lines("CountP", ("i64", a.b._cstr(name)))
    print(f"{name}: {n}")
for row in a.b.lines("NearP", ("i64", a.b._cstr("Workbench")), 400.0)[:8]:
    print("  ", row)
st = a.state()
print(f"player ({st['wx']:.1f},{st['wz']:.1f}) hands={st['hands']}")
a.close()
