"""Quest book content for the tech (skyblock) pack.

Each chapter is a list of quests. A quest is built with Q(key, title, tasks, deps, ...).
Task helpers: item(id, count), check() (checkmark), kill(entity, count), dim(dimension).
Reward helpers: xp(levels), give(id, count), essence(n).
Every quest also pays hub EMC automatically (see essence_reward below); pass essence(n) to override it.
Which quests open recipes in the lab is set in kubejs/data/alekseysprestige/lab.json, not here.
Run scripts/gen-quests.py to turn this into FTB Quests files.
"""

from dataclasses import dataclass, field

import tribute


@dataclass
class Q:
    key: str
    title: str
    tasks: list
    deps: list = field(default_factory=list)
    desc: str = ""
    subtitle: str = ""
    rewards: list = field(default_factory=list)
    icon: str = ""
    shape: str = ""
    size: float = 0.0
    optional: bool = False
    any_dep: bool = False  # True: any one dependency unlocks it (default: all of them)
    hide_lines: bool = False  # don't draw the lines into this quest (for quests with many requirements)
    repeat: bool = False          # can be handed in again and again
    secret: bool = False          # not shown until its dependencies are done
    shadow: bool = False          # shown, but its text and tasks stay hidden until it can be started
    line: int = 1                 # 2 = the chapter's second line
    max_dependents: int = 0  # >0: only this many of the quests behind this one can be completed; the rest lock
    sendoff: list = field(default_factory=list)  # item gifts with their own reward ids, so adding one moves no other reward


def item(id, count=1):
    return {"type": "item", "id": id, "count": count}


