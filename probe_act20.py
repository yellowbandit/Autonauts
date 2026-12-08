"""Walk to the nearest rock with a stick in hand, click it, and report what changed."""

import time

from bot.act import Actor

a = Actor()
a.resume()

r = a.near("Rock", 300)[0]
print(f"target rock {r['uid']} world {r['wx']:.1f},{r['wz']:.1f} dist {r['dist']:.1f}")
print("walk:", a.walk_to(r["wx"], r["wz"], tol=7))
st = a.state()
print(f"now {st['wx']:.1f},{st['wz']:.1f} hands={st['hands']}")

cur = [x for x in a.near("Rock", 25) if x["uid"] == r["uid"]]
if not cur:
    print("lost the rock")
else:
    c = cur[0]
    print(f"rock on screen at {int(c['sx'])},{int(c['sy'])}")
    a.click_at(c["sx"], c["sy"])
    for i in range(10):
        time.sleep(0.6)
        st = a.state()
        print(f"  +{i * 0.6 + 0.6:.1f}s state={st['state']} hands={st['hands']}")

a.save("shots/83_rockclick.jpg")
a.close()
