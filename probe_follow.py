"""Ask the game's own CameraManager to track the farmer, then verify."""

from bot.act import Actor

a = Actor()
a.resume()
s = a.state()
print(f"before  sx={s['sx']:7.1f} sy={s['sy']:7.1f}  wx={s['wx']:.1f} wz={s['wz']:.1f}")
print(" FollowPlayer ->", a.b.lines("FollowPlayer"))
print(" state        ->", a.b.lines("State"))
s = a.state()
print(f"after   sx={s['sx']:7.1f} sy={s['sy']:7.1f}  wx={s['wx']:.1f} wz={s['wz']:.1f}")
a.save("shots/84_follow.jpg")
a.close()
