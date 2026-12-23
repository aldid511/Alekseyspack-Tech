#!/usr/bin/env python3
"""Sculpts the hub's custom blocks out of voxels and cuts them into ordinary block models.

Each sculpture is one block id with a `part` number and a `facing`; hub.py places the parts next to each other.
A shape is a function that says which material fills each voxel. Shapes that are placed more than once are drawn
facing west with their anchor block at 0,0,0; the forge pieces use the hub's own coordinates.
Writes blockstates, models, textures and sculptures.json (read by Sculptures.java) into the prestige mod, and
sculpt_parts.json for hub.py.
Run: python3 scripts/islands/sculpt.py   (needs numpy and pillow)
"""
import json, math, pathlib, shutil

import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "custom-mods/alekseysprestige/src/main/resources/assets/alekseysprestige"
MOD = "alekseysprestige"
STEEL, PALE, GOLD, STONE, GLOW, COPPER, VEIL, SEAL, ROBE, HEM = range(1, 11)
NAMES = {STEEL: "steel", PALE: "pale_steel", GOLD: "gold", STONE: "stone", GLOW: "glow", COPPER: "copper", SEAL: "seal", ROBE: "robe", HEM: "hem"}
# base colour, shadow, highlight; from docs/theme/THEME.md
COLOURS = {STEEL: ("#372a48", "#261a36", "#4c3b60"), PALE: ("#8d84a0", "#6f6784", "#b3aac6"), GOLD: ("#c39d34", "#9a7b20", "#e6c65c"),
           STONE: ("#2b2138", "#1c1428", "#40324f"), COPPER: ("#8f6152", "#6d463c", "#b27d69"), SEAL: ("#1b1030", "#11081a", "#3d1f66"),
           ROBE: ("#6a38a6", "#54298a", "#8450c4"), HEM: ("#3d1c66", "#2f1350", "#4f2a80"),
           GLOW: ("#dca2ff", "#b56cff", "#f7e2ff")}
FRAMES = 24

RUNES = ["..#../.###./#.#.#/..#../..#../.###./#...#", "#...#/#..##/#.#.#/##..#/#...#/#...#/#...#", "..#../.#.#./#...#/#####/..#../..#../..#..",
         "####./#...#/####./#.#../#..#./#...#/.....", "..#../..#../#####/..#../.#.#./#...#/#...#", ".###./#...#/#.#.#/#...#/.###./..#../.###."]


def rune(n, u, v):
    """True where rune n is inked; u and v run 0..1 across it, v upwards."""
    rows = np.array([[c == "#" for c in r] for r in RUNES[n % len(RUNES)].split("/")])
    i, j = np.floor(u * 5).astype(int), np.floor((1 - v) * 7).astype(int)
    ok = (i >= 0) & (i < 5) & (j >= 0) & (j < 7)
    return ok & rows[np.clip(j, 0, 6), np.clip(i, 0, 4)]


def paint(m, where, material):
    m[where] = material


