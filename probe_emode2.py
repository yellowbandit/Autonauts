"""In plan mode: select the workbench chip, place it, exit, and look for it."""

import time

from bot.act import Actor

a = Actor()
a.g.click(160, 934)
time.sleep(0.8)
a.g.click(1000, 600)
time.sleep(1.2)
a.save("shots/108_planplaced.jpg")
a.g.click(1860, 917)
time.sleep(1.2)
print("types:")
for t in a.b.lines("ListTypes", ("i64", a.b._cstr("WorkbenchCrude")))[:5]:
    print("  ", t)
for name in ("WorkbenchCrude", "CrudeWorkbench", "Plan", "Blueprint"):
    try:
        print(f"  {name} count={a.count(name)}")
    except Exception as e:
        print(f"  {name} err={e}")
a.save("shots/109_afterplan.jpg")
a.close()
