"""Allowlist and path configuration for autonauts-screen."""

from __future__ import annotations

import json
import os
from pathlib import Path

from . import win32

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ALLOWLIST = PROJECT_ROOT / "autonauts_allowlist.json"

DEFAULT_CONTENT = {
    "$comment": (
        "autonauts-screen only acts on windows whose executable matches an entry "
        "below. Add other installed copies or builds as extra entries."
    ),
    "version": 1,
    "windows": [
        {
            "name": "Autonauts",
            "exe": "Autonauts.exe",
            "title_contains": "Autonauts",
            "exe_path_contains": None,
        }
    ],
}


def allowlist_path() -> Path:
    override = os.environ.get("AUTONAUTS_ALLOWLIST_PATH")
    return Path(override) if override else DEFAULT_ALLOWLIST


def load_allowlist() -> tuple[list[dict], str | None]:
    """Return (entries, error). Creates the default file on first run."""
    path = allowlist_path()
    if not path.exists():
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(DEFAULT_CONTENT, indent=2) + "\n", encoding="utf-8")
        except OSError as exc:
            return list(DEFAULT_CONTENT["windows"]), f"could not write {path}: {exc}"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return [], f"could not read {path}: {exc}"
    entries = data.get("windows") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        return [], f"{path} has no 'windows' list"
    cleaned = []
    for entry in entries:
        if not isinstance(entry, dict) or not entry.get("exe"):
            continue
        cleaned.append(
            {
                "name": str(entry.get("name") or entry["exe"]),
                "exe": str(entry["exe"]).replace("/", "\\").rsplit("\\", 1)[-1],
                "title_contains": entry.get("title_contains") or None,
                "exe_path_contains": entry.get("exe_path_contains") or None,
            }
        )
    return cleaned, None


def _matches(window: win32.WindowInfo, entry: dict) -> bool:
    if window.exe_name.lower() != entry["exe"].lower():
        return False
    if entry["title_contains"]:
        if entry["title_contains"].lower() not in window.title.lower():
            return False
    if entry["exe_path_contains"]:
        if entry["exe_path_contains"].lower() not in window.exe.lower():
            return False
    return True


def find_target(entries: list[dict]) -> tuple[win32.WindowInfo | None, list[str]]:
    """Pick the best allowlisted window; also report why others were skipped."""
    problems: list[str] = []
    windows = win32.list_windows()
    if not windows:
        problems.append("no visible top-level windows found")
    candidates: list[win32.WindowInfo] = []
    for entry in entries:
        hits = [w for w in windows if _matches(w, entry)]
        if not hits:
            problems.append(f"no window for {entry['exe']} ({entry['name']})")
        candidates.extend(hits)

    if not candidates:
        return None, problems

    def rank(window: win32.WindowInfo):
        left, top, right, bottom = window.rect()
        area = max(0, right - left) * max(0, bottom - top)
        return (not window.minimized, not window.cloaked, area)

    return max(candidates, key=rank), problems
