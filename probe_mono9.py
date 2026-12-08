"""Read a class's static fields via the vtable static-data block (no managed
object is ever returned to us, so the GC cannot destabilise anything)."""

import struct
import sys

from bot.mono import Mono, find_pid

STATIC = 0x0010


def need(v, label):
    if not v:
        raise SystemExit(f"null: {label}")
    return v


cls_name = sys.argv[1] if len(sys.argv) > 1 else "MasterManager"
m = Mono(find_pid())
m.attach()
print(f"pid={m.pid} domain=0x{m.domain:X}")

game = need(m.call("mono_image_loaded_full", m.write_cstr("Assembly-CSharp"), 0), "game")
klass = need(m.call("mono_class_from_name", game, m.write_cstr(""), m.write_cstr(cls_name)), cls_name)
print(f"{cls_name} klass=0x{klass:X}")

vt = need(m.call("mono_class_vtable", m.domain, klass), "vtable")
print(f"vtable=0x{vt:X}")
data = m.call("mono_vtable_get_static_field_data", vt)
print(f"static data=0x{data:X}")

idx = m.scratch() + 0x400
m.write(idx, b"\x00" * 8)
rows = []
for _ in range(300):
    f = m.call("mono_class_get_fields", klass, idx)
    if not f:
        break
    name = m.read_cstr(m.call("mono_field_get_name", f))
    flags = m.call("mono_field_get_flags", f)
    off = m.call("mono_field_get_offset", f)
    tname = m.read_cstr(m.call("mono_type_get_name", m.call("mono_field_get_type", f)))
    rows.append((name, flags, off, tname, f))

statics = [r for r in rows if r[1] & STATIC]
print(f"\n{len(rows)} fields, {len(statics)} static")
for name, flags, off, tname, f in rows:
    mark = "S" if flags & STATIC else " "
    print(f" {mark} 0x{off:03X}  {tname:<38} {name}")

if data:
    print("\nstatic values:")
    for name, flags, off, tname, f in statics:
        raw = m.read(data + off, 8)
        v = struct.unpack("<Q", raw)[0]
        extra = ""
        if v and tname.split(".")[-1] not in ("Int32", "Boolean", "Single", "Double", "Int64", "UInt32"):
            try:
                c = m.call("mono_object_get_class", v)
                if c:
                    extra = " -> " + m.read_cstr(m.call("mono_class_get_name", c))
            except Exception as e:  # noqa: BLE001
                extra = f" ({e})"
        print(f"   0x{off:03X} {name:<28} = 0x{v:016X}{extra}")

m.close()
