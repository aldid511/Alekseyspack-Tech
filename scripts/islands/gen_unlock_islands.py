#!/usr/bin/env python3
"""Builds the islands that are sold for prestige points.

Writes kubejs/data/alekseyspack/structure/islands/*.nbt. They are structures, not Skyblock Builder templates, so
they stay off the world creation screen. Also checks that each one has an entry with the right spawn point in
kubejs/data/alekseysprestige/prestige_shop.json. Run: python3 scripts/islands/gen_unlock_islands.py
Coordinates: x east, y up, z south. The ground is y 0. Spawns are where the player's feet go.

These islands are played on, so every block can end up in the player's hands: no gold, no working machines, and
nothing that skips a tier. What each island must hand out is written above its function; keep it that way.
"""
import json, math, pathlib, random, sys

from gen_islands import Byte, Int, write_nbt
from hub import BACK, SIDES, Build

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "kubejs/data/alekseyspack/structure/islands"
SHOP = ROOT / "kubejs/data/alekseysprestige/prestige_shop.json"
BRICK, GOLD_STAIR = "polished_blackstone_bricks", "bamboo_mosaic_stairs"

UNLOCKS = []


def unlock(id, spawn, yaw):
    def deco(fn):
        UNLOCKS.append((id, fn, spawn, yaw))
        return fn
    return deco


def cluster(b, x, y, z, block="amethyst_cluster"):
    b.put(x, y, z, block, facing="up", waterlogged=False)


def rock(b, cells, depth, pick):
    """Hangs rock under a set of (x, z) cells. depth(x, z) is how far down it goes, pick(x, y, z) the block."""
    for x, z in cells:
        for y in range(-1, -1 - max(1, depth(x, z)), -1):
            if not b.name(x, y, z):
                block = pick(x, y, z)
                b.put(x, y, z, block, **({"axis": "y"} if block == "basalt" else {}))


def curb(b, x, z, y=1):
    """One of the nine flames: a candle on a carved post."""
    b.put(x, y, z, "chiseled_polished_blackstone")
    b.put(x, y + 1, z, "purple_candle", candles=3, lit=True, waterlogged=False)


