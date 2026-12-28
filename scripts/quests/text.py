"""Quest descriptions for the tech pack, keyed by quest key.

Every quest needs one (gen-quests.py fails otherwise). The story path's own text, parts II to IX, is in story.py.
Style (Aleksey, 2026-12-15): a funny quip plus a HINT. Don't spell out the steps or recipes;
EMI has those. For big multiblocks or systems, point at the mod's own guide (Engineer's Manual,
Create's Ponder, AE2 Guide, Powah manual, Draconic Information Tablet, RFTools Technology Guide,
AgriCraft Journal).
Use \\n for a line break and \\n\\n for a new paragraph.
"""

DESC = {
    # ------------------------------------------------------------ I. Exile
    "welcome": "One tree. A bit of dirt. Population: you. Good luck.\n\n"
               "Whatever you do, don't lose that tree without saplings to replace it.\n\n"
               "Grab your bread, then the book already knows which island you picked.\n\n"
               "Quests pay in Quintessence. Spend it at the Transmutation Lab in the hub (/hub, then ask the Quartermaster). "
               "Big milestones open new sets of recipes there.",
    "crook": "Your fist is not a gardening tool.\n\n"
             "Leaves are hiding more saplings than they let on, and maybe something that wriggles.",
    "barrel": "A barrel full of garbage. The humble start of every empire.\n\n"
              "Anything that used to be alive goes in. Wait. Dirt comes out. Nature is gross and wonderful.",
    "dirt": "Every one of these used to be a leaf. Think about that while you stand on it.\n\n"
            "Make more room. Falling off the island is not a strategy.",
    "silkworm": "You found a worm in a tree. You're a farmer now.\n\n"
                "It looks hungry, and you have a lot of leaves.",
    "string": "Silk, from worms, from leaves, from one tree. Very sustainable.\n\n"
              "Wait for the worms to do their thing, then bring the crook.",
    "cobble": "Rocks. The most exciting thing you'll own for the next hour.\n\n"
              "There's no stone on this island. There are little stones hiding in the dirt, though. Four small rocks make one big rock.",
    "water_crucible": "Leaf Soup. Zero stars. Would not drink.\n\n"
                      "Leaves are mostly water if you squint. Give them a pot and some time. Pond people can skip this one.",
    "hammer": "Smash things until they're smaller things. Very therapeutic.\n\n"
              "Rock, gravel, sand, dust. Every hit makes it a little smaller.",
    "gravel": "A lot of very small rocks. Your mother would be proud.\n\n"
              "Keep smashing. You'll be sifting all of it.",
    "sieve": "Say hi to your new best friend.\n\n"
             "There's stuff in the dirt. Seeds, rocks, and a lot more once you get a better mesh. Lots of clicking ahead.",
    "porcelain": "Fancy clay for fancy pots.\n\n"
                 "Dust plus water makes clay if you let it sit in a barrel. Then add a little bone to it.",
    "lava_crucible": "A pot that turns rocks into lava. Totally safe.\n\n"
                     "Wood would catch fire, so you need something sturdier. It also wants a heat source underneath.",
    "cobblegen": "Infinite rocks. You're technically rich now.\n\n"
                 "You've got water and you've got lava. You know what to do. Click the checkmark when the rocks keep coming.",

    # ------------------------------------------------------------ II. Ore from Dust
    "copper": "Orange iron. Still useful, mostly.\n\n"
              "Same gravel, same mesh, different color.",
    "gold": "Shiny, soft, and mostly used for things that aren't swords.\n\n"
            "Gravel's not the only thing worth sifting.",
    "stone_hammer": "Wooden hammers break if you look at them wrong.\n\n"
                    "You have iron now. Your hammer should too.",
    "redstone": "The magic red dust that makes everything work.\n\n"
                "It's in the gravel. It's always in the gravel.",
    "diamond": "Your first diamond came out of a pile of gravel. Don't think about it too hard.\n\n"
               "Keep sifting. It'll show up.",
    "prosperity": "Crunchy magic rocks.\n\n"
                  "There's no ore for these out here. Your sieve's better meshes might know something. Save them, the farming chapter wants them.",
    "compressed": "One click, a whole stack. Your wrist says thanks.\n\n"
                  "It only eats compressed blocks. You know how to squish nine things into one.",
    "mech_sieve": "Let a machine do the clicking. You've earned it.\n\n"
                  "Runs on power, which you don't have yet. Worth knowing it exists.",

    # ------------------------------------------------------------ III. The Living Seed
    "inferium_essence": "Green goo that falls out of monsters. Lovely.\n\n"
                        "Monsters drop it now and then. Monsters like the dark. Make some dark.",
    "inferium_seeds": "The only seed in this pack you're allowed to craft. Treasure it.\n\n"
                      "Goo plus a normal seed. Every other seed has to be bred, no shortcuts.",
    "crop_sticks": "Plants on sticks. Basically a dating app for crops.\n\n"
                   "Two grown plants next to the right setup sometimes have a baby. Sometimes the baby is something brand new. "
                   "The Agricultural Journal explains how it all works.",
    "analyzer": "Nosy plant science.\n\n"
                "Seeds have stats. Good parents make better kids. 10 is the best a stat gets.",
    "first_cross": "The four elements. Very mystical. Very farm.\n\n"
                   "Inferium has to cross with some ordinary crops you've probably already got. "
                   "EMI knows every pair of parents. Look up the seed you want.",
    "farmland": "Fancy crops want fancy dirt.\n\n"
                "Normal farmland, but with essence. Higher tier crops sulk on lower tier dirt.",
    "tier1": "Stone, dirt and wood. You already have those. Now you have them as a crop. Progress!\n\n"
             "Earth plus one of the other elements. EMI has the rest.",
    "infusion_crystal": "A rock that upgrades goo into better goo.\n\n"
                        "Remember those prosperity shards? This is what they're for. A diamond helps too.",
    "prudentium": "Inferium, but greener and better.\n\n"
                  "Your new crystal and a pile of old goo. Then fancier dirt for the fancier crops.",
    "tier2": "Coal and Nature. Both are basically fancy wood.\n\n"
             "Wood crosses with two of its neighbors.",
    "iron_crop": "Iron grows on sticks now. Physics has left the chat.\n\n"
                 "Rocks plus something you burn. It wants even fancier dirt than Prudentium.",
    "stats": "The perfect plant. Ten out of ten. No notes.\n\n"
             "Breed the best with the best until one crop maxes Growth, Gain and Strength. Gain is the one that fills your chests.",
    "gold_crop": "Literally farming gold. Your accountant is confused.\n\n"
                 "Iron plus something that glows.",
    "diamond_crop": "Diamonds, farmed. Took a while, huh.\n\n"
                    "Gold plus the hardest block you can make with a bucket. It wants the best dirt you can make.",
    "harvester": "Right clicking crops is not a hobby. Stop.\n\n"
                 "Give it power and it'll do the harvesting for you.",

    # ------------------------------------------------------------ 4. Create
    "goggles": "Look smart. Also see numbers.\n\n"
               "If something's spinning too slowly or overloaded, these will tell you.",
    "fan": "A fan in a box. Somehow the most useful thing in this chapter.\n\n"
           "What it blows through changes what it does to items. Try water. Try lava. Try fire.",
    "millstone": "Grind it to powder. Grind everything to powder.\n\n"
                 "Give it a spin and feed it something crunchy.",
    "auto_sieve": "You've officially stopped doing manual labor.\n\n"
                  "Rocks in one end, ore out the other, you nowhere near it. Click the checkmark when it works on its own.",
    "precision": "Very precise. Very fiddly. Very worth it.\n\n"
                 "This one's built step by step on a belt. Look up Sequenced Assembly in Ponder.",
    "crafter": "A crafting table, but huge and slightly unhinged.\n\n"
               "Lots of crafters, one grid, one spinning shaft. Ponder has a scene for it.",
    "steam": "Steam power. Very Victorian.\n\n"
             "Your one blaze is busy with the brass. Its cousins live in the Nether, if you want more.",

    # ------------------------------------------------------------ 5. Chickens and Bees
    "chickens": "Some of these chickens lay iron. Don't ask how.\n\n"
                "Everyone has to start with a normal chicken. Here are two. Check EMI for how plain chickens become fancy ones. Click the checkmark once something useful is laying.",
    "chicken_breeder": "Chicken matchmaking. Romance is in the air. So are feathers.\n\n"
                       "Two parents, one new kind of chicken. They have stats too, just like your crops. Click the checkmark when you get a new one.",
    "bees": "Bees that make ore. Nature is weird out here.\n\n"
            "Here are a couple of ordinary bees to get you started. They need a proper home before they'll make anything interesting. Click the checkmark when you've got a comb.",
    "bee_breeding": "Bees, but make it genetics.\n\n"
                    "Some pairs make new species. Some bees sting. Dress for the occasion. Click the checkmark when you breed a new one.",

    # ------------------------------------------------------------ 6. Immersive Engineering
    "dynamo": "Turn spinning into electricity. Thanks, Create.\n\n"
              "Hook it up to something that spins.",
    "wires": "Wires everywhere. Very professional.\n\n"
             "Connectors go on the machines, wire goes between them. The manual covers which wire is which.",
    "engineering": "The building blocks of serious machines.\n\n"
                   "Most of the big multiblocks need both kinds. Make a pile. Your Create workshop is about to pay off.",
    "crusher": "Doubles your ore. Also crushes your spirit if you build it wrong.\n\n"
               "Manual, layout, hammer, power. Click the checkmark when it runs.",
    "metal_press": "Plates, rods, gears. Everything wants plates.\n\n"
                   "It needs a mold to know what to make. The manual has the build. Click the checkmark when it runs.",
    "arc_furnace": "The big one. Your power bill will notice.\n\n"
                   "Biggest build in the manual so far, and it eats electrodes. Click the checkmark when it makes something.",
    "cloche": "A tiny garden in a jar.\n\n"
              "Your best bred crops, power, water, forever.",

    # ------------------------------------------------------------ 7. Mekanism
    "purification": "Three ingots per ore. Smells like oxygen.\n\n"
                    "This one needs a gas. Water has some in it, if you can split it.",
    "injection": "Four ingots per ore. Things are getting chemical.\n\n"
                 "Another gas, a slightly nastier one. EMI shows where it comes from.",
    "energy_cube": "A box full of power.\n\n"
                   "Put it between the thing that makes power and the things that eat it.",
    "gas_gen": "Burn gas, make power. Smells awful.\n\n"
               "You've already got some burnable gas lying around from the ore chain.",
    "powah_orb": "A shiny orb that makes crystals. Very wizard.\n\n"
                 "Rods around it carry power in. The Powah manual explains the setup.",
    "powah_crystals": "Crystals made of power. Or power made of crystals. Nobody knows.\n\n"
                      "Your orb does the work. EMI shows what goes on it.",
    "powah_reactor": "A lot of power. A lot of uranium.\n\n"
                     "The Powah manual has the shape. Keep it cool.",
    "fission": "If you're feeling brave. Keep it cool. Seriously.\n\n"
               "A big build with a lot of ways to go wrong. Read up before you fuel it, and build it far away.",

    # ------------------------------------------------------------ 8. Storage
    "backpack": "Your inventory is already full, isn't it.\n\n"
                "Leather, string, and a place to put things.",
    "drawers": "A limited barrel holds a lot of one to four things and shows how many on its face.\n\n"
               "A controller lets you put everything in through one block.",
    "pipez": "Pipes. Item goes in, item comes out. Magic.\n\n"
             "One kind for items, one kind for power. Stop carrying things by hand.",
    "autocraft": "Teach it once, never craft it by hand again.\n\n"
                 "Patterns tell it how, crafting units give it room to think. The Guide has a whole section on this.",

    # ------------------------------------------------------------ Wings and Wands
    "jetpack": "Falling into the void gets old.\n\n"
               "It's made of parts. EMI has them. Charge it before you jump.",
    "angel_ring": "You can fly now. Do not abuse this.\n\n"
                  "It costs nothing to use. Wear it, jump, and jump again.",
    "building_gadget": "Walls, floors and pillars in one click. Your island just got a lot bigger.\n\n"
                       "It builds from blocks in your inventory and runs on power.",
    "exchanger": "Swap a whole wall of cobble for something pretty.\n\n"
                 "Pick the new block, point at the old wall.",
    "copy_paste": "Ctrl C, Ctrl V. For houses.\n\n"
                  "Copy something you built. Paste it somewhere else.",
    "wands": "Simpler than gadgets. Still magic.\n\n"
             "Click a wall, it gets longer. Click the checkmark when you have one.",
    "meka": "Armour that runs on power. Classy.\n\n"
            "The suit is just the start. Some of its upgrades let you leave the ground.\n\n"
            "Wear all four pieces and keep them charged, and it takes most of the sting out of the Chaos Guardian too.",

    # ------------------------------------------------------------ VIII. The Descent
    "blaze": "Fire guys. Bring snowballs.\n\n"
             "Fortresses have them. So does your farm, if you breed the right crop.",
    "star_crop": "Yes, you can farm nether stars. No, it isn't fair.\n\n"
                 "This seed is crafted, not bred, and it wants a star to get started.",
    "draconium_core": "Tiny core, big future.\n\n"
                      "The first of many cores. EMI has the recipe.",
    "wyvern_chest": "Flight on power, and a shield that actually works.\n\n"
                    "Fusion crafting again.",
    "energy_core": "A battery the size of a house.\n\n"
                   "It's a multiblock, and it's picky about the layout. Check the Information Tablet.",
    "awakened": "Draconium, but woke.\n\n"
                "Takes a lot of power and more dragon bits than you'd like.",
    "draconic_core": "The biggest little core yet.\n\n"
                     "You know the drill. Fusion crafting.",
    "draconic_chest": "The best chestpiece around. You look great.\n\n"
                      "More fusion. More power. Totally worth it.",
    "reactor": "Absurd power. It can also delete a good chunk of your base.\n\n"
               "Read the Information Tablet twice. Build it far away. Then read it again.",

    # ------------------------------------------------------------ IX. Rifts
    "machine_frame": "The base of every RFTools machine.\n\n"
                     "The Technology Guide covers everything in this chapter.",
    "power": "A world costs power every second, forever.\n\n"
             "Run out of power and the world goes with it. Plan ahead.",
    "ec_tables": "Bigger tables for bigger recipes.\n\n"
                 "It starts with a dark metal. EMI has the rest.",
    "ec_components": "Fancy ingots for fancy recipes.\n\n"
                     "Ender stuff and sparkly stuff. The big tables need both.",

    # ------------------------------------------------------------ The Atelier
    "chisel": "Same block, forty looks. Decisions, decisions.\n\nHold a block next to the chisel and see what else it could have been.",
    "stone_wand": "Placing blocks one at a time is for people with nothing to do.\n\nClick a wall and it grows.",
    "iron_wand": "The same trick, further.\n\nBetter material, more blocks per click.",
    "diamond_wand": "Diamonds, for decorating. The Concordance would be appalled.\n\nBigger again.",
    "infinity_wand": "It does not run out. Your blocks will.\n\nA nether star goes a long way.",
    "quarry_builder": "A machine that does your building while you complain about other things.\n\nThe RFTools Technology Guide explains it.",
    "shape_card": "Tell it what you want in a language it understands.\n\nThe card describes the shape. The builder does the rest.",

    # ------------------------------------------------------------ Magnum Opus
}

