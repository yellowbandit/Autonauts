"""Isolate the crash: is it the idle worker thread, or the managed invoke?

Phase 1 - attach + idle 5 s (worker spins, no managed calls).
Phase 2 - FindObjectsOfType once, then read the array with plain memory reads.
Phase 3 - idle 5 s again.
"""

import struct
import sys
import time

from bot.mono import Mono, find_pid


def alive(m):
    return b"Autonauts" in __import__("subprocess").run(
        ["tasklist", "/FI", "IMAGENAME eq Autonauts.exe", "/FO", "CSV", "/NH"],
        capture_output=True, text=True,
    ).stdout.lower().encode()


def need(v, label):
    if not v:
        raise SystemExit(f"null: {label}")
    return v


m = Mono(find_pid())
m.attach()
print(f"phase1 pid={m.pid} domain=0x{m.domain:X}")

t = time.time()
while time.time() - t < 5:
    m.read_u32(m._worker + 0x04)
    time.sleep(0.2)
print("  idle ok, alive =", alive(m))

core = need(m.call("mono_image_loaded_full", m.write_cstr("UnityEngine.CoreModule"), 0), "core")
game = need(m.call("mono_image_loaded_full", m.write_cstr("Assembly-CSharp"), 0), "game")
uobj = need(m.call("mono_class_from_name", core, m.write_cstr("UnityEngine"), m.write_cstr("Object")), "uobj")

idx = m.scratch()
m.write(idx, b"\x00" * 8)
find1 = 0
while True:
    meth = m.call("mono_class_get_methods", uobj, idx)
    if not meth:
        break
    if m.read_cstr(m.call("mono_method_get_name", meth)) == "FindObjectsOfType":
        sig = m.call("mono_method_signature", meth)
        if sig and m.call("mono_signature_get_param_count", sig) == 1:
            find1 = meth
print(f"  find1=0x{find1:X} alive={alive(m)}")

base = need(m.call("mono_class_from_name", game, m.write_cstr(""), m.write_cstr("BaseClass")), "BaseClass")
off_type = m.call("mono_field_get_offset", need(m.call("mono_class_get_field_from_name", base, m.write_cstr("m_TypeIdentifier")), "f1"))
off_uid = m.call("mono_field_get_offset", need(m.call("mono_class_get_field_from_name", base, m.write_cstr("m_UniqueID")), "f2"))
print(f"  offs type=0x{off_type:X} uid=0x{off_uid:X}")

klass = need(m.call("mono_class_from_name", game, m.write_cstr(""), m.write_cstr("TreePine")), "TreePine")
ttype = need(m.call("mono_type_get_object", m.domain, m.call("mono_class_get_type", klass)), "type")
par = m.scratch() + 0x800
m.write(par, struct.pack("<Q", ttype))

print("phase2 invoke...")
arr = m.call(find1, 0, par, 0)
print(f"  arr=0x{(arr or 0):X} alive={alive(m)}")
if not arr:
    raise SystemExit("null array")

head = m.read(arr, 0x40)
for i in range(0, 0x40, 8):
    q = struct.unpack_from("<Q", head, i)[0]
    print(f"  +0x{i:02X} = 0x{q:016X} ({q})")

print("phase3 idle")
t = time.time()
while time.time() - t < 5:
    time.sleep(0.5)
print("  alive =", alive(m))
m.close()
