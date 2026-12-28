"""The story path's text, parts II to IX. Part I (Exile) keeps its own text in text.py.

PATH: quest key -> (story, what to do). The story is written to be read out loud to the whole team: two or three short
paragraphs, no item lists, nobody named who hasn't been met. The second line, shown in gray, is the only instruction
anyone needs, so it says what is not obvious and where it differs from the mod's own guide.

The exile hit the whole faction. The charges, the offers and the verdict are about this one team (docs/VISION.md).
"""

PATH = {
    # ------------------------------------------------------------ II. First Metal
    "flint_mesh": (
        "The Concordance owns every mine there is. When it threw you out, it was sure that settled the matter: no mines, no metal, no more trouble from you.\n\n"
        "It forgot what mountains are made of. You have been standing in crushed mountain for days. All you need is a finer net.",
        "Any mesh from flint up. Sift gravel with it."),
    "iron": (
        "The first ingot comes out crooked and gray. Nobody in the great hall would put it on a shelf.\n\n"
        "Pass it around anyway. Everyone should hold it once. An hour ago this was gravel, and the people who judged you said it would stay gravel.",
        "Four ore pieces make a chunk. Chunks go in a furnace."),
    "iron_mesh": (
        "The Ninth Athanor was famous for its sieves. The weavers were taken in the first night of the arrests, and the pattern went with them.\n\n"
        "You remember enough of it. The new mesh sings a little when you shake it, and red dust and blue stone start turning up in the tray.",
        "An iron mesh or better. Better meshes find better things."),
    "letter_first": (
        "On the morning after the first iron, there is a white envelope on the grass. No footprints. No boat.\n\n"
        "'To the exiles on this island,' it says. 'You were misled by your Founder. Return what you took from Meridian, and the matter is closed. The Concordance is patient.'\n\n"
        "You look at each other. Nobody remembers taking anything. But somebody over there has started counting your ingots.",
        "Read it, then tick it."),

    # ------------------------------------------------------------ III. The Athanor
    "andesite_alloy": (
        "An athanor is a furnace that never goes out. Eight of them still burn in Meridian. The ninth was yours, and they put it out in front of you.\n\n"
        "A new one won't be built by hand. Before you can keep a fire that never sleeps, you need things that turn while you do.",
        "Andesite can be sifted. Hold W over almost any Create item to see how it works."),
    "water_wheel": (
        "Water falls, the wheel groans, and then it goes round. That's all. It goes round, and nobody is pushing it.\n\n"
        "One of you laughs. It is the first time since the sentence was read.",
        "Water turns the wheel. Shafts and cogwheels carry the turning."),
    "press": (
        "The Concordance stamps its seal on every sheet of metal it makes, so that no one forgets who made it.\n\n"
        "Your press comes down with a noise like a door closing. The sheet under it is blank. Leave it that way.",
        "It needs a depot or a basin two blocks below it."),
    "mixer": (
        "In the colleges, a first-year student stirs. Clockwise, for a year, until the master says stop. The master never says stop.\n\n"
        "You build something to stir for you. Somewhere, a master is furious without knowing why.",
        "It needs a basin two blocks below it. The blaze burner you get here is for the next step, so don't lose it."),
    "zinc": (
        "Brass is the metal of people who have time. Clocks, lenses, hinges that don't squeak. Exiles are not supposed to have any.\n\n"
        "When it pours, the whole island turns gold for a moment. You catch your own faces in it. You look less like prisoners than you did.",
        "Copper and zinc in a basin over a heated blaze burner."),
    "letter_reply": (
        "The quartermaster has drafted an answer to the white letter. It was never posted. Read it out properly.\n\n"
        "'We took some hens, some hives, and what was in our own heads. Which of these would you like back?'\n\n"
        "Under it, in the handwriting of the Triumvirate, the three who lead what is left of the Ninth: 'Do not send this. Do not give them ideas. Build faster.'",
        "Read it, then tick it."),

    # ------------------------------------------------------------ IV. The Foundry
    "manual": (
        "Wrapped in oilcloth, at the bottom of a crate nobody packed: an engineer's manual. Every margin is full of notes in a small, hurried hand.\n\n"
        "The last note says: 'If you are reading this, they got me and not the book. Good. Start with the ovens.'",
        "Every machine in this part is in the manual, with pictures."),
    "hammer_ie": (
        "Steel is what Meridian's walls are made of. The Concordance never sold it, never taught it, and never once explained why.\n\n"
        "You are about to find out how it's done. First you need something to hit it with.",
        "Build a machine the way the manual shows, then hit it with the hammer to finish it."),
    "coke_oven": (
        "The foundries of the Ninth went cold on the day of the sentence. People say you could hear it across the city, a long tick, tick, tick, as the bricks shrank.\n\n"
        "Lay new ones. Twenty-seven, square and tight. Then light a fire that no one in Meridian gave you permission to light.",
        "The manual has the layout."),
    "coke": (
        "It takes a long time, and there is nothing to do but sit by it. So sit by it.\n\n"
        "Someone tells the story of the night of the arrests. Someone else tells it differently. By the time the oven is done, you have agreed on which parts were true.",
        "Coal goes in the oven. Keep the creosote, a later turn-in wants it."),
    "blast_furnace": (
        "This one is hotter. You can't look straight at it, and you can see it from the far end of the island.\n\n"
        "Which means that anyone who is watching can see it too. Let them.",
        "The manual has the layout."),
    "steel": (
        "It comes out white, then orange, then the color of a storm. You hit it, and it rings, and it does not bend.\n\n"
        "They built walls out of this so that people like you would stay on one side of them. Now you have some of your own.",
        "Iron and coal coke in the blast furnace."),
    "letter_second": (
        "The second letter comes in heavier paper.\n\n"
        "'We see the smoke of your furnace from our walls. It is good work. It should not be wasted on a rock. There is room for a foundry in Meridian, and a title for the team that keeps it. You need only say that you are sorry.'\n\n"
        "The letter is addressed to you alone. Not to the faction. The Triumvirate reads it twice, and one of the three takes a long time to hand it back.",
        "Read it, then tick it."),

    # ------------------------------------------------------------ V. The Refinery
    "osmium": (
        "There is a metal that Meridian's maps leave out. Not by mistake. Where it should be, someone has scraped the ink off with a knife.\n\n"
        "Below the bottom of the world the stone turns dark, and the blue-gray flecks are in it. You sift until your hands ache, and then you know what they were hiding.",
        "Cobblestone made below Y 0 comes out as deepslate. Crush it and sift it."),
    "casing": (
        "Build the box first. Steel for the walls, glass for the window, and the metal that isn't on the map to hold it all together.\n\n"
        "It is empty, and it hums already. Whatever you put into it is going to work.",
        "Every Mekanism machine starts with one of these."),
    "enrichment": (
        "One measure of ore goes in. Two come out.\n\n"
        "You check the scales. You check them again with somebody else reading the numbers. The first law they teach in Meridian is that you never get out more than you put in. It took you one afternoon to break it.",
        "Ore in, dust out, then a furnace. It needs power."),
    "five_x": (
        "Dissolve it. Wash it. Let it grow back as crystal. One measure in, and five come out.\n\n"
        "There was a lecture about this once. It was called 'Five from One: a Study in Fraud', and attendance was required. The lecturer was wrong, and somebody in the front row knew it. That person wrote your manual.",
        "Three machines and a few gases. EMI follows the chain backward. The Machines chapter has the steps in between."),
    "letter_charges": (
        "No envelope this time. A scroll, read aloud by whoever has the best voice for it.\n\n"
        "'To this team, and to no other. Twelve charges. That you made metal without a mine. That you lit a fire without a license. That you made five of one. That you were told to stop, and did not.' It goes on. There are twelve, and you are proud of nine of them.\n\n"
        "At the bottom, in smaller letters: 'Each may be forgiven, if it is never done again.'",
        "Read it, then tick it. It comes with a Task Screen: place it, right click it, pick the Proof of Fire's task, and run a power cable into it."),

    # ------------------------------------------------------------ VI. The Lattice
    "certus": (
        "In the sand there is a pale crystal that hums when you talk near it. Say something, wait, and hold it to your ear.\n\n"
        "It isn't an echo. Echoes fade. This one still has your words in the morning.",
        "Sift sand, or breed the crop."),
    "inscriber": (
        "A crystal that remembers is only a curiosity. A crystal you can write on is a mind.\n\n"
        "The Concordance has scribes for this, four hundred of them, in a hall with no windows. You have a machine the size of a barrel. It does not get tired, and it does not report to anyone.",
        "Hover over anything from AE2 and press the guide key to read more."),
    "processors": (
        "Three small plates. One knows what is true. One knows how much. One knows how things are built.\n\n"
        "Put them side by side on the table and the light in them starts to blink together. Nobody told them to do that.",
        "The four presses are crafted here, from steel plates and Certus Quartz. EMI has them."),
    "me_network": (
        "The last cable clicks in, and the dark screen fills with everything you own. Every ingot, every seed, the crooked first piece of iron. All of it held as light.\n\n"
        "They call it a Lattice. For two hundred years the Concordance has told the world that it has one. You have just built yours, and now you know what one looks like. And you know that the thing in Meridian's great hall is only a very large cupboard.",
        "A controller, a drive with a cell in it, a terminal, and power."),
    "letter_archive": (
        "This one isn't from the Concordance. The paper is thin, folded small, and it smells of dust.\n\n"
        "'I work in the archive,' it says. 'Your names are still here. Not struck out. Filed. All twelve charges are in one folder, and the folder is marked KEEP. They cannot build a Lattice. They have tried for two hundred years. They do not want you punished. They want you back. Think about what that means before you answer anything.'\n\n"
        "It is signed only: a friend.",
        "Read it, then tick it."),

    # ------------------------------------------------------------ VII. The Descent
    "nether": (
        "The Ninth's records of the world below are four pages long. The first three are maps. The last is scorched black, apart from one line: 'It is not empty. Go together.'\n\n"
        "So check each other's straps. Count heads. Then step through.",
        "Mostly open air down there, with fortresses floating in it. Bring blocks."),
    "wither_skulls": (
        "The fortress was a prison once. The guards are still on duty. No one ever came to tell them it was over.\n\n"
        "You need three of them. Try not to think about what they did to be sent here. They may have made metal without a mine.",
        "Wither skeletons in the fortresses drop them, rarely. Looting helps."),
    "wither": (
        "Build it on the altar, step back, and don't run. That is all the advice there is.\n\n"
        "Every order in Meridian has a story of the team that tried this and didn't come home. The Concordance likes that story. Tonight you are going to ruin it.",
        "Fight it far from your base. It explodes when it appears. Milk cures its Wither effect. Under half health arrows bounce off, so finish it with a sword. It has 450 health here."),
    "end_eyes": (
        "There was a gate, long ago. The Concordance had it filled with stone and built a tax office on top.\n\n"
        "But a gate is only an agreement between two places, and the book remembers the terms. Twelve eyes. Give them up, and it will open the way for you.",
        "The book takes twelve Eyes of Ender. There is no portal to look for."),
    "end": (
        "A pale island under a sky with nothing in it. No wind. No stars. This is the edge that Meridian fenced off, and there is no fence here. They lied about that too.\n\n"
        "Far away, on black wings, something turns its head.",
        "Type /end in the Overworld. Each trip costs 4 ender pearls. The shrine at the edge of the platform takes you home."),
    "dragon": (
        "Break the crystals. Call out what you see. Pick each other up.\n\n"
        "When it falls it does not fall down. It comes apart into light, and the light goes on for a long time, and nobody says anything until it's dark again. The Founder wrote that everything afterward would be paid for by this. You understand it now.",
        "Crystals first, they heal it. Arrows bounce off while it perches. Stay out of the purple breath, and mind the fall when it knocks you up. It has 400 health here."),
    "draconium": (
        "The dust it leaves behind is purple, and it is warm, and it stays warm. You keep a pinch of it in a jar, and in the night the jar lights up the room.\n\n"
        "Every theory the Ninth ever had about the Great Work begins with a metal nobody had seen. Here it is.",
        "The dragon drops the dust. The crop grows more of it."),
    "fusion": (
        "Set the pieces in a ring. None of them touch. Then the light jumps from one to the next and to the middle, and what is lying there has never existed before.\n\n"
        "Everything up to now has been cooking. This is alchemy.",
        "A core in the middle, injectors around it, all pointing at it. Draconic's Information Tablet has the layout."),
    "wyvern_core": (
        "It beats. You wouldn't call it a heart if somebody asked you, but you hold it in both hands, and you put it down gently.\n\n"
        "This is the first thing you have made that Meridian could not copy, even with the drawings.",
        "Fusion crafting. It takes a souvenir from the dragon."),
    "letter_founder": (
        "The Triumvirate hands you a sealed page. 'We were told to keep this,' the eldest says, 'until somebody came back from down there.' It is in the Founder's hand.\n\n"
        "'You will have had letters by now. If they are kind to you, they are afraid of you. Sooner or later they will offer you the way home, and it will be a real offer, and you will want it. I will not tell you what to say. But decide what the fire is for before you decide who may stand beside it.'",
        "Read it, then tick it."),

    # ------------------------------------------------------------ VIII. Rifts
    "shards": (
        "Hold one up to the light and look through it. That isn't your island on the other side. It isn't anywhere.\n\n"
        "This is the real charge. The one that isn't on the list of twelve, because the Concordance didn't dare write it down. The Ninth was exiled for finding out that there is room for more worlds.",
        "Sift crushed netherrack or crushed end stone with a diamond mesh or better."),
    "researcher": (
        "What makes a world a world? The Ninth had been asking for three hundred years when the soldiers came up the stairs.\n\n"
        "You set the last of its questions into a machine, and go to bed. In the morning the machine has an answer, and four new questions.",
        "The Researcher learns from items. The workbench turns what it learned into dimlets. The RFTools guide explains both. Its machine frame is in Machines."),
    "dimlets": (
        "A card for the sky. A card for the ground. A card for the hour of the day at which it will always be. You write them the way other people write recipes.\n\n"
        "One of you holds up a blank one and asks what goes on it. Nobody has an answer. That is what is wonderful about it.",
        "Make the blanks first."),
    "builder": (
        "They had one of these in the ninth tower. The Founder built it behind a bookcase and told four people. One of the four told Meridian.\n\n"
        "This is the same machine. Same dials, same drawings. When you switch it on, it picks up counting where the old one stopped.",
        "It takes a wyvern core. Give it plenty of power before you start, more than you think."),
    "first_dim": (
        "There is a door where there wasn't one. You go through it together, or not at all.\n\n"
        "The ground is new. Nobody has ever stood on it, or named it, or taxed it. There are no footprints here except the ones behind you. Say something. It will be the first thing ever said in this world.",
        "A world costs power every second. If the power runs out, the world goes with it. Every 5 minutes here gives each of you one Worldsalt, and the finale needs a lot of it."),
    "chaos": (
        "Something else was here before the worlds were. It is far out in the dark, it has a shape because it chose one, and it has noticed that you are making more.\n\n"
        "The Founder's notes call it the Guardian. They do not say what it guards. Go and ask.",
        "It lives in the End, very far out. Wear a full, charged MekaSuit or a Draconic or Wyvern chestpiece with shield and energy modules, and let the shield fill first. "
        "Crystals first: one only cracks for 10 seconds after the Guardian's own fire hits it, so stand by it, step aside, then hit it. "
        "No suit stops the laser, so get behind something solid when it charges. When it dies, break the chaos crystal for the shards and leave at once: the island blows up."),
    "letter_third": (
        "The last white letter is short.\n\n"
        "'You have made worlds. We cannot pretend that you have not. When your Work is finished, an envoy will come to this team and hear what you have to say. Meridian's doors can be opened. Be worth opening them for.'\n\n"
        "Underneath, in violet ink, one of the Triumvirate has added two words. 'Or don't.'",
        "Read it, then tick it."),

    # ------------------------------------------------------------ IX. Magnum Opus
    "opus_begin": (
        "The Magnum Opus. The Great Work. Power without end, in something you can carry. The Concordance has declared it impossible eleven times, which is a strange thing to do to something that can't be done.\n\n"
        "The Founder left a list. It is long. Read it out, all of it, and decide who takes what.",
        "Tick this when you're ready to start collecting."),
    "opus_table": (
        "Nine rows of nine. It takes all of you to carry it in, and when it's down, the floor settles a little.\n\n"
        "Leave the middle empty. Everything else goes around it.",
        "The biggest Extended Crafting table. The smaller ones, and their ingots, are in Machines."),
    "opus_awakened": (
        "The dragon's metal sleeps until it is given a reason to wake. You need twenty blocks of it wide awake.\n\n"
        "Don't leave them stacked in the dark together. They talk.",
        "Fusion crafting, many times over. The first one is in Gear."),
    "opus_salt": (
        "Every world you make leaves a little of itself on your boots. The Concordance never stayed anywhere long enough to notice.\n\n"
        "Sweep it up. A world gave you that.",
        "One Worldsalt for every 5 minutes in a world you made, for each player there. Standing around counts. Nothing else makes it."),
    "opus_worldheart": (
        "A star, packed in the dust of places that did not exist until you asked for them. Four of these, one for each corner of the Work.\n\n"
        "Hold one long enough and you'll feel tides.",
        "Eight Worldsalt around a nether star. You need 32 Worldsalt in all."),
    "opus_crystaltine": (
        "It looks like frozen lightning, and it cuts like it too. Sixteen blocks, for the inner wall.\n\n"
        "The glassmakers of Meridian spend a lifetime on one window of this. Try not to feel sorry for them.",
        "Extended Crafting. Leave it running while you do something else."),
    "opus_supremium": (
        "The first charge ever brought against the Ninth was gardening. It was true, too.\n\n"
        "Twelve blocks of the best harvest there has ever been. Whoever looked after the field gets to carry this one.",
        "This needs Mystical Agriculture crops, the one path everyone comes to in the end. Resources has the way there."),
    "opus_insanium": (
        "There is one more grade above the best. The gardeners of the Ninth found it, wrote it down, and then wrote under it: 'We should stop now.'\n\n"
        "They didn't stop. Neither will you.",
        "Supremium, taken one tier further."),
    "opus_ultimate_block": (
        "One metal from every craft you've learned, folded into each other until you can't tell them apart.\n\n"
        "In Meridian the orders don't even eat at the same table.",
        "Four Ultimate Blocks. EMI has the list. Sit down first."),
    "opus_ender_star": (
        "Two stars, from two places nobody was meant to come back from.\n\n"
        "You came back from both. Four times now.",
        "Extended Crafting."),
    "opus_chaotic": (
        "What the Guardian left behind won't hold a shape, unless four of you agree on one.\n\n"
        "Agree on one.",
        "Four Chaotic Cores. There is more than one Guardian."),
    "opus_nitro": (
        "Light, squeezed until it's red, then squeezed some more. Set them down slowly.\n\n"
        "You started with a wheel in a stream.",
        "Four nitro energy cells from Powah."),
    "opus_antimatter": (
        "It weighs nothing, and nothing may touch it, and there must never be an argument in the same room as it.\n\n"
        "Put your calmest person in charge of this one.",
        "The far end of Mekanism: waste in, antimatter out."),
    "opus_cube": (
        "Four cubes, and enough power in them to light Meridian for a year.\n\n"
        "You could just switch them on and look at them. Somebody always suggests that.",
        "Upgrade your way up from the basic one."),
    "chaos_link": (
        "You asked the Guardian what it guarded. This was the answer.\n\n"
        "It is a small thing. It is every shape at once. Don't look at it for too long, and don't look away.",
        "Fusion crafting, with shards of the Guardian."),
    "ultimate": (
        "Every craft of the Ninth in one object: the sieve, the wheel, the forge, the garden, the crystal, the dragon and the door.\n\n"
        "Everyone who made a part of it should put a hand on it. Then nobody drop it.",
        "Made on the nine by nine table."),
    "opus_ready": (
        "It's all here. Walk around the table once. Look at it. There is something here from every one of you, and from every place you have been.\n\n"
        "The Triumvirate has come to watch. None of the three is pretending not to be nervous.",
        "Check the list twice, then tick this."),
    "letter_envoy": (
        "A knock. On an island in the middle of nothing, there is a knock.\n\n"
        "'I'm early,' says the envoy of the Concordance, looking past you at the table. 'I was told you wouldn't be this far.' Then, quietly: 'May I watch?'",
        "Read it, then tick it."),
    "creative": (
        "Everything goes in. For a moment there is no sound at all, on any world.\n\n"
        "Then it is lying there, no bigger than a lantern. It is warm. It will be warm forever. You had one tree and some dirt, and they said it couldn't be done.\n\n"
        "The envoy puts down the pen. 'Then there's only one question left,' the envoy says.",
        "The last recipe, on the nine by nine table. After this you choose how it ends. The first of the two doors you finish closes the other for this run."),
    "choose_pardon": (
        "The envoy lays a white candle on the table.\n\n"
        "'All twelve charges, struck out. Your names back on the wall. Meridian will open its gates to this team, and you can go home. You only have to put the fire down.'\n\n"
        "It is a real offer. The Founder said it would be. Talk it over. Nobody else gets a say in this.",
        "Tick this to accept the pardon. Not ready? Leave both doors open and prestige: your Quintessence stays with you."),
    "choose_replace": (
        "Under the table, where the envoy can't see it, one of the Triumvirate slides you a second candle. This one burns violet.\n\n"
        "'They have a world of their own, you know. Meridian. It is held up by a measure of Quintessence, and it's not even a large one. If this team had more than that...'\n\n"
        "The sentence is not finished. It doesn't need to be.",
        "One of you must hold 2,000,000 Quintessence. It is checked, not taken. Then tick the box to end the Concordance."),
}

