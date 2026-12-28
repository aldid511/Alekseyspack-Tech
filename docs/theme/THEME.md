# Pack theme: the Ninth Athanor

The look for everything in the pack. Aleksey approved the server website on 2026-12-22 and asked for the
rest of the pack to follow it. The story behind the look is in `docs/VISION.md`.

**In one line:** Roman architecture run by alchemists, hanging in a violet void, lit from inside by arcane
furnaces, trimmed in antique gold.

## Palette

| Use | Hex |
|---|---|
| Void (deepest background) | `#11081a` |
| Night | `#1b0d32` |
| Raised background | `#1c0f2e` |
| Panel | `#261540` |
| Stone shadow | `#2b1d3d` |
| Deep violet | `#2e1149` |
| Stone | `#492c55` |
| Stone highlight | `#7e5379` |
| Arcane glow | `#b56cff` |
| Arcane glow, hot core | `#f0c4ff` |
| Antique gold (titles, borders) | `#d4af37` |
| Gold shadow | `#9a7b20` |
| Brass (machinery) | `#8a6a3a` |
| Text | `#e0dce6` |
| Muted text | `#b8b0c8` |

Roughly 80% dark violet and stone, 12% glow, 8% gold. Glow marks what is alive or clickable. Gold marks
rank and structure. Green, red and bright blue appear only where the game needs them (grass, warnings, water).

## Motifs

| Motif | Stands for | Use it for |
|---|---|---|
| Athanor: a tall furnace tower with a violet hearth | The faction | Hub centrepiece, emblem, title art |
| Nine small flames in a ring | The Ninth Athanor | Seals, borders, progress marks |
| Roman arches, colonnades, domes | The order they came from | Architecture, frames |
| Three hooded figures with gold masks, seated high | The Triumvirate | Prestige and judgement only |
| Concentric rings and alchemical glyphs | Transmutation, EMC | Floors, portals, node art |
| Broken floating rock | Exile | Backgrounds, island edges |
| Swirling rift | Created dimensions | Portals, late chapters |

Everything is original. No symbols, characters or art copied from any game or film.

## Art style

- Detailed pixel art, hard edges, no painterly blur. Scale with nearest neighbour only.
- Isometric or flat side-on. One light source that is violet and comes from inside the scene.
- No lettering in generated art. Text is drawn by the game or by code, never by the image model.
- Quest backgrounds keep the middle dim and calm so icons and dependency lines read. Detail goes to the edges.
- Character art is rare: the Triumvirate, and one small hooded alchemist for scale.

## Type

- **In game:** Minecraft's font. Headings in gold `#d4af37`, body in `#e0dce6`, hints in `#b8b0c8`.
  Banner labels use the 5x7 font in `scripts/quests/pixelart.py`.
- **Web:** Palatino (falling back to Georgia), headings in letterspaced capitals, Georgia for body text.

## Making more art

`tools/theme/gemini_art.py` holds the style prompt and the framing for each kind of image, and sends a
reference image with every request so new art matches.

```bash
python tools/theme/gemini_art.py quest "<chapter subject>" out.jpeg      # quest background, 4:3
python tools/theme/gemini_art.py scene "<subject>" out.jpeg              # wide scene, 16:9
python tools/theme/gemini_art.py icon "<object>" out.jpeg --lite         # emblem or node icon
python tools/theme/gemini_art.py hub "<area of the hub>" out.jpeg        # build concept
```

| Model | Used for | About, per image |
|---|---|---|
| `gemini-3-pro-image` (default) | Backgrounds, scenes | $0.14 |
| `gemini-3.1-flash-lite-image` (`--lite`) | Icons, drafts | $0.035 |

**All Gemini use in this project shares a $10 limit.** Log each batch in project memory. The key is in
`GEMINI_API_KEY` on Aleksey's computer: never print or commit it. Look at every image before using it:
the model adds buildings and ornament to anything meant to show an exact shape.

Subjects that fit the chapters that were painted first:

| Chapter | Subject to prompt |
|---|---|
| Exile | a lone broken island with a sieve and a cold crucible, the refuge far behind |
| Sifting | great sieves over the void, ore dust falling like starlight |
| Crop Sticks | a domed alchemical greenhouse with crystal crops in rows |
| The Athanor | a Roman aqueduct turning great arcane cogwheels and water wheels |
| Living Stock (now a wing of Resources) | a colonnaded menagerie with hives and roosts |
| The Foundry | a foundry hall with coke ovens, steel beams and hanging wires |
| The Refinery | a clean sealed laboratory of pipes and violet reaction vessels |
| The Lattice | a vaulted archive of stacked chests and floating crystals |
| Movement | a sky harbour of arches with winged devices |
| The Descent | a dark arena under a shattered dome, a dragon's shadow |
| Rifts | a ring gate opening onto many small worlds |

References (`docs/theme/reference/`): `hero`, `tribunal`, `sigil` and the five islands, as used on the
website. The island pictures show the starting shapes, not the theme's architecture.
Samples (`docs/theme/samples/`): `quest-background.jpeg` and `hub-concept.jpeg` show the two new uses.
The hub sample is a mood target, not a block-exact plan.

For FTB Quests, export backgrounds to `kubejs/assets/alekseyspack/textures/quests/` as PNG through the
quest generator, about 1024 px wide. Never edit generated quest files by hand.

## Block palette

Vanilla blocks do the building. All ids below exist in the 1.21.1 jars the pack's mods were checked against.

| Role | Blocks (`minecraft:`) |
|---|---|
| Floors | `deepslate_tiles`, `polished_blackstone`, inlay lines of `purpur_block` |
| Walls | `polished_blackstone_bricks`, `deepslate_bricks`, `blackstone_wall` |
| Columns | `polished_basalt`, `purpur_pillar`, `chiseled_polished_blackstone` capitals |
| Gold trim (sparingly) | `gilded_blackstone`, `waxed_cut_copper`, `gold_block` for the Triumvirate only |
| Glow | `amethyst_block`, `amethyst_cluster`, `crying_obsidian`, `end_rod`, `pearlescent_froglight` hidden under `purple_stained_glass` |
| Glass and portals | `purple_stained_glass`, `magenta_stained_glass`, `tinted_glass` |
| Furnishing | `purple_banner`, `purple_carpet`, `purple_candle`, `chain`, `lantern`, `lectern`, `chiseled_bookshelf` |

Modded accents, in the area they belong to:

| Area | Blocks |
|---|---|
| Athanor core | `extendedcrafting:crafting_core`, `extendedcrafting:pedestal`, `draconicevolution:energy_core`, `powah:energizing_orb` |
| Workshop | `create:large_cogwheel`, `create:shaft`, `create:brass_casing`, `create:copper_casing`, `create:fluid_tank`, `create:rose_quartz_lamp`, `create:metal_girder` |
| Archive and storage | `ae2:controller`, `ae2:quartz_vibrant_glass`, `ae2:fluix_block`, `create:item_vault` |
| Portal hall | `mekanism:teleporter_frame`, `mekanism:structural_glass`, `rftoolsdim:dimension_builder`, `ae2:spatial_pylon` |

**Modded machines in the hub are decoration and must not work.** Several are late-tier: a usable
`dimension_builder`, `energy_core` or `controller` in the hub would skip the progression gates, and a
breakable one would hand out the block. Block both breaking and right-clicking in the hub, except on the
things players are meant to use. Some of these also look bare without block data, so check each in game.
