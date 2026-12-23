# EMC (ProjectE)

ProjectE 1.1.0 adds EMC: burn items into it, buy learned items back with it.

## Gates

| Thing | State | Opens with |
|---|---|---|
| Philosopher's Stone, so the Transmutation Table (`projecte:transmutation_table`) | Early | Create (andesite alloy) |
| Condensers, Relays, Klein Stars, alchemical chest, furnaces | Open | Their own recipes (those using the stone come with Create) |
| Dark Matter (`projecte:dark_matter`), so all matter gear | Gated | AE2 engineering processors and a draconium core |
| Red Matter (`projecte:red_matter`), so Red Matter and Gem gear | No EMC, gated | 1 Worldsalt each ([LATE-GAME.md](LATE-GAME.md)) |
| Energy Collectors (`projecte:collector_mk1` to `mk3`), the only source of free EMC | Locked | Endless mode: the Athanor Sigil |
| Tome of Knowledge (`projecte:tome`), teaches every item | Locked | Endless mode: the Athanor Sigil |
| Alchemical Bags | Removed | They would carry items through a prestige |

**Endless mode** is the Athanor Sigil (`alekseyspack:athanor_sigil`): the finale's Creative Energy Cell and a nether star, and the cell is kept. Collector and Tome recipes keep the sigil. If the finale changes, change the sigil recipe in `kubejs/server_scripts/emc.js`.

## No EMC value

`config/ProjectE/custom_emc.json` sets these to zero, so they can't be learned, bought or condensed, and anything crafted from them gets no value either: collectors, the Tome, the sigil, the Creative and Nitro Energy Cells, Wyvern / Awakened / Chaotic Cores, chaos shards, awakened draconium, the Extended Crafting ultimate, ender star and crystaltine materials, antimatter pellets, the Ultimate Energy Cube, insanium blocks and supremium blocks, Worldsalt, Worldhearts, Red Matter and its blocks.

The file ships with the pack, so an update replaces values set in game with `/projecte setemc`.

## Prestige

A prestige sets each member's EMC to zero and forgets what they learned (Aleksey, 2026-12-23).

## Known limits

- Farms still turn into EMC: a cobblestone generator, sieves, crushers and crops make items, and any item with a value can be burned. Only free EMC with no items behind it is locked.
- The Philosopher's Stone still transmutes blocks in the world. Netherrack to nylium gains 1 EMC per click, by hand.
