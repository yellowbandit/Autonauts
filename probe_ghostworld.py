"""Leave the build editor and look at the committed ghosts in world view."""

import time

from bot.act import Actor

a = Actor()
a.key("escape")
time.sleep(2.0)
a.b.lines("FollowPlayer")
st = a.state()
print(f"player ({st['wx']:.1f},{st['wz']:.1f}) screen ({st['sx']:.0f},{st['sy']:.0f}) hands={st['hands']}")
a.save("shots/114_ghostworld.jpg")
a.close()
