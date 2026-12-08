# Autonauts — Agent Memory / Playbook

Living notes. Everything verified in-game gets marked **[V]**. Everything from guides/wikis gets **[G]**.
Purpose: this file is the agent's long-term memory so we never re-learn the same thing twice.

---

## 0. How we drive the game

- `drive.py` (repo root) is the shell wrapper around `autonauts_mcp`.
- Coordinate space: **the saved capture image** (`shots/*.jpg`, 1568x882). `shots/state.json` stores the
  display scale (0.8167) and `drive.py` converts to the 1920x1080 screen frame.
- Every input call requires the game window focused; `drive.py` focuses it first.
- Commands: `capture`, `click X Y [left|right] [times]`, `move X Y`, `key NAME [hold_ms]`,
  `type "text"`, `drag X1 Y1 X2 Y2`, `scroll N`.
- Crop helper (PIL, works on the 1568x882 capture):
  `python -c "from PIL import Image; im=Image.open('shots/X.jpg'); im.crop((l,t,r,b)).resize((w,h)).save('shots/crop.png')"`

---

## 1. Controls **[G]** (itch.io guide + wiki, cross-checked by playing)

| Input | Action |
|---|---|
| LMB | walk to / pick up / use held item on target |
| RMB | drop held item, or put it into a structure/storage |
| WASD | **camera** pan (not the character) |
| I | inventory / backpack |
| E | build menu (blueprints) |
| Tab | Autonautopedia (Academy, Blueprints, ...) |
| P | planning / Pinned Plans panel |
| Space | whistle = freeze bots, then click a bot to open its brain |
| R | rotate blueprint while placing |
| Delete | build-menu delete mode (trash icon bottom-left) |
| . and , | cycle items in inventory |
| Esc | close menus / cancel |

Notes:
- The HUD icons bottom-left are **not** clickable UI buttons in the usual sense — clicking near them often
  passes through to the world. Use the keyboard (E, I, Tab, P).
- Blueprints are ghosts. Place the ghost, then **feed materials**: hold an item, RMB it onto the ghost.
- Recipe requirements: hover the ghost (or the blueprint in the list) and hover the popup.

---

## 2. First-hour build order **[G]**

1. Pick up a **Stick** (LMB on the stick on the ground).
2. While holding the stick, LMB a **Stone** on the ground -> popup lets you craft **Crude Axe** or
   **Crude Shovel**. Craft the axe.
3. Chop a **tree** with the axe (LMB). Drops 1 **Log** + 0–3 **Tree Seeds**.
4. Build **Flooring** (E menu) — needs **2 Logs**. Feed them with RMB.
5. Place **Crude Bench Saw** on the flooring: splits Log into 4 Planks (used with RMB on the saw).
6. Build **Basic Workbench** on flooring: 2 Logs, 4 Planks, 1 Stone -> unlocks Wooden Axe, Wooden Shovel,
   bucket (2 planks), bridge, etc.
7. Build **Worker Assembler** (NOT on flooring) -> make first **Basic Workbot**
   (4 Planks, 4 Poles, 1 Gear).
8. Gear comes from a **Wood Router** (5 Planks, 2 Poles, 1 Log, 1 Wooden Axe) — or Crude Workbench
   makes a **Crude Gear** from 1 Plank.
9. Teach the bot: Space -> click bot -> **Trade** (give it an axe) -> **Teach** -> record -> LMB tree ->
   condition **Forever** -> play.

Progression loop after that: automate log production -> seedling tray -> tree replanting -> stone/mining ->
crafting -> storage/transport, then research/Academy certificates to unlock tiers.

---

## 3. Early recipes (fandom wiki, 2019 pages — may drift from current patch)

- **Crude Workbench** = 2 Log + 2 Stick. Makes Crude Axe, Crude Spade, Crude Pick, Crude Blade (2 Stone),
  Crude Gear (1 Plank), Crude Backpack Upgrade (5 Plank + 2 Pole).
- **Crude Bench Saw** = splits a Log into Planks (1:4).
- **Basic Workbench** = 2 Log + 4 Plank + 1 Stone -> Wooden tools.
- **Wooden Axe** = 1 Pole + 1 Plank (at Basic Workbench).
- **Worker Assembler** -> Basic Workbot = 4 Plank + 4 Pole + 1 Gear.
- **Tree Seed** planting needs a **dug hole** in **tree soil**.
- **Bucket** = 2 Planks; equip and LMB water to fill.
- **Fertiliser**: Fertiliser Storage + dung.

---

## 4. Bot programming reference **[G]** (GravyTrain Steam guide)

