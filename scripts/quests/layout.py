"""Hand placement and art for each quest chapter.

POS: quest key -> (x, y) in quest-book units (one quest icon is about 1 unit; y grows downwards).
LABELS: (text, x, y) section labels drawn as pixel-art images.
Quests missing from POS fall back to the automatic column layout.
"""

# What the kinds of turn-in are called (text.py, gen-quests.py and prestige_shop.json use them in sentences too).
NAMES = {"keyed": "Dispensation", "open": "Offering", "sacrifice": "Tithes"}

CHAPTERS = {
    "comforts": {
        "subtitle": "save your wrists",
        "pos": {
            "com_start": (0, 0),
            "com_recipes": (-5, 2.4), "com_sort": (-3.4, 2.4), "com_grid": (-1.8, 2.4),
            "com_home": (-5, 4), "com_twerk": (-3.4, 4), "com_map": (-1.8, 4),
            "com_shears": (1.8, 2.4), "com_backpack": (3.6, 2.4), "com_upgrades": (5.4, 2.4), "com_ultimine": (1.8, 4),
            "com_compressed_sieve": (-3, 6.8), "com_wand": (-1, 6.8), "com_elevator": (1, 6.8), "com_terminal": (3.2, 6.8), "com_tiered": (5.4, 6.8), "com_controller": (7.2, 6.8),
        },
        "labels": [("From the start", -3.4, 1.2), ("Early on", 3.6, 1.2), ("After iron", 0, 5.6)],
    },
    "engines": {
        "subtitle": "machines that click for you",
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
            "intro_terms": (-3.6, -3.4), "intro_share": (-6.4, -3.4),
            "intro_points": (0, -3.4), "intro_sources": (-1.2, -1.6), "intro_names": (1.2, -1.6),
            "intro_prestige": (4.2, 0), "intro_lost": (6.4, -1.2), "intro_kept": (6.4, 1.2),
            "intro_spend": (0, 3.4), "intro_keys": (1.4, 5.2), "intro_islands": (-1.4, 5.2),
            "intro_again": (-4.2, 0), "intro_coins": (-6.4, 1.2), "intro_ending": (-6.4, -1.2),
        },
        "labels": [("1. Earn", 2.4, -3.8), ("2. Prestige", 4.6, -2.4), ("3. Spend", 2.4, 3.4), ("4. Again", -4.2, 1.8)],
    },
    "island_life": {
        # a broken Roman arch over the island choices
        "subtitle": "don't drop the sapling",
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
        "subtitle": "there's ore in that",
        "pos": {
            "flint_mesh": (0, 0), "iron": (-2, 1.6), "copper": (0, 2), "gold": (2, 1.6),
            "stone_hammer": (-4, 3), "iron_mesh": (-2, 4), "redstone": (-4.6, 5.8), "diamond": (-2.9, 6.6),
            "prosperity": (-1.1, 6.6), "compressed": (0.6, 5.8), "mech_sieve": (-4.6, 7.8),
        },
        "labels": [],
    },
    "mystical_breeding": {
        # a tree, grown from the root up
        "subtitle": "no free seeds",
        "pos": {
            "inferium_essence": (0, 8), "inferium_seeds": (-1.4, 6.4), "crop_sticks": (1.4, 6.4), "analyzer": (2.4, 4.8),
            "first_cross": (0, 4.6), "farmland": (-2.6, 2.4), "tier1": (0, 2.8), "infusion_crystal": (0, 1),
            "prudentium": (-1.4, -0.4), "tier2": (0, -1.8), "iron_crop": (0, -3.6), "harvester": (-2.8, -4.4),
            "stats": (2.8, -4.4), "gold_crop": (0, -5.6), "diamond_crop": (0, -7.4),
        },
        "labels": [],
    },
    "create": {
        # two meshed gears
        "subtitle": "create: make it spin",
        "pos": {
            "water_wheel": (0, 0), "andesite_alloy": (0, 3.6), "goggles": (-3.1, 1.9), "millstone": (-3.6, -0.4),
            "fan": (-2.4, -2.6), "auto_sieve": (0, -3.6), "press": (2.4, -2.6), "mixer": (3.6, -0.4),
            "zinc": (3.2, 1.9), "precision": (5.2, 2.8), "crafter": (7, 1.6), "steam": (7, 4),
        },
        "labels": [],
    },
    "resource_animals": {
        # two nests, each filling from the bottom up
        "subtitle": "chickens and bees",
        "pos": {
            "chickens": (-3.6, 3), "catcher": (-5, 1.4), "chicken_breeder": (-4.6, -0.6), "iron_chicken": (-3, -1.8),
            "gold_chicken": (-1.6, -0.4), "diamond_chicken": (-1.4, 1.4),
            "bees": (3.6, 3), "bee_cage": (5, 1.4), "centrifuge": (2.4, 1.2), "bee_breeding": (3.8, -0.6),
            "redstone_bee": (2.4, -1.8), "diamond_bee": (1.2, -0.4),
        },
        "labels": [("Chickens", -3.4, 4.6), ("Bees", 3.4, 4.6)],
    },
    "immersive_engineering": {
        # the arches of an aqueduct
        "subtitle": "immersive engineering",
        "pos": {
            "manual": (0, 3.4), "hammer_ie": (0.8, 1.2), "coke_oven": (2.6, 0), "coke": (4.4, 1.2),
            "blast_furnace": (5.2, 3.4), "steel": (6, 1.2), "dynamo": (7.8, 0), "engineering": (7.6, 2.6),
            "wires": (9.6, 1.2), "cloche": (10.4, 3.4), "crusher": (11.4, 0), "metal_press": (12.4, 2),
            "arc_furnace": (13.4, 0),
        },
        "labels": [],
    },
    "mekanism": {
        # an alchemist's flask
        "subtitle": "mekanism: five for one",
        "pos": {
            "osmium": (0, -5.2), "casing": (0, -3.2), "enrichment": (-1.8, -1.4), "purification": (-3.2, 0.4),
            "injection": (-2.8, 2.6), "five_x": (-1, 3.8), "fission": (1.2, 3.8), "energy_cube": (1.8, -1.4),
            "gas_gen": (3.2, 0.4), "powah_orb": (2, -3.6), "powah_crystals": (3.9, -3.4), "powah_reactor": (5.4, -2.2),
        },
        "labels": [("Powah", 5.6, -4.4)],
    },
    "storage": {
        # the columns of a temple
        "subtitle": "storage and ae2",
        "pos": {
            "backpack": (0, 6), "drawers": (-2.6, 6), "pipez": (2.6, 6), "certus": (2.6, 4),
            "inscriber": (2.6, 2), "processors": (2.6, 0), "me_network": (0, -2), "autocraft": (-2.6, 0),
        },
        "labels": [],
    },
    "gear": {
        # a pair of wings
        "subtitle": "fly and fly further",
        "pos": {
            "jetpack": (-1, 0), "angel_ring": (-3, -1.2), "meka": (-5, -2.8), "building_gadget": (1, 0),
            "exchanger": (3, -1.2), "copy_paste": (5, -2.8), "wands": (2.4, 1.8),
        },
        "labels": [("Flight", -3.6, 1), ("Building", 4.4, 1)],
    },
    "beyond_the_wither": {
        # a dragon, tail to wings
        "subtitle": "nether to draconic",
        "pos": {
            "nether": (0, 6), "blaze": (1.6, 4.8), "wither_skulls": (1.6, 7.2), "wither": (3.2, 6),
            "star_crop": (4.2, 7.8), "end_eyes": (4.8, 4.6), "end": (6.2, 3.2), "dragon": (6.2, 1),
            "draconium": (8, 3.6), "fusion": (9.8, 3), "draconium_core": (11, 1.4), "wyvern_core": (11, -0.6),
            "wyvern_chest": (9.2, -2.6), "energy_core": (12.8, -2.6), "awakened": (13, 0), "draconic_core": (14.8, 1.2),
            "draconic_chest": (14.8, 3.2), "chaos": (16.4, 0), "reactor": (16.4, -2.4),
        },
        "labels": [],
    },
    "atelier": {
        # a column with its capital and base
        "subtitle": "build something worth seeing",
        "pos": {
            "chisel": (0, 6), "stone_wand": (0, 4), "iron_wand": (0, 2), "diamond_wand": (-2, 0),
            "infinity_wand": (-3.6, -1.8), "quarry_builder": (2, 0), "shape_card": (3.6, -1.8),
        },
        "labels": [],
    },
    "new_worlds": {
        # a ring gate
        "subtitle": "rftools dimensions",
        "pos": {
            "shards": (0, 4.6), "machine_frame": (-2.8, 3.6), "researcher": (-4.4, 1.4), "dimlets": (-4.4, -1.4),
            "builder": (-2.8, -3.6), "power": (0, -4.6), "first_dim": (2.8, -3.6), "ec_tables": (2.8, 3.6),
            "ec_components": (4.4, 1.4), "chaos_link": (4.4, -1.4), "ultimate": (0, 1.2), "creative": (0, -1.2),
        },
        "labels": [],
    },
    "sacrifice": {
        # an altar with a long flight of steps
        "subtitle": "what will you give",
        "pos": {
            "altar": (0, 3), "offer_stone": (-2.4, 1.8), "offer_steel": (-2.4, 0), "offer_circuits": (-1.2, -1.6),
            "offer_draconium": (1.2, -1.6), "offer_shards": (2.4, 0), "offer_endless": (2.4, 2),
        },
        "labels": [(NAMES["sacrifice"], 0, 0)],
    },
    "island_cold_athanor": {
        # a dead chimney
        "subtitle": "nothing grows here yet",
        "pos": {
            "cold_seal": (0, 7), "cold_stems": (0, 5), "cold_tools": (-2.2, 3.4), "cold_barrel": (1.6, 3.6),
            "cold_soil": (1.6, 1.8), "cold_green": (1.6, 0), "cold_sieve": (0.6, -1.8), "cold_stores": (-1.2, -3.4),
        },
        "labels": [],
    },
    "island_broken_ring": {
        # nine shards around a candle
        "subtitle": "bridge them in any order",
        "pos": {"ring_seal": (0.0, 4.5), "ring_one": (-2.9, 3.4), "ring_two": (-4.4, 0.8), "ring_three": (-3.9, -2.2), "ring_four": (-1.5, -4.2), "ring_five": (1.5, -4.2), "ring_six": (3.9, -2.3), "ring_seven": (4.4, 0.8), "ring_eight": (2.9, 3.4), "ring_whole": (0, 0)},
        "labels": [],
    },
    "verdict": {
        # a correspondence climbing to two doors
        "subtitle": "read them in order",
        "pos": {"letter_first": (-2.0, 6.0), "letter_reply": (2.0, 4.5), "letter_second": (-2.0, 3.0), "letter_charges": (2.0, 1.5), "letter_archive": (-2.0, 0.0), "letter_founder": (2.0, -1.5), "letter_third": (-2.0, -3.0), "letter_envoy": (2.0, -4.5), "end_returned": (-4.8, -7), "returned_terms": (-4.8, -8.8), "returned_flame": (-4.8, -10.6), "end_replaced": (4.8, -7), "replaced_seats": (4.8, -8.8), "replaced_thrones": (4.8, -10.6)},
        "labels": [("Returned", -4.8, -5.6), ("Replaced", 4.8, -5.6)],
    },
    "transmutation": {
        # a transmutation circle with a locked door above it
        "subtitle": "nothing is lost",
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
        "subtitle": "nine doors and a bell",
        "pos": {
            "gate_begin": (-7.6, -2.6), "gate_hut": (-7.4, 0.4), "gate_pyre": (-6.0, 3.0), "gate_fort": (-3.2, 4.8),
            "gate_den": (0, 5.4), "gate_king": (3.2, 4.8), "gate_factory": (5.4, 2.8), "gate_prison": (5.6, 0),
            "gate_acropolis": (3.6, -2.2), "gate_tyros": (0, 0.6), "gate_mithril": (-9.4, 1.4),
        },
        "labels": [("The Citadel", 0, -1.4)],
    },
    "theurgy": {
        # the three principles rise into one
        "subtitle": "salt and sulfur and mercury",
        "pos": {
            "th_book": (0, 6), "th_brazier": (0, 4), "th_flux": (2.2, 5.2),
            "th_solvent": (-3.6, 3), "th_sulfur": (-3.6, 1), "th_salt": (0, 1), "th_mercury": (3.6, 1),
            "th_logistics": (5.6, 2.6), "th_incubator": (0, -1.6), "th_reform": (0, -4),
            "th_ferment": (-2.4, -5.4), "th_digest": (2.4, -5.4),
        },
        "labels": [],
    },
    "magnum_opus": {
        # the red stone at the centre of an alchemical circle
        "subtitle": "the last recipe",
        "pos": {
            "opus_begin": (0, 8),
            "opus_table": (0, 0),
            "opus_salt": (-1.9, -2.3), "opus_worldheart": (1.9, -2.3),
            "opus_ready": (0, -8),
            "opus_awakened": (-1.5, 4.8),
            "opus_crystaltine": (-4.0, 2.9),
            "opus_supremium": (-5.0, 0.0),
            "opus_insanium": (-4.0, -2.9),
            "opus_ultimate_block": (-1.5, -4.8),
            "opus_ender_star": (1.5, -4.8),
            "opus_chaotic": (4.0, -2.9),
            "opus_nitro": (5.0, -0.0),
            "opus_antimatter": (4.0, 2.9),
            "opus_cube": (1.5, 4.8),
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
