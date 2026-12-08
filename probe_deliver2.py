"""Deliver materials to the Crude Workbench blueprint: 2 Log + 2 Stick."""

import time

from bot.act import Actor


def bp(a):
    rows = a.b.lines("NearP", ("i64", a.b._cstr("Workbench")), 400.0)
    for r in rows:
        p = r.split("|")
        if len(p) >= 5 and p[0] == "Workbench":
            w = p[2].split(",")
            s = p[3].split(",")
            return {
                "uid": p[1], "wx": float(w[0]), "wz": float(w[1]),
                "sx": float(s[0]), "sy": float(s[1]),
            }
    return None


def deliver(a, name, want):
    """Collect `want` of `name` then right-click-drop them onto the blueprint."""
    for i in range(want):
        if not a.pick_near(name, radius=140.0, timeout=25.0):
            print(f"  could not collect {name} #{i + 1}")
            return False
        print(f"  collected {name} -> hands={a.state()['hands']}")
    target = bp(a)
    if not target:
        print("  blueprint lost")
        return False
    a.walk(target["wx"], target["wz"], tol=3.0)
    t = bp(a)
    if not a.click_at(t["sx"], t["sy"], button="right"):
        print(f"  blueprint off screen at {t['sx']:.0f},{t['sy']:.0f}")
        return False
    time.sleep(1.5)
    print(f"  dropped {name} on blueprint -> hands={a.state()['hands']}")
    return True


a = Actor()
a.resume()
a.b.lines("FollowPlayer")
t = bp(a)
print(f"blueprint uid {t['uid']} at ({t['wx']},{t['wz']}) hands={a.state()['hands']}")

deliver(a, "Log", 1)
a.save("shots/115_log_delivered.jpg")
deliver(a, "Stick", 2)
time.sleep(2.0)
a.save("shots/116_workbench_built.jpg")
print(f"workbench count now: {a.b.lines('CountP', ('i64', a.b._cstr('Workbench')))}")
a.close()