def forge_anvil(x, y, z):
    X, Y, Z = x - .5, y - 21, z - .5
    aX, aZ, m = abs(X), abs(Z), np.zeros(X.shape, np.uint8)
    paint(m, (Y < .5) & (aX < 3.6) & (aZ < 2.4) & ~((Y < .3) & (aX < 1.6)), STEEL)
    paint(m, (Y >= .5) & (Y < .65) & (aX < 3.4) & (aZ < 2.2), GOLD)
    paint(m, (Y >= .65) & (Y < 1) & (aX < 3.1) & (aZ < 1.95), STEEL)
    k = np.clip((Y - 2) / 1.0, -1, 1) ** 2
    hx, hz = 1.5 + 1.3 * k, .95 + .85 * k
    paint(m, (Y >= 1) & (Y < 3.05) & (aX < hx) & (aZ < hz) & (aX / hx + aZ / hz < 1.8), STEEL)
    paint(m, (abs(Y - 2) < .14) & (aX < hx + .13) & (aZ < hz + .13), GOLD)
    body = (Y >= 3) & (Y < 4.6) & (X > -2.75) & (X < 4.6) & (aZ < 2.1) & (Y > 3 + np.clip(X - 2.3, 0, 9) * .5) & (aZ < 1.6 + (Y - 3) * 1.4)
    paint(m, body, STEEL)
    for i in range(6):                                          # runes cut into both long sides
        for s in (-1, 1):
            u = ((X * s) - (-2.35 + i * .84)) / .6 if s > 0 else ((-X) - (-3.2 + i * .84)) / .6
            cut = body & (Z * s > 1.95) & rune(i, u, (Y - 3.62) / .8)
            paint(m, cut, 0)
            paint(m, body & (Z * s > 1.8) & (Z * s <= 1.95) & rune(i, u, (Y - 3.62) / .8), GLOW)
    paint(m, (Y >= 4.55) & (Y < 4.7) & (X > -2.9) & (X < 4.75) & (aZ < 2.25), GOLD)
    paint(m, (Y >= 4.7) & (Y < 5) & (X > -2.75) & (X < 4.6) & (aZ < 2.12), PALE)
    h = np.clip((-2.7 - X) / 2.75, 0, 1)                         # the horn
    r = 1.75 * np.sqrt(1 - h ** 1.7)
    cy = 4.85 - r * .9
    paint(m, (X <= -2.7) & (X > -5.45) & ((Z / 1.05) ** 2 + ((Y - cy) / .9) ** 2 < r * r) & (r > .12), PALE)
    paint(m, (abs(X + 3.3) < .13) & ((Z / 1.05) ** 2 + ((Y - cy) / .9) ** 2 < (r + .12) ** 2) & (Y < 5), GOLD)
    ring = np.hypot(X - .3, Z)                                   # heat left on the face where the world is struck
    paint(m, (Y > 4.8) & (Y < 5) & (abs(ring - 1.6) < .13), GLOW)
    paint(m, (Y > 4.8) & (abs(X - 4) < .2) & (aZ < .2), 0)
    return m


def forge_hammer(x, y, z):
    X, Y, Z = x - .5, y - 44, z - .5
    aX, aY, aZ, m = abs(X), abs(Y), abs(Z), np.zeros(X.shape, np.uint8)

    def head(s, extra=0):
        return (aY < 1.9 * s + extra) & (aZ < 2.2 * s + extra) & (aY + aZ < 3.2 * s + extra)
    paint(m, (aX < 1.75) & head(1), STEEL)
    paint(m, (aX >= 1.75) & (aX < 2.35) & head(.74), STEEL)
    paint(m, (aX >= 1.95) & (aX < 2.15) & head(.84), GOLD)
    paint(m, (aX >= 2.35) & (aX < 3.45) & head(1.0) & (aY + aZ < 3.2 - np.clip(aX - 3.2, 0, 1) * 1.2), PALE)
    paint(m, (aX >= 2.35) & (aX < 2.5) & head(1.03), GOLD)
    paint(m, (aX > 1.5) & (aX < 1.75) & head(1.04), GOLD)
    for s in (-1, 1):                                           # one great rune on each side
        ink = rune(0, (X * s + .75) / 1.5, (Y + 1.05) / 2.1)
        paint(m, (aX < 1.75) & (Z * s > 1.95) & (abs(Y) < 1.2) & ink, 0)
        paint(m, (aX < 1.5) & (Z * s > 1.75) & (Z * s <= 1.95) & (abs(Y) < 1.2) & ink, GLOW)
    paint(m, (aX < 1.2) & (aZ < .9) & (Y < -1.6) & (Y > -1.8), GLOW)
    paint(m, (aX < 1.2) & (aZ < .9) & (Y <= -1.8) & ((np.floor(X * 2.5) + np.floor(Z * 2.5)) % 2 == 0), 0)
    return m


