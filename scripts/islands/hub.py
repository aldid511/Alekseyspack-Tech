#!/usr/bin/env python3
"""Builds the hub of the Ninth Athanor.

Floors, walkways and rock outlines come straight from hub_plan.py (docs/hub/hub-plan.svg), so the plan and
the build can't drift apart. This file adds the height. Run: python3 scripts/islands/hub.py <out.nbt>
Coordinates: x east, y up, z south, from the centre of the World Forge. The floor is y 0.
"""
import math, pathlib, random, sys

import hub_plan
from gen_islands import Island, write_nbt

SIDES = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}
LEFT = {"north": "west", "west": "south", "south": "east", "east": "north"}
RIGHT = {v: k for k, v in LEFT.items()}
BACK = {"north": "south", "south": "north", "west": "east", "east": "west"}

BRICK, TILE = "polished_blackstone_bricks", "deepslate_tiles"
COPPER, GOLD_STAIR = "waxed_exposed_cut_copper", "bamboo_mosaic_stairs"   # bamboo mosaic reads as antique gold
GLOW, GLASS = "pearlescent_froglight", "purple_stained_glass"


class Build(Island):
    def put(self, x, y, z, block, **props):
        self.set(x, y, z, "minecraft:" + block, **props)

    def mod(self, x, y, z, block, **props):
        """A block from one of the pack's mods. Only for looks: the hub is protected."""
        self.set(x, y, z, block, **props)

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

    # lower body
    layer(b, 8, 2, BRICK)
    band(b, 8, 3, "polished_blackstone_brick_stairs", "bottom", BRICK)
    for y in range(4, 12):
        for x, z in octagon(7):
            b.put(x, y, z, "deepslate_bricks" if (x * 7 + y * 3 + z * 5) % 11 < 4 else BRICK)
    for side in SIDES:                                         # pilasters framing each face
        for x in (-4, 4):
            px, pz = turn(x, 7, side)
            b.put(px, 3, pz, "chiseled_polished_blackstone")
            b.pillar(px, 4, 9, pz, "polished_basalt")
            b.put(px, 10, pz, "chiseled_polished_blackstone")
        for x in (-3, 3):
            px, pz = turn(x, 8, side)
            b.put(px, 3, pz, "chiseled_polished_blackstone")
            b.pillar(px, 4, 9, pz, "purpur_pillar")
            b.put(px, 10, pz, "gilded_blackstone")
    layer(b, 8, 11, BRICK)
    band(b, 8, 11, GOLD_STAIR, "top")
    layer(b, 8, 12, COPPER)

    # faces: recessed round-headed niches
    for side in SIDES:
        for y in range(4, 11):
            for x in range(-2, 3):
                if y == 10 and abs(x) == 2:
                    continue
                b.blocks.pop((*(lambda q: (q[0], y, q[1]))(turn(x, 7, side)),), None)
                px, pz = turn(x, 6, side)
                b.put(px, y, pz, "crying_obsidian" if side == "south" else "obsidian")
        for x, up in ((-2, "west"), (2, "east")):
            px, pz = turn(x, 7, side)
            facing = {"south": up, "north": BACK[up], "east": {"west": "south", "east": "north"}[up],
                      "west": {"west": "north", "east": "south"}[up]}[side]
            b.stair(px, 9, pz, "polished_blackstone_brick_stairs", facing, "top")
    for side, rows in GLYPHS.items():
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c == "#":
                    px, pz = turn(i - 2, 6, side)
                    b.put(px, 9 - j, pz, GLOW, axis="y")
                    fx, fz = turn(i - 2, 7, side)
                    if b.name(fx, 9 - j, fz) == "":
                        b.put(fx, 9 - j, fz, GLASS)

    # hearth on the south face
    for y in range(4, 9):
        for x in range(-2, 3):
            if y == 8 and abs(x) == 2:
                continue
            for z in range(3, 7):
                b.blocks.pop((x, y, z), None)
            b.put(x, y, 3, "magenta_stained_glass" if abs(x) < 2 and y < 8 else GLASS)
            b.put(x, y, 2, GLASS if abs(x) < 2 and y < 8 else "magenta_stained_glass")
            b.put(x, y, 1, GLOW, axis="y")
    for x in range(-2, 3):
        for z in range(3, 8):
            b.put(x, 3, z, "crying_obsidian" if z < 7 else "polished_blackstone")
        b.put(x, 3, 3, GLOW, axis="y")
        b.put(x, 9, 6, "gilded_blackstone")
    for x, z in ((-1, 4), (1, 4), (0, 5), (-2, 5), (2, 4)):
        b.put(x, 4, z, "amethyst_cluster", facing="up", waterlogged=False)
    for x in range(-2, 3):                                     # steps up to it
        b.stair(x, 3, 8, "polished_blackstone_brick_stairs", "north")
        b.stair(x, 2, 9, "polished_blackstone_brick_stairs", "north")

    # shoulder and rune band
    band(b, 7, 13, "deepslate_tile_stairs", "bottom", TILE)
    band(b, 6, 14, "deepslate_tile_stairs", "bottom", TILE)
    layer(b, 5, 15, BRICK)
    band(b, 6, 15, GOLD_STAIR, "bottom")
    for y in (16, 17, 18):
        layer(b, 5, y, "polished_blackstone")
    inner = octagon(5) - set(edge(5))
    for x, z in inner:
        b.put(x, 17, z, GLOW, axis="y")
    for (x, z), side in edge(5).items():                       # glass only where the glow is right behind it
        dx, dz = SIDES[side]
        lit = (x - dx, z - dz) in inner and (x if dx == 0 else z) % 2 == 0
        b.put(x, 17, z, GLASS if lit else "chiseled_polished_blackstone")
    band(b, 6, 19, GOLD_STAIR, "top", BRICK)
    layer(b, 5, 20, COPPER)

    # pipes feeding the fire from the four corners
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = 7 * sx, 6 * sz
            for y in range(2, 18):
                b.put(x, y, z, "waxed_exposed_copper") if y in (2, 3, 12, 17) else b.put(x, y, z, "purpur_pillar", axis="y")
            for k in (1, 2, 3):
                b.put(x - k * sx, 17, z, "purpur_pillar", axis="x")
            b.put(x - sx, 13, z, "waxed_exposed_copper")

    anvil(b, 0, 21, 0, 5, 2)
    world(b, 34)
    cradle(b, 34)

    # two meshing cogwheels on the east face
    cog(b, 9, 8, 0, 5, 12); cog(b, 9, 14, -6, 2, 8)

    # modded: the transmutation core burning in the hearth, its pedestals, and orbs by the steps
    b.mod(0, 4, 5, "extendedcrafting:crafting_core")
    for x in (-3, 3):
        b.mod(x, 2, 9, "extendedcrafting:pedestal")
        b.mod(2 * x, 2, 8, "powah:energizing_orb")
    b.mod(0, 10, 6, "draconicevolution:energy_core")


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
            for y in range(20, cy + 17):
                q = math.hypot(d, (y - cy) * (.78 if y > cy else 1))
                stem = y < cy - 7 and 6.6 <= d <= 8.8
                if stem or y >= cy - 7 and 10.2 < q <= 12.1:
                    inner = q < 10.9 and not stem
                    b.put(x, y, z, "bamboo_mosaic" if inner else COPPER if (y - 20) % 6 == 0 else BRICK)
    top = cy + 14
    for x, z, d, a in cells(0, 0, 6.4):
        if d > 4.2:
            b.put(x, top, z, COPPER); b.put(x, top + 1, z, "bamboo_mosaic")
        if abs(x) <= 1 or abs(z) <= 1:
            b.put(x, top, z, BRICK); b.put(x, top + 1, z, TILE)
    for k in range(9):                                          # nine small lights on the crown
        x, z = polar(0, 0, 5.4, k * 40)
        b.put(x, top + 2, z, "purple_candle", candles=4, lit=True, waterlogged=False)
    for y in range(cy + 8, cy + 12):                            # hammer head
        for x in range(-3, 4):
            for z in range(-2, 3):
                end = abs(x) == 3
                b.put(x, y, z, "bamboo_mosaic" if abs(x) == 2 and abs(z) == 2 else "polished_deepslate" if end else "chiseled_polished_blackstone" if z in (-2, 2) and x == 0 else "polished_blackstone")
    for y in range(cy + 12, cy + 22):
        for x, z in octagon(1):
            b.put(x, y, z, "polished_basalt", axis="y")
    band(b, 2, cy + 22, GOLD_STAIR, "top", COPPER)
    for x, z in octagon(1):
        lamp(b, x, cy + 23, z)
    b.put(0, cy + 24, 0, "amethyst_block"); b.put(0, cy + 25, 0, "amethyst_cluster", facing="up", waterlogged=False)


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


