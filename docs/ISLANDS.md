# Tech pack island presets

Skyblock Builder templates, built by `scripts/islands/gen_islands.py` (edit the script, then run it).
Pick one in the world creation screen under Customize, or as an op with `/skyblock manage islandShape <template>`.

| Name | Feel |
|---|---|
| Classic (default) | A tree on a 5x5 patch of grass. |
| Lone Tree | One grass block under a full tree. You spawn on the leaves. |
| Sapling | Hard mode: two dirt blocks and a sapling. |
| Pond | Easy mode: bigger island with an infinite water pond and some sand. |
| Old School | The L-shaped island from the old skyblock maps, with a chest of lava, ice and bone meal. |

All of them are our own builds of these well-known starts, not copies of another pack's files.

Planned: custom islands unlocked with prestige points, each with its own quest chapter. See [VISION.md](VISION.md).

## Islands sold for prestige points

Built by `scripts/islands/gen_unlock_islands.py` into `kubejs/data/alekseyspack/structure/islands/`. Name, price and
spawn point are in `kubejs/data/alekseysprestige/prestige_shop.json` (see [PRESTIGE.md](PRESTIGE.md)); the script stops
with an error if the two disagree. Until an island is bought, players see only its chapter name.

| Id | Name | Chapter | Price | How it plays |
|---|---|---|---|---|
| `cold_athanor` | Cold Athanor | What the Fire Left | 3 | Hard. A dead furnace on black rock, with no soil, trees or water. |
| `broken_ring` | Broken Ring | Nine Small Flames | 5 | Nine small shards in sight of each other, too far apart to jump. |

**Cold Athanor.** Wood comes from crimson stems. Nether wart and weeping vines regrow and rot into dirt in a crimson
barrel (ten to a block). Water is rain, caught in a barrel or wooden crucible. The chest in the hearth holds
three oak saplings, and leaves are the only way to silkworms, string and the sieve. If all three are lost, the Transmutation
Lab makes more. In return, lava, soul sand, nether wart and netherrack are there from the first minute.

**Broken Ring.** You start under an oak on one shard. Each of the other eight holds one thing the rest lacks, and the
gaps are five to eight blocks. One way round: water and clay, bees and moss, crops. The other way: stone and coal,
sand, lava, soul sand and nether wart. Both end at a chest with a bucket, iron and saplings.

To add another, write a function with `@unlock` in the script, run it, and add the shop entry it asks for.
