"""Probe the Autonauts process: modules, bitness, scripting backend."""

import ctypes
import ctypes.wintypes as w

ps = ctypes.WinDLL("psapi")
k32 = ctypes.WinDLL("kernel32", use_last_error=True)

PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010

pid = int(__import__("sys").argv[1])
h = k32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
if not h:
    raise SystemExit(f"OpenProcess failed: {ctypes.get_last_error()}")

# bitness
wow = w.BOOL()
k32.IsWow64Process(h, ctypes.byref(wow))
print("bitness:", "32-bit (WOW64)" if wow.value else "64-bit")

buf = (ctypes.c_void_p * 2048)()
need = w.DWORD()
ps.GetModuleBaseNameW.argtypes = [w.HANDLE, w.HMODULE, w.LPWSTR, w.DWORD]
ps.EnumProcessModulesEx.argtypes = [
    w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD), w.DWORD
]
ps.EnumProcessModulesEx(h, ctypes.byref(buf), ctypes.sizeof(buf), ctypes.byref(need), 0x03)
count = need.value // ctypes.sizeof(ctypes.c_void_p)

mods = []
for i in range(count):
    name = ctypes.create_unicode_buffer(512)
    ps.GetModuleBaseNameW(h, buf[i], name, 512)
    mods.append((name.value, buf[i]))

print(f"modules: {len(mods)}")
keys = ("mono", "gameassembly", "unityplayer", "il2cpp", "steam")
for name, base in mods:
    if any(k in name.lower() for k in keys):
        print(f"  {name}  0x{base:X}")