Bot brain UI:
- Free memory display (each instruction = 1 KB). Upgrades / better bot heads raise it.
- Code list: built by *recording* your own actions.
- RMB a line to delete; drag a loop to move its contents; Ctrl+LMB multi-select.
- **Advance-on-fail checkbox** per instruction: unchecked = bot waits until it can act;
  checked = the loop is exited and execution continues (poor-man's branching).
- Conditions for loops: Hands Full / Hands Empty / ? Full / ? Not Full / ? Empty /
  Held Object Full / Held Object Empty / # of Times / Forever! / Backpack Full / Backpack Empty /
  Until a shout.
- Buttons: Record, Pause, Stop, Drop Items, To Me, Add/Remove Loop, Undo, Trash (clear code),
  Bot Inventory (upgrades), Zone/Structure selector (area = manual, structure or sign).

Canonical programs:
- **Chopper**: `[loop: find trees to chop until hands empty]` -> when hands empty, go get a new axe.
- **Digger/Planter**: dig holes -> plant seeds; work until hands empty (tool broke), then re-tool.
- **Mover**: `Move to <source>; [repeat until hands full] Take from <source>; Move to <dest>;
  [repeat until hands empty] Add to <dest>`.
  Faster variant: move once *outside* the loop, loop only the Take/Add.
- **Recharger (winder)**: move to a zone covering the working area, `[forever] recharge <bot area>`;
  advance-on-fail lets it skip bots that are full.
- Group bots into teams (drag from bot list) and name them with a role letter: [H]arvester, [F]orestry,
  [M]aker, [V]er (mover), [O]verflow, [C]rafter, [R]echarger, [B]uilder.
- Efficiency: fill hands/backpack before hauling; keep farms dense (7x7 grid with paths); dig holes by
  hand at first because bot-dig only hits even coordinate pairs.

---

## 5. Our current game **[V]**

- New World -> Settlement mode. Planet `Koloxlo`, seed `718168114`. Tutorial **off**, small planet off,
  random objects on, bot limit on.
- Landed at night intro, advanced dialogs, dismissed Settlement Hierarchy overlay and the "Stage 1"
  intro card, watched the Academy tech tree, opened the HUD.
- Confirmed: WASD pans camera; LMB click-to-move works; picking up a branch fills hotbar slots.
- Found a forest east of the landing site with logs/branches and stones on the ground.
- Placed a **Crude Workbench** blueprint near the landing site and started feeding materials.

---

## 6. Session log

- 2026-12-06: researched controls + first-hour + bot programming (sources: itch.io beginner guide,
  autonauts.fandom.com, GravyTrain Steam guide). Wrote this file.

## Verified mechanics (bridge-driven bot round)

### Perception (all via bridge/AutonautsBridge, no screenshots)
- `State` -> player wx/wz, screen sx/sy, energy, action state, hand slots, backpack.
- `NearP(name, radius)` -> typed object list with world+screen coords and distance.
- `Player`, `CountP`, `Fields(type)`, `ListTypes(filter)`, `Methods(type)`, `CallOne(type, method)`.
- `FollowPlayer` -> CameraManager.TrackObject(farmer root). **Call this after any camera drift** or all projections are meaningless.

### Input laws discovered the hard way
1. **Pickup only works with empty hands.** Holding any item turns LMB into "use tool": stick -> Shovel (digs soil), Rock -> chops trees.
2. A chopped tree becomes a `TreeStump` and drops a `Log` on the ground nearby (Log count 223 -> 224 confirmed).
3. `Log` has weight 3 of a 4-slot carry capacity -> **one log + one stick fills the character**.
4. RMB on ground/hovered object = drop. It does not add to a blueprint.
5. Walking = repeated clicks on projected ground points ~6 world units apart; the camera follows (sx/sy pinned at 960,540).
6. Camera can silently detach from the player; `FollowPlayer` fixes it, WASD does not pan.


### Building
- **Pedia (Tab) -> Blueprints tab -> search -> select card does NOT arm a placement ghost.** Verified twice: after closing with Tab or X, clicking ground just walks.
- **Plan mode (`E`) DOES place blueprints into the world.** Select the chip at the bottom-left (Crude Workbench ~152,968; Flooring ~290,968), click ground, exit with Escape. Blue flooring tiles + a translucent workbench ghost persist in the world (`shots/110_world.jpg`).
- Clicking those committed ghosts does nothing, and RMB-dropping a log next to one does nothing. **Delivery/build gesture still unknown.**

### Known recipes (read from the in-game recipe bar)
- Crude Workbench = 2 Log + 2 Stick
- Crude Axe = Workbench + 1 Rock + 1 Stick (must be crafted AT a workbench)

### Stage 1 objectives (Academy)
My First Forestry: chop 3 trees, dig 3 soil, plant 3 seeds.
- Chopping: DONE (TreeStump 70 -> 73 with a Rock).
- Digging: click ground while holding a Stick -> `state=Shovel`.
- Planting: clicking ground with a TreeSeed in hand does nothing. Unknown gesture.

### Build UI clarified (`shots/113_buildbtn.jpg`)
- Clicking the HUD blue-grid button at full-frame (172,1035) opens the **Structure Blueprints** editor; hovering that button shows the tooltip **"[E] = Structure Blueprints"** (so the button and the `E` key are the same mode).
- In that editor: placed Flooring appears as **solid blue tiles**, while the Crude Workbench appears **translucent** and a bottom-right panel lists its ingredients **Log x2 / Stick x2**. Reading: a ghost is a pending build order that waits for materials; solid = built.
- Bottom-left card stack in that editor: Crude Workbench (green = selected), Flooring, second workbench variant.
