"""Dump fields (name + type) for key classes in Autonauts' object model."""

import sys

from bot.mono import Mono, find_pid

pid = int(sys.argv[1]) if len(sys.argv) > 1 else find_pid()
m = Mono(pid)
m.attach()
image = m.call("mono_image_loaded_full", m.write_cstr("Assembly-CSharp"), 0)
if not image:
    raise SystemExit("no image")
ns = m.write_cstr("")


def fields_of(class_name):
    klass = m.call("mono_class_from_name", image, ns, m.write_cstr(class_name))
    if not klass:
        print(f"\n{name}: not found")
        return
    print(f"\n--- {class_name} ---")
    idx = m.scratch()
    m.write(idx, b"\x00" * 8)
    for _ in range(60):
        f = m.call("mono_class_get_fields", klass, idx)
        if not f:
            break
        fname = m.read_cstr(m.call("mono_field_get_name", f))
        ftype = m.read_cstr(m.call("mono_type_get_name", m.call("mono_field_get_type", f)))
        print(f"  {fname:26s} {ftype}")


for name in ("TileCoordObject", "Actionable", "BaseClass", "Savable", "Selectable", "MyTree"):
    fields_of(name)

m.close()
