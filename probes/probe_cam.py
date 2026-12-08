"""Inspect the live CameraManager state."""

from bot.bridge import Bridge

b = Bridge()
for name in ("CameraManager", "ModCameraClass"):
    print("==", name)
    for line in b.lines("Fields", ("i64", b._cstr(name))):
        print("  ", line)
b.close()
