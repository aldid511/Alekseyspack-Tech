---
name: questbook-and-generators
description: >-
  Use this skill whenever editing FTB Quests chapters, descriptions, layouts,
  banner art, Mystical Agriculture / AgriCraft crop mutations, or Skyblock
  Builder island templates in Alekseyspack: Tech.
---

# Tech Pack Generators Runbook

All FTB Quests SNBT files, AgriCraft mutation JSONs, and Skyblock Builder island `.nbt` files are **generated** from Python scripts in `scripts/`. Never hand-edit the generated output folders.

Read `docs/VISION.md` for the story and `docs/PRESTIGE.md` for how quests pay prestige points and check keys. Don't add prestige XP rewards; they do nothing.

## 1. FTB Quests Book (`scripts/gen-quests.py`)

1. Edit the source modules:
   - `scripts/quests/book.py` — chapters, quest keys, tasks, rewards, QuestShop coin multipliers, and Prestige XP rewards.
   - `scripts/quests/text.py` — quest titles and descriptions (every quest needs a short joke + a hint; point to the mod's own guide for big multiblocks).
   - `scripts/quests/layout.py` — hand-tuned `x/y` coordinates, chapter colors, subtitles, and section labels.
   - `scripts/quests/pixelart.py` — 5x7 pixel-font chapter banner renderer.
2. **Invariants to preserve:**
   - Never rename an existing chapter filename or quest key once players have started (IDs hash `chapter + key`).
   - Keep the top bit of quest IDs cleared (`& 0x7FFFFFFFFFFFFFFF`) — FTB Quests `2101.1.x` uses signed `Long.parseLong(hex, 16)` and silently randomizes IDs starting with `8–F`.
   - Ensure quest order matches recipe gates in `kubejs/server_scripts/progression.js`.
3. Regenerate:
   ```bash
   python3 scripts/gen-quests.py
   ```

## 2. Mystical Agriculture / AgriCraft Tree (`scripts/gen-ma-mutations.py`)

1. Edit `TREE`, `CHANCE`, or `ALL_CROPS` in `scripts/gen-ma-mutations.py`.
2. Regenerate mutations, EMI/JEI hiding script (`kubejs/client_scripts/hide_ma_crops.js`), and `docs/ma-crop-tree.md`:
   ```bash
   python3 scripts/gen-ma-mutations.py
   ```

## 3. Skyblock Island Presets (`scripts/islands/gen_islands.py`)

1. Edit island builders in `scripts/islands/gen_islands.py`.
2. Regenerate `config/skyblockbuilder/templates/islands/*.nbt` and `templates.json5`:
   ```bash
   python3 scripts/islands/gen_islands.py
   ```

## 4. Finalize Packwiz Index

Only run `packwiz refresh` during the single-thread completion step or in `@verifier` (never inside parallel `/swarm` feature workers):

```bash
packwiz refresh
python3 scripts/test-worlds/preserve.py index.toml "saves/TechTest/"
packwiz refresh
```