# ------------------------------------------------------------------------------------------------ Cold Athanor
# A dead furnace on black rock. No soil, no grass, no trees and no water. It must hand out:
#   wood      crimson stems, and fungi plus nylium to grow more (bone meal from composted wart blocks)
#   soil      nether wart and weeping vines, which regrow and rot into dirt in an Ex Deorum barrel
#   water     rain only, caught in a crimson barrel or crucible
#   leaves    the oak saplings in the chest, the only way to silkworms, string and the sieve
#   lava      the last of the fire, in the hearth
@unlock("cold_athanor", spawn=(0, 1, 5), yaw=180)
def cold_athanor(b):
    rnd = random.Random(9)

    def reach(a):
        return 8.6 + 1.1 * math.sin(3 * a + .6) + .8 * math.sin(5 * a + 2)

    cells = {(x, z) for x in range(-11, 12) for z in range(-11, 12) if math.hypot(x, z) <= reach(math.atan2(z, x))}

    def depth(x, z):
        k = 1 - math.hypot(x, z) / (reach(math.atan2(z, x)) + .5)
        return round(.6 + 13 * k ** 1.5 + 2.4 * math.sin(x * 1.7 + z * .9) * k + rnd.random())

    def pick(x, y, z):
        n = math.sin(x * .7 + y * .5) + math.sin(z * .8 - y * .6)
        if y < -7 and rnd.random() < .5:
            return "basalt"
        return "netherrack" if n > 1.1 else "basalt" if n < -1.1 else "magma_block" if rnd.random() < .02 and y < -2 else "blackstone"

    for x, z in cells:
        r = math.hypot(x, z)
        b.put(x, 0, z, "polished_blackstone" if r < 5.4 and (x + z) % 2 else "deepslate_tiles" if r < 5.4 else
              rnd.choice(("blackstone", "blackstone", "cracked_polished_blackstone_bricks", "smooth_basalt")))
    rock(b, cells, depth, pick)

    # the furnace: an eight-sided tower with its south face blown open and its top torn off
    tower = {(x, z) for x in range(-3, 4) for z in range(-3, 4) if abs(x) + abs(z) <= 5}
    wall = {p for p in tower if any((p[0] + dx, p[1] + dz) not in tower for dx, dz in SIDES.values())}
    cz = -2
    for x, z in wall:
        h = 7 + round(2.4 * math.sin(math.atan2(z, x) * 2 + .7) - 1.4 * (z > 0) + rnd.random())
        for y in range(1, h + 1):
            if z == 3 and abs(x) <= 1 and y <= 4 or z == 3 and x == 0 and y == 5:
                continue                                                               # the hearth's mouth
            pillar = abs(x) == 3 and abs(z) == 2 or abs(x) == 2 and abs(z) == 3
            if pillar and y < h:
                b.put(x, y, z + cz, "polished_basalt", axis="y")
            else:
                b.put(x, y, z + cz, "chiseled_polished_blackstone" if pillar else
                      "cracked_polished_blackstone_bricks" if rnd.random() < .25 else BRICK)
        if h < 8:
            side = next(d for d, (dx, dz) in SIDES.items() if (x + dx, z + dz) not in tower)
            b.stair(x, h + 1, z + cz, "polished_blackstone_brick_stairs", rnd.choice((side, BACK[side])))
    for x in (-1, 1):                                                                  # its arch
        b.stair(x, 5, 3 + cz, "polished_blackstone_brick_stairs", "west" if x < 0 else "east", "top")
    # what is left of the gold band round the tower
    for x, z in wall:
        for d, (dx, dz) in SIDES.items():
            p = (x + dx, z + dz)
            if p not in tower and not b.name(p[0], 6, p[1] + cz) and b.name(x, 6, z + cz) and rnd.random() < .7:
                b.stair(p[0], 6, p[1] + cz, GOLD_STAIR, BACK[d], "top")
    # the fire: four lava sources sunk in the floor, with the last violet embers behind them
    for x in range(-2, 3):
        for z in range(-2, 3):
            if (x, z) in tower - wall:
                b.put(x, 0, z + cz, BRICK)
                b.put(x, -1, z + cz, BRICK)
                b.put(x, -2, z + cz, "blackstone")
    for x, z in ((-1, -1), (0, -1), (-1, 0), (0, 0)):
        b.put(x, 0, z + cz, "lava", level=0)
    for x, z in ((-1, -2), (0, -2), (1, -1)):
        b.put(x, 1, z + cz, "amethyst_block")
        cluster(b, x, 2, z + cz)
    b.nbt[(1, 1, 1 + cz)] = {"id": "minecraft:chest", "Items": [
        {"Slot": Byte(n), "id": "minecraft:" + i, "count": Int(c)} for n, (i, c) in enumerate(
            (("oak_sapling", 3), ("bone_meal", 6), ("crimson_fungus", 2), ("nether_wart", 3)))]}
    b.put(1, 1, 1 + cz, "chest", facing="south", type="single", waterlogged=False)

    # its chimney, still falling
    for cx, y, z, r in ((-1, 12, -4, 2), (2, 15, -2, 1), (0, 18, -4, 1), (-4, 14, -1, 1)):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if abs(dx) + abs(dz) <= r + (r > 1):
                    b.put(cx + dx, y, z + dz, BRICK if rnd.random() < .7 else "purple_stained_glass")
                    if r > 1 and max(abs(dx), abs(dz)) == r and rnd.random() < .7:
                        b.put(cx + dx, y + 1, z + dz, "polished_blackstone_brick_wall")
        b.put(cx, y - 1, z, "amethyst_block")

    # west: crimson ground with one grown fungus on it
    for x, z in cells:
        if x <= -5 and -4 <= z <= 5:
            b.put(x, 0, z, "crimson_nylium")
            b.put(x, -1, z, "netherrack")
    tx, tz = -7, 1
    for x in range(-2, 3):
        for z in range(-2, 3):
            for y in (6, 7, 8):
                far = max(abs(x), abs(z))
                if far == 2 and (y == 8 or abs(x) == abs(z) == 2 and y == 7):
                    continue
                if y == 6 and far < 2:
                    continue
                b.put(tx + x, y, tz + z, "shroomlight" if (x, y, z) in ((1, 8, 1), (-2, 7, 0), (1, 6, 2)) else "nether_wart_block")
    b.pillar(tx, 1, 7, tz, "crimson_stem")
    for x, z, n in ((-2, -1, 3), (2, 0, 2), (0, 2, 4), (-1, -2, 3), (2, 2, 2), (-2, 2, 4)):
        for k in range(n):
            last = k == n - 1
            b.put(tx + x, 5 - k, tz + z, "weeping_vines" if last else "weeping_vines_plant", **({"age": 0} if last else {}))
    for x, z, plant in ((-6, -2, "crimson_fungus"), (-5, 3, "crimson_fungus"), (-6, 4, "crimson_roots"),
                        (-5, -1, "crimson_roots"), (-7, -3, "crimson_roots"), (-5, 0, "warped_fungus")):
        if (x, z) in cells and not b.name(x, 1, z):
            b.put(x, 1, z, plant)

    # east: the wart bed
    for x in range(5, 8):
        for z in range(-2, 2):
            b.put(x, 0, z, "soul_sand")
            b.put(x, -1, z, "blackstone")
            if (x + z) % 2 == 0:
                b.put(x, 1, z, "nether_wart", age=(x + 2 * z) % 4)

    # front: the colonnade that used to lead here, and two flames that never went out
    for x, z, h in ((-3, 7, 4), (3, 7, 2), (-4, 4, 1), (4, 4, 5)):
        if (x, z) in cells:
            b.put(x, 1, z, "chiseled_polished_blackstone")
            b.pillar(x, 2, h, z, "purpur_pillar") if h > 1 else None
            if h > 3:
                b.stair(x, h + 1, z, "polished_blackstone_brick_stairs", "south")
    for x in (-2, 2):
        curb(b, x, 3)
    for x, z in ((7, 4), (6, -5), (-4, -7), (3, -8), (5, 5)):
        if (x, z) in cells and not b.name(x, 1, z):
            cluster(b, x, 1, z, rnd.choice(("amethyst_cluster", "large_amethyst_bud", "medium_amethyst_bud")))
            b.put(x, 0, z, "amethyst_block")


