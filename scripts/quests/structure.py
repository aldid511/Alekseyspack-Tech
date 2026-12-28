"""How the book is arranged: the story path, the goal chapters, and the Proofs between them.

book.py and guides.py say what each quest is, grouped by its *home* chapter. A quest's id comes from its home, so
the home never changes. This file only decides where a quest is shown and what it waits for, so quests can move
without anyone losing progress.

The story path (STORY_PATH) is the only part anyone has to play or read. Each part ends in a letter, and the next
part also waits for a Proof: the last quest of a goal chapter, which any way of reaching the goal can satisfy.
"""

from book import CHAPTERS, DE, MEK, NEXT, Q, SENDOFF, any_of, chapter, check, command, energy, essence, give, item, stage

QUESTS = {q.key: q for _, _, _, quests in CHAPTERS for q in quests}


def turn_in(id, count):
    return dict(item(id, count), consume=True)


def hold(label, ids):
    return any_of(label, "{}", trees=ids)


# ---------------------------------------------------------------- the Proofs
# Amounts are a first try. The Quintessence is Claude's pick; Proofs pay no prestige points, so the points stay as they were.
proofs = chapter("proofs", "Proofs", "minecraft:nether_star")  # a home only, never shown as a chapter
proofs += [
    Q("proof_resources_1", "Proof of Plenty", [turn_in("minecraft:iron_ingot", 128), turn_in("minecraft:copper_ingot", 64),
                                               turn_in("minecraft:redstone", 64)], ["letter_first"], rewards=[essence(3000)]),
    Q("proof_machines", "Proof of Motion", [turn_in("create:precision_mechanism", 8), turn_in("create:brass_ingot", 64)],
      ["letter_reply"], rewards=[essence(4000)]),
    # AE2 can't be one of the chains it waits for: AE2 comes after this Proof, and FTB Quests refuses loops.
    Q("proof_storage", "Proof of Order", [hold("A storage controller or terminal", [
        "sophisticatedstorage:controller", "toms_storage:storage_terminal", "toms_storage:crafting_terminal"])],
      ["drawers", "com_terminal"], any_dep=True, rewards=[essence(5000)]),
    Q("proof_power_1", "Proof of Fire", [energy(10_000_000)], ["letter_charges"], rewards=[essence(6000)]),
    Q("proof_resources_2", "Proof of Abundance", [turn_in("minecraft:iron_ingot", 1024), turn_in("minecraft:gold_ingot", 256),
                                                  turn_in("ae2:certus_quartz_crystal", 256), turn_in("minecraft:diamond", 64)],
      ["letter_archive"], rewards=[essence(8000)]),
    Q("proof_gear", "Proof of Arms", [hold("A MekaSuit bodyarmor or a Draconic chestpiece", [
        f"{MEK}:mekasuit_bodyarmor", f"{DE}:draconic_chestpiece", f"{DE}:chaotic_chestpiece"])],
      ["letter_founder"], rewards=[essence(10000)]),
    Q("proof_power_2", "Proof of the Sun", [energy(1_000_000_000)], ["letter_third"], rewards=[essence(12000)]),
]
for q in proofs:
    q.shape, q.size = "gear", 2.0

# ---------------------------------------------------------------- the choice at the end
# The first of the two to be finished locks the other for this run.
REPLACE_QUINTESSENCE = 2_000_000  # also replace_quintessence in prestige_shop.json; gen-quests.py checks they agree
finale = next(quests for f, _, _, quests in CHAPTERS if f == "magnum_opus")
finale += [
    Q("choose_pardon", "The Pardon", [check()], ["creative"], shape="gear", size=2.0, icon="minecraft:white_candle",
      rewards=[dict(command("/prestige finale returned"), shared=True)]),
    # The checkmark keeps a team that already has enough from choosing by accident.
    Q("choose_replace", "????", [stage("prestige_quintessence"), check()], ["creative"], shape="gear", size=2.0,
      icon="minecraft:purple_candle", shadow=True, rewards=[dict(command("/prestige finale replaced"), shared=True)]),
]
QUESTS["creative"].rewards = [r for r in QUESTS["creative"].rewards if r["type"] != "command"]
QUESTS["creative"].max_dependents = 1

# ---------------------------------------------------------------- how to read the book
prologue = next(quests for f, _, _, quests in CHAPTERS if f == "prologue")
prologue.append(Q("intro_path", "The Path and the Proofs", [check()], ["intro_terms"], icon="minecraft:filled_map", shape="diamond", size=1.5))

for _f, _t, _i, _quests in CHAPTERS:
    QUESTS.update({q.key: q for q in _quests})

