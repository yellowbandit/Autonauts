"""Dump the local player's fields so we can see inventory/hand state."""

from bot.bridge import Bridge

b = Bridge()
lines = b.lines("Fields", ("i64", b._cstr("FarmerPlayer")), cap=0x20000)
print("fields:", len(lines))
for ln in lines:
    print(ln[:220])
b.close()
