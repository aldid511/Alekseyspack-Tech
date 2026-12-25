# The Transmutation Lab

The Quartermaster's shop in the hub is a lab. Players learn sets of recipes there, and make the items with **Quintessence**, the EMC of the hub.

## Rules

- **Quintessence is personal and survives a prestige**, and so do learned recipes. It starts at zero.
- **Only quests pay it**, once per player per run. Island EMC can't be turned into it, or farms would make it unlimited.
- **Quests only make a bundle available.** Players then buy it with Quintessence or prestige points. Any team member's quest counts for the whole team, also for members who log in later, and a bundle stays available in later runs.
- **Points are the team's, recipes are the buyer's.** So only the leader and officers can pay with points, and only the one who presses the button learns the recipes.
- **Some bundles only work once this run reaches their chapter.** Everything else works from day one, on purpose: breaking the early game is the reward.
- **The lab only works in the hub.** `/lab` opens the window anywhere, to look and plan.
- **What the lab makes has no EMC**, so an island's Transmutation Table can't learn or burn it and condensers refuse it.

## Known limits

- Lab items don't stack with ordinary ones.
- Crafting tables and furnaces pass the mark on to what they make. Most machines lose it.
- A placed block keeps the mark if ProjectE values it at 256 EMC (one iron ingot) or more, however it is broken. That includes blocks placed, swapped or undone with a construction wand, and built with a building or exchanging gadget. Cheaper blocks lose it on purpose, so building blocks stack again (Aleksey, 2026-12-25: only expensive items need this).
- Items ProjectE gives no value can't be learned anyway, mark or not. On 2026-12-25 that was the case for the Create, Mekanism and AE2 machines that were checked.
- The mark still gets lost when a piston or a moving Create contraption moves the block, when the Cut and Paste Gadget moves it, when a Create Schematicannon or an RFTools Builder places it, and in liquids from buckets.
- A lab item never costs less than its EMC value, so a lost mark can't make a profit, but it can teach the table an item early.

## Changing it

`kubejs/data/alekseysprestige/lab.json`. Run `python3 scripts/gen-quests.py` after every change.

| Field | Meaning |
|---|---|
| `currency` | The name players see |
| `opens_with` | Quest keys. Finishing any one of them, in any run, makes the bundle available. Leave it out and it always is |
| `works_from` | Quest key the team must have finished in this run. Leave it out and it works from day one |
| `points`, `emc` | The two prices. Leave one out to not offer it. With neither, everyone has the bundle |
| `items` | `item`, `amount`, and `cost` for the whole amount. The lab never charges less than the EMC value; without a `cost` it charges exactly that |
| `open_on_purpose` | Items a paying quest asks for that are sold early anyway |

The generator refuses a file that names an unknown quest, sells a finale ingredient or something in `custom_emc.json`, sells what a point-paying quest asks for before that quest's chapter, or doesn't fit the window (4 bundles in a tab, 27 items in a bundle).

All prices are unplayed guesses.

## Commands for operators

`/prestige essence <amount>`, `/prestige reach <quest key>` (as if the team had finished it), `/prestige resetlab`.

The code is in `lab/` in the prestige mod, and the window is `client/LabScreen.java`.
