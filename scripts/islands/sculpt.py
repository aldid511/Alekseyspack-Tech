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
STEEL, PALE, GOLD, STONE, GLOW, COPPER, VEIL, SEAL, ROBE, HEM, MOSS, SEA = range(1, 13)
NAMES = {STEEL: "steel", PALE: "pale_steel", GOLD: "gold", STONE: "stone", GLOW: "glow", COPPER: "copper", SEAL: "seal", ROBE: "robe", HEM: "hem", MOSS: "moss", SEA: "sea"}
# base colour, shadow, highlight; from docs/theme/THEME.md
COLOURS = {STEEL: ("#372a48", "#261a36", "#4c3b60"), PALE: ("#8d84a0", "#6f6784", "#b3aac6"), GOLD: ("#c39d34", "#9a7b20", "#e6c65c"),
           STONE: ("#2b2138", "#1c1428", "#40324f"), COPPER: ("#8f6152", "#6d463c", "#b27d69"), SEAL: ("#1b1030", "#11081a", "#3d1f66"),
           ROBE: ("#6a38a6", "#54298a", "#8450c4"), HEM: ("#3d1c66", "#2f1350", "#4f2a80"),
           MOSS: ("#4c7038", "#38562a", "#65904b"), SEA: ("#2c5f9e", "#204a80", "#4483c4"),
           GLOW: ("#dca2ff", "#b56cff", "#f7e2ff")}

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


def at_centre(shape, scale, y):
    """The same shape, drawn bigger around its own middle, with height y of the original at 0."""
    return lambda X, Y, Z: shape((X - .5) / scale + .5, Y / scale + y, (Z - .5) / scale + .5)


def hammer(x, y, z):
    """The great hammer on its shaft. The anchor block is the middle of its head."""
    m = at_centre(forge_hammer, 1.25, 44)(x, y - .5, z)
    X, Y, Z = x - .5, y - .5, z - .5
    shaft = (abs(X) < .7) & (abs(Z) < .7) & (abs(X) + abs(Z) < 1.05) & (Y > 2)
    paint(m, shaft, STEEL)
    paint(m, (Y > 2.3) & (Y < 9.5) & (abs(X) < .8) & (abs(Z) < .8) & (Y % 2 < .25), GOLD)
    paint(m, (Y > 2.3) & (Y < 2.9) & (abs(X) < 1.1) & (abs(Z) < 1.1), COPPER)
    return m


def hearth(x, y, z):
    """One face of the forge's base: a barred firebox under an arch, between two pilasters."""
    U, V, W = z - .5, y, x
    aU, m = abs(U), np.zeros(U.shape, np.uint8)
    r, a = np.hypot(U, V - 1.9), np.degrees(np.arctan2(V - 1.9, U))
    hole = (aU < 2) & (V < 1.9) & (V > .35) | (r < 2) & (V >= 1.9)
    paint(m, (aU < 4.4) & (W > .7), STEEL)
    paint(m, (aU < 4.45) & (V < .35) & (W > .15), STONE)
    paint(m, hole & (W < 1.9), 0)
    paint(m, hole & (W > 1.75), SEAL)
    flame = 1.5 + .75 * np.sin(U * 2.1 + 1) + .45 * np.sin(U * 5.3) - .28 * U * U
    paint(m, hole & (V < flame) & (W > 1.55), GLOW)
    paint(m, hole & (V < flame * .55) & (W > 1.3), GLOW)
    coal = .62 + .16 * np.sin(U * 9) * np.sin(W * 11)
    paint(m, hole & (V < coal) & (W > .9), np.where((np.floor(U * 5) + np.floor(W * 5)) % 3 == 0, GLOW, STONE)[hole & (V < coal) & (W > .9)])
    paint(m, hole & (abs((U + .3) % .6 - .3) < .05) & (abs(W - .85) < .06), COPPER)
    paint(m, hole & (abs(V - 1.75) < .07) & (abs(W - .85) < .09), GOLD)
    ring = (V >= 1.9) & (r >= 2) & (r < 2.55)
    paint(m, ring & (W > .4) & (((a + 9) % 18 > 1.4) | (W > .55)), STONE)
    paint(m, ring & ((r < 2.12) | (r > 2.43)) & (W > .3), GOLD)
    for i in range(9):                                          # nine runes on the arch
        mid = 18 * i + 18
        ink = rune(i, ((mid - a) * math.pi / 180 * r) / .34 + .5, (r - 2.15) / .27)
        paint(m, ring & (abs(a - mid) < 7) & ink & (W > .4) & (W < .6), GLOW)
        paint(m, ring & (abs(a - mid) < 7) & ink & (W <= .42), 0)
    paint(m, (V > .35) & (V < 4.1) & (abs(aU - 3.6) < .55) & (W > .3), STONE)
    paint(m, (V > .6) & (V < 3.8) & (abs(aU - 3.6) < .36) & (W < .5) & (W > .2), STEEL)
    paint(m, (V > 1.0) & (V < 3.3) & (abs(aU - 3.6) < .3) & (W > .3) & (W < .5) & rune(3, (aU - 3.6) / .5 + .5, ((V - 1.05) % 1.1) / .9), GLOW)
    paint(m, (V > 1.0) & (V < 3.3) & (abs(aU - 3.6) < .3) & (W <= .3) & rune(3, (aU - 3.6) / .5 + .5, ((V - 1.05) % 1.1) / .9), 0)
    paint(m, (V >= 4.1) & (V < 4.35) & (abs(aU - 3.6) < .7) & (W > .15), GOLD)
    paint(m, (V >= 4.55) & (aU < 4.48) & (W > .1), STONE)
    paint(m, (V >= 4.62) & (V < 4.8) & (aU < 4.5) & (W > .02), GOLD)
    paint(m, ((abs(aU - 2.75) - .05) ** 2 + (V - 3.95) ** 2 < .05) & (W > .55), GOLD)
    return m