# What the Ninth Athanor tells you, shown above the hint on the quests that move the story along.
STORY = {
    "crook": "Your first tool as an exile. The Concordance kept the good ones.",
    "barrel": "Transmutation, the slow way: rubbish in, earth out. Every alchemist starts here.",
    "cobblegen": "Matter from nothing but patience and two liquids. The Athanor calls this a good first day.",
    "diamond": "The Concordance weighs its members in these. You are now worth slightly more than nothing.",
    "crop_sticks": "The faction's greenhouses fed it for a century. The knowledge came with you. The greenhouses didn't.",
    "first_cross": "Earth, water, air, fire. The colleges teach that they can't be grown. The colleges are wrong.",
    "iron_crop": "Metal that grows. This alone would have had you expelled, if you weren't already.",
    "precision": "Brass, gears and patience. The Concordance signs its instruments. Don't bother.",
    "chicken_breeder": "The quartermaster insists this is research.",
    "arc_furnace": "A furnace that runs on lightning. The Founder would have liked it. The Triumvirate will not say so.",
    "powah_orb": "Light you can pour into matter. Handle it like you mean it.",
    "drawers": "The faction archive lost its catalogue in the move. Start a new one.",
    "autocraft": "The Lattice makes what you ask for. Be careful how you ask.",
    "angel_ring": "Flight was a privilege of rank. You've been stripped of rank. Take it anyway.",
    "meka": "Armour fit for a member of the Triumvirate. Don't let them see you in it.",
    "stone_wand": "The Athanor's masons worked with wands. Mostly to point at apprentices.",
    "quarry_builder": "A hall that raises itself. The faction has waited a long time for walls.",
    "awakened": "The metal is awake. Try not to think about what that means.",
    "draconic_core": "The Triumvirate has asked about this twice. That has never happened before.",
    "machine_frame": "A frame for machines that make places. The Athanor kept the drawings hidden in a cookbook.",
    "ec_tables": "The faction's oldest tables had three rows. The new ones have more. Much more.",
    "welcome": "The Concordance has spoken: the Ninth Athanor is exiled, all of it, and you with it. "
               "The Triumvirate expects you to be useful anyway. Start with not dying.",
    "sieve": "Everything is matter, the Athanor teaches, and matter has worth. Begin by sorting it.",
    "inferium_essence": "Essence: matter that hasn't decided what it is yet. The old colleges forbade farming it. You are no longer in the old colleges.",
    "auto_sieve": "The Triumvirate noticed your machines. They did not say anything nice. That counts.",
    "chickens": "Even exiles need eggs.",
    "bees": "The faction's banners carry a bee. Nobody remembers why. Keep some anyway.",
    "backpack": "Exiles travel light. Then they collect everything.",
    "jetpack": "An island is only a prison if you have to walk.",
    "chisel": "A faction without a hall is just a crowd. Build something the Concordance would envy.",
}

