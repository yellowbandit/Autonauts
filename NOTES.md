# Autonauts — agent memory

Read in this order: **LAWS** (things the game will not let you do) → **OPEN QUESTIONS** → the rest.
Full derivations with `file:line` citations live in `COMPREHENSION.md`; the current objective lives in
`PLAN-next.md`.

Tags: **`[V]`** = verified in this save · **`[G]`** = from the reference library · **`[?]`** = unknown.

---

## LAWS — the game will not let you do these

1. Chop with empty hands. Chopping is *use held item* (`03:133`); an empty click just walks. `[V]`
2. Dig without a spade-class item (`03:135`–`03:141`). A `Stick` counts as a spade in this build. `[V]` for Stick.
3. Dig a hole on grass — dig the grass up first, then dig (`07:277`, `03:143`). `[G]`
4. Plant a seed without a dug hole (`07:277`, `03:143`). `[G]` — this is what the old "seed does nothing" was.
5. Craft a crude tool in your hands. Crude tools are made *at a Crude Workbench* by delivering ingredients
   (`03:114`–`03:124`). Stick + Rock does nothing. `[V]`
6. Pick up when hand weight is full. Hands are 4 weight-slots; `Log`=3, `Stick`=1 in this build. `[V]`
7. Do anything while the pause overlay is up — every click is swallowed (`09:42`). `[V]`
8. Finish a blueprint by waiting. Materials must be carried to it (`08:173`). `[V]`
9. Research with no Research Station (`08:19`), or with no Wuv (`08:30`, `08:152`). `[G]`
10. Run a bot with no scripted lines, or add a line past its KB budget: 1 KB = 1 line **or** 1 loop
    (`08:109`). `[G]`
11. Teach robots with robots (`08:29`, `08:67`). `[G]`
12. Store a Sign in a crate — it resets and every script bound to its area breaks (`08:254`). `[G]`
13. Destroy an object anywhere except the Mystical Stone Head (`08:183`). `[G]`
14. Give a Folk a different need tier than its house: the house tier dictates all other needs (`02:47`). `[G]`

## LAWS — about our tooling

- Bridge methods with a `string` parameter receive an **empty string** through `mono_runtime_invoke`.
  Pass `long pName` + `("i64", b._cstr(name))` and unmarshal with `Marshal.PtrToStringAnsi`. `[V]`
- `mono_runtime_invoke` must get a valid exception out-pointer or any managed exception kills the game. `[V]`
- Never touch a managed object returned by an invoke on a later call; never pass an unvalidated pointer. `[V]`
- No persistent worker thread (its stack gets GC-scanned → access violation). `[V]`
- Game PID changes on every relaunch → always `find_pid()`. `[V]`
- Never print a raw bridge dump; write it to a file and print counts. `[V]`
- `bot.boot` verification is `CountP("Plot") > 300`; the menu demo scene has ~32. `[V]`

---

## VERIFIED `[V]`

### Runtime access
- Mono build (`mono-2.0-bdwgc.dll`), not IL2CPP; class names readable offline from
  `Autonauts_Data\Managed\Assembly-CSharp.dll`.
- Injection is a C# assembly built with `csc.exe` and loaded into the game's runtime. Compile to a **new
  filename** each time — the loaded DLL stays memory-mapped. `bot/bridge.py::_newest_bridge()` picks newest.
- Bridge surface: `State`, `Player`, `NearP`, `CountP`, `Fields`, `ListTypes`, `Methods`, `CallOne`,
  `DumpObjects`, `DumpScreen`, `Project`, `GameCam`, `FollowPlayer`.

### Perception
- `State` → `P|wx|wz|sx|sy`, `E|energy`, `S|state`, `C|used|cap|Type+Type`, `I|cap|Type`.
- `NearP` row = `Type|uid|wx,wz|sx,sy|dist` (5 fields, comma-joined pairs).
- World→screen projection is exact; the projected point is the object's **base/feet**.
- `FollowPlayer` (CameraManager.TrackObject on the farmer root) snaps the player to exactly (960, 540).
  Run it at the start of every session and after long walks. `X` is the human recentre key (`09:41`).