def cog(b, x, cy, cz, r, teeth):
    """An upright cogwheel facing east: rim, four spokes, hub and square teeth."""
    for dy in range(-r - 1, r + 2):
        for dz in range(-r - 1, r + 2):
            d, a = math.hypot(dy, dz), math.degrees(math.atan2(dy, dz)) % (360 / teeth)
            rim, spoke = abs(d - r + .3) <= .5, d < r and (dy == 0 or dz == 0)
            tooth = r + .2 < d <= r + 1.2 and min(a, 360 / teeth - a) < 7
            if rim or tooth or spoke:
                b.put(x, cy + dy, cz + dz, "waxed_cut_copper" if spoke else COPPER)
    b.put(x, cy, cz, "gold_block")
    b.put(x + 1, cy, cz, "bamboo_button", face="wall", facing="east", powered=False)
    b.put(x - 1, cy, cz, "polished_basalt", axis="x")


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
    # the arrival ring: a standing gate behind the landing spot
    for dx in range(-7, 8):
        for y in range(1, 15):
            d = math.hypot(dx, y - 7)
            for z in (54, 55, 56):
                if 5.2 < d <= 6.7:
                    b.put(dx, y, z, COPPER if (dx + y) % 5 else "crying_obsidian")
                elif d <= 5.2 and z == 55:
                    swirl = math.sin(math.atan2(y - 7, dx) * 2 + d * 1.1)
                    b.put(dx, y, z, "magenta_stained_glass" if swirl > 0 else GLASS)
                    b.put(dx, y, z + 1, "crying_obsidian" if swirl < -.5 else GLOW, **({} if swirl < -.5 else {"axis": "y"}))
                    b.put(dx, y, z + 2, TILE)
            if 6.7 < d <= 7.5 and (dx * 3 + y * 5) % 4 == 0:
                b.put(dx, y, 55, "bamboo_mosaic")
    for x in (-7, 7):
        for z in (54, 55, 56):
            for y in range(1, 5):
                b.put(x, y, z, "chiseled_polished_blackstone" if y == 4 else masonry(x, y, z))
    for x in range(-6, 7):
        for z in (54, 55, 56):
            b.put(x, 1, z, BRICK); b.put(x, 0, z, BRICK)
        b.stair(x, 1, 53, "polished_blackstone_brick_stairs", "south")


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