# second lines
DESC.update({
    'key_immersive_engineering': 'The Triumvirate sells this Dispensation, and keeps it under seal until you buy it. Its key is sold in the hub, only in the moment after a prestige.',
    'key_mekanism': 'The Triumvirate sells this Dispensation, and keeps it under seal until you buy it. Its key is sold in the hub, only in the moment after a prestige.',
    'key_storage': 'The Triumvirate sells this Dispensation, and keeps it under seal until you buy it. Its key is sold in the hub, only in the moment after a prestige.',
    'key_gear': 'The Triumvirate sells this Dispensation, and keeps it under seal until you buy it. Its key is sold in the hub, only in the moment after a prestige.',
    'key_atelier': 'The Triumvirate sells this Dispensation, and keeps it under seal until you buy it. Its key is sold in the hub, only in the moment after a prestige.',
    'key_beyond_the_wither': 'The Triumvirate sells this Dispensation, and keeps it under seal until you buy it. Its key is sold in the hub, only in the moment after a prestige.',
    'key_new_worlds': 'The Triumvirate sells this Dispensation, and keeps it under seal until you buy it. Its key is sold in the hub, only in the moment after a prestige.',
    'key_magnum_opus': 'The Triumvirate sells this Dispensation, and keeps it under seal until you buy it. Its key is sold in the hub, only in the moment after a prestige.',
    'stock_cobble': 'You have a cobble generator. Use it, and hand over 256.',
    'stock_gravel': 'Hammered cobble. Keep a heap of it for the sieve.',
    'stock_logs': 'Wood runs out faster than you think. Plant more than one tree.',
    'bulk_iron': 'A full stack of iron. Automate the sieve before your arm gives up.',
    'bulk_copper': 'A stack of copper. Create will eat all of it.',
    'bulk_redstone': 'Two stacks of redstone. Every machine later on wants some.',
    'tithe_inferium': 'Four stacks of inferium. A bigger farm is the only honest answer.',
    'tithe_prudentium': 'A stack of prudentium. Craft it up or grow it.',
    'tithe_iron': 'Iron that grew on a stick. Breed the iron crop first.',
    'shop_alloy': 'Alloy in quantity. A mixer makes this painless.',
    'shop_cogs': 'A stack of cogwheels. Some of them will even be used.',
    'shop_brass': 'Brass needs zinc, copper and heat.',
    'shop_precision': 'Eight precision mechanisms. Build the line once and let it run.',
    'levy_coke': 'Coke for the levy. Build a second coke oven.',
    'levy_steel': 'The arc furnace earns its keep here.',
    'levy_blocks': "Engineering blocks by the crate, for machines you haven't planned yet.",
    'vat_osmium': 'Osmium for the vaults.',
    'vat_casings': 'Casings, stacked in rows.',
    'vat_circuits': 'Basic control circuits. An infuser line helps.',
    'vat_alloy': 'Infused alloy, for whoever builds next.',
    'archive_certus': "Grow the crystals, don't mine them.",
    'archive_fluix': 'Fluix in bulk.',
    'archive_logic': 'All three processors. Automate the inscribers.',
    'outfit_coils': 'Spares for sixteen jetpacks, in case the whole faction wants one.',
    'outfit_helmet': 'The MekaSuit helmet.',
    'outfit_legs': 'The rest of the suit: pants and boots.',
    'hall_stone': 'Smooth stone for the floors.',
    'hall_brick': 'Brick blocks for the walls.',
    'hall_glass': 'Glass for the windows.',
    'hall_light': 'Sea lanterns. Prismarine has to come from somewhere.',
    'war_blaze': 'Fire, stored for later.',
    'war_stars': 'Eight nether stars. Farm the crop or farm the Wither.',
    'war_draconium': 'Draconium ingots for the hoard.',
    'war_cores': 'Draconium cores for the war.',
    'rift_shards': 'Dimensional shards by the crate.',
    'rift_frames': 'Sixteen machine frames.',
    'rift_dimlets': 'Blank dimlets, waiting for worlds.',
    'rift_crystaltine': 'A stack of crystaltine ingots.',
    'echo_supremium': 'Thirty two supremium blocks.',
    'echo_awakened': 'Thirty two awakened draconium blocks.',
    'echo_antimatter': 'Sixteen antimatter pellets.',
    'echo_cubes': 'Eight ultimate energy cubes.',
})

