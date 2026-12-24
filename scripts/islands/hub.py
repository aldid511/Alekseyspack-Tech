#!/usr/bin/env python3
"""Builds the hub of the Ninth Athanor.

Floors, walkways and rock outlines come straight from hub_plan.py (docs/hub/hub-plan.svg), so the plan and
the build can't drift apart. This file adds the height. Run: python3 scripts/islands/hub.py [out.nbt]
Without a path it writes the structure into the prestige mod, so an operator standing where the arrival terrace
should be can place it with: /place template alekseysprestige:hub ~-64 ~-31 ~-110
Coordinates: x east, y up, z south, from the centre of the World Forge. The floor is y 0.
"""
import json, math, pathlib, random, sys

import hub_plan
from gen_islands import Byte, Float, Int, Island, write_nbt
from hub_art import PAINTINGS

SIDES = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
LEFT = {"north": "west", "west": "south", "south": "east", "east": "north"}
RIGHT = {v: k for k, v in LEFT.items()}
BACK = {"north": "south", "south": "north", "west": "east", "east": "west"}

BRICK, TILE = "polished_blackstone_bricks", "deepslate_tiles"
COPPER, GOLD_STAIR = "waxed_exposed_cut_copper", "bamboo_mosaic_stairs"   # bamboo mosaic reads as antique gold
# which way the gate faces, and where it stands on its wall
ISLAND_GATES = {("south", 8): ("Classic", "island_classic"), ("west", -8): ("Lone Tree", "island_lone_tree"),
                ("west", 0): ("Pond", "island_pond"), ("west", 8): ("Old School", "island_old_school"),
                ("north", 8): ("Sapling", "island_sapling")}
GLOW, GLASS = "pearlescent_froglight", "purple_stained_glass"
PARTS = json.loads(pathlib.Path(__file__).with_name("sculpt_parts.json").read_text())   # written by sculpt.py
SCULPTURES = json.loads((pathlib.Path(__file__).resolve().parents[2] / "custom-mods/alekseysprestige/src/main/resources/sculptures.json").read_text())


class Build(Island):
    def put(self, x, y, z, block, **props):
        self.set(x, y, z, "minecraft:" + block, **props)

    def mod(self, x, y, z, block, **props):
        """A block from one of the pack's mods. Only for looks: the hub is protected."""
        self.set(x, y, z, block, **props)

    def sculpture(self, name, at=(0, 0, 0), facing="west", over=True, floor=None):
        """One of the custom sculptures from sculpt.py. They are drawn facing west and turned from there.
        Pieces below `floor` are left out, for something sunk into the ground."""
        turns = SCULPTURES[name]["turns"]
        for spot, part in PARTS[name].items():
            x, y, z = map(int, spot.split(","))
            for _ in range(("west", "north", "east", "south").index(facing)):
                x, z = -z, x
            p = (at[0] + x, at[1] + y, at[2] + z)
            if (floor is None or p[1] >= floor) and (over or p not in self.blocks):
                self.set(*p, "alekseysprestige:" + name, part=part, **({"facing": facing} if turns else {}))

    def mover(self, name, x, y, z):
        """A sculpture that moves: one unseen block in its middle, and the mod draws the rest."""
        self.set(x, y, z, f"alekseysprestige:{name}_mover")
        self.nbt[(x, y, z)] = {"id": "alekseysprestige:hub_mover"}

    def entity(self, x, y, z, nbt):
        self.entities.append((x, y, z, (math.floor(x), math.floor(y), math.floor(z)), nbt))

    def painting(self, name, x, y, z, facing):
        """A painting whose lowest corner (smallest x, y, z) is this block. The wall behind it must be solid."""
        w, h = PAINTINGS[name][2:4]
        # the game hangs an even-sized painting half a block off its anchor, up and to the left as seen from the wall
        along = w // 2 if w % 2 or facing in ("north", "east") else w // 2 - 1
        ax, az = (x + along, z) if facing in ("north", "south") else (x, z + along)
        self.entity(ax + .5, y + (h - 1) // 2 + .5, az + .5, {
            "id": "minecraft:painting", "variant": "alekseysprestige:" + name, "Invulnerable": Byte(1),
            "TileX": Int(0), "TileY": Int(-9999), "TileZ": Int(0),     # far off on purpose, so the game uses the entity's position
            "facing": Byte(("south", "west", "north", "east").index(facing))})

    def person(self, role, x, y, z, facing, label=None, holds=None):
        """Someone standing on the block below, with their job floating overhead when they have one."""
        yaw = {"south": 0, "west": 90, "north": 180, "east": -90}[facing]
        self.entity(x + .5, y, z + .5, {
            "id": "alekseysprestige:hub_npc", "Role": role, "Rotation": [Float(yaw), Float(0)], "PersistenceRequired": Byte(1),
            **({"HandItems": [{"id": holds, "count": Int(1)}, {}]} if holds else {})})
        if label:
            self.label(x + .5, y + 2.05, z + .5, label, size=.8)

    def label(self, x, y, z, title, note="", size=1.2):
        """Floating text that turns to the player. It is drawn in the world, so walls hide it."""
        text = [{"text": title, "color": "#e6c65c", "bold": True}] + ([{"text": "\n" + note, "color": "#e0dce6", "bold": False}] if note else [])
        self.entity(x, y, z, {
            "id": "minecraft:text_display", "text": json.dumps(text), "billboard": "center", "see_through": Byte(0),
            "shadow": Byte(1), "background": Int(0x70110819), "view_range": Float(.6), "brightness": {"sky": Int(15), "block": Int(15)},
            "transformation": {"translation": [Float(0)] * 3, "scale": [Float(size)] * 3,
                               "left_rotation": [Float(0), Float(0), Float(0), Float(1)], "right_rotation": [Float(0), Float(0), Float(0), Float(1)]}})

    def cut(self, x, y, z):
        self.blocks.pop((x, y, z), None)

    def name(self, x, y, z):
        return self.blocks.get((x, y, z), ("",))[0].removeprefix("minecraft:")

    def stair(self, x, y, z, block, facing, half="bottom"):
        """facing is the high side."""
        self.put(x, y, z, block, facing=facing, half=half, shape="straight", waterlogged=False)

    def slab(self, x, y, z, block, half="bottom"):
        self.put(x, y, z, block, type=half, waterlogged=False)

    def pillar(self, x, y0, y1, z, block):
        for y in range(y0, y1 + 1):
            self.put(x, y, z, block, axis="y")

    def connect(self):
        """Works out stair corners, wall joins and pane joins, as the game would."""
        old = {p: (b.removeprefix("minecraft:"), dict(s)) for p, (b, s) in self.blocks.items()}

        def at(p, side):
            dx, dz = SIDES[side]
            return old.get((p[0] + dx, p[1], p[2] + dz), ("", {}))

        def solid(b):
            return b and not any(k in b for k in ("stairs", "slab", "wall", "chain", "rod", "cluster", "candle", "carpet",
                                                  "pane", "bars", "lantern", "trapdoor", "campfire"))
        for p, (b, s) in old.items():
            if b.endswith("_stairs"):
                f, h = s["facing"], s["half"]

                def free(side):
                    n, t = at(p, side)
                    return not (n.endswith("_stairs") and t["facing"] == f and t["half"] == h)
                shape = "straight"
                n, t = at(p, f)
                if n.endswith("_stairs") and t["half"] == h and t["facing"] in (LEFT[f], RIGHT[f]) and free(BACK[t["facing"]]):
                    shape = "outer_left" if t["facing"] == LEFT[f] else "outer_right"
                else:
                    n, t = at(p, BACK[f])
                    if n.endswith("_stairs") and t["half"] == h and t["facing"] in (LEFT[f], RIGHT[f]) and free(t["facing"]):
                        shape = "inner_left" if t["facing"] == LEFT[f] else "inner_right"
                self.put(*p, b, **{**s, "shape": shape})
            elif b.endswith("_wall") or b.endswith("_pane") or b == "iron_bars":
                wall = b.endswith("_wall")
                on = {d: solid(at(p, d)[0]) or at(p, d)[0].endswith(("_wall", "_pane", "_bars")) for d in SIDES}
                above = old.get((p[0], p[1] + 1, p[2]), ("",))[0]
                if wall:
                    straight = (on["north"] and on["south"] and not on["east"] and not on["west"]) or \
                               (on["east"] and on["west"] and not on["north"] and not on["south"])
                    link = {d: ("tall" if solid(above) else "low") if v else "none" for d, v in on.items()}
                    self.put(*p, b, **link, up=bool(above) or not straight, waterlogged=False)
                else:
                    self.put(*p, b, **on, waterlogged=False)