def floor_seal(radius, inner, star):
    """A thin inlay lying on the floor: gold rings, runes between them, and a nine-pointed star."""
    def shape(x, y, z):
        X, Z = x - .5, z - .5
        r, a = np.hypot(X, Z), np.degrees(np.arctan2(X, Z)) % 360
        low, m = y < .07, np.zeros(X.shape, np.uint8)
        for q, w in ((radius - .1, .1), (inner, .08), (radius - .45, .035)):
            paint(m, low & (abs(r - q) < w), GOLD)
        mid = (inner + radius - .45) / 2
        tall = min((radius - .45 - inner) * .62, 1.5)
        n = int(2 * math.pi * mid / (tall * 1.05)) // 3 * 3
        for i in range(n):
            off = (a - i * 360 / n + 180) % 360 - 180
            paint(m, low & (abs(off) < 180 / n) & rune(i, off * math.pi / 180 * mid / (tall * .62) + .5, (r - mid) / tall + .5), GLOW)
        if star:
            s = inner - .15
            pts = [(s * math.sin(math.radians(k * 40)), -s * math.cos(math.radians(k * 40))) for k in range(9)]
            for k in range(9):
                (x0, z0), (x1, z1) = pts[k], pts[(k + 4) % 9]
                d = abs((x1 - x0) * (Z - z0) - (z1 - z0) * (X - x0)) / math.hypot(x1 - x0, z1 - z0)
                paint(m, low & (r < s) & (d < .05), GLOW if k % 3 == 0 else GOLD)
            for px, pz in pts:
                paint(m, low & (np.hypot(X - px, Z - pz) < .26), GOLD)
                paint(m, low & (np.hypot(X - px, Z - pz) < .15), GLOW)
            paint(m, low & (r < .75), GOLD)
            paint(m, low & (r < .62), SEAL)
            paint(m, low & (abs(X) < (.42 - Z) * .5) & (Z < .3) & (Z > -.42), GLOW)
        return m
    return shape


def return_portal(x, y, z):
    """The great ring on the arrival terrace: gold and copper around a rift. The anchor block is its middle."""
    X, Y, Z = x - .5, y - .5, z - .5
    r, a, m = np.hypot(Y, Z), np.degrees(np.arctan2(Y, Z)) % 360, np.zeros(X.shape, np.uint8)
    paint(m, (r < 5.1) & (abs(X) < .07), VEIL)
    paint(m, (r >= 4.9) & (r < 6.3) & (abs(X) < .85), STEEL)
    paint(m, (r >= 4.9) & (r < 5.12) & (abs(X) < 1.1), GOLD)
    paint(m, (r >= 6.12) & (r < 6.4) & (abs(X) < 1.1), GOLD)
    for i in range(24):                                         # runes on both faces
        off = (a - i * 15 + 180) % 360 - 180
        ink = (abs(off) < 6.5) & rune(i, off * math.pi / 180 * 5.6 / .62 + .5, (r - 5.18) / .86)
        paint(m, ink & (r > 5.18) & (r < 6.05) & (abs(X) > .72) & (abs(X) < 1), 0)
        paint(m, ink & (r > 5.18) & (r < 6.05) & (abs(X) > .5) & (abs(X) <= .72), GLOW)
    for i in range(9):                                          # nine gems on the rim
        g = np.hypot(Y - 6.4 * math.cos(math.radians(i * 40)), Z - 6.4 * math.sin(math.radians(i * 40)))
        paint(m, (g < .55) & (abs(X) < 1.2), GOLD)
        paint(m, (g < .34) & (abs(X) < 1.35), GLOW)
    return m


