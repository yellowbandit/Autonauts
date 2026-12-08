# COMPREHENSION — Autonauts, derived from the reference library

Sources live at `H:\OPEN CODE WOW CHAT\Reference\autonauts\`.
Every claim below carries `file:line`. Tags: **`[V]`** = verified in this save through the bridge/eyes,
**`[G]`** = guide-only, **`[?]`** = unknown / untested.

Files: `00` README, `01` overview, `02` general hints (T1–T7 chains), `03` Stage 1–2, `04` Stage 3–4,
`05` Stage 5–6, `06` Stage 7–8, `07` all TA pages combined, `08` Steam guide, `09` PC controls.

---

## 1. PC controls

Authoritative source is `09` (`09:13`–`09:42`). `01`–`07` are Xbox writeups; `00:15`–`00:26` is the
console→PC translation table (`cn_A`=LMB, `cn_B`=RMB, `cn_X`=Ctrl+click / Ctrl+C, `cn_Y`=Ctrl+click,
and "D-pad has no PC equivalent" — `00:18`).

| Key / input | Action | Cite |
|---|---|---|
| WASD, MMB, Shift+RMB | pan the camera | `09:17` |
| Shift+MMB | rotate the camera | `09:18` |
| Shift+R | reset camera rotation | `09:19` |
| Z | empty a held bucket; shouts "Go!"; adds a Shout instruction while programming | `09:20` |
| Mousewheel | zoom | `09:21` |
| LMB | tell the Autonaut where to go / what to do; pick things up; interact with structures | `09:22` |
| RMB | **drops or deposits items, and hands items to bots or colonists** | `09:23` |
| Ctrl+LMB | engage vehicles; open a structure's upgrade menu; select programming instructions | `09:24` |
| Ctrl+C / Ctrl+R | copy selected instructions / wrap selected instructions in a repeat loop | `09:24` |
| Ctrl+<key> | disengage vehicles; put clothing on bots or colonists | `09:25` (key is an unreadable image macro — **`[?]`**) |
| Ctrl+Z | undo the previous action in certain situations | `09:26` |
| Tab | Autonautopedia: Academy certificates, research tasks, item recipes, advice | `09:27` |
| Space | whistle to get bots' attention; click-drag selects a temporary team | `09:28` |
| I | clothing inventory; drag/drop between slots; trade with bots | `09:29` |
| `,` / `.` | cycle backwards / forwards through inventory (swap the held item) | `09:30` |
| Q | stow held item into backpack (if there is space) | `09:31` |
| `/` | swap held item with one backpack item | `09:32` |
| E | Edit Mode — choose what to build | `09:33` |
| (unnamed key) | delete a blueprint while in Edit Mode | `09:33` |
| Del (fn+backspace on Mac) | remove finished buildings — they are **stored, not deleted** | `09:33` |
| M | Move Mode — select/move structures; hold to select many; Ctrl excludes floors | `09:34` |
| P | Planning Mode — define areas | `09:35` |
| Ctrl+P | toggle planning-area visibility | `09:36` |
| R | rotate building blueprint clockwise | `09:37` |
| U | item spawn menu (Creative Mode only) | `09:38` |
| T | Cheat menu (when enabled) | `09:39` |
| C | toggle free camera; Q/E up-down, Shift faster, ↑/↓ speed | `09:40` |
| **X** | **re-centre the camera on the player** (also in free camera) | `09:41` |
| Esc | pause menu — save and load | `09:42` |

### Disagreements with `NOTES.md` §1

| `NOTES.md` | Library says | Verdict |
|---|---|---|
| `NOTES:27` "WASD = camera pan (not the character)" | `09:17` WASD pans the camera | **Agrees.** Notes omit MMB / Shift+RMB alternatives and Shift+MMB rotate (`09:17`,`09:18`). |
| `NOTES:26` "RMB drop held item, or put it into a structure/storage" | `09:23` "drops **or deposits** items, and **hands items to** bots or colonists" | **Incomplete.** "Hands to" is exactly the missing blueprint/bot delivery verb. |
| `NOTES:32` "Space = whistle = **freeze bots**, then click a bot to open its brain" | `09:28` whistle gets bots' attention; click-drag makes a temporary team | **Wrong.** No freeze action exists; opening a bot's brain is Ctrl+click (`09:24`). |
| `NOTES:32` "P = planning / **Pinned Plans panel**" | `09:35` P = Planning Mode (define areas) | **Half-wrong.** Pinned Plans is a HUD panel; P paints areas. |
| `NOTES:33` `NOTES:34` "Delete = build-menu delete mode" | `09:33` blueprint-delete is a separate unnamed key; **Del** removes built structures into storage | **Wrong pairing.** |
| `NOTES:36` "Esc = close menus / **cancel**" | `09:42` Esc opens the **pause menu** | **Wrong.** Esc toggles the pause overlay — this is the trap that silently swallowed every click in an earlier session `[V]`. |
| `NOTES:28` "I = inventory / backpack" | `09:29` I = **clothing** inventory | **Wrong label.** Backpack is Q `/` `,` `.` (`09:30`–`09:32`). |
| `NOTES:142` "WASD does not pan" | `09:17` WASD pans | **Wrong** — written when the camera had been put into free-camera mode. |
| *missing from `NOTES.md`* | **X re-centres the camera** (`09:41`) | **Gap.** This is the recentre control several sessions hunted for via reflection. |

---

## 2. Action → precondition matrix

| Action | Preconditions | Symptom when a precondition fails |
|---|---|---|
| **Walk** | game not paused (`09:42`); a reachable tile under the cursor (`09:22`) | nothing moves at all `[V]` (pause overlay eats clicks) |
| **Pick up** | LMB on the object itself (`09:22`); **free weight in the 4-slot hand inventory** (`08:40`); a Log occupies all 4 slots (`08:47`) | click is re-read as *use held item*; nothing picked up. Bridge shows hands unchanged `[V]`. Note `[V]`: our save reports Log weight 3 / capacity 4, so one log + one stick fits — **contradicts `08:47`** (see §7 row 7). |
| **Drop** | RMB (`09:23`) | — (always allowed) |
| **Craft a crude tool** | a **Crude Workbench built**, ingredients taken from storage and **added to the workbench** (`03:88`, `03:114`–`03:124`) | holding a Stick and clicking a Rock does **nothing** `[V]` — this kills the old `NOTES.md` §2 claim |
| **Chop a tree** | an axe-class item **in hand** (`03:128`–`03:134`: "Take from Crude Axe Storage … Use held item (Axe)") | empty hands → click walks instead of chopping `[V]`; a held Rock also chops `[V]` |
| **Dig** | a spade **in hand** (`03:135`–`03:141`); on grass the grass must be dug up first (`07:277`, `03:143`) | click walks / does nothing `[V]` (a held Stick reads as a spade in our build `[V]`) |
| **Plant a seed** | **a dug hole exists on that tile** (`07:277`, `03:143`); grass removed with a crude spade first (`03:143`) | "clicking ground with a TreeSeed does nothing" `[V]` — it was a missing hole, not a bug |
| **Place a blueprint** | **Edit Mode** (`E`, `09:33`); pick a blueprint, click a tile, `R` to rotate (`09:37`) | outside Edit Mode the click just walks `[V]`; selecting a card in the Autonautopedia Blueprints tab does **not** arm a ghost `[V]` |
| **Feed a blueprint** | hold the material; **deposit it onto the blueprint** (`08:173`, `09:23`); the canonical script verb is **"Add to Blueprint"** (`07:519`–`07:529`) | ghost stays a ghost forever `[V]`; RMB *beside* the ghost does nothing — onto it does `[V]` |
| **Place a finished structure** | all materials delivered (`08:173`) | — (automatic) |
| **Store an item** | a crate/structure present (`08:169`); RMB deposit (`09:23`) or script "Add to X Storage" (`03:93`–`03:99`) | item stays in hand `[V]` |
| **Take a tool from a crate** | crate built and stocked (`03:88`); "Take from Crude Axe Storage" (`03:130`) | hands stay empty |
| **Research** | a **Research Station built** (`08:19`); **Wuv** to spend (`08:30`, `08:152`); the item cost (e.g. Robotics = 1 Tree seed + 40 Wuv, `07:321`) | no station → research does not exist as a system (`08:19`) |
| **Teach a bot** | bot has **free KB** (`08:109`); Record captures your own actions (`08:29`); Record also calls it to you if it has room (`08:278`) | a bot with no lines does nothing; with no free memory you cannot add a line (`08:109`, `08:111`) |
| **Teach another bot** | — | **impossible**: robots can do everything the player can *except* teach robots (`08:29`, `08:67`) |

---

## 3. "Cannot do without X" — hard laws

1. **Cannot chop with empty hands** — chopping is a *use-held-item* action (`03:133`–`03:134`), so something must be held. `[V]` (empty click walks).
2. **Cannot dig without a spade** — `03:135`–`03:141` "Take from Crude Spade Storage … Use held item (Spade)".
3. **Cannot dig a hole on grass** — dig the grass up with a crude spade first, then dig the hole (`07:277`, `03:143`).
4. **Cannot plant without a hole** — same two citations; the acorn goes into the hole.
5. **Cannot craft a crude tool in your hands** — crude tools are made *at a Crude Workbench* by adding ingredients (`03:114`–`03:124`); `[V]` stick+rock does nothing.
6. **Cannot make anything above crude without a station** — stations are Structures (`08:169`) and are the crafting locations in every recipe table (`02:33`–`02:104`).
7. **Cannot finish a blueprint by waiting** — materials must be carried to it (`08:173`); a ghost with short materials stays a ghost forever `[V]`.
8. **Cannot pick up when hand weight is full** — inventory is weight-based with 4 slots (`08:40`), and a log uses all of them (`08:47`). `[V]` for sticks/rocks; log weight in our save reads 3/4 (see §7).
9. **Cannot research without a Research Station** — "you don't have access to research at the very start … you instead need to build a Research Station" (`08:19`).
10. **Cannot research without Wuv** — Wuv is the research currency (`08:30`, `08:144`, `08:152`), and each recipe has an explicit cost (`07:321`).
11. **Cannot get Wuv without feeding Folks** — Folks generate Wuv only when their needs are satisfied (`08:30`, `08:144`); a need gauge is a *cycle* that must end, not a bar to top up (`08:158`).
12. **Cannot progress a Folk's need tier without matching its house** — "the tier house a Folk is in will determine all other needs required by that colonist" (`02:47`).
13. **Cannot run a bot with no memory** — 1 KB = 1 line *or* 1 loop (`08:109`); better Head or Memory upgrade adds KB (`08:111`).
14. **Cannot run a bot with no lines** — bots only do what you literally recorded (`00:73`–`00:74`, `08:29`).
15. **Cannot store a Sign in a crate without breaking every script that used it** — "they will be resetted (which means that all the associated Robots script will stop working)" (`08:254`).
16. **Cannot delete an Object anywhere** — objects can only be destroyed at the Mystical Stone Head wonder (`08:183`).
17. **Cannot call a room a room without full floors + walls/doors** (`08:195`), and floors go *under* walls (`08:202`).

---

## 4. Recipe chains T1–T7 (from `02`)

Tier availability is by stage, and a Folk in a tier-N house demands tier-N everything (`02:47`).

### Food — unlocked Stage 2 (`02:31`)

| Tier | Station | Materials | Cite |
|---|---|---|---|
| T1 Berries | none | Berries | `02:35` |
| T2 Spiced Berries | Crude Mixing Pot | 4× Berries + 1× Weeds (loose) | `02:36` |
| T3 Stewed Berries | Crude Cooking Pot | 2× Fresh Water + Clay Pot + 2× T2 | `02:37` |
| T4 Berry Jam | Cauldron | Honey + 2× T3 | `02:38` |
| T5 Berry Pie | Good Oven + Table | Large Clay Dish + 3× Pastry + 3× T4 | `02:39` |
| T6 Berry Cake | Good Oven + Table | Large Clay Dish + 3× Cake Batter + 3× T4 | `02:40` |
| T7 Berry Danish | Good Oven | Good Dough + Egg + Butter + T6 | `02:41` |

### Housing — unlocked Stage 3 (`02:47`)

| Tier | Materials | Cite |
|---|---|---|
| T1 Ground | — | `02:51` |
| T2 Crude Hut | 4× Log | `02:52` |
| T3 Log Cabin | 6× Straw + 6× Log + 6× Plank | `02:53` |
| T4 Stone Cottage | 8× Plank + Chimney + Fireplace + 14 Stone + 3 Log + 8 Straw + Door + 2× Window | `02:54` |
| T5 Brick House | 10 Stone + 2 Rough Stone + 40 Plank + 16 Wood Beam + 54 Brick + 27 Mortar + Fireplace + 8 Fixing Peg + 2 Chimney + 20 Roof Tiles + 6 Window + Door | `02:55` |
| T6 Mansion | 20 Stone + 4 Rough Stone + 20 Wood Beam + 64 Plank + 2 Fireplace + 4 Chimney + 48 Brick + 24 Mortar + 3 Metal Girder + 24 Fixing Peg + 2 Box Frame + 4 Triangle Frame + 24 Roof Tiles + 4 Shaped Stone + 8 Window + 2 Door | `02:56` |
| T7 Castle | 60 Stone + 10 Rough Stone + 40 Shaped Stone + 80 Mortar + 4 Metal Girder + 16 Wood Beam + 50 Plank + 20 Fixing Peg + 5 Box Frame + 6 Triangle Frame + 24 Roof Tile + 4 Metal Plate + 20 Metal Pole | `02:57` |

### Clothing — unlocked Stage 4 (`02:61`)

| Tier | Station | Materials | Cite |
|---|---|---|---|
| T3 Toga | Crude Clothing Station | Bulrush Cloth | `02:65` |
| T4 Robe | Crude Clothing Station | Bulrush Cloth + String + T3 | `02:66` |
| T5 Coat | Sewing Station | Bulrush Cloth + Bulrush Thread + Wooden Buttons + T4 | `02:67` |
| T6 Coat & Scarf | Power Loom | Wool Blanket + Thread + T5 | `02:68` |
| T7 Three-Piece Suit | Power Loom | 4× Silk Thread + 2× Silk Cloth + T6 | `02:69` |

### Entertainment / Toys — unlocked Stage 5 (`02:75`)

| Tier | Materials | Cite |
|---|---|---|
| T4 Plush Pony | 2× Wool Blanket + Thread + 2× Wooden Buttons + 4× Straw | `02:77` |
| T5 Toy Horse & Cart | 2× Good Wheel + Box Frame + 2× Panel + T4 | `02:79` |
| T6 Toy Horse & Carriage | 2× Good Wheel + Box Frame + 2× Panel + T4 + T5 | `02:80` |
| T7 Toy Train | Crude Metal Plate + Crude Metal Pole + Rivet + T6 | `02:81` |

### Medicine — unlocked Stage 6 (`02:85`)

| Tier | Materials | Cite |
|---|---|---|
| T5 Medicinal Leech | Leech + Fresh Water + Clay Jar | `02:87` |
| T6 Placebo | 4× Bunches of (Asters, Primroses, Chamomile) + 10× Fresh Water + T5 | `02:89` |
| T7 Pills | 10× Stone + Large Clay Dish + T6 | `02:90` |

### Books — unlocked Stage 7 (`02:94`)

| Tier | Materials | Cite |
|---|---|---|
| T6 Simple Book | 4× Paper + 4× Ink | `02:96` |
| T7 Encyclopedia | 2× Paper + 2× Ink + 2× T6 | `02:98` |

### Art — unlocked Stage 8 (`02:102`)

| Tier | Materials | Cite |
|---|---|---|
| T7 Portrait | 1× Canvas + 3× Folk Wuv + 5× Red Paint + 3× Yellow Paint + Blue Paint | `02:104` |

`08:358`–`08:368` adds that all six food sources follow the same T1→T5 progression, so one source is enough.

---

## 5. Stage gates 1–8

The progression skeleton is `00:61`–`00:70`; the detail below comes from the TA pages and the exact
citations are given per row. Every stage closes on **plans**, and most stages also require the Folks to be
re-housed and fed at the new tier (`02:47`, `07:3127`).

| Stage | Research / unlock that gates it | Plan that closes it | Colonist need tier | Cite |
|---|---|---|---|---|
| 1 | none — Academy tasks only: My First Forestry → Tools → Lumber → Robotics → Mining | **Mining** (two stone bots) closes Stage 1 | none yet; no Folks exist | `03:37`, `03:48`, `03:68`, `03:90` |
| 2 | build the **Research Station** → **Science** plan; Robotics research costs **1 Tree seed + 40 Wuv** | **Forage Fruit** (Wuv in a crate) closes Stage 2 | **Food T1 berries** only | `07:321`, `03:171`, `03:173` |
| 3 | mk1 bots (Head/Body/Drive parts, `07:323`); Research Station as-is | **Simple Kitchen** + **Shelter** plans | Housing T2 Crude Hut (4 Log), Food T2 | `07:610`, `02:52`, `02:36` |
| 4 | **upgrade the Research Station once**; research Construction 2 → Storage | Cooking / Clothing Workshop / Shelter plans | Housing T3 Log Cabin, Food T3, Clothing T3 Toga | `07:614`, `07:1182`, `02:53`, `02:37`, `02:65` |
| 5 | **Research Station level 3**; Good Workbench tier | Masonry / Power / Lumber / Farming plans per page | Housing T4 Stone Cottage, Food T4, Clothing T4, **Toys T4** | `07:1259`, `02:54`, `02:38`, `02:66`, `02:77` |
| 6 | **Research Station level 4**; Power tech → windmills + linkages | Power / Lumber plans, then Medicine (Simple Leech Farming) | Housing T5 Brick House, Food T5, Clothing T5, Toys T5, **Medicine T5** | `07:1798`, `07:2308`, `02:55`, `02:39`, `02:67`, `02:79`, `02:87` |
| 7 | **Research Station level 5**; Metal, Communication, Leisure, Health, Clothing tech | Mining / Printers / Entertainment / Health / Clothing / Shelter | Housing T6 Mansion, Food T6, Clothing T6, Toys T6, Medicine T6, **Books T6** | `00:69`, `07:2386`, `07:2674`, `07:2267`, `07:3127`, `02:56`, `02:40`, `02:68`, `02:80`, `02:89`, `02:96` |
| 8 | Transportation → Cooking → Animal Breeding (silk) → Clothing → Leisure/Health/Communication → **Culture** → **Shelter** (unlocks the Castle) | Patisserie / Farming / Silk Mill / Clothing Factory / Entertainment / Health / Education / Canvas Factory / Paint Factory / Art Studio | Housing T7 Castle, everything T7 | `07:2782`, `07:2784`, `07:3127`, `02:57`, `02:41`, `02:69`, `02:81`, `02:90`, `02:98`, `02:104` |

Cross-checks worth remembering: the **300-bot world limit** (`07:824`-adjacent, stated at that line's
paragraph) and "walking far distances is one of the worst things your bots can do" (`03:13`).

---

## 6. Bot scripting model (from `08`)

**Memory.** Each KB of robot memory buys exactly one line of script **or** one loop (`08:109`). Starting
robots have very little; a better **Head** part or a **Memory upgrade** adds KB (`08:111`), but other
upgrades are often worth more (`08:111`). Example: a 5-line loop that loads a log twice saves 3 KB over
writing the 4 lines out twice (`08:115`).

**Loop conditions.**
- `Forever` — repeats until stopped manually (`08:83`).
- `Until ? is full` — repeats until the chosen structure is full; **one crafted item already counts the
  station as full** (`08:83`).
- `Until hands full` / `Until hands empty` — the canonical gather/deliver pair (`08:93`, `03:92`–`03:99`).
- `Times N` — fixed repetition; used to build exactly N robots (`08:287`).

**Advance-on-fail ("Exit if fail" / ExIf).** The small arrowed box next to a loop condition. With it, the
robot leaves the loop as soon as the actions become impossible and continues with the rest of the script
(`08:87`, `08:99`). Without it, the robot waits until it can act (`08:87`). Its highest-value use is a
`Forever + ExIf` scan so a busy robot can opportunistically do a second job (`08:103`).

**Zones and Signs.** Any script line that scans an area can take either a painted area or a **structure**
via *Select Structure* (`08:240`). Choosing a workbench scans that bench's output tile, and the area follows
the bench if it is moved (`08:240`). A **Sign** carries its own editable area; linking the area to the Sign
makes the area move with it (`08:242`, `08:244`), which is how builders are pointed at new sites (`08:248`).
A Sign is an Object as well as a Structure, so **storing it in a crate resets it and breaks every script
that used its area** (`08:254`).

**What bots can do.** Everything the player can do, **except teach other robots** (`08:29`, `08:67`). That
includes recharging each other's batteries (`08:67`). Carry capacity depends on the Body part and Power
upgrade (`08:45`). Record also acts as "come here" if the robot has memory free (`08:278`).

**Program shape that the guides converge on.** `Move to <storage>` once *outside* the loop, then loop only
the `Take`/`Add` — robots interact much faster when the walk is hoisted out (`08:304`). Builder robots are
`Move to Blueprint` → `Add to Blueprint` (`07:519`–`07:529`). One task = one robot while memory is small
(`08:324`).

**Not scriptable / not behaviour.** There is no difficulty and no time pressure (`08:344`); cows eat items
left on the floor (`08:346`).

---

## 7. Source of truth

Ranking: **`[V]` bridge-verified in this save** > `09` (PC controls) > `08` (PC systems) > `02` (recipe
tables) > `03`–`06` (console walkthrough, still correct on mechanics) > 2019 fandom pages (not in the pack).

| # | Claim | Tag | Evidence |
|---|---|---|---|
| 1 | WASD pans the camera; X re-centres on the player | `[G]` | `09:17`, `09:41` — not yet exercised since the fix |
| 2 | Esc opens the pause menu, and a paused game swallows all clicks | `[V]` | pixel + frozen world coords, earlier session |
| 3 | Pickup needs empty hand weight; holding an item turns LMB into use-tool | `[V]` | hands array from `State` before/after |
| 4 | A Rock chops a tree and the tree becomes `TreeStump` + a dropped `Log` | `[V]` | `TreeStump 70 → 73`, `Log 223 → 224` |
| 5 | Log weight 3 vs capacity 4 (one log + one stick fits) | `[V]` | `Fields("Log").m_Weight = 3`, `FarmerCarry.m_TotalCapacity = 4` |
| 6 | …but `08:47` says a log "uses all 4" hand slots | `[G]` | **conflict with #5** — trust `[V]`; the guide is probably pre-balance-patch |
| 7 | Crude tools are crafted *at* a Crude Workbench from delivered ingredients | `[G]`+`[V]` | `03:114`–`03:124`; the in-game recipe bar prints the station first ("Workbench + 1 Rock + 1 Stick") `[V]` |
| 8 | Holding a Stick and LMB-ing a Rock crafts a Crude Axe | **disproved** | `[V]` nothing happened; contradicts old `NOTES.md` §2 |
| 9 | Blueprint delivery = deposit material onto the blueprint (RMB / Add to Blueprint) | `[V]`+`[G]` | Log counter `0/2 → 1/2` `[V]`; `09:23`, `08:173`, `07:519`–`07:529` |
| 10 | Autonautopedia blueprint selection does not arm a placement ghost | `[V]` | two trials; `E` Edit Mode does (`09:33`) |
| 11 | Planting needs a dug hole, and grass must be dug up first | `[G]` | `07:277`, `03:143` — **explains the old "does nothing"** |
| 12 | Space = whistle / temporary team, not "freeze" | `[G]` | `09:28` |
| 13 | Research needs a Research Station and Wuv | `[G]` | `08:19`, `08:30`, `08:152` |
| 14 | 1 KB = 1 line or 1 loop | `[G]` | `08:109` |
| 15 | Robots can do everything the player can except teach robots | `[G]` | `08:29`, `08:67` |
| 16 | Storing a Sign in a crate resets it and breaks dependent scripts | `[G]` | `08:254` |
| 17 | Finished structures are *stored*, not deleted | `[G]` | `09:33`, `08:179` |
| 18 | Objects can only be destroyed at the Mystical Stone Head | `[G]` | `08:183` |
| 19 | A Folk's house tier dictates which need tiers it demands | `[G]` | `02:47` |
| 20 | 300-bot world cap | `[G]` | `07:824` paragraph |
| 21 | The 2019 fandom recipe list (Crude Bench Saw 1 Log → 4 Planks, etc.) | `[?]` | not in the pack; superseded by the in-game recipe bar |

---

## Open questions raised for the operator

1. **`08:47` vs `[V]` log weight.** The guide says a log fills all four hand slots; the live object says
   weight 3 of 4. I am treating the live value as truth and will keep one stick in the off hand only if a
   test confirms it. No action in `PLAN-next.md` depends on the difference.
2. **`09:25` "Ctrl + <key> = disengage vehicles / put clothing on bots"** — the key name is an image macro in
   the scraped page, so the actual PC key is unknown `[?]`. Nothing in Stage 1 needs it.
3. **Blueprint feed gesture, final form.** `[V]` proves *onto the ghost* works with RMB. Whether LMB-with-item
   also deposits is still `[?]`; the script verb `Add to Blueprint` (`07:519`) suggests the game exposes both.
   `PLAN-next.md` uses the proven RMB-onto-ghost form only.

---

## 8. What `NOTES.md` used to claim vs what is now true

| # | Old `NOTES.md` claim | Resolution | Tag |
|---|---|---|---|
| 1 | "Hold a stick, click a stone → popup crafts a Crude Axe" (`NOTES:49`) | **False.** Nothing happens (`[V]`, tested twice). Crude tools are made *at a Crude Workbench* by delivering ingredients (`03:114`–`03:124`); the recipe bar's "Workbench + 1 Rock + 1 Stick" names the **station** first, then the materials (`[V]` read of the bar). | `[V]` |
| 2 | "RMB next to a ghost does nothing; delivery gesture unknown" (`NOTES:140`, `NOTES:148`) | **Half-wrong.** RMB *beside* does nothing, RMB **onto the blueprint** deposits — Log counter went `0/2 → 1/2` (`[V]`). Scripts call the same verb "Add to Blueprint" (`07:519`–`07:529`), and `09:23` documents RMB as "deposits items". | `[V]` |
| 3 | "Clicking ground with a TreeSeed does nothing" (`NOTES:158`) | **Missing hole, not a bug.** Grass must come off with a crude spade first, then a hole is dug, then the acorn goes in (`07:277`, `03:143`). | `[G]` |
| 4 | "WASD pans, not the character" (`NOTES:27`) but later "WASD does not pan" (`NOTES:142`) | `09:17` settles it: **WASD pans the camera.** The later line was written while the camera sat in free-camera mode; the recentre key is **X** (`09:41`), not WASD. | `[G]` |
| 5 | "Space = freeze bots" (`NOTES:32`) | **Wrong.** Space whistles for attention and click-drag makes a temporary team (`09:28`). | `[G]` |
| 6 | 2019 fandom recipes (`NOTES:68`–`NOTES:78`) | Demoted to `[G?]`. Prefer the in-game recipe bar (`Tab`) and the live build orders via `bot/gamedata.py`. The two recipes we could test both matched the bar, not the wiki's phrasing. | `[?]` |