def octagon(r):
    m = int(r * math.sqrt(2) + .5)
    return {(x, z) for x in range(-r, r + 1) for z in range(-r, r + 1) if abs(x) + abs(z) <= m}


def edge(r):
    """Outer ring of an octagon, with the side each block faces."""
    o = octagon(r)
    out = {}
    for x, z in o:
        open_ = [d for d, (dx, dz) in SIDES.items() if (x + dx, z + dz) not in o]
        if open_:
            main = [d for d in open_ if (abs(x) >= abs(z)) == (d in ("east", "west"))]
            out[(x, z)] = (main or open_)[0]
    return out


def layer(b, r, y, block, **props):
    for x, z in octagon(r):
        b.put(x, y, z, block, **props)


def band(b, r, y, stairs, half, core=None):
    """A ring of stairs: half 'bottom' slopes in going up, 'top' juts out."""
    if core:
        layer(b, r, y, core)
    for (x, z), side in edge(r).items():
        b.stair(x, y, z, stairs, BACK[side], half)


def turn(x, z, side):
    """Rotates a point drawn on the south face to another face. x runs left to right seen from outside."""
    return {"south": (x, z), "north": (-x, -z), "east": (z, -x), "west": (-z, x)}[side]


GLYPHS = {  # alchemical signs, 5 wide
    "north": ("..#..", ".#.#.", ".###.", "#...#", "#####"),            # air
    "west": ("#####", "#...#", ".#.#.", ".#.#.", "..#.."),             # water
}