# Living Stock
DESC.update({
    'chickens': 'Resource chickens live in roosts and lay what they are. Build a roost: a ring of planks around a hay bale. Here are two ordinary birds to begin with.',
    'catcher': 'An egg, a stick and a feather make a catcher. Use it on a chicken to carry it as an item, then put it in a roost.',
    'chicken_breeder': 'Two chickens and some seeds go in the breeder. Which two decides what hatches. Roosters refuse to take part.',
    'iron_chicken': 'Flint and White make Iron. Flint chickens spawn in the wild, and so do White ones. Hand one over to see it, you keep it.',
    'gold_chicken': 'Iron and Yellow. Yellow comes from an egg and yellow dye.',
    'diamond_chicken': 'Glass and Gold. Glass is Quartz and Redstone, so this one takes a family tree.',
    'bees': 'An advanced beehive is where the real work happens. Planks, comb and another hive, with shears in the middle of the bottom row.',
    'bee_cage': 'Plank, honey bottle, plank. Four cages. A caged bee travels quietly.',
    'centrifuge': 'Comb is only potential. The centrifuge turns it into wax and whatever the bee was made of.',
    'bee_breeding': 'A Crystalline bee and an Ashy Mining bee make an Iron bee. Crystalline bees come from nether quartz nests, the mining bee from dirt and gravel nests. Bring eight iron combs.',
    'redstone_bee': 'A Glowing bee and a Chocolate Mining bee. Eight combs.',
    'diamond_bee': 'Lapis is Redstone with Blue Banded. Diamond is Ender with Lapis. Eight combs.',
    'tally_eggs': "A stack of eggs, for the faction's breakfast.",
    'tally_feathers': 'A stack of feathers. Somebody still writes with a quill.',
    'tally_honey': 'Sixteen honey bottles.',
    'tally_treats': 'Sixteen honey treats. Honeycomb and a honey bottle make one.',
})
STORY.update({
    'chickens': 'When the sentence fell, the Ninth Athanor was given one night to leave. The apprentices saved two things from the courtyard: the hens and the hives.',
    'catcher': 'The old keeper of the yard did not make the crossing. Their notes did, mostly about how to pick up a hen.',
    'chicken_breeder': 'The Concordance banned the breeding of matter into living things. It was the eleventh charge against us, and the one the faction is proudest of.',
    'iron_chicken': 'An egg with metal in it. The Founder showed the first one to the Triumvirate, who asked whether it could be taxed.',
    'gold_chicken': 'The quartermaster insists this is research.',
    'diamond_chicken': "There is a page in the keeper's notes that says only: it worked, tell no one.",
    'bees': "The faction's banners carry a bee. The notes finally explain it: a hive takes what is scattered and returns it gathered. That is the whole art.",
    'bee_cage': 'The keeper carried a queen across the void in their sleeve. These are kinder.',
    'centrifuge': 'Separation is the first operation of the art. Everything else is putting it back together better.',
    'bee_breeding': 'Iron from a living thing, with no furnace and no fire. The Concordance called it theft from nature. Nature has not filed a complaint.',
    'redstone_bee': 'The hive remembers what you teach it.',
    'diamond_bee': 'The banner was never a joke.',
    'tally_eggs': 'Every exile eats. Keep the count.',
    'tally_feathers': "Someone is writing the faction's side of the story.",
    'tally_honey': 'The quartermaster insists this is also research.',
    'tally_treats': "The keeper's last note: be good to them.",
})

