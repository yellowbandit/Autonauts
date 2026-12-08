"""Invoke FindObjectsOfType then read the array's memory directly (no further
Mono calls, so the GC cannot pull the rug out between steps)."""

import struct
import sys

from bot.mono import Mono, find_pid


def need(v, label):
    if not v:
        raise SystemExit(f"null: {label}")
    return v


def main():
    pid = int(sys.argv[1]) if len(sys.argv) > 1 else find_pid()
    cls_name = sys.argv[2] if len(sys.argv) > 2 else "TreePine"
    m = Mono(pid)
    m.attach()
    core = need(m.call("mono_image_loaded_full", m.write_cstr("UnityEngine.CoreModule"), 0), "core")
    game = need(m.call("mono_image_loaded_full", m.write_cstr("Assembly-CSharp"), 0), "game")
    uobj = need(m.call("mono_class_from_name", core, m.write_cstr("UnityEngine"), m.write_cstr("Object")), "uobj")

    idx = m.scratch()
    m.write(idx, b"\x00" * 8)
    find1 = 0
    for _ in range(400):
        meth = m.call("mono_class_get_methods", uobj, idx)
        if not meth:
            break
        if m.read_cstr(m.call("mono_method_get_name", meth)) == "FindObjectsOfType":
            sig = m.call("mono_method_signature", meth)
            if sig and m.call("mono_signature_get_param_count", sig) == 1:
                find1 = meth
    if not find1:
        raise SystemExit("no FindObjectsOfType(Type)")

    klass = need(m.call("mono_class_from_name", game, m.write_cstr(""), m.write_cstr(cls_name)), cls_name)
    ttype = need(m.call("mono_type_get_object", m.domain, m.call("mono_class_get_type", klass)), "type")

    par = m.scratch() + 0x800
    m.write(par, struct.pack("<Q", ttype))
    arr = m.call(find1, 0, par, 0)
    if not arr:
        raise SystemExit("invoke returned null")

    # ---- from here on: plain memory reads only
    head = m.read(arr, 0x40)
    qs = struct.unpack("<8Q", head)
    print(f"array 0x{arr:X}")
    for i, q in enumerate(qs):
        print(f"  +0x{i*8:02X} = 0x{q:016X}  ({q})")

    base = need(m.call("mono_class_from_name", game, m.write_cstr(""), m.write_cstr("BaseClass")), "BaseClass")
    off_type = m.call("mono_field_get_offset", need(m.call("mono_class_get_field_from_name", base, m.write_cstr("m_TypeIdentifier")), "f1"))
    off_uid = m.call("mono_field_get_offset", need(m.call("mono_class_get_field_from_name", base, m.write_cstr("m_UniqueID")), "f2"))
    print(f"type off 0x{off_type:X} uid off 0x{off_uid:X}")

    # max_length is the last qword before the data; find it heuristically
    for i, q in enumerate(qs[2:], start=2):
        if 0 < q < 100000 and qs[i + 1] not in (0,):
            pass
    m.close()


if __name__ == "__main__":
    main()
