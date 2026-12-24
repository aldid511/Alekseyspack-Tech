#!/usr/bin/env python3
"""The Depths' world files, and what sends the dungeons of Iron's Spells and Cataclysm, and mithril, there. Edit this, not its output.
Usage: gen-depths.py <a checkout of misode/mcmeta at 1.21.1-data-json> <Iron's Spells sources>"""
import json
import shutil
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "custom-mods/alekseysprestige/src/main/resources/data"
MOD = "alekseysprestige"
ISS = "irons_spellbooks"
CATA = "cataclysm"
CELL_BLOCKS = 1024       # DungeonPlacement.java: CELL chunks

# The dungeons by tier, in the order of Dungeon.java. Each has its own biome around it:
# mod, name, temperature, sky, fog, ground (top, below), and what walks there (mob, weight, most at once).
UNDEAD = [("zombie", 90, 3), ("skeleton", 90, 3), ("spider", 50, 2)]
COLD = [("stray", 100, 3), ("skeleton", 40, 2)]
DUNGEONS = [
    (ISS, "mangrove_hut", "drowned_mire", 0.8, 0x1E2B3A, 0x22393A, ("mud", "packed_mud"), UNDEAD + [("witch", 10, 1)]),
    (ISS, "pyromancer_tower", "cinder_flats", 0.8, 0x2E1149, 0x3A1C3E, ("basalt", "blackstone"), UNDEAD),
    (ISS, "evoker_fort", "ashen_barrens", 0.8, 0x2E1149, 0x33204F, ("coarse_dirt", "tuff"), UNDEAD),
    (ISS, "ice_spider_den", "webbed_glacier", 0.0, 0x3A2A5C, 0x7E6A99, ("snow_block", "packed_ice"), COLD),
    (ISS, "catacombs", "hollow_reach", 0.8, 0x2B1020, 0x40242B, ("tuff", "tuff"), UNDEAD),
    (CATA, "ancient_factory", "silent_works", 0.8, 0x2A1626, 0x4A2F33, ("gravel", "tuff"), UNDEAD),
    (CATA, "frosted_prison", "frozen_sentence", 0.0, 0x24325C, 0x5E7AA6, ("snow_block", "packed_ice"), COLD),
    (CATA, "acropolis", "stormbound_shelf", 0.8, 0x1B2B52, 0x3A4E78, ("calcite", "tuff"), UNDEAD),
    (ISS, "citadel", "throne_of_embers", 0.8, 0x3A0A14, 0x54161A, ("blackstone", "blackstone"), []),
]
# Iron's tags the biomes of these with its own tags; the citadel uses the bastions' tag, which would bring bastions here.
# Structures that no gate leads to. Iron's would turn up in created worlds; Cataclysm's small ruins look for the
# Frosted Prison's biome.
UNUSED = [(ISS, "impaled_icebreaker"), (ISS, "mountain_tower"), (ISS, "ancient_battleground"), (CATA, "abandoned_structures")]
OWN_TAG = ["mangrove_hut", "pyromancer_tower", "evoker_fort", "ice_spider_den", "catacombs"]
# Changes to Iron's structures: the citadel stood in the Nether's caves and now stands on the ground, and the catacombs
# always stay well below it.
# The citadel is sunk to the walk on its ramparts, so a fall from the arena on top is not so deep.
GROUND = {"start_height": {"absolute": -1}, "project_start_to_heightmap": "WORLD_SURFACE_WG"}
CHANGED = {
    "citadel": GROUND | {"start_height": {"absolute": -19}},
    "catacombs": {"start_height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": -25}, "max_inclusive": {"absolute": -5}}},
}
# A few ores are built into the dungeons. These lists, which Iron's runs over its rooms, now swap them for plain rock.
ORES = {"ancient_debris": "blackstone", "emerald_ore": "stone", "deepslate_coal_ore": "deepslate"}
ORE_LISTS = {"citadel_randomization": ORES, "citadel_library_randomization": ORES,
             "catacombs_randomization": ORES, "weather_stone_blocks": ORES,
             "ice_spider_den_randomizer": ORES | {f"{ISS}:mithril_ore": "packed_ice"}}
# Chest or boss loot table (Iron's, unless it names its mod), chance of mithril, and how much scrap.
MITHRIL = {"chests/catacombs/coffin_loot": (0.08, 1, 1), "chests/catacombs/armory_loot": (0.35, 1, 2),
           "chests/catacombs/dead_king_vault": (1.0, 3, 6), "chests/citadel/rampart_chest": (0.3, 1, 2),
           "chests/citadel/spawner_reward": (0.2, 1, 1),
           "chests/evoker_fort": (0.35, 1, 2), "chests/pyromancer_tower/pyromancer_basic_storage": (0.15, 1, 1),
           "chests/ice_spider_den/dungeon": (0.25, 1, 2), "chests/mangrove_hut": (0.2, 1, 1),
           "entities/dead_king": (1.0, 4, 8), "entities/fire_boss": (1.0, 4, 8),
           f"{CATA}:chests/frosted_prison_treasure": (0.35, 1, 2), f"{CATA}:chests/acropolis_treasure": (0.25, 1, 2),
           f"{CATA}:entities/the_harbinger": (1.0, 4, 8), f"{CATA}:entities/maledictus": (1.0, 4, 8), f"{CATA}:entities/scylla": (1.0, 4, 8)}