def gear(cy, cz, pitch, teeth, phase):
    def shape(x, y, z):
        X, Y, Z = x - 9.5, y - cy - .5, z - cz - .5
        d, a, aX = np.hypot(Y, Z), np.arctan2(Y, Z), abs(X)
        t = abs(((a - phase) / (2 * math.pi) * teeth + .5) % 1 - .5)        # 0 in the middle of a tooth, .5 in a gap
        m = np.zeros(X.shape, np.uint8)
        root, tip = pitch - .42, pitch + .38
        rim = max(.55, pitch * .17)
        paint(m, (aX < .32) & (d < tip) & (d > root - .1) & (t < .33 - .17 * (d - root) / (tip - root)), COPPER)
        paint(m, (aX < .4) & (d < root) & (d > root - rim), COPPER)
        paint(m, (aX < .48) & (abs(d - root + rim * .5) < .11), GOLD)
        n = 6 if pitch > 4 else 4
        s = ((a + d * .13) / (2 * math.pi) * n + .5) % 1 - .5                # slightly swept spokes
        paint(m, (aX < .25) & (d < root - rim + .1) & (abs(s) * 2 * math.pi / n * d < .3 + .12 * d / pitch), COPPER)
        hub = pitch * .24
        paint(m, (aX < .45) & (d < hub), STEEL)
        paint(m, (aX < .5) & (abs(d - hub) < .13), GOLD)
        paint(m, (aX < .5) & (d < hub * .45), GLOW)
        return m
    return shape


