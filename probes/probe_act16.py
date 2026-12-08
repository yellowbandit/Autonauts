"""Is the game actually accepting clicks right now?"""

import ctypes
import time

from bot.act import Actor

a = Actor()
u = ctypes.windll.user32
a.g.focus()
time.sleep(0.3)
hwnd = u.GetForegroundWindow()
buf = ctypes.create_unicode_buffer(256)
u.GetWindowTextW(hwnd, buf, 256)
print("foreground:", repr(buf.value))

c = a.near("Stick", 45.0)[0]
print("stick at", round(c["sx"], 1), round(c["sy"], 1), "dist", round(c["dist"], 1))

print("before:", a.state()["wx"], a.state()["wz"], a.state()["state"])
ok = a.click_at(c["sx"], c["sy"])
print("click sent:", ok)
for i in range(8):
    time.sleep(0.5)
    s = a.state()
    print(f"  t+{(i + 1) * 0.5:.1f} wx={s['wx']:.1f} wz={s['wz']:.1f} st={s['state']} hands={len(s['hands'])}")
a.save("shots/79_click.jpg")
a.close()
