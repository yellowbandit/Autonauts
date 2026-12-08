"""Open the pedia and switch to the Blueprints tab."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
a.key("tab")
time.sleep(1.2)
a.g.click(1056, 86)
time.sleep(1.2)
a.save("shots/88_bp.jpg")
a.close()
print("saved")
