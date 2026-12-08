"""Deliver one Log to the blueprint and report the result."""

import time

from bot.act import Actor


def bp(a):
    for r in a.b.lines("NearP", ("i64", a.b._cstr("Workbench")), 500.0):
        p = r.split("|")
        if len(p) >= 5 and p[0] == "Workbench":
            w = p[2].split(",")
            s = p[3].split(",")
            return {"uid": p[1], "wx": float(w[0]), "wz": float(w[1]),
                    "sx": float(s[0]), "sy": float(s[1])}
    return None


a = Actor()
a.resume()
a.b.lines("FollowPlayer")
t = bp(a)
print(f"workbenches: {a.b.lines('CountP', ('i64', a.b._cstr('Workbench')))}")
if not t:
    print("no blueprint found")
    a.close()
    raise SystemExit
print(f"bp uid {t['uid']} world ({t['wx']},{t['wz']}) screen ({t['sx']:.0f},{t['sy']:.0f})")

st = a.state()
print(f"player ({st['wx']:.1f},{st['wz']:.1f}) hands={st['hands']}")
logs = a.near("Log", 300.0)[:3]
print("nearby logs:", [(x["uid"], round(x["dist"], 1)) for x in logs])

if not a.pick_near("Log", radius=300.0, timeout=30.0):
    print("log pickup failed")
else:
    print(f"picked log -> hands={a.state()['hands']}")
    a.walk(t["wx"], t["wz"], tol=3.0)
    t2 = bp(a)
    if t2 and a.click_at(t2["sx"], t2["sy"], button="right"):
        time.sleep(2.0)
        print(f"dropped on bp -> hands={a.state()['hands']}")
    else:
        print("could not click blueprint")
a.save("shots/117_deliver.jpg")
a.close()