def judge(b, tx, tz, h):
    """One of the Triumvirate: a robed stone figure with a gold mask on a high throne, violet fire below."""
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
    for x in (-2, 2):
        for z in (-1, 0, 1):
            p(x, 1, z, "polished_blackstone"); p(x, 2, z, "purpur_block"); p(x, 3, z, "gold_block" if z == 1 else "purple_wool")
    for x in (-1, 0, 1):
        p(x, 1, -1, "polished_blackstone"); p(x, 1, 0, "polished_blackstone"); p(x, 2, -1, "purple_wool")
        p(x, 1, 1, "purple_wool"); p(x, 2, 1, "purple_concrete" if x else "purple_wool"); p(x, 2, 0, "purple_wool")
        p(x, 3, 0, "purple_wool" if x else "purple_concrete"); p(x, 3, 1, "purple_wool")
        for y in (3, 4, 5):
            p(x, y, -1, "purple_concrete" if x == 0 else "purple_wool")
        p(x, 7, -1, "purple_wool")
        p(x, 6, -1, "purple_wool")
    for x in (-2, 2):
        p(x, 4, -1, "purple_wool"); p(x, 5, -1, "purple_wool")
        p(x, 4, 0, "purple_wool")
    p(0, 8, -1, "purple_wool")
    for x in (-1, 0, 1):                                        # hood and mask
        p(x, 8, 0, "purple_wool"); p(x, 7, 0, "gold_block"); p(x, 6, 0, "purple_wool" if x else "gold_block")
        if x:
            p(x, 7, 1, "polished_blackstone_button", face="wall", facing="south", powered=False)


