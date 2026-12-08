"""Compact check: object counts + player screen projection."""

from collections import Counter

from bot.bridge import Bridge

b = Bridge()
objs = b.objects()
print("total", len(objs))
print("cam", b.camera())

c = Counter(o[0] for o in objs)
print("types", len(c))
for name, n in c.most_common(12):
    print(f"  {name:16s} {n}")

for o in objs:
    if o[0] == "FarmerPlayer":
        print("player", o)
print("closed")
b.close()
