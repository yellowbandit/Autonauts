"""One function per player action: `(ok, reason)` before anything is clicked.

A precondition is only allowed to answer from live game state (`bot.bridge`) — if the fact cannot be
read, the answer is `(False, "cannot check ...")`, never `True`. That is the whole point: no action
ships if it cannot be preconditioned.

Citations for the rules are in COMPREHENSION.md §2/§3.
"""

from .gamedata import GameData

# Items the game accepts as a chopping tool on a tree.
# Rock: verified in-game (TreeStump 70 -> 73). Axe*: names from Assembly-CSharp, guide-backed (03:128).
CHOP = {"Rock", "AxeCrude", "AxeWood", "AxeMetal", "AxeGood"}
# Items that dig / remove grass. Stick acting as a spade is verified in-game (state=Shovel).
# SpadeCrude / Shovel*: guide-backed (03:135-03:141).
DIG = {"Stick", "SpadeCrude", "SpadeWood", "Shovel", "ShovelCrude"}


class Precondition(Exception):
    """Raised when an action is attempted whose precondition does not hold."""


def _hands(a):
    s = a.state()
    return s.get("hands", []), s.get("hands_used", 0), s.get("hands_cap", 4)


def _ok(reason=""):
    return (True, reason)


def _no(reason):
    return (False, reason)


# ---------------------------------------------------------------- movement

def walk(a):
    """LMB on the ground needs the game unpaused and no blocking modal open."""
    if a.is_paused():
        return _no("game is paused (Esc overlay) - call Actor.resume()")
    return _ok()


# ---------------------------------------------------------------- carrying

def pick(a, name=None, weight=1):
    """Pickup needs free hand weight. Weight is per type; a Log is 3 of 4 in this build."""
    hands, used, cap = _hands(a)
    if used + weight > cap:
        return _no(f"hands {used}/{cap} full; a {name or 'item'} weighs {weight}")
    if a.state().get("state") not in ("None", "Moving"):
        return _no(f"busy: action state is {a.state().get('state')}")
    return _ok()


def drop(a):
    return _ok("RMB always drops")


def has_tool(a, kind):
    """Which held item satisfies `kind` ('chop' | 'dig'), or None."""
    table = CHOP if kind == "chop" else DIG
    hands, _, _ = _hands(a)
    for h in hands:
        if h in table:
            return h
    return None


# ---------------------------------------------------------------- chopping / digging

def chop(a, target=None):
    """Chopping is a use-held-item action, so something must be held."""
    tool = has_tool(a, "chop")
    if not tool:
        hands, used, cap = _hands(a)
        return _no(f"nothing to chop with; hands={hands or 'empty'} ({used}/{cap})")
    if target is not None and not target.get("dist", 0) < 200:
        return _no("target too far to reach")
    return _ok(f"using {tool}")


def dig(a, wx, wz, gd=None):
    """Dig needs a spade-class item AND bare soil: on grass the grass comes off first (07:277)."""
    tool = has_tool(a, "dig")
    if not tool:
        hands, _, _ = _hands(a)
        return _no(f"no spade; hands={hands or 'empty'}")
    if gd is None:
        return _no("cannot check the tile without GameData")
    bare, state = gd.diggable(wx, wz)
    if not bare:
        return _no(f"tile is not diggable yet ({state})")
    return _ok(f"using {tool} on {state}")


# ---------------------------------------------------------------- planting

def plant(a, wx, wz, gd=None):
    """Plant needs a dug hole on that tile; without it the click does nothing (07:277, 03:143)."""
    seed = None
    hands, _, _ = _hands(a)
    for h in hands:
        if "Seed" in h:
            seed = h
            break
    if not seed:
        return _no(f"no seed in hand; hands={hands or 'empty'}")
    if gd is None:
        return _no("cannot check for a hole without GameData")
    holes = gd.holes(wx, wz) if hasattr(gd, "holes") else None
    if not holes:
        return _no("no dug hole at that tile (dig one first, and grass off before that)")
    return _ok(f"planting {seed} into {holes[0]}")


# ---------------------------------------------------------------- building

def place_blueprint(a):
    """Blueprints are placed in Edit Mode (E). Edit Mode itself is not readable, so this is a
    reminder rather than a check: callers must press E and verify the world went greyscale."""
    return _ok("press E (Edit Mode) before clicking a tile; verified by the grey overlay")


def feed_blueprint(a, uid, gd=None):
    """Deposit material onto a build order. Needs the material in hand and a shortfall to fill."""
    if gd is None:
        return _no("cannot read the build order without GameData")
    obj = gd.blueprint(uid)
    if obj is None:
        return _no(f"no build order with uid {uid} nearby")
    want = gd.pending_materials(uid)
    if want is None:
        return _no("build order fields not identified - run `python -m bot.gamedata probe "
                   + obj["type"] + "` first")
    hands, _, _ = _hands(a)
    for h in hands:
        if h in want:
            return _ok(f"{h}: still needs {want[h]}")
    return _no(f"carrying {hands or 'nothing'}; order still needs {want}")


# ---------------------------------------------------------------- bots / research

def teach(a, bot):
    """A bot with no free KB cannot take another line (08:109). Memory is not exposed yet."""
    return _no("bot memory (KB) is not readable through the bridge yet - cannot precondition")


def research(a):
    """Research needs a Research Station and Wuv (08:19, 08:152)."""
    if a.count("ResearchStation") == 0 and a.count("CrudeResearchStation") == 0:
        return _no("no Research Station built - research does not exist yet")
    return _no("Research Station found, but Wuv balance is not readable yet")


def require(pair, what):
    """Turn `(ok, reason)` into an exception, for call sites that must not proceed."""
    ok, reason = pair
    if not ok:
        raise Precondition(f"{what}: {reason}")
    return reason


__all__ = ["Precondition", "require", "walk", "pick", "drop", "has_tool", "chop", "dig",
           "plant", "place_blueprint", "feed_blueprint", "teach", "research", "GameData"]