def forge(b):
    # plinth: one step up, purpur line, nine flames on its rim
    for x in range(-12, 13):
        for z in range(-12, 13):
            d = math.hypot(x, z)
            if d <= 12.3:
                b.put(x, 0, z, "polished_blackstone")
                line = 9.4 <= d <= 10.2
                b.put(x, 1, z, "purpur_block" if line else TILE if d < 11.3 else "polished_blackstone")
    for x in range(-13, 14):
        for z in range(-13, 14):
            if b.name(x, 1, z):
                continue
            for side, (dx, dz) in SIDES.items():
                if b.name(x + dx, 1, z + dz) in ("polished_blackstone", TILE):
                    b.stair(x, 1, z, "polished_blackstone_stairs", side)
                    break
    for k in range(9):
        a = math.radians(k * 40)
        x, z = round(10.6 * math.sin(a)), round(-10.6 * math.cos(a))
        b.put(x, 2, z, "chiseled_polished_blackstone")
        for d, (dx, dz) in SIDES.items():
            b.stair(x + dx, 2, z + dz, "polished_blackstone_brick_stairs", BACK[d])
            b.put(x + dx, 4, z + dz, "waxed_exposed_copper_trapdoor", facing=d, half="bottom", open=True, powered=False, waterlogged=False)
        b.put(x, 3, z, "polished_blackstone_brick_wall")
        b.put(x, 4, z, GLOW, axis="y")
        b.put(x, 5, z, "amethyst_cluster", facing="up", waterlogged=False)

    # a low base, so the anvil can be seen from the walkways: a hearth on each side, the arms' feet on the corners
    for y in range(2, 7):
        layer(b, 7, y, BRICK)
        for x, z in octagon(8):
            b.put(x, y, z, "chiseled_polished_blackstone" if y in (2, 6) else masonry(x, y, z))
    layer(b, 7, 6, TILE)
    for (x, z), side in edge(7).items():
        b.put(x, 6, z, COPPER)
    for side in SIDES:
        fx, fz = SIDES[side]
        b.sculpture("forge_hearth", (9 * fx, 2, 9 * fz), side)
    for x in range(-5, 6, 2):                                   # light thrown up at the anvil
        for z in (-6, 6):
            b.put(x, 6, z, GLOW, axis="y")
    b.sculpture("forge_anvil", (0, 7, 0))
    world(b, 22)
    cradle(b, 22)
    b.sculpture("forge_circle", (0, 2, 0), over=False)
    for fx, fz in SIDES.values():                               # molten channels running out through the floor
        for k in range(13, 21):
            b.put(fx * k, 0, fz * k, "magenta_stained_glass" if k % 3 == 0 else GLASS)
            b.put(fx * k, -1, fz * k, GLOW, axis="y")
    for a in range(0, 360, 45):
        x, z = polar(0, 0, 18, a + 22.5)
        b.sculpture("brazier", (x, 1, z))

    # modded: the transmutation core before the south hearth, its pedestals, and orbs behind
    b.mod(0, 2, 11, "extendedcrafting:crafting_core")
    for x in (-7, 7):
        b.mod(x, 2, 8, "extendedcrafting:pedestal")
        b.mod(x // 2, 2, -10, "powah:energizing_orb")
    b.person("forgemaster", 3, 2, 12, "south", "Forgemaster")
    b.label(.5, 6.4, 12.5, "The World Forge", "Where new worlds are made", 1.3)
    for role, x, z in (("exile", 15, 9), ("exile_wine", -15, -9), ("exile_grey", 14, -11), ("exile", -14, 5), ("exile_grey", 5, 19)):
        b.person(role, x, 1, z, "south")


def anvil(b, cx, y, cz, long, wide):
    """A block anvil lying east to west: foot, waist, face and horn. Five high."""
    dark, face = "polished_blackstone", "netherite_block" if long < 5 else "polished_deepslate"
    for x in range(-long, long + 1):
        for z in range(-wide, wide + 1):
            if abs(x) <= long - 2:
                b.put(cx + x, y, cz + z, dark)
                if abs(z) <= wide - 1 or long < 5:
                    b.put(cx + x, y + 1, cz + z, dark) if abs(x) <= long - 3 or long < 5 and abs(x) <= 1 and z == 0 else None
            if abs(x) <= max(1, long - 4) and abs(z) <= wide - 1:
                b.put(cx + x, y + 2, cz + z, "chiseled_polished_blackstone" if long >= 5 else dark)
            horn = x < -(long - 3)
            if not horn or abs(z) <= wide - 1 - (abs(x) - (long - 3)) // 2:
                b.put(cx + x, y + 3, cz + z, dark)
                b.put(cx + x, y + 4, cz + z, face)
    for x in range(-long + 3, long + 1):                       # gold line along the face
        for z in (-wide, wide):
            b.put(cx + x, y + 3, cz + z, "bamboo_mosaic")


def world(b, cy):
    """A world half made: land and sea on one side, bare violet heat on the other, crust still flying in."""
    rnd = random.Random(21)

    def land(x, y, z):
        return .3 + math.sin(x * .8 + 1.3) * math.cos(z * .75 - .4) + .7 * math.sin(y * .95 + x * .4 + z * .5)

    for x in range(-13, 14):
        for y in range(-13, 14):
            for z in range(-13, 14):
                d = math.sqrt(x * x + y * y + z * z)
                p = (x, cy + y, z)
                if d > 10:
                    continue
                split = x + .5 * y + 1.6 * math.sin(z * .8 + y * .6) + .9 * math.sin(y * 1.3)     # below 0 is finished
                if d <= 4.6:
                    if d > 2.5:
                        b.put(*p, *(("magenta_stained_glass",) if d > 4.2 else (GLOW,)), **({} if d > 4.2 else {"axis": "y"}))
                elif d <= 5.7:
                    if split > -1:
                        b.put(*p, GLASS)
                elif d <= 7.2:
                    if split < 0:
                        h = land(x, y, z)
                        if abs(y) > 5.6:
                            b.put(*p, "snow_block")
                        elif h > .55:
                            b.put(*p, "stone" if h > 1 else "moss_block")
                        elif h > .15:
                            b.put(*p, "moss_block" if h > .3 else "sandstone")
                        elif d <= 6.6:
                            b.put(*p, "blue_concrete" if h < -.35 else "blue_terracotta" if (x + y + z) % 5 == 0 else "light_blue_concrete")
                    elif split < 4 and land(x * 1.4, y, z) > .75:
                        b.put(*p, "crying_obsidian" if rnd.random() < .6 else "obsidian")
                elif d > 8.1 and d <= 9 and split > 5 and land(x * 1.9, y * 1.7, z * 1.8) > 1.25:
                    b.put(*p, "obsidian" if rnd.random() < .5 else "cobbled_deepslate")            # plates on their way in
                if 8.3 < d <= 9.3 and abs(y + .42 * x - .3 * z) <= .8:
                    b.put(*p, "bamboo_mosaic" if (x - z) % 5 else COPPER)


def cradle(b, cy):
    """Four arms holding the hammer over the world, a crown, and the last flame on top."""
    for x in range(-13, 14):
        for z in range(-13, 14):
            d = math.hypot(x, z)
            side = abs(abs(x) - abs(z)) / math.sqrt(2)
            if side > 1.1 or d < 3:
                continue
            for y in range(2, cy + 21):
                q = math.hypot(d, (y - cy) * (.62 if y > cy else 1))
                stem = y < cy - 7 and 6.6 <= d <= 8.8
                if stem or y >= cy - 7 and 10.2 < q <= 12.1:
                    inner = q < 10.9 and not stem
                    b.put(x, y, z, "bamboo_mosaic" if inner else COPPER if (y - 2) % 6 == 0 else BRICK)
    top = cy + 18
    for x, z, d, a in cells(0, 0, 6.4):
        if d > 4.2:
            b.put(x, top, z, COPPER); b.put(x, top + 1, z, "bamboo_mosaic")
        if abs(x) <= 1 or abs(z) <= 1:
            b.put(x, top, z, BRICK); b.put(x, top + 1, z, TILE)
    for k in range(9):                                          # nine small lights on the crown
        x, z = polar(0, 0, 5.4, k * 40)
        b.put(x, top + 2, z, "purple_candle", candles=4, lit=True, waterlogged=False)
    b.mover("forge_hammer", 0, cy + 14, 0)
    for y in range(cy + 20, cy + 34):
        for x, z in octagon(1):
            b.put(x, y, z, "polished_basalt", axis="y")
    for side in (-2, 2):                                        # the hoist that lifts the hammer
        b.mover("forge_gear", side, cy + 25, 0); b.mover("forge_pinion", side, cy + 31, -6)
    for z in range(-6, -1):
        for x in (-1, 0, 1):
            b.put(x, cy + 31, z, COPPER if x else "polished_basalt", **({} if x else {"axis": "z"}))
    band(b, 2, cy + 34, GOLD_STAIR, "top", COPPER)
    for x, z in octagon(1):
        lamp(b, x, cy + 35, z)
    b.put(0, cy + 36, 0, "amethyst_block"); b.put(0, cy + 37, 0, "amethyst_cluster", facing="up", waterlogged=False)


def yard(b):
    """Beside the steps: a working anvil with a white-hot ingot, and a basin where a small world cools."""
    anvil(b, -8, 1, 16, 3, 1)
    for x in (-9, -8, -7):
        b.put(x, 6, 16, GLOW, axis="x")
    b.pillar(-4, 1, 4, 17, "polished_basalt")
    for x in (-5, -4, -3):
        b.put(x, 5, 17, "polished_deepslate" if x != -4 else COPPER)
    for x, z, d, a in cells(8, 16, 3.4):
        for y in (1, 2):
            b.put(x, y, z, (BRICK if y == 1 else "bamboo_mosaic") if d > 2.5 else GLOW if y == 1 else GLASS, **({"axis": "y"} if d <= 2.5 and y == 1 else {}))
    for x in range(-2, 3):
        for y in range(-2, 3):
            for z in range(-2, 3):
                if math.sqrt(x * x + y * y + z * z) <= 2.1:
                    b.put(8 + x, 3 + y, 16 + z, ("moss_block", "light_blue_concrete", "stone")[(x * 2 + y + z * 3) % 3])
    b.person("smith", -8, 1, 18, "north", "Smith", "minecraft:iron_axe")
    # north side: racks of tools, metal waiting its turn, and jars
    b.sculpture("tool_rack", (-8, 1, -17), "south"); b.sculpture("tool_rack", (-12, 1, -15), "south")
    b.sculpture("shelf", (8, 1, -17), "south"); b.sculpture("shelf", (12, 1, -15), "south")
    for x, y, z, metal in ((-6, 1, -15, "waxed_copper_block"), (-6, 2, -15, "waxed_exposed_copper"), (-5, 1, -15, "raw_copper_block"),
                           (-6, 1, -16, "polished_deepslate"), (5, 1, -15, "barrel"), (6, 1, -15, "barrel"), (6, 2, -15, "barrel")):
        b.put(x, y, z, metal, **({"facing": "up", "open": False} if metal == "barrel" else {}))
    b.person("smith", -10, 1, -13, "south", None, "minecraft:iron_pickaxe")


def cells(cx, cz, r):
    n = int(r) + 1
    for x in range(-n, n + 1):
        for z in range(-n, n + 1):
            d = math.hypot(x, z)
            if d <= r:
                yield cx + x, cz + z, d, math.degrees(math.atan2(x, -z)) % 360


def polar(cx, cz, r, deg):
    a = math.radians(deg)
    return round(cx + r * math.sin(a)), round(cz - r * math.cos(a))


def lamp(b, x, y, z):
    """The violet flame used all over the hub."""
    b.put(x, y, z, GLOW, axis="y")
    b.put(x, y + 1, z, "amethyst_cluster", facing="up", waterlogged=False)


def column(b, x, z, y0, y1, shaft="polished_basalt", top="gilded_blackstone"):
    b.put(x, y0, z, "chiseled_polished_blackstone")
    b.pillar(x, y0 + 1, y1 - 1, z, shaft)
    b.put(x, y1, z, top)


def masonry(x, y, z):
    return ("deepslate_bricks", "cracked_polished_blackstone_bricks")[(x + y) % 2] if (x * 7 + y * 13 + z * 5) % 9 == 0 else BRICK


# ------------------------------------------------------------------ ground
FLOOR = {"floor": TILE, "floor2": "polished_blackstone", "hall": TILE, "hall2": "polished_deepslate", "inlay": "purpur_block",
         "gold": "bamboo_mosaic", "brass": COPPER, "wall": BRICK, "column": BRICK, "carpet": "polished_blackstone",
         "sealed": "obsidian", "mod": "gilded_blackstone", "wood": "dark_oak_planks", "crystal": "amethyst_block"}


def where(x, z):
    """Which hall a floor cell belongs to, or None on a walkway."""
    if math.hypot(x, z) <= 25.4: return "rotunda"
    if math.hypot(x, z - 44) <= 12.7: return "terrace"
    if abs(x) <= 16 and z <= -32: return "tribunal"
    if math.hypot(x - 46, z) <= 18.7: return "gates"
    if x <= -34 and abs(z) <= 13: return "market"
    if x <= -27 and -47 <= z <= -27: return "archive"
    if x <= -27 and 27 <= z <= 47: return "workshop"
    if math.hypot(x - 37, z + 37) <= 10.7: return "observatory"
    if math.hypot(x - 37, z - 37) <= 10.7: return "garden"


def ground(b):
    hub_plan.build(); hub_plan.rock()
    grid = hub_plan.grid
    solid = {p for p, m in grid.items() if m.startswith("rock") or where(*p)}
    # distance to the edge of the rock, in blocks
    dist, front, d = {}, [p for p in solid if any((p[0] + a, p[1] + c) not in solid for a, c in SIDES.values())], 1
    while front:
        for p in front:
            dist[p] = d
        d += 1
        front = list({(p[0] + a, p[1] + c) for p in front for a, c in SIDES.values()} & solid - set(dist))
    rnd = random.Random(12)
    depth = {}
    for (x, z), d in dist.items():
        bumps = 2.2 * math.sin(x * .45 + 1) * math.cos(z * .4) + 1.4 * math.sin(x * 1.1 + z * .8)
        depth[(x, z)] = max(2, round(1.45 * min(d, 17) + bumps + rnd.random() * 2))
    stone = ("blackstone", "blackstone", "deepslate", "cobbled_deepslate", "smooth_basalt")
    for (x, z), low in depth.items():
        side = min(depth.get((x + a, z + c), 0) for a, c in SIDES.values())
        for y in range(1, low + 1):
            if y > side - 1 or y >= low - 1 or y == 1:         # a shell: the middle stays hollow
                pick = stone[int((math.sin(x * .6 + y * .5) + math.cos(z * .55 - y * .3) + 2) * 1.2 + rnd.random()) % 5]
                if y >= low - 1 and rnd.random() < .05:
                    pick = rnd.choice(("amethyst_block", "crying_obsidian"))
                b.put(x, -y, z, pick, **({"axis": "y"} if pick == "deepslate" else {}))
    for (x, z), m in grid.items():
        if m.startswith("rock"):
            b.put(x, 0, z, "blackstone" if (x * 3 + z) % 4 else "cobbled_deepslate")
            if dist[(x, z)] > 1 and rnd.random() < .12 and not where(x, z):
                b.put(x, 1, z, rnd.choice(("blackstone_slab", "cobbled_deepslate_slab")), type="bottom", waterlogged=False)
        elif m in ("glow", "hot"):
            b.put(x, 0, z, GLASS if m == "glow" else "magenta_stained_glass")
            b.put(x, -1, z, GLOW, axis="y")
        else:
            b.put(x, 0, z, FLOOR[m])
            if m == "carpet":
                b.put(x, 1, z, "purple_carpet")
    # walkways: arched underneath, low walls and lamps on the sides
    for (x, z), m in grid.items():
        if where(x, z) or m.startswith("rock"):
            continue
        straight = min(abs(x), abs(z)) <= 5
        t = (max(abs(x), abs(z)) - 28.5) / 4 if straight else (math.hypot(x, z) - 31.5) / 6
        for y in range(1, 2 + round(3 * min(1, t * t))):
            b.put(x, -y, z, masonry(x, y, z))
        if m == "column":
            b.put(x, 1, z, "polished_blackstone_brick_wall")
            if (max(abs(x), abs(z)) if straight else abs(x)) % 6 == 0 and (straight or abs(x) % 6 == 0):
                b.put(x, 1, z, "chiseled_polished_blackstone")
                b.put(x, 2, z, "polished_blackstone_brick_wall")
                lamp(b, x, 3, z)


# ------------------------------------------------------------------ halls
def rotunda(b):
    """A round arcade, fallen in on the north-east side."""
    posts = [k * 11.25 for k in range(32) if k % 4]
    rnd = random.Random(5)
    fallen = lambda a, y: 58 < a < 81 and y > 4 + abs(a - 70) * .7 + rnd.random() * 2
    for x, z, d, a in cells(0, 0, 25):
        if d < 20.6:
            continue
        lo = max((p for p in posts if p <= a), default=posts[-1] - 360)
        hi = min((p for p in posts if p > a), default=posts[0] + 360)
        t = abs(2 * (a - lo) / (hi - lo) - 1)                    # 1 at a column, 0 mid-arch
        near = min(a - lo, hi - a) * math.radians(1) * d         # blocks to the nearest column
        wide = hi - lo > 12
        top = 8 + (4 if wide else 2) * math.sqrt(1 - t * t)
        if 20.8 <= d <= 23.4:
            for y in range(1, 15):
                pier = near <= .8 and d <= 22.6
                if (y <= top and not pier) or fallen(a, y):
                    continue
                if pier and y < 8:
                    b.put(x, y, z, "chiseled_polished_blackstone" if y in (1, 7) else "polished_basalt" if d < 21.7 else "purpur_pillar",
                          **({"axis": "y"} if 1 < y < 7 else {}))
                elif y == 14:
                    b.put(x, y, z, "bamboo_mosaic" if d > 22.5 or d < 21.7 else TILE)
                else:
                    b.put(x, y, z, "gilded_blackstone" if y == 8 and pier else COPPER if y == 13 else masonry(x, y, z))
        if 23.4 < d <= 24.7 and not wide:
            b.put(x, 1, z, "polished_blackstone_brick_wall")
    for k, a in enumerate(posts):                               # flames over the columns
        if not 55 < a < 84:
            x, z = polar(0, 0, 22, a)
            b.put(x, 15, z, "chiseled_polished_blackstone"); lamp(b, x, 16, z)
    for a, r, y in ((66, 28, 3), (72, 30, 6), (62, 31, 8), (75, 27, 9), (69, 33, 11)):     # pieces still hanging in the air
        x, z = polar(0, 0, r, a)
        for dx in range(rnd.randint(1, 3)):
            for dy in range(rnd.randint(1, 2)):
                b.put(x + dx, y + dy, z, masonry(x + dx, y, z))
        b.put(x, y + 2, z, "bamboo_mosaic_slab", type="bottom", waterlogged=False)


def low_ring(b, cx, cz, r, gaps, h=2):
    for x, z, d, a in cells(cx, cz, r + .6):
        if d > r - .6 and not any(lo <= a <= hi for lo, hi in gaps):
            for y in range(1, h):
                b.put(x, y, z, masonry(x, y, z))
            b.put(x, h, z, "polished_blackstone_brick_wall")


def terrace(b):
    low_ring(b, 0, 44, 12, ((0, 23), (337, 360), (164, 196)))
    for a in (50, 90, 130, 230, 270, 310):
        x, z = polar(0, 44, 10, a)
        column(b, x, z, 1, 6); lamp(b, x, 7, z)
        for side, (dx, dz) in SIDES.items():
            b.stair(x + dx, 6, z + dz, GOLD_STAIR, BACK[side], "top")
    # behind the landing spot: the way home, before a painted view of the refuge
    for x in range(-17, 17):
        for z in range(53, 59):
            if (x, 0, z) not in b.blocks or z == 58:
                b.put(x, 0, z, TILE if z < 58 else BRICK)
            for y in range(1, 3 + (z * 3 + x * 5) % 3 + (17 - abs(x)) // 3):
                if (x, -y, z) not in b.blocks:
                    b.put(x, -y, z, "blackstone" if (x + y + z) % 3 else "cobbled_deepslate")
        for y in range(1, 18):
            b.put(x, y, 58, COPPER if y == 16 else "bamboo_mosaic" if y == 17 else masonry(x, y, 58))
    for x in (-17, 16):
        for y in range(1, 17):
            b.put(x, y, 57, "chiseled_polished_blackstone" if y in (1, 16) else "purpur_pillar", **({} if y in (1, 16) else {"axis": "y"}))
        b.put(x, 17, 57, "chiseled_polished_blackstone"); lamp(b, x, 18, 57)
        b.sculpture("brazier", (x + (2 if x < 0 else -2), 1, 55))
    b.painting("backdrop_right", -16, 1, 57, "north"); b.painting("backdrop_left", 0, 1, 57, "north")
    for x in range(-15, 16, 5):                                  # hidden lamps, so the picture is lit at night
        b.put(x, 0, 56, GLOW, axis="y")
    b.sculpture("return_portal", (0, 5, 55), "north", floor=1)   # sunk, so its rift starts at the floor and can be walked into
    for x in range(-2, 3):
        for z in (54, 55, 56):
            b.put(x, 0, z, "bamboo_mosaic" if z == 55 else COPPER)
    b.label(.5, 12.7, 53.4, "Return Portal", "Back to your island", 2)
    b.person("herald", 5, 1, 42, "west", "Herald")
    b.sculpture("bench", (-9, 1, 46), "east"); b.sculpture("bench", (9, 1, 46), "west")
    b.person("exile_wine", -6, 1, 47, "east"); b.person("exile", 3, 1, 36, "north")


def tribunal(b):
    H = 14
    inside = lambda x, z: abs(x) <= 15 and z > -48 and z < -32 or math.hypot(x, z + 48) <= 15.2 and z <= -48
    for x in range(-17, 18):
        for z in range(-65, -31):
            d = math.hypot(x, z + 48)
            if not (abs(x) <= 16 and z <= -32 and (z >= -48 or d <= 16.6)) or inside(x, z):
                continue
            along = z if z > -48 else math.degrees(math.atan2(x, -(z + 48))) / 3.6
            bay = (along + 48) % 5 if z > -48 else (along + 2.5) % 5
            for y in range(1, H + 1):
                window = 1 <= bay < 4 and 4 <= y <= 9 and z != -32 or 2 <= bay < 3 and y == 10 and z != -32
                b.put(x, y, z, GLASS if window else COPPER if y == H else "purpur_pillar" if bay < 1 and z != -32 else masonry(x, y, z),
                      **({"axis": "y"} if y != H and not window and bay < 1 and z != -32 else {}))
    # half dome over the thrones, with gold ribs
    for x in range(-18, 19):
        for z in range(-66, -46):
            for y in range(H + 1, H + 18):
                d = math.sqrt(x * x + (z + 48) ** 2 + (y - H) ** 2)
                if 15.3 < d <= 16.7 and z <= -47:
                    a = math.degrees(math.atan2(x, -(z + 48))) if z < -48 else 90 * (1 if x > 0 else -1)
                    rib = min((a + 90) % 22.5, 22.5 - (a + 90) % 22.5) * math.radians(1) * math.hypot(x, z + 48) < .7
                    b.put(x, y, z, "bamboo_mosaic" if rib or z == -47 else TILE)
    for y in range(H + 16, H + 20):
        b.put(0, y, -49, "polished_basalt", axis="y")
    lamp(b, 0, H + 20, -49)
    # front: columns, beam and gable with a violet triangle
    for x in range(-16, 17):
        for y in range(1, H + 1):
            if abs(x) <= 3 and y <= 9 or abs(x) <= 2 and y == 10 or abs(x) <= 1 and y == 11:
                b.cut(x, y, -32)
    b.put(0, 11, -32, "gilded_blackstone")
    for x in range(-17, 18):
        for z in (-31, -32, -33):
            b.put(x, H, z, COPPER)
        b.stair(x, H - 1, -31, GOLD_STAIR, "north", "top")
        top = H + 1 + (17 - abs(x)) // 2
        for y in range(H + 1, top + 1):
            tri = y >= H + 3 and abs(x) <= (H + 8 - y) and y <= H + 7
            line = tri and (y == H + 3 or abs(x) == H + 8 - y)
            b.put(x, y, -32, GLOW if line else masonry(x, y, 0), **({"axis": "y"} if line else {}))
        b.stair(x, top + 1, -32, GOLD_STAIR, "east" if x < 0 else "west") if x and abs(x) % 2 else b.slab(x, top + 1, -32, "bamboo_mosaic_slab")
    for x in (-15, -10, -5, 5, 10, 15):
        for y in range(1, H - 1):
            b.put(x, y, -31, "chiseled_polished_blackstone" if y in (1, H - 2) else "polished_basalt", **({} if y in (1, H - 2) else {"axis": "y"}))
        b.put(x, 0, -31, BRICK); b.put(x, -1, -31, BRICK)
    for z in (-35, -39, -43, -47):                              # nave
        for x in (-12, 12):
            column(b, x, z, 1, 8); lamp(b, x, 9, z)
            for side, (dx, dz) in SIDES.items():
                b.stair(x + dx, 8, z + dz, GOLD_STAIR, BACK[side], "top")
            b.cut(x + (1 if x > 0 else -1), 1, z)
    for tx, tz, h in ((-9, -53, 4), (9, -53, 4), (0, -57, 7)):
        judge(b, tx, tz, h)
    # the middle of the hall: the seal the team arrives on, under a ring of flames
    for x in range(-5, 6):
        for z in range(-47, -36):
            if math.hypot(x, z + 42) <= 5.5:
                b.put(x, 0, z, "polished_blackstone"); b.cut(x, 1, z)
    b.sculpture("tribunal_seal", (0, 1, -42))
    b.label(.5, 3.4, -41.5, "Seal of Judgement", "Prestige", 1.4)
    for x in range(-15, 16):
        b.put(x, H, -42, "polished_basalt", axis="x")
    for x, z in ((0, -45), (-3, -40), (3, -40), (0, -42)):
        if z != -42:
            for dx in (-1, 0, 1):
                b.put(x + dx, H, z, COPPER)
        for y in range(11, H):
            b.put(x, y, z, "chain", axis="y", waterlogged=False)
    for x in (-3, 3):
        b.put(x, H, -41, COPPER)
    for z in (-43, -44):
        b.put(0, H, z, COPPER)
    b.sculpture("chandelier", (0, 10, -42))
    for x in (-7, 7):
        for z in (-49, -36):
            b.sculpture("brazier", (x, 1, z))
        b.person("guard", x // 2 if x < 0 else 4, 1, -49, "south", None, "minecraft:golden_sword")
    for s, look in ((-1, "east"), (1, "west")):                  # benches for the onlookers
        for z in (-45, -41, -37):
            b.sculpture("bench", (9 * s, 1, z), look)
        b.person(("exile_grey", "exile")[s > 0], 10 * s, 1, -43, look); b.person(("exile", "exile_wine")[s > 0], 10 * s, 1, -39, look)
        for z in range(-47, -34):                                # portraits in place of two windows a side
            if (z + 48) % 5 in (1, 2, 3) and (z + 48) // 5 != 1:
                for y in range(3, 12):
                    b.put(16 * s, y, z, masonry(16, y, z))
    b.painting("judge_left", 15, 4, -47, "west"); b.painting("judge_right", 15, 4, -37, "west")
    b.painting("judge_middle", -15, 4, -47, "east"); b.painting("crystals", -15, 5, -37, "east")
    b.painting("tribunal", 5, 3, -33, "north"); b.painting("arena", -12, 3, -33, "north")


def judge(b, tx, tz, h):
    """One of the Triumvirate: a robed stone figure in a gold mask on a high throne, violet fire below."""
    for x in range(-3, 4):
        for z in range(-2, 4):
            b.cut(tx + x, 1, tz + z)
            for y in range(1, h + 1):
                b.put(tx + x, y, tz + z, "chiseled_polished_blackstone" if abs(x) == 3 and z == 3 and y in (1, h) else masonry(x, y, z))
            b.put(tx + x, h, tz + z, "polished_blackstone")
        b.stair(tx + x, h, tz + 3, GOLD_STAIR, "north", "top")
    for x in (-1, 0, 1):
        for y in range(2, h):
            b.put(tx + x, y, tz + 3, "magenta_stained_glass" if x == 0 else GLASS)
            b.put(tx + x, y, tz + 2, GLOW, axis="y")
    p = lambda x, y, z, block, **k: b.put(tx + x, h + y, tz + z, block, **k)
    for y in range(1, 12):                                      # throne back
        w = 2 if y < 9 else 11 - y
        for x in range(-w, w + 1):
            p(x, y, -2, "gold_block" if abs(x) == w and y != 1 else "obsidian")
    p(0, 12, -2, "lightning_rod", facing="up", powered=False, waterlogged=False)
    p(0, 10, -2, GLOW, axis="y")
    b.sculpture("judge", (tx, h + 1, tz + 1), "south")


def gates(b):
    """Nine gates in a horseshoe wall, three to a side. The five at the far end are open, the other four sealed.

    The mod opens the middle one on each side wall when its island is bought: BOUGHT_GATES in hub/Hub.java."""
    cx, cz = 46, 0
    for x, z, d, a in cells(cx, cz, 18.7):
        a = (a + 90) % 360 - 90                                 # -90 at the way in, 90 at the far end
        walled = -46 <= a <= 226
        if d > 17.3 and not walled and not 255 < a % 360 < 285:
            for y in range(1, 4):
                b.put(x, y, z, masonry(x, y, z) if y < 3 else "polished_blackstone_brick_wall")
        if not walled or not 15.2 <= d < 18.1:
            continue
        for y in range(1, 14):
            if y == 13:
                b.put(x, y, z, "bamboo_mosaic" if d < 15.9 or d > 17.6 else TILE)
            else:
                b.put(x, y, z, COPPER if y == 12 else masonry(x, y, z))
    for a in range(-42, 224, 24):
        x, z = polar(cx, cz, 16.6, a)
        b.put(x, 14, z, "chiseled_polished_blackstone"); lamp(b, x, 15, z)
    for facing, (fx, fz) in (("west", (-1, 0)), ("south", (0, 1)), ("north", (0, -1))):
        for side in (-8, 0, 8):
            back = 14 if side == 0 else 12
            gx, gz = cx - fx * back + abs(fz) * side, cz - fz * back + abs(fx) * side
            for u in range(-3, 4):                              # clear the wall in front, close it behind
                for y in range(1, 12):
                    for w in range(1, 4):
                        b.cut(gx + fx * w + abs(fz) * u, y, gz + fz * w + abs(fx) * u)
                    x, z = gx - fx * 2 + abs(fz) * u, gz - fz * 2 + abs(fx) * u
                    if not b.name(x, y, z) and y < 9:
                        b.put(x, y, z, masonry(x, y, z))
            is_open = facing == "west" or side == 8
            b.sculpture("island_gate" if is_open else "sealed_gate", (gx, 1, gz), facing)
            # the island's picture over its gate, and the name in front
            name, picture = ISLAND_GATES.get((facing, side), ("Sealed Gate", "sigil"))
            ax, az = abs(fz), abs(fx)
            for y in range(11, 18):
                for u in range(-3, 4):
                    rim = abs(u) == 3 or y in (11, 17)
                    b.put(gx - fx + ax * u, y, gz - fz + az * u, masonry(u, y, gx))
                    if rim:
                        b.put(gx + ax * u, y, gz + az * u, "bamboo_mosaic" if y in (11, 17) else COPPER)
                    else:
                        b.cut(gx + ax * u, y, gz + az * u)
                    for w in range(1, 4):
                        b.cut(gx + fx * w + ax * u, y, gz + fz * w + az * u)
            b.painting(picture, gx - 2 * ax, 12, gz - 2 * az, facing)
            b.label(gx + .5 + fx * 1.6, 4.2, gz + .5 + fz * 1.6, name, "Island gate" if is_open else "Not yet unlocked")
    b.person("gatekeeper", 41, 1, -5, "west", "Gatekeeper")
    b.person("exile_grey", 47, 1, 7, "east"); b.person("exile", 51, 1, -7, "east")
    for z in (-7, 7):
        b.sculpture("bench", (39, 1, z), "east")
    # a small world hanging over the middle, in a tilted ring, above a ring of travel machinery
    for x in range(-9, 10):
        for y in range(-9, 10):
            for z in range(-9, 10):
                d = math.sqrt(x * x + y * y + z * z)
                tilt = y - .45 * x - .25 * z
                if d <= 4.3:
                    if d > 3.3:
                        land = math.sin(x * 1.1 + 1) + math.cos(z * 1.2 + y * .7) > .55
                        b.put(cx + x, 10 + y, cz + z, "amethyst_block" if land else "magenta_stained_glass" if y % 2 else GLASS)
                    elif d <= 2.6:
                        b.put(cx + x, 10 + y, cz + z, GLOW, axis="y")
                elif 6.4 < d <= 7.6 and abs(tilt) < .62:
                    b.put(cx + x, 10 + y, cz + z, "bamboo_mosaic" if (x + z) % 4 else COPPER)
    for x, z, d, a in cells(cx, cz, 3.4):
        b.put(x, 1, z, "polished_blackstone" if d < 2.6 else "chiseled_polished_blackstone")
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        b.mod(cx + x, 2, cz + z, "mekanism:teleporter_frame")
    b.mod(cx, 2, cz, "rftoolsdim:dimension_builder")
    b.mod(cx, 3, cz, "mekanism:structural_glass")
    for a in range(45, 360, 90):
        x, z = polar(cx, cz, 9, a)
        b.put(x, 1, z, "chiseled_polished_blackstone")
        for y in (2, 3, 4):
            b.mod(x, y, z, "ae2:spatial_pylon")
        lamp(b, x, 5, z)


def market(b):
    x0, x1, z0, z1 = -62, -34, -13, 13
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x not in (x0, x1) and z not in (z0, z1):
                continue
            along = x - x0 if z in (z0, z1) else z - z0 + 1
            pier = along % 7 in (0, 6) if z in (z0, z1) else along % 7 in (0, 1) and abs(z) > 3
            if x == x1 and abs(z) <= 3:
                continue
            for y in range(1, 8):
                if pier or y == 1 or y == 7 or y == 6 and along % 7 in (1, 5, 2):
                    b.put(x, y, z, COPPER if y == 7 else "polished_blackstone_brick_wall" if y == 1 and not pier else masonry(x, y, z))
    for z in range(z0, z1 + 1):
        b.put(x1, 7, z, COPPER); b.put(x1, 8, z, "bamboo_mosaic_slab", type="bottom", waterlogged=False)
        b.put(x0, 8, z, "bamboo_mosaic_slab", type="bottom", waterlogged=False)
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            b.put(x, 8, z, "bamboo_mosaic_slab", type="bottom", waterlogged=False)
    for z in (-4, 4):
        for y in range(1, 7):
            b.put(x1, y, z, "chiseled_polished_blackstone" if y in (1, 6) else "polished_basalt", **({} if y in (1, 6) else {"axis": "y"}))
        lamp(b, x1, 9, z); b.put(x1, 8, z, "chiseled_polished_blackstone")
    goods = [("hay_block", "melon", "pumpkin"), ("raw_iron_block", "raw_copper_block", "iron_block"),        # survival, metals
             ("bone_block", "slime_block", "honeycomb_block"), ("nether_wart_block", "shroomlight", "netherrack"),   # mobs, nether
             ("end_stone", "purpur_block", "end_stone_bricks"), ("obsidian", "crying_obsidian", "soul_sand")]        # the End, bosses
    n = 0
    for x in (-51, -44, -37):
        for s in (-1, 1):
            stall(b, x, s, goods[n], n); n += 1
    # the Transmutation Lab: a bench under a canopy, and a great seal on the wall behind
    b.sculpture("coin_counter", (-55, 1, 0), "east")
    for z in (-1, 0, 1):                                         # a step, so they can be seen and clicked over the counter
        b.put(-57, 1, z, "polished_blackstone_brick_slab", type="bottom", waterlogged=False)
    b.person("quartermaster", -56.75, 1.5, 0, "east", "Quartermaster")
    b.label(-53.5, 5.4, .5, "Transmutation Lab", "Talk to the Quartermaster", 1.5)
    for z in (-3, 3):
        b.sculpture("shelf", (-60, 1, z), "east")
        b.put(-57, 1, z, "enchanting_table"); b.put(-57, 1, z + z // 3, "water_cauldron", level=3)
    for z in (-5, 5):
        for x in (-59, -55):
            b.put(x, 1, z, "chiseled_polished_blackstone"); b.pillar(x, 2, 6, z, "polished_basalt")
    for z in range(-6, 7):
        for x in range(-60, -53):
            b.put(x, 7 if x > -57 else 8, z, "purple_wool" if (z // 2) % 2 else "magenta_wool")
    for dy in range(-5, 6):
        for dz in range(-5, 6):
            d = math.hypot(dy, dz)
            if d <= 5.2:
                mark = d <= 3 and (abs(dz) + abs(dy) in (2, 3))
                b.put(x0, 13 + dy, dz, COPPER if 3.6 > d or mark else "bamboo_mosaic")
                if mark:
                    b.put(x0 + 1, 13 + dy, dz, "bamboo_mosaic")
    # striped cloth hung from a ridge beam down to both walls, with lanterns under it
    for x in range(x0 + 1, x1 + 1):
        b.put(x, 14, 0, "polished_basalt", axis="x")
        if x < -53:
            continue
        for z in range(z0, z1 + 1):
            y = 9 + round((13 - abs(z)) * 5 / 13)
            if z:
                b.put(x, min(y, 13), z, ("magenta_wool", "purple_wool", "purple_wool", "purple_wool", "magenta_wool", "yellow_terracotta", "yellow_terracotta")[(x - x0) % 7])
        if (x - x0) % 7 == 2:
            for z in (-6, 6):
                b.put(x, 10, z, "chain", axis="y", waterlogged=False); b.put(x, 9, z, "lantern", hanging=True, waterlogged=False)
    for x in (x0, x1):
        for z in (-1, 0, 1):
            for y in range(8 if x == x1 else 19, 15 if x == x1 else 19):
                b.put(x, y, z, "polished_basalt" if z == 0 else "purpur_pillar", axis="y") if abs(z) == 0 or y < 12 else None
    # the middle: the great seal turning over a basin of light
    cx = -47
    for x, z, d, a in cells(cx, 0, 2.6):
        b.put(x, 1, z, "polished_blackstone" if d > 1.9 else GLOW, **({} if d > 1.9 else {"axis": "y"}))
        b.slab(x, 2, z, "bamboo_mosaic_slab") if d > 1.9 else b.put(x, 2, z, GLASS)
    b.mover("great_coin", cx, 9, 0)
    for x, z in ((-51, 4), (-43, 4), (-51, -4), (-43, -4)):
        b.sculpture("brazier", (x, 1, z))
    # goods stacked between the stalls, and solid walls with pictures at the shop's end
    for x in (-48, -40):
        for s in (-1, 1):
            b.put(x, 1, 11 * s, "barrel", facing="up", open=False); b.put(x, 2, 11 * s, "barrel", facing="north", open=False)
            b.put(x + 1, 1, 11 * s, "barrel", facing="up", open=False); b.put(x, 1, 10 * s, "decorated_pot", facing="north", cracked=False, waterlogged=False)
    for z in range(-12, 13):
        for y in range(1, 7):
            b.put(x0, y, z, masonry(x0, y, z))
    b.painting("sigil_small", x0 + 1, 3, -1, "east")
    b.painting("harbour", x0 + 1, 2, -11, "east"); b.painting("airship", x0 + 1, 2, 7, "east")
    b.person("exile", -44, 1, 2, "west"); b.person("exile_wine", -40, 1, -3, "north"); b.person("exile_grey", -50, 1, 3, "west")


def stall(b, cx, s, goods, n):
    front, back = 8 * s, 12 * s
    for x in range(cx - 2, cx + 3):
        for z in range(min(front, back), max(front, back) + 1):
            rim = abs(x - cx) == 2 or z in (front, back)
            if rim and z != back:
                b.put(x, 1, z, "barrel" if (x + z) % 3 == 0 else "dark_oak_planks", **({"facing": "up", "open": False} if (x + z) % 3 == 0 else {}))
            h = 5 - (abs(z - front) < 1)
            b.put(x, h, z, ("purple_wool", "magenta_wool", "light_gray_wool")[n % 2] if (x - cx) % 2 else "yellow_terracotta" if n % 3 == 0 else "black_wool")
    for x in (cx - 2, cx + 2):
        for z in (front, back):
            for y in range(1, 5 - (z == front)):
                b.put(x, y, z, "polished_blackstone_brick_wall")
    for i, g in enumerate(goods):
        b.put(cx - 1 + i, 2, front, g, **({"axis": "y"} if g in ("hay_block", "bone_block") else {}))
    b.sculpture("shelf", (cx, 1, 11 * s), "north" if s > 0 else "south")
    b.person("merchant", cx, 1, 10 * s, "north" if s > 0 else "south", ("Provisions", "Metals", "Monster Parts", "Nether Goods", "End Goods", "Trophies")[n])
    b.put(cx, 4, 10 * s, "lantern", hanging=True, waterlogged=False)


def square_walls(b, cx, cz, r, h, door):
    """Four walls with pilasters and round windows. door is the corner that faces the furnace."""
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            if max(abs(x), abs(z)) != r:
                continue
            i = x if abs(z) == r else z
            opening = x * door[0] >= r - 4 and z * door[1] >= r - 4
            for y in range(1, h + 1):
                if opening and y <= 5:
                    continue
                win = abs(abs(i) - 4) <= 1 and 3 <= y <= 7 and not opening
                pil = i % 8 == 0 or abs(i) == r
                b.put(cx + x, y, cz + z, COPPER if y == h else GLASS if win else "polished_basalt" if pil and y not in (1, h - 1) else
                      "chiseled_polished_blackstone" if pil else masonry(x, y, z), **({"axis": "y"} if pil and not win and y not in (1, h - 1, h) else {}))
            b.slab(cx + x, h + 1, cz + z, "bamboo_mosaic_slab")


def archive(b):
    """A domed library around a humming core."""
    cx, cz, r = -37, -37, 10
    square_walls(b, cx, cz, r, 10, (1, 1))
    for x in range(-r, r + 1):
        for z in range(-r, r + 1):
            d = math.hypot(x, z)
            if d > 8.6:
                b.put(cx + x, 11, cz + z, TILE)
            if 8.6 < d <= 9.9:
                for y in (12, 13, 14):
                    a = math.degrees(math.atan2(x, z)) % 30
                    b.put(cx + x, y, cz + z, GLASS if 10 < a < 20 else masonry(x, y, z))
                b.put(cx + x, 15, cz + z, "bamboo_mosaic")
            for y in range(0, 11):
                q = math.sqrt(d * d + (y * 1.05) ** 2)
                if 8.7 < q <= 9.9:
                    a = math.degrees(math.atan2(x, z)) % 45
                    rib = min(a, 45 - a) * math.radians(1) * d < .7
                    b.put(cx + x, 16 + y, cz + z, "bamboo_mosaic" if rib else TILE)
    for x, z in octagon(2):
        b.put(cx + x, 25, cz + z, COPPER)
        if abs(x) + abs(z) == 2 and abs(x) != 1 or abs(x) == abs(z) == 1:
            b.pillar(cx + x, 26, 28, cz + z, "polished_basalt")
        b.put(cx + x, 29, cz + z, "bamboo_mosaic")
    b.put(cx, 26, cz, GLOW, axis="y"); b.put(cx, 30, cz, "chiseled_polished_blackstone"); lamp(b, cx, 31, cz)
    for z in (-44, -40, -36, -32):                               # book stacks
        for x in range(-45, -39):
            for y in range(1, 5):
                if y in (2, 4) and x % 2:
                    b.put(x, y, z, "chiseled_bookshelf", facing="south", **{f"slot_{i}_occupied": (x + i + y) % 3 > 0 for i in range(6)})
                else:
                    b.put(x, y, z, "bookshelf")
            b.slab(x, 5, z, "dark_oak_slab")
        b.put(-39, 1, z, "chiseled_polished_blackstone"); lamp(b, -39, 2, z)
    for x in (-36, -32):
        for z in range(-45, -40):
            for y in range(1, 5):
                b.put(x, y, z, "bookshelf")
            b.slab(x, 5, z, "dark_oak_slab")
    for x in range(-35, -31):                                    # the core
        for z in range(-38, -34):
            rim = x in (-35, -32) or z in (-38, -35)
            corner = x in (-35, -32) and z in (-38, -35)
            for y in range(1, 6):
                if corner:
                    b.mod(x, y, z, "ae2:controller")
                elif rim and y in (1, 5):
                    b.mod(x, y, z, "ae2:fluix_block")
                elif rim:
                    b.mod(x, y, z, "ae2:quartz_vibrant_glass")
                else:
                    b.put(x, y, z, GLOW, axis="y")
    for x in (-45, -44):
        for y in (1, 2):
            b.mod(x, y, -29, "create:item_vault", axis="x", large=False)
    b.put(-34, 1, -31, "lectern", facing="east", has_book=False, powered=False)
    b.painting("library", -46, 5, -39, "east"); b.painting("stranded", -39, 5, -46, "south")
    b.person("archivist", -35, 1, -31, "east", "Archivist"); b.person("exile_grey", -37, 1, -40, "west")
    for x, z in ((-29, -41), (-41, -29)):
        b.sculpture("brazier", (x, 1, z))


def flat_cog(b, cx, y, cz, r, teeth):
    for dx in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            d, a = math.hypot(dx, dz), math.degrees(math.atan2(dx, dz)) % (360 / teeth)
            spoke = d < r and (dx == 0 or dz == 0)
            if abs(d - r + .3) <= .5 or spoke or r + .2 < d <= r + 1.2 and min(a, 360 / teeth - a) < 9:
                b.put(cx + dx, y, cz + dz, "waxed_cut_copper" if spoke else COPPER)
    b.put(cx, y, cz, "bamboo_mosaic")


def workshop(b):
    cx, cz, r = -37, 37, 10
    square_walls(b, cx, cz, r, 9, (1, -1))
    for z in (31, 35, 39, 43):                                   # girders across the open roof
        for x in range(cx - r + 1, cx + r):
            b.mod(x, 9, z, "create:metal_girder", axis="x")
        for x in (cx - 5, cx + 5):
            b.put(x, 8, z, "chain", axis="y", waterlogged=False)
            b.put(x, 7, z, "lantern", hanging=True, waterlogged=False)
    flat_cog(b, -41, 4, 41, 4, 12); flat_cog(b, -34, 4, 42, 2, 8); flat_cog(b, -41, 7, 41, 2, 8)
    for y in range(1, 9):
        b.mod(-41, y, 41, "create:shaft", axis="y") if y not in (4, 7) else None
        b.mod(-34, y, 42, "create:shaft", axis="y") if y != 4 and y < 7 else None
    for x, z in ((-41, 41), (-34, 42)):
        b.mod(x, 1, z, "create:brass_casing")
        for dx, dz in SIDES.values():
            b.mod(x + dx, 1, z + dz, "create:andesite_casing")
    for x in range(-45, -41):                                    # boiler and chimney
        for z in range(30, 34):
            corner = x in (-45, -42) and z in (30, 33)
            for y in range(1, 6):
                if corner:
                    b.mod(x, y, z, "create:brass_casing")
                elif y == 1 and z == 33:
                    b.put(x, y, z, "blast_furnace", facing="south", lit=True)
                else:
                    b.mod(x, y, z, "create:copper_casing")
            b.put(x, 6, z, COPPER)
    for y in range(7, 21):
        for x in range(-45, -41):
            for z in range(30, 34):
                if (x in (-45, -42)) != (z in (30, 33)):
                    b.put(x, y, z, COPPER if y in (12, 20) else masonry(x, y, z))
    for x in (-44, -43):
        for z in (31, 32):
            b.put(x, 19, z, GLOW, axis="y")
            b.put(x, 20, z, "campfire", facing="north", lit=True, signal_fire=False, waterlogged=False)
    for x in range(-41, -34):                                    # pipe to the tank
        b.put(x, 3, 31, "purpur_pillar" if x % 3 else "waxed_exposed_copper", **({"axis": "x"} if x % 3 else {}))
    for x in range(-35, -32):
        for z in range(30, 33):
            for y in range(1, 5):
                b.mod(x, y, z, "create:fluid_tank")
            b.put(x, 5, z, COPPER)
    for x, z in ((-45, 37), (-45, 38), (-30, 45), (-31, 45)):
        b.put(x, 1, z, "smithing_table" if x == -45 else "crafting_table")
    b.mod(-45, 1, 36, "create:rose_quartz_lamp")
    b.painting("cogs", -39, 5, 46, "north")
    b.painting("laboratory", -39, 4, 28, "south")
    b.sculpture("tool_rack", (-28, 1, 41), "west"); b.sculpture("tool_rack", (-34, 1, 45), "north")
    b.sculpture("shelf", (-40, 1, 45), "north"); b.sculpture("bench", (-33, 1, 41), "west")
    for x, y, z, what in ((-29, 1, 38, "waxed_copper_block"), (-29, 2, 38, "waxed_exposed_cut_copper"), (-29, 1, 37, "raw_iron_block"),
                          (-30, 1, 38, "smithing_table"), (-44, 1, 38, "raw_copper_block"), (-44, 1, 39, "waxed_copper_block")):
        if b.name(x, y, z) == "":
            b.put(x, y, z, what)
    b.sculpture("brazier", (-36, 1, 34), over=False)
    b.person("exile_wine", -36, 1, 43, "south", None, "minecraft:copper_ingot")
    b.person("smith", -30, 1, 40, "west", "Machinist", "minecraft:iron_shovel")


def observatory(b):
    """The Orrery of Worlds: a turning model of every world the team has made, with star charts around it."""
    cx, cz = 37, -37
    low_ring(b, cx, cz, 10, ((205, 245),), 1)
    b.sculpture("orrery", (cx, 1, cz))
    for y, ring in enumerate(("orbit_outer", "orbit_inner", "orbit_middle"), 8):   # all three sit unseen inside the sun
        b.mover(ring, cx, y, cz)
    for u in range(5, 12):                                       # floor for the corner the charts stand in
        for v in range(5, 12):
            if (cx + u, 0, cz - v) not in b.blocks:
                b.put(cx + u, 0, cz - v, TILE)
            for y in range(1, 9 - (u + v) // 4):
                if (cx + u, -y, cz - v) not in b.blocks:
                    b.put(cx + u, -y, cz - v, "blackstone" if (u + v + y) % 3 else "cobbled_deepslate")
            for y in range(1, 4):
                b.cut(cx + u, y, cz - v)
    for u in range(-5, 12):                                       # two walls of charts on the far sides
        for y in range(0, 12):
            edge_ = u in (-5, 4, 11)
            block = "bamboo_mosaic" if y == 11 else COPPER if y == 10 else "chiseled_polished_blackstone" if edge_ and y in (1, 9) else masonry(u, y, 3)
            b.put(cx + u, y, cz - 11, block); b.put(cx + 11, y, cz - u, block)
        b.put(cx + min(u, 10), 0, cz - 10, TILE); b.put(cx + 10, 0, cz - min(u, 10), TILE)
        for y in range(1, 4):
            b.cut(cx + min(u, 10), y, cz - 10); b.cut(cx + 10, y, cz - min(u, 10))
            b.put(cx + u, -y, cz - 11, "blackstone"); b.put(cx + 11, -y, cz - u, "blackstone")
    b.painting("worlds", cx - 4, 1, cz - 10, "south"); b.painting("heavens", cx + 10, 2, cz - 3, "west")
    b.painting("sigil_small", cx + 6, 3, cz - 10, "south"); b.painting("sigil_small", cx + 10, 3, cz - 8, "west")
    # a pedestal for each world, finished island and ending; the mod draws what the viewer's team has on it
    stands = [polar(cx, cz, 6, 22.5 + 45 * i) for i in range(5, 13)]
    stands += [(cx + x, cz + z) for x, z in ((9, -1), (9, -3), (9, -5), (9, -7), (8, -9), (6, -9), (4, -9), (2, -9))]
    stands += [polar(cx, cz, 9, a) for a in (195, 255)]          # the two endings, either side of the way in
    for i, (x, z) in enumerate(stands):
        b.sculpture("world_pedestal", (x, 1, z))
        b.set(x, 2, z, "alekseysprestige:world_stand", index=i)
        b.nbt[(x, 2, z)] = {"id": "alekseysprestige:world_stand"}
    b.label(cx + 8.4, 5.4, cz - 7.4, "Finished Islands", "One for each island you prestige from", 1.1)
    for a in (105, 330):
        x, z = polar(cx, cz, 8, a)
        b.sculpture("brazier", (x, 1, z))
    b.sculpture("bench", (cx - 5, 1, cz + 6), "north")
    b.label(cx - 3.5, 4.2, cz + 5.5, "Orrery of Worlds", "Right click a world to visit it", 1.4)
    b.person("stargazer", cx - 7, 1, cz + 4, "west", "Stargazer", "minecraft:spyglass")
    b.person("exile_wine", cx + 5, 1, cz + 5, "north")


def garden(b):
    cx, cz = 37, 37
    rnd = random.Random(3)
    spots = [(cx, cz, 12, 2.3)] + [(x, z, 0, 0) for (x, z), m in hub_plan.grid.items()
                                   if m == "crystal" and math.hypot(x - cx, z - cz) > 3]
    for x, z, h, w in spots:
        h, w = h or rnd.randint(2, 6), w or 1.1
        lx, lz = (x - cx) * .045, (z - cz) * .045                  # lean outwards
        for y in range(0, h):
            rad = w * (1 - y / h) ** .7
            for dx in range(-3, 4):
                for dz in range(-3, 4):
                    if math.hypot(dx, dz) <= rad:
                        q = rnd.random()
                        px, pz = round(x + dx + lx * y), round(z + dz + lz * y)
                        b.put(px, y + 1, pz, GLASS if q < .3 else "magenta_stained_glass" if q < .4 else "amethyst_block")
        if h > 6:
            b.pillar(x, 1, h - 3, z, "pearlescent_froglight")
        b.put(round(x + lx * h), h + 1, round(z + lz * h), "amethyst_cluster", facing="up", waterlogged=False)
    for x, z, d, a in cells(cx, cz, 10):
        if d > 3 and b.name(x, 1, z) == "" and rnd.random() < .1 and not 290 < a < 340:
            b.put(x, 1, z, rnd.choice(("amethyst_cluster", "large_amethyst_bud", "medium_amethyst_bud")), facing="up", waterlogged=False)
    for a, h in ((285, 7), (345, 4), (60, 3), (150, 5), (210, 2)):    # broken columns
        x, z = polar(cx, cz, 8, a)
        for y in range(1, h + 1):
            b.put(x, y, z, "chiseled_polished_blackstone" if y == 1 else "purpur_pillar", **({} if y == 1 else {"axis": "y"}))
    b.person("gardener", 32, 1, 33, "west", "Gardener", "minecraft:shears")


def hub():
    b = Build()
    ground(b)
    for part in (rotunda, terrace, tribunal, gates, market, archive, workshop, observatory, garden, forge, yard):
        part(b)
    b.connect()
    return b


if __name__ == "__main__":
    b = hub()
    mn, nbt = b.structure()
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2] / (
        "custom-mods/alekseysprestige/src/main/resources/data/alekseysprestige/structure/hub.nbt")
    out.parent.mkdir(parents=True, exist_ok=True)
    write_nbt(out, nbt)
    print("corner", mn, "size", [int(v) for v in nbt["size"]], len(b.blocks), "blocks", out.stat().st_size, "bytes")
