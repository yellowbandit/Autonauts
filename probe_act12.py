"""How many FarmerPlayer instances exist, and where are they?"""

from bot.bridge import Bridge

b = Bridge()
print("Player() lines:")
for line in b.lines("Player"):
    print("  ", line)
print("NearP FarmerPlayer r=2000:")
for line in b.lines("NearP", ("i64", b._cstr("FarmerPlayer")), 2000.0)[:12]:
    print("  ", line)
b.close()
