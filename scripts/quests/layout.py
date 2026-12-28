"""Hand placement and art for each quest chapter.

POS: quest key -> (x, y) in quest-book units (one quest icon is about 1 unit; y grows downwards).
LABELS: (text, x, y) section labels drawn as pixel-art images.
Quests missing from POS fall back to the automatic column layout.
A story part's last position is the link to the Proof it waits for (structure.LINKS).
"art" names another chapter's painting to use, and "flip" mirrors it.
"""

# What the kinds of turn-in are called (text.py, gen-quests.py and prestige_shop.json use them in sentences too).
NAMES = {"keyed": "Dispensation", "open": "Offering", "sacrifice": "Tithes"}

CHAPTERS = {
    "comforts": {
        "pos": {
            "com_start": (0, 0),
            "com_recipes": (-5, 2.4), "com_sort": (-3.4, 2.4), "com_grid": (-1.8, 2.4),
            "com_home": (-5, 4), "com_twerk": (-3.4, 4), "com_map": (-1.8, 4),
            "com_shears": (1.8, 2.4), "com_backpack": (3.6, 2.4), "com_upgrades": (5.4, 2.4), "com_ultimine": (1.8, 4),
            "com_compressed_sieve": (-3, 6.8), "com_wand": (-1, 6.8), "com_elevator": (1, 6.8), 
        },
        "labels": [("From the start", -3.4, 1.2), ("Early on", 3.6, 1.2), ("After iron", 0, 5.6)],
    },
    "engines": {
        "subtitle": "automation",
        "pos": {
            "eng_start": (0, 0),
            "eng_cobble": (-4, 2), "eng_cobble_better": (-4, 3.8), "eng_cobble_gold": (-4, 5.6),
            "eng_cobble_diamond": (-4, 7.4), "eng_cobble_emerald": (-4, 9.2), "eng_cobble_netherite": (-4, 11),
            "eng_power": (0, 2.4), "eng_sieve": (-1.4, 4.6), "eng_hammer": (1.4, 4.6), "eng_harvester": (0, 6.6),
            "eng_hopper": (4, 2), "eng_pipes": (4, 4), "eng_roost": (4, 6),
        },
        "labels": [("Rocks", -5.8, 2), ("Power", 0, 1.3), ("Moving things", 5.8, 3)],
    },
    "prologue": {
        # the loop, clockwise: earn, prestige, spend, begin again
        "subtitle": "how prestige works",
        "pos": {
            "intro_terms": (-3.6, -3.4), "intro_share": (-6.4, -3.4), "intro_path": (-3.6, -5.6),
            "intro_points": (0, -3.4), "intro_sources": (-1.2, -1.6), "intro_names": (1.2, -1.6),
            "intro_prestige": (4.2, 0), "intro_lost": (6.4, -1.2), "intro_kept": (6.4, 1.2),
            "intro_spend": (0, 3.4), "intro_keys": (1.4, 5.2), "intro_islands": (-1.4, 5.2),
            "intro_again": (-4.2, 0), "intro_coins": (-6.4, 1.2), "intro_ending": (-6.4, -1.2),
        },
        "labels": [("1. Earn", 2.4, -3.8), ("2. Prestige", 4.6, -2.4), ("3. Spend", 2.4, 3.4), ("4. Again", -4.2, 1.8)],
    },
    "island_life": {
        # a broken Roman arch over the island choices
        "subtitle": "starting out",
        "pos": {
            "welcome": (0, 6), "crook": (0, 4), "silkworm": (0, 2), "string": (0.6, 0.2),
            "barrel": (1.8, 4.8), "dirt": (1.8, 2.8), "water_crucible": (7.4, 2.2), "sieve": (4.8, -1.6),
            "cobble": (7.2, -1.2), "hammer": (9, 0), "gravel": (9.8, 1.6), "porcelain": (9.8, 3.4),
            "lava_crucible": (9.8, 5.2), "cobblegen": (9.8, 7), "isle_classic": (2.4, 6.6),
            "isle_lone_tree": (3.4, 7.8), "isle_sapling": (4.8, 8.4), "isle_pond": (6.2, 7.8), "isle_old_school": (7.2, 6.6),
            "lone_timber": (3.0, 9.4), "lone_apples": (2.4, 10.9), "sapling_earth": (4.8, 10.0), "sapling_green": (4.8, 11.6),
        },
        "labels": [("Your Island", 4.8, 5.2)],
    },
    "ores_from_dust": {
        # dust falling through a funnel
        "subtitle": "iron from dust",
        "pos": {
            "flint_mesh": (-2.4, 0), "iron": (0, 1.6), "iron_mesh": (2.4, 0), "letter_first": (0, 3.8),
            "proof_resources_1": (0, 6.4),
        },
        "labels": [],
    },
    "create": {
        # a wheel, turning
        "subtitle": "first machines",
        "pos": {
            "andesite_alloy": (0, 3.6), "water_wheel": (-3.2, 1.8), "press": (-3.2, -1.4), "mixer": (0, -3),
            "zinc": (3.2, -1.4), "letter_reply": (3.2, 1.8), "proof_machines": (6.2, 1.8),
        },
        "labels": [],
    },
    "immersive_engineering": {
        # the arches of an aqueduct
        "subtitle": "steel and power",
        "pos": {
            "manual": (0, 2.4), "hammer_ie": (1.6, 0.4), "coke_oven": (3.6, -0.4), "coke": (5.6, 0.4),
            "blast_furnace": (7.2, 2.4), "steel": (8.8, 0.4), "letter_second": (11, -0.4), "proof_storage": (13.8, 0.6),
        },
        "labels": [],
    },
    "mekanism": {
        # an alchemist's flask
        "subtitle": "more metal per ore",
        "pos": {
            "osmium": (0, -4.6), "casing": (0, -2.4), "enrichment": (-2.6, 0), "five_x": (-1.6, 2.8),
            "letter_charges": (1.6, 2.8), "proof_power_1": (4.6, 2.8),
        },
        "labels": [],
    },
    "storage": {
        # the columns of a temple
        "subtitle": "a memory for everything",
        "pos": {
            "certus": (-3.2, 5), "inscriber": (-3.2, 2.4), "processors": (-1.8, 0), "me_network": (1.8, 0),
            "letter_archive": (3.2, 2.4), "proof_resources_2": (3.2, 5.2),
        },
        "labels": [],
    },
    "beyond_the_wither": {
        # a dragon, tail to wings
        "subtitle": "nether and end",
        "pos": {
            "nether": (0, 6), "wither_skulls": (1.8, 7), "wither": (3.8, 6), "end_eyes": (5.2, 4.2), "end": (6.6, 2.6),
            "dragon": (8.8, 1.4), "draconium": (11, 2.4), "fusion": (12.8, 1.2), "wyvern_core": (14.6, -0.2),
            "letter_founder": (16.4, -1.8), "proof_gear": (19, -2.8),
        },
        "labels": [],
    },
    "atelier": {
        # a column with its capital and base, and a scaffold beside it
        "subtitle": "building",
        "pos": {
            "chisel": (0, 6), "stone_wand": (0, 4), "iron_wand": (0, 2), "diamond_wand": (-2, 0),
            "infinity_wand": (-3.6, -1.8), "quarry_builder": (2, 0), "shape_card": (3.6, -1.8),
            "building_gadget": (6.4, 5.6), "exchanger": (7.6, 3.6), "copy_paste": (8.8, 1.6), "wands": (5.2, 3.6),
        },
        "labels": [("Wands", 0, 7.4), ("Gadgets", 7, 7.2)],
    },
    "new_worlds": {
        # a ring gate
        "subtitle": "worlds of your own",
        "pos": {
            "shards": (0, 4.6), "researcher": (-3.6, 3), "dimlets": (-4.6, 0), "builder": (-3.6, -3), "first_dim": (0, -4.6),
            "chaos": (3.8, -2.8), "letter_third": (4.4, 0.4), "proof_power_2": (3.2, 3.4),
        },
        "labels": [],
    },
    "goal_resources": {
        # three gardens side by side: a sieve, a tree and two nests
        "subtitle": "sieves or crops or livestock",
        "art": "mystical_breeding",
        "pos": {
            "copper": (-14.4, 0), "gold": (-12, 0), "stone_hammer": (-14.4, 2.2), "redstone": (-12, 2.2),
            "diamond": (-9.6, 2.2), "mech_sieve": (-14.4, 4.4), "compressed": (-12, 4.4), "prosperity": (-9.6, 4.4),
            "blaze": (-9.6, 0), "inferium_essence": (0, 8), "inferium_seeds": (-1.4, 6.4), "crop_sticks": (1.4, 6.4),
            "analyzer": (2.4, 4.8), "first_cross": (0, 4.6), "farmland": (-2.6, 2.4), "tier1": (0, 2.8),
            "infusion_crystal": (0, 1), "prudentium": (-1.4, -0.4), "tier2": (0, -1.8), "iron_crop": (0, -3.6),
            "harvester": (-2.8, -4.4), "stats": (2.8, -4.4), "gold_crop": (0, -5.6), "diamond_crop": (0, -7.4),
            "star_crop": (2.8, -6.8), "chickens": (8.4, 4), "catcher": (7, 2.4), "chicken_breeder": (7.4, 0.4),
            "iron_chicken": (9, -0.8), "gold_chicken": (10.4, 0.6), "diamond_chicken": (10.6, 2.4), "bees": (15.6, 4),
            "bee_cage": (17, 2.4), "centrifuge": (14.4, 2.2), "bee_breeding": (15.8, 0.4), "redstone_bee": (14.4, -0.8),
            "diamond_bee": (13.2, 0.6), "proof_resources_1": (-4, 11), "proof_resources_2": (4, 11),
        },
        "labels": [("Sieves", -12, -1.6), ("Crops", 0, 9.4), ("Chickens", 8.6, 5.8), ("Bees", 15.4, 5.8), ("Pick any of these ways", 0, -9.2), ("The Proofs", 0, 12.8)],
    },
    "goal_machines": {
        # three workshops under one roof
        "subtitle": "create - ie - mekanism",
        "art": "create",
        "flip": True,
        "pos": {
            "goggles": (-8.6, 3.4), "fan": (-10.2, 1), "millstone": (-7, 1), "auto_sieve": (-10.2, -1.4),
            "precision": (-7, -1.4), "crafter": (-8.6, -3.4), "steam": (-5.6, -3.4), "engineering": (0, 3.4),
            "crusher": (-1.6, 1), "metal_press": (1.6, 1), "arc_furnace": (0, -1.4), "cloche": (2.6, -2.6),
            "purification": (7, 3.4), "injection": (9, 1.4), "machine_frame": (11.2, 3.4), "ec_tables": (7, -1.4),
            "ec_components": (9.4, -2.6), "proof_machines": (0, -5.4),
        },
        "labels": [("Create", -8.6, 5), ("Immersive Engineering", 0, 5), ("Mekanism", 8, 5), ("RFTools", 11.4, 5), ("Extended Crafting", 8.2, 0), ("The Proof", 0, -7)],
    },
    "goal_power": {
        # three fires feeding one
        "subtitle": "ie - mekanism - powah",
        "art": "immersive_engineering",
        "flip": True,
        "pos": {
            "dynamo": (-6.4, 3), "wires": (-6.4, 0.6), "energy_cube": (0, 3), "gas_gen": (-1.4, 0.6), "fission": (1.4, 0.6),
            "powah_orb": (6.4, 3), "powah_crystals": (6.4, 0.6), "powah_reactor": (6.4, -1.8), "energy_core": (-6.4, -4.2),
            "reactor": (-4.4, -5.6), "power": (6.4, -5), "proof_power_1": (0, -2.6), "proof_power_2": (0, -6),
        },
        "labels": [("Immersive Engineering", -6.4, 4.6), ("Mekanism", 0, 4.6), ("Powah", 6.4, 4.6), ("Late game", -6.4, -2.6), ("RFTools", 6.4, -3.5), ("The Proofs", 0, -7.8)],
    },
    "goal_storage": {
        # shelves around an altar
        "subtitle": "sophisticated - toms - ae2",
        "art": "storage",
        "flip": True,
        "pos": {
            "backpack": (-7, 3), "com_tiered": (-4.4, 3), "com_controller": (-4.4, 0.6), "drawers": (-7, 0.6),
            "com_terminal": (0.6, 1.8), "autocraft": (5.4, 1.8), "pipez": (9, 1.8), "proof_storage": (0, -2.8),
        },
        "labels": [("Sophisticated Storage", -5.7, 4.6), ("Tom's", 0.6, 4.6), ("AE2", 5.4, 4.6), ("Pipes", 9, 4.6), ("The Proof", 0, -4.6)],
    },
    "goal_gear": {
        # a pair of wings over a suit of armour
        "subtitle": "mekasuit - draconic - flight",
        "art": "gear",
        "pos": {
            "meka": (-6, 1.8), "draconium_core": (-2.6, 3), "wyvern_chest": (-1.4, 0.8), "awakened": (0.6, 3),
            "draconic_core": (2.6, 3), "draconic_chest": (2.6, 0.8), "jetpack": (6.6, 3), "angel_ring": (6.6, 0.6),
            "proof_gear": (-1.4, -3),
        },
        "labels": [("MekaSuit", -6, 4.6), ("Draconic", 0, 4.6), ("Flight", 6.6, 4.6), ("The Proof", -1.4, -4.8)],
    },
    "sacrifice": {
        # an altar with a long flight of steps
        "subtitle": "turn-ins for prestige",
        "pos": {
            "altar": (0, 3), "offer_stone": (-2.4, 1.8), "offer_steel": (-2.4, 0), "offer_circuits": (-1.2, -1.6),
            "offer_draconium": (1.2, -1.6), "offer_shards": (2.4, 0), "offer_endless": (2.4, 2),
        },
        "labels": [(NAMES["sacrifice"], 0, 0)],
    },
    "island_cold_athanor": {
        # a dead chimney
        "subtitle": "the cold athanor island",
        "pos": {
            "cold_seal": (0, 7), "cold_stems": (0, 5), "cold_tools": (-2.2, 3.4), "cold_barrel": (1.6, 3.6),
            "cold_soil": (1.6, 1.8), "cold_green": (1.6, 0), "cold_sieve": (0.6, -1.8), "cold_stores": (-1.2, -3.4),
        },
        "labels": [],
    },
    "island_broken_ring": {
        # nine shards around a candle
        "subtitle": "the broken ring island",
        "pos": {"ring_seal": (0.0, 4.5), "ring_one": (-2.9, 3.4), "ring_two": (-4.4, 0.8), "ring_three": (-3.9, -2.2), "ring_four": (-1.5, -4.2), "ring_five": (1.5, -4.2), "ring_six": (3.9, -2.3), "ring_seven": (4.4, 0.8), "ring_eight": (2.9, 3.4), "ring_whole": (0, 0)},
        "labels": [],
    },
    "verdict": {
        # two doors
        "subtitle": "the endings",
        "pos": {
            "end_returned": (-4.8, 0), "returned_terms": (-4.8, -1.8), "returned_flame": (-4.8, -3.6),
            "end_replaced": (4.8, 0), "replaced_seats": (4.8, -1.8), "replaced_thrones": (4.8, -3.6),
        },
        "labels": [("Returned", -4.8, 1.4), ("Replaced", 4.8, 1.4)],
    },
    "transmutation": {
        # a transmutation circle with a locked door above it
        "subtitle": "emc",
        "pos": {
            "phil_stone": (0, 5), "trans_table": (-2.6, 3.4), "condenser": (-3.2, 0.8), "relay": (-5.2, -0.4),
            "klein": (0, 0), "dark_matter": (2.8, 2.6),
            "endless_open": (0, -3.2), "collector": (-2.2, -4.6), "collector_two": (-2.2, -6.4),
            "collector_three": (-2.2, -8.2), "tome": (2.4, -4.8),
        },
        "labels": [("Endless", 3.6, -3.2)],
    },
    "worldgates": {
        # a spiral that winds down to the citadel
        "subtitle": "dungeons",
        "pos": {
            "intro_gates": (-6.2, -4.8), "gate_begin": (-7.6, -2.6), "gate_hut": (-7.4, 0.4), "gate_pyre": (-6.0, 3.0), "gate_fort": (-3.2, 4.8),
            "gate_den": (0, 5.4), "gate_king": (3.2, 4.8), "gate_factory": (5.4, 2.8), "gate_prison": (5.6, 0),
            "gate_acropolis": (3.6, -2.2), "gate_tyros": (0, 0.6), "gate_mithril": (-9.4, 1.4),
        },
        "labels": [("The Citadel", 0, -1.4)],
    },
    "theurgy": {
        # the three principles rise into one
        "subtitle": "theurgy",
        "pos": {
            "th_book": (0, 6), "th_brazier": (0, 4), "th_flux": (2.2, 5.2),
            "th_solvent": (-3.6, 3), "th_sulfur": (-3.6, 1), "th_salt": (0, 1), "th_mercury": (3.6, 1),
            "th_logistics": (5.6, 2.6), "th_incubator": (0, -1.6), "th_reform": (0, -4),
            "th_ferment": (-2.4, -5.4), "th_digest": (2.4, -5.4),
        },
        "labels": [],
    },
    "magnum_opus": {
        # the red stone at the centre of an alchemical circle, two doors above it
        "subtitle": "the last work",
        "pos": {
            "opus_begin": (0, 8.6), "opus_table": (0, 0), "opus_salt": (-1.9, -2.3), "opus_worldheart": (1.9, -2.3),
            "opus_ready": (0, -7.4), "opus_awakened": (-1.5, 4.8), "opus_crystaltine": (-4, 2.9), "opus_supremium": (-5, 0),
            "opus_insanium": (-4, -2.9), "opus_ultimate_block": (-1.5, -4.8), "opus_ender_star": (1.5, -4.8),
            "opus_chaotic": (4, -2.9), "opus_nitro": (5, -0), "opus_antimatter": (4, 2.9), "opus_cube": (1.5, 4.8),
            "chaos_link": (-1.6, 0.9), "ultimate": (1.6, 0.9), "letter_envoy": (0, -9.6), "creative": (0, -12),
            "choose_pardon": (-3.6, -14), "choose_replace": (3.6, -14),
        },
        "labels": [],
    },
}

# A chapter's side cluster sits in one corner: (element, side, end). side -1 = left, 1 = right; end -1 = top, 1 = bottom.
CLUSTERS = {
    "island_life": ("Earth", -1, -1),
    "ores_from_dust": ("Dust", 1, 1),
    "mystical_breeding": ("Seed", 1, 1),
    "create": ("Air", -1, -1),
    "resource_animals": ("Life", 1, 1),
    "immersive_engineering": ("Fire", -1, 1),
    "mekanism": ("Water", -1, 1),
    "storage": ("Aether", 1, -1),
    "gear": ("Wind", 1, 1),
    "atelier": ("Stone", -1, 1),
    "beyond_the_wither": ("Blood", -1, -1),
    "new_worlds": ("the Void", 1, -1),
    "magnum_opus": ("Gold", 1, 1),
}
