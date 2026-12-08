"""Walk the player back toward the camera and watch whether the camera tracks."""

import time

from bot.act import Actor

a = Actor()
a.resume()
for i in range(4):
    s = a.state()
    print(f"step {i}: {s['wx']:.1f},{s['wz']:.1f} -> {s['sx']:.0f},{s['sy']:.0f} state={s['state']}")
    if a.onscreen(s["sx"], s["sy"], 200):
        print("player is back in view")
        break
    a.click_at(520, 620)
    time.sleep(1.0)
    a.idle(timeout=8)
a.save("shots/85_walkback.jpg")
a.close()