### Gameplay
- LMB ground = walk; LMB object = walk + pick up (needs free hand weight).
- Holding an item turns LMB into use-tool: `Stick` → dig, `Rock` → chop.
- Chopped tree → `TreeStump` + dropped `Log` (`Log 223 → 224`, `TreeStump 70 → 73`).
- RMB = drop / deposit (`09:23`). Drops the whole held stack.
- **Blueprint delivery: RMB onto the blueprint itself** — `Log 0/2 → 1/2` (`docs/shots/115_log_delivered.jpg`).
- Autonautopedia (Tab) blueprint selection does **not** arm a placement ghost; `E` Edit Mode does.
- Placed blueprints persist in the world (`docs/shots/110_world.jpg`).
- World `Koloxlo`, seed 718168114, 6864 BaseClass objects: Grass 1816, TallBoulder 1663, TreePine 708,
  Bush 585, Plot 400, Stick 390, Weed 235, Log 223, FlowerWild 171, TreeSeed 134, CropWheat 132, Rock 109.

### Facts worth their own line
- `Fields("Log").m_Weight = 3` vs `FarmerCarry.m_TotalCapacity = 4` — contradicts `08:47` ("uses all four").
  Live value wins; see `COMPREHENSION.md` §7 row 6.
- Stage 1 Academy tracker: chop 3 / dig 3 / plant 3 (`docs/shots/74_tabtest.jpg`).

---

## GUIDE `[G]`

### Controls
Full cited table: `COMPREHENSION.md` §1. Short version for driving: LMB go/pick/use, RMB drop/deposit,
WASD pan camera, **X recentre**, Tab Autonautopedia, E Edit Mode, M Move Mode, P Planning, R rotate,
Q stow, `/` swap with backpack, `,`/`.` cycle, Space whistle, Del stores a finished structure, Esc pauses.

### First hour
Stick → Crude Axe **at a Crude Workbench** → chop → Flooring (2 Log) → Crude Bench Saw (Log → 4 Planks) →
Basic Workbench (2 Log + 4 Plank + 1 Stone) → Worker Assembler → Basic Workbot → teach it (`08:173`,
`03:37`–`03:88`).

### Stage skeleton
1 Academy tasks → 2 Food/Research Station → 3 Housing + mk1 bots → 4 Clothing/stone → 5 Good tier/toys →
6 Medicine/water → 7 Books/metal → 8 Art/mansions. Details + citations: `COMPREHENSION.md` §5.

### Bot scripting
Memory KB, Forever / Until-full / hands-full / Times-N, Exit-if-fail, Sign areas, `Move to` hoisted out of
the loop, one task per bot. Full model: `COMPREHENSION.md` §6.

---

## OPEN QUESTIONS

1. `08:47` vs `[V]` log weight — trusting the live value; nothing in `PLAN-next.md` depends on it.
2. `09:25` "Ctrl + `<key>`" (disengage vehicle / dress a bot) — the key is an image in the scrape. `[?]`
3. `preconditions.teach` and `preconditions.research` are deliberately hardcoded `False`: bot KB and the
   Wuv balance are not exposed through the bridge yet.
4. Which field on a `Workbench` build order holds its material list — to be discovered with
   `python -m bot.gamedata probe Workbench`, which is what makes `gamedata.pending_materials` work.
5. `names.txt` (15,678 identifiers) contains no `Recipe`/`Craft`/`Ingredient` identifiers at all, so recipe
   data is not a named class in Assembly-CSharp; it must be read from live objects instead.

---

## SESSION LOG

- **2026-12-06** — built `autonauts_mcp` (screen/input MCP server) and `drive.py`; created the Settlement
  world `Koloxlo`; drove the intro by screenshots; committed and pushed to `yellowbandit/Autonauts`.
- **2026-12-06 (later)** — moved to memory reading: Mono harness, then the injected C# bridge; got
  `State`/`NearP`/`Fields` working; fixed the null-exception-pointer crash; `FollowPlayer`.
- **2026-12-07** — autonomous actor layer (`bot/act.py`) picking up sticks with no screenshots; camera
  drift bug traced to a stale camera name and fixed in `GameCam()`.
- **2026-12-07 (later)** — read the whole reference library (`Reference/autonauts/`), wrote
  `COMPREHENSION.md` (8 sections, `file:line` citations), added `bot/preconditions.py`, `bot/gamedata.py`,
  `PLAN-next.md`; moved 79 probes into `probes/` with `run_probe.py`; `shots/` untracked and 5 `[V]`
  screenshots kept under `docs/shots/`.
