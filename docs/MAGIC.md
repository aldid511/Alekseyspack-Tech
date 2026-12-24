# Alchemy and spells

Theurgy (alchemy) and Iron's Spells 'n Spellbooks (spell combat).

## Theurgy

- Starts with Create: the calcination oven and liquefaction cauldron need andesite alloy.
- Ore and raw ore give 2 sulfur, not 5 and 3.
- Nether stars, netherite, wither skulls, the dragon egg and elytra have no alchemy recipes.

The changes are in `kubejs/server_scripts/magic.js`.

## The Depths

A world of its own where Iron's Spells' dungeons stand. Our overworld is void, so they can't appear there.

- **Getting in:** the quest "The Nether" gives an Athanor Rift. Set it down and right-click it. Break it to take it along.
- **Getting back:** right-click the Way Back where you landed. It returns you to where you used your rift.
- **Finding dungeons:** arriving lists the nearest of each kind with its x and z. Some are buried.
- **No ores.** Terrain has none, ore veins are off, and there are no trees.
- **Mithril** comes from dungeon chests, the Dead King and Tyros. It has no ore in any world and no EMC.
- **Each run is fresh:** a prestige moves the team 10,000 blocks east, to dungeons nobody has opened. Anything left behind stays behind.

Dungeon spacing, loot chances and biomes are in `scripts/gen-depths.py`.
