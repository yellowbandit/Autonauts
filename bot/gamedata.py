"""Facts read out of the running game, not out of a wiki.

The rule this module exists to enforce: an action may only run if the game itself can be asked
whether its precondition holds. Everything here is a thin, cached query over `bot.bridge`; nothing
writes to the game.

Cache file: `gamedata.json` at the repo root. Delete it to re-probe.

    python -m bot.gamedata             # show what is cached and what is still unknown
    python -m bot.gamedata probe Workbench   # dump + cache the fields of one live type
"""

import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE_PATH = os.path.join(ROOT, "gamedata.json")

# Field names by which build orders are known to expose their material lists.
# Matching is case-insensitive substring, in priority order.
_REQ_HINTS = ("requir", "need", "cost", "ingredient", "build", "part", "input")
_HAVE_HINTS = ("progress", "have", "current", "filled", "deliver", "stored")


class GameData:
    def __init__(self, actor, cache_path=CACHE_PATH):
        self.a = actor
        self.b = actor.b
        self.path = cache_path
        self.data = {"fields": {}, "objects": {}}
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as fh:
                    self.data = json.load(fh)
            except (OSError, ValueError):
                pass
        self.data.setdefault("fields", {})
        self.data.setdefault("objects", {})

    # ---------------- persistence ----------------

    def save(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump(self.data, fh, indent=1, sort_keys=True)

    # ---------------- raw reads ----------------

    def _fields_raw(self, type_name):
        return self.b.lines("Fields", ("i64", self.b._cstr(type_name)))

    def field_map(self, type_name):
        """{fieldName: valueText} for the first live instance of `type_name`.

        `Fields` emits `CSType|fieldName|value`, and inherited fields arrive with a `^` prefix.
        """
        key = type_name
        if key in self.data["fields"] and self.data["fields"][key].get("map"):
            return self.data["fields"][key]["map"]
        rows = self._fields_raw(type_name)
        out = {}
        for ln in rows:
            p = ln.split("|")
            if len(p) < 2:
                continue
            out[p[1].lstrip("^")] = "|".join(p[2:])
        if out:
            self.data["fields"][key] = {"map": out, "at": time.time()}
            self.save()
        return out

    def field_types(self, type_name):
        """{fieldName: declaringType} — same rows as field_map, first column."""
        out = {}
        for ln in self._fields_raw(type_name):
            p = ln.split("|")
            if len(p) >= 2:
                out[p[1].lstrip("^")] = p[0]
        return out

    # ---------------- blueprints / build orders ----------------

    def blueprint(self, uid, radius=400.0):
        """The live object with this uid: {'type','wx','wz','dist'} or None."""
        for name in self._candidate_types():
            for row in self.a.near(name, radius):
                if row["uid"] == int(uid):
                    return row
        return None

    def _candidate_types(self):
        return ["Workbench", "BotAssemblyUnit", "FlooringCrude", "Crate", "Storage",
                "ChoppingBlock", "Pallet", "Sign"]

    def requirements(self, uid):
        """Parse a build order's material list.

        Returns {'type':str, 'required':{mat:n}, 'have':{mat:n}, 'field':name} or None when the
        field names cannot be identified — callers must treat None as "cannot precondition".
        """
        obj = self.blueprint(uid)
        if obj is None:
            return None
        fm = self.field_map(obj["type"])
        req_name = _pick(fm, _REQ_HINTS)
        if req_name is None:
            return None
        have_name = _pick(fm, _HAVE_HINTS, exclude=req_name)
        return {
            "type": obj["type"],
            "uid": int(uid),
            "field": req_name,
            "required": _parse_counts(fm[req_name]),
            "have": _parse_counts(fm[have_name]) if have_name else {},
        }

    def pending_materials(self, uid):
        """{material: still_needed} or None if unknown."""
        r = self.requirements(uid)
        if r is None:
            return None
        out = {}
        for mat, need in r["required"].items():
            have = r["have"].get(mat, 0)
            if need > have:
                out[mat] = need - have
        return out

    # ---------------- soil / holes ----------------

    def soil_rows(self, radius=40.0):
        return self.a.near("Soil", radius)

    def diggable(self, wx, wz, tol=2.0):
        """True when there is bare soil (not grass) at that tile — the prerequisite for a hole."""
        for row in self.soil_rows(120.0):
            if abs(row["wx"] - wx) <= tol and abs(row["wz"] - wz) <= tol:
                fm = self.field_map("Soil")
                state = " ".join(v for k, v in fm.items() if "state" in k.lower())
                return ("grass" not in state.lower(), state)
        return (False, "no Soil instance at that tile")

    def holes(self, wx, wz, radius=120.0, tol=1.5):
        """Soil instances on that tile whose state reads as a dug hole.

        Caveat: `Fields` reports the FIRST instance of a type, so per-instance soil state is only
        approximated here. Treat a hit as "a hole probably exists", a miss as "definitely not".
        """
        out = []
        fm = self.field_map("Soil")
        state = " ".join(v for k, v in fm.items() if "state" in k.lower()).lower()
        if "hole" not in state and "dug" not in state:
            return out
        for row in self.soil_rows(radius):
            if abs(row["wx"] - wx) <= tol and abs(row["wz"] - wz) <= tol:
                out.append(row)
        return out

    # ---------------- tools ----------------

    def action_names(self, type_name):
        """The verbs an Actionable accepts (`Actionable.m_ActionNames`), as text."""
        fm = self.field_map(type_name)
        for k, v in fm.items():
            if "actionname" in k.lower():
                return v
        return None

    def tool_for(self, target_type):
        """Which held item the game will accept on this target, from its own action table."""
        verbs = self.action_names(target_type)
        if not verbs:
            return None
        low = verbs.lower()
        if "chop" in low or "axe" in low:
            return "AxeCrude"
        if "dig" in low or "shovel" in low or "spade" in low:
            return "SpadeCrude"
        return None


def _pick(fm, hints, exclude=None):
    for hint in hints:
        for name in fm:
            if exclude and name == exclude:
                continue
            if hint in name.lower():
                return name
    return None


def _parse_counts(text):
    """`[n=2,Log,Log]` -> {'Log': 2}; `{a=1;b=2}` -> {'a':1,'b':2}. Unknown shapes -> {}."""
    out = {}
    if not text:
        return out
    txt = text.strip()
    if txt.startswith("[") and txt.endswith("]"):
        for part in txt[1:-1].split(","):
            part = part.strip()
            if not part or part.startswith("n="):
                continue
            key = part.split("(")[0].strip()
            out[key] = out.get(key, 0) + 1
    elif txt.startswith("{") and txt.endswith("}"):
        for part in txt[1:-1].split(";"):
            if "=" in part:
                k, v = part.split("=", 1)
                try:
                    out[k.strip()] = int(v)
                except ValueError:
                    pass
    return out


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 2 and sys.argv[1] == "probe":
        from bot.act import Actor

        a = Actor()
        try:
            a.resume()
            gd = GameData(a)
            name = sys.argv[2]
            print(name, "->", len(gd.field_map(name)), "fields")
            for k, v in gd.field_map(name).items():
                print(f"  {k} = {v[:120]}")
        finally:
            a.close()
    else:
        p = CACHE_PATH
        print(p, "exists" if os.path.exists(p) else "missing")
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as fh:
                d = json.load(fh)
            print("cached types:", ", ".join(sorted(d.get("fields", {}))) or "(none)")