PROOFS = {
    "proof_resources_1": "A fire needs feeding, and a faction needs proof that you can feed it. Bring the first real harvest, however you grew it.\n\n"
                         "Hand it in: sieves, chickens or crops, it all counts. Items are taken for good.",
    "proof_machines": "Things that turn, making things that turn. Show that your workshop runs without you.\n\n"
                      "Hand in the mechanisms and the brass. Items are taken for good.",
    "proof_storage": "You can't build a refinery out of a pile. Show that you know where everything is.\n\n"
                     "Finish either the Sophisticated Storage chain (Barrels) or the Tom's one, and have its controller or terminal on you. You keep it.",
    "proof_power_1": "One charge says you lit a fire without a license. Light a bigger one.\n\n"
                     "Place a Task Screen, right click it and pick this quest's task, then run a power cable into it. Any mod's power counts, and it adds up over time. "
                     "At 200 FE per tick it takes about 42 minutes. At 2,000 it takes about 4.",
    "proof_resources_2": "The way down is long and nothing grows there. Fill the stores before you go.\n\n"
                         "Hand it in, from any source. Items are taken for good.",
    "proof_gear": "Past this point, ordinary armor is a costume.\n\n"
                  "Have a MekaSuit bodyarmor or a Draconic chestpiece on you. You keep it, and you'll need it.",
    "proof_power_2": "A sun is only a fire that nobody could put out. Build one.\n\n"
                     "Place a Task Screen, right click it and pick this quest's task, then run power into it. Any mod's power counts, and it adds up over time. "
                     "At 20,000 FE per tick it takes about 42 minutes.",
}