def gate(sealed):
    """A gate facing west: two fluted columns, an arch with runes, a keystone and a pediment."""
    def shape(x, y, z):
        U, V, W = z - .5, y, x
        aU, m = abs(U), np.zeros(U.shape, np.uint8)
        r, a = np.hypot(U, V - 5), np.degrees(np.arctan2(V - 5, U))
        hole = (aU < 1.5) & (V < 5) | (r < 1.5) & (V >= 5)
        paint(m, (V >= 5) & (V < 7.7) & (aU < 3.05) & (W > .8) & ~hole, STONE)
        paint(m, (V < 5.1) & (aU < 1.95) & (W > .5) & ~hole, STEEL)
        paint(m, (V < 5.1) & (abs(aU - 1.72) < .07) & (W > .43) & (W < .7), GLOW)
        ring = (V >= 5) & (r >= 1.5) & (r < 2.55)
        paint(m, ring & (W > .35) & (((a + 7.5) % 15 > 1) | (W > .5)), STEEL)
        paint(m, ring & (r < 1.68) & (W > .25), GOLD)
        paint(m, ring & (r > 2.42) & (W > .25), GOLD)
        for i in range(12):                                     # a rune on every arch stone
            mid = i * 15 + 7.5 - 7.5
            if abs(mid - 90) < 10:
                continue
            ink = rune(i, (((mid - a) * math.pi / 180 * r) / .42) + .5, (r - 1.78) / .55)
            here = ring & (abs(a - mid) < 7) & ink
            paint(m, here & (W <= .42), 0)
            paint(m, here & (W > .42) & (W < .6), GLOW)
        cu, cw = aU - 2.5, W - .62                              # columns
        d, ca = np.hypot(cu, cw), np.arctan2(cw, cu)
        paint(m, (V < .45) & (abs(cu) < .62) & (abs(cw) < .62), STEEL)
        paint(m, (V >= .45) & (V < .8) & (d < .6 - .1 * (V > .62)), GOLD)
        paint(m, (V >= .8) & (V < 5) & (d < .46 - .07 * (np.cos(ca * 10) > .35)), STONE)
        paint(m, (abs(V - 2.9) < .1) & (d < .5), GOLD)
        paint(m, (V >= 5) & (V < 5.5) & (np.maximum(abs(cu), abs(cw)) < .42 + (V - 5) * .4), GOLD)
        paint(m, (V >= 5.5) & (V < 5.75) & (abs(cu) < .62) & (abs(cw) < .62), STEEL)
        paint(m, (V >= 5.75) & (V < 7.6) & (abs(cu) < .42) & (W > .3), STEEL)
        paint(m, (V >= 6) & (V < 7.3) & (abs(cu) < .22) & (W > .3) & (W < .42), 0)
        paint(m, (V >= 6) & (V < 7.3) & (W > .42) & (W < .55) & rune(5, cu / .44 + .5, (V - 6.2) / .9), GLOW)
        paint(m, (V >= 7.6) & (V < 8.1) & (aU < 3.2) & (W > .2), STEEL)
        paint(m, (V >= 7.95) & (V < 8.12) & (aU < 3.35) & (W > .1), GOLD)
        paint(m, (V >= 7.68) & (V < 7.88) & (aU < 3.2) & (W > .12) & (W < .3) & (np.floor(U * 4) % 2 == 0), GOLD)
        p = 3.35 * (1 - (V - 8.12) / 1.7)                        # pediment
        paint(m, (V >= 8.12) & (aU < p) & (W > .45), STONE)
        paint(m, (V >= 8.12) & (aU < p) & (aU > p - .42) & (W > .2), GOLD)
        tri = (V > 8.4) & (V < 9.2) & (aU < .62 * (9.2 - V) / .8 + .06)
        paint(m, tri & (W > .3) & (W < .6), SEAL if sealed else GLOW)
        paint(m, (V > 8.55) & (V < 8.95) & (aU < .62 * (9.2 - V) / .8 - .16) & (W < .5), STONE)
        k = .3 + (V - 6.3) * .16                                 # keystone and its gem
        paint(m, (V > 6.3) & (V < 7.9) & (aU < k) & (W > .05), GOLD)
        paint(m, (aU / .26 + abs(V - 7.1) / .5 < 1) & (W > -.02) & (W < .3), SEAL if sealed else GLOW)
        paint(m, hole & (V < .12), GOLD)
        inside = hole & (V >= .12)
        if not sealed:
            paint(m, inside & (W > 1.18) & (W < 1.32), VEIL)
            return m
        crack = abs(np.sin(U * 2.3 + np.sin(V * 1.7) * 1.4) + .35 * np.sin(V * 5 + U * 3)) < .07
        paint(m, inside & (W > 1.05) & (W < 1.4), SEAL)
        paint(m, inside & (W > 1.05) & (W < 1.12) & crack, 0)
        paint(m, inside & (W > 1.12) & (W < 1.2) & crack, GLOW)
        for s in (-1, 1):                                       # crossed chains
            off, along = (U * s - (V - 3) * .62) / 1.18, V * 1.18 + U * s * .5
            link = np.floor(along * 2.6) % 2 == 0
            paint(m, inside & (V < 6.3) & (W > .8) & (W < .98) & link & (abs(off) < .17) & (abs(off) > .06), COPPER)
            paint(m, inside & (V < 6.3) & (W > .84) & (W < .94) & ~link & (abs(off) < .07), COPPER)
        q = np.hypot(U, V - 3)                                   # the seal
        paint(m, (q < .95) & (W > .6) & (W < 1.05), STEEL)
        paint(m, (q < 1.02) & (q > .8) & (W > .5) & (W < 1.05), GOLD)
        key = (np.hypot(U, V - 3.2) < .22) | (aU < .1 + (3.1 - V) * .12) & (V < 3.2) & (V > 2.5)
        paint(m, key & (W > .5) & (W < .68), 0)
        paint(m, key & (W >= .68) & (W < .8), GLOW)
        return m
    return shape


