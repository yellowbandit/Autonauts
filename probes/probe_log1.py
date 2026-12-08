"""Single-log pickup, with raw state before/after and a screenshot."""

import time

from bot.act import Actor

a = Actor()
print("paused:", a.is_paused())
print("raw:", a.b.lines("State"))
for r in a.b.lines("NearP", ("i64", a.b._cstr("Log")), 60.0):
    print("  ", r)
t = a.near("Log", 60.0)
t = [c for c in t if a.onscreen(c["sx"], c["sy"]) and c["dist"] > 2.5][0]
print(f"target uid {t['uid']} d={t['dist']:.1f} screen ({t['sx']:.0f},{t['sy']:.0f})")
a.save("shots/118_before_log.jpg")
a.click_at(t["sx"], t["sy"])
time.sleep(2.5)
print("raw after:", a.b.lines("State"))
a.save("shots/119_after_log.jpg")
a.close()