# ------------------------------------------------------------------------------------------------ Broken Ring
# Nine shards of one great ring, in sight of each other and too far to jump. The first is a normal small start;
# each of the others holds one thing the rest of the ring lacks, so the order you bridge them in is the game.
# Going round one way finds water and growing things, the other way stone, sand and fire. It must hand out:
#   0 an oak on dirt   1 water, clay, cane   2 bees and moss   3 crops   4 the chest
#   5 soul sand, wart, crimson   6 lava      7 sand and cactus 8 stone, gravel, coal
# Nothing on shard 0 may count as stone for tools, or shard 8 is worth nothing.
RING, SHARDS = 17, 9


def shard_at(k):
    a = math.radians(90 - 40 * k)                       # 0 is south, counting east
    return round(RING * math.cos(a)), round(RING * math.sin(a))


@unlock("broken_ring", spawn=(1, 1, 16), yaw=180)
def broken_ring(b):
    rnd = random.Random(40)
    tops = ("grass_block", "grass_block", "moss_block", "grass_block", "deepslate_tiles", "soul_sand", "smooth_basalt", "sand", "stone")
    under = ("dirt", "clay", "dirt", "dirt", BRICK, "soul_soil", "basalt", "sandstone", "stone")
    spots, ground = [shard_at(k) for k in range(SHARDS)], []

    for k, (cx, cz) in enumerate(spots):
        cells = set()
        for x in range(cx - 4, cx + 5):
            for z in range(cz - 4, cz + 5):
                r, off = math.hypot(x, z), math.atan2(z - 0, x) - math.atan2(cz, cx)
                off = (off + math.pi) % (2 * math.pi) - math.pi
                if abs(off) * RING <= 2.6 + .5 * math.sin(r * 2 + k) and abs(r - RING) <= 2.6 + .3 * math.sin(k * 2 + off * 9):
                    cells.add((x, z))
        ground.append(cells)
        for x, z in cells:
            b.put(x, 0, z, tops[k], **({"snowy": False} if tops[k] == "grass_block" else {}))

        def depth(x, z, cx=cx, cz=cz):
            return round(5.4 - 1.35 * math.hypot(x - cx, z - cz) + rnd.random() * 1.6)

        def pick(x, y, z, k=k):
            if y >= -2:
                return under[k]
            return rnd.choice(("basalt", "smooth_basalt", under[k] if k != 1 else "dirt"))
        rock(b, cells, depth, pick)

        # the ring itself: a kerb of its masonry along the outer edge, with a flame in the middle
        rim = [p for p in cells if math.hypot(*p) > RING + 1.7]
        for x, z in rim:
            b.put(x, 0, z, BRICK)
            b.put(x, -1, z, BRICK)
            if rnd.random() < .7:
                b.put(x, 1, z, "polished_blackstone_brick_slab", type="bottom", waterlogged=False)
        fx, fz = max(rim, key=lambda p: math.hypot(*p) - abs(math.atan2(p[1], p[0]) - math.atan2(cz, cx)) % 6 * 4)
        curb(b, fx, fz)
        # and a stump of its colonnade at each end
        side = lambda p: p[0] * -cz + p[1] * cx
        for p, h in ((min(rim, key=side), 2 + k * 5 % 4), (max(rim, key=side), 1 + k * 7 % 3)):
            b.put(p[0], 1, p[1], "chiseled_polished_blackstone")
            b.pillar(p[0], 2, h, p[1], "purpur_pillar") if h > 1 else None
            if h > 3:
                b.stair(p[0], h + 1, p[1], "polished_blackstone_brick_stairs", rnd.choice(list(SIDES)))

    def clear(k):
        """Free cells of a shard, nearest its middle first."""
        cx, cz = spots[k]
        return sorted((p for p in ground[k] if not b.name(p[0], 1, p[1]) and b.name(p[0], 0, p[1]) != BRICK),
                      key=lambda p: (math.hypot(p[0] - cx, p[1] - cz), p))

    # 0 the threshold: a tree
    cx, cz = spots[0]
    b.oak(cx - 1, 1, cz)

    # 1 the well: four sources, so it never runs dry, held in by clay
    cx, cz = spots[1]
    pool = [(cx - 1, cz - 1), (cx, cz - 1), (cx - 1, cz), (cx, cz)]
    for x, z in pool:
        b.put(x, 0, z, "water", level=0)
        b.put(x, -1, z, "clay")
        b.put(x, -2, z, "clay")
    b.put(cx + 1, 0, cz, "sand"); b.put(cx + 1, -1, cz, "sandstone")
    for y in (1, 2):
        b.put(cx + 1, y, cz, "sugar_cane", age=0)
    b.put(cx - 1, 1, cz, "lily_pad")

    # 2 the grove: a flowering azalea on moss, with a nest under it
    cx, cz = spots[2]
    b.put(cx, 0, cz, "rooted_dirt")
    b.oak(cx, 1, cz, height=4, leaves="minecraft:flowering_azalea_leaves")
    b.put(cx, 2, cz + 1, "bee_nest", facing="south", honey_level=0)
    b.nbt[(cx, 2, cz + 1)] = {"id": "minecraft:beehive", "bees": [
        {"entity_data": {"id": "minecraft:bee"}, "ticks_in_hive": Int(0), "min_ticks_in_hive": Int(600)} for _ in range(2)]}
    for (x, z), plant in zip(clear(2)[2:], ("allium", "azure_bluet", "oxeye_daisy", "lily_of_the_valley")):
        b.put(x, 1, z, plant)

    # 3 the garden: a bed round one source of water
    cx, cz = spots[3]
    b.put(cx, 0, cz, "water", level=0)
    b.put(cx, -1, cz, "dirt")
    crops = (("wheat", 7), ("carrots", 7), ("potatoes", 7), ("beetroots", 3), ("wheat", 7), ("carrots", 7), ("potatoes", 7), ("beetroots", 3))
    bed = [p for p in clear(3) if p != (cx, cz) and max(abs(p[0] - cx), abs(p[1] - cz)) == 1]
    for (x, z), (crop, age) in zip(bed, crops):
        b.put(x, 0, z, "farmland", moisture=7)
        b.put(x, 1, z, crop, age=age)

    # 4 the reliquary: the far end of both ways round
    cx, cz = spots[4]
    for x in (cx - 2, cx + 2):
        if (x, cz) not in ground[4]:
            b.put(x, 0, cz, BRICK); b.put(x, -1, cz, BRICK)
        b.put(x, 1, cz, "chiseled_polished_blackstone")
        b.pillar(x, 2, 4, cz, "purpur_pillar")
        b.put(x, 5, cz, "chiseled_polished_blackstone")
    b.stair(cx - 1, 5, cz, "polished_blackstone_brick_stairs", "west", "top")
    b.stair(cx + 1, 5, cz, "polished_blackstone_brick_stairs", "east", "top")
    for x in range(cx - 2, cx + 2):                       # the right end of the arch has gone
        b.put(x, 6, cz, BRICK)
        b.stair(x, 6, cz + 1, GOLD_STAIR, "north", "top")
    b.put(cx, 5, cz, "chain", axis="y", waterlogged=False)
    b.put(cx, 4, cz, "lantern", hanging=True, waterlogged=False)
    b.put(cx, 1, cz, "chest", facing="south", type="single", waterlogged=False)
    b.nbt[(cx, 1, cz)] = {"id": "minecraft:chest", "Items": [
        {"Slot": Byte(n), "id": "minecraft:" + i, "count": Int(c)} for n, (i, c) in enumerate(
            (("bucket", 1), ("iron_ingot", 6), ("bone_meal", 16), ("cherry_sapling", 2), ("spruce_sapling", 4), ("pumpkin_seeds", 2),
             ("melon_seeds", 2)))]}

    # 5 the soul bed
    cx, cz = spots[5]
    free = clear(5)
    for n, (x, z) in enumerate(free):
        if x < cx - 1 or z < cz - 1:
            b.put(x, 0, z, "crimson_nylium"); b.put(x, -1, z, "netherrack")
            if n % 3 == 0:
                b.put(x, 1, z, "crimson_fungus" if n % 2 == 0 else "crimson_roots")
        elif n % 2 == 0:
            b.put(x, 1, z, "nether_wart", age=n % 4)

    # 6 the ember: one lava source in a basalt bowl, nothing that burns near it
    cx, cz = spots[6]
    b.put(cx, 0, cz, "lava", level=0)
    b.put(cx, -1, cz, "magma_block")
    for dx, dz, h in ((-1, -1, 3), (1, -1, 1), (-1, 1, 2), (1, 1, 1)):
        b.pillar(cx + dx, 1, h, cz + dz, "basalt")
    for d in SIDES.values():
        b.put(cx + d[0], 0, cz + d[1], "magma_block" if d[0] else "netherrack")

    # 7 the dune
    cx, cz = spots[7]
    for x, z, h in ((cx, cz, 3), (cx + 1, cz - 2, 2)):
        for y in range(1, h + 1):
            b.put(x, y, z, "cactus", age=0)
    b.put(cx + 1, 1, cz + 1, "dead_bush")
    for x, z in ground[7]:                                # sand falls, so nothing may hang loose
        if b.name(x, 0, z) == "sand" and b.name(x, -1, z) in ("", "sand"):
            b.put(x, -1, z, "sandstone")

    # 8 the quarry
    cx, cz = spots[8]
    for n, (x, z) in enumerate(clear(8)):
        b.put(x, 0, z, ("stone", "cobblestone", "andesite", "stone")[n % 4])
        if n in (1, 2, 4):
            b.put(x, 1, z, ("cobblestone", "coal_ore", "andesite")[n % 3])
        if n in (3, 6):
            b.put(x, 1, z, "gravel")
    for x, y, z in ((cx, -1, cz), (cx + 1, -2, cz), (cx, -2, cz - 1), (cx - 1, -1, cz + 1)):
        b.put(x, y, z, "coal_ore")
    b.put(cx, -3, cz, "iron_ore")

    # the middle: what broke it
    for x in range(-3, 4):
        for y in range(-3, 4):
            for z in range(-3, 4):
                d = math.sqrt(x * x + y * y + z * z)
                if d <= 1.5:
                    b.put(x, 7 + y, z, "amethyst_block")
                elif 2.6 < d <= 3.3 and math.sin(x * 1.3 + y) + math.sin(z * 1.4 - y * .8) > .35:
                    b.put(x, 7 + y, z, rnd.choice(("purple_stained_glass", "purple_stained_glass", "magenta_stained_glass", "smooth_basalt")))


