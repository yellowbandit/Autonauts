"""Walk TreePine's inheritance chain and list its fields.

Reveals the namespace and naming convention of the game's object system,
and what data each object actually carries.
"""

import sys

from bot.mono import Mono, find_pid

pid = int(sys.argv[1]) if len(sys.argv) > 1 else find_pid()
m = Mono(pid)
m.attach()
print(f"pid {pid}")

image = m.call("mono_image_loaded_full", m.write_cstr("Assembly-CSharp"), 0)
if not image:
    raise SystemExit("no image")


def cls_name(k):
    return m.read_cstr(m.call("mono_class_get_name", k))


def cls_ns(k):
    return m.read_cstr(m.call("mono_class_get_namespace", k))


klass = m.call("mono_class_from_name", image, m.write_cstr(""), m.write_cstr("TreePine"))
if not klass:
    raise SystemExit("TreePine not found")

print("\n--- inheritance chain ---")
k = klass
depth = 0
while k and depth < 12:
    print(f"  {cls_ns(k)}::{cls_name(k)}   fields={m.call('mono_class_num_fields', k)}")
    parent = m.call("mono_class_get_parent", k)
    if not parent:
        break
    k = parent
    depth += 1

print("\n--- TreePine fields ---")
idx_ptr = m.scratch()          # target-side iterator variable
m.write(idx_ptr, b"\x00" * 8)
for _ in range(40):
    f = m.call("mono_class_get_fields", klass, idx_ptr)
    if not f:
        break
    print(f"  {m.read_cstr(m.call('mono_field_get_name', f))}")

m.close()