def judge(x, y, z):
    """A robed, hooded judge in a gold mask, seated; their throne back is ordinary blocks behind them."""
    U, V, W = z - .5, y, x
    aU, m = abs(U), np.zeros(U.shape, np.uint8)

    def ball(u, v, w, ru, rv, rw):
        return ((aU - u) / ru) ** 2 + ((V - v) / rv) ** 2 + ((W - w) / rw) ** 2 < 1

    def limb(a, b, r):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        t = np.clip(((aU - a[0]) * d[0] + (V - a[1]) * d[1] + (W - a[2]) * d[2]) / (d @ d), 0, 1)
        return (aU - a[0] - t * d[0]) ** 2 + (V - a[1] - t * d[1]) ** 2 + (W - a[2] - t * d[2]) ** 2 < r * r
    fold = np.sin(U * 7.5 + .6 * np.sin(V * 1.3)) > .25
    cloth = np.where(fold, ROBE, HEM)

    def dress(where):
        m[where] = cloth[where]
    paint(m, (aU < 1.5) & (V < 1) & (W > .7), STONE)
    paint(m, (aU >= 1.5) & (aU < 2.45) & (V < 2) & (W > .35), STEEL)
    paint(m, (aU >= 1.62) & (aU < 2.33) & (V > .35) & (V < 1.65) & (W > .35) & (W < .5), 0)
    paint(m, (aU >= 1.62) & (aU < 2.33) & (V > .45) & (V < 1.55) & (W >= .5) & (W < .7) & rune(4, (aU - 1.7) / .55, (V - .5) / 1), GLOW)
    paint(m, (aU >= 1.42) & (aU < 2.5) & (V >= 2) & (V < 2.25) & (W > .2), GOLD)
    skirt = .55 - .12 * fold - np.clip(1 - V, 0, 1) * .3
    dress((aU < 1.35 + np.clip(1 - V, 0, 1) * .1) & (V < 1.95) & (W > skirt) & (W < 1.5))
    dress((aU < 1.4) & (V >= 1) & (V < 2.1 - np.clip(.9 - W, 0, 1) * .5) & (W > skirt))
    paint(m, (aU < 1.45) & (V < .16) & (W > .1) & (W < 1.4), GOLD)
    wide = 1.05 + np.clip(V - 2.6, 0, 2) * .28
    dress((V >= 1.9) & (V < 4.7) & ((U / wide) ** 2 + ((W - 2.25) / (.78 + .06 * fold)) ** 2 < 1))
    dress(limb((1.45, 4.35, 2.15), (1.85, 2.9, 1.6), .5) | limb((1.85, 2.9, 1.6), (1.9, 2.65, .9), .42))
    paint(m, limb((1.9, 2.62, .98), (1.9, 2.62, .8), .47), GOLD)
    paint(m, limb((1.9, 2.5, .75), (1.9, 2.42, .35), .24), PALE)
    paint(m, ball(1.4, 4.55, 2.2, .82, .62, .85), STEEL)
    paint(m, ball(1.4, 4.55, 2.2, .88, .68, .9) & (abs(V - 4.42) < .1), GOLD)
    front = (V > 2.1) & (V < 4.7) & ((U / wide) ** 2 + ((W - 2.25) / .92) ** 2 < 1) & (W < 2.1)
    paint(m, front & (aU < .52), HEM)
    paint(m, front & (aU >= .4) & (aU < .55), GOLD)
    paint(m, front & (aU < .3) & rune(1, U / .6 + .5, (V - 3.1) / .85), GLOW)
    paint(m, ball(0, 4.75, 2.2, .95, .35, .8), GOLD)
    dress(ball(0, 6.05, 2.2, 1.02, 1.3, .98) | ball(0, 5.0, 2.35, 1.1, .7, .8) & (V > 4.7))
    face = (U / .68) ** 2 + ((V - 5.95) / .95) ** 2
    paint(m, (face < 1) & (W < 1.75), 0)
    paint(m, (face >= 1) & (face < 1.45) & (W < 1.55) & (m > 0), GOLD)
    paint(m, (face < 1) & (W > 1.75) & (W < 2.2), SEAL)
    paint(m, ((U / .56) ** 2 + ((V - 5.9) / .8) ** 2 + ((W - 1.85) / .55) ** 2 < 1), GOLD)
    paint(m, (aU < .09) & (V > 5.6) & (V < 6.15) & (W > 1.18) & (W < 1.5), GOLD)
    eye = (aU > .14) & (aU < .42) & (abs(V - 6.02 - aU * .25) < .075)
    paint(m, eye & (W < 1.42), 0)
    paint(m, eye & (W >= 1.42) & (W < 1.75), GLOW)
    paint(m, (aU < .2) & (abs(V - 5.42) < .05) & (W > 1.2) & (W < 1.55), SEAL)
    for u, h in ((0, 1.15), (.38, .85), (.72, .55)):             # crown
        paint(m, (abs(aU - u) < .13 * (1 - (V - 6.95) / h * .8)) & (V > 6.85 - u * .35) & (V < 6.95 + h) & (abs(W - 1.55 - u * .5) < .12), GOLD)
    return m


