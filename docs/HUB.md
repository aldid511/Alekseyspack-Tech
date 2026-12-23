# The hub

The base of the Ninth Athanor: the World Forge in the middle, eight areas around it. Plan from above: [hub/hub-plan.svg](hub/hub-plan.svg).

- `scripts/islands/hub_plan.py` draws the plan. Floors, walkways and rock in the build come from it.
- `scripts/islands/sculpt.py` sculpts the custom blocks (forge, gates, judges, furniture) out of voxels and cuts them into block models. Light, particles, sounds and movement are set there too. A new sculpture needs no Java.
- `scripts/islands/hub_art.py` makes the paintings from the pack's artwork and draws the skins of the hub's people. It needs the source pictures; see its first lines.
- `scripts/islands/hub.py` builds the structure and writes it into the prestige mod.

After a change, run them in that order, then build the mod.

## Look at it in game

In a creative world with cheats on, fly to about y 150 in open air and run:

```
/place template alekseysprestige:hub ~-64 ~-31 ~-110
```

You end up on the arrival terrace, facing the forge if you look north. It needs a render distance of 10 or more.

Placing it again leaves the old people, paintings and labels behind, so pick a fresh spot each time.

## People, paintings and labels

All three are entities inside the structure. `hub.py` places them with `person`, `painting` and `label`. The people are placeholders: their lines are `npc.alekseysprestige.*` in the mod's language file. Labels are text displays, so walls hide them.

## Not done yet

- New worlds don't start here. That waits until picking an island at the gates works; otherwise new players would be stuck.
- The gates, the return portal, the tribunal seal, the coin counter and the orrery are scenery. The prestige rework makes them work.
- Modded blocks are decoration. When the hub ships as the spawn, protect it so nobody can break or use them (`config/skyblockbuilder/spawn.json5`).
