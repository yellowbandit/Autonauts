"""Arm a blueprint and check for a placement ghost after closing with Escape."""

import time

from bot.act import Actor

a = Actor()
a.resume()
if a.state()["hands"]:
    a.drop_at()
    time.sleep(1.2)

a.key("tab")
time.sleep(1.2)
a.g.click(1056, 86)
time.sleep(1.0)
a.g.click(1641, 88)
time.sleep(0.4)
a.g.type("Crude Workbench")
time.sleep(1.2)
a.g.click(1469, 122)
time.sleep(1.2)
a.g.click(203, 355)
time.sleep(0.8)
a.save("shots/102_selected.jpg")

a.key("escape")
time.sleep(1.2)
a.g.move(1010, 600)
time.sleep(0.9)
a.save("shots/103_ghost.jpg")
print("paused:", a.is_paused())
a.close()