BIG, SMALL = 20, 9
_span = math.hypot(6, 6)
_pb, _ps = _span * BIG / (BIG + SMALL), _span * SMALL / (BIG + SMALL)
_line = math.atan2(6, -6)                                       # from the big gear to the small one
# name: shape, voxels per block, corner block, size in blocks
SCULPTURES = {
    "forge_anvil": (forge_anvil, 8, (-6, 21, -3), (12, 5, 7)),
    "forge_hammer": (forge_hammer, 8, (-4, 42, -3), (8, 4, 7)),
    "forge_gear": (gear(8, 0, _pb, BIG, _line), 8, (9, 1, -7), (1, 15, 15)),
    "forge_pinion": (gear(14, -6, _ps, SMALL, _line + math.pi + math.pi / SMALL), 8, (9, 10, -10), (1, 9, 9)),
    "island_gate": (gate(False), 16, (0, 0, -3), (2, 10, 7)),
    "sealed_gate": (gate(True), 16, (0, 0, -3), (2, 10, 7)),
    "judge": (judge, 16, (0, 0, -2), (3, 9, 5)),
}
LIGHT = {"forge_anvil": 7, "forge_hammer": 7, "forge_gear": 0, "forge_pinion": 0, "island_gate": 11, "sealed_gate": 3, "judge": 10}
TURNS = {"west": 0, "north": 90, "east": 180, "south": 270}
FACES = {"west": (0, -1), "east": (0, 1), "down": (1, -1), "up": (1, 1), "north": (2, -1), "south": (2, 1)}


def boxes(cell):
    """Greedy merge: (from, to, material), in voxels, covering every filled voxel once."""
    left, out = cell.copy(), []
    for x, y, z in np.argwhere(cell):
        k = left[x, y, z]
        if not k:
            continue
        x1, y1, z1 = x + 1, y + 1, z + 1
        while y1 < cell.shape[1] and left[x, y1, z] == k: y1 += 1
        while z1 < cell.shape[2] and (left[x, y:y1, z1] == k).all(): z1 += 1
        while x1 < cell.shape[0] and (left[x1, y:y1, z:z1] == k).all(): x1 += 1
        left[x:x1, y:y1, z:z1] = 0
        out.append(((x, y, z), (x1, y1, z1), int(k)))
    return out


def model(grid, hidden, at, res):
    """Block model for one cell. Faces that no one can see are left out."""
    lo = [c * res for c in at]
    cell = grid[tuple(slice(a, a + res) for a in lo)]
    px, elements, used = 16 / res, [], set()
    for f, t, k in boxes(cell):
        faces = {}
        for name, (axis, sign) in FACES.items():
            box = [slice(lo[i] + f[i], lo[i] + t[i]) for i in range(3)]
            box[axis] = lo[axis] + (t[axis] - 1 if sign > 0 else f[axis])
            if not hidden[name][tuple(box)].all():
                key = f"veil_{at[2]}_{at[1]}" if k == VEIL else NAMES[k]
                used.add(key)
                faces[name] = {"texture": "#" + key}
        if faces:
            e = {"from": [v * px for v in f], "to": [v * px for v in t], "faces": faces}
            if k in (GLOW, VEIL):
                e["shade"] = False
                e["neoforge_data"] = {"block_light": 15, "sky_light": 15}
            elements.append(e)
    if not elements:
        return None
    tex = {k: f"{MOD}:block/sculpt/{k}" for k in sorted(used)}
    return {"textures": {"particle": f"{MOD}:block/sculpt/steel", **tex}, "elements": elements}