# Sacrifice and island chapters
DESC.update({
    'altar': 'Everything taken from here on is kept. The Sacrifice pays prestige points for goods handed over. Automate first.',
    'offer_stone': 'Cobblestone. A cobble generator and patience.',
    'offer_steel': 'Steel ingots.',
    'offer_circuits': 'Basic control circuits.',
    'offer_draconium': 'Draconium ingots.',
    'offer_shards': 'Dimensional shards.',
    'offer_endless': 'One point each time, as often as you like. It does not count toward the ending.',
    'isle_classic': 'A small gift for the usual start.',
    'isle_pond': 'A small gift for the pond.',
    'isle_old_school': 'A small gift for the old shape.',
    'isle_lone_tree': 'A small gift, and two turn-ins that only this island can finish.',
    'isle_sapling': 'A small gift, and two turn-ins that only this island can finish.',
    'lone_timber': 'Logs from your one tree.',
    'lone_apples': 'Apples from your one tree.',
    'sapling_earth': 'Dirt. Compost helps.',
    'sapling_green': 'Saplings of any tree.',
    'cold_seal': 'Buy the island in the prestige shop and start a run on it to open this. It stays open in every later run.',
    'cold_stems': 'Crimson stems are your only wood.',
    'cold_tools': 'Blackstone makes stone tools and a furnace at once.',
    'cold_barrel': 'A crimson or warped barrel. Nether wart and weeping vines rot in it.',
    'cold_soil': 'Ten wart or vines make one dirt.',
    'cold_green': 'Plant a sapling from the hearth chest, then keep it alive. Rain or leaves give water.',
    'cold_sieve': 'Silkworms from leaves, string, then a crimson or warped sieve.',
    'cold_stores': 'Netherrack and nether wart.',
    'ring_seal': 'Buy the island in the prestige shop and start a run on it to open this. It stays open in every later run.',
    'ring_one': 'Bridge one way round for water, clay and sugar cane.',
    'ring_two': 'A bee nest, moss and flowers.',
    'ring_three': 'Crops.',
    'ring_eight': 'Bridge the other way for stone, gravel and coal.',
    'ring_seven': 'Sand and cactus.',
    'ring_six': 'Lava.',
    'ring_five': 'Soul sand, nether wart and crimson.',
    'ring_four': 'Either way round reaches the last shard and its chest.',
    'ring_whole': 'Both ways round must be finished.',
})
STORY.update({
    'altar': 'The Triumvirate does not accept thanks. It accepts matter.',
    'offer_stone': 'Begin with what costs nothing. They will notice anyway.',
    'offer_steel': 'Steel is the first thing they respect.',
    'offer_circuits': 'A measure of thought, poured into the fire.',
    'offer_draconium': 'The End paid for it. So will you.',
    'offer_shards': 'Proof that the faction can reach worlds the Concordance cannot.',
    'offer_endless': 'There is always more to give. That is the trap.',
    'isle_lone_tree': 'One tree. They want to see what you make of it.',
    'isle_sapling': 'Hard start. Better story.',
    'cold_stems': 'Somebody tended this furnace once, and left in a hurry.',
    'cold_soil': 'The first handful of soil in a long while.',
    'cold_stores': 'The fire is lit. Put something by for whoever comes next.',
    'ring_one': 'Nine shards, nine candles. Someone meant them to be joined.',
    'ring_whole': 'The ring is whole. The ninth flame belongs to the Ninth Athanor.',
})