def brazier(x, y, z):
    X, Z = x - .5, z - .5
    r, m = np.hypot(X, Z), np.zeros(X.shape, np.uint8)
    paint(m, (y < .15) & (r < .42), STEEL)
    paint(m, (y >= .15) & (y < 1) & (r < .12 + .05 * (np.sin(np.arctan2(X, Z) * 6) > 0)), STEEL)
    paint(m, (abs(y - .55) < .07) & (r < .24), GOLD)
    bowl = (y >= .95) & (y < 1.35) & (r < .2 + (y - .95) * .75)
    paint(m, bowl, COPPER)
    paint(m, (y >= 1.35) & (y < 1.45) & (r < .5), GOLD)
    paint(m, (y >= 1.3) & (y < 1.45) & (r < .4), GLOW)
    paint(m, (y >= 1.45) & (y < 2.2) & (np.hypot(X + .1 * np.sin(y * 6), Z + .1 * np.cos(y * 5)) < .33 * np.clip(1 - (y - 1.45) / .75, 0, 1) ** .8), GLOW)
    return m


def world_pedestal(x, y, z):
    X, Z = x - .5, z - .5
    r, a, m = np.hypot(X, Z), np.arctan2(X, Z), np.zeros(X.shape, np.uint8)
    paint(m, (y < .14) & (r < .46), STONE)
    paint(m, (y >= .14) & (y < .82) & (r < .2 + .04 * (np.sin(a * 8) > 0)), STEEL)
    paint(m, (abs(y - .48) < .05) & (r < .29), GOLD)
    paint(m, (y >= .82) & (y < .94) & (r < .44), STEEL)
    paint(m, (y >= .88) & (y < 1) & (r < .47) & (r > .34), GOLD)
    paint(m, (y >= .9) & (y < .97) & (r <= .34), GLOW)
    return m


def way_stone(x, y, z):
    """A standing stone with a glowing seam. The mod puts one in every world reached from the orrery."""
    X, Z = x - .5, z - .5
    w, m = .34 - .1 * y / 1.8, np.zeros(X.shape, np.uint8)
    square = np.maximum(abs(X), abs(Z))
    paint(m, (y < .2) & (square < .45), STONE)
    paint(m, (y >= .2) & (y < .3) & (square < .4), GOLD)
    paint(m, (y >= .3) & (y < 1.6) & (square < w), STEEL)
    seam = np.minimum(abs(X), abs(Z)) < .07
    paint(m, (y >= .45) & (y < 1.4) & (square < w) & (square > w - .08) & seam, GLOW)
    paint(m, (abs(y - 1.05) < .05) & (square < w + .04), GOLD)
    paint(m, (y >= 1.6) & (square < .22 * (2 - y) / .4), GLOW)
    return m


def planet(one, two):
    def shape(x, y, z):
        X, Y, Z = x - .5, y - .45, z - .5
        d, m = np.sqrt(X ** 2 + Y ** 2 + Z ** 2), np.zeros(X.shape, np.uint8)
        paint(m, d < .36, two)
        paint(m, (d < .36) & (np.sin(X * 11 + 1) * np.cos(Z * 9) + .8 * np.sin(Y * 12) > .15), one)
        return m
    return shape


def trophy_island(x, y, z):
    X, Z = x - .5, z - .5
    r, m = np.hypot(X, Z), np.zeros(X.shape, np.uint8)
    paint(m, (y >= .04) & (y < .3) & (r < .06 + (y - .04) * 1.3), STONE)
    paint(m, (y >= .3) & (y < .38) & (r < .42), MOSS)
    T = np.hypot(X - .08, Z + .05)
    paint(m, (y >= .38) & (y < .62) & (T < .05), COPPER)
    paint(m, np.sqrt((X - .08) ** 2 + (Z + .05) ** 2 + (y - .72) ** 2) < .2, MOSS)
    paint(m, (y >= .3) & (y < .4) & (np.hypot(X + .2, Z - .14) < .11), SEA)
    return m


def ending_returned(x, y, z):
    """The Concordance takes the exiles back: its laurel around its sun, standing on a white foot."""
    X, Y, Z = x - .5, y - .55, z - .5
    r, a, m = np.hypot(X, Y), np.arctan2(X, Y), np.zeros(X.shape, np.uint8)
    paint(m, (y < .08) & (np.maximum(abs(X), abs(Z)) < .28), PALE)
    paint(m, (y >= .08) & (y < .2) & (abs(X) < .12) & (abs(Z) < .1), PALE)
    leaves = .06 + .045 * (np.sin(abs(a) * 13) > 0)
    paint(m, (abs(r - .37) < leaves) & (abs(Z) < .07) & (abs(a) > .4), GOLD)
    paint(m, (r < .2) & (abs(Z) < .05), PALE)
    paint(m, (r < .11) & (abs(Z) < .1), GOLD)
    return m