def textures(out):
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
    rng = np.random.default_rng(9)
    for k, name in NAMES.items():
        base, dark, light = map(rgb, COLOURS[k])
        n = rng.random((16, 16))
        if k in (STEEL, PALE, GOLD, COPPER):                     # brushed metal: noise drawn out sideways
            n = (n + np.roll(n, 1, 1) + np.roll(n, 2, 1)) / 3
        n = np.clip((n - .5) * (1.5 if k != GLOW else .8), -1, 1)[..., None]
        im = base + np.where(n > 0, (light - base) * n, (base - dark) * n)
        Image.fromarray(im.clip(0, 255).astype(np.uint8)).save(out / f"{name}.png")
    # the gate's veil: one swirl, cut into a tile per block, every tile looping in step
    deep, mid, hot = rgb("#3a1266"), rgb("#b56cff"), rgb("#f7e2ff")
    w, h = 7 * 16, 10 * 16
    v, u = np.mgrid[0:h, 0:w] + .5
    U, V = u / 16 - 3.5, 10 - v / 16 - 3.3
    r, a = np.hypot(U * 1.5, V), np.arctan2(V, U * 1.5)
    sheets = []
    for f in range(FRAMES):
        t = 2 * np.pi * f / FRAMES
        s = .5 + .5 * np.sin(2 * a + 3.2 * r - t) + .16 * np.sin(5 * a - 6 * r + 2 * t)
        s = np.clip(s * .75 + .75 * np.exp(-r * 1.6), 0, 1)
        s = (np.round(s * 7) / 7)[..., None]
        sheets.append(np.where(s < .55, deep + (mid - deep) * s / .55, mid + (hot - mid) * (s - .55) / .45))
    for cy in range(7):
        for cz in range(2, 5):
            tile = [s[(9 - cy) * 16:(10 - cy) * 16, cz * 16:(cz + 1) * 16] for s in sheets]
            Image.fromarray(np.vstack(tile).clip(0, 255).astype(np.uint8)).save(out / f"veil_{cz}_{cy}.png")
            (out / f"veil_{cz}_{cy}.png.mcmeta").write_text('{"animation": {"frametime": 2}}\n')


def main():
    models, tex = ASSETS / "models/block/sculpt", ASSETS / "textures/block/sculpt"
    for d in (models, tex):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    (ASSETS / "blockstates").mkdir(exist_ok=True)
    textures(tex)
    parts, blocks = {}, {}
    for name, (shape, res, corner, size) in SCULPTURES.items():
        axes = [corner[i] + (np.arange(size[i] * res) + .5) / res for i in range(3)]
        grid = shape(*np.meshgrid(*axes, indexing="ij"))
        full = np.pad(grid > 0, 1)
        hidden = {n: np.roll(full, -s, a)[1:-1, 1:-1, 1:-1] for n, (a, s) in FACES.items()}
        shapes, seen, where, count = [], {}, {}, 0
        for at in np.ndindex(*size):
            m = model(grid, hidden, at, res)
            if m is None:
                continue
            count += len(m["elements"])
            text = json.dumps(m, separators=(",", ":"))
            if text not in seen:
                n = seen[text] = len(seen)
                (models / f"{name}_{n}.json").write_text(text + "\n")
                # what players bump into: the box around everything but the veil
                solid = np.argwhere((lambda c: (c > 0) & (c != VEIL))(grid[tuple(slice(a * res, a * res + res) for a in at)]))
                shapes.append([int(v * 16 // res) for v in (*solid.min(0), *(solid.max(0) + 1))] if len(solid) else [])
            where[",".join(str(corner[i] + at[i]) for i in range(3))] = seen[text]
        (ASSETS / f"blockstates/{name}.json").write_text(json.dumps({"variants": {
            f"facing={side},part={n}": {"model": f"{MOD}:block/sculpt/{name}_{n}", **({"y": turn} if turn else {})}
            for side, turn in TURNS.items() for n in range(len(seen))}}, separators=(",", ":")) + "\n")
        blocks[name] = {"light": LIGHT[name], "shapes": shapes}
        parts[name] = where
        print(f"{name}: {len(where)} blocks, {len(seen)} parts, {count} boxes")
    (ASSETS.parents[1] / "sculptures.json").write_text(json.dumps(blocks, separators=(",", ":")) + "\n")
    (HERE / "sculpt_parts.json").write_text(json.dumps(parts, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