# ------------------------------------------------------------------------------------------------ checks
LIQUID = {"water", "lava"}
FALLS = {"sand", "gravel", "red_sand"}


def gaps(b):
    """Shortest way between shards of the ring, counted in blocks you have to place."""
    shards = [set() for _ in range(SHARDS)]
    for x, y, z in b.blocks:
        if math.hypot(x, z) > 9 and y <= 7 and (y == 0 or "leaves" in b.name(x, y, z)):
            shards[round((math.pi / 2 - math.atan2(z, x)) / math.radians(40)) % SHARDS].add((x, z))
    return [min(abs(p[0] - q[0]) + abs(p[1] - q[1]) - 1 for p in shards[k] for q in shards[(k + 1) % SHARDS]) for k in range(SHARDS)]


def check(id, b, spawn):
    """What would go wrong the moment the island is placed."""
    bad = []
    for (x, y, z) in b.blocks:
        n = b.name(x, y, z)
        if n in LIQUID:
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, -1, 0)):
                m = b.name(x + dx, y + dy, z + dz)
                if not m or m in ("chest", "amethyst_cluster") or m.endswith(("_slab", "_stairs", "_wall")):
                    bad.append(f"{n} at {x, y, z} leaks")
        if n in FALLS and not b.name(x, y - 1, z):
            bad.append(f"{n} at {x, y, z} falls")
        if n == "cactus" and any(b.name(x + dx, y, z + dz) for dx, dz in SIDES.values()):
            bad.append(f"cactus at {x, y, z} breaks")
        if n in PLANTS and b.name(x, y - 1, z) not in PLANTS[n] | {n} - ({"nether_wart"} & {n}):
            bad.append(f"{n} at {x, y, z} stands on {b.name(x, y - 1, z)}")
        if n == "sugar_cane" and b.name(x, y - 1, z) != n and not any(
                b.name(x + dx, y - 1, z + dz) == "water" for dx, dz in SIDES.values()):
            bad.append(f"sugar cane at {x, y, z} is dry")
    if id == "broken_ring" and min(gaps(b)) < 5:
        bad.append(f"shards are close enough to jump: {gaps(b)}")
    x, y, z = spawn
    if b.name(x, y, z) or b.name(x, y + 1, z) or b.name(x, y - 1, z) in ("", "lava", "water", "magma_block"):
        bad.append(f"spawn {spawn} is blocked")
    return [f"{id}: {m}" for m in bad]


