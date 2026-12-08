"""Click a nearby log with a height offset and watch the hands."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
for line in a.b.lines("Fields", ("i64", a.b._cstr("FarmerCarry"))):
    if "Capacity" in line or "Carry" in line:
        print("  ", line)

cands = [c for c in a.near("Log", 60) if c["dist"] > 4]
print(f"logs >4: {[(c['uid'], round(c['dist'], 1)) for c in cands[:4]]}")
t = cands[0]
sx, sy = a.screen(t["wx"], t["wz"])
print(f"target uid={t['uid']} screen=({sx:.0f},{sy:.0f})")
before = a.state()["hands"]
for dy in (-10, -20, -30):
    print(f"click ({sx:.0f},{sy + dy:.0f})")
    a.click_at(sx, sy + dy)
    time.sleep(2.0)
    st = a.state()
    print(f"   hands={st['hands']} state={st['state']}")
    if len(st["hands"]) > len(before):
        break
a.save("shots/90_log.jpg")
a.close()
