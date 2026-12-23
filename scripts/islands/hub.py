#!/usr/bin/env python3
"""Builds the hub of the Ninth Athanor. Layout: docs/hub/hub-plan.svg.

So far only the central furnace tower. Run: python3 scripts/islands/hub.py <out.nbt>
Coordinates: x east, y up, z south, from the centre of the tower. The floor is y 0.
"""
import math, pathlib, sys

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


def athanor(b):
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

    # drum with four tall windows
    for y in range(21, 30):
        layer(b, 4, y, TILE)
        for side in SIDES:
            for x in (-1, 0, 1):
                if 21 < y < 29 or (y == 29 and x == 0):
                    px, pz = turn(x, 4, side)
                    b.put(px, y, pz, "magenta_stained_glass" if x == 0 else GLASS)
                    px, pz = turn(x, 3, side)
                    b.put(px, y, pz, GLASS if x == 0 else "magenta_stained_glass")
                    px, pz = turn(x, 2, side)
                    b.put(px, y, pz, GLOW, axis="y")
            for x in (-2, 2):
                px, pz = turn(x, 5, side)
                b.put(px, y, pz, "chiseled_polished_blackstone") if y in (21, 29) else b.pillar(px, y, y, pz, "polished_basalt")
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.pillar(3 * sx, y, y, 3 * sz, "purpur_pillar")
    band(b, 6, 30, GOLD_STAIR, "top", BRICK)
    layer(b, 6, 31, COPPER)
    for (x, z) in edge(6):
        if (x + z) % 2 == 0:
            b.put(x, 32, z, "polished_blackstone_brick_wall")
    layer(b, 5, 32, TILE)

    # cap and chimney
    band(b, 5, 32, "deepslate_tile_stairs", "bottom")
    band(b, 4, 33, "deepslate_tile_stairs", "bottom", TILE)
    layer(b, 3, 34, BRICK)
    for y in (34, 35):
        layer(b, 3, y, BRICK)
        for side in SIDES:
            px, pz = turn(0, 3, side); b.put(px, y, pz, GLASS)
            px, pz = turn(0, 2, side); b.put(px, y, pz, GLOW, axis="y")
    band(b, 3, 36, "deepslate_tile_stairs", "bottom", TILE)
    band(b, 2, 37, "deepslate_tile_stairs", "bottom", TILE)
    for y in range(37, 42):
        for x, z in octagon(1):
            b.put(x, y, z, "polished_basalt", axis="y")
    band(b, 2, 42, GOLD_STAIR, "top", COPPER)
    for x, z in octagon(1):
        b.put(x, 43, z, GLOW, axis="y")
        b.put(x, 44, z, "amethyst_cluster", facing="up", waterlogged=False)
    b.put(0, 44, 0, "amethyst_block"); b.put(0, 45, 0, "amethyst_cluster", facing="up", waterlogged=False)
    for side in SIDES:
        px, pz = turn(0, 2, side)
        b.put(px, 43, pz, "lightning_rod", facing="up", powered=False, waterlogged=False)

    # pipes: up the four corners, then in under the collar
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = 7 * sx, 6 * sz
            for y in range(2, 28):
                joint = y in (2, 3, 12, 20, 27)
                b.put(x, y, z, "waxed_exposed_copper") if joint else b.put(x, y, z, "purpur_pillar", axis="y")
            for dx in range(1, 4):
                b.put(x - dx * sx, 27, z, "purpur_pillar", axis="x")
            b.put(x - 3 * sx, 27, z, "waxed_exposed_copper")
            for dz in range(1, 3):
                b.put(x - 3 * sx, 27, z - dz * sz, "purpur_pillar", axis="z")
            b.put(x - sx, 13, z, "waxed_exposed_copper"); b.put(x - sx, 20, z, "waxed_exposed_copper")

    # two meshing cogwheels on the east face
    cog(b, 9, 8, 0, 5, 12); cog(b, 9, 14, -6, 2, 8)
    b.connect()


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


if __name__ == "__main__":
    b = Build()
    athanor(b)
    mn, nbt = b.structure()
    write_nbt(pathlib.Path(sys.argv[1]), nbt)
    print("corner", mn, "size", [int(v) for v in nbt["size"]], len(b.blocks), "blocks")
