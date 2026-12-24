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

**Endless mode** is the Athanor Sigil (`alekseyspack:athanor_sigil`). It has no recipe: the prestige mod gives one to each team member after the finale, once per run (see "The endings" in `PRESTIGE.md`). Collector and Tome recipes keep the sigil.

## No EMC value

`config/ProjectE/custom_emc.json` sets these to zero, so they can't be learned, bought or condensed, and anything crafted from them gets no value either: collectors, the Tome, the sigil, the Creative and Nitro Energy Cells, Wyvern / Awakened / Chaotic Cores, chaos shards, awakened draconium, the Extended Crafting ultimate, ender star and crystaltine materials, antimatter pellets, the Ultimate Energy Cube, insanium blocks and supremium blocks, Worldsalt, Worldhearts, Red Matter and its blocks, Iron's Spells' mithril and pyrium, and the turn-in Bales and Sealed items (written by `gen-quests.py`).

The file ships with the pack, so an update replaces values set in game with `/projecte setemc`.

## Sharing with teammates

Each player has their own EMC and learned items until they join an EMC team. TeamProjectE Reborn provides these teams. They are separate from the FTB team.

1. One teammate runs `/teamper invite <their friend's name>`.
2. The friend clicks Accept in chat. Their EMC and learned items are replaced by the team's while they are in it.
3. `/teamper members` lists the team, and `/teamper leave` leaves it. The owner can also `kick`, `transfer_ownership`, and turn `settings share_emc` or `share_knowledge` off (both start on).

Leaving gives back what you had before joining, unless a prestige has happened since. A lone player needs none of this.

## The hub

Hub EMC (Quintessence) is a separate, personal balance in the prestige mod, and a prestige leaves it alone. What the Transmutation Lab makes has no EMC on an island: see [LAB.md](LAB.md).

## Prestige

A prestige sets EMC to zero and forgets learned items for every member of the FTB team, online or not (Aleksey, 2026-12-23), and drops the saved copies from before they joined an EMC team. It empties the whole EMC team's pool, so keep EMC teams within one FTB team: anyone outside it loses the shared EMC too.

## Known limits

- Farms still turn into EMC: a cobblestone generator, sieves, crushers and crops make items, and any item with a value can be burned. Only free EMC with no items behind it is locked.
- The Philosopher's Stone still transmutes blocks in the world. Netherrack to nylium gains 1 EMC per click, by hand.