def ending_replaced(x, y, z):
    """The exiles replace the Concordance: a crown with a point for each of the four thrones, around a violet flame."""
    X, Z = x - .5, z - .5
    r, a, m = np.hypot(X, Z), np.arctan2(X, Z), np.zeros(X.shape, np.uint8)
    point = abs((a + math.pi / 4) % (math.pi / 2) - math.pi / 4)      # angle to the nearest of four points
    paint(m, (y >= .06) & (y < .2) & (r < .36), ROBE)
    paint(m, (y >= .04) & (y < .3) & (r >= .33) & (r < .46), GOLD)
    paint(m, (y >= .3) & (y < .74) & (r >= .33) & (r < .44) & (point < .6 * (.8 - y)), GOLD)
    paint(m, (y >= .7) & (y < .84) & (r >= .3) & (r < .48) & (point < .19), GLOW)
    paint(m, (y >= .12) & (y < .22) & (r >= .42) & (r < .49) & (abs(point - .4) < .12), GLOW)
    paint(m, np.hypot(r / .15, (y - .46) / .24) < 1, GLOW)
    return m


def bench(x, y, z):
    U, W, m = z - .5, x, np.zeros(x.shape, np.uint8)
    paint(m, (abs(abs(U) - 1.1) < .16) & (y < .4) & (W > .2) & (W < .85), STEEL)
    paint(m, (y >= .4) & (y < .55) & (abs(U) < 1.48) & (W > .1) & (W < .95), STONE)
    paint(m, (y >= .4) & (y < .48) & (abs(U) < 1.5) & (W > .06) & (W < .12), GOLD)
    return m


def shelf(x, y, z):
    """A rack of jars, three blocks wide, standing against a wall."""
    U, V, W, m = z - .5, y, x, np.zeros(x.shape, np.uint8)
    aU = abs(U)
    paint(m, (aU < 1.48) & (W > .85) & (V < 2.8), STEEL)
    paint(m, (abs(aU - 1.4) < .08) & (W > .25) & (V < 2.8), COPPER)
    for i, v in enumerate((.1, 1.0, 1.9, 2.75)):
        paint(m, (aU < 1.48) & (W > .25) & (abs(V - v) < .06), GOLD if i == 3 else COPPER)
        if i == 3:
            continue
        for k, u in enumerate((-1.05, -.52, 0, .52, 1.05)):
            q, h = np.hypot(U - u, W - .55), V - v - .06
            kind = (i * 2 + k * 3) % 5
            tall = (.5, .38, .55, .3, .45)[kind]
            paint(m, (q < .19) & (h > 0) & (h < tall), (GLOW, MOSS, SEA, COPPER, ROBE)[kind])
            paint(m, (q < .1) & (h >= tall) & (h < tall + .1), PALE)
    return m


def tool_rack(x, y, z):
    """Hammers and tongs hung on a frame."""
    U, V, W, m = z - .5, y, x, np.zeros(x.shape, np.uint8)
    aU = abs(U)
    paint(m, (abs(aU - 1.3) < .1) & (W > .55) & (W < .8) & (V < 2.6), STEEL)
    paint(m, (aU < 1.45) & (abs(V - 2.45) < .1) & (W > .5) & (W < .85), GOLD)
    paint(m, (aU < 1.3) & (abs(V - 1.3) < .05) & (W > .62) & (W < .75), STEEL)
    for u in (-.85, .8):
        paint(m, (abs(U - u) < .06) & (V > .7) & (V < 2.4) & (abs(W - .45) < .07), COPPER)
        paint(m, (abs(U - u) < .3) & (abs(V - 2.05) < .16) & (abs(W - .42) < .16), PALE)
    for s in (-1, 1):
        paint(m, (abs(U - s * (.05 + abs(V - 1.6) * .16)) < .05) & (V > .6) & (V < 2.4) & (abs(W - .45) < .06), PALE)
    return m


def chandelier(x, y, z):
    """Nine flames on a gold ring. The anchor block is its middle."""
    X, Y, Z = x - .5, y - .5, z - .5
    r, a, m = np.hypot(X, Z), np.degrees(np.arctan2(X, Z)) % 40, np.zeros(x.shape, np.uint8)
    paint(m, (abs(r - 3) < .16) & (abs(Y) < .13), GOLD)
    paint(m, (abs(r - 3) < .22) & (abs(Y) < .06), STEEL)
    paint(m, (r < 3) & (abs(Y) < .06) & (np.minimum(np.degrees(np.arctan2(X, Z)) % 120, 120 - np.degrees(np.arctan2(X, Z)) % 120) * math.pi / 180 * r < .08), STEEL)
    paint(m, (r < .4) & (abs(Y) < .25), GOLD)
    near = np.minimum(a, 40 - a) * math.pi / 180 * r
    paint(m, (abs(r - 3) < .24) & (near < .24) & (Y > .1) & (Y < .25), COPPER)
    paint(m, (np.hypot(r - 3, near) < .14) & (Y > .2) & (Y < .75), GLOW)
    return m


