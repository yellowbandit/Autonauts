"""Resume from pause, then show where the camera is looking."""

import time

from bot.act import Actor

a = Actor()
a.g.focus()
a.g.key("escape")
time.sleep(1.2)
print("state:", a.state())
a.save("shots/77_field.jpg")
a.close()
