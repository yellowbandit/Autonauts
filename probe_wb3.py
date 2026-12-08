"""Select the crude workbench blueprint, close the pedia, place the ghost."""

import time

from bot.act import Actor

a = Actor()
a.g.click(203, 355)
time.sleep(1.0)
a.g.click(1861, 78)
time.sleep(1.2)
a.g.move(1010, 600)
time.sleep(0.8)
a.save("shots/100_ghost.jpg")
a.close()
print("saved")
