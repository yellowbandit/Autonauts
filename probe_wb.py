"""Open blueprints, search for the crude workbench, capture the result grid."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.key("tab")
time.sleep(1.2)
a.g.click(1056, 86)
time.sleep(1.0)
a.g.click(1641, 88)
time.sleep(0.5)
a.g.type("Crude Workbench")
time.sleep(1.5)
a.save("shots/98_wbsearch.jpg")
a.close()
print("saved")