def clear():
    """Drops what this script wrote before, so a dungeon that is renamed or removed leaves nothing behind."""
    for folder in (f"{MOD}/worldgen", f"{MOD}/tags/worldgen", f"{MOD}/loot_table/mithril", f"{MOD}/loot_modifiers/mithril", ISS, CATA):
        shutil.rmtree(OUT / folder, ignore_errors=True)


def write(path, data):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1) + "\n")


def biome(temperature, sky, fog, spawns):
    empty = ("ambient", "axolotls", "creature", "misc", "underground_water_creature", "water_ambient", "water_creature")
    spawners = {k: [] for k in empty}
    spawners["monster"] = [{"type": f"minecraft:{m}", "weight": w, "minCount": 1, "maxCount": n} for m, w, n in spawns]
    # Features come by step. There are none, so no ores and no trees, but cold places get their snow in the last one.
    features = [[]] * 10 + [["minecraft:freeze_top_layer"]] if temperature < 0.15 else []
    return {"has_precipitation": temperature < 0.15, "temperature": temperature, "downfall": 0.3,
            "carvers": {}, "features": features, "spawners": spawners, "spawn_costs": {},
            "effects": {"sky_color": sky, "fog_color": fog, "water_color": 0x3D2A66, "water_fog_color": 0x11081A,
                        "grass_color": 0x6A5A7E, "foliage_color": 0x6A5A7E,
                        "mood_sound": {"sound": "minecraft:ambient.cave", "tick_delay": 6000, "offset": 2.0,
                                       "block_search_extent": 8}}}


def block(name):
    axis = {"Properties": {"axis": "y"}} if name in ("basalt", "deepslate") else {}
    return {"Name": f"minecraft:{name}", **axis}


def noise_settings(overworld):
    """Low hills of solid rock around y 70: no caves, no water, nothing in the ground."""
    def noise(name, scale):
        return {"type": "minecraft:noise", "noise": f"minecraft:{name}", "xz_scale": scale, "y_scale": 0.0}

    def add(a, b):
        return {"type": "minecraft:add", "argument1": a, "argument2": b}

    def mul(a, b):
        return {"type": "minecraft:mul", "argument1": a, "argument2": b}
    slope = {"type": "minecraft:y_clamped_gradient", "from_y": 27, "from_value": 1.0, "to_y": 113, "to_value": -1.0}
    hills = add(mul(0.15, noise("erosion", 2.0)), mul(0.04, noise("surface", 0.7)))
    density = add(slope, {"type": "minecraft:flat_cache", "argument": hills})
    router = {k: 0.0 for k in overworld["noise_router"]}
    router["final_density"] = {"type": "minecraft:interpolated", "argument": density}
    router["initial_density_without_jaggedness"] = density

    def on(surface_depth, then):
        return {"type": "minecraft:condition", "if_true": {"type": "minecraft:stone_depth", "offset": 0, "surface_type": "floor",
                "add_surface_depth": surface_depth, "secondary_depth_range": 0}, "then_run": then}

    def lay(name):
        return {"type": "minecraft:block", "result_state": block(name)}
    ground = [{"type": "minecraft:condition", "if_true": {"type": "minecraft:biome", "biome_is": [f"{MOD}:{name}"]},
               "then_run": {"type": "minecraft:sequence", "sequence": [on(False, lay(top)), on(True, lay(below))]}}
              for _, _, name, _, _, _, (top, below), _ in DUNGEONS]
    bedrock = overworld["surface_rule"]["sequence"][0]
    assert "bedrock_floor" in json.dumps(bedrock)
    return {"aquifers_enabled": False, "ore_veins_enabled": False, "disable_mob_generation": False, "legacy_random_source": False,
            "default_block": block("deepslate"), "default_fluid": {"Name": "minecraft:water", "Properties": {"level": "0"}},
            "sea_level": -64, "noise": overworld["noise"], "noise_router": router, "spawn_target": [],
            "surface_rule": {"type": "minecraft:sequence", "sequence": [bedrock] + ground}}


