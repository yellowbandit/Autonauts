"""Look for UnityEngine.Object.FindObjectsOfType and array helpers."""

import sys

from bot.mono import Mono, find_pid, pe_exports, MONO_DLL

m = Mono(int(sys.argv[1]) if len(sys.argv) > 1 else find_pid())
m.attach()

core = m.call("mono_image_loaded_full", m.write_cstr("UnityEngine.CoreModule"), 0)
print(f"CoreModule image 0x{core:X}")
if not core:
    raise SystemExit("no CoreModule image")

klass = m.call("mono_class_from_name", core, m.write_cstr("UnityEngine"), m.write_cstr("Object"))
print(f"UnityEngine.Object 0x{klass:X}")
if not klass:
    raise SystemExit("no Object class")

idx = m.scratch()
m.write(idx, b"\x00" * 8)
hits = 0
for _ in range(400):
    meth = m.call("mono_class_get_methods", klass, idx)
    if not meth:
        break
    name = m.read_cstr(m.call("mono_method_get_name", meth))
    if "FindObjects" in name:
        n = m.call("mono_method_get_param_count", meth) if False else -1
        print(f"  {name}  method=0x{meth:X}")
        hits += 1

print(f"find methods: {hits}")

arr = [k for k in pe_exports(MONO_DLL) if "array" in k and not k.startswith("mono_class")]
print("array exports:", arr)
m.close()
