"""Safely locate the game's loaded assembly image, then look up classes.

Every pointer returned by Mono is validated with a readable-memory check
before it is passed to another Mono call. A null (or unreadable) pointer
aborts instead of crashing the game.
"""

import sys

from bot.mono import Mono, find_pid

pid = int(sys.argv[1]) if len(sys.argv) > 1 else find_pid()
print(f"pid {pid}")
m = Mono(pid)
dom = m.attach()
print(f"domain 0x{dom:X}")


def need(ptr, what):
    if not ptr:
        raise SystemExit(f"ABORT: {what} is NULL")
    try:
        m.read(ptr, 8)
    except Exception:
        raise SystemExit(f"ABORT: {what} 0x{ptr:X} is not readable")
    return ptr


image = 0
for cand in ("Assembly-CSharp", "Assembly-CSharp.dll"):
    p = m.write_cstr(cand)
    image = m.call("mono_image_loaded_full", p, 0)
    print(f"mono_image_loaded_full('{cand}') -> 0x{image:X}")
    if image:
        break

need(image, "Assembly-CSharp image")
print(f"image name: {m.read_cstr(m.call('mono_image_get_name', image))}")

ns = m.write_cstr("")
for cls in ("TreePine", "Tree", "Player", "IndustryObject", "World", "GameManager"):
    klass = m.call("mono_class_from_name", image, ns, m.write_cstr(cls))
    if not klass:
        print(f"  {cls:16s} -> not found")
        continue
    need(klass, f"class {cls}")
    name = m.read_cstr(m.call("mono_class_get_name", klass))
    nfields = m.call("mono_class_num_fields", klass)
    print(f"  {cls:16s} -> 0x{klass:X} fields={nfields} name={name}")

m.close()
