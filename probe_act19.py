"""Pick a stick, then click a rock while holding it: does that craft a Crude Axe?"""

import time

from bot.act import Actor

a = Actor()
a.resume()

st = a.pick("Stick", 45)
print("stick:", st and (st["uid"], round(st["dist"], 1)))
print("hands:", a.state()["hands"])

rocks = a.near("Rock", 70)
print("rocks within 70:", [(r["uid"], round(r["dist"], 1), int(r["sx"]), int(r["sy"])) for r in rocks[:5]])

vis = [r for r in rocks if a.onscreen(r["sx"], r["sy"])]
if vis:
    r = vis[0]
    print(f"clicking rock {r['uid']} at {int(r['sx'])},{int(r['sy'])}")
    a.click_at(r["sx"], r["sy"])
    for _ in range(12):
        time.sleep(0.5)
        st = a.state()
        if st["hands"] and st["hands"][0] != "Stick":
            break
    print("state:", st["state"], "hands:", st["hands"])
else:
    print("no rock on screen")

a.save("shots/82_axe.jpg")
a.close()
