"""Apply the blueprint search and capture the filtered grid."""

import time

from bot.act import Actor

a = Actor()
a.g.click(1469, 122)
time.sleep(1.5)
a.save("shots/99_wbgrid.jpg")
a.close()
print("saved")
