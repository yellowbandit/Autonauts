import time

from bot.bridge import Bridge

t0 = time.time()
b = Bridge()
print(f"loaded {b.img and 'ok'} in {time.time() - t0:.2f}s")
print("camera:", b.camera())

t0 = time.time()
objs = b.objects()
dt = time.time() - t0
print(f"{len(objs)} objects in {dt*1000:.0f} ms")

kinds = {}
for o in objs:
    kinds[o[0]] = kinds.get(o[0], 0) + 1
print("types:", sorted(kinds.items(), key=lambda kv: -kv[1])[:14])

for o in objs:
    if o[0] == "FarmerPlayer":
        print("player:", o)

b.close()
