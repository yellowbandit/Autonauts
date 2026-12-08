"""Verify v9 bridge: Player, NearP, CountP; dump farmer fields to a file."""

from bot.bridge import Bridge

b = Bridge()

pl = b.lines("Player")
print("player lines:", pl[:3])

for t, r in (("Stick", 60.0), ("Rock", 60.0), ("TreePine", 40.0)):
    rows = b.lines("NearP", ("i64", b._cstr(t)), r)
    rows = [x for x in rows if not x.startswith(("P ", "N ")) and "NOTYPE" not in x]
    print(f"{t}: {len(rows)} within {r}")
    for row in rows[:2]:
        print("   ", row)

print("count Stick:", b.lines("CountP", ("i64", b._cstr("Stick"))))

raw = "\n".join(b.lines("DumpInstances", ("i64", b._cstr("FarmerPlayer")), cap=0x80000))
open("shots/farmer_dump.txt", "w", encoding="utf-8").write(raw)
print("farmer dump chars:", len(raw))
print(raw[:600])

b.close()
