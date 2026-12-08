"""Call Mono runtime functions inside the running Autonauts process.

This is read-only in intent: it lets us ask the game's own scripting runtime
questions ("what type is this?", "where is the player?") instead of guessing
from pixels. Nothing is written to game state.

Mechanism: allocate a tiny x64 stub in the target process that sets up the
Windows calling convention and calls one exported function, storing RAX.
A fresh thread runs the stub; we read the result back with ReadProcessMemory.
"""

from __future__ import annotations

import ctypes
import struct
from ctypes import wintypes as w

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenProcess.restype = w.HANDLE
k32.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
k32.VirtualAllocEx.restype = ctypes.c_void_p
k32.VirtualAllocEx.argtypes = [w.HANDLE, ctypes.c_void_p, ctypes.c_size_t, w.DWORD, w.DWORD]
k32.WriteProcessMemory.argtypes = [w.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.ReadProcessMemory.argtypes = [w.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.CreateRemoteThread.restype = w.HANDLE
k32.CreateRemoteThread.argtypes = [w.HANDLE, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD)]
k32.VirtualFreeEx.argtypes = [w.HANDLE, ctypes.c_void_p, ctypes.c_size_t, w.DWORD]

PROCESS_ALL_ACCESS = 0x1F0FFF
MEM_COMMIT_RESERVE = 0x3000
PAGE_EXECUTE_READWRITE = 0x40
PAGE_READWRITE = 0x04

MONO_DLL = r"D:\SteamLibrary\steamapps\common\Autonauts\MonoBleedingEdge\EmbedRuntime\mono-2.0-bdwgc.dll"


# --------------------------------------------------------------------- PE

def pe_exports(path: str) -> dict[str, int]:
    """name -> RVA for every export in a PE file."""
    data = open(path, "rb").read()
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    coff = e_lfanew + 4
    nsect = struct.unpack_from("<H", data, coff + 2)[0]
    opt_size = struct.unpack_from("<H", data, coff + 16)[0]
    opt = coff + 20
    magic = struct.unpack_from("<H", data, opt)[0]
    dd = opt + (112 if magic == 0x20B else 96)
    exp_rva, exp_size = struct.unpack_from("<II", data, dd)

    sec = opt + opt_size
    sections = []
    for i in range(nsect):
        off = sec + i * 40
        vsize, vaddr, rsize, raddr = struct.unpack_from("<IIII", data, off + 8)
        sections.append((vaddr, max(vsize, rsize), raddr))

    def to_off(rva):
        for vaddr, size, raddr in sections:
            if vaddr <= rva < vaddr + size:
                return raddr + (rva - vaddr)
        return None

    out = {}
    n_names = struct.unpack_from("<I", data, to_off(exp_rva) + 24)[0]
    names_rva = struct.unpack_from("<I", data, to_off(exp_rva) + 32)[0]
    ords_rva = struct.unpack_from("<I", data, to_off(exp_rva) + 36)[0]
    for i in range(n_names):
        name_rva = struct.unpack_from("<I", data, to_off(names_rva) + i * 4)[0]
        name_off = to_off(name_rva)
        end = data.index(b"\x00", name_off)
        name = data[name_off:end].decode("ascii")
        ordinal = struct.unpack_from("<H", data, to_off(ords_rva) + i * 2)[0]
        func_rva = struct.unpack_from("<I", data, to_off(exp_rva) + 28)[0]
        out[name] = struct.unpack_from("<I", data, to_off(func_rva) + ordinal * 4)[0]
    return out


def module_base(pid: int, name: str) -> int:
    import ctypes.wintypes as ww
    ps = ctypes.WinDLL("psapi")
    ps.GetModuleBaseNameW.argtypes = [ww.HANDLE, ww.HMODULE, ww.LPWSTR, ww.DWORD]
    ps.EnumProcessModulesEx.argtypes = [ww.HANDLE, ctypes.c_void_p, ww.DWORD, ctypes.POINTER(ww.DWORD), ww.DWORD]
    h = k32.OpenProcess(0x0410, False, pid)
    buf = (ctypes.c_void_p * 2048)()
    need = w.DWORD()
    ps.EnumProcessModulesEx(h, ctypes.byref(buf), ctypes.sizeof(buf), ctypes.byref(need), 3)
    for i in range(need.value // ctypes.sizeof(ctypes.c_void_p)):
        b = ctypes.create_unicode_buffer(512)
        ps.GetModuleBaseNameW(h, buf[i], b, 512)
        if b.value.lower() == name.lower():
            k32.CloseHandle(h)
            return buf[i]
    k32.CloseHandle(h)
    raise RuntimeError(f"module {name} not found")


# -------------------------------------------------------------------- stub

def build_stub(fn: int, args: list[int], result_addr: int, attach: int | None) -> bytes:
    """x64 stub: optionally mono_thread_attach(domain), then fn(a0..a3), store rax."""
    code = bytearray()
    code += b"\x48\x83\xEC\x28"                      # sub rsp, 0x28
    if attach:
        code += b"\x48\xB9" + struct.pack("<Q", attach)   # mov rcx, domain
        code += b"\x48\xB8" + struct.pack("<Q", MONO["mono_thread_attach"])
        code += b"\xFF\xD0"                               # call rax
    a = (args + [0, 0, 0, 0])[:4]
    for reg, val in zip((b"\x48\xB9", b"\x48\xBA", b"\x49\xB8", b"\x49\xB9"), a):
        code += reg + struct.pack("<Q", val)
    code += b"\x48\xB8" + struct.pack("<Q", fn)      # mov rax, fn
    code += b"\xFF\xD0"                              # call rax
    code += b"\x48\xA3" + struct.pack("<Q", result_addr)  # mov [result], rax
    code += b"\x48\x83\xC4\x28"                      # add rsp, 0x28
    code += b"\xC3"                                  # ret
    return bytes(code)


W_CMD, W_STATUS, W_FN = 0x00, 0x04, 0x08
W_ARGS = 0x10            # four qwords: 0x10, 0x18, 0x20, 0x28
W_RESULT = 0x30
W_CODE = 0x100


def build_worker(page: int, domain: int, attach: int) -> bytes:
    """x64 worker loop: attach to Mono once, then service call requests forever.

    A single long-lived thread avoids the churn (and crashes) of creating a new
    Mono-attached thread for every single call.
    """
    code = bytearray()

    def sub_rsp(n):
        code.extend(b"\x48\x83\xEC" + bytes([n]))

    def add_rsp(n):
        code.extend(b"\x48\x83\xC4" + bytes([n]))

    code += b"\x53"                                   # push rbx
    code += b"\x48\x89\xCB"                           # mov rbx, rcx  (page)
    sub_rsp(0x20)                                     # shadow space
    code += b"\x48\xB9" + struct.pack("<Q", domain)    # mov rcx, domain
    code += b"\x48\xB8" + struct.pack("<Q", attach)    # mov rax, mono_thread_attach
    code += b"\xFF\xD0"                               # call rax
    code += b"\xC7\x43\x04\x01\x00\x00\x00"           # mov dword [rbx+4], 1  (ready)

    loop_at = len(code)
    code += b"\x90"                                   # nop (jump target)
    code += b"\x8B\x03"                               # mov eax, [rbx]
    code += b"\x85\xC0"                               # test eax, eax
    back = loop_at - (len(code) + 2)
    code += b"\x74" + struct.pack("<b", back)          # je loop

    code += b"\xC7\x03\x00\x00\x00\x00"               # mov dword [rbx], 0
    code += b"\x48\x8B\x43\x08"                       # mov rax, [rbx+8]
    code += b"\x48\x8B\x4B\x10"                       # mov rcx, [rbx+0x10]
    code += b"\x48\x8B\x53\x18"                       # mov rdx, [rbx+0x18]
    code += b"\x4C\x8B\x43\x20"                       # mov r8,  [rbx+0x20]
    code += b"\x4C\x8B\x4B\x28"                       # mov r9,  [rbx+0x28]
    sub_rsp(0x20)
    code += b"\xFF\xD0"                               # call rax
    add_rsp(0x20)
    code += b"\x48\x89\x43\x30"                       # mov [rbx+0x30], rax
    code += b"\xC7\x43\x04\x02\x00\x00\x00"           # mov dword [rbx+4], 2  (done)
    jmp_at = len(code)
    code += b"\xE9\x00\x00\x00\x00"                    # jmp loop
    struct.pack_into("<i", code, jmp_at + 1, loop_at - (jmp_at + 5))
    return bytes(code)


MONO: dict[str, int] = {}


def find_pid(image_name: str = "Autonauts.exe") -> int:
    """Look up the game's current PID (it changes when Steam relaunches it)."""
    import subprocess
    out = subprocess.run(
        ["tasklist", "/FI", f"IMAGENAME eq {image_name}", "/FO", "CSV", "/NH"],
        capture_output=True, text=True,
    ).stdout.strip()
    if not out or "No tasks" in out:
        raise RuntimeError(f"{image_name} is not running")
    return int(out.split(",")[1].strip('"'))


class Mono:
    def __init__(self, pid: int, dll_path: str = MONO_DLL):
        self.pid = pid
        self.h = k32.OpenProcess(PROCESS_ALL_ACCESS, False, pid)
        if not self.h:
            raise RuntimeError(f"OpenProcess failed: {ctypes.get_last_error()}")
        base = module_base(pid, "mono-2.0-bdwgc.dll")
        exp = pe_exports(dll_path)
        MONO.clear()
        MONO.update({k: base + v for k, v in exp.items()})
        self.base = base
        self.domain = 0

    def addr(self, name: str) -> int:
        if name not in MONO:
            raise KeyError(name)
        return MONO[name]

    def alloc(self, size: int = 0x1000) -> int:
        p = k32.VirtualAllocEx(self.h, None, size, MEM_COMMIT_RESERVE, PAGE_EXECUTE_READWRITE)
        if not p:
            raise RuntimeError("VirtualAllocEx failed")
        return p

    def free(self, p: int) -> None:
        k32.VirtualFreeEx(self.h, p, 0, 0x8000)

    def read(self, addr: int, size: int) -> bytes:
        buf = ctypes.create_string_buffer(size)
        got = ctypes.c_size_t()
        if not k32.ReadProcessMemory(self.h, addr, buf, size, ctypes.byref(got)):
            raise RuntimeError(f"ReadProcessMemory failed at 0x{addr:X}")
        return buf.raw[: got.value]

    def read_i64(self, addr: int) -> int:
        return struct.unpack("<q", self.read(addr, 8))[0]

    def read_u32(self, addr: int) -> int:
        return struct.unpack("<I", self.read(addr, 4))[0]

    def write(self, addr: int, data: bytes) -> None:
        got = ctypes.c_size_t()
        if not k32.WriteProcessMemory(self.h, addr, data, len(data), ctypes.byref(got)):
            raise RuntimeError("WriteProcessMemory failed")

    def call(self, name_or_addr, *args: int, timeout: float = 5.0) -> int:
        if getattr(self, "_worker", None):
            return self.rcall(name_or_addr, *args, timeout=timeout)
        fn = self.addr(name_or_addr) if isinstance(name_or_addr, str) else name_or_addr
        page = self.alloc()
        try:
            result_addr = page + 0x800
            stub = build_stub(fn, list(args), result_addr, self.domain or None)
            self.write(page, stub)
            self.write(result_addr, b"\x00" * 8)
            tid = w.DWORD()
            th = k32.CreateRemoteThread(self.h, None, 0, page, None, 0, ctypes.byref(tid))
            if not th:
                raise RuntimeError(f"CreateRemoteThread failed: {ctypes.get_last_error()}")
            k32.WaitForSingleObject(th, int(timeout * 1000))
            code = w.DWORD()
            k32.GetExitCodeThread(th, ctypes.byref(code))
            k32.CloseHandle(th)
            return self.read_i64(result_addr)
        finally:
            self.free(page)

    # ---------------------------------------------------------- worker thread
    def start_worker(self, timeout: float = 5.0) -> None:
        """Spin up the persistent call thread. Call once per process lifetime."""
        if getattr(self, "_worker", None):
            return
        page = self.alloc(0x2000)
        self.write(page, b"\x00" * 0x2000)
        code = build_worker(page, self.domain, self.addr("mono_thread_attach"))
        self.write(page + W_CODE, code)
        tid = w.DWORD()
        th = k32.CreateRemoteThread(
            self.h, None, 0, page + W_CODE, page, 0, ctypes.byref(tid)
        )
        if not th:
            raise RuntimeError(f"worker thread failed: {ctypes.get_last_error()}")
        k32.CloseHandle(th)
        self._worker = page
        deadline = 0
        while self.read_u32(page + W_STATUS) != 1:
            import time

            time.sleep(0.002)
            deadline += 1
            if deadline > timeout / 0.002:
                raise RuntimeError("worker did not become ready")

    def rcall(self, name_or_addr, *args: int, timeout: float = 5.0):
        """Invoke a Mono export on the persistent worker thread."""
        if not getattr(self, "_worker", None):
            self.start_worker()
        page = self._worker
        fn = self.addr(name_or_addr) if isinstance(name_or_addr, str) else name_or_addr
        qw = [fn] + [a & 0xFFFFFFFFFFFFFFFF for a in (list(args) + [0, 0, 0, 0])[:4]]
        self.write(page + W_FN, b"".join(struct.pack("<Q", v) for v in qw))
        self.write(page + W_STATUS, struct.pack("<I", 0))
        self.write(page + W_RESULT, b"\x00" * 8)
        self.write(page + W_CMD, struct.pack("<I", 1))
        import time

        waited = 0.0
        while True:
            if self.read_u32(page + W_STATUS) == 2:
                break
            time.sleep(0.001)
            waited += 0.001
            if waited > timeout:
                raise RuntimeError(f"rcall timeout: {name_or_addr}")
        return self.read_i64(page + W_RESULT)

    def scratch(self) -> int:
        if not getattr(self, "_scratch", None):
            self._scratch = self.alloc(0x2000)
            self.write(self._scratch, b"\x00" * 0x2000)
        return self._scratch

    def put_ptrs(self, off: int, values) -> int:
        base = self.scratch() + off
        self.write(base, b"".join(struct.pack("<Q", v & 0xFFFFFFFFFFFFFFFF) for v in values))
        return base

    def get_ptrs(self, off: int, n: int):
        base = self.scratch() + off
        return list(struct.unpack(f"<{n}q", self.read(base, 8 * n)))

    def write_cstr(self, text: str) -> int:
        p = self.alloc(0x200)
        self.write(p, text.encode("utf-8") + b"\x00")
        return p

    def read_cstr(self, addr: int, maxlen: int = 512) -> str:
        if not addr:
            return ""
        data = self.read(addr, maxlen)
        return data.split(b"\x00", 1)[0].decode("utf-8", "replace")

    def attach(self) -> int:
        self.domain = self.call("mono_get_root_domain") & 0xFFFFFFFFFFFFFFFF
        return self.domain

    def close(self) -> None:
        k32.CloseHandle(self.h)


if __name__ == "__main__":
    import sys
    pid = int(sys.argv[1])
    m = Mono(pid)
    print(f"mono base  0x{m.base:X}")
    print(f"exports    {len(MONO)}")
    dom = m.call("mono_get_root_domain")
    print(f"root domain 0x{dom:X}")
    m.close()
