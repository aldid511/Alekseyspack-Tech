"""The Handbook: the two guide chapters, Comforts (quality of life) and Engines (automation).

They explain how things work. They pay no Quintessence (keys start with com_ / eng_, see book.essence_reward)
and no prestige points. A quest opens once its item can be made, and only quests where something is crafted
give a reward, something that goes with that item.
"""

from book import CR, ED, IE, MA, MEK, RODS, TREES, MESHES, Q, any_of, chapter, check, give, item

GEN = "havencobblegens"
DESC = {}


def page(key, title, icon, deps, text, **kw):
    """A page about a key or a habit: tick it once read. No reward."""
    DESC[key] = text
    return Q(key, title, [check()], deps, icon=icon, **kw)


def make(key, title, tasks, deps, text, reward=(), **kw):
    """A quest that finishes when the thing is made."""
    DESC[key] = text
    return Q(key, title, tasks, deps, rewards=[give(*r) for r in reward], **kw)


# ---------------------------------------------------------------- Comforts
c = chapter("comforts", "Comforts", "minecraft:red_bed")
c += [
    page("com_start", "Small Mercies", "minecraft:red_bed", [],
         "Exile doesn't have to be uncomfortable.\n\n"
         "This chapter is the tricks that save your wrists and your temper. Nothing here is required.",
         shape="hexagon", size=2.0),
    page("com_recipes", "Ask the Book", "minecraft:knowledge_book", ["com_start"],
         "Point at any item and press R to see how it is made, or U to see what it is used in. "
         "Press A to pin it to your favorites.\n\nThe search box under the item list finds things by name."),
    make("com_sort", "Tidy Up", [item("minecraft:chest")], ["com_start"],
         "Middle click in a chest or your inventory to sort it.\n\n"
         "Hold shift and drag the mouse across items to move them all, or hold a stack and drag to spread it out.", icon="minecraft:chest"),
    make("com_grid", "The Crafting Grid", [item("minecraft:crafting_table")], ["com_start"],
         "A crafting table has buttons to rotate, spread out and clear the grid, and it keeps your items when you close it.\n\n"
         "Point at a stack and press K to compress it, nine into one. Ctrl+K unpacks it, and Alt+K unpacks every stack of it.\n\n"
         "If one pattern makes two different things, a small button lets you pick.", icon="minecraft:crafting_table"),
    page("com_home", "Move Home", "minecraft:compass", ["com_start"],
         "Stand anywhere on your island and type /sethome, or press P and pick Set home here.\n\n"
         "In a party only the leader and officers can. No cheats needed."),
    make("com_twerk", "Encourage the Trees", [any_of("Any sapling", "minecraft:{}_sapling", trees=["oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "cherry"])], ["com_start"],
         "Crouch, stand, crouch again beside a sapling. Each crouch has a chance to push it along.\n\n"
         "It works on saplings only. Nobody is watching. Probably.", icon="minecraft:oak_sapling"),
    page("com_map", "Know Your Way", "minecraft:map", ["com_start"],
         "The minimap in the corner is yours, and there is a full world map too. Both can hold waypoints.\n\n"
         "Their keys are under Options, Controls. You can search that screen; look for Xaero."),
    make("com_shears", "Shears Before Iron", [item("woodenshears:wooden_shears")], ["crook"],
         "Wooden shears collect leaves long before you see an iron ingot.\n\n"
         "They wear out fast. Carry planks.",
         reward=[("minecraft:apple", 8)]),
    make("com_backpack", "Deeper Pockets", [any_of("Any backpack", "sophisticatedbackpacks:{}", trees=["backpack"] + [
         f"{m}_backpack" for m in ["copper", "iron", "gold", "diamond", "netherite"]])], ["string"],
         "A backpack is a second inventory. Wear it on your back, or set it down like a chest.\n\n"
         "Better materials make it bigger and give it more upgrade slots.",
         reward=[("minecraft:bread", 8)], shape="hexagon"),
    make("com_upgrades", "Pockets With Opinions", [item("sophisticatedbackpacks:pickup_upgrade")], ["com_backpack", "iron"],
         "Upgrades go in the slots at the side of an open backpack.\n\n"
         "The pickup upgrade puts what you walk over straight into the bag. Its filter decides what it takes. "
         "There are upgrades for magnets, feeding you and much more: look in EMI.",
         reward=[("minecraft:cooked_chicken", 8)]),
    make("com_ultimine", "The Whole Vein", [any_of("A stone pickaxe or better", "minecraft:{}_pickaxe", trees=["stone", "iron", "diamond", "netherite"])], ["cobble"],
         "Hold the ` key (left of 1) and break a block to take every connected block of the same kind.\n\n"
         "Scroll while holding it to change the shape. It makes you hungrier, so pack a lunch.", icon="minecraft:iron_pickaxe"),
    make("com_compressed_sieve", "Nine at Once", [any_of("Any wooden compressed sieve", f"{ED}:{{}}_compressed_sieve")], ["iron_mesh"],
         "Pack nine cobblestone, dirt, gravel or sand into one compressed block in a crafting table.\n\n"
         "A compressed sieve takes those, and a compressed hammer crushes them. One go does the work of many.",
         reward=[(f"{ED}:dust", 32)]),
    make("com_wand", "Point and Build", [any_of("Any building wand", "reconstructedwands:{}_wand", trees=["stone", "iron", "diamond", "infinity"])], ["iron"],
         "Right click the face of a block and the wand extends that whole surface, using blocks from your inventory.\n\n"
         "Better wands place more at once.",
         reward=[("minecraft:stone_bricks", 64)]),
    make("com_elevator", "No More Ladders", [any_of("Two elevators of any color", "elevatorid:elevator_{}", 2, trees=[
         "white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple",
         "blue", "brown", "green", "red", "black"])], ["iron"],
         "Put two elevators of the same color above each other.\n\n"
         "Stand on one and jump to go up. Sneak to go down.",
         reward=[("minecraft:scaffolding", 32)]),
    make("com_tiered", "Bigger on the Inside", [
         any_of("An iron chest or better", "sophisticatedstorage:{}_chest", trees=["iron", "gold", "diamond", "netherite"]),
         any_of("An iron barrel or better", "sophisticatedstorage:{}_barrel", trees=["iron", "gold", "diamond", "netherite"])], ["iron"],
         "Chests and barrels come in tiers, and a better one holds more. They take upgrades like a backpack does.\n\n"
         "A tier upgrade turns a placed one into the next tier and keeps what is in it.",
         reward=[("minecraft:chest", 4)]),
    make("com_controller", "One Door for Everything", [item("sophisticatedstorage:controller")], ["com_tiered"],
         "Set the controller against your chests and barrels, each touching it or another that does.\n\n"
         "Put items into the controller and they go where that item already lives.",
         reward=[("minecraft:barrel", 4)]),
    make("com_terminal", "Every Chest at Once", [item("toms_storage:inventory_connector"), item("toms_storage:storage_terminal")], ["iron"],
         "Place the connector against your wall of chests and the terminal where it touches the connector.\n\n"
         "One screen now lists everything in them, with a search box.",
         reward=[("minecraft:chest", 8)], shape="diamond", size=1.5),
]

# ---------------------------------------------------------------- Engines
c = chapter("engines", "Engines", f"{ED}:mechanical_sieve")
c += [
    page("eng_start", "Let It Run", "minecraft:clock", ["cobblegen"],
         "You have clicked enough. This chapter is the machines that click for you.\n\n"
         "Nothing here is required.",
         shape="hexagon", size=2.0),
    make("eng_cobble", "A Box of Rocks", [any_of("A wooden cobblestone generator or better", f"{GEN}:{{}}_cobble_gen", trees=[
         "wooden", "stone", "iron", "gold", "diamond", "emerald", "netherite"])], ["eng_start"],
         "This block makes cobblestone by itself. It fills a container placed above it, or a hopper below takes from it.\n\n"
         "Put a stone block such as andesite or netherrack beside it and it copies that instead.",
         reward=[("minecraft:cooked_beef", 8)], shape="diamond"),
    make("eng_hopper", "Downhill", [item("minecraft:hopper", 2)], ["eng_start", "iron"],
         "A hopper pulls from the block above and pushes into the block it points at. Sneak and place it against a chest "
         "to aim it there.\n\nA redstone signal stops it.",
         reward=[("minecraft:barrel", 4)]),
    make("eng_cobble_better", "Faster Rocks", [any_of("An iron cobblestone generator or better", f"{GEN}:{{}}_cobble_gen", trees=[
         "iron", "gold", "diamond", "emerald", "netherite"])], ["eng_cobble", "iron"],
         "Wooden makes one every 5 seconds, stone every 4, iron every 3.\n\n"
         "An upgrade item turns a placed generator into the next tier without breaking it.",
         reward=[("minecraft:stone_bricks", 64)]),
    make("eng_power", "First Spark", [any_of("Any Powah furnator", "powah:furnator_{}", trees=RODS)], ["eng_start", "iron"],
         "The machines ahead run on power, called FE.\n\n"
         "Powah's furnator burns coal or charcoal and makes it. Set it against the machine, or join them with an energy pipe. "
         "EMI shows how to build one.",
         reward=[("minecraft:charcoal", 32)], shape="gear", size=1.5),
    make("eng_sieve", "The Sieve That Never Tires", [item(f"{ED}:mechanical_sieve")], ["eng_power", "redstone"],
         "Give it power, a mesh, and a stack of what you want sifted.\n\n"
         "A better mesh finds better things, and Efficiency on the mesh makes it faster. Meshes still wear out.",
         reward=[("minecraft:gravel", 64)], shape="diamond", size=1.5),
    make("eng_hammer", "The Hammer That Swings Itself", [item(f"{ED}:mechanical_hammer")], ["eng_power", "stone_hammer"],
         "Feed it cobblestone and it gives gravel. Feed it gravel and it gives sand.\n\n"
         "It works bare, but about twice as fast with a hammer in its tool slot. That hammer wears out. "
         "Fortune and Efficiency on it count.",
         reward=[("minecraft:cobblestone", 64)], shape="diamond", size=1.5),
    make("eng_pipes", "Join Them Up", [item("pipez:item_pipe", 16), item("pipez:wrench")], ["eng_hopper"],
         "Join two blocks with pipe, then use the wrench on the end that should give. It now pulls items out "
         "and carries them to the other end.\n\n"
         "Hammer into sieve into chest, and you have a factory. Energy pipes carry power the same way.",
         reward=[("minecraft:redstone", 16)], shape="hexagon"),
    make("eng_roost", "Eggs Without Effort", [item("chickens:breeder")], ["chickens"],
         "A breeder takes two chickens and seeds and hatches more. A roost holds chickens and collects what they lay.\n\n"
         "Empty them with a hopper or a pipe.",
         reward=[("minecraft:wheat_seeds", 32)]),
    make("eng_harvester", "The Reaper", [item(f"{MA}:harvester")], ["iron_crop", "eng_power"],
         "Give it power and face it at your crops. It picks the ripe ones and keeps what drops.\n\n"
         "A hoe in its slot and a better upgrade make its reach bigger.",
         reward=[("minecraft:bone_meal", 16)]),
    make("eng_cobble_gold", "Gilded Rocks", [any_of("A gold cobblestone generator or better", f"{GEN}:{{}}_cobble_gen", trees=[
         "gold", "diamond", "emerald", "netherite"])], ["eng_cobble_better", "andesite_alloy"],
         "One every 2 seconds. Its recipe wants andesite alloy.",
         reward=[("minecraft:andesite", 64)]),
    make("eng_cobble_diamond", "Brilliant Rocks", [any_of("A diamond cobblestone generator or better", f"{GEN}:{{}}_cobble_gen", trees=[
         "diamond", "emerald", "netherite"])], ["eng_cobble_gold", "steel"],
         "One every second. Its recipe wants a steel plate from the foundry.",
         reward=[("minecraft:bricks", 64)]),
    make("eng_cobble_emerald", "Green Rocks", [any_of("An emerald cobblestone generator or better", f"{GEN}:{{}}_cobble_gen", trees=[
         "emerald", "netherite"])], ["eng_cobble_diamond", "casing"],
         "Two every second. Its recipe wants a Mekanism control circuit.",
         reward=[("minecraft:quartz_block", 32)]),
    make("eng_cobble_netherite", "Too Many Rocks", [item(f"{GEN}:netherite_cobble_gen")], ["eng_cobble_emerald", "processors"],
         "Four every second. Its recipe wants an engineering processor.\n\n"
         "You will never be short of stone again.",
         reward=[("minecraft:deepslate_tiles", 64)]),
]
