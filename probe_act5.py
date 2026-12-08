"""What can a Rock actually be used for?"""

from bot.act import Actor

a = Actor()
for t in ("Rock", "Stick"):
    print(f"===== {t} =====")
    for line in a.b.lines("Fields", ("i64", a.b._cstr(t))):
        if any(k in line for k in ("m_ActionNames", "m_TypeIdentifier", "m_Weight",
                                   "m_UsageCount", "^", "m_IsHoldable")):
            print(" ", line[:220])
a.close()