def orrery(x, y, z):
    """The stand and the sun of the orrery. Its rings turn, so they are separate."""
    X, Z = x - .5, z - .5
    r, a, m = np.hypot(X, Z), np.arctan2(X, Z), np.zeros(X.shape, np.uint8)
    paint(m, (y < .5) & (r < 3.2), STONE)
    paint(m, (y >= .5) & (y < 1) & (r < 2.5), STEEL)
    paint(m, (abs(y - .5) < .08) & (r < 3.26), GOLD)
    paint(m, (y >= 1) & (y < 1.12) & (r < 2.55) & (r > 2.3), GOLD)
    stem = .42 + .75 * np.clip(1 - (y - 1) / 1.6, 0, 1) ** 2 + .05 * (np.sin(a * 8) > 0)
    paint(m, (y >= 1) & (y < 6.6) & (r < stem), STEEL)
    for v in (2.9, 4.6, 6.3):
        paint(m, (abs(y - v) < .12) & (r < .68), GOLD)
    S = np.sqrt(X ** 2 + Z ** 2 + (y - 8.5) ** 2)
    paint(m, S < 1.75, GLOW)
    paint(m, (S < 1.95) & (np.minimum(abs(y - 8.5), abs(np.sin(a * 2)) * r) < .13), GOLD)
    return m


def orbit(radius, tilt, turn, worlds):
    """One ring of the orrery, tilted, carrying small worlds: (angle, size, material, second material)."""
    def shape(x, y, z):
        X, Y, Z = x - .5, y - .5, z - .5
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        P, Q = X * c + Z * s, Z * c - X * s
        r, h, m = np.hypot(X, Z), Y - P * tilt, np.zeros(X.shape, np.uint8)
        a = np.degrees(np.arctan2(Q, P)) % 10
        paint(m, (abs(r - radius) < .16) & (abs(h) < .13), GOLD)
        paint(m, (abs(r - radius) < .26) & (abs(h) < .07) & (np.minimum(a, 10 - a) < 1.2), COPPER)
        for ang, size, one, two in worlds:
            p, q = radius * math.cos(math.radians(ang)), radius * math.sin(math.radians(ang))
            d = np.sqrt((P - p) ** 2 + (Q - q) ** 2 + (Y - p * tilt) ** 2)
            patch = np.sin(P * 3.1 + ang) * np.cos(Q * 2.7) + .8 * np.sin(Y * 3.7) > .15
            paint(m, d < size, two)
            paint(m, (d < size) & patch, one)
        return m
    return shape


def great_coin(x, y, z):
    X, Y, Z = x - .5, y - .5, z - .5
    r, aX, m = np.hypot(Y, Z), abs(X), np.zeros(X.shape, np.uint8)
    paint(m, (r < 2.4) & (aX < .19), GOLD)
    paint(m, (r < 2.4) & (r > 2.1) & (aX < .32), GOLD)
    paint(m, (r < 1.95) & (r > 1.85) & (aX < .26), COPPER)
    n = np.arctan2(Y, Z) / (2 * math.pi) * 9 % 1
    paint(m, (abs(r - 1.6) < .1) & (abs(n - .5) < .09) & (aX < .26), GLOW)
    tri = (Y > -.75) & (abs(Z) < (1.15 - Y) * .55)
    paint(m, tri & (r < 1.4) & (aX < .3), COPPER)
    paint(m, (Y > -.52) & (abs(Z) < (.75 - Y) * .55) & (aX < .3), 0)
    paint(m, (Y > -.52) & (abs(Z) < (.75 - Y) * .55) & (aX < .2), GLOW)
    return m


