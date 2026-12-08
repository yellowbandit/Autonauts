"""Enumerate live TreePine instances via UnityEngine.Object.FindObjectsOfType."""

import sys

from bot.mono import Mono, find_pid

TYPE_KINDS = {0x11: "int", 0x12: "uint", 0x0E: "string", 0x15: "class", 0x1D: "generic"}


def need(addr, label):
    if not addr:
        raise SystemExit(f"null: {label}")
    return addr


m = Mono(int(sys.argv[1]) if len(sys.argv) > 1 else find_pid())
m.attach()
print(f"pid={m.pid} mono=0x{m.base:X} domain=0x{m.domain:X}")

core = need(m.call("mono_image_loaded_full", m.write_cstr("UnityEngine.CoreModule"), 0), "core image")
game = need(m.call("mono_image_loaded_full", m.write_cstr("Assembly-CSharp"), 0), "game image")
print(f"core=0x{core:X} game=0x{game:X}")

uobj = need(m.call("mono_class_from_name", core, m.write_cstr("UnityEngine"), m.write_cstr("Object")), "UnityEngine.Object")

# list overloads with param counts
idx = m.scratch()
m.write(idx, b"\x00" * 8)
cands = []
for _ in range(400):
    meth = m.call("mono_class_get_methods", uobj, idx)
    if not meth:
        break
    name = m.read_cstr(m.call("mono_method_get_name", meth))
    if name == "FindObjectsOfType":
        sig = m.call("mono_method_signature", meth)
        n = m.call("mono_signature_get_param_count", sig) if sig else -1
        cands.append((n, meth))
        print(f"  FindObjectsOfType params={n} 0x{meth:X}")

target = need(m.call("mono_class_from_name", game, m.write_cstr(""), m.write_cstr("TreePine")), "TreePine")
ttype = need(m.call("mono_type_get_object", m.domain, m.call("mono_class_get_type", target)), "type obj")
print(f"TreePine klass=0x{target:X} typeobj=0x{ttype:X}")

meth = next(meth for n, meth in cands if n == 1)
args = m.call("mono_alloc", m.base and 0x20 or 0x20) if False else None

# params array lives in scratch: one pointer -> the Type object
par = m.scratch() + 0x100
m.write(par, ttype.to_bytes(8, "little"))

m.need_scratch = True
arr = m.call("mono_runtime_invoke", meth, 0, par, 0)
print(f"array=0x{(arr or 0):X}")
if not arr:
    raise SystemExit("invoke returned null (probably an exception)")

n = m.call("mono_array_length", arr)
print(f"TreePine count = {n}")

# BaseClass fields
base = need(m.call("mono_class_from_name", game, m.write_cstr(""), m.write_cstr("BaseClass")), "BaseClass")
f_type = need(m.call("mono_class_get_field_from_name", base, m.write_cstr("m_TypeIdentifier")), "m_TypeIdentifier")
f_uid = need(m.call("mono_class_get_field_from_name", base, m.write_cstr("m_UniqueID")), "m_UniqueID")
off_type = m.call("mono_field_get_offset", f_type)
off_uid = m.call("mono_field_get_offset", f_uid)
print(f"m_TypeIdentifier off=0x{off_type:X}  m_UniqueID off=0x{off_uid:X}")

# element size for object refs
elem = m.call("mono_array_element_size", arr)
data = m.call("mono_array_addr_with_size", arr, elem, 0)
print(f"elem={elem} data=0x{data:X}")

for i in range(min(n, 8)):
    ptr = m.read_i64(data + 8 * i)
    if not ptr:
        print(f"  [{i}] null")
        continue
    t = m.read_u32(ptr + off_type)
    u = m.read_u32(ptr + off_uid)
    print(f"  [{i}] obj=0x{ptr:X} type={t} uid={u}")

m.close()
