"""Enter plan/build mode and capture the bottom toolbar."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
a.key("e")
time.sleep(1.4)
a.save("shots/107_emode.jpg")
print("state:", a.state()["hands"], a.state()["state"])
a.close()
