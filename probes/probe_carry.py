"""Dump carry/inventory/action component fields."""

from bot.bridge import Bridge

b = Bridge()
for t in ("FarmerCarry", "FarmerInventory", "FarmerAction"):
    lines = b.lines("Fields", ("i64", b._cstr(t)), cap=0x10000)
    print(f"-- {t} ({len(lines)})")
    for ln in lines:
        if ln.startswith("^") or "m_Mod" in ln:
            continue
        print("   ", ln[:160])
b.close()