def lab_bench(x, y, z):
    """The Transmutation Lab's bench: alchemical signs on its front, a still and a row of flasks on top."""
    U, V, W, m = z - .5, y, x, np.zeros(x.shape, np.uint8)
    aU = abs(U)
    paint(m, (aU < 4.35) & (V < 1.05) & (W > .35) & (W < 1.75), STEEL)
    paint(m, (aU < 4.45) & (V < .18) & (W > .25) & (W < 1.85), STONE)
    paint(m, (aU < 4.48) & (V >= 1.05) & (V < 1.22) & (W > .12) & (W < 1.9), GOLD)
    paint(m, (aU < 4.3) & (V >= 1.12) & (V < 1.24) & (W > .3) & (W < 1.75), SEAL)
    for i, u in enumerate((-3.2, -1.6, 0, 1.6, 3.2)):           # fire, water, the Work, air and earth
        q, up = np.hypot(U - u, V - .62), 1 if i % 4 == 0 else -1
        paint(m, (q < .4) & (q > .31) & (W > .22) & (W < .4), GOLD)
        t = (V - .62) * up
        tri = lambda k: (t > -.16 * k) & (abs(U - u) < (.26 * k - t) * .62)
        paint(m, (tri(1) & ~tri(.55) if i != 2 else q < .15) & (W > .2) & (W < .4), GLOW)
        if i in (1, 3):
            paint(m, (abs(V - .6) < .03) & (abs(U - u) < .2) & (W > .2) & (W < .4), GLOW)
        paint(m, (abs(U - u - .8) < .07) & (V < 1.05) & (W > .22) & (W < .4), GOLD)

    def flask(u, w, r, h, liquid):
        """A round flask in a metal shell, open at the front so the liquid shows."""
        q = np.sqrt((U - u) ** 2 + (W - w) ** 2 + (V - 1.24 - r) ** 2)
        axis = np.hypot(U - u, W - w)
        paint(m, (q < r) & (V >= 1.24), liquid)
        paint(m, (q < r + .05) & (V >= 1.24) & (abs(V - 1.24 - r) < .05), GOLD)
        paint(m, (axis < r * .36) & (V > 1.24 + r * 1.8) & (V < 1.24 + r * 2 + h), PALE)
        paint(m, (axis < r * .5) & (abs(V - 1.24 - r * 2 - h) < .05), GOLD)

    for u, w, r, h, liquid in ((-3.8, .95, .3, .3, GLOW), (-3, 1.15, .24, .45, SEA), (-2.3, .85, .28, .25, COPPER),
                               (2.5, 1.1, .3, .4, MOSS), (3.2, .85, .24, .3, GLOW), (3.85, 1.15, .28, .3, ROBE)):
        flask(u, w, r, h, liquid)
    # the still: a kettle on a burner, and a beak that drips into a bowl
    axis = np.hypot(U - 1.7, W - 1.05)
    paint(m, (axis < .34) & (V >= 1.24) & (V < 1.36), GOLD)
    paint(m, (axis < .2) & (V >= 1.36) & (V < 1.5), GLOW)
    ball = np.sqrt(axis ** 2 + (V - 1.92) ** 2)
    paint(m, ball < .45, COPPER)
    paint(m, (axis < .48) & (abs(V - 1.92) < .05), GOLD)
    paint(m, (axis < .17) & (V > 2.3) & (V < 2.6), COPPER)
    paint(m, np.sqrt(axis ** 2 + (V - 2.62) ** 2) < .23, COPPER)
    beak = 2.62 - (1.7 - U) * .75
    paint(m, (U < 1.7) & (U > .45) & (abs(V - beak) < .09) & (abs(W - 1.05) < .09), COPPER)
    bowl = np.hypot(U - .4, W - 1.05)
    paint(m, (bowl < .3) & (V >= 1.24) & (V < 1.44), PALE)
    paint(m, (bowl < .23) & (V >= 1.36) & (V < 1.48), GLOW)
    paint(m, (abs(U + 1.35) < .42) & (abs(W - .95) < .32) & (V >= 1.24) & (V < 1.32), PALE)     # the open book
    paint(m, (abs(U + 1.35) < .03) & (abs(W - .95) < .32) & (V >= 1.24) & (V < 1.35), GOLD)
    return m

BIG, SMALL = 20, 9
_span = math.hypot(6, 6)
_pb, _ps = _span * BIG / (BIG + SMALL), _span * SMALL / (BIG + SMALL)
_line = math.atan2(6, -6)                                       # from the big gear to the small one


def flat_gear(pitch, teeth, phase):
    """A gear centred on its anchor block, facing east and west."""
    base = gear(0, 0, pitch, teeth, phase)
    return lambda x, y, z: base(x + 9, y, z)


