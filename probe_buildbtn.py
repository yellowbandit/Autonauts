"""Click the HUD build-grid icon and see what opens."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.b.lines("FollowPlayer")
a.click_at(172, 1035)
time.sleep(1.5)
a.save("shots/113_buildbtn.jpg")
st = a.state()
print(f"after build button: state={st['state']} hands={st['hands']}")
a.close()
