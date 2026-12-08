STOP. Before you write, edit or run one more line of bot code, you are going to learn this game properly.

You have been burning sessions guessing at rules — trying to chop a tree with nothing in hand, trying to plant
an acorn with no hole dug, trying to feed a blueprint with the wrong gesture. None of those are engine bugs.
They are you not knowing the game's preconditions. Somebody has now put the actual documentation on this
machine. Read it.

---

## 0. The library (all of it, before anything else)

`H:\OPEN CODE WOW CHAT\Reference\autonauts\`

| File | Size | What it is |
|---|---|---|
| `00-README-START-HERE.md` | 5 KB | Index, PC-vs-console warning, reading order, stage skeleton |
| `01`…`06-trueachievements-page-*.md` | 1–45 KB | Step-by-step progression: overview, general hints, Stage 1&2, 3&4, 5&6, 7&8 |
| `07-trueachievements-ALL-PAGES-combined.md` | 131 KB / 3133 lines | The same six pages in one file |
| `08-steam-comprehensive-guide.md` | 40 KB | Systems: bot scripting in depth, Wuv, structures vs objects, signs, building tips, storage, organisation |
| `09-fandom-how-to-play-pc-controls.md` | 3 KB | Full PC keyboard/mouse control list |
| `images/` | 47 files | All screenshots, referenced inline |

Read `07` and `08` end to end. Not skimmed, not "I get the idea". These are the two files that decide whether
you stop wasting my time. `08` is the only source that explains *why* bots behave the way they do; `07` is the
only source that gives the literal, ordered build order for each stage.

**The player is on PC.** Files `01`–`07` were written for Xbox, so every control in them is a controller
button. `cn_A` = left mouse, `cn_B` = right mouse, `cn_X` = Ctrl+click, `cn_LS`/`cn_RS` = mouse drags, the
D-pad has no PC equivalent. Never tell me to press `cn_down`. Real PC keys are in `09`.

---

## 1. First deliverable — `COMPREHENSION.md`

Do not start it until you have read everything. It must contain these seven sections, and **every claim carries a
citation in the form `file:line`**. An answer with no citation counts as not read.

1. **PC controls.** Table of key → action, built from `09`, cross-checked against `NOTES.md` §1. Flag every
   disagreement between the two.
2. **Action → precondition matrix.** Every player action you can and cannot currently do in this save:
   walk, pick up, drop, craft a crude tool, chop a tree, dig, plant a seed, place a blueprint, feed a blueprint,
   place a finished structure, store an item, take a tool from a crate, research, teach a bot. For each: what must
   be true first (item in hand, hole dug, station built, research done), and the exact symptom when it is not.
3. **"Cannot do without X" guard list.** 12–15 hard rules, one line each. Starting points to confirm or correct
   from the sources:
   - empty hands → cannot chop; something in hand becomes the tool (your own log says a `Rock` chopped a tree)
   - no axe / no crude tool → no chopping; no spade → no digging
   - grass on the tile → you must remove the grass with a crude spade **before** you can dig a hole
   - no dug hole → planting an acorn does nothing
   - no workbench / no station → cannot craft the tier above crude
   - blueprint with missing materials → stays a ghost, forever
   - hands full (one Log is weight 3 of a capacity of 4) → pickup does nothing
   - no Research Station or no Wuv → no research, so no new tech
   - bot with no recorded lines or no free memory → does nothing, whatever you press
   - item stored in a crate → a Sign resets and the bots using its area stop working
4. **Recipe chains T1–T7** for food, housing, clothing, toys, medicine, books, art — copied from `02`, kept as
   tables.
5. **Stage gates 1–8.** For each: the research that unlocks it, the plan that gates it, the colonist need tier.
6. **Bot scripting model.** Memory in KB per line/loop, loops and their conditions, advance-on-fail, zones and
   signs, bots can do anything the player can *except* teach other bots. From `08`.
7. **Source-of-truth table.** Every claim tagged `[V]` verified in-game, `[G]` guide-only, `[?]` unknown.

---

## 2. Then reconcile `NOTES.md` against the library

`NOTES.md` is good — the `[V]`/`[G]` discipline is right. Keep it. But it now contains things that contradict the
sources, and any contradiction left unresolved is a bug waiting to be written. Resolve these six explicitly,
with a test if the sources disagree with a `[V]`:

1. **Axe recipe.** `NOTES.md` §2 (first-hour order) says hold a stick, click a stone, and a popup crafts a
   Crude Axe. The later "Known recipes (read from the in-game recipe bar)" block says
   "Crude Axe = Workbench + 1 Rock + 1 Stick (must be crafted AT a workbench)". Which is it? Test it, mark `[V]`.
2. **Blueprint delivery gesture.** `NOTES.md` says RMB next to a ghost does nothing and calls delivery "unknown".
   The wiki says RMB "drops or deposits items, and hands items to bots or colonists"; the Steam guide says you
   "bring the materials to it". Your own `[V]` law says LMB with an item in hand = "use held item on target".
   Ranked hypotheses to test in order: (a) hold the Log, LMB the ghost; (b) hold the Log, LMB the *ingredient row*
   in the ghost's panel; (c) RMB onto the ghost's centre tile. One of these is right — log which, `[V]`.
3. **Planting.** `03-trueachievements-page-3-stage-1-2.md` line 143 answers your stuck objective: on grass you
   use a crude spade to remove the grass first, then dig a hole, then plant the acorn. Your notes say
   "clicking ground with a TreeSeed does nothing".
   It wasn't nothing — it was a missing hole. Correct `NOTES.md` §5 and close that open question.
4. **WASD.** Notes say WASD pans the camera, not the character. Confirm against `09` and keep whichever is `[V]`.
5. **Whistle.** Notes: Space = freeze bots. Wiki: Space blows the whistle to get bots' attention, and click-drag
   selects a team. Reconcile.
6. **2019 recipes.** `NOTES.md` §3 is from a 2019 wiki and flags itself as possibly stale. Treat every recipe
   there as `[G?]` and prefer: the in-game recipe bar / Autonautopedia (`Tab`), or better, the actual game data
   through the bridge (see §4).

---

## 3. The trap you keep falling into

Your loop is *click and see what happens*. That is why a session can end with `TreeStump: 70 -> 73` and still no
plan completed. Replace it with: **check precondition → act → verify world state changed.** You already have
everything needed for that — `bot/bridge.py` exposes `State` (hands, hands_cap, energy, action state),
`CountP`, `NearP`, `Fields`, `Methods`, `CallOne`. There is no excuse for an action whose precondition you did not
read first.

Concretely: before any chop, ask the bridge what is in hand and whether the target type is choppable with it.
Before any plant, ask whether a `Hole` exists at the target tile. Before any blueprint feed, ask what the ghost
still wants. If the check fails, log the refusal reason and pick a different goal — never click blind and hope.

Write `bot/preconditions.py` with one function per action returning `(ok: bool, reason: str)`, and make every new
action go through it. First violation found = the code that skipped it.

---

## 4. Stop screen-reading what the game will tell you directly

You have `names.txt` (15,678 identifiers), `bridge/AutonautsBridge.cs`, and `Methods/Fields/CallOne`. That means
you can enumerate the real recipe list, the real tool→target mapping, and the real blueprint requirements from
the live game objects instead of cropping screenshots (`shots/38_recipe.png`) or trusting a 2019 wiki. Do that.

Build one module — `bot/gamedata.py` — that answers, from the game itself:
`recipes_for(item)`, `ingredients_of(blueprint_uid)`, `tool_for(target_type)`, `station_for(item)`.
Then `COMPREHENSION.md` §2 and §4 become *derived from the game*, not from prose, and future patches can't lie to
you. Cache it to JSON so a run costs nothing after the first.

---

## 5. Repository hygiene (do this before any new feature)

- `bot/act.py` is modified and uncommitted. Commit or stash it **first**, so the next diff is reviewable.
- 79 `probe_*.py` files sit in the repo root and 131 files in `shots/`. Move probes to `probes/` with a single
  `run_probe.py` runner; add `shots/`, `probes/__pycache__/` and `*.scratch.py` to `.gitignore`. Keep a handful of
  screenshots that document a `[V]` finding, referenced from `NOTES.md`, and delete the rest.
- `NOTES.md` structure to adopt: **LAWS** (things the game will not let you do), **VERIFIED [V]**, **GUIDE [G]**,
  **OPEN QUESTIONS**, **SESSION LOG**. That way the next session reads laws first, not archaeology.
- Anything you learn from now on goes into `NOTES.md` the same turn you learn it, with how you verified it.

---

## 6. Only after all of that — the plan

`PLAN-next.md`, for the objective you are actually stuck on: Academy plan **My First Forestry** (chop 3, dig 3,
plant 3), then the Stage 1 research chain. Each step gets: precondition, action, expected bridge-observable
change, and what to do if it doesn't change. No step may assume an ability you have not marked `[V]`.

---

## Rules of engagement

- Never state a game mechanic without `[V]` or a `file:line` citation. "I think" is not a mechanic.
- If a source contradicts a `[V]` fact, stop and tell me — don't silently pick one.
- If an action cannot be preconditioned, don't ship the action.
- Change one variable per experiment, like the `[V]` log already does.
- Don't touch `bot/act.py`'s public behaviour until `preconditions.py` exists and all current callers use it.

## Definition of done for this turn

`COMPREHENSION.md` (7 cited sections), six reconciled `NOTES.md` conflicts, `bot/preconditions.py`,
`bot/gamedata.py`, `PLAN-next.md`, the repo cleaned up — and then a ten-line summary titled
**"What I believed that was wrong"**, naming the specific assumptions that cost the last few sessions.
