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
1. Exile: Ex Deorum basics, sieve, crucibles, cobble generator
2. Sifting: meshes, ore chunks, diamonds, prosperity shards
3. Crop Sticks: inferium, crop sticks, analyzer, the crop tree up to diamond
4. The Athanor: Create
5. Living Stock: chickens and bees (side chapter)
6. The Foundry: Immersive Engineering
7. The Refinery: Mekanism 5x ore processing, Powah
8. The Lattice: backpacks, drawers, pipes, AE2
9. Movement: jetpacks, Angel Ring, Building Gadgets, MekaSuit
10. The Atelier: Rechiseled, building wands, RFTools Builder (side chapter)
11. The Descent: Wither, Dragon, Draconic Evolution, Chaos Guardian
12. Rifts: RFTools Dimensions, Extended Crafting, the Creative Energy Cell
13. Magnum Opus: everything the Creative Energy Cell is made of

The story is the exiled Ninth Athanor (docs/VISION.md). Story lines live in `STORY` in `text.py` and are shown above
a quest's hint.

`verdict` (The Two Letters) holds the story toward both endings. Its two epilogues open on the mod's
`prestige_ending_returned` and `prestige_ending_replaced` stages.

## Not done yet
- AStages gating (quests only guide for now; items are not locked).
- Chicken and bee quests use checkmarks until their item ids are confirmed.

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

## Coins and the shop (QuestShop)

Every quest pays QuestShop coins automatically: a base per chapter (`CHAPTER_COINS` in `scripts/quests/book.py`) times a shape bonus (diamond x3, gear x4, +1 for size 2+). Start quests and the welcome quest pay nothing. Give a quest `coins(n)` in its rewards to set the amount by hand.

Shop shelves live in `kubejs/data/alekseyspack/questshop/` (`shop_categories/*.json`, `shop_entries/*.json`). "Garden and Orchard", "Survival Basics", "Builder's Yard" and "Alchemist's Counter" are open from the start. The others open via `unlock("<category>")` quest rewards:

| Shelf | Opened by |
|---|---|
| mob_drops | Infinite Rocks (cobblegen) |
| metals | Steel |
| nether | The Nether |
| the_end | The End |
| boss_drops | The Dragon |

Two more shelves are open from the start: "Builder's Yard" (building and storage mods) and "Alchemist's Counter" (EMC supplies).

**Price rule:** one coin buys at most 140 EMC of goods (ProjectE's default values), so no shelf is a cheaper way into EMC than another. Check new entries against it.

Players open the shop at the Quartermaster in the hub, with the sidebar button or with `/hqs shop`. The window is ours (`client/CoinShopScreen.java` in the prestige mod): one tab per category, sorted by `order`, with the first item as its icon and the goods in the order of the file. About 24 goods fit in a tab on small screens and 32 on others; more get a second page. Mob coin drops are off (`config/questshop-common.toml`).

## Prestige points, Tithes and Dispensations

- The last quest of each chapter's main line pays points once per run (`POINTS` in `scripts/quests/book.py`), with
  `/prestige award <points> <chapter>.<quest>`. Each paid quest also counts toward the ending.
- Chapters have a side cluster in a corner (`second_line` in `book.py`, `CLUSTERS` in `layout.py`): an open "Offering"
  in the early chapters, a sealed "Dispensation" later, which needs only its key from the prestige shop. "Tithes" are
  the turn-ins in The Sacrifice. The words are in `NAMES` in `layout.py`.
- `reward_title` in `gen-quests.py` names every command and shelf-unlock reward, so no raw command is shown.
- "The Terms" (`prologue`) is first: it explains prestige in checkmark quests. Keep it true to `docs/PRESTIGE.md`.
- Book order: `MAIN` is the story in play order with The Sacrifice after it; `GROUPS` are the folders.
- Island lines are in the first chapter and open on the `prestige_island_<id>` stage.
