"""What actions does a TreeSeed expose?"""

from bot.act import Actor

a = Actor()
a.resume()
for t in ("TreeSeed", "Stick"):
    print(f"--- {t}")
    for line in a.b.lines("Fields", ("i64", a.b._cstr(t))):
        if "Action" in line or "State" in line or "Type" in line or "Name" in line:
            print("   ", line)
a.close()
