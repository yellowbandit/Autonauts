"""List CameraManager methods that could re-attach the camera to the player."""

from bot.bridge import Bridge

b = Bridge()
lines = b.lines("Methods", ("i64", b._cstr("CameraManager")))
print("total methods:", len(lines))
for ln in lines:
    name = ln.split("|")[0]
    if any(k in name for k in ("Follow", "Recentre", "Update", "Set", "Track", "Grab", "Move", "Target", "Focus", "Look")):
        print("  ", ln)
b.close()
