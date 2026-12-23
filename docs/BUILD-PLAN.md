# Build plan

The work that turns the pack into [VISION.md](VISION.md). Last updated 2026-12-23.

Aleksey has cleared all of it to be built. Each large update gets its own PR, merged once its checks pass, so Aleksey can later say which parts to change or remove. Where the vision is still undecided, build the suggestion and say so in the PR.

## Built

| Piece | PR | State |
|---|---|---|
| Island lock: claiming one island locks the other four | [3](https://github.com/aldid511/Alekseyspack-Tech/pull/3) | Merged |
| Quest book: a shape and painted scene for each chapter, the Ninth Athanor story, The Atelier and Magnum Opus | [5](https://github.com/aldid511/Alekseyspack-Tech/pull/5) | Open |
| Hub: World Forge, gate hall, tribunal, market | [6](https://github.com/aldid511/Alekseyspack-Tech/pull/6) | Merged; Aleksey has seen it in game |
| Prestige: team points, the judgement, key shop, island gates, new worlds start in the hub | [7](https://github.com/aldid511/Alekseyspack-Tech/pull/7) | Merged |
| Hub, second round: moving forge, Orrery of Worlds, paintings, people | [8](https://github.com/aldid511/Alekseyspack-Tech/pull/8) | Open |

Only the first hub has been seen running in the game. Everything else compiles or passes its checks, but hasn't been played.

## Under way

| Piece | Where |
|---|---|
| Bee and chicken story, EMC quests, prestige points and keys on quests | Thread "Redesign quest book layouts and art" |
| ProjectE, with everything that gives free EMC locked | Thread "Add EMC to the pack" |
| More hub: travel from the Orrery to the team's created worlds, trophy islands | Thread "Build the themed hub" |

## Left to build

Work in the same lane shares files, so run it one piece at a time, in this order. Different lanes can run side by side.

| Piece | Lane | Size | Needs first |
|---|---|---|---|
| A. Second quest lines | Quests | Large | Points and keys on quests |
| B. The Sacrifice | Quests | Medium | A |
| C. Island chapters and rewards | Quests | Large | B, F |
| D. Late-game recipes | Recipes | Medium | ProjectE merged |
| E. Coin shop refresh | Recipes | Small | D |
| F. Custom islands | Islands | Large | Nothing |
| G. Quality-of-life mods | Mods | Medium | Nothing |
| H. Sound | Mod code | Medium | The hub thread's current PR |
| I. Endings and endless mode | Mod code, then quests | Large | B, D, H |
| J. Version notes | Docs | Small | Nothing |
| K. Balance and playtest | All | Medium | Everything above |

**Can start now:** F, G and J.

### A. Second quest lines
The key shop already sells keys for chapters 6 to 13, but a key is worth buying only if the second line behind it is good. Give each of those chapters a full second line that starts with the key's `gamestage` task (see [PRESTIGE.md](PRESTIGE.md)). In chapters 1 to 5 both lines are open. Check first how much of this the "points and keys" work has already done.

**Done when:** every key in `prestige_shop.json` opens a line that exists.

### B. The Sacrifice
A chapter of repeatable turn-ins that pay prestige points. Each tier asks for something a factory can mass-produce, such as cobblestone, then steel, circuits and draconium. Repeatable turn-ins leave out the quest id, so they don't count toward the ending. Watch that one cheap automated item can't buy every key.

### C. Island chapters and rewards
One chapter with its own quest line for each custom island, hidden except for its name until the island is bought. Add an island-specific reward for each of the five current islands, and extra mass-produced turn-ins for the harder ones, at the normal point rate. The quests can read the real island from the `prestige_island_<id>` stage, which replaces the claim boxes from PR 3.

### D. Late-game recipes
Add a material found only in created worlds and use it in the best items. Change the Creative Energy Cell recipe to need it, because the recipe uses nothing from RFTools now. Keep EMC off the new material and everything made from it. The Magnum Opus quests list the cell's ingredients, so tell the quest thread what changed.

### E. Coin shop refresh
Add shelves for the new mods and the market in the hub. No item may be worth more EMC than it costs, or coins become free EMC.

### F. Custom islands
Design and build new islands sold in the key shop, following the [theme](theme/THEME.md). Ship them as structures, not Skyblock Builder templates, so they stay off the world creation screen. Start with two. Each needs a different way to play, not only a different look, and must be possible to finish from what it gives you. Pass the list to the quest thread for piece C.

### G. Quality-of-life mods
Pick a short list for storage, movement and building, each with a working NeoForge 1.21.1 build. The pack already has backpacks, drawers, AE2, jetpacks, Angel Ring, Building Gadgets, wands and Rechiseled, so only fill gaps. List each mod and its reason in the PR, so any of them can be dropped.

### H. Sound
The prestige scene uses vanilla sounds. Add original or freely licensed sound for the judgement, the World Forge, the gates and the hub. Record where each file came from and its licence.

### I. Endings and endless mode
The ending depends on how many prestige point quests the team has completed; the mod already keeps that count. There are two: the Concordance takes you back, or you replace it. Aleksey wants them fleshed out as much as possible, so give each its own scene, text and judgement. After the finale, open endless mode and unlock the items that give free EMC. Mod code first, then the quests that use it.

### J. Version notes
Write a chapter in `docs/versions/0.1.md` for each merged PR that doesn't have one yet.

### K. Balance and playtest
The numbers are guesses: point rewards, key prices, judgement grades, EMC values. The [timing write-up](https://claude.ai/artifact/TvsrhqeFtibWZ5mQCzH6v4) suggests a first prestige at about 27 hours. Aleksey plays; give them a short list of what to try.

## Rules while building

- **Mod before quests.** Merging publishes the prestige mod. Quests that use a new command or stage merge only after that release is in the pack.
- **Merge `main` first.** Almost every PR changes `index.toml` and `pack.toml`. Merge `main` in, then run `packwiz refresh`, rather than resolving those files by hand. The second of two mod PRs takes the next `mod_version`.
- **EMC ships with its locks**, never before them.
- **Compile on Aleksey's computer.** The cloud can't reach the Maven hosts. Don't control the computer to test; tell Aleksey when to boot.
- **Gemini has a $10 limit in total.** Log each spend in project memory before the next batch. The key is the `GEMINI_API_KEY` variable on Aleksey's computer: never print, copy or commit it.
