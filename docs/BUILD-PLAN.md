# Build plan

The work that turns the current pack into [VISION.md](VISION.md). **Nothing here starts until Aleksey says the patch is fleshed out.**

## Pieces of work

Sizes are relative. Owners are the roles in [AGENTS.md](../AGENTS.md).

| # | Piece | Owner | Size | Needs first |
|---|---|---|---|---|
| 1 | Prestige points, keys and islands | `@prestige-mod` | Large | Nothing |
| 2 | Hub | `@crops-islands` | Medium | Nothing |
| 3 | The prestige moment | `@prestige-mod` | Large | 1, 2 |
| 4 | EMC mod and its gates | `@progression` | Large | Answer on: how early EMC arrives |
| 5 | Late-game recipes | `@progression` | Medium | 4 |
| 6 | Quest generator features | `@quests` | Medium | PR 3 merged; the names agreed in piece 1 |
| 7 | Quality-of-life mods | `@progression` | Small | Aleksey's pick of mods |
| 8 | Chapters and story text | `@quests` | Large | 1, 4, 5, 6, 7; answers on: the goal, the endings, extra island quests |
| 9 | Art and sound | On Aleksey's computer | Large | One approved sample scene; 6 to show scenes in game |
| 10 | Integration and playtest | `@verifier` | Medium | Everything in the release |

Pieces 1, 2, 4 and 6 can run side by side once their answers are in. These share files, so run them one after another: 1 then 3, 4 then 5, 6 then 8.