# ---------------------------------------------------------------- what the moved quests wait for
DEPS = {
    # the story path, in order
    "flint_mesh": ["cobblegen"], "letter_first": ["iron_mesh"],
    "andesite_alloy": ["letter_first", "proof_resources_1"], "letter_reply": ["zinc"],
    "manual": ["letter_reply", "proof_machines"], "letter_second": ["steel"],
    "osmium": ["letter_second", "proof_storage"], "five_x": ["enrichment"], "letter_charges": ["five_x"],
    "certus": ["letter_charges", "proof_power_1"], "letter_archive": ["me_network"],
    "nether": ["letter_archive", "proof_resources_2"], "wither": ["wither_skulls"], "draconium": ["dragon"],
    "wyvern_core": ["fusion"], "letter_founder": ["wyvern_core"],
    "shards": ["letter_founder", "proof_gear"], "researcher": ["shards"], "builder": ["dimlets"], "first_dim": ["builder"],
    "chaos": ["first_dim"], "letter_third": ["chaos"],
    "opus_begin": ["letter_third", "proof_power_2"], "chaos_link": ["opus_table"], "ultimate": ["chaos_link"],
    "letter_envoy": ["opus_ready"], "creative": ["letter_envoy"],
    # goal chapters: nothing optional may stand between a player and the thing they came for
    "crusher": ["engineering"], "metal_press": ["engineering"], "cloche": ["steel"],
    "meka": ["five_x"], "pipez": ["iron"], "draconium_core": ["fusion"],
}
for _key, _deps in DEPS.items():
    QUESTS[_key].deps = _deps
QUESTS["opus_ready"].deps = QUESTS["opus_ready"].deps + ["ultimate"]
for _key in ("letter_first", "letter_reply", "letter_second", "letter_charges", "letter_archive", "letter_founder", "letter_third", "letter_envoy"):
    QUESTS[_key].secret = False
    QUESTS[_key].shape, QUESTS[_key].size = "hexagon", 1.5
QUESTS["letter_charges"].rewards.append(give("ftbquests:screen_1"))  # the Proof of Fire is paid through one

# ---------------------------------------------------------------- where every quest is shown
# (file name, title, icon, quests). "@chapter" stands for that home chapter's side cluster. A file name that was in the
# book before keeps its painting and its place in players' saved views.
PARTS = [
    ("ores_from_dust", "II. First Metal", "exdeorum:iron_ore_chunk", "flint_mesh iron iron_mesh letter_first"),
    ("create", "III. The Athanor", "create:cogwheel", "andesite_alloy water_wheel press mixer zinc letter_reply"),
    ("immersive_engineering", "IV. The Foundry", "immersiveengineering:hammer",
     "manual hammer_ie coke_oven coke blast_furnace steel letter_second"),
    ("mekanism", "V. The Refinery", "mekanism:steel_casing", "osmium casing enrichment five_x letter_charges"),
    ("storage", "VI. The Lattice", "ae2:controller", "certus inscriber processors me_network letter_archive"),
    ("beyond_the_wither", "VII. The Descent", "minecraft:nether_star",
     "nether wither_skulls wither end_eyes end dragon draconium fusion wyvern_core letter_founder"),
    ("new_worlds", "VIII. Rifts", "rftoolsdim:dimension_builder", "shards researcher dimlets builder first_dim chaos letter_third @new_worlds"),
    ("magnum_opus", "IX. Magnum Opus", "extendedcrafting:the_ultimate_catalyst",
     "opus_begin opus_table opus_awakened opus_salt opus_worldheart opus_crystaltine opus_supremium opus_insanium opus_ultimate_block "
     "opus_ender_star opus_chaotic opus_nitro opus_antimatter opus_cube chaos_link ultimate opus_ready letter_envoy creative "
     "choose_pardon choose_replace @magnum_opus"),
]
GOALS = [
    ("goal_resources", "Resources", "minecraft:raw_iron",
     "copper gold stone_hammer redstone diamond prosperity compressed mech_sieve blaze "
     "inferium_essence inferium_seeds crop_sticks analyzer first_cross farmland tier1 infusion_crystal prudentium tier2 iron_crop "
     "stats gold_crop diamond_crop harvester star_crop "
     "chickens catcher chicken_breeder iron_chicken gold_chicken diamond_chicken "
     "bees bee_cage centrifuge bee_breeding redstone_bee diamond_bee "
     "proof_resources_1 proof_resources_2 @ores_from_dust @mystical_breeding @resource_animals"),
    ("goal_machines", "Machines", "create:mechanical_crafter",
     "goggles fan millstone auto_sieve precision crafter steam "
     "engineering crusher metal_press arc_furnace cloche "
     "purification injection machine_frame ec_tables ec_components "
     "proof_machines @create @immersive_engineering @mekanism"),
    ("goal_power", "Power", "powah:energizing_orb",
     "dynamo wires energy_cube gas_gen fission powah_orb powah_crystals powah_reactor power energy_core reactor "
     "proof_power_1 proof_power_2"),
    ("goal_storage", "Storage", "minecraft:chest",
     "backpack com_tiered com_controller drawers com_terminal pipez autocraft proof_storage @storage"),
    ("goal_gear", "Gear", "angelring:angel_ring",
     "jetpack angel_ring meka draconium_core wyvern_chest awakened draconic_core draconic_chest proof_gear @gear @beyond_the_wither"),
]
# Chapters that lose or gain a few quests; every other chapter is shown as it is.
CHANGED = {"atelier": "chisel stone_wand iron_wand diamond_wand infinity_wand quarry_builder shape_card "
                      "building_gadget exchanger copy_paste wands @atelier"}
