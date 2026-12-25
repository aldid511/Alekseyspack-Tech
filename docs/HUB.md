# The hub

The base of the Ninth Athanor: the World Forge in the middle, eight areas around it. Plan from above: [hub/hub-plan.svg](hub/hub-plan.svg).

- `scripts/islands/hub_plan.py` draws the plan. Floors, walkways and rock in the build come from it.
- `scripts/islands/sculpt.py` sculpts the custom blocks (forge, gates, judges, furniture) out of voxels and cuts them into block models. Light, particles, sounds and movement are set there too. A new sculpture needs no Java.
- `scripts/islands/hub_art.py` makes the paintings from the pack's artwork and draws the skins of the hub's people. It needs the source pictures; see its first lines.
- `scripts/islands/hub.py` builds the structure and writes it into the prestige mod.

After a change, run them in that order, then build the mod.

## How it gets into a world

The prestige mod places the hub in the overworld at -64 100 -20000 the first time someone needs it, and replaces it when a mod update brings a changed `hub.nbt`. Worlds created with mod 0.1.3 or later start new players there. `hub/Hub.java` holds the arrival and tribunal spots, so update them if those move.

- A new world places the hub while it loads, and new players arrive there. It is always midnight in the hub, only on the client (`client/HubSky.java`), so the islands keep their days.
- `/hub` takes any player there after 3 seconds, except out of a dungeon. The gates and the ring behind the arrival spot lead back to the island.
- Nobody outside creative can break, place or use blocks there, take damage, or fall off. Hostile mobs don't spawn.
- Operators can run `/prestige rebuildhub`.

What the mod's blocks do goes by block name (`hub/HubEvents.java`): `island_gate`, `sealed_gate`, `return_portal`, `tribunal_seal`, `coin_counter`. Two sealed gates open when their island is bought (`BOUGHT_GATES` in `hub/Hub.java`). `coin_counter` is the bench of the Transmutation Lab and keeps its old id. The lab opens by talking to the Quartermaster (`hub/HubNpc.java`). See [PRESTIGE.md](PRESTIGE.md).

## People, paintings and labels

All three are entities inside the structure. `hub.py` places them with `person`, `painting` and `label`. The people are placeholders: their lines are `npc.alekseysprestige.*` in the mod's language file. Labels are text displays, so walls hide them.

## The Orrery of Worlds

Code in `orrery/`. Everyone sees their own team's worlds and islands there.

- Each world a team member made with RFTools Dimensions gets a sphere on one of eight pedestals. Right click it to go there. The orrery itself opens a list with all of them.
- A dark sphere has no power. RFTools kills everyone in such a world, so the Orrery won't send anyone there.
- On arrival the mod looks for a safe spot near x 8, z 8, builds a small platform if there is none, and places a way stone. Right click the way stone to return to the hub.
- Islands the team has prestiged from stand along the wall as trophies. They can't be visited.
- The two pedestals by the way in are for the endings: a laurel if the Concordance took the team back, a crown if the team replaced it. They stay empty until then, and a click doesn't say which endings exist.
- RFTools Dimensions has no public way to list worlds, so `Worlds.java` reads its saved data by reflection. After updating that mod, check that the spheres still show.

## Sounds

`scripts/sounds/gen_sounds.py` computes every sound of the mod (judgement, gates, shop, forge) from sine waves and noise and writes the `.ogg` files, `sounds.json` and the subtitles. Nothing is sampled, so there is no licence to track. `sculpt.py` decides which block hums. Sound names look like `alekseysprestige:gate.hum`.
