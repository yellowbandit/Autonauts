"""Is the game actually the foreground window, and do keys land?"""

import ctypes
import time

from bot.act import Actor

u = ctypes.windll.user32
u.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]


def fg():
    h = u.GetForegroundWindow()
    buf = ctypes.create_unicode_buffer(256)
    u.GetWindowTextW(h, buf, 256)
    return h, buf.value


a = Actor()
print("game hwnd", a.g.window.hwnd, a.g.window.title)
print("fg before", fg())
a.g.focus()
time.sleep(0.4)
print("fg after ", fg())

s0 = a.state()
a.g.key("a", 900)
time.sleep(0.6)
s1 = a.state()
print(f"key a 900ms -> dx={s1['sx'] - s0['sx']:+.1f} dy={s1['sy'] - s0['sy']:+.1f}")

a.g.click(960, 500)
time.sleep(1.5)
s2 = a.state()
print(f"click 960,500 -> pwx={s2['wx']:.1f} pwz={s2['wz']:.1f} state={s2['state']}")
a.close()