# The Two Letters
DESC.update({
    'end_returned': 'Opens once your team accepts the pardon.',
    'returned_terms': "The pardon, read out. Tick it when you're ready.",
    'returned_flame': 'The end of the returned road. There is another, in a later run.',
    'end_replaced': 'Opens once your team ends the Concordance.',
    'replaced_seats': "The offer, and the answer. Tick it when you're ready.",
    'replaced_thrones': 'The end of the replaced road.',
})
STORY.update({
    'returned_terms': 'A pardon, a laboratory with tall windows, and a list of questions never to ask. The Triumvirate signs. The oldest of them reads the list twice and puts it in a pocket instead of a drawer.',
    'returned_flame': "The Athanor goes dark, except for one flame in a jar on the quartermaster's shelf. It is against the rules. Nobody reports it.",
    'replaced_seats': 'Meridian offers three seats in the Concordance, then six, then all of them. The Triumvirate declines without looking at each other. The last lamp in the great hall is already flickering.',
    'replaced_thrones': 'Where Meridian was, there is a quiet place with no stars in it. In the hub of the exiles there are four thrones now. The fourth is yours, and it is warm.',
})

# Transmutation
DESC.update({
    'phil_stone': 'Andesite alloy around the usual stone. It turns blocks into other blocks in the world, and it is the heart of the table.',
    'trans_table': 'Burn items into the table to earn EMC, then buy back anything you have burned before. A prestige empties both.',
    'condenser': 'Feed it EMC or items and it copies the item in its top slot.',
    'relay': 'Moves EMC from stored fuel into your stars and condensers.',
    'klein': 'A Klein Star carries EMC in your pocket.',
    'dark_matter': 'Needs AE2 engineering processors and a draconium core. It opens the matter tools and armour.',
    'endless_open': 'Opens after the finale, once your team has chosen. The envoy leaves each of you an Athanor Sigil, which unlocks what makes something from nothing.',
    'collector': 'Energy Collectors make EMC from light. Use the sigil in the recipe, you keep it.',
    'collector_two': 'The second collector.',
    'collector_three': 'The third collector.',
    'tome': 'The Tome of Knowledge teaches the table every item at once.',
})
STORY.update({
    'phil_stone': 'The art the Concordance teaches in year one, and forbade us on the way out.',
    'trans_table': 'Everything has a measure. The table remembers yours until the fire is reset.',
    'condenser': 'Gather the measure and pour it into one shape.',
    'klein': 'The keeper wore one on a cord and never said why.',
    'dark_matter': 'Matter with the light taken out. The Triumvirate asks that you not leave it on the table.',
    'endless_open': 'There was one rule nobody broke. Until now.',
    'tome': 'Every name the Concordance ever filed, and yours.',
})

# Worldsalt (docs/LATE-GAME.md)
DESC.update({
})
STORY.update({
})
# Things a skyblock can only get in a way the mods' own guides don't say (checked against a recipe dump)
DESC["bee_breeding"] += "\n\nOne parent of the iron bee, the Crystalline Bee, only nests in the Nether."
DESC["redstone_bee"] += "\n\nOne parent, the Glowing Bee, only nests in the Nether."
DESC["diamond_bee"] += "\n\nOne parent, the Ender Bee, only nests in the End."
DESC["diamond_chicken"] += "\n\nThe family starts with a Quartz Chicken, which only spawns in the Nether."
DESC["angel_ring"] += ("\n\nIt takes an Elytra, and there are no End cities out here. Reach the End, then buy one in the hub's "
                       "Transmutation Lab, in the set called The End.")
DESC["meka"] += ("\n\nIt starts as Netherite, and there are no bastions out here. The Transmutation Lab's Nether set sells "
                 "the upgrade template. Copy it before you use it.")

# island lines in the first chapter
DESC.update({
    "isle_classic": "The comfy start. A whole lawn. A small gift to go with it.",
    "isle_pond": "A pond, some sand. A small gift to go with it.",
    "isle_old_school": "A chest with lava and ice. A small gift to go with it.",
    "isle_lone_tree": "One block of grass and a tree. A small gift, and two turn-ins only this island can finish.",
    "isle_sapling": "Two dirt and a stick with leaves on it. A small gift, and two turn-ins only this island can finish.",
})

# The Sacrifice
DESC["altar"] = "Everything handed over here is kept. A Tithe pays prestige points for goods. Automate first."

