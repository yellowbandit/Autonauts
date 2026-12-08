"""Free two hand slots, then collect a rock."""

import time

from bot.act import Actor

a = Actor()
print("start", a.state()["hands"])

for _ in range(2):
    a.click_at(940, 800, button="right")
    time.sleep(1.2)
print("after drops", a.state()["hands"])

t0 = time.time()
r = a.pick("Rock", 45)
print(f"pick Rock -> {bool(r)} ({time.time() - t0:.1f}s) hands={a.state()['hands']}")

a.save("shots/70_rock.jpg")
a.close()
