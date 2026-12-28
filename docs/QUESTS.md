# Tech pack quest book

The FTB Quests files in `config/ftbquests/quests/` are generated. Don't edit them by hand
(or in-game) and commit, because the next generate overwrites them.

1. Edit the quests in `scripts/quests/book.py` (guide chapters in `guides.py`), where they are shown and what they wait for in `structure.py`, the story path's text in `story.py`, and all other text in `text.py` (every quest needs one: a joke plus a hint, not step-by-step instructions; point to the mod's own guide for big builds).
2. Run `python3 scripts/gen-quests.py`.
3. Commit everything it wrote (quest text lives in `lang/en_us.snbt`), then run `packwiz refresh` at the repo root (the Sync mods action also does this).

Quest ids come from the quest's *home* chapter file name in `book.py` plus the quest key, so text, layout and the chapter
a quest is shown in can change freely. Renaming a key or a home chapter gives the quest a new id and players lose progress on it.

`--ids <index.json>` checks every item id against a map of known ids and fails on unknown ones.

## Chapters

`GROUPS` in `structure.py` sets the sections, `STORY_PATH` the parts of the story.

- **The Judgement**: The Terms, The Sacrifice: Tithes, The Two Doors (the endings).
- **The Great Work**: the story path, the only part anyone has to play or read. Each part ends in a letter.
- **The Proofs**: goal chapters with two or three ways to the same goal, usually one per mod.
- **The Handbook**: Comforts and Engines, which explain things.
- **The Lesser Works**: The Atelier, The Hermetic Art, Transmutation.
- **Beyond the Hub**: The Worldgates and the chapters of the sold islands.

| Part | Proof that opens the next part | Goal chapter |
|---|---|---|
| I. Exile | None | |
| II. First Metal | Hand in 128 iron, 64 copper, 64 redstone | Resources |
| III. The Athanor | Hand in 8 precision mechanisms, 64 brass | Machines |
| IV. The Foundry | Finish a storage chain and hold its controller or terminal | Storage |
| V. The Refinery | Deliver 10 million FE | Power |
| VI. The Lattice | Hand in 1,024 iron, 256 gold, 256 certus quartz, 64 diamonds | Resources |
| VII. The Descent | Hold a MekaSuit bodyarmor or a Draconic chestpiece | Gear |
| VIII. Rifts | Deliver 1 billion FE | Power |
| IX. Magnum Opus | None, the endings follow | |

- The amounts are a first try. They are in `structure.py`. Proofs pay Quintessence but no prestige points.
- Power goes in by cable through an FTB Quests Task Screen (`energy()` in `book.py`).
- A Proof is shown in its goal chapter, and as a link at the end of the story part it belongs to.
- A story quest never waits for an optional quest other than a Proof. The generator checks this, and that nothing waits in a loop.
- The story text is two parts: what to read out, then in gray what to do. The story is the exiled Ninth Athanor ([VISION.md](VISION.md)); the charges and the judgement are about the team.
- Sieves, crops, chickens and bees are all choices until the finale, which needs Supremium and Insanium.

`verdict` (The Two Doors) holds the two epilogues, which open on the mod's `prestige_ending_returned` and
`prestige_ending_replaced` stages. The choice itself is at the end of Magnum Opus, see [PRESTIGE.md](PRESTIGE.md#the-endings).

The server game test (`scripts/gametest/check_quests.js`) plays the story path in order and hands in every Proof.

## Not done yet
- AStages gating (quests only guide for now; items are not locked).

## Layout and art
- `scripts/quests/layout.py` places every quest by hand and sets each chapter's subtitle and section labels.
- `scripts/quests/pixelart.py` draws the chapter banners and labels in a built-in 5x7 pixel font. The generator
  writes them to `kubejs/assets/alekseyspack/textures/quests/`, which KubeJS loads as a resource pack.
- A chapter's painted background is `scripts/quests/art/<chapter file name>.jpg`; the generator dims it and places it behind the quests.

## Quest ids

FTB Quests 2101.1.x reads ids with `Long.parseLong(hex, 16)`, so an id starting with 8-F fails to parse and the quest silently gets a random id. Its title and description in `lang/en_us.snbt` then never match, and it shows as "Unnamed" (or the item's name). `gen-quests.py` keeps the top bit clear for this reason.

## Progression gates

`kubejs/server_scripts/progression.js` replaces the crafting recipe of each tier's first machine so it needs the tier before it:
Create (andesite alloy, brass, precision mechanism) -> Immersive Engineering (hammer, engineering blocks) -> Mekanism / Powah (Metallurgic Infuser, Steel Casing, Energizing Orb, Extended Crafting Crafting Core) -> AE2 (Inscriber) -> Draconic (Fusion Crafting Core) -> RFTools Dimensions (Dimension Builder).
If you move a quest, check it still comes after the tier its recipe needs.

## Quintessence and the lab

Every quest pays each player Quintessence, the hub's EMC: a base per chapter (`CHAPTER_ESSENCE` in `scripts/quests/book.py`) times a shape bonus (diamond x3, gear x4, +1 for size 2+). Start quests and the welcome quest pay nothing. Give a quest `essence(n)` in its rewards to set the amount by hand. A run with every quest pays about 970,000, without the sold islands.

What the Transmutation Lab sells, and which quests open it, is in `kubejs/data/alekseysprestige/lab.json`. `gen-quests.py` reads that file and adds the rewards to the quests it names. See [LAB.md](LAB.md).

## Prestige points, Tithes and Dispensations

- Milestones, the last quest of most side clusters and the turn-ins pay points once per run (`POINTS` in `scripts/quests/book.py`), with
  `/prestige award <points> <chapter>.<quest>`. Each paid quest also counts toward the ending.
- Chapters have a side cluster in a corner (`second_line` in `book.py`, `CLUSTERS` in `layout.py`): an open "Offering"
  in the early chapters, a sealed "Dispensation" later, which needs only its key from the prestige shop. "Tithes" are
  the turn-ins in The Sacrifice. The words are in `NAMES` in `layout.py`.
- `reward_title` in `gen-quests.py` names every command reward, so no raw command is shown.
- "The Terms" (`prologue`) is first: it explains prestige in checkmark quests. Keep it true to `docs/PRESTIGE.md`.
- `MAIN` and `SIDE` in `book.py` are the home chapters in play order, for the lab check. What players see is `GROUPS` in `structure.py`.
- Turn-ins: Tithes, Dispensations and island turn-ins only ask for things with no EMC. Use `bale(item, total)` (packs of 8
  around one string) or `sealed(item, count)` in `book.py`, and add new items to `GOODS` in `tribute.py`. The generator
  writes their KubeJS items, recipes, textures and EMC of 0. Only Offerings ask for things with EMC.
  Tithes, Dispensations and Offerings all take what they ask for (`second_line` sets this for the side clusters).
  `fluid(id, buckets)` asks for a liquid, filled through an FTB Quests Task Screen; list it in `FLUIDS` in `tribute.py`.
- Island lines are in the first chapter and open on the `prestige_island_<id>` stage. The team keeps that stage for good once it has started on the island.
