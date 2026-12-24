# Build plan

The work that turns the pack into [VISION.md](VISION.md). Last updated 2026-12-24.

Aleksey has cleared all of it to be built. Each large update gets its own PR, merged once its checks pass, so Aleksey can later say which parts to change or remove. Where the vision is still undecided, build the suggestion and say so in the PR.

## Built

All merged.

| Piece | PR |
|---|---|
| Quest book: shapes, painted scenes, the story, The Atelier and Magnum Opus | [5](https://github.com/aldid511/Alekseyspack-Tech/pull/5) |
| Hub: World Forge, gate hall, tribunal, Orrery, paintings, people. Guide: [HUB.md](HUB.md) | [6](https://github.com/aldid511/Alekseyspack-Tech/pull/6), [8](https://github.com/aldid511/Alekseyspack-Tech/pull/8), [21](https://github.com/aldid511/Alekseyspack-Tech/pull/21), [32](https://github.com/aldid511/Alekseyspack-Tech/pull/32), [33](https://github.com/aldid511/Alekseyspack-Tech/pull/33) |
| Prestige: team points, officers, the judgement, the key shop, island gates. Guide: [PRESTIGE.md](PRESTIGE.md) | [7](https://github.com/aldid511/Alekseyspack-Tech/pull/7), [15](https://github.com/aldid511/Alekseyspack-Tech/pull/15), [38](https://github.com/aldid511/Alekseyspack-Tech/pull/38) |
| Quality-of-life mods | [11](https://github.com/aldid511/Alekseyspack-Tech/pull/11) |
| Prestige points, chapter keys and the second lines (Offerings and Dispensations) | [12](https://github.com/aldid511/Alekseyspack-Tech/pull/12), [36](https://github.com/aldid511/Alekseyspack-Tech/pull/36) |
| EMC with its gates, the Transmutation chapter, sharing between teammates. Guide: [EMC.md](EMC.md) | [13](https://github.com/aldid511/Alekseyspack-Tech/pull/13), [22](https://github.com/aldid511/Alekseyspack-Tech/pull/22), [41](https://github.com/aldid511/Alekseyspack-Tech/pull/41) |
| Islands sold for points: Cold Athanor and Broken Ring. Guide: [ISLANDS.md](ISLANDS.md) | [14](https://github.com/aldid511/Alekseyspack-Tech/pull/14) |
| Bee and chicken chapter | [16](https://github.com/aldid511/Alekseyspack-Tech/pull/16) |
| Original sounds | [17](https://github.com/aldid511/Alekseyspack-Tech/pull/17) |
| The Sacrifice, and a chapter for each sold island | [18](https://github.com/aldid511/Alekseyspack-Tech/pull/18) |
| The Two Letters, the two endings and endless mode | [20](https://github.com/aldid511/Alekseyspack-Tech/pull/20), [27](https://github.com/aldid511/Alekseyspack-Tech/pull/27), [28](https://github.com/aldid511/Alekseyspack-Tech/pull/28) |
| Late-game recipes: Worldsalt and the Worldheart. Guide: [LATE-GAME.md](LATE-GAME.md) | [23](https://github.com/aldid511/Alekseyspack-Tech/pull/23), [24](https://github.com/aldid511/Alekseyspack-Tech/pull/24) |
| Official server scripts and cosmetics. Never run on a real server. Guides: [SERVER.md](SERVER.md), [SERVER-STORE.md](SERVER-STORE.md) | [26](https://github.com/aldid511/Alekseyspack-Tech/pull/26) |
| Start-up crash and unobtainable quest items fixed | [30](https://github.com/aldid511/Alekseyspack-Tech/pull/30), [31](https://github.com/aldid511/Alekseyspack-Tech/pull/31) |
| Shaders, ambience and the night sky | [34](https://github.com/aldid511/Alekseyspack-Tech/pull/34), [39](https://github.com/aldid511/Alekseyspack-Tech/pull/39) |
| The Terms, which explains prestige to players | [37](https://github.com/aldid511/Alekseyspack-Tech/pull/37), [42](https://github.com/aldid511/Alekseyspack-Tech/pull/42) |
| The Transmutation Lab, which replaced coins and the coin shop. Guide: [LAB.md](LAB.md) | [44](https://github.com/aldid511/Alekseyspack-Tech/pull/44) |
| Theurgy and Iron's Spells. Guide: [MAGIC.md](MAGIC.md) | [46](https://github.com/aldid511/Alekseyspack-Tech/pull/46) |
| Dungeon Worldgates, the Depths and the Hub Recall. Guide: [WORLDGATES.md](WORLDGATES.md) | [47](https://github.com/aldid511/Alekseyspack-Tech/pull/47) |

Aleksey has played the hub, the lab, prestiges, the judgement, the key shop, an ending and the dungeon gates (2026-12-24). EMC sharing, dungeon fights, the sold islands beyond their start and the late game have not been played yet.

## Under way

| Piece | Where |
|---|---|
| Automatic server and client tests for the mod, and building it on GitHub | [43](https://github.com/aldid511/Alekseyspack-Tech/pull/43) |

## Left to do

- **Balance and playtest.** The numbers are guesses: point rewards, key, island and lab prices, Quintessence payouts, judgement grades, EMC values and the 45 quests for the second ending. The [timing write-up](https://claude.ai/artifact/TvsrhqeFtibWZ5mQCzH6v4) suggests a first prestige at about 27 hours.
- **The ending.** Aleksey wants to change it and will say how. Leave it alone until then.
- **The unconfirmed suggestions** in [VISION.md](VISION.md#not-decided-yet).

## Rules while building

- **Work in the same lane shares files** (quests, recipes, mod, docs), so run it one piece at a time. Different lanes can run side by side.
- **After a change of direction, check the rest.** Search quests, lab text, docs, version notes and the website for the old rule before calling the change done.
- **Mod before quests.** Merging publishes the prestige mod. Quests that use a new command or stage merge only after that release is in the pack.
- **Merge `main` first.** Almost every PR changes `index.toml` and `pack.toml`. Merge `main` in, then run `packwiz refresh`, rather than resolving those files by hand. The second of two mod PRs takes the next `mod_version`.
- **EMC ships with its locks**, never before them.
- **Compile on GitHub.** The cloud can't reach the Maven hosts, so push to a work branch and read the "Build custom mods" run. "Game tests" must pass before a merge. Don't control Aleksey's computer to test; tell Aleksey when to boot.
- **Gemini has a $10 limit in total.** Log each spend in project memory before the next batch. The key is the `GEMINI_API_KEY` variable on Aleksey's computer: never print, copy or commit it.
