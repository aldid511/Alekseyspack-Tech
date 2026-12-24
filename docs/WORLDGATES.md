# Dungeon Worldgates

Nine gates lead to nine dungeons: six from Iron's Spells 'n Spellbooks and three from L_Ender's Cataclysm. The last one is the boss lair.

## For players

- The chapter The Worldgates opens after The Descent's first quest. Its first quest gives the tier I gate and the Hub Recall.
- Place a gate anywhere with two free blocks above it. Walk into the portal and you stand in front of its dungeon, or inside it for tiers V, VI, VIII and IX. Break the gate to take it along.
- A gold gate where you land leads back to the gate you came through.
- Killing a dungeon's guardian finishes its quest, which gives the next gate. A gate won't let you in before the guardian of the tier below has fallen in this run.
- Hub Recall: right-click, wait 3 seconds, and you are in the hub.
- Right-click a gate to see where it leads. Sneak and right-click with an empty hand to swap an unfinished dungeon for a new one, once per Minecraft day. This is for a guardian that got lost.
- A prestige closes every dungeon. The next run gets new ones, with full chests.

| Tier | Dungeon | Guardian |
|---|---|---|
| I | Mangrove Hut | Apothecarist |
| II | Pyromancer Tower | Pyromancer |
| III | Evoker Fort | Archevoker |
| IV | Ice Spider Den | Ice spider |
| V | Catacombs | Dead King |
| VI | Ancient Factory (Cataclysm) | The Harbinger, woken with a nether star |
| VII | Frosted Prison (Cataclysm) | Maledictus, behind the Door of Seal, which a strange key opens |
| VIII | Acropolis (Cataclysm) | Scylla |
| IX | Citadel | Tyros, called with the Cinderous Soulcaller |

Aleksey took out the Impaled Icebreaker, the Mountain Tower and the Ancient Battleground after playing them (2026-12-24). The three from Cataclysm took their place. The tiers are Claude's reading of the mod's mobs and loot, not a fight-tested order.

## Cataclysm's license

The code is CC BY-NC-ND 4.0 and the art is all rights reserved. The pack only links to the mod's download and copies nothing from it. Its license is non-commercial, so **ask the author (L_Ender) for written permission before the server sells anything**, or take gates VI to VIII out first.

## For testing

`/testkit <tier>` (needs cheats) gives the gear that should just beat a dungeon's guardian and takes you there, also if the tiers below aren't done. Used again after the guardian fell, it leads to a fresh dungeon. The kits are in `TestKit.java` and are guesses from the guardians' health and damage. Switch to survival to fight.

## How it works

- The dimension is `alekseysprestige:depths`. The ground has no ores. Mithril comes only from dungeon chests and the last five bosses.
- Each dungeon stands in the middle of its own 1024-block square, so a gate knows where it is. `DungeonPlacement` in the mod picks the square from the tier and a slot number.
- Cataclysm's three dungeons are always built the same, so `Landing.java` puts players near a fixed spot in the Factory and the Acropolis. The Factory's walls hold about 50 ore blocks as decoration, 4 of them ancient debris.
- Every team gets a new slot per tier and run. Nothing is deleted.
- The code is in `custom-mods/alekseysprestige/src/main/java/dev/aleksey/prestige/depths/`. `Dungeon.java` holds the tier order; `DUNGEONS` in `scripts/gen-depths.py` must match it. Saves name each dungeon by its id, so a dungeon can be added between two others.

## Files to edit

- `scripts/gen-depths.py`: terrain, biomes, mobs, mithril chances, the soulcaller recipe.
- `scripts/depths_art.py`: textures, models and what a gate drops.
- `scripts/quests/`: the quest chapter.