# The introduction chapter
DESC['intro_terms'] = 'The Triumvirate deals with you in one loop: earn prestige points, prestige, spend the points, then start a stronger run.\n\nRead clockwise from here. These pages only explain, so tick them and move on. Your work starts in I. Exile.'
DESC['intro_path'] = "The Great Work is the story path, nine parts long. It is the only thing you have to play or read. The text in white is the story: read it out loud to your team. The gray line says what to do.\n\nEach part ends in a letter, and the next part also waits for a Proof. Proofs are at the end of the goal chapters: Resources, Machines, Power, Storage and Gear. In those, pick the mod you like and skip the rest.\n\nEverything else in this book is optional."
DESC['intro_points'] = 'Points come only from quests. A quest that pays shows "Prestige points" and a number among its rewards.\n\nThe points are paid the moment the quest is done, into one pool your whole team shares.'
DESC['intro_sources'] = 'Milestones in the story and goal chapters, the last quest of many side clusters, the Tithes in The Sacrifice and the island chapters pay points.\n\nThe first one open to everyone is Stone in The Sacrifice, once you have a cobble generator. Proofs pay no points.'
DESC['intro_names'] = "Tithes: goods you hand over in The Sacrifice, second in this book. They are taken for good.\n\nOfferings: side quests in Exile, Resources and Machines, open to anyone. These are taken for good too, and only they ask for things that have EMC.\n\nDispensations: side quests you can only do after buying their key. They also take what you hand in.\n\nTithes and Dispensations ask for things with no EMC, mostly Bales: 8 of an item around one string. A few also want liquids, piped into a Task Screen."
DESC['intro_prestige'] = "A prestige ends your run. You need at least 1 point earned during this run.\n\nThe team's leader or an officer presses P. You all return to the hub, where the Triumvirate judges the run. More points earns a kinder verdict."
DESC['intro_lost'] = 'A prestige takes your inventory, ender chest, worn gear, XP, EMC, everything you learned for transmutation and all quest progress.\n\nYou also leave your island and start on a new one. Anything you built stays behind.'
DESC['intro_kept'] = 'You keep your unspent points, the chapter keys and islands you bought, your Quintessence and your lab recipes.'
DESC['intro_spend'] = "The Triumvirate's Offer opens right after a prestige. It is the only time keys and islands are for sale, and once it is closed it stays closed until the next prestige.\n\nWhatever you don't spend carries over."
DESC['intro_keys'] = "A key opens one Dispensation for every later run. Keys cost 2 to 8 points."
DESC['intro_islands'] = "The starting islands are free. Harder islands with their own quest chapters cost points. You only learn a chapter's name until you buy its island."
DESC['intro_again'] = 'Pick your next island at a gate in the hub. Quests are fresh, so their points can be earned again, and your keys are already open.'
DESC['intro_coins'] = 'Most quests pay Quintessence, the EMC of the hub. It is yours alone, and a prestige never takes it. Island EMC can\'t become Quintessence.\n\nThe Quartermaster runs the Transmutation Lab in the hub. Quests open sets of recipes there. Learn a set with Quintessence or prestige points, then make its items with Quintessence.\n\nYou keep what you learned. Some sets only work once your current run reaches their chapter, and your island\'s Transmutation Table refuses what the lab makes.'
DESC['intro_ending'] = 'When the Magnum Opus is done, your team chooses.\n\nOne door is a pardon, and it is open to everyone. The other shows only ???? until then. It asks for more than one run can give, so leave both doors open and prestige if you want it.\n\nEither ending opens endless mode.'
DESC['intro_share'] = "Playing with friends? You can share your EMC and learned items. Skip this if you play alone.\n\n1. One teammate types /teamper invite and the friend's name.\n2. The friend clicks Accept in chat. They use the team's EMC and learned items while they stay in it.\n3. /teamper members lists the team. /teamper leave leaves it.\n\nThis team is separate from your FTB team, so keep it inside one FTB team: a prestige empties the whole shared pool. Invitations are lost if the server restarts."

