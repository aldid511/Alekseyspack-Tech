# Dungeon Worldgates

Nine gates lead to nine dungeons from Iron's Spells 'n Spellbooks. The last one is the boss lair.

## For players

- The chapter The Worldgates opens after The Descent's first quest. Its first quest gives the tier I gate and the Hub Recall.
- Place a gate anywhere with two free blocks above it. Walk into the portal and you stand in front of its dungeon, or inside it for tiers VIII and IX. Break the gate to take it along.
- A gold gate where you land leads back to the gate you came through.
- Killing a dungeon's guardian finishes its quest, which gives the next gate. A gate won't let you in before the guardian of the tier below has fallen in this run.
- Hub Recall: right-click, wait 3 seconds, and you are in the hub.
- Right-click a gate to see where it leads. Sneak and right-click with an empty hand to swap an unfinished dungeon for a new one, once per Minecraft day. This is for a guardian that got lost.
- A prestige closes every dungeon. The next run gets new ones, with full chests.

| Tier | Dungeon | Guardian |
|---|---|---|
| I | Mangrove Hut | Apothecarist |
| II | Impaled Icebreaker | 12 strays |
| III | Mountain Tower | Cryomancer |
| IV | Pyromancer Tower | Pyromancer |
| V | Evoker Fort | Archevoker |
| VI | Ice Spider Den | Ice spider |
| VII | Ancient Battleground | 5 citadel keepers |
| VIII | Catacombs | Dead King |
| IX | Citadel | Tyros, called with the Cinderous Soulcaller |

The tiers are Claude's reading of the mod's mobs and loot, not a fight-tested order.

## For testing

`/testkit <tier>` (needs cheats) gives the gear that should just beat a dungeon's guardian and takes you there, also if the tiers below aren't done. Used again after the guardian fell, it leads to a fresh dungeon. The kits are in `TestKit.java` and are guesses from the guardians' health and damage. Switch to survival to fight.

## How it works

- The dimension is `alekseysprestige:depths`. The ground has no ores. Mithril comes only from dungeon chests and the last two bosses.
- Each dungeon stands in the middle of its own 1024-block square, so a gate knows where it is. `DungeonPlacement` in the mod picks the square from the tier and a slot number.
- Every team gets a new slot per tier and run. Nothing is deleted.
- The code is in `custom-mods/alekseysprestige/src/main/java/dev/aleksey/prestige/depths/`. `Dungeon.java` holds the tier order; `DUNGEONS` in `scripts/gen-depths.py` must match it.

## Files to edit

- `scripts/gen-depths.py`: terrain, biomes, mobs, mithril chances, the soulcaller recipe.
- `scripts/depths_art.py`: textures, models and what a gate drops.
- `scripts/quests/`: the quest chapter.