SOIL = {"dirt", "grass_block", "moss_block", "farmland", "rooted_dirt"}
PLANTS = {
    **{c: {"farmland"} for c in ("wheat", "carrots", "potatoes", "beetroots")},
    **{f: SOIL for f in ("allium", "azure_bluet", "oxeye_daisy", "lily_of_the_valley")},
    **{f: SOIL | {"crimson_nylium", "soul_soil"} for f in ("crimson_fungus", "warped_fungus", "crimson_roots")},
    "nether_wart": {"soul_sand"}, "cactus": {"sand"}, "dead_bush": {"sand"}, "sugar_cane": {"sand", "clay"} | SOIL, "lily_pad": {"water"},
}


def main():
    shop = {i["id"]: i for i in json.loads(SHOP.read_text())["islands"]}
    OUT.mkdir(parents=True, exist_ok=True)
    bad = []
    for id, fn, spawn, yaw in UNLOCKS:
        b = Build()
        fn(b)
        b.connect()
        mn, nbt = b.structure()
        write_nbt(OUT / f"{id}.nbt", nbt)
        want = {"structure": f"alekseyspack:islands/{id}", "spawn": [s - m for s, m in zip(spawn, mn)], "yaw": yaw}
        bad += check(id, b, spawn)
        if {k: shop.get(id, {}).get(k) for k in want} != want:
            bad.append(f"{id}: prestige_shop.json needs {json.dumps(want)}")
        print(id, "size", [int(v) for v in nbt["size"]], len(b.blocks), "blocks")
    sys.exit("\n".join(bad) or None)


if __name__ == "__main__":
    main()