### 1. Prestige points, keys and islands
- Replace XP, the bar and pending points with a points balance, shared by the team, that only quests add to. Today every player has their own. Make sure a quest pays the team once, not once per member. Remove the perks.
- Store which islands are unlocked and which one the player is on. The mod places the island, so the quest book can follow it instead of trusting a click. That replaces the island claim quests from PR 3 later on.
- Count completed prestige point quests and keep the count through resets, because it decides the ending.
- Store owned keys. FTB Quests has supported team stages [since 2101.1.20](https://github.com/FTBTeam/FTB-Quests/blob/main/CHANGELOG.md) and the pack has 2101.1.41, so a key can be a team stage. Test that stages survive `ftbquests change_progress ... reset-all`; if not, the mod grants them again after the reset.
- Check on the server that a purchase happens during a prestige. Today `buyPerk` accepts one at any time.
- Fix team play: a prestige now resets quests for the whole team but wipes only the player who pressed the button.
- Keep keys, unlocked islands and unspent points through the reset. Decide what happens to points and perks in existing saves.
- Update the mod's description (`neoforge.mods.toml`), `en_us.json` and the class comments, which all describe the XP bar.

**Done when:** a quest reward adds points, a key bought during a prestige opens its line, and a purchase at any other time is refused.

### 2. Hub
- Build the hub in the island generator. `templates.json5` has an unused `mainSpawnIsland` setting; check whether it can hold the hub.
- The world creation screen offers every island in `templates.json5`. The five current ones stay there. Find a way to hide custom ones that still lets the mod place them.
- Mark an arrival spot for the teleport. Keep the hub unbreakable and safe from mobs.

**Done when:** a new world has the hub and players can't damage it.

### 3. The prestige moment
- Add a command players can run. All of `/prestige` is operator-only today.
- Fade out, sound, story text, a judgement that depends on the run, teleport the team, fade in, open the key shop.
- Save the open shop on the server, so a crash doesn't cost the player their purchase. Ask for confirmation before closing it.
- Sell keys and islands in the shop. Show a locked island only by its chapter's name.
- From the hub, let the player pick one of their unlocked islands and go there. Check that the coin shop opens in both places.

**Done when:** the sequence works in singleplayer and with two players on a server, including a disconnect halfway.

### 4. EMC mod and its gates
- Add ProjectE. It has a [NeoForge 1.21.1 release](https://www.curseforge.com/minecraft/mc-mods/projecte) (PE1.1.0). Find out first how that version sets and removes EMC values.
- Make the Transmutation Table available early, at the point Aleksey picks, through its recipe in `progression.js`.
- Lock everything that gives free EMC, such as collectors, until endless mode, which opens after the finale. Leave condensers and anything else that only converts items unlocked.
- Remove EMC from the best items: cores, the Ultimate Catalyst, the Creative Energy Cell and its main parts.
- Early EMC can make sieving, crops and ore processing pointless, so review the values of cheap, farmable items first. Look for loops where crafting, crops, chickens, bees or 5x ore processing make EMC from nothing.

**Done when:** no gated item can be transmuted, nothing gives free EMC before endless mode, and every tier's entry machine still needs the tier before it.

### 5. Late-game recipes
- Add a material found only in created dimensions, and use it in the best items.
- Change the Creative Energy Cell recipe to need it. The recipe uses nothing from RFTools now, so it can be crafted without one (only the quest asks for it).

**Done when:** the finale can't be crafted without spending time in a created world.

### 6. Quest generator features
- Add: prestige point rewards, lines locked by a key, repeatable turn-ins, and a full background scene per chapter, and island chapters that show only their name until unlocked.
- Replace `prestige_xp()` in `book.py`, which pays XP for almost every quest.
- Keep chapter file names and quest keys. Titles can change freely.

**Done when:** a test chapter shows two lines, one locked, over a background scene.

### 7. Quality-of-life mods
- Propose a short list for storage, movement and building, each with a working 1.21.1 NeoForge build. The pack already has backpacks, drawers, AE2, jetpacks, Angel Ring, Building Gadgets and wands, so only fill gaps.

### 8. Chapters and story text
- Rewrite chapter titles and all quest text for the exiled alchemists. Keep the style: a quip plus a hint.
- Split each chapter into two lines, and set point rewards and key prices together, so the first prestige can always buy at least one key.
- Add chapters for EMC, the sacrifice and the finale, and turn Storage and Getting Around into the quality-of-life chapters.
- Write one chapter with its own quest line for each custom island. Add the island rewards, and the extra turn-ins for harder islands if Aleksey keeps them. No island multiplies prestige points.
- Write the endings, chosen by the number of prestige point quests completed.

This is too big for one PR. Do one chapter first as a sample, then the rest in small groups.

### 9. Art and sound
- Make one chapter scene and get Aleksey's approval before making more.
- Use free Minecraft world-generation tools, or Aleksey's Gemini API key. **The limit is $10 in total, across all work.** Log each spend in project memory before starting the next batch.
- The key is the `GEMINI_API_KEY` variable on Aleksey's computer. Work that uses it runs there. Never print it, copy it or commit it.
- Use original characters and symbols. FFXIV is a mood reference, not a source.
- Island types and upgrades are part of this too. Hand finished island designs to `@crops-islands`.

### 10. Integration and playtest
- Run the checklist in AGENTS.md, refresh the index, and bump `mod_version` once.
- Play the first prestige from start to finish on an easy island and a hard one.

## Release order

1. Merge [PR 2](https://github.com/aldid511/Alekseyspack-Tech/pull/2) (version notes) and [PR 3](https://github.com/aldid511/Alekseyspack-Tech/pull/3) (island lock).
2. Release the new prestige jar before the quests that use it. The workflow adds the jar to the pack only after a merge to `main`, so quests in the same PR would call a command players don't have yet. Keep `/prestige addxp` as a command that does nothing until the new quests are out.
3. Ship EMC only together with its gates (piece 4 as a whole).
4. Give each merged piece its own chapter in `docs/versions/`.

## Where the old direction still lives

| Place | What it still says | Changes in |
|---|---|---|
| `custom-mods/alekseysprestige/` (code, description, `en_us.json`) | XP bar, perk shop, Classic island after each prestige | 1, 3 |
| `scripts/quests/book.py`, `scripts/gen-quests.py` | Almost every quest pays prestige XP | 6 |
| `scripts/quests/text.py`, `layout.py` | A lone castaway; the cell is the end of the book | 8 |
| `kubejs/server_scripts/recipes.js` | A Creative Energy Cell recipe that needs no created world | 5 |
| `scripts/islands/gen_islands.py` | Five islands and no hub | 2, 9 |
