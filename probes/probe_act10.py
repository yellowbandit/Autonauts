"""Does any key reach the game? Open the Autonautopedia and look."""

import time

from bot.act import Actor

a = Actor()
a.g.focus()
a.g.key("tab")
time.sleep(1.2)
a.save("shots/74_tabtest.jpg")
a.g.key("escape")
time.sleep(0.5)
print("captured")
a.close()
