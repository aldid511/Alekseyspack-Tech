"""Turn-in goods: what Tithes, Dispensations and island turn-ins ask for.

Such a turn-in must not have EMC, so the Transmutation Table can't hand it over. Rather than taking EMC away
from things people use every day, the quest asks for them packed up: a Bale is 8 of an item tied around one
string, a Sealed item is a single one. gen-quests.py registers each one used in the book (KubeJS item,
recipe, texture, EMC 0).
"""

# source item: (name, colour of the bundle)
GOODS = {
    "minecraft:cobblestone": ("Cobblestone", (128, 128, 132)),
    "minecraft:dirt": ("Dirt", (134, 96, 67)),
    "minecraft:oak_log": ("Logs", (160, 128, 76)),
    "minecraft:oak_sapling": ("Saplings", (86, 140, 58)),
    "minecraft:apple": ("Apples", (192, 52, 44)),
    "minecraft:netherrack": ("Netherrack", (122, 52, 52)),
    "minecraft:nether_wart": ("Nether Wart", (156, 30, 40)),
    "minecraft:candle": ("Candle", (222, 198, 148)),
    "minecraft:smooth_stone": ("Smooth Stone", (162, 162, 164)),
    "minecraft:bricks": ("Bricks", (158, 84, 66)),
    "minecraft:glass": ("Glass", (188, 226, 232)),
    "minecraft:sea_lantern": ("Sea Lanterns", (172, 222, 208)),
    "minecraft:blaze_rod": ("Blaze Rods", (240, 168, 36)),
    "minecraft:nether_star": ("Nether Stars", (226, 232, 236)),
    "immersiveengineering:coal_coke": ("Coal Coke", (70, 70, 78)),
    "immersiveengineering:ingot_steel": ("Steel", (112, 120, 132)),
    "immersiveengineering:light_engineering": ("Light Engineering Blocks", (146, 160, 150)),
    "immersiveengineering:heavy_engineering": ("Heavy Engineering Blocks", (96, 108, 100)),
    "mekanism:ingot_osmium": ("Osmium", (150, 176, 196)),
    "mekanism:steel_casing": ("Steel Casings", (132, 138, 146)),
    "mekanism:basic_control_circuit": ("Control Circuits", (196, 80, 70)),
    "mekanism:alloy_infused": ("Infused Alloy", (208, 104, 62)),
    "mekanism:mekasuit_helmet": ("MekaSuit Helmet", (88, 196, 120)),
    "mekanism:mekasuit_pants": ("MekaSuit Pants", (68, 168, 104)),
    "mekanism:mekasuit_boots": ("MekaSuit Boots", (50, 140, 88)),
    "ae2:certus_quartz_crystal": ("Certus Quartz", (158, 206, 232)),
    "ae2:fluix_crystal": ("Fluix", (156, 96, 200)),
    "ae2:logic_processor": ("Logic Processors", (228, 184, 72)),
    "ae2:calculation_processor": ("Calculation Processors", (104, 196, 224)),
    "ae2:engineering_processor": ("Engineering Processors", (112, 220, 200)),
    "ironjetpacks:basic_coil": ("Jetpack Coils", (200, 132, 60)),
    "ironjetpacks:strap": ("Jetpack Straps", (138, 100, 62)),
    "draconicevolution:draconium_ingot": ("Draconium", (132, 70, 186)),
    "draconicevolution:draconium_core": ("Draconium Cores", (168, 92, 220)),
    "rftoolsbase:dimensionalshard": ("Dimensional Shards", (96, 214, 214)),
    "rftoolsbase:machine_frame": ("Machine Frames", (110, 110, 140)),
    "rftoolsdim:empty_dimlet": ("Empty Dimlets", (90, 130, 200)),
}
BALE = 8

# Goods any tree's version goes into: source item -> the tag its recipe takes
ANY_TREE = {"minecraft:oak_log": "minecraft:logs_that_burn", "minecraft:oak_sapling": "minecraft:saplings"}

# Liquids that are only made by processing: (name, the bucket, which gets no EMC either)
FLUIDS = {
    "immersiveengineering:creosote": ("Creosote Oil", "immersiveengineering:creosote_bucket"),
    "mekanism:brine": ("Brine", "mekanism:brine_bucket"),
    "mekanism:heavy_water": ("Heavy Water", "mekanism:heavy_water_bucket"),
    "industrialforegoing:latex": ("Latex", "industrialforegoing:latex_bucket"),
}

# item id: (source, how many of the source, name); filled in as the book asks for them
USED = {}


def use(kind, source, per):
    name = GOODS[source][0]
    item = f"alekseyspack:{kind}_{source.split(':')[1]}"
    USED[item] = (source, per, f"Bale of {name}" if kind == "bale" else f"Sealed {name}")
    return item


def how(tasks):
    """The line under a quest's text that says how to make what it asks for."""
    lines = []
    liquid = [f"{t['amount'] // 1000} buckets of {FLUIDS[t['id']][0]}." for t in tasks if t["type"] == "fluid"]
    for t in tasks:
        if t.get("id") not in USED:
            continue
        source, per, name = USED[t["id"]]
        what = GOODS[source][0]
        recipe = f"{per} {what} around one string" if per > 1 else f"one {what} and one string"
        lines.append(f"{t['count']} x {name}: {recipe}.")
    out = []
    if lines:
        taken = "They are taken for good." if any(t.get("consume") for t in tasks) else "You keep them."
        out.append("\n".join(lines) + f"\nThese have no EMC, so the table can't make them. {taken}")
    if liquid:
        out.append("\n".join(liquid) + "\nLiquids go in through a Task Screen (The Altar gives one): place it, right click it, "
                   "pick this quest's liquid and pipe it in. It is taken for good.")
    return "\n\n".join(out)
