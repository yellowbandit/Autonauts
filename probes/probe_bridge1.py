"""Load the bridge assembly into the running game and call DumpObjects."""

import os
import sys
import time

from bot.mono import Mono, find_pid

HERE = os.path.dirname(os.path.abspath(__file__))
DLL = os.path.join(HERE, "bridge", "AutonautsBridge.dll")


def need(v, what):
    if not v:
        raise SystemExit(f"FAILED: {what} -> 0")
    return v


m = Mono(find_pid())
m.attach()
print(f"pid {m.pid}  domain 0x{m.domain:X}")

img = m.call("mono_image_loaded_full", m.write_cstr(DLL), 0)
if not img:
    img = m.call("mono_domain_assembly_open", m.domain, m.write_cstr(DLL))
    # the returned Assembly* must be unwrapped to an image
    if img:
        img = m.call("mono_assembly_get_image", img)
need(img, "bridge image")
print(f"bridge image 0x{img:X}")

klass = need(m.call("mono_class_from_name", img, m.write_cstr(""), m.write_cstr("ABridge")), "ABridge class")
meth = need(m.call("mono_class_get_method_from_name", klass, m.write_cstr("DumpObjects"), 2), "DumpObjects method")
print(f"ABridge 0x{klass:X}  DumpObjects 0x{meth:X}")

CAP = 0x80000
buf = m.alloc(CAP)
s = m.scratch()
m.write(s + 0x000, (buf).to_bytes(8, "little"))          # long addr
m.write(s + 0x100, (CAP).to_bytes(4, "little"))          # int cap
m.put_ptrs(0x200, [s + 0x000, s + 0x100])                # void** params

t0 = time.time()
ret = m.call("mono_runtime_invoke", meth, 0, s + 0x200, 0)
print(f"invoke returned 0x{ret:X} in {time.time() - t0:.2f}s")

raw = m.read(buf, CAP).split(b"\x00")[0].decode("latin-1")
lines = raw.splitlines()
print(f"lines: {len(lines)}")
for ln in lines[:40]:
    print("  " + ln)
m.close()
