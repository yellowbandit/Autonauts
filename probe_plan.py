"""Open the pinned 'Tools' plan and capture the panel."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.g.click(1757, 478)
time.sleep(1.4)
a.save("shots/104_plan.jpg")
a.close()
print("saved")
