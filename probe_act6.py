"""Try several nearby rocks until one lands in the hands."""

import time

from bot.act import Actor

a = Actor()
st = a.state()
print("player", st["wx"], st["wz"], "hands", st["hands"])

rocks = [o for o in a.near("Rock", 30) if o["dist"] > 2][:6]
print(f"{len(rocks)} rock candidates")

for o in rocks:
    vis = a.onscreen(o["sx"], o["sy"])
    print(f"try uid={o['uid']} dist={o['dist']:.1f} s=({o['sx']:.0f},{o['sy']:.0f}) vis={vis}")
    if not vis:
        continue
    before = len(a.state()["hands"])
    a.click_at(o["sx"], o["sy"])
    for _ in range(80):
        time.sleep(0.1)
        if len(a.state()["hands"]) > before:
            print("  picked!", a.state()["hands"])
            a.save("shots/71_rock.jpg")
            a.close()
            raise SystemExit
    print("  no pickup, state=", a.state()["state"], a.state()["hands"])

a.save("shots/71_rock.jpg")
print("gave up", a.state()["hands"])
a.close()
