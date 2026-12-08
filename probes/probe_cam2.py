"""Does clicking the portrait re-attach the camera to the player?"""

import time

from bot.act import Actor

a = Actor()
a.resume()
s = a.state()
print(f"before: player {s['wx']:.1f},{s['wz']:.1f} -> screen {s['sx']:.0f},{s['sy']:.0f}")

for label, xy in (("portrait", (573, 1035)), ("stage", (369, 1035))):
    a.click_at(*xy)
    time.sleep(1.5)
    a.key("escape")
    time.sleep(1.0)
    s = a.state()
    print(f"after {label}: player {s['wx']:.1f},{s['wz']:.1f} -> screen {s['sx']:.0f},{s['sy']:.0f}")

a.save("shots/84_portrait.jpg")
a.close()