# The Worldgates
DESC.update({
    "gate_begin": "A portal that fits in your pocket. The Concordance would like a word.\n\n"
                  "Click the checkmark for your first Dungeon Worldgate. Set it down with two free blocks above it and walk into the light. "
                  "Break it to take it along.\n\n"
                  "You also get an Island Recall. Right-click it, survive three seconds, and you're home.\n\n"
                  "Your gear is at stake. Until you fight a guardian you can come and go through the gold gate. The first hit shuts the gates: "
                  "whoever dies or leaves stays out until the fight is over. If everyone inside dies, the dungeon is gone with all they dropped, "
                  "and the gate leads to a new one.",
    "gate_hut": "A nice little cottage. Something is boiling.\n\n"
                "The apothecarist doesn't mind visitors until you start a fight. Start a fight.\n\n"
                "There are no ores out here, so leave the pickaxe at home. What's worth having is in the chests. A gold gate where you land leads back.",
    "gate_pyre": "The tower burned down. Its owner is fine with that.\n\n"
                 "The ruin is the easy part. Look for the stairs, because the pyromancer is in the cellar.",
    "gate_fort": "They have a flag, a wall and very poor manners.\n\n"
                 "Pillagers and vindicators hold the yard. The archevoker is at the top of the tower, and will not come down for you.\n\n"
                 "He keeps calling vexes that fly through walls. Kill each batch fast.",
    "gate_den": "You know that feeling of something on your neck?\n\n"
                "The fort leads down into the ice. The spiders sleep in frosted eggs, and breaking one wakes it.\n\n"
                "The spider pounces and pins you, healing as it holds on. A raised shield stops the grab. If someone gets iced in, friends break them out with a weak hit.",
    "gate_king": "He's only resting.\n\n"
                 "You land in the far halls. Find the throne room, and touch the skeleton on the throne when you're ready. "
                 "Not before. He gets up again when you think it's over.\n\n"
                 "He has two forms: the second one flies and throws more skulls. Kill the small fry before you wake him.",
    "gate_factory": "Everyone left. The machines were not told.\n\n"
                    "Bring a nether star: the Harbinger stands asleep in the far hall until you right-click it with one. "
                    "Watch the floor for shock plates on the way.\n\n"
                    "The walls don't break in here, so keep the Island Recall at hand.\n\n"
                    "Under half health arrows stop working, so bring a good sword. Dodge his charge and his big homing laser. His shots wither you: bring golden apples.",
    "gate_prison": "A whole mountain, for one inmate.\n\n"
                   "His cell is at the bottom, behind the Door of Seal. The Aptrgangr, the big ones, carry strange keys that open it. "
                   "Touch the tombstone behind the door when you're ready.\n\n"
                   "Every hit he lands makes him stronger, up to five. His grab and his floor blast go straight through shields, and the grab can kill from full health: carry a Totem of Undying.\n\nFast hits beat heavy ones, Smite works, and arrows from far away don't.",
    "gate_acropolis": "Somebody dropped anchor from the sky.\n\n"
                      "You land halfway up. Ride the bubble columns and take the stairs. Scylla waits in the round hall near the top. "
                      "Mind the edges, because it's a long way down.\n\n"
                      "Her lightning goes through shields, and every water hit makes it hurt more. Move out when the floor crackles. Hit her from the side or back. Smite does nothing.\n\nProtection, Feather Falling and a Totem of Undying help.",
    "gate_tyros": "All those gates, and it ends with a bell.\n\n"
                  "The gate opens at the edge of the arena, high up in the citadel. Walk to the middle and ring the Cinderous Soulcaller. Tyros answers.\n\n"
                  "The bell breaks when it works. If he wins, make another from cinder essence, netherite scrap and mithril.\n\n"
                  "At half health he charges a giant fireball: hit him hard to stop it, or get behind a wall. Kill his knights early, hit from the side, and don't bother with fire.",
    "gate_mithril": "Lighter than steel, and harder to find than an honest alchemist.\n\n"
                    "Only the dungeons have it, as scrap: in some of the chests, and always on the last five bosses.",
})
STORY.update({
    "gate_begin": "The Athanor's scouts mapped nine ruins before the sentence, and folded a door to each into a brass dish. The Concordance never learned what the dishes were.",
    "gate_hut": "The first name on the scouts' map. The note beside it says only: do not drink anything.",
    "gate_pyre": "Two students left the colleges in one winter. One loved the cold. This is the other one.",
    "gate_fort": "The Concordance hires them when it would rather not be seen. The invoices are all here.",
    "gate_den": "The scouts drew this one very small, and very far from their camp.",
    "gate_king": "He asked the Founder for a way not to die. The Founder refused. Someone else said yes.",
    "gate_factory": "It made one thing, over and over, for a war that ended. The order was never cancelled.",
    "gate_prison": "The Concordance did not invent exile. It only made it cheaper.",
    "gate_acropolis": "The first alchemists built as high as they could, and the storm moved in. The Triumvirate still copies the columns.",
    "gate_tyros": "The First Flamebearer. Nine flames on the Athanor's seal, and the first was lit from his.",
    "gate_mithril": "The Concordance's crowns are made of it. So was the lock on your cell.",
})

# The Hermetic Art (Theurgy)
DESC.update({
    'th_book': "Theurgy takes matter apart into three principles and puts it back together. Sulfur is what a thing is, Salt is its body, Mercury is its energy.\n\nWhat it gets you: two Sulfur from one ore, so twice the ingots, and later the means to turn one material into another.\n\nThe guide is The Hermetica: a book and two sand in a crafting table. It shows every setup step by step.",
    'th_brazier': "The Pyromantic Brazier goes under a machine and heats it. Feed it coal or charcoal. Every apparatus here stands on one.",
    'th_solvent': "The Accumulator drips Sal Ammoniac from water into the Tank under it. Fill the Accumulator with water and wait. A Sal Ammoniac Crystal in the water speeds it up.",
    'th_sulfur': "Fill the Liquefaction Cauldron with a bucket of Sal Ammoniac, right click it with raw iron or iron ore, and light the brazier below. You get 2 Iron Sulfur.",
    'th_salt': "Put ores, raw metals or ingots in the Calcination Oven for Mineral Salt. The salt has to match the sulfur: metals and gems take Mineral Salt, plants take Plant Salt.",
    'th_mercury': "The Distiller turns almost anything into Mercury Shards: crops, stone, sand, food. Cheap things take several for one shard.",
    'th_incubator': "Put Sulfur, Salt and Mercury in their three vessels around the Incubator and heat it. Out comes the item. This is the whole loop: ore in, twice the ingots out.",
    'th_reform': "Reformation turns one Sulfur into another of the same kind and rank, such as lapis into quartz. A Mercury Catalyst makes Mercury Flux, the emitter drives the change, and three pedestals hold source, target and result.",
    'th_ferment': "The Fermentation Vat turns Sulfur into Niter, the idea of its kind. Reform Niter to cross from gems to metals.",
    'th_digest': "The Digestion Vat joins lesser Niter into greater, such as common metals into rare. This is how iron ends up as gold. Purified Gold is the catalyst.",
    'th_flux': "A Caloric Flux Emitter heats machines from a distance, so you can retire the coal.",
    'th_logistics': "Link Mercurial nodes with the wand to move items and liquids between machines. Put an extractor on one end and an inserter on the other.",
})
STORY.update({
    'th_book': "The Concordance lists this art as a hobby. The list of what it forbids says otherwise.",
    'th_brazier': "The first Athanor was a fire that never went out.",
    'th_solvent': "Water, waited on.",
    'th_sulfur': "Take the soul out of a thing and see what is left.",
    'th_salt': "Ash is honest. It is what stays.",
    'th_mercury': "It runs from whoever holds it too tightly.",
    'th_incubator': "Three made one. The elders would have wept, then taxed it.",
    'th_reform': "Nothing is only what it is.",
    'th_ferment': "Patience, and a little rot.",
    'th_digest': "Lead into gold was always a metaphor. Until you do it.",
    'th_flux': "No more coal under the fingernails.",
    'th_logistics': "Mercury was also the messenger.",
})
