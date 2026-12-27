# Tech pack quest book

The FTB Quests files in `config/ftbquests/quests/` are generated. Don't edit them by hand
(or in-game) and commit, because the next generate overwrites them.

1. Edit the chapters in `scripts/quests/book.py`, and the quest descriptions in `scripts/quests/text.py` (every quest needs one: a joke plus a hint, not step-by-step instructions; point to the mod's own guide for big builds).
2. Run `python3 scripts/gen-quests.py`.
3. Commit both (quest text lives in `lang/en_us.snbt`), then run `packwiz refresh` at the repo root (the Sync mods action also does this).

Quest ids come from the chapter file name plus the quest key, so text and layout can change freely.
Renaming a key or a chapter file name gives the quest a new id and players lose progress on it.

`--ids <index.json>` checks every item id against a map of known ids and fails on unknown ones.

## Chapters
Main story, in play order (`MAIN` in `book.py`). The Terms comes first, then The Sacrifice (the Tithes), then:

- I. Exile: Ex Deorum basics, sieve, crucibles, cobble generator, the island quests
- II. Ore from Dust: meshes, ore chunks, diamonds, prosperity shards
- III. The Living Seed: inferium, crop sticks, analyzer, the crop tree up to diamond
- IV. The Athanor: Create
- V. The Foundry: Immersive Engineering
- VI. The Refinery: Mekanism 5x ore processing, Powah
- VII. The Lattice: backpacks, drawers, pipes, AE2
- VIII. The Descent: Wither, Dragon, Draconic Evolution, Chaos Guardian
- IX. Rifts: RFTools Dimensions, Extended Crafting, the Creative Energy Cell
- X. Magnum Opus: everything the Creative Energy Cell is made of

- The Judgement: The Terms, The Sacrifice: Tithes, The Two Letters.
- The Great Work: the ten numbered chapters above.
- The Handbook: the guide chapters (Comforts, Engines).
- The Lesser Works: Living Stock (chickens and bees), The Hermetic Art (Theurgy), Transmutation (ProjectE), Wings and Wands (jetpacks, Angel Ring, Building Gadgets, MekaSuit), The Atelier (Rechiseled, building wands, RFTools Builder).
- Beyond the Hub: The Worldgates (dungeons), What the Fire Left (Cold Athanor), Nine Small Flames (Broken Ring).

`worldgates` (The Worldgates) is a side chapter: nine dungeons, each quest giving the gate to the next (docs/WORLDGATES.md).

The story is the exiled Ninth Athanor (docs/VISION.md). Story lines live in `STORY` in `text.py` and are shown above
a quest's hint.

`verdict` (The Two Letters) holds the story toward both endings. Its two epilogues open on the mod's
`prestige_ending_returned` and `prestige_ending_replaced` stages.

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

Every quest pays each player Quintessence, the hub's EMC: a base per chapter (`CHAPTER_ESSENCE` in `scripts/quests/book.py`) times a shape bonus (diamond x3, gear x4, +1 for size 2+). Start quests and the welcome quest pay nothing. Give a quest `essence(n)` in its rewards to set the amount by hand. A run with every quest pays about 909,000.

What the Transmutation Lab sells, and which quests open it, is in `kubejs/data/alekseysprestige/lab.json`. `gen-quests.py` reads that file and adds the rewards to the quests it names. See [LAB.md](LAB.md).

## Prestige points, Tithes and Dispensations

- Milestones, the last quest of most side clusters and the turn-ins pay points once per run (`POINTS` in `scripts/quests/book.py`), with
  `/prestige award <points> <chapter>.<quest>`. Each paid quest also counts toward the ending.
- Chapters have a side cluster in a corner (`second_line` in `book.py`, `CLUSTERS` in `layout.py`): an open "Offering"
  in the early chapters, a sealed "Dispensation" later, which needs only its key from the prestige shop. "Tithes" are
  the turn-ins in The Sacrifice. The words are in `NAMES` in `layout.py`.
- `reward_title` in `gen-quests.py` names every command reward, so no raw command is shown.
- "The Terms" (`prologue`) is first: it explains prestige in checkmark quests. Keep it true to `docs/PRESTIGE.md`.
- Book order: `MAIN` is The Terms, The Sacrifice, then the story in play order; `GROUPS` are the folders.
- Turn-ins: Tithes, Dispensations and island turn-ins only ask for things with no EMC. Use `bale(item, total)` (packs of 8
  around one string) or `sealed(item, count)` in `book.py`, and add new items to `GOODS` in `tribute.py`. The generator
  writes their KubeJS items, recipes, textures and EMC of 0. Only Offerings ask for things with EMC.
  Tithes, Dispensations and Offerings all take what they ask for (`second_line` sets this for the side clusters).
  `fluid(id, buckets)` asks for a liquid, filled through an FTB Quests Task Screen; list it in `FLUIDS` in `tribute.py`.
- Island lines are in the first chapter and open on the `prestige_island_<id>` stage. The team keeps that stage for good once it has started on the island.
