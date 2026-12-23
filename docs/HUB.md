# The hub

The base of the Ninth Athanor: the World Forge in the middle, eight areas around it. Plan from above: [hub/hub-plan.svg](hub/hub-plan.svg).

- `scripts/islands/hub_plan.py` draws the plan. Floors, walkways and rock in the build come from it.
- `scripts/islands/sculpt.py` sculpts the custom blocks (forge, gates, judges) out of voxels and cuts them into block models. A new sculpture needs no Java.
- `scripts/islands/hub.py` builds the structure and writes it into the prestige mod.

After a change, run them in that order, then build the mod.

## How it gets into a world

The prestige mod places the hub in the overworld at -64 100 -20000 the first time someone needs it, and replaces it when a mod update brings a changed `hub.nbt`. Worlds created with mod 0.1.3 or later start new players there. `hub/Hub.java` holds the arrival and tribunal spots, so update them if those move.

- `/hub` takes any player there. The gates and the ring behind the arrival spot lead back to the island.
- Nobody outside creative can break, place or use blocks there, take damage, or fall off. Hostile mobs don't spawn.
- Operators can run `/prestige rebuildhub`.

What the mod's blocks do goes by block name (`hub/HubEvents.java`): `island_gate`, `sealed_gate`, `return_portal`, `tribunal_seal`, `coin_counter`. See [PRESTIGE.md](PRESTIGE.md).
