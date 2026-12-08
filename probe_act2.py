"""Gather a stick + rock and see what the game offers for combining them."""

import time

from bot.act import Actor

a = Actor()
s = a.state()
print(f"start hands={s['hands']} energy={s['energy']}")


def show(tag):
    s = a.state()
    print(f"{tag:<8} hands={s['hands']} state={s['state']} bag={s['bag']}")


for name in ("Stick", "Rock"):
    for i in range(2):
        s = a.state()
        if len(s["hands"]) >= s.get("hands_cap", 4):
            print("hands full")
            break
        if name in s["hands"]:
            continue
        t0 = time.time()
        r = a.pick(name, 40)
        print(f"pick {name} -> {bool(r)} ({time.time() - t0:.1f}s)")
        if not r:
            break
    show(name)

a.save("shots/69_hands.jpg")
a.close()
