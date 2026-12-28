# AGENTS.md — Alekseyspack: Tech

Canonical engineering & orchestration guide for AI coding agents (Antigravity, Orchestrator, `/swarm`, subagents, and Claude Code via `CLAUDE.md`).

## 1. Stack & Pinned Versions
- **Minecraft:** `1.21.1` (do **not** migrate to `26.x`; core tech mods — Create, IE, Mekanism, AE2, Draconic Evolution, RFTools Dimensions, FTB Quests — are anchored on `1.21.1` NeoForge).
- **Mod Loader:** NeoForge `21.1.268` (pinned in `pack.toml` and `custom-mods/alekseysprestige/gradle.properties`).
- **Java / Build:** Java `21`, Gradle `8.14.3`, `net.neoforged.moddev` `2.0.150`.
- **Pack Manager:** `packwiz` (`pack.toml` and `index.toml` live at the **repository root**).
- **Sibling Repo:** The 7D2D blood-moon defense modpack lives separately in [`aldid511/Alekseyspack`](https://github.com/aldid511/Alekseyspack).

### Direction
The pack is moving to a new story, prestige and EMC design. Read [`docs/VISION.md`](docs/VISION.md) before changing quests, prestige, recipes, islands or art, and don't extend what it lists under "What this replaces". The work is split up in [`docs/BUILD-PLAN.md`](docs/BUILD-PLAN.md) by lane; work in one lane shares files, so check nobody else is in it before you start.

### Working agreement
Set by Aleksey on 2026-12-23.
1. **Plan before big builds.** For a new system, a pivot, or anything that touches more than one lane, first send a short plan: everything it changes, and your questions. Build after Aleksey says yes. Small fixes go straight in.
2. **Record decisions right away.** When Aleksey decides something, put it in [`docs/VISION.md`](docs/VISION.md) in the next commit, and take out what it replaces. Before a merge, check the PR against that file. After a pivot, check the quests, shop text, docs, version notes and website too.
3. **Fewer, bigger releases.** Collect finished feedback into one release with one numbered playtest list: what to do, what should happen, and what nobody has seen in the game yet. Bump `mod_version` once for the batch. Anything that blocks Aleksey's testing ships right away.
4. **The game must start before a merge.** See "Game tests" in section 4.
5. **The mod compiles on GitHub**, not on Aleksey's PC.

## 2. Generated Files — NEVER Edit by Hand
The following paths are **overwritten by generators**. Always edit the generator scripts and re-run them:

| Generated Output (DO NOT HAND-EDIT) | Source of Truth to Edit | Regenerate Command |
|---|---|---|
| `config/ftbquests/quests/**` & `kubejs/assets/alekseyspack/textures/quests/*.png` | `scripts/quests/{book,guides,structure,story,text,layout,pixelart}.py` | `python3 scripts/gen-quests.py` |
| Turn-in goods: `kubejs/startup_scripts/tribute_items.js`, `kubejs/server_scripts/tribute_recipes.js`, `kubejs/assets/alekseyspack/textures/item/tribute/`, and their entries in `config/ProjectE/custom_emc.json` | `scripts/quests/tribute.py` & `book.py` | `python3 scripts/gen-quests.py` |
| `kubejs/data/alekseysprestige/lab_quests.json` (quest names for the lab) | `kubejs/data/alekseysprestige/lab.json` & `scripts/quests/book.py` | `python3 scripts/gen-quests.py` |
| `kubejs/data/alekseyspack/agricraft/mutations/*.json`, `kubejs/client_scripts/hide_ma_crops.js`, `docs/ma-crop-tree.md` | `scripts/gen-ma-mutations.py` | `python3 scripts/gen-ma-mutations.py` |
| `kubejs/data/alekseyspack/recipe/sieve/` & `compressed_sieve/` (the pack's own sieve drops) | `scripts/gen-sieve.py` | `python3 scripts/gen-sieve.py` |
| `config/skyblockbuilder/templates/islands/*.nbt` & `templates.json5` | `scripts/islands/gen_islands.py` | `python3 scripts/islands/gen_islands.py` |
| `kubejs/data/alekseyspack/structure/islands/*.nbt` (islands sold for prestige points) | `scripts/islands/gen_unlock_islands.py` | `python3 scripts/islands/gen_unlock_islands.py` |
| Hub blocks in `custom-mods/alekseysprestige/src/main/resources/`: `sculptures.json`, `blockstates/`, `models/block/sculpt/`, `textures/block/sculpt/`; also `scripts/islands/sculpt_parts.json` | `scripts/islands/sculpt.py` | `python3 scripts/islands/sculpt.py` |
| Hub paintings and skins in the mod's resources: `textures/painting/`, `textures/entity/npc/`, `data/alekseysprestige/painting_variant/` | `scripts/islands/hub_art.py` | `python3 scripts/islands/hub_art.py <folder with the pictures>` |
| The Depths in the mod's resources: `data/alekseysprestige/worldgen/`, `dimension/`, `dimension_type/`, `loot_modifiers/mithril/`, `loot_table/mithril/`, and `data/irons_spellbooks/`, `data/cataclysm/` | `scripts/gen-depths.py` | `python3 scripts/gen-depths.py <mcmeta 1.21.1-data-json> <Iron's Spells sources>` |
| Worldgate and Hub Recall textures, models, blockstates and gate drops in the mod's resources | `scripts/depths_art.py` | `python3 scripts/depths_art.py` |
| `docs/hub/hub-plan.svg` | `scripts/islands/hub_plan.py` | `python3 scripts/islands/hub_plan.py` |
| `custom-mods/alekseysprestige/src/main/resources/data/alekseysprestige/structure/hub.nbt` | `scripts/islands/hub.py` (reads the two above) | `python3 scripts/islands/hub.py` |
| `server/datapack/**`, `server/STORE-COMMANDS.md` | `server/cosmetics.json` & `server/gen_cosmetics.py` | `python3 server/gen_cosmetics.py` |
| `scripts/gametest/quest_path.json` (what the server game test plays) | `scripts/quests/structure.py` | `python3 scripts/gen-quests.py` |
| `index.toml` & `pack.toml` `[index] hash` | `.packwizignore` + tracked pack files | `packwiz refresh` |

### Critical FTB Quests Invariants
- **Quest ID stability:** IDs derive from the *home* chapter filename in `book.py` + `quest_key`. To show a quest in another chapter, change `structure.py`, not its home. Never rename an existing quest key or home chapter once players have progress, or their progress resets.
- **Signed 64-bit Hex Parse Bug:** FTB Quests `2101.1.x` parses hex IDs with `Long.parseLong(hex, 16)`, which rejects leading digits `8–F` and silently assigns random IDs (breaking `lang/en_us.snbt`). `gen-quests.py` clears the top bit (`& 0x7FFFFFFFFFFFFFFF`); keep that logic intact.
- **Progression order:** `kubejs/server_scripts/progression.js` hard-gates each tier's entry machine on the previous tier (`Create → IE → Mekanism/Powah → AE2 → Draconic → RFTools Dimensions`). Keep quest dependencies aligned with recipe gates.

## 3. Multi-Agent Orchestration & `/swarm` Partitioning
When splitting tasks across parallel workers (`/swarm`, `/teamwork`, or background subagents), assign **non-overlapping file ownership**:

| Worker Role | Owned Paths | Must NOT Touch |
|---|---|---|
| `@prestige-mod` | `custom-mods/alekseysprestige/src/**`, `build.gradle` | `gradle.properties` (`mod_version`), `index.toml`, `pack.toml` |
| `@quests` | `scripts/quests/**`, `scripts/gen-quests.py`, `docs/QUESTS.md` | `kubejs/server_scripts/**`, `index.toml`, `pack.toml` |
| `@progression` | `kubejs/server_scripts/**`, `kubejs/data/alekseyspack/recipe/**`, `kubejs/data/alekseysprestige/**` | `scripts/quests/**`, `index.toml`, `pack.toml` |
| `@crops-islands` | `scripts/gen-ma-mutations.py`, `scripts/islands/**`, `docs/ISLANDS.md` | `index.toml`, `pack.toml` |
| `@verifier` | Runs builds, executes generators, runs `packwiz refresh`, bumps `mod_version` once at integration time | Feature logic unless fixing a reported build/index failure |

### Conflict-Free Versioning Rules
1. **Compile on GitHub:** Push Java changes to a work branch. `custom-mods.yml` compiles every push that touches `custom-mods/`; read the result before going on. Never merge or build on a commit that didn't compile. Compiling locally is fine where the Maven hosts can be reached, but never needed.
2. **Defer `packwiz refresh` and `mod_version` bumps to the final integration/verifier step:** Parallel workers touching `index.toml`, `pack.toml`, or `mod_version` will collide. Let `@verifier` (or the final commit before PR) run generators + `packwiz refresh` once.
3. **Keep `.packwizignore` strict:** Repo-level dev files (`AGENTS.md`, `CLAUDE.md`, `.agents/**`, `custom-mods/**`, `scripts/**`, `server/**`, `docs/**`) must stay in `.packwizignore` so they never leak into players' `.minecraft/` folders via `index.toml`.

### Version Notes
- Each minor version has one file, `docs/versions/<major>.<minor>.md` (`0.1.md`, `0.2.md`, ...). Create it when work on that version starts.
- Inside it, each small tweak gets a numbered chapter (`## 0.1.1: <title>`, `## 0.1.2: <title>`, ...). Add the chapter in the same PR as the change.

## 4. Verification Checklist Before Opening/Merging a PR

### Game tests
`.github/workflows/game-tests.yml` runs on every pull request. If `custom-mods/`, `mods/`, `kubejs/` or the loader version changed, it compiles the mod, starts the pack on a new server, and starts the real game, makes the release's debug world and goes to the hub. Otherwise it passes right away.
- **Never merge while the "Game tests" check is failing or running.** The reason for a failure is at the end of the failed job's log.
- A new `mod_version` on `main` is published only after the same tests pass there.
- They catch crashes, a game that hangs, errors from our mod, and KubeJS scripts or recipes that don't load. They don't judge how anything looks or plays, so that still goes on the playtest list.
- If a change moves the hub or renames `/hub`, update `scripts/gametest/visit_hub.js` in the same PR.
- Run "Sync mods" on a work branch, never on `main`.

### Debug world for the release
No world is shipped. The "New debug world" button on the title screen makes one on the player's PC from `config/alekseysprestige/debug_worlds.json`. In every release, rewrite its `release` entry for what changed: `version` (must equal `mod_version`, the game tests check it), a one-line `description`, `mode`, `island`, the `commands` that set the test up, and `steps`, the in-game debug menu (Esc, then "Debug menu"): one short step per playtest item, in order, as `text`, plus `button` and `commands` where a command can set that step up. The presets have `steps` too; keep them working. The client game test builds that world, fails if a setup command doesn't run or if a menu command of the release doesn't parse. A change with no new `mod_version` can update the entry too.

### Before the PR
```bash
# 1. Push, and check that "Build custom mods" passes (if custom-mods/ changed)

# 2. Re-run any modified generators
python3 scripts/gen-quests.py
python3 scripts/gen-ma-mutations.py
python3 scripts/islands/gen_islands.py
python3 scripts/islands/gen_unlock_islands.py

# 3. Refresh Packwiz index
packwiz refresh

# 4. Sanity-check index.toml contains zero dev/agent paths
! grep -E '^(file = ")(custom-mods|scripts|docs|\.agents|\.github|AGENTS|CLAUDE)' index.toml
```
