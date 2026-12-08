"""Close the pedia and look for workbench-type structures in the world."""

import time

from bot.act import Actor

a = Actor()
a.resume()
a.key("escape")
time.sleep(0.8)

types = a.b.lines("ListTypes", ("i64", a.b._cstr("Bench")))
print(f"types matching Bench: {len(types)}")
for t in types[:25]:
    name = t.split("|")[0]
    try:
        c = a.count(name)
    except Exception:
        c = -1
    print(f"   {name:28s} count={c}")
a.close()