# Every vanilla tree. Items made per tree go by these names.
TREES = ["oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "bamboo", "crimson", "warped"]
NETHER_TREES = ["crimson", "warped"]


def any_of(label, pattern, count=1, trees=TREES):
    """Item task any of the trees' versions completes, such as pattern "exdeorum:{}_barrel". `trees` fills the pattern.

    Needs FTB Filter System and FTB XMod Compat. `label` is the task's title; "id" is the variant it falls back to.
    """
    ids = [pattern.format(t) for t in trees]
    return dict(item(ids[0], count), label=label, filter="or(%s)" % "".join(f"item({i})" for i in ids), ids=ids)


# Tools and parts that come in tiers: a quest takes its own tier or any better one unless it says otherwise.
HAMMERS = ["wooden", "stone", "golden", "iron", "diamond", "netherite"]
MESHES = ["string", "flint", "iron", "golden", "diamond", "netherite"]
RODS = ["starter", "basic", "hardened", "blazing", "niotic", "spirited", "nitro"]


def any_tag(label, tag, count=1):
    """Item task anything in an item tag completes. "id" is only the tag's everyday example."""
    return dict(item(tag[0], count), label=label, filter=f"item_tag({tag[1]})", ids=[tag[0]])


def part(id, components, count=1):
    """Item task for one variant of an item (a chicken type, a comb type). Extra components are ignored."""
    return {"type": "item", "id": id, "count": count, "components": components}


def chicken(number):
    return part("chickens:chicken", {"minecraft:custom_model_data": number})


def comb(bee, count=1):
    return part("productivebees:configurable_honeycomb", {"productivebees:bee_type": f"productivebees:{bee}"}, count)


def check():
    return {"type": "checkmark"}


def consume(id, count=1):
    """Item task that takes the items away when the quest completes."""
    return {"type": "item", "id": id, "count": count, "consume": True}


def bale(source, total, taken=False):
    """Item task for `total` of an item, packed into Bales of 8 that have no EMC (tribute.py)."""
    assert total % tribute.BALE == 0, (source, total)
    task = item(tribute.use("bale", source, tribute.BALE), total // tribute.BALE)
    return dict(task, consume=True) if taken else task


def sealed(source, count=1, taken=False):
    """The same for things handed in one at a time."""
    task = item(tribute.use("sealed", source, 1), count)
    return dict(task, consume=True) if taken else task


def fluid(id, buckets):
    """Fluid task, filled through an FTB Quests Task Screen. The liquid is taken."""
    assert id in tribute.FLUIDS, id
    return {"type": "fluid", "id": id, "amount": buckets * 1000}


def energy(fe):
    """Power task, in FE, delivered by cable to an FTB Quests Task Screen."""
    return {"type": "forge_energy", "value": fe}


def advancement(id):
    """Task that completes when a player on the team has earned an advancement, such as forming a multiblock."""
    return {"type": "advancement", "advancement": id}


def stage(name):
    """Task that completes when the team holds a game stage (the key shop grants these)."""
    return {"type": "gamestage", "stage": name}


def command(cmd):
    """Reward that runs a command as the player (permission level 2)."""
    return {"type": "command", "command": cmd}


def kill(entity, count=1):
    return {"type": "kill", "entity": entity, "count": count}


def dim(dimension):
    return {"type": "dimension", "dimension": dimension}


def xp(levels):
    return {"type": "xp_levels", "levels": levels}


def give(id, count=1):
    return {"type": "item", "id": id, "count": count}


def essence(n):
    """Hub EMC for each player. Overrides the automatic amount for this quest."""
    return {"type": "essence", "amount": n}


# Automatic hub EMC: base by chapter number (1-based), times a shape bonus.
CHAPTER_ESSENCE = [500, 800, 1000, 1200, 1200, 1500, 2000, 2000, 2500, 2500, 3000, 4000, 4000]
SHAPE_BONUS = {"diamond": 3, "gear": 4}


def essence_reward(chapter_index, q):
    if q.key.startswith(("start_", "intro_", "com_", "eng_")) or q.key == "welcome" or q.repeat:
        return 0
    if any(r["type"] == "essence" for r in q.rewards):
        return None  # set by hand
    base = CHAPTER_ESSENCE[min(chapter_index, len(CHAPTER_ESSENCE) - 1)]
    mult = SHAPE_BONUS.get(q.shape, 1)
    if q.size >= 2.0:
        mult += 1
    return base * mult


MA = "mysticalagriculture"
ED = "exdeorum"
CR = "create"
IE = "immersiveengineering"
MEK = "mekanism"
# Overworld logs and wood, stripped or not (crimson and warped stems do not burn)
LOGS = ("minecraft:oak_log", "minecraft:logs_that_burn")

# (filename, title, icon, quests)
CHAPTERS = []


def chapter(filename, title, icon):
    quests = []
    CHAPTERS.append((filename, title, icon, quests))
    return quests


# ---------------------------------------------------------------- 1
c = chapter("island_life", "I. Exile", f"{ED}:crook")
c += [
    Q("welcome", "Well, Here We Are", [check()], shape="gear", size=2.0,
      rewards=[give("minecraft:bread", 8)]),
    Q("crook", "Crook", [any_of("Any crook", f"{ED}:{{}}", trees=["crook", "bone_crook"])], ["welcome"]),
    Q("barrel", "Rot Barrel", [any_of("Any wooden barrel", f"{ED}:{{}}_barrel")], ["welcome"]),
    Q("dirt", "Room to Breathe", [item("minecraft:dirt", 32)], ["barrel"],
      rewards=[xp(2)]),
    Q("silkworm", "Worms!", [item(f"{ED}:silkworm")], ["crook"]),
    Q("string", "String", [item("minecraft:string", 8)], ["silkworm"]),
    Q("cobble", "Cobble", [item("minecraft:cobblestone", 16)], ["sieve", "isle_old_school"], any_dep=True),
    Q("water_crucible", "Leaf Soup", [any_of("Any wooden crucible", f"{ED}:{{}}_crucible")], ["crook"]),
    Q("hammer", "Smash", [any_of("Any hammer", f"{ED}:{{}}_hammer", trees=HAMMERS)], ["cobble"]),
    Q("gravel", "A Pile of Rubble", [item("minecraft:gravel", 32), item("minecraft:sand", 32), item(f"{ED}:dust", 16)], ["hammer"],
      rewards=[xp(3)]),
    Q("sieve", "The Sieve", [any_of("Any wooden sieve", f"{ED}:{{}}_sieve"), any_of("Any mesh", f"{ED}:{{}}_mesh", trees=MESHES)], ["string", "dirt"], shape="hexagon", size=1.5),
    Q("porcelain", "Porcelain", [item(f"{ED}:porcelain_clay_ball", 7)], ["sieve", "gravel"]),
    Q("lava_crucible", "Hot Pot", [item(f"{ED}:porcelain_crucible")], ["porcelain"]),
    Q("cobblegen", "Infinite Rocks", [item("minecraft:cobblestone", 64)], ["lava_crucible", "water_crucible"], shape="diamond", rewards=[xp(5)]),
]

# ---------------------------------------------------------------- 2
c = chapter("ores_from_dust", "II. Ore from Dust", f"{ED}:iron_ore_chunk")
c += [
    Q("flint_mesh", "Flint Mesh", [any_of("A flint mesh or better", f"{ED}:{{}}_mesh", trees=["flint", "iron", "diamond", "netherite"])], ["sieve"], shape="hexagon"),
    Q("iron", "Iron", [item(f"{ED}:iron_ore_chunk", 4), item("minecraft:iron_ingot", 8)], ["flint_mesh"], rewards=[xp(3)]),
    Q("copper", "Copper", [item(f"{ED}:copper_ore_chunk", 4), item("minecraft:copper_ingot", 8)], ["flint_mesh"]),
    Q("gold", "Gold", [item(f"{ED}:gold_ore_chunk", 4), item("minecraft:gold_ingot", 8)], ["flint_mesh"]),
    Q("iron_mesh", "Iron Mesh", [any_of("An iron mesh or better", f"{ED}:{{}}_mesh", trees=["iron", "diamond", "netherite"])], ["iron"], shape="hexagon"),
    Q("stone_hammer", "A Hammer That Lasts", [any_of("An iron hammer or better", f"{ED}:{{}}_hammer", trees=["iron", "diamond", "netherite"])], ["iron"]),
    Q("redstone", "Redstone", [item("minecraft:redstone", 32)], ["iron_mesh"]),
    Q("diamond", "Shiny", [item("minecraft:diamond")], ["iron_mesh"], rewards=[xp(5)]),
    Q("prosperity", "Prosperity Shards", [item(f"{MA}:prosperity_shard", 4)], ["iron_mesh"]),
    Q("compressed", "Bigger Sieve", [any_of("Any wooden compressed sieve", f"{ED}:{{}}_compressed_sieve")], ["iron_mesh"], optional=True),
    Q("mech_sieve", "Let a Machine Do It", [item(f"{ED}:mechanical_sieve")], ["redstone"], shape="gear"),
]

# ---------------------------------------------------------------- 3
c = chapter("mystical_breeding", "III. The Living Seed", f"{MA}:inferium_essence")
c += [
    Q("inferium_essence", "Inferium", [item(f"{MA}:inferium_essence", 16)], ["sieve"], shape="hexagon", size=1.5),
    Q("inferium_seeds", "The Only Seed You Can Craft", [item(f"{MA}:inferium_seeds", 2)], ["inferium_essence"]),
    Q("crop_sticks", "Crop Sticks", [any_of("Any crop sticks", "agricraft:{}_crop_sticks", 16, ["wooden", "iron", "obsidian"])], ["inferium_essence"]),
    Q("analyzer", "Know Your Seeds", [item("agricraft:seed_analyzer"), item("agricraft:journal")], ["crop_sticks"]),
    Q("first_cross", "The Elements", [item(f"{MA}:air_essence"), item(f"{MA}:earth_essence"),
                                      item(f"{MA}:water_essence"), item(f"{MA}:fire_essence")],
      ["inferium_seeds", "analyzer"], shape="diamond", size=1.5,
      rewards=[xp(5)]),
    Q("farmland", "Proper Farmland", [item(f"{MA}:inferium_farmland", 8)], ["first_cross"]),
    Q("tier1", "Stone, Dirt and Wood", [item(f"{MA}:stone_essence"), item(f"{MA}:dirt_essence"), item(f"{MA}:wood_essence")],
      ["first_cross"]),
    Q("infusion_crystal", "Infusion Crystal", [item(f"{MA}:infusion_crystal")], ["tier1", "diamond", "prosperity"]),
    Q("prudentium", "Prudentium", [item(f"{MA}:prudentium_essence", 16), item(f"{MA}:prudentium_farmland", 4)],
      ["infusion_crystal", "farmland"]),
    Q("tier2", "Coal and Nature", [item(f"{MA}:coal_essence"), item(f"{MA}:nature_essence")], ["prudentium"]),
    Q("iron_crop", "Iron Grows on Trees Now", [item(f"{MA}:iron_essence", 8)], ["tier2"], shape="diamond", size=1.5, rewards=[xp(10)]),
    Q("stats", "10/10/10", [item(f"{MA}:iron_essence", 64)], ["analyzer", "iron_crop"], optional=True),
    Q("gold_crop", "Gold", [item(f"{MA}:gold_essence", 8)], ["iron_crop"]),
    Q("diamond_crop", "Diamonds, Farmed", [item(f"{MA}:diamond_essence", 8)], ["gold_crop"], shape="diamond", size=1.5, rewards=[xp(20)]),
    Q("harvester", "Stop Clicking Crops", [item(f"{MA}:harvester")], ["iron_crop"], optional=True),
]

# ---------------------------------------------------------------- 4
c = chapter("create", "IV. The Athanor", f"{CR}:cogwheel")
c += [
    Q("andesite_alloy", "Andesite Alloy", [item(f"{CR}:andesite_alloy", 16)], ["iron"], shape="hexagon"),
    Q("water_wheel", "The Athanor Turns", [item(f"{CR}:water_wheel"), item(f"{CR}:shaft", 8), item(f"{CR}:cogwheel", 4)],
      ["andesite_alloy"]),
    Q("goggles", "Goggles", [item(f"{CR}:goggles")], ["water_wheel"], optional=True),
    Q("press", "Press", [item(f"{CR}:mechanical_press")], ["water_wheel"]),
    Q("fan", "Fans", [item(f"{CR}:encased_fan")], ["water_wheel"]),
    Q("millstone", "Millstone", [item(f"{CR}:millstone")], ["water_wheel"]),
    Q("mixer", "Mixer", [item(f"{CR}:mechanical_mixer"), item(f"{CR}:basin")], ["press"], rewards=[give(f"{CR}:blaze_burner")]),
    Q("zinc", "Brass", [item(f"{CR}:zinc_ingot", 8), item(f"{CR}:brass_ingot", 8)], ["mixer"]),
    Q("auto_sieve", "Hands Off", [item(f"{CR}:belt_connector", 2), item(f"{CR}:andesite_funnel", 4)], ["fan", "press"], shape="gear", size=1.5,
      rewards=[xp(10)]),
    Q("precision", "Precision Mechanism", [item(f"{CR}:precision_mechanism")], ["zinc"]),
    Q("crafter", "Big Crafting", [item(f"{CR}:mechanical_crafter", 4)], ["precision"], optional=True),
    Q("steam", "Steam", [item(f"{CR}:steam_engine"), item(f"{CR}:blaze_burner")], ["precision"]),
]

# ---------------------------------------------------------------- 5
c = chapter("resource_animals", "Living Stock", "minecraft:egg")
c += [
    Q("chickens", "A Place to Roost", [item("chickens:roost")], ["iron"], shape="hexagon",
      rewards=[give("minecraft:chicken_spawn_egg", 2)]),
    Q("catcher", "Catch One", [item("chickens:catcher")], ["chickens"]),
    Q("chicken_breeder", "Chicken Matchmaking", [item("chickens:breeder")], ["catcher"]),
    Q("iron_chicken", "A Hen That Lays Iron", [chicken(203)], ["chicken_breeder"], shape="diamond", size=1.5),
    Q("gold_chicken", "Gold", [chicken(300)], ["iron_chicken"], optional=True),
    Q("diamond_chicken", "Diamond", [chicken(301)], ["gold_chicken"], optional=True),
    Q("bees", "A Proper Hive", [any_of("Any advanced beehive", "productivebees:advanced_{}_beehive")], ["iron"], shape="hexagon",
      rewards=[give("minecraft:bee_spawn_egg", 2)]),
    Q("bee_cage", "Bee Cages", [any_of("Bee cages or sturdy bee cages", "productivebees:{}", 4, ["bee_cage", "sturdy_bee_cage"])], ["bees"]),
    Q("centrifuge", "Spin the Comb", [item("productivebees:centrifuge")], ["bees"]),
    Q("bee_breeding", "A Bee That Makes Iron", [comb("iron", 8)], ["bee_cage", "centrifuge"], shape="diamond", size=1.5),
    Q("redstone_bee", "Redstone", [comb("redstone", 8)], ["bee_breeding"], optional=True),
    Q("diamond_bee", "Diamond Comb", [comb("diamond", 8)], ["redstone_bee"], optional=True),
]

# ---------------------------------------------------------------- 6
c = chapter("immersive_engineering", "V. The Foundry", f"{IE}:hammer")
c += [
    Q("manual", "Read the Manual", [item(f"{IE}:manual")], ["auto_sieve"], shape="hexagon"),
    Q("hammer_ie", "Engineer's Hammer", [item(f"{IE}:hammer")], ["manual"]),
    Q("coke_oven", "Coke Oven", [item(f"{IE}:cokebrick", 27)], ["hammer_ie"]),
    Q("coke", "Coal Coke", [item(f"{IE}:coal_coke", 16)], ["coke_oven"]),
    Q("blast_furnace", "Blast Furnace", [item(f"{IE}:blastbrick", 27)], ["coke"]),
    Q("steel", "Steel", [item(f"{IE}:ingot_steel", 16)], ["blast_furnace"], shape="diamond", size=1.5,
      rewards=[xp(10)]),
    Q("dynamo", "Spin to Power", [item(f"{IE}:dynamo")], ["steel"]),
    Q("wires", "Wiring It Up", [item(f"{IE}:connector_lv", 4), item(f"{IE}:capacitor_lv")], ["dynamo"]),
    Q("engineering", "Engineering Blocks", [item(f"{IE}:light_engineering", 8), item(f"{IE}:heavy_engineering", 8)], ["steel"]),
    Q("crusher", "Crusher", [item(f"{IE}:rs_engineering"), advancement(f"{IE}:multiblocks/mb_crusher")], ["engineering", "wires"]),
    Q("metal_press", "Metal Press", [item(f"{IE}:mold_plate"), advancement(f"{IE}:multiblocks/mb_metalpress")], ["engineering", "wires"]),
    Q("arc_furnace", "Arc Furnace", [item(f"{IE}:graphite_electrode", 3), advancement(f"{IE}:multiblocks/mb_arcfurnace")], ["crusher", "metal_press"], shape="gear", size=1.5, rewards=[xp(15)]),
    Q("cloche", "Garden Cloche", [item(f"{IE}:cloche")], ["wires"], optional=True),
]

# ---------------------------------------------------------------- 7
c = chapter("mekanism", "VI. The Refinery", f"{MEK}:steel_casing")
c += [
    Q("osmium", "Osmium", [item(f"{MEK}:ingot_osmium", 16)], ["arc_furnace"], shape="hexagon"),
    Q("casing", "Steel Casing", [item(f"{MEK}:steel_casing")], ["osmium"]),
    Q("enrichment", "Enrichment Chamber", [item(f"{MEK}:enrichment_chamber")], ["casing"]),
    Q("purification", "Purification Chamber", [item(f"{MEK}:purification_chamber")], ["enrichment"]),
    Q("injection", "Chemical Injection", [item(f"{MEK}:chemical_injection_chamber")], ["purification"]),
    Q("five_x", "Five for One", [item(f"{MEK}:chemical_dissolution_chamber"), item(f"{MEK}:chemical_washer"),
                         item(f"{MEK}:chemical_crystallizer")], ["injection"], shape="diamond", size=1.5, rewards=[xp(20)]),
    Q("energy_cube", "Battery", [any_of("Any energy cube", f"{MEK}:{{}}_energy_cube", trees=["basic", "advanced", "elite", "ultimate"])], ["casing"]),
    Q("gas_gen", "Burning Gas", [item("mekanismgenerators:gas_burning_generator")], ["energy_cube"], optional=True),
    Q("powah_orb", "Energizing Orb", [item("powah:energizing_orb"), any_of("Any energizing rod", "powah:energizing_rod_{}", trees=RODS[1:] + RODS[:1])], ["casing"]),
    Q("powah_crystals", "Crystals", [item("powah:crystal_blazing"), item("powah:crystal_niotic")], ["powah_orb"]),
    Q("powah_reactor", "Powah Reactor", [item("powah:reactor_basic", 36)], ["powah_crystals"], optional=True),
    Q("fission", "Fission", [item("mekanismgenerators:fission_reactor_casing", 16)], ["five_x"], optional=True),
]

# ---------------------------------------------------------------- 8
c = chapter("storage", "VII. The Lattice", "ae2:controller")
c += [
    Q("backpack", "Backpack", [any_of("Any backpack", "sophisticatedbackpacks:{}", trees=["backpack"] + [
        f"{m}_backpack" for m in ["copper", "iron", "gold", "diamond", "netherite"]])], ["iron"], shape="hexagon"),
    Q("drawers", "Barrels", [any_of("Any limited barrels", "sophisticatedstorage:limited_barrel_{}", 4, ["1", "2", "3", "4"]),
                             item("sophisticatedstorage:controller")], ["backpack"]),
    Q("pipez", "Pipes", [item("pipez:item_pipe", 16), item("pipez:energy_pipe", 16)], ["backpack"]),
    Q("certus", "Certus Quartz", [item("ae2:certus_quartz_crystal", 16)], ["pipez", "five_x"]),
    Q("inscriber", "Inscriber", [item("ae2:inscriber")], ["certus"]),
    Q("processors", "Processors", [item("ae2:logic_processor"), item("ae2:calculation_processor"),
                                   item("ae2:engineering_processor")], ["inscriber"]),
    Q("me_network", "The Lattice Wakes", [item("ae2:controller"), item("ae2:drive"), any_of("An ME terminal or crafting terminal", "ae2:{}", trees=["terminal", "crafting_terminal"])], ["processors"],
      shape="diamond", size=1.5, rewards=[xp(15)]),
    Q("autocraft", "Autocrafting", [any_of("A pattern provider, block or flat", "ae2:{}", trees=["pattern_provider", "cable_pattern_provider"]), item("ae2:crafting_unit")], ["me_network"]),
]

# ---------------------------------------------------------------- 9
c = chapter("gear", "Wings and Wands", "angelring:angel_ring")
c += [
    Q("jetpack", "Jetpack", [item("ironjetpacks:strap"), item("ironjetpacks:basic_coil")], ["steel"], shape="hexagon"),
    Q("angel_ring", "Angel Ring", [item("angelring:angel_ring")], ["jetpack"], shape="diamond", size=1.5, rewards=[xp(10)]),
    Q("building_gadget", "Building Gadget", [item("buildinggadgets2:gadget_building")], ["diamond"], shape="hexagon"),
    Q("exchanger", "Exchanging Gadget", [item("buildinggadgets2:gadget_exchanging")], ["building_gadget"]),
    Q("copy_paste", "Copy Paste", [item("buildinggadgets2:gadget_copy_paste")], ["exchanger"]),
    Q("wands", "Building Wands", [any_of("Any wand core", "reconstructedwands:core_{}", trees=["angel", "destruction"])], ["building_gadget"], optional=True),
    Q("meka", "MekaSuit", [item(f"{MEK}:mekasuit_bodyarmor")], ["angel_ring", "five_x"], shape="gear"),
]

# ---------------------------------------------------------------- 10
c = chapter("atelier", "The Atelier", "rechiseled:chisel")
c += [
    Q("chisel", "Chisel", [item("rechiseled:chisel")], ["iron"], shape="hexagon"),
    Q("stone_wand", "First Wand", [item("reconstructedwands:stone_wand")], ["chisel"]),
    Q("iron_wand", "Longer Reach", [item("reconstructedwands:iron_wand")], ["stone_wand"]),
    Q("diamond_wand", "Longer Still", [item("reconstructedwands:diamond_wand")], ["iron_wand", "diamond"]),
    Q("infinity_wand", "No End to It", [item("reconstructedwands:infinity_wand")], ["diamond_wand", "wither"], optional=True),
    Q("quarry_builder", "Let It Build Itself", [item("rftoolsbuilder:builder")], ["iron_wand", "shards"], shape="diamond", size=1.5),
    Q("shape_card", "Draw the Shape", [item("rftoolsbuilder:shape_card_def")], ["quarry_builder"]),
]

# ---------------------------------------------------------------- 11
c = chapter("beyond_the_wither", "VIII. The Descent", "minecraft:nether_star")
c += [
    Q("nether", "The First Descent", [dim("minecraft:the_nether")], ["me_network"], shape="hexagon"),
    Q("blaze", "Blaze Rods", [item("minecraft:blaze_rod", 8)], ["nether"]),
    Q("wither_skulls", "Three Skulls", [item("minecraft:wither_skeleton_skull", 3)], ["nether"]),
    Q("wither", "The Wither", [kill("minecraft:wither")], ["wither_skulls", "blaze"], shape="diamond", size=2.0, rewards=[xp(30)]),
    Q("star_crop", "Nether Star Crop", [item("mysticalagradditions:nether_star_shard")], ["wither"]),
    Q("end_eyes", "Twelve Eyes", [consume("minecraft:ender_eye", 12)], ["wither"], shape="hexagon",
      rewards=[command("/tag @s add end_access")]),
    Q("end", "The End", [dim("minecraft:the_end")], ["end_eyes"]),
    Q("dragon", "The Dragon", [kill("minecraft:ender_dragon")], ["end"], shape="diamond", size=2.0,
      rewards=[xp(30)]),
    Q("draconium", "Draconium", [item("draconicevolution:draconium_ingot", 16)], ["end"]),
    Q("fusion", "Fusion Crafting", [item("draconicevolution:crafting_core")], ["draconium"]),
    Q("draconium_core", "Draconium Core", [item("draconicevolution:draconium_core", 4)], ["fusion"]),
    Q("wyvern_core", "Wyvern Core", [item("draconicevolution:wyvern_core")], ["draconium_core", "dragon"]),
    Q("wyvern_chest", "Wyvern Chestpiece", [item("draconicevolution:wyvern_chestpiece")], ["wyvern_core"]),
    Q("energy_core", "Energy Core", [item("draconicevolution:energy_core"), item("draconicevolution:energy_pylon", 2)],
      ["wyvern_core"]),
    Q("awakened", "Awakened Draconium", [item("draconicevolution:awakened_draconium_ingot", 4)], ["wyvern_core"]),
    Q("draconic_core", "Draconic Core", [item("draconicevolution:awakened_core")], ["awakened"]),
    Q("draconic_chest", "Draconic Chestpiece", [item("draconicevolution:draconic_chestpiece")], ["draconic_core"],
      shape="gear", size=1.5),
    Q("chaos", "Chaos Guardian", [item("draconicevolution:chaos_shard")], ["draconic_core"], shape="diamond", size=2.0, rewards=[xp(50)]),
    Q("reactor", "Draconic Reactor", [item("draconicevolution:reactor_stabilizer", 4), item("draconicevolution:reactor_injector")],
      ["chaos", "energy_core"], optional=True),
]

# ---------------------------------------------------------------- 12
c = chapter("new_worlds", "IX. Rifts", "rftoolsdim:dimension_builder")
c += [
    Q("shards", "Dimensional Shards", [item("rftoolsbase:dimensionalshard", 16)], ["me_network", "wither"], shape="hexagon"),
    Q("machine_frame", "Machine Frame", [item("rftoolsbase:machine_frame")], ["shards"]),
    Q("researcher", "Research", [item("rftoolsdim:researcher"), item("rftoolsdim:dimlet_workbench")], ["machine_frame"]),
    Q("dimlets", "Dimlets", [item("rftoolsdim:empty_dimlet", 16)], ["researcher"]),
    Q("builder", "A Door of Our Own", [item("rftoolsdim:dimension_builder")], ["dimlets", "wyvern_core"]),
    Q("power", "Feeding It", [item("rftoolspower:dimensionalcell_advanced")], ["builder"]),
    Q("first_dim", "A World of Your Own", [item("rftoolsdim:realized_dimension_tab")], ["power"], shape="diamond", size=2.0, rewards=[xp(30)]),
    Q("ec_tables", "Extended Crafting", [item("extendedcrafting:black_iron_ingot", 8)], ["wither"], shape="hexagon"),
    Q("ec_components", "Ender and Crystaltine", [item("extendedcrafting:enhanced_ender_ingot", 8),
                                                 item("extendedcrafting:crystaltine_ingot", 8)], ["ec_tables"]),
    Q("ultimate", "The Ultimate Catalyst", [item("extendedcrafting:the_ultimate_catalyst")],
      ["ec_components", "first_dim", "chaos_link", "chaos"], shape="gear", size=1.5),
    Q("chaos_link", "Chaotic Core", [item("draconicevolution:chaotic_core")], ["ec_tables", "chaos"]),
    Q("creative", "Unlimited Power", [item("powah:energy_cell_creative")], ["ultimate", "opus_ready"], shape="gear", size=3.0,
      rewards=[xp(100), {"type": "command", "command": "/prestige finale", "shared": True}]),
]

# ---------------------------------------------------------------- 13
# What the Creative Energy Cell is made of. The cell itself stays in chapter 12 so its quest id is unchanged.
c = chapter("magnum_opus", "X. Magnum Opus", "extendedcrafting:the_ultimate_catalyst")
c += [
    Q("opus_begin", "The Great Work", [check()], ["first_dim", "chaos"], shape="hexagon", size=1.5),
    Q("opus_table", "A Table Big Enough", [item("extendedcrafting:ultimate_table")], ["opus_begin"], shape="diamond"),
    Q("opus_awakened", "The Dragon's Share", [item("draconicevolution:awakened_draconium_block", 20)], ["opus_table"]),
    Q("opus_salt", "Salt of Other Worlds", [item("alekseyspack:worldsalt", 8)], ["opus_table"]),
    Q("opus_worldheart", "Four Worldhearts", [item("alekseyspack:worldheart", 4)], ["opus_salt"], shape="diamond"),
    Q("opus_crystaltine", "Sixteen Crystals", [item("extendedcrafting:crystaltine_block", 16)], ["opus_table"]),
    Q("opus_supremium", "Twelve Harvests", [item("mysticalagriculture:supremium_block", 12)], ["opus_table"]),
    Q("opus_insanium", "Past Supremium", [item("mysticalagradditions:insanium_block", 4)], ["opus_table"]),
    Q("opus_ultimate_block", "The Ultimate Block", [item("extendedcrafting:the_ultimate_block", 4)], ["opus_table"]),
    Q("opus_ender_star", "Ender Stars", [item("extendedcrafting:ender_star", 4)], ["opus_table"]),
    Q("opus_chaotic", "Four Hearts of Chaos", [item("draconicevolution:chaotic_core", 4)], ["opus_table"]),
    Q("opus_nitro", "Nitro", [item("powah:energy_cell_nitro", 4)], ["opus_table"]),
    Q("opus_antimatter", "Antimatter", [item("mekanism:pellet_antimatter", 4)], ["opus_table"]),
    Q("opus_cube", "The Ultimate Cube", [item("mekanism:ultimate_energy_cube", 4)], ["opus_table"]),
    Q("opus_ready", "All Things Gathered", [check()], ["opus_awakened", "opus_crystaltine", "opus_supremium", "opus_insanium", "opus_ultimate_block", "opus_ender_star", "opus_chaotic", "opus_nitro", "opus_antimatter", "opus_cube", "opus_worldheart"], shape="gear", size=2.0, rewards=[xp(50)], hide_lines=True),
]


# ---------------------------------------------------------------- prestige points
# Paid once per run on the last quest of each chapter's main line (numbers from the
# "Prestige timing and progression" write-up; unplayed estimates).
POINTS = {
    "diamond_crop": 1, "steam": 1, "arc_furnace": 2, "five_x": 2, "autocraft": 2, "angel_ring": 1,
    "quarry_builder": 1, "chaos": 4, "first_dim": 5, "opus_ready": 8,
}


def second_line(filename, after, keyed, points, steps):
    """A chapter's Offering or Dispensation: a cluster of its own. steps: (key, title, tasks); the last one pays and needs the rest.

    Every item they ask for is handed in and taken. Task ids don't change, so progress from before still counts.

    Keyed Tithes need their key from the shop and nothing else. (after is unused.)"""
    quests = next(c[3] for c in CHAPTERS if c[0] == filename)
    first = []
    if keyed:
        first = [f"key_{filename}"]
        quests.append(Q(first[0], "Under Seal", [stage(f"prestige_key_{filename}")], [], shape="hexagon", line=2,
                        optional=True, icon="minecraft:tripwire_hook"))
    for n, (key, title, tasks) in enumerate(steps):
        last = n == len(steps) - 1
        deps = [k for k, _, _ in steps[:-1]] if last else list(first)
        tasks = [dict(t, consume=True) if t["type"] == "item" else t for t in tasks]
        quests.append(Q(key, title, tasks, deps, line=2, shape="diamond" if last else "", optional=True))
        if last and points:
            POINTS[key] = points


AE = "ae2"
DE = "draconicevolution"

second_line("island_life", "cobblegen", False, 0, [
    ("stock_cobble", "A Wall of Cobble", [item("minecraft:cobblestone", 256)]),
    ("stock_gravel", "Gravel in Reserve", [item("minecraft:gravel", 128)]),
    ("stock_logs", "Timber Stores", [any_tag("Logs of any tree", LOGS, 64)]),
])
second_line("ores_from_dust", "iron", False, 0, [
    ("bulk_iron", "Iron by the Stack", [item("minecraft:iron_ingot", 64)]),
    ("bulk_copper", "Copper by the Stack", [item("minecraft:copper_ingot", 64)]),
    ("bulk_redstone", "Red Dust", [item("minecraft:redstone", 128)]),
])
second_line("mystical_breeding", "inferium_essence", False, 1, [
    ("tithe_inferium", "The First Tithe", [item(f"{MA}:inferium_essence", 256)]),
    ("tithe_prudentium", "The Second Tithe", [item(f"{MA}:prudentium_essence", 64)]),
    ("tithe_iron", "Harvested Iron", [item(f"{MA}:iron_essence", 64)]),
])
second_line("create", "andesite_alloy", False, 1, [
    ("shop_alloy", "Alloy for the Workshop", [item(f"{CR}:andesite_alloy", 128)]),
    ("shop_cogs", "Every Cog", [item(f"{CR}:cogwheel", 64)]),
    ("shop_brass", "Brass Fittings", [item(f"{CR}:brass_ingot", 32)]),
    ("shop_precision", "Eight Mechanisms", [item(f"{CR}:precision_mechanism", 8)]),
])
second_line("resource_animals", "chickens", False, 0, [
    ("tally_eggs", "The Egg Tally", [item("minecraft:egg", 64)]),
    ("tally_feathers", "Feathers for the Archive", [item("minecraft:feather", 64)]),
    ("tally_honey", "Honey for the Quartermaster", [item("minecraft:honey_bottle", 16)]),
    ("tally_treats", "Treats", [item("productivebees:honey_treat", 16)]),
])
second_line("immersive_engineering", "manual", True, 1, [
    ("levy_coke", "Coke for the Levy", [bale("immersiveengineering:coal_coke", 256), fluid("immersiveengineering:creosote", 32)]),
    ("levy_steel", "A Steel Levy", [bale("immersiveengineering:ingot_steel", 128)]),
    ("levy_blocks", "Frames of the Foundry", [bale("immersiveengineering:light_engineering", 32), bale("immersiveengineering:heavy_engineering", 32)]),
])
second_line("mekanism", "osmium", True, 1, [
    ("vat_osmium", "Osmium Vaults", [bale("mekanism:ingot_osmium", 256), fluid("mekanism:brine", 16)]),
    ("vat_casings", "Casings in Rows", [bale("mekanism:steel_casing", 32)]),
    ("vat_circuits", "Thinking Metal", [bale("mekanism:basic_control_circuit", 64)]),
    ("vat_alloy", "Infused Alloy", [bale("mekanism:alloy_infused", 64)]),
])
second_line("storage", "certus", True, 1, [
    ("archive_certus", "Crystal Archive", [bale("ae2:certus_quartz_crystal", 256)]),
    ("archive_fluix", "Fluix in Bulk", [bale("ae2:fluix_crystal", 128)]),
    ("archive_logic", "Sixty Four Thoughts", [bale("ae2:logic_processor", 64), bale("ae2:calculation_processor", 64),
                                             bale("ae2:engineering_processor", 64)]),
])
second_line("gear", "jetpack", True, 1, [
    ("outfit_coils", "Coils for the Company", [bale("ironjetpacks:basic_coil", 16), bale("ironjetpacks:strap", 16)]),
    ("outfit_helmet", "A Sealed Helm", [sealed("mekanism:mekasuit_helmet")]),
    ("outfit_legs", "Armoured Stride", [sealed("mekanism:mekasuit_pants"), sealed("mekanism:mekasuit_boots")]),
])
second_line("atelier", "chisel", True, 1, [
    ("hall_stone", "Floors for a Hall", [bale("minecraft:smooth_stone", 512)]),
    ("hall_brick", "Walls for a Hall", [bale("minecraft:bricks", 256)]),
    ("hall_glass", "Windows for a Hall", [bale("minecraft:glass", 256)]),
    ("hall_light", "Light for a Hall", [bale("minecraft:sea_lantern", 64)]),
])
second_line("beyond_the_wither", "nether", True, 2, [
    ("war_blaze", "Fire in Store", [bale("minecraft:blaze_rod", 128)]),
    ("war_stars", "Eight Stars", [bale("minecraft:nether_star", 8)]),
    ("war_draconium", "The Dragon Hoard", [bale("draconicevolution:draconium_ingot", 128)]),
    ("war_cores", "Cores for the War", [bale("draconicevolution:draconium_core", 32)]),
])
second_line("new_worlds", "shards", True, 3, [
    ("rift_shards", "Shards by the Crate", [bale("rftoolsbase:dimensionalshard", 256)]),
    ("rift_frames", "Sixteen Frames", [bale("rftoolsbase:machine_frame", 16)]),
    ("rift_dimlets", "Blank Worlds", [bale("rftoolsdim:empty_dimlet", 64)]),
    ("rift_crystaltine", "Crystaltine Stores", [item("extendedcrafting:crystaltine_ingot", 64)]),
])
second_line("magnum_opus", "opus_begin", True, 4, [
    ("echo_supremium", "A Second Harvest", [item(f"{MA}:supremium_block", 32)]),
    ("echo_awakened", "A Second Hoard", [item(f"{DE}:awakened_draconium_block", 32)]),
    ("echo_antimatter", "A Second Sun", [item(f"{MEK}:pellet_antimatter", 16)]),
    ("echo_cubes", "Eight Cubes", [item(f"{MEK}:ultimate_energy_cube", 8)]),
])

# Which islands the team has started on, in this run or an earlier one: the mod sets the stage.
c = next(x[3] for x in CHAPTERS if x[0] == "island_life")
# one gift for whichever of the first five islands this run is on; the harder ones have turn-ins too
for _isle, _name, _gift in (
        ("classic", "Classic", [give("minecraft:bone_meal", 32), give("minecraft:apple", 16)]),
        ("pond", "Pond", [give("minecraft:fishing_rod"), give("minecraft:clay_ball", 32)]),
        ("old_school", "Old School", [give("minecraft:lava_bucket"), give("minecraft:ice", 2)]),
        ("lone_tree", "Lone Tree", [give("minecraft:dirt", 8), give("minecraft:birch_sapling", 2)]),
        ("sapling", "Sapling", [give("minecraft:dirt", 8), give("minecraft:bone_meal", 16)])):
    c.append(Q(f"isle_{_isle}", _name, [stage(f"prestige_island_{_isle}")], [], shape="square", rewards=_gift, optional=True,
               icon="minecraft:grass_block"))
c += [
    Q("lone_timber", "Timber from One Tree", [bale("minecraft:oak_log", 512, taken=True)], ["isle_lone_tree"], optional=True),
    Q("lone_apples", "Fruit of One Tree", [bale("minecraft:apple", 64, taken=True)], ["lone_timber"], shape="diamond", optional=True),
    Q("sapling_earth", "Earth from Nothing", [bale("minecraft:dirt", 512, taken=True)], ["isle_sapling"], optional=True),
    Q("sapling_green", "A Forest", [bale("minecraft:oak_sapling", 128, taken=True)], ["sapling_earth"], shape="diamond", optional=True),
]

# ---------------------------------------------------------------- 14
# Turn-ins that take the goods away and pay prestige points. Each pays once per run except the last.
c = chapter("sacrifice", "The Sacrifice: Tithes", "minecraft:soul_lantern")
c += [
    Q("altar", "The Altar", [check()], ["cobblegen"], shape="hexagon", size=1.5, rewards=[give("ftbquests:screen_1")]),
    Q("offer_stone", "Tithe of Stone", [bale("minecraft:cobblestone", 2048, taken=True)], ["altar"]),
    Q("offer_steel", "Tithe of Steel", [bale("immersiveengineering:ingot_steel", 256, taken=True), fluid("immersiveengineering:creosote", 64)], ["offer_stone"]),
    Q("offer_circuits", "Tithe of Thought", [bale("mekanism:basic_control_circuit", 256, taken=True), fluid("mekanism:heavy_water", 16)], ["offer_steel"]),
    Q("offer_draconium", "Tithe of Dragon Metal", [bale("draconicevolution:draconium_ingot", 256, taken=True), fluid("industrialforegoing:latex", 16)], ["offer_circuits"], shape="diamond"),
    Q("offer_shards", "Tithe of Other Worlds", [bale("rftoolsbase:dimensionalshard", 512, taken=True)], ["offer_draconium"], shape="diamond", size=1.5),
    Q("offer_endless", "The Endless Tithe", [bale("rftoolsbase:dimensionalshard", 1024, taken=True)], ["offer_shards"], shape="gear",
      repeat=True, optional=True),
]
# ---------------------------------------------------------------- island chapters
# Only the chapter's name is visible until the island is bought and picked.
c = chapter("island_cold_athanor", "What the Fire Left", "minecraft:soul_campfire")
c += [
    Q("cold_seal", "Under Seal", [stage("prestige_island_cold_athanor")], [], shape="hexagon", size=1.5),
    Q("cold_stems", "Wood That Does Not Burn", [any_of("Crimson or warped stems", "minecraft:{}_stem", 16, NETHER_TREES)], ["cold_seal"], secret=True),
    Q("cold_tools", "Blackstone", [any_of("A stone pickaxe or better", "minecraft:{}_pickaxe", trees=["stone", "iron", "diamond", "netherite"]), item("minecraft:furnace")], ["cold_stems"], secret=True),
    Q("cold_barrel", "A Red Barrel", [any_of("A crimson or warped barrel", "exdeorum:{}_barrel", trees=NETHER_TREES)], ["cold_stems"], secret=True),
    Q("cold_soil", "The First Soil", [item("minecraft:dirt", 4)], ["cold_barrel"], secret=True),
    Q("cold_green", "Green Again", [any_tag("Logs of any Overworld tree", LOGS, 16)], ["cold_soil"], secret=True),
    Q("cold_sieve", "Sifting the Ashes", [any_of("A crimson or warped sieve", "exdeorum:{}_sieve", trees=NETHER_TREES)], ["cold_green"], secret=True),
    Q("cold_stores", "Stores for the Winter", [bale("minecraft:netherrack", 512, taken=True), bale("minecraft:nether_wart", 128, taken=True)],
      ["cold_sieve", "cold_tools"], shape="gear", size=2.0, secret=True),
]

c = chapter("island_broken_ring", "Nine Small Flames", "minecraft:candle")
c += [
    Q("ring_seal", "Under Seal", [stage("prestige_island_broken_ring")], [], shape="hexagon", size=1.5),
    Q("ring_one", "Water and Reeds", [item("minecraft:clay_ball", 16), item("minecraft:sugar_cane", 16)], ["ring_seal"], secret=True),
    Q("ring_two", "The Bee Shard", [item("minecraft:honeycomb", 3)], ["ring_one"], secret=True),
    Q("ring_three", "The Field", [item("minecraft:wheat", 32)], ["ring_two"], secret=True),
    Q("ring_eight", "Stone and Coal", [item("minecraft:coal", 16)], ["ring_seal"], secret=True),
    Q("ring_seven", "Sand", [item("minecraft:cactus", 16)], ["ring_eight"], secret=True),
    Q("ring_six", "Fire", [item("minecraft:lava_bucket")], ["ring_seven"], secret=True),
    Q("ring_five", "The Red Shard", [item("minecraft:nether_wart", 16)], ["ring_six"], secret=True),
    Q("ring_four", "Where Both Ways Meet", [item("minecraft:iron_ingot", 6)], ["ring_three", "ring_five"], any_dep=True, secret=True),
    Q("ring_whole", "Nine Flames Lit", [sealed("minecraft:candle", 9, taken=True)], ["ring_three", "ring_five", "ring_four"],
      shape="gear", size=2.0, secret=True),
]

POINTS.update({
    "offer_stone": 1, "offer_steel": 1, "offer_circuits": 2, "offer_draconium": 3, "offer_shards": 3,
    "lone_apples": 2, "sapling_green": 2, "cold_stores": 3, "ring_whole": 3,
})
REPEAT_POINTS = {"offer_endless": 1}

# ---------------------------------------------------------------- 15
# Letters between the faction and the Concordance, one per milestone, then the two endings.
# The stages come from the mod when the finale runs; how many prestige quests were finished decides which.
c = chapter("verdict", "The Two Letters", "minecraft:writable_book")
c += [
    Q('letter_first', 'The First Letter', [check()], ['iron'], rewards=[essence(500)], secret=False, shape="hexagon"),
    Q('letter_reply', 'An Answer Not Sent', [check()], ['steam', 'letter_first'], rewards=[essence(500)], secret=True),
    Q('letter_second', 'A Kinder Letter', [check()], ['arc_furnace', 'letter_reply'], rewards=[essence(500)], secret=True),
    Q('letter_charges', 'The Twelve Charges', [check()], ['five_x', 'letter_second'], rewards=[essence(500)], secret=True),
    Q('letter_archive', 'Your Name in Their Archive', [check()], ['me_network', 'letter_charges'], rewards=[essence(500)], secret=True),
    Q('letter_founder', "The Founder's Page", [check()], ['wither', 'letter_archive'], rewards=[essence(500)], secret=True),
    Q('letter_third', 'The Last Offer', [check()], ['first_dim', 'letter_founder'], rewards=[essence(500)], secret=True),
    Q('letter_envoy', 'An Envoy Is Coming', [check()], ['opus_ready', 'letter_third'], rewards=[essence(500)], secret=True),

    Q("end_returned", "A White Door", [stage("prestige_ending_returned")], [], shape="hexagon", size=1.5, optional=True),
    Q("returned_terms", "The Terms", [check()], ["end_returned"], secret=True, optional=True, rewards=[essence(2500)]),
    Q("returned_flame", "One Flame", [check()], ["returned_terms"], shape="diamond", secret=True, optional=True, rewards=[essence(5000)]),
    Q("end_replaced", "A Violet Door", [stage("prestige_ending_replaced")], [], shape="hexagon", size=1.5, optional=True),
    Q("replaced_seats", "Three Seats Declined", [check()], ["end_replaced"], secret=True, optional=True, rewards=[essence(2500)]),
    Q("replaced_thrones", "Four Thrones", [check()], ["replaced_seats"], shape="diamond", secret=True, optional=True, rewards=[essence(5000)]),
]

# ---------------------------------------------------------------- 16
# ProjectE. Gates and EMC values: docs/EMC.md.
PE = "projecte"
c = chapter("transmutation", "Transmutation", f"{PE}:philosophers_stone")
c += [
    Q("phil_stone", "The Stone", [item(f"{PE}:philosophers_stone")], ["andesite_alloy"], shape="hexagon", size=1.5),
    Q("trans_table", "The Table", [item(f"{PE}:transmutation_table")], ["phil_stone"]),
    Q("condenser", "Condense", [item(f"{PE}:condenser_mk1")], ["trans_table"], shape="diamond"),
    Q("relay", "Relay", [item(f"{PE}:relay_mk1")], ["condenser"], optional=True),
    Q("klein", "A Star to Hold It", [item(f"{PE}:klein_star_ein")], ["condenser"]),
    Q("dark_matter", "Dark Matter", [item(f"{PE}:dark_matter")], ["klein", "processors", "draconium_core"], shape="gear", size=2.0),
    Q("endless_open", "Behind the Sigil", [stage("prestige_endless")], [], shape="hexagon", size=1.5, optional=True),
    Q("collector", "Something from Nothing", [item(f"{PE}:collector_mk1")], ["endless_open"], secret=True, optional=True),
    Q("collector_two", "More from Nothing", [item(f"{PE}:collector_mk2")], ["collector"], secret=True, optional=True),
    Q("collector_three", "Without End", [item(f"{PE}:collector_mk3")], ["collector_two"], shape="diamond", secret=True, optional=True),
    Q("tome", "Every Name", [item(f"{PE}:tome")], ["endless_open"], shape="diamond", secret=True, optional=True),
]
POINTS.update({"condenser": 1, "dark_matter": 2})

# ---------------------------------------------------------------- 17
# Dungeons of Iron's Spells and Cataclysm, one worldgate each. The tiers are in the mod: depths/Dungeon.java. docs/WORLDGATES.md.
ISS = "irons_spellbooks"
CATA = "cataclysm"


def gate(tier):
    return give(f"alekseysprestige:dungeon_worldgate_{tier}")


c = chapter("worldgates", "The Worldgates", "alekseysprestige:dungeon_worldgate_1")
c += [
    Q("intro_gates", "A Door in a Box", [check()], ["five_x"], shape="hexagon", size=1.5),
    Q("gate_begin", "I. The Mangrove Hut", [check()], ["intro_gates"], icon="alekseysprestige:dungeon_worldgate_1", shape="hexagon", size=1.5,
      rewards=[gate(1), give("alekseysprestige:hub_recall")]),
    Q("gate_hut", "II. The Pyromancer Tower", [kill(f"{ISS}:apothecarist")], ["gate_begin"], icon="alekseysprestige:dungeon_worldgate_2",
      rewards=[gate(2)]),
    Q("gate_pyre", "III. The Evoker Fort", [kill(f"{ISS}:pyromancer")], ["gate_hut"], icon="alekseysprestige:dungeon_worldgate_3",
      rewards=[gate(3)]),
    Q("gate_fort", "IV. The Ice Spider Den", [kill(f"{ISS}:archevoker")], ["gate_pyre"], icon="alekseysprestige:dungeon_worldgate_4",
      rewards=[gate(4)]),
    Q("gate_den", "V. The Catacombs", [kill(f"{ISS}:ice_spider")], ["gate_fort"], icon="alekseysprestige:dungeon_worldgate_5",
      rewards=[gate(5)]),
    Q("gate_king", "VI. The Ancient Factory", [kill(f"{ISS}:dead_king")], ["gate_den"], icon="alekseysprestige:dungeon_worldgate_6", shape="diamond", size=1.5,
      rewards=[gate(6)]),
    Q("gate_factory", "VII. The Frosted Prison", [kill(f"{CATA}:the_harbinger")], ["gate_king"], icon="alekseysprestige:dungeon_worldgate_7",
      rewards=[gate(7)]),
    Q("gate_prison", "VIII. The Acropolis", [kill(f"{CATA}:maledictus")], ["gate_factory"], icon="alekseysprestige:dungeon_worldgate_8",
      rewards=[gate(8)]),
    Q("gate_acropolis", "IX. The Citadel", [kill(f"{CATA}:scylla")], ["gate_prison"], icon="alekseysprestige:dungeon_worldgate_9",
      rewards=[gate(9), give(f"{ISS}:cinderous_soulcaller")]),
    Q("gate_tyros", "The First Flamebearer", [kill(f"{ISS}:fire_boss")], ["gate_acropolis"], icon=f"{ISS}:cinderous_soulcaller", shape="gear", size=2.5, rewards=[xp(50)]),
    Q("gate_mithril", "Mithril", [item(f"{ISS}:mithril_ingot")], ["gate_hut"], optional=True),
]
POINTS.update({"gate_king": 2, "gate_factory": 2, "gate_prison": 2, "gate_acropolis": 2, "gate_tyros": 4})

# ---------------------------------------------------------------- 18
# Theurgy: the chapter follows the order things are built in. Gates and yields: docs/MAGIC.md.
TH = "theurgy"
c = chapter("theurgy", "The Hermetic Art", f"{TH}:liquefaction_cauldron")


def art(key, title, tasks, deps, **kw):
    return Q(key, title, tasks, deps, rewards=[essence(800)], **kw)


c += [
    art("th_book", "The Hermetica", [part("modonomicon:modonomicon", {"modonomicon:book_id": "theurgy:the_hermetica"})],
        ["andesite_alloy"], shape="hexagon", size=1.5),
    art("th_brazier", "A Better Fire", [item(f"{TH}:pyromantic_brazier")], ["th_book"]),
    art("th_solvent", "The Solvent", [item(f"{TH}:sal_ammoniac_accumulator"), item(f"{TH}:sal_ammoniac_tank")], ["th_brazier"]),
    art("th_sulfur", "Sulfur, the Soul", [item(f"{TH}:liquefaction_cauldron"), item(f"{TH}:alchemical_sulfur_iron", 2)], ["th_solvent"],
        shape="diamond"),
    art("th_salt", "Salt, the Body", [item(f"{TH}:calcination_oven"), item(f"{TH}:alchemical_salt_mineral", 2)], ["th_brazier"],
        shape="diamond"),
    art("th_mercury", "Mercury, the Spirit", [item(f"{TH}:distiller"), item(f"{TH}:mercury_shard", 4)], ["th_brazier"], shape="diamond"),
    art("th_incubator", "Whole Again", [item(f"{TH}:incubator"), item(f"{TH}:incubator_sulfur_vessel"),
                                        item(f"{TH}:incubator_salt_vessel"), item(f"{TH}:incubator_mercury_vessel")],
        ["th_sulfur", "th_salt", "th_mercury"], shape="gear", size=2.0),
    art("th_reform", "Reformation", [item(f"{TH}:mercury_catalyst"), item(f"{TH}:sulfuric_flux_emitter"),
                                     item(f"{TH}:reformation_source_pedestal"), item(f"{TH}:reformation_target_pedestal"),
                                     item(f"{TH}:reformation_result_pedestal")], ["th_incubator"], shape="hexagon", size=1.5),
    art("th_ferment", "Change of Kind", [item(f"{TH}:fermentation_vat")], ["th_reform"], optional=True),
    art("th_digest", "Change of Rank", [item(f"{TH}:digestion_vat"), item(f"{TH}:purified_gold")], ["th_reform"], optional=True),
    art("th_flux", "Fire at a Distance", [item(f"{TH}:caloric_flux_emitter")], ["th_brazier"], optional=True),
    art("th_logistics", "Quicksilver Roads", [item(f"{TH}:mercurial_wand"), item(f"{TH}:logistics_item_extractor"),
                                              item(f"{TH}:logistics_item_inserter")], ["th_mercury"], optional=True),
]

# ---------------------------------------------------------------- book order
# Play order of the home chapters: gen-quests uses it to decide which one asks for an item first. What the book shows is in structure.py.
MAIN = ["prologue", "sacrifice", "island_life", "ores_from_dust", "mystical_breeding", "create", "immersive_engineering", "mekanism",
        "storage", "beyond_the_wither", "new_worlds", "magnum_opus"]
SIDE = ["theurgy", "worldgates", "resource_animals", "transmutation", "gear", "atelier", "verdict",
        "island_cold_athanor", "island_broken_ring", "comforts", "engines"]
# Where a finished quest sends the reader; filled in by structure.py.
NEXT = {}

# ---------------------------------------------------------------- send-offs
# The last quest of each main chapter (since moved to the letters by structure.py) hands over a few things from that chapter's mod. Never something a quest
# asks for (it would tick itself) or a part that skips a gate.
SENDOFF = {
    "cobblegen": [give("exdeorum:cooked_silkworm", 8)],
    "diamond": [give("exdeorum:compressed_gravel", 4), give("exdeorum:compressed_dust", 4)],
    "diamond_crop": [give(f"{MA}:mystical_fertilizer", 8), give(f"{MA}:soulstone_bricks", 32)],
    "auto_sieve": [give(f"{CR}:builders_tea", 4), give(f"{CR}:framed_glass", 16)],
    "arc_furnace": [give(f"{IE}:concrete", 32), give(f"{IE}:steel_scaffolding_standard", 16)],
    "five_x": [give(f"{MEK}:structural_glass", 32)],
    "me_network": [give("ae2:sky_stone_brick", 32), give("ae2:quartz_vibrant_glass", 16)],
    "wyvern_core": [give("draconicevolution:infused_obsidian", 8)],
    "first_dim": [give("rftoolsbase:machine_base", 8), give("rftoolsbase:smartwrench")],
    "opus_ready": [give("minecraft:enchanted_golden_apple", 2)],
}
# ---------------------------------------------------------------- introduction
# First in the book (MAIN), last in this list so hub EMC amounts don't move. It explains prestige and pays nothing.
c = chapter("prologue", "The Terms", "minecraft:writable_book")


def page(key, title, deps, icon, **kw):
    return Q(key, title, [check()], deps, icon=icon, **kw)


c += [
    page("intro_terms", "The Terms", [], "minecraft:writable_book", shape="hexagon", size=2.0),
    page("intro_share", "Sharing EMC", ["intro_terms"], "projecte:transmutation_table"),
    page("intro_points", "Earn Points", ["intro_terms"], "minecraft:amethyst_shard", shape="diamond", size=1.5),
    page("intro_sources", "Which Quests Pay", ["intro_points"], "minecraft:soul_lantern"),
    page("intro_names", "Tithes, Offerings, Dispensations", ["intro_points"], "minecraft:name_tag"),
    page("intro_prestige", "Prestige", ["intro_points"], "minecraft:nether_star", shape="diamond", size=1.5),
    page("intro_lost", "What You Lose", ["intro_prestige"], "minecraft:lava_bucket"),
    page("intro_kept", "What You Keep", ["intro_prestige"], "minecraft:ender_chest"),
    page("intro_spend", "The Offer", ["intro_prestige"], "minecraft:gold_ingot", shape="diamond", size=1.5),
    page("intro_keys", "Chapter Keys", ["intro_spend"], "minecraft:tripwire_hook"),
    page("intro_islands", "New Islands", ["intro_spend"], "minecraft:grass_block"),
    page("intro_again", "Begin Again", ["intro_spend"], "minecraft:oak_sapling", shape="diamond", size=1.5),
    page("intro_coins", "Quintessence", ["intro_again"], "minecraft:experience_bottle"),
    page("intro_ending", "How It Ends", ["intro_again"], "minecraft:ender_eye"),
]

# ---------------------------------------------------------------- guides
# After every other chapter, so hub EMC amounts don't move.
import guides  # noqa: E402

# ---------------------------------------------------------------- arrangement
# Everything above is grouped by home chapter, which quest ids come from. structure.py decides what is shown where.
import structure  # noqa: E402

# ---------------------------------------------------------------- descriptions
from text import DESC, STORY  # noqa: E402
from plain import PLAIN  # noqa: E402

import story  # noqa: E402

DESC.update(guides.DESC)
DESC.update(story.PROOFS)
STORY.update({k: read for k, (read, _) in story.PATH.items()})
DESC.update({k: f"&7{do}&r" for k, (_, do) in story.PATH.items()})  # gray, so whoever reads out loud knows where to stop

for _f, _t, _i, _qs in CHAPTERS:
    for _q in _qs:
        if _q.key not in DESC:
            raise SystemExit(f"quest '{_q.key}' has no description in scripts/quests/text.py")
        _q.desc = "\n\n".join(filter(None, (PLAIN.get(_q.key), STORY.get(_q.key), DESC[_q.key], tribute.how(_q.tasks))))