def main(mcmeta, iss):
    mcmeta, iss = Path(mcmeta), Path(iss)
    clear()
    overworld = json.loads((mcmeta / "data/minecraft/worldgen/noise_settings/overworld.json").read_text())
    write(f"{MOD}/worldgen/noise_settings/depths.json", noise_settings(overworld))
    write(f"{MOD}/dimension_type/depths.json", {
        "ultrawarm": False, "natural": False, "piglin_safe": True, "respawn_anchor_works": False, "bed_works": False,
        "has_raids": False, "has_skylight": True, "has_ceiling": False, "coordinate_scale": 1.0, "ambient_light": 0.05,
        "fixed_time": 18000, "logical_height": 384, "min_y": -64, "height": 384, "effects": "minecraft:overworld",
        "infiniburn": "#minecraft:infiniburn_overworld", "monster_spawn_light_level": 7,
        "monster_spawn_block_light_limit": 0})
    # A checkerboard's squares are 2^(scale + 4) blocks wide, and it runs through its list along both axes.
    write(f"{MOD}/dimension/depths.json", {"type": f"{MOD}:depths", "generator": {
        "type": "minecraft:noise", "settings": f"{MOD}:depths",
        "biome_source": {"type": "minecraft:checkerboard", "scale": CELL_BLOCKS.bit_length() - 5,
                         "biomes": [f"{MOD}:{d[2]}" for d in DUNGEONS]}}})

    source = iss / "src/generated/resources/data" / ISS / "worldgen"
    for tier, (mod, name, place, temperature, sky, fog, _, spawns) in enumerate(DUNGEONS, 1):
        write(f"{MOD}/worldgen/biome/{place}.json", biome(temperature, sky, fog, spawns))
        write(f"{mod}/worldgen/structure_set/{name}.json", {
            "placement": {"type": f"{MOD}:dungeon", "tier": tier},
            "structures": [{"structure": f"{mod}:{name}", "weight": 1}]})
        if mod == CATA:
            write(f"{CATA}/tags/worldgen/biome/has_structure/{name}_biomes.json", {"replace": True, "values": [f"{MOD}:{place}"]})
        if name in OWN_TAG:
            write(f"{ISS}/tags/worldgen/biome/has_structure/{name}.json", {"replace": True, "values": [f"{MOD}:{place}"]})
        if name in CHANGED:
            structure = json.loads((source / f"structure/{name}.json").read_text())
            structure.update(CHANGED[name])
            if name not in OWN_TAG:
                structure["biomes"] = f"{MOD}:{place}"
            write(f"{ISS}/worldgen/structure/{name}.json", structure)

    for mod, name in UNUSED:
        write(f"{mod}/worldgen/structure_set/{name}.json", {"structures": [], "placement": {
            "type": "minecraft:random_spread", "spacing": 2, "separation": 1, "salt": 0}})

    for name, swaps in ORE_LISTS.items():
        rooms = json.loads((source / f"processor_list/{name}.json").read_text())
        rooms["processors"].append({"processor_type": "minecraft:rule", "rules": [
            {"input_predicate": {"predicate_type": "minecraft:block_match", "block": ore if ":" in ore else f"minecraft:{ore}"},
             "location_predicate": {"predicate_type": "minecraft:always_true"}, "output_state": block(rock)}
            for ore, rock in swaps.items()]})
        write(f"{ISS}/worldgen/processor_list/{name}.json", rooms)

    # The bell that calls Tyros. Iron's wants an echo shard, and nothing in the pack gives one.
    write(f"{ISS}/recipe/cinderous_soulcaller.json", {
        "type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["CNC", "CMC", "CNC"],
        "key": {"C": {"item": f"{ISS}:cinder_essence"}, "N": {"item": "minecraft:netherite_scrap"}, "M": {"item": f"{ISS}:mithril_ingot"}},
        "result": {"id": f"{ISS}:cinderous_soulcaller", "count": 1}})

    # No mithril ore in any world: it comes from the dungeons only.
    write(f"{ISS}/neoforge/biome_modifier/add_mithril_ore.json", {"type": "neoforge:none"})
    entries = []
    for table, (chance, low, high) in MITHRIL.items():
        key = table.split(":")[-1].replace("/", "_")
        write(f"{MOD}/loot_table/mithril/{key}.json", {"type": "minecraft:chest", "pools": [{
            "rolls": 1, "conditions": [{"condition": "minecraft:random_chance", "chance": chance}],
            "entries": [{"type": "minecraft:item", "name": f"{ISS}:mithril_scrap", "functions": [
                {"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": low, "max": high}}]}]}]})
        write(f"{MOD}/loot_modifiers/mithril/{key}.json", {
            "type": f"{ISS}:append_loot", "key": f"{MOD}:mithril/{key}",
            "conditions": [{"condition": "neoforge:loot_table_id", "loot_table_id": table if ":" in table else f"{ISS}:{table}"}]})
        entries.append(f"{MOD}:mithril/{key}")
    write("neoforge/loot_modifiers/global_loot_modifiers.json", {"replace": False, "entries": entries})


if __name__ == "__main__":
    main(*sys.argv[1:3])