# name: shape, voxels per block, corner block, size in blocks, light, is it placed in more than one direction
SCULPTURES = {
    "forge_anvil": (at_centre(forge_anvil, 1.4, 21), 8, (-9, 0, -4), (18, 8, 9), 9, False),
    "forge_hammer": (hammer, 8, (-5, -3, -4), (11, 14, 9), 0, False),
    "forge_gear": (flat_gear(_pb, BIG, _line), 8, (0, -7, -7), (1, 15, 15), 0, False),
    "forge_pinion": (flat_gear(_ps, SMALL, _line + math.pi + math.pi / SMALL), 8, (0, -4, -4), (1, 9, 9), 0, False),
    "forge_hearth": (hearth, 16, (0, 0, -4), (2, 5, 9), 13, True),
    "forge_circle": (floor_seal(12.2, 8.9, False), 8, (-13, 0, -13), (27, 1, 27), 5, False),
    "island_gate": (gate(False), 16, (0, 0, -3), (2, 10, 7), 11, True),
    "sealed_gate": (gate(True), 16, (0, 0, -3), (2, 10, 7), 3, True),
    "return_portal": (return_portal, 8, (-2, -7, -7), (5, 15, 15), 13, True),
    "judge": (judge, 16, (0, 0, -2), (3, 9, 5), 10, True),
    "tribunal_seal": (floor_seal(5.4, 3.9, True), 16, (-6, 0, -6), (13, 1, 13), 11, False),
    "chandelier": (chandelier, 8, (-4, -1, -4), (9, 3, 9), 14, False),
    "brazier": (brazier, 16, (0, 0, 0), (1, 3, 1), 14, False),
    "bench": (bench, 16, (0, 0, -1), (1, 1, 3), 0, True),
    "shelf": (shelf, 16, (0, 0, -1), (1, 3, 3), 4, True),
    "tool_rack": (tool_rack, 16, (0, 0, -1), (1, 3, 3), 0, True),
    "coin_counter": (lab_bench, 16, (0, 0, -4), (2, 3, 9), 8, True),      # keeps its old id: HubEvents.java goes by it
    "great_coin": (great_coin, 8, (0, -3, -3), (1, 7, 7), 0, False),
    "orrery": (orrery, 8, (-4, 0, -4), (9, 11, 9), 14, False),
    "world_pedestal": (world_pedestal, 16, (0, 0, 0), (1, 1, 1), 7, False),
    "way_stone": (way_stone, 16, (0, 0, 0), (1, 2, 1), 12, False),
    "planet_green": (planet(MOSS, SEA), 16, (0, 0, 0), (1, 1, 1), 0, False),
    "planet_ember": (planet(GOLD, COPPER), 16, (0, 0, 0), (1, 1, 1), 0, False),
    "planet_violet": (planet(GLOW, ROBE), 16, (0, 0, 0), (1, 1, 1), 0, False),
    "planet_pale": (planet(PALE, SEA), 16, (0, 0, 0), (1, 1, 1), 0, False),
    "planet_dark": (planet(STEEL, STONE), 16, (0, 0, 0), (1, 1, 1), 0, False),
    "trophy_island": (trophy_island, 16, (0, 0, 0), (1, 1, 1), 0, False),
    "ending_returned": (ending_returned, 16, (0, 0, 0), (1, 1, 1), 0, False),
    "ending_replaced": (ending_replaced, 16, (0, 0, 0), (1, 1, 1), 0, False),
    "orbit_inner": (orbit(3.4, .3, 20, ((0, .55, GLOW, COPPER), (190, .45, PALE, STEEL))), 8, (-5, -3, -5), (11, 7, 11), 0, False),
    "orbit_middle": (orbit(5.2, -.22, 75, ((40, .85, MOSS, SEA), (210, .6, GOLD, COPPER))), 8, (-7, -3, -7), (15, 7, 15), 0, False),
    "orbit_outer": (orbit(7.1, .16, 140, ((100, 1.05, SEA, MOSS), (230, .7, SEAL, GLOW), (340, .8, PALE, SEA))), 8, (-9, -3, -9), (19, 7, 19), 0, False),
}
# sculptures that move. Each has its own invisible block, and the mod draws the parts around it.
# spin: axis and degrees a second. strike: how far it falls, and the ticks between blows.
MOVERS = {
    "forge_hammer": {"strike": 4.4, "every": 160}, "forge_gear": {"spin": "x", "speed": 9},
    "forge_pinion": {"spin": "x", "speed": -20}, "great_coin": {"spin": "y", "speed": 40},
    "orbit_inner": {"spin": "y", "speed": 16}, "orbit_middle": {"spin": "y", "speed": -9}, "orbit_outer": {"spin": "y", "speed": 5},
}
# particles and sound near a sculpture: particle, chance a tick, sound, chance a tick, volume
EFFECTS = {
    "island_gate": ["minecraft:portal", .1, "alekseysprestige:gate.hum", .0004, .3],
    "return_portal": ["minecraft:portal", .06, "alekseysprestige:gate.hum", .0004, .35],
    "way_stone": ["minecraft:portal", .2, "", 0, 0],
    "sealed_gate": ["minecraft:witch", .004, "", 0, 0],
    "forge_hearth": ["minecraft:witch", .03, "alekseysprestige:forge.rumble", .002, .6],
    "brazier": ["minecraft:witch", .15, "minecraft:block.campfire.crackle", .03, .4],
    "tribunal_seal": ["minecraft:enchant", .06, "minecraft:block.beacon.ambient", .0008, .3],
    "orrery": ["minecraft:end_rod", .01, "minecraft:block.amethyst_block.chime", .001, .5],
    "coin_counter": ["minecraft:witch", .02, "minecraft:block.brewing_stand.brew", .0008, .3],
    "forge_anvil": ["minecraft:electric_spark", .01, "", 0, 0],
}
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


