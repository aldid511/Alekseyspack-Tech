# Dungeon Worldgates

Nine gates lead to nine dungeons: six from Iron's Spells 'n Spellbooks and three from L_Ender's Cataclysm. The last one is the boss lair.

## For players

- The chapter The Worldgates opens after the quest Five in The Refinery, before the ME system and the Nether. Its first quest is a check mark that explains worldgates, and the second gives the tier I gate and the Island Recall.
- Place a gate anywhere with two free blocks above it. Walk into the portal and you stand in front of its dungeon, or inside it for tiers V, VI, VIII and IX. Break the gate to take it along.
- A gold gate where you land leads back to the gate you came through.
- Killing a dungeon's guardian finishes a quest that gives the next gate. A quest's title and text are about the gate it gives. A gate won't let you in before the guardian of the tier below has fallen in this run.
- Island Recall: right-click, survive 3 seconds, and you are on your island. Hits don't stop it.
- `/hub` also takes 3 seconds, and doesn't work in a dungeon.
- Until the guardian fight, the whole team can come and go. Clear the dungeon, bank the loot, come back.
- The first hit between a player and the guardian shuts the gates, the gold one too. Whoever dies or leaves is out until the fight is over, and so is a teammate who wasn't inside. The Island Recall is the only way to leave.
- If everyone inside dies, before or during the fight, the dungeon is gone with everything dropped in it. So it is when the last one leaves during the fight. The gate then leads to a new one, with full chests.
- A finished dungeon stays, also when someone dies in it.
- Who loses the connection during a fight has 2 minutes to come back (10 after a server restart). Quitting a single-player world pauses the fight.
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

`/testkit <tier>` (needs cheats) gives gear that should beat a dungeon's guardian and takes you there, also if the tiers below aren't done. Used again after the guardian fell, it leads to a fresh dungeon. The kits are in `TestKit.java` and are guesses from the guardians' health and damage. Switch to survival to fight.

## How it works

- The dimension is `alekseysprestige:depths`. The ground has no ores. Mithril comes only from dungeon chests and the last five bosses.
- Each dungeon stands in the middle of its own 1024-block square, so a gate knows where it is. `DungeonPlacement` in the mod picks the square from the tier and a slot number.
- Cataclysm's three dungeons are always built the same, so `Landing.java` puts players near a fixed spot in the Factory and the Acropolis. The Factory's walls hold about 50 ore blocks as decoration, 4 of them ancient debris.
- Every team gets a new slot per tier and run, and after a failure. The files of closed dungeons are deleted at the next server start, as the squares line up with region files.
- `Fights.java` has the rules for failing and for the shut gates. It also sends home anyone in survival who leaves the squares of the dungeons in use.
- The code is in `custom-mods/alekseysprestige/src/main/java/dev/aleksey/prestige/depths/`. `Dungeon.java` holds the tier order; `DUNGEONS` in `scripts/gen-depths.py` must match it. Saves name each dungeon by its id, so a dungeon can be added between two others.

## Files to edit

- `scripts/gen-depths.py`: terrain, biomes, mobs, mithril chances, the soulcaller recipe.
- `scripts/depths_art.py`: textures, models and what a gate drops.
- `scripts/quests/`: the quest chapter.