TITLES = {"atelier": "The Atelier", "verdict": "The Two Doors"}  # the letters moved to the story path

HOME = {q.key: f for f, _, _, quests in CHAPTERS for q in quests}
SHOWN = []


def _arrange():
    homes = {f: (t, i, quests) for f, t, i, quests in CHAPTERS}
    placed = {}

    def show(filename, title, icon, names):
        quests = []
        for name in names.split():
            quests += [q for q in homes[name[1:]][2] if q.line == 2] if name.startswith("@") else [QUESTS[name]]
        for q in quests:
            if q.key in placed:
                raise SystemExit(f"structure.py shows {q.key} in both {placed[q.key]} and {filename}")
            placed[q.key] = filename
        SHOWN.append((filename, title, icon, quests))

    for spec in PARTS + GOALS:
        show(*spec)
    for f, names in CHANGED.items():
        show(f, TITLES[f], homes[f][1], names)
    done = {s[0] for s in SHOWN}
    for f, (title, icon, quests) in homes.items():
        left = [q for q in quests if q.key not in placed]
        if left and f in done:
            raise SystemExit(f"structure.py forgets {[q.key for q in left]}")
        if left:
            placed.update({q.key: f for q in left})
            SHOWN.append((f, TITLES.get(f, title), icon, left))


_arrange()

STORY_PATH = ["island_life"] + [p[0] for p in PARTS]
# The sections of the contents list, top to bottom. Only the story path is numbered.
GROUPS = [("judgement", "The Judgement", ["prologue", "sacrifice", "verdict"]),
          ("work", "The Great Work", STORY_PATH),
          ("goals", "The Proofs", [g[0] for g in GOALS]),
          ("handbook", "The Handbook", ["comforts", "engines"]),
          ("lesser", "The Lesser Works", ["atelier", "theurgy", "transmutation"]),
          ("beyond", "Beyond the Hub", ["worldgates", "island_cold_athanor", "island_broken_ring"])]

# The Proof shown at the end of each story part, as a link to the real quest in its goal chapter.
LINKS = {"ores_from_dust": "proof_resources_1", "create": "proof_machines", "immersive_engineering": "proof_storage",
         "mekanism": "proof_power_1", "storage": "proof_resources_2", "beyond_the_wither": "proof_gear", "new_worlds": "proof_power_2"}

# Where a finished quest sends the reader.
NEXT.clear()
NEXT.update({
    "cobblegen": "II. First Metal",
    "letter_first": "the Proof of Plenty, in Resources. It opens III. The Athanor",
    "letter_reply": "the Proof of Motion, in Machines. It opens IV. The Foundry",
    "letter_second": "the Proof of Order, in Storage. It opens V. The Refinery",
    "letter_charges": "the Proof of Fire, in Power. It opens VI. The Lattice",
    "letter_archive": "the Proof of Abundance, in Resources. It opens VII. The Descent",
    "letter_founder": "the Proof of Arms, in Gear. It opens VIII. Rifts",
    "letter_third": "the Proof of the Sun, in Power. It opens IX. Magnum Opus",
    "proof_resources_1": "III. The Athanor", "proof_machines": "IV. The Foundry", "proof_storage": "V. The Refinery",
    "proof_power_1": "VI. The Lattice", "proof_resources_2": "VII. The Descent", "proof_gear": "VIII. Rifts",
    "proof_power_2": "IX. Magnum Opus",
})

# The gifts at the end of a chapter go with the letter that ends the part.
for _old, _new in (("diamond", "letter_first"), ("auto_sieve", "letter_reply"), ("arc_furnace", "letter_second"), ("five_x", "letter_charges"),
                   ("me_network", "letter_archive"), ("wyvern_core", "letter_founder"), ("first_dim", "letter_third"), ("opus_ready", "letter_envoy")):
    SENDOFF[_new] = SENDOFF.pop(_old)
for _q in QUESTS.values():
    _q.sendoff = SENDOFF.get(_q.key, [])


def check_order():
    """FTB Quests refuses quests that wait for each other in a circle."""
    done, path = set(), []

    def visit(key):
        if key in path:
            raise SystemExit("quests wait for each other: " + " -> ".join(path[path.index(key):] + [key]))
        if key in done:
            return
        path.append(key)
        for d in QUESTS[key].deps:
            visit(d)
        path.pop()
        done.add(key)

    for key in QUESTS:
        visit(key)
    # The story path never waits for anything outside it except a Proof.
    shown = {q.key: f for f, _, _, quests in SHOWN for q in quests}
    for f, _, _, quests in SHOWN:
        for q in quests if f in STORY_PATH[1:] else []:
            for d in q.deps:
                if q.line == 1 and shown[d] not in STORY_PATH and not d.startswith("proof_"):
                    raise SystemExit(f"story quest {q.key} waits for {d}, which is optional")


check_order()
