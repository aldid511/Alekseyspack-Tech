#!/usr/bin/env python3
"""The Depths' world files, and what sends Iron's Spells' dungeons and mithril there. Edit this, not its output.
Usage: gen-depths.py <a checkout of misode/mcmeta at 1.21.1-data-json> <Iron's Spells sources>"""
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "custom-mods/alekseysprestige/src/main/resources/data"
MOD = "alekseysprestige"
ISS = "irons_spellbooks"
BARRENS, RIME = f"{MOD}:ashen_barrens", f"{MOD}:rime_wastes"

# Which dungeon stands in which of the two biomes.
TAGGED = {BARRENS: ["catacombs", "mountain_tower", "evoker_fort", "pyromancer_tower", "mangrove_hut"],
          RIME: ["ice_spider_den", "impaled_icebreaker"]}
# Iron's puts these two in bastion biomes. Using that tag here would bring the bastions' gold along.
BASTION = ["citadel", "ancient_battleground"]
# spacing, separation in chunks: far closer than Iron's own, as this world has nothing else.
SPACING = {"catacombs": (24, 10), "citadel": (28, 12), "ancient_battleground": (20, 8), "mountain_tower": (18, 8),
           "evoker_fort": (22, 9), "pyromancer_tower": (22, 9), "mangrove_hut": (16, 6), "ice_spider_den": (20, 8),
           "impaled_icebreaker": (22, 9)}
# Chest or boss loot table, chance of mithril, and how much scrap.
MITHRIL = {"chests/catacombs/coffin_loot": (0.08, 1, 1), "chests/catacombs/armory_loot": (0.35, 1, 2),
           "chests/catacombs/dead_king_vault": (1.0, 3, 6), "chests/citadel/rampart_chest": (0.3, 1, 2),
           "chests/citadel/spawner_reward": (0.2, 1, 1), "chests/mountain_tower/mountain_tower": (0.35, 1, 2),
           "chests/evoker_fort": (0.35, 1, 2), "chests/pyromancer_tower/pyromancer_basic_storage": (0.15, 1, 1),
           "chests/ice_spider_den/dungeon": (0.25, 1, 2), "chests/mangrove_hut": (0.2, 1, 1),
           "entities/dead_king": (1.0, 4, 8), "entities/fire_boss": (1.0, 4, 8)}


def write(path, data):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + "\n")


def biome(temperature, features, spawns, colours):
    monsters = [{"type": f"minecraft:{m}", "weight": w, "minCount": 1, "maxCount": n} for m, w, n in spawns]
    spawners = {k: [] for k in ("ambient", "axolotls", "creature", "misc", "underground_water_creature",
                                "water_ambient", "water_creature")}
    spawners["monster"] = monsters
    return {"has_precipitation": temperature < 0.2, "temperature": temperature, "downfall": 0.3,
            "carvers": {}, "features": features, "spawners": spawners, "spawn_costs": {},
            "effects": dict({"water_color": 0x3D2A66, "water_fog_color": 0x11081A,
                             "mood_sound": {"sound": "minecraft:ambient.cave", "tick_delay": 6000, "offset": 2.0,
                                            "block_search_extent": 8}}, **colours)}


def main(mcmeta, iss):
    mcmeta, iss = Path(mcmeta), Path(iss)
    noise = json.loads((mcmeta / "data/minecraft/worldgen/noise_settings/overworld.json").read_text())
    noise["ore_veins_enabled"] = False
    write(f"{MOD}/worldgen/noise_settings/depths.json", noise)

    purple = {"sky_color": 0x2E1149, "fog_color": 0x261540, "grass_color": 0x6A5A7E, "foliage_color": 0x6A5A7E}
    pale = {"sky_color": 0x3A2A5C, "fog_color": 0x7E6A99, "grass_color": 0x8E86A8, "foliage_color": 0x8E86A8}
    spawns = [("zombie", 90, 4), ("skeleton", 100, 4), ("spider", 80, 3), ("creeper", 60, 2), ("witch", 10, 1),
              ("enderman", 10, 1)]
    write(f"{MOD}/worldgen/biome/ashen_barrens.json", biome(0.8, [], spawns, purple))
    # Features come by step; the last one lays the snow.
    write(f"{MOD}/worldgen/biome/rime_wastes.json",
          biome(0.0, [[]] * 10 + [["minecraft:freeze_top_layer"]], spawns + [("stray", 80, 3)], pale))

    def at(t):
        return {"temperature": t, "humidity": 0, "continentalness": 0, "erosion": 0, "depth": 0, "weirdness": 0, "offset": 0}
    write(f"{MOD}/dimension_type/depths.json", {
        "ultrawarm": False, "natural": False, "piglin_safe": False, "respawn_anchor_works": False, "bed_works": False,
        "has_raids": False, "has_skylight": True, "has_ceiling": False, "coordinate_scale": 1.0, "ambient_light": 0.05,
        "fixed_time": 13800, "logical_height": 384, "min_y": -64, "height": 384, "effects": "minecraft:overworld",
        "infiniburn": "#minecraft:infiniburn_overworld", "monster_spawn_light_level": 7,
        "monster_spawn_block_light_limit": 0})
    write(f"{MOD}/dimension/depths.json", {"type": f"{MOD}:depths", "generator": {
        "type": "minecraft:noise", "settings": f"{MOD}:depths",
        "biome_source": {"type": "minecraft:multi_noise", "biomes": [
            {"biome": BARRENS, "parameters": at(0.2)}, {"biome": RIME, "parameters": at(-0.5)}]}}})

    for name, biome_id in ((n, b) for b, names in TAGGED.items() for n in names):
        write(f"{ISS}/tags/worldgen/biome/has_structure/{name}.json", {"values": [biome_id]})
    source = iss / "src/generated/resources/data" / ISS / "worldgen"
    write(f"{MOD}/tags/worldgen/biome/depths.json", {"values": [BARRENS, RIME]})
    for name in BASTION:
        structure = json.loads((source / f"structure/{name}.json").read_text())
        structure["biomes"] = f"#{MOD}:depths"
        write(f"{ISS}/worldgen/structure/{name}.json", structure)
    for name, (spacing, separation) in SPACING.items():
        chosen = json.loads((source / f"structure_set/{name}.json").read_text())
        chosen["placement"].update(spacing=spacing, separation=separation)
        write(f"{ISS}/worldgen/structure_set/{name}.json", chosen)

    # No mithril ore in any world: it comes from the dungeons only.
    write(f"{ISS}/neoforge/biome_modifier/add_mithril_ore.json", {"type": "neoforge:none"})
    entries = []
    for table, (chance, low, high) in MITHRIL.items():
        key = table.replace("/", "_")
        write(f"{MOD}/loot_table/mithril/{key}.json", {"type": "minecraft:chest", "pools": [{
            "rolls": 1, "conditions": [{"condition": "minecraft:random_chance", "chance": chance}],
            "entries": [{"type": "minecraft:item", "name": f"{ISS}:mithril_scrap", "functions": [
                {"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": low, "max": high}}]}]}]})
        write(f"{MOD}/loot_modifiers/mithril/{key}.json", {
            "type": f"{ISS}:append_loot", "key": f"{MOD}:mithril/{key}",
            "conditions": [{"condition": "neoforge:loot_table_id", "loot_table_id": f"{ISS}:{table}"}]})
        entries.append(f"{MOD}:mithril/{key}")
    write("neoforge/loot_modifiers/global_loot_modifiers.json", {"replace": False, "entries": entries})


if __name__ == "__main__":
    main(*sys.argv[1:3])