def model(grid, hidden, at, res, veil):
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
                key = f"{veil}_{at[2]}_{at[1]}" if k == VEIL else NAMES[k]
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
    # the veils: one swirl each, cut into a tile per block, every tile looping in step
    swirl(out, "veil", 7, 10, 3.5, 3.3, range(7), range(2, 5), 24)
    swirl(out, "rift", 15, 15, 7.5, 7.5, range(2, 13), range(2, 13), 12)


def swirl(out, name, wide, high, cu, cv, rows, columns, frames):
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
    deep, mid, hot = rgb("#3a1266"), rgb("#b56cff"), rgb("#f7e2ff")
    v, u = np.mgrid[0:high * 16, 0:wide * 16] + .5
    big = name == "rift"
    U, V = u / 16 - cu, high - v / 16 - cv
    r, a = np.hypot(U * (.62 if big else 1.5), V * (.62 if big else 1)), np.arctan2(V, U * (1 if big else 1.5))
    sheets = []
    for f in range(frames):
        t = 2 * np.pi * f / frames
        s = .5 + .5 * np.sin(2 * a + 3.2 * r - t) + .16 * np.sin(5 * a - 6 * r + 2 * t)
        s = np.clip(s * .75 + .75 * np.exp(-r * 1.6), 0, 1)
        s = (np.round(s * 7) / 7)[..., None]
        sheets.append(np.where(s < .55, deep + (mid - deep) * s / .55, mid + (hot - mid) * (s - .55) / .45))
    for cy in rows:
        for cz in columns:
            tile = [s[(high - 1 - cy) * 16:(high - cy) * 16, cz * 16:(cz + 1) * 16] for s in sheets]
            Image.fromarray(np.vstack(tile).clip(0, 255).astype(np.uint8)).save(out / f"{name}_{cz}_{cy}.png")
            (out / f"{name}_{cz}_{cy}.png.mcmeta").write_text('{"animation": {"frametime": %d}}\n' % (48 // frames))


def main():
    models, tex = ASSETS / "models/block/sculpt", ASSETS / "textures/block/sculpt"
    for d in (models, tex):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    (ASSETS / "blockstates").mkdir(exist_ok=True)
    textures(tex)
    (models / "unseen.json").write_text(json.dumps({"textures": {"particle": f"{MOD}:block/sculpt/steel"}}) + "\n")
    parts, blocks = {}, {}
    for name, (shape, res, corner, size, light, turns) in SCULPTURES.items():
        axes = [corner[i] + (np.arange(size[i] * res) + .5) / res for i in range(3)]
        grid = shape(*np.meshgrid(*axes, indexing="ij"))
        full = np.pad(grid > 0, 1)
        hidden = {n: np.roll(full, -s, a)[1:-1, 1:-1, 1:-1] for n, (a, s) in FACES.items()}
        shapes, seen, where, count = [], {}, {}, 0
        for at in np.ndindex(*size):
            m = model(grid, hidden, at, res, "rift" if name == "return_portal" else "veil")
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
        if len(seen) == 1:              # the game refuses a property with one value, so these get a spare second part
            shapes.append([])
        variants = {f"facing={side},part={n}" if turns else f"part={n}":
                    {"model": f"{MOD}:block/sculpt/{name}_{min(n, len(seen) - 1)}", **({"y": turn} if turn else {})}
                    for side, turn in TURNS.items() if turns or not turn for n in range(len(shapes))}
        (ASSETS / f"blockstates/{name}.json").write_text(json.dumps({"variants": variants}, separators=(",", ":")) + "\n")
        blocks[name] = {"light": light, "turns": turns, "shapes": shapes}
        if name in EFFECTS:
            blocks[name]["effect"] = EFFECTS[name]
        if name in MOVERS:
            (ASSETS / f"blockstates/{name}_mover.json").write_text(json.dumps({"variants": {"": {"model": f"{MOD}:block/sculpt/unseen"}}}) + "\n")
            reach = max(max(abs(c), abs(c + s)) for c, s in zip(corner, size))
            blocks[name]["mover"] = {**MOVERS[name], "reach": reach,
                                     "parts": [[*map(int, k.split(",")), n] for k, n in where.items()]}
        parts[name] = where
        print(f"{name}: {len(where)} blocks, {len(seen)} parts, {count} boxes")
    (ASSETS.parents[1] / "sculptures.json").write_text(json.dumps(blocks, separators=(",", ":")) + "\n")
    (HERE / "sculpt_parts.json").write_text(json.dumps(parts, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
