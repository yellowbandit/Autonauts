"""Hash-chained action log (every call, refusals included)."""

from __future__ import annotations

import hashlib
import json
import os
import sys
import threading
import time
from pathlib import Path

LOG_DIR = Path(os.environ.get("USERPROFILE") or str(Path.home())) / ".autonauts-screen"
LOG_FILE = LOG_DIR / "actions.jsonl"

_lock = threading.Lock()
_last_hash = ""
_last_n = 0
_loaded = False


def _canonical(payload) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def _digest(prev: str, record: dict) -> str:
    return hashlib.sha256((prev + _canonical(record)).encode("utf-8")).hexdigest()


def _read_tail() -> tuple[str, int]:
    """Return (last hash, last sequence number) without loading the file."""
    if not LOG_FILE.exists():
        return "", 0
    with LOG_FILE.open("rb") as handle:
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        chunk = min(size, 8192)
        handle.seek(size - chunk)
        data = handle.read(chunk).decode("utf-8", "replace")
    lines = [line for line in data.splitlines() if line.strip()]
    if not lines:
        return "", 0
    try:
        record = json.loads(lines[-1])
    except ValueError:
        return "", 0
    return record.get("hash", ""), int(record.get("n", 0))


def log_action(tool: str, args: dict, ok: bool, error: str | None = None,
               summary: str | None = None) -> None:
    global _last_hash, _last_n, _loaded
    with _lock:
        try:
            if not _loaded:
                _last_hash, _last_n = _read_tail()
                _loaded = True
            LOG_DIR.mkdir(parents=True, exist_ok=True)
            record = {
                "n": _last_n + 1,
                "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                "tool": tool,
                "args": args,
                "ok": ok,
            }
            if error:
                record["error"] = error
            if summary:
                record["summary"] = summary
            record["prev"] = _last_hash
            record["hash"] = _digest(_last_hash, record)
            with LOG_FILE.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, default=str) + "\n")
            _last_hash = record["hash"]
            _last_n = record["n"]
        except OSError as exc:
            print(f"autonauts-screen: log write failed: {exc}", file=sys.stderr)


def verify_log() -> tuple[bool, int, str | None]:
    if not LOG_FILE.exists():
        return True, 0, None
    prev = ""
    count = 0
    try:
        with LOG_FILE.open("r", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                record = json.loads(line)
                stored = record.pop("hash", "")
                if record.get("prev", "") != prev:
                    return False, count, f"chain break before entry {count + 1}"
                if _digest(prev, record) != stored:
                    return False, count, f"bad hash at entry {count + 1}"
                prev = stored
                count += 1
    except (OSError, ValueError) as exc:
        return False, count, str(exc)
    return True, count, None
