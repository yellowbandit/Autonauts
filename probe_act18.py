"""Unpause the game and confirm the world view is back."""

from bot.act import Actor

a = Actor()
print("paused before:", a.is_paused())
ok = a.resume()
print("resume returned:", ok)
print("paused after:", a.is_paused())
s = a.state()
print(f"pos {s['wx']:.1f},{s['wz']:.1f} screen {s['sx']:.0f},{s['sy']:.0f} state={s['state']} hands={s['hands']}")
a.save("shots/81_unpaused.jpg")
a.close()
