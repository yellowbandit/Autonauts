"""Stress the persistent worker: many calls, then confirm the game is alive."""

import time

from bot.mono import Mono, find_pid

m = Mono(find_pid())
m.attach()
print(f"pid={m.pid} domain=0x{m.domain:X} worker=0x{m._worker:X}")

t0 = time.perf_counter()
for i in range(200):
    v = m.call("mono_get_root_domain")
    if v != m.domain:
        print(f"MISMATCH at {i}: 0x{v:X}")
        break
dt = time.perf_counter() - t0
print(f"200 calls in {dt*1000:.0f} ms ({dt*5:.2f} ms/call)")

# interleave some string work, which exercises the GC
for i in range(50):
    p = m.write_cstr(f"Assembly-CSharp-{i}")
    got = m.read_cstr(p)
    assert got == f"Assembly-CSharp-{i}", got
print("string round-trips ok")

print("still alive:", m.read_u32(m._worker + 0x04))
m.close()
