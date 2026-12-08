"""Inventory of nearby pickable-looking types."""

from bot.act import Actor

a = Actor()
st = a.state()
print("player", st["wx"], st["wz"], "hands", st["hands"])

for name in ("Rock", "Boulder", "TallBoulder", "Stone", "Stick", "Log", "TreeStump"):
    print(f"{name:<12} total={a.count(name)}")

print("--- within 45 ---")
rows = []
for name in ("Rock", "Boulder", "TallBoulder", "Stick", "Log"):
    for o in a.near(name, 45)[:4]:
        rows.append((o["dist"], name, o["uid"], o["wx"], o["wz"], o["sx"], o["sy"],
                     a.onscreen(o["sx"], o["sy"])))
for r in sorted(rows):
    print(f"{r[0]:6.1f} {r[1]:<11} uid={r[2]:<6} w=({r[3]:7.1f},{r[4]:7.1f}) "
          f"s=({r[5]:7.1f},{r[6]:7.1f}) vis={r[7]}")
a.close()
