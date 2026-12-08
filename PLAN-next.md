# PLAN-next — My First Forestry, then Stage 1

Objective in the save: Academy plan **My First Forestry** = chop 3 trees, dig 3 soil, plant 3 seeds
(`[V]` from the Academy screen, `docs/shots/74_tabtest.jpg`). Chopping already reads 3/3; soil and seeds
are 0. After that the Stage-1 chain is Tools → Lumber → Robotics → Mining (`03:37`, `03:48`, `03:68`,
`03:90`).

Rules for every step: **check precondition → act → assert the bridge saw a change.** No step assumes an
ability that is not tagged `[V]` or `[G]` below. If an assert fails, stop and log it; do not retry blind.

Known state at time of writing: player around world (835, −370), hands empty, one **Workbench** build
order (uid 7261) at (1075.5, −331.5) still short 1 Log + 2 Sticks (`[V]`).

---

## Step 0 — reset the observation frame

- **Precondition:** game window exists (`Game()` succeeds).
- **Action:** `Actor()`, `resume()` (Esc out of any pause overlay, `09:42`), `b.lines("FollowPlayer")`,
  then `X` as a belt-and-braces recentre (`09:41`).
- **Assert:** `is_paused() == False`; `state()["sx"] ≈ 960` and `sy ≈ 540`.
- **If not:** `python -m bot.boot --reuse`, wait 20 s, repeat once. A stale hwnd throws
  `GetWindowRect failed` — a relaunch needs a pause before reuse.

## Step 1 — finish the Crude Workbench (2 Log + 2 Stick)

Why first: it is the only build order in the world, it is the `[V]` test for blueprint feeding, and every
crude tool needs it (`03:88`, `03:114`–`03:124`).

- **Precondition:** the order exists (`CountP("Workbench") >= 1`) and
  `preconditions.feed_blueprint(a, 7261, gd)` returns ok — i.e. `gd.pending_materials(7261)` is readable
  and hands contain one of the missing materials.
- **Action:** pick 1 `Log` (weight 3 of 4), walk to (1075.5, −331.5), **RMB onto the blueprint centre**.
  Then pick 2 `Stick` and repeat.
- **Assert:** `gd.pending_materials(7261)` decreases by exactly the delivered amount each time; when it
  reaches `{}`, `CountP("Workbench")` stays 1 but the object's build-progress field equals the required
  count, and the blueprint art stops being translucent.
- **If the counter does not move:** the deposit missed the object. Re-project the uid and click within 20 px
  of the projected point; do not try a second gesture in the same trial (one variable per experiment).

## Step 2 — craft a Crude Axe at that workbench

- **Precondition:** the workbench from Step 1 is built; `preconditions.pick` ok for `Rock` (weight 1) and
  `Stick` (weight 1); the recipe bar for the axe reads station + 1 Rock + 1 Stick (`[V]`).
- **Action:** hold a `Stick`, walk to the workbench, interact with the workbench (LMB on it), choose
  **Crude Axe** in its crafting list.
- **Assert:** a new object of type `AxeCrude` exists (`CountP("AxeCrude")` +1) or hands contain `AxeCrude`.
- **If it does not appear:** record which of {station not recognised, ingredients not accepted, wrong menu
  item} it was, and log the recipe bar text. This closes conflict #1 in `NOTES.md` either way.

## Step 3 — confirm the chop counter

- **Precondition:** nothing (read-only).
- **Action:** `Tab` → Academy → My First Forestry.
- **Assert:** "Tree Chopped Down 3/3" (expected from `TreeStump 70 → 73`, `[V]`).
- **If it reads < 3:** chop with the axe from Step 2 until the counter reaches 3; each chop must turn a
  `TreePine` into a `TreeStump` **and** raise `CountP("Log")` — that pair is the assert.

## Step 4 — dig 3 soil

- **Precondition:** a spade-class item in hand (`DIG` set; a `Stick` is `[V]`); the target tile is bare
  soil, not grass (`gd.diggable` — `07:277`).
- **Action:** hold `Stick`; LMB a grass/bare tile; repeat until the Academy counter moves.
- **Assert:** `state()["state"] == "Shovel"` momentarily, then a `Soil` instance at that tile reports a
  dug/hole state and the Academy counter increments.
- **If the state never becomes `Shovel`:** something other than a spade is held; re-check `has_tool`.

## Step 5 — plant 3 seeds

- **Precondition:** a `TreeSeed` in hand **and** `gd.holes(wx, wz)` non-empty (`07:277`, `03:143`).
- **Action:** walk onto the hole tile, LMB it with the seed held.
- **Assert:** the `TreeSeed` disappears from hands and a `TreePine`/sapling instance appears at that tile
  (or the soil state changes).
- **If nothing happens:** the hole does not exist where we think it does — print the three nearest `Soil`
  rows with their states before the next attempt.

## Step 6 — claim the unlocked structures

- **Precondition:** My First Forestry complete (`03:37`).
- **Action:** Edit Mode (`E`, `09:33`); place **2 Chopping Blocks** then **3 Pallets** (`03:37`).
- **Assert:** each placement raises the matching `CountP` once materials are delivered.
- **If a blueprint is not in the Edit Mode list:** the plan did not actually complete — re-read the
  Academy counter instead of guessing.

## Step 7 — Tools plan: 3 Crude Picks

- **Precondition:** a workbench (Step 1) and 3 `Rock` + 3 `Stick` reachable (`03:48`).
- **Action:** craft 3 picks at the workbench.
- **Assert:** `CountP("PickCrude")` +3 and the **Tools** plan ticks (`03:48`).
- **Then:** a pick on a Stone Deposit yields unlimited Stone (`03:48`) — this is what unblocks everything
  later.

## Step 8 — Lumber, then Robotics, then Mining

- **Lumber** — two chopping-block bots (plank + pole) with the program shape at `03:70`–`03:82`;
  assert `CountP("Plank")` and `CountP("Pole")` rise while the bots run.
- **Robotics** — the bot assembly route (`03:51`–`03:66`); assert a second `WorkerBasic`/bot instance
  exists and the plan ticks.
- **Mining** — stone collector + stone miner bots (`03:92`–`03:106`); assert `CountP("Stone")` rises.
- **Stage 1 closes** on Mining (`03:90`).

---

## Deliberately deferred

- **Teaching bots** cannot be preconditioned yet: bot KB is not exposed through the bridge
  (`preconditions.teach` returns False on purpose). Until that is readable, any `Teach` action would be a
  blind click, which is exactly the failure mode this plan exists to remove.
- **Research** needs a Research Station plus a Wuv balance; neither is readable yet
  (`preconditions.research`). Stage 2 planning waits on that.

## Test discipline

One variable per trial. Every trial gets three lines in `NOTES.md` — what was preconditioned, what was
clicked, what the bridge showed afterwards — written in the same turn it happens.
