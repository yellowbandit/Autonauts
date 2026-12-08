"""What logs exist, how heavy are they, and why did the click miss?"""

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
s = a.state()
print(f"player wx={s['wx']:.1f} wz={s['wz']:.1f} hands={s['hands']}")

for name in ("Log", "Stick"):
    cands = a.near(name, 600)
    print(f"{name}: {len(cands)} within 600")
    for c in cands[:4]:
        sx, sy = a.screen(c["wx"], c["wz"])
        print(f"   uid={c['uid']} d={c['dist']:6.1f} world=({c['wx']:.1f},{c['wz']:.1f}) screen=({sx:7.1f},{sy:7.1f}) on={a.onscreen(sx, sy)}")

print("Log fields:")
for line in a.b.lines("Fields", ("i64", a.b._cstr("Log")))[:30]:
    print("   ", line)
a.close()