def gates(b):
    """Nine arches. The middle five are lit, the outer four are walled up."""
    cx, cz = 46, 0
    for x, z, d, a in cells(cx, cz, 18.7):
        off = a - 90
        if d > 17.3 and not (3 < a < 177) and not 255 < a < 285:
            for y in range(1, 4):
                b.put(x, y, z, masonry(x, y, z) if y < 3 else "polished_blackstone_brick_wall")
        if d < 14.6 or not 0 <= a <= 180:
            continue
        k = max(-4, min(4, round(off / 21)))
        t = abs((off - k * 21) * math.radians(1) * d)
        lit = abs(k) <= 2
        for y in range(1, 13):
            arch = t <= 1.55 and y <= 6 or t <= .8 and y == 7
            if arch and d < 16.4:
                b.cut(x, y, z)
            elif arch and d < 17.4:
                if lit:
                    b.put(x, y, z, "magenta_stained_glass" if (y + round(off * .3)) % 3 == 0 else GLASS)
                else:
                    b.put(x, y, z, "crying_obsidian" if (y * 3 + round(t * 2)) % 7 == 0 else "obsidian")
            elif arch and lit and d < 17.9:
                b.put(x, y, z, GLOW, axis="y")
            elif d >= 15.2 or y in (11, 12):
                if y == 12:
                    b.put(x, y, z, "bamboo_mosaic" if d < 15.6 or d > 17.8 else TILE)
                elif y == 11:
                    b.put(x, y, z, COPPER)
                elif y == 8 and t <= 1 and d < 16.3:
                    b.put(x, y, z, GLOW if lit else "gilded_blackstone", **({"axis": "y"} if lit else {}))
                elif t > 1.55 and t < 2.4 and d < 16.3 and y < 8:
                    b.put(x, y, z, "purpur_pillar" if lit else "polished_basalt", axis="y")
                else:
                    b.put(x, y, z, masonry(x, y, z))
    for k in range(-4, 5):
        for off in ((k - .5) * 21, (k + .5) * 21):
            x, z = polar(cx, cz, 16.5, 90 + off)
            if 0 <= 90 + off <= 180:
                b.put(x, 13, z, "chiseled_polished_blackstone"); lamp(b, x, 14, z)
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
    # the coin shop: a counter under a canopy, and a great coin on the wall behind
    for z in range(-5, 6):
        for x in range(-59, -54):
            if x in (-59, -55) or abs(z) == 5:
                b.put(x, 1, z, "dark_oak_planks")
                b.slab(x, 2, z, "bamboo_mosaic_slab")
    b.cut(-59, 1, 0); b.cut(-59, 2, 0)
    b.put(-55, 1, -3, GLOW, axis="y"); b.put(-55, 1, 3, GLOW, axis="y")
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
    for z in (-4, 0, 4):
        b.put(-55, 3, z, "purple_candle", candles=3, lit=True, waterlogged=False)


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
    b.put(cx, 1, 10 * s, goods[0], **({"axis": "y"} if goods[0] in ("hay_block", "bone_block") else {}))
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


def observatory(b):
    """A great brass star dial."""
    cx, cz, cy, R = 37, -37, 11, 7
    low_ring(b, cx, cz, 10, ((205, 245),), 1)
    for x in range(-9, 10):
        for y in range(-9, 10):
            for z in range(-9, 10):
                d = math.sqrt(x * x + y * y + z * z)
                if R + .4 < d <= R + 1.5 and abs(x - z) <= 1.05:        # upright ring, face on to the forge
                    b.put(cx + x, cy + y, cz + z, "bamboo_mosaic" if (y + 20) % 4 else COPPER)
                elif R - 1.1 < d <= R and abs(y - .5 * (x - z) * .7) <= .62:
                    b.put(cx + x, cy + y, cz + z, COPPER)
                elif 3.6 < d <= 4.6 and abs(x + z) <= .8:
                    b.put(cx + x, cy + y, cz + z, "waxed_cut_copper")
                elif d <= 1.8:
                    b.put(cx + x, cy + y, cz + z, "amethyst_block" if d > 1.2 else GLOW, **({} if d > 1.2 else {"axis": "y"}))
    for y in range(1, 3):
        for x, z in octagon(3 - y):
            b.put(cx + x, y, cz + z, "chiseled_polished_blackstone" if y == 2 else BRICK)
    for side, (dx, dz) in SIDES.items():
        for x, z in ((1, 1), (-1, -1)):
            b.put(cx + x, 3, cz + z, "polished_basalt", axis="y")
    b.put(cx, 3, cz, "polished_basalt", axis="y")
    b.pillar(cx, cy + R + 2, cy + R + 3, cz, "polished_basalt"); lamp(b, cx, cy + R + 4, cz)
    for a in (30, 75, 120, 165, 285, 330):
        x, z = polar(cx, cz, 9, a)
        column(b, x, z, 1, 4 if a != 120 else 2); lamp(b, x, 5, z) if a != 120 else None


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
    write_nbt(pathlib.Path(sys.argv[1]), nbt)
    print("corner", mn, "size", [int(v) for v in nbt["size"]], len(b.blocks), "blocks", pathlib.Path(sys.argv[1]).stat().st_size, "bytes")
