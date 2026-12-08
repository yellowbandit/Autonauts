"""Ask the live Mono runtime for the game's own classes."""

import sys

from bot.mono import Mono

pid = int(sys.argv[1])
m = Mono(pid)
dom = m.attach()
print(f"domain 0x{dom:X}")

asm_name = m.write_cstr("Assembly-CSharp.dll")
asm = m.call("mono_domain_assembly_open", dom, asm_name)
print(f"assembly 0x{asm:X}")
image = m.call("mono_assembly_get_image", asm)
print(f"image 0x{image:X}")

ns = m.write_cstr("")

for cls in ("TreePine", "Tree", "Player", "Worker", "IndustryObject", "World"):
    name = m.write_cstr(cls)
    klass = m.call("mono_class_from_name", image, ns, name)
    if klass:
        real = m.read_cstr(m.call("mono_class_get_name", klass))
        print(f"  {cls:16s} -> 0x{klass:X}  name={real}")
    else:
        print(f"  {cls:16s} -> not found")

m.close()
