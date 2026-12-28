# Bosses and endgame suits

Aleksey decided on 2026-12-25 that both the MekaSuit and the Draconic chestpieces can take on the Chaos Guardian, that both get stronger and cost more materials, and that the Wither, the Ender Dragon and the Guardian get harder. No created-world time in either suit. All numbers are Claude's and not fight-tested.

Measured on a test server (2026-12-25): the 90% absorption, the boss health and the hearts. On a player with 20 health, a full suit makes that 28, and the Guardian's biggest hits do about 15 on normal.

## Bosses

| Boss | Before | Now |
|---|---|---|
| Wither | 300 health | 450 health, hits players 25% harder |
| Ender Dragon | 200 health | 400 health, hits players 25% harder |
| Chaos Guardian | 16,000 shield, 1,000 health, crystals 512 | 28,000 shield, 1,000 health, crystals 768 |

- The Guardian's hits already do up to 151 damage and ignore normal armor and Resistance, so its damage stays. Its health stays too, because the game caps health at 1,024.
- An Ender Dragon that was alive before the update keeps its old health. Respawned ones have the new health.
- Dungeon guardians and the small Withers the Guardian calls are unchanged.

## Suits

| Suit | Against the Guardian | Also new |
|---|---|---|
| MekaSuit | A full, charged suit absorbs 90%. It absorbed nothing before | Each piece adds 1 heart |
| Wyvern chestpiece | Its shield modules, as before | 2 hearts |
| Draconic chestpiece | Its shield modules, as before | 5 hearts |
| Chaotic chestpiece | Its shield modules, as before | 10 hearts |

- A Draconic chestpiece stores no power of its own. Without energy modules its shield never charges, so it needs shield modules, energy modules and a charge.
- Both suits can be worn together, the chestpiece in the Curios body slot. Aleksey wants it that way (2026-12-26). The armor and boss numbers stay until players who reach that stage report problems.
- On a test server the boss kit's shield (350 points) started empty and gained about half a point a second, so it takes about 12 minutes to fill. It has no recovery modules.
- Shield modules use half the power to recharge, and the MekaSuit half the power for each hit. A freshly made, fully charged suit should last about six fireballs on normal; energy units add to that.
- The Guardian's laser drains health directly once it is fully charged. No suit stops that: get behind something.
- The hearts count only in the armor slot, not in a Curios slot.

## Prices

| Item | Changed |
|---|---|
| MekaSuit, each piece | 2 blocks of refined obsidian replace 2 HDPE sheets, and an elite induction cell replaces the basic one |
| Wyvern chestpiece | A netherite chestplate, a Wyvern Core and 2 draconium blocks replace the diamond chestplate, a Draconium Core and 2 ingots |
| Draconic chestpiece | A Draconic Core and 2 blocks of awakened draconium replace a Wyvern Core and 2 ingots |

The Chaotic chestpiece costs what it did. It needs the Guardian's shards already.

## Files to edit

- `custom-mods/alekseysprestige/src/main/java/dev/aleksey/prestige/Bosses.java`: Wither and Dragon, and the suits' hearts.
- `config/brandon3055/DraconicEvolution.cfg`: the Guardian, and the power for shields.
- `config/Mekanism/gear.toml`: the MekaSuit's power per hit.
- `kubejs/data/mekanism/`: what the MekaSuit absorbs. The tag lets it absorb the damage at all, the data map says how much.
- `kubejs/server_scripts/suits.js`: recipes.

The two config files hold only the changed values, and the mods add the rest. An update of the pack replaces a player's own copy, with any settings they changed in it.

The server test is not in the repository. It is in the project's shared files, under `tools/bootcheck/bosses/`.
