"""Python side of the in-game bridge.

The bridge assembly (bridge/AutonautsBridge.dll) is compiled against the game's
own DLLs and loaded into the running Mono domain. Every method writes its result
into a raw buffer inside the target process, so no managed object is ever handed
back to Python -- that was the source of earlier GC crashes.
"""

import os

from bot.mono import find_pid, Mono

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRIDGE_DIR = os.path.join(HERE, "bridge")


def _newest_bridge():
    """The game keeps the loaded assembly mapped, so rebuilds get new names."""
    import glob
    hits = glob.glob(os.path.join(BRIDGE_DIR, "AutonautsBridge*.dll"))
    if not hits:
        return os.path.join(BRIDGE_DIR, "AutonautsBridge.dll")
    return max(hits, key=os.path.getmtime)


DLL = _newest_bridge()

BUF_SIZE = 0x400000


class BridgeError(RuntimeError):
    pass


class Bridge:
    def __init__(self, mono=None, dll=DLL):
        self.m = mono or Mono(find_pid())
        self.m.attach()
        self._cstr_cache = {}
        self._buf = None
        self.img = self._load_image(dll)
        self.klass = self._need(
            self.m.call("mono_class_from_name", self.img, self._cstr(""), self._cstr("ABridge")),
            "ABridge class",
        )

    # ---------------------------------------------------------------- setup
    @staticmethod
    def _need(v, what):
        if not v:
            raise BridgeError(f"could not resolve {what}")
        return v

    def _load_image(self, dll):
        path = os.path.abspath(dll)
        if not os.path.exists(dll):
            raise BridgeError(f"bridge assembly missing: {dll}")
        img = self.m.call("mono_image_loaded_full", self._cstr(path), 0)
        if not img:
            asm = self.m.call("mono_domain_assembly_open", self.m.domain, self._cstr(path))
            if asm:
                img = self.m.call("mono_assembly_get_image", asm)
        return self._need(img, f"image for {path}")

    def _cstr(self, text):
        p = self._cstr_cache.get(text)
        if p is None:
            raw = text.encode("utf-8") + b"\x00"
            p = self.m.alloc(max(0x100, len(raw) + 8))
            self.m.write(p, raw)
            self._cstr_cache[text] = p
        return p

    def _mstr(self, text):
        """Managed string, kept alive by a pinned GC handle for the call."""
        s = self.m.call("mono_string_new", self.m.domain, self._cstr(text))
        if not s:
            raise BridgeError("mono_string_new failed")
        h = self.m.call("mono_gchandle_new", s, 1)
        return s, h

    # ---------------------------------------------------------------- calls
    def call(self, method, *args, cap=BUF_SIZE):
        """args: int -> int32, ("i64", n) -> int64, str -> managed string.

        The first two arguments of every bridge method are (long buf, int cap),
        which are supplied automatically.
        """
        if self._buf is None:
            self._buf = self.m.alloc(cap)
        self.m.write(self._buf, b"\x00" * 16)
        self.m.write(self._buf + 16, b"\x00" * 1024)

        s = self.m.scratch()
        ptrs = []
        off = 0x400
        handles = []

        def slot(nbytes, value):
            nonlocal off
            if value < 0:
                value += 1 << (nbytes * 8)
            self.m.write(s + off, value.to_bytes(nbytes, "little"))
            ptrs.append(s + off)
            off += 0x20

        slot(8, self._buf)
        slot(4, cap)
        for a in args:
            if isinstance(a, str):
                ms, h = self._mstr(a)
                handles.append(h)
                slot(8, ms)
            elif isinstance(a, tuple):
                slot(8, a[1])
            elif isinstance(a, float):
                import struct
                slot(4, struct.unpack("<I", struct.pack("<f", a))[0])
            else:
                slot(4, a)

        meth = self._need(
            self.m.call("mono_class_get_method_from_name", self.klass, self._cstr(method), len(ptrs)),
            f"{method}({len(ptrs)} args)",
        )
        self.m.put_ptrs(0x200, ptrs)
        # A valid MonoObject** out-param is mandatory: passing NULL turns any
        # managed exception into a fatal process crash (verified the hard way).
        exc_slot = s + 0x300
        self.m.write(exc_slot, b"\x00" * 8)
        ret = self.m.call("mono_runtime_invoke", meth, 0, s + 0x200, exc_slot)
        if self.m.read_i64(exc_slot):
            raw = self.m.read(self._buf, cap).split(b"\x00")[0].decode("latin-1")
            raise BridgeError(f"managed exception in {method}: {raw[-400:]!r}")

        for h in handles:
            try:
                self.m.call("mono_gchandle_free", h)
            except Exception:
                pass

        raw = self.m.read(self._buf, cap).split(b"\x00")[0].decode("latin-1")
        return ret, raw

    # ------------------------------------------------------------ shortcuts
    def lines(self, method, *args, cap=BUF_SIZE):
        _, raw = self.call(method, *args, cap=cap)
        return [ln for ln in raw.splitlines() if ln]

    def objects(self):
        """[(type, uid, sx, sy, wx, wz, type_id)]"""
        out = []
        for ln in self.lines("DumpScreen"):
            p = ln.split("|")
            if p[0] == "CAM" or len(p) < 6:
                continue
            try:
                out.append((p[0], int(p[1]), int(p[2]), int(p[3]),
                            float(p[4].split(",")[0]), float(p[4].split(",")[1]), int(p[5])))
            except ValueError:
                continue
        return out

    def camera(self):
        for ln in self.lines("DumpScreen"):
            if ln.startswith("CAM|"):
                return ln
        return ""

    def close(self):
        try:
            if self._buf:
                self.m.free(self._buf)
                self._buf = None
            for p in self._cstr_cache.values():
                self.m.free(p)
            self._cstr_cache.clear()
        finally:
            self.m.close()
