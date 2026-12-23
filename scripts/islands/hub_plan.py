#!/usr/bin/env python3
"""Draws the top-down plan of the hub, one square per block, to docs/hub/hub-plan.svg.

Run: python3 scripts/islands/hub_plan.py
Coordinates: x east, z south, in blocks from the centre of the World Forge. North is up.
"""
import math, pathlib, random
from html import escape

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/hub/hub-plan.svg"
S = 10                                  # pixels per block
X0, X1, Z0, Z1 = -70, 70, -69, 61       # mapped area in blocks
TOP, PANEL = 120, 600                   # title height, key width
W, H = (X1 - X0 + 1) * S + PANEL, TOP + (Z1 - Z0 + 1) * S

COLOR = {
    "rock": "#2b1d3d", "rock2": "#231733", "floor": "#46305a", "floor2": "#3e2a50", "hall": "#553a66",
    "hall2": "#4c335c", "inlay": "#7e5379", "gold": "#d4af37", "brass": "#8a6a3a", "wall": "#8576a0",
    "column": "#d3b0cf", "carpet": "#6d2fa8", "glow": "#b56cff", "hot": "#f0c4ff", "mod": "#e08a3c",
    "wood": "#6b4a3a", "sealed": "#1a0f28", "crystal": "#9257d6",
}
grid = {}


def put(x, z, m):
    grid[(round(x), round(z))] = m


def disc(cx, cz, r, a, b=None):
    n = int(r) + 1
    for x in range(-n, n + 1):
        for z in range(-n, n + 1):
            if math.hypot(x, z) <= r + .3:
                put(cx + x, cz + z, b if b and (x // 2 + z // 2) % 2 else a)


def ring(cx, cz, r, m, width=1.0, a0=0, a1=360):
    """Part of a circle. Angles run clockwise from north."""
    n = int(r + width) + 1
    for x in range(-n, n + 1):
        for z in range(-n, n + 1):
            a = math.degrees(math.atan2(x, -z)) % 360
            if abs(math.hypot(x, z) - r) <= width / 2 and a0 <= a <= a1:
                put(cx + x, cz + z, m)


def rect(x0, z0, x1, z1, a, b=None):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            put(x, z, b if b and (x // 2 + z // 2) % 2 else a)


def frame(x0, z0, x1, z1, m):
    for x in range(x0, x1 + 1):
        put(x, z0, m); put(x, z1, m)
    for z in range(z0, z1 + 1):
        put(x0, z, m); put(x1, z, m)


def polar(cx, cz, r, deg):
    a = math.radians(deg)
    return round(cx + r * math.sin(a)), round(cz - r * math.cos(a))


def dot(x, z, m, r=1):
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            put(x + dx, z + dz, m)


def bridge(x0, z0, x1, z1, half):
    """A straight or diagonal walkway with a low wall on both sides."""
    n = int(max(abs(x1 - x0), abs(z1 - z0)) * 2)
    dx, dz = x1 - x0, z1 - z0
    l = math.hypot(dx, dz)
    offsets = [k / 2 for k in range(-half * 2 + 1, half * 2)]
    for layer, m in ((offsets, "floor"), ((0,), "inlay"), ((-half, half), "column")):
        for i in range(n + 1):
            for o in layer:
                put(x0 + dx * i / n - dz / l * o, z0 + dz * i / n + dx / l * o, m)


# ------------------------------------------------------------------ the hub
def build():
    # walkways first, so every hall draws over their ends
    bridge(0, -20, 0, -34, 4); bridge(0, 20, 0, 34, 4)
    bridge(20, 0, 32, 0, 4); bridge(-20, 0, -34, 0, 4)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bridge(15 * sx, 15 * sz, 31 * sx, 31 * sz, 3)

    # 1 rotunda: open ring of arches around the forge
    disc(0, 0, 24, "floor", "floor2")
    ring(0, 0, 24, "wall", 1.2)
    for k in range(32):                                    # columns, with the eight ways out left open
        a = k * 11.25
        if k % 4:
            dot(*polar(0, 0, 22.4, a), "column", 0)
            x, z = polar(0, 0, 21.6, a); put(x, z, "column")
    for a, half in ((0, 3), (90, 3), (180, 3), (270, 3), (45, 2), (135, 2), (225, 2), (315, 2)):
        for r in (23, 24, 25):
            for o in range(-half, half + 1):
                x, z = polar(0, 0, r, a + math.degrees(o / r)); put(x, z, "floor")
    ring(0, 0, 17, "inlay"); ring(0, 0, 14, "gold", .9)
    disc(0, 0, 12, "hall", "hall2"); ring(0, 0, 12, "inlay")
    disc(0, 0, 8, "sealed"); ring(0, 0, 8, "brass", .9); disc(0, 0, 4, "glow"); disc(0, 0, 1, "hot")
    for a in range(0, 360, 45):                             # modded pieces set into the furnace foot
        put(*polar(0, 0, 6, a + 22.5), "mod")
    rect(-2, 3, 2, 7, "hot")                                # the hearth faces arrivals
    for k in range(9):
        x, z = polar(0, 0, 11, k * 40); dot(x, z, "brass", 1); put(x, z, "hot")

    # 2 arrival terrace, south
    disc(0, 44, 12, "hall", "hall2"); ring(0, 44, 12, "wall", 1.1, 25, 335)
    ring(0, 44, 8, "gold", .9); ring(0, 44, 5, "inlay"); disc(0, 44, 2, "glow"); put(0, 44, "hot")
    for a in (50, 90, 130, 180, 230, 270, 310):
        dot(*polar(0, 44, 10, a), "column", 0)

    # 3 tribunal, north: a hall ending in a half-round apse
    for x in range(-16, 17):
        for z in range(-64, -31):
            if z >= -48 or math.hypot(x, z + 48) <= 16.3:
                edge = abs(x) == 16 or z == -32 or (z < -48 and math.hypot(x, z + 48) > 15.2)
                put(x, z, "wall" if edge else "hall" if (x // 2 + z // 2) % 2 else "hall2")
    rect(-3, -32, 3, -32, "floor")
    rect(-2, -51, 2, -31, "carpet")
    disc(0, -42, 5, "hall"); ring(0, -42, 5, "gold", .9); ring(0, -42, 3, "glow", .9)
    for z in (-35, -39, -43, -47):
        for x in (-12, 12):
            dot(x, z, "column", 0); put(x + (1 if x > 0 else -1), z, "column")
    for tx, tz in ((-9, -53), (0, -57), (9, -53)):            # stepped plinth, throne, violet fire below it
        rect(tx - 3, tz - 2, tx + 3, tz + 3, "inlay"); rect(tx - 2, tz - 2, tx + 2, tz + 2, "sealed")
        rect(tx - 1, tz - 1, tx + 1, tz, "gold"); rect(tx - 1, tz + 1, tx + 1, tz + 1, "glow")

    # 4 gate hall, east: nine gates in a horseshoe wall, three to a side
    disc(46, 0, 18, "hall", "hall2"); ring(46, 0, 18, "wall", 2.4, 0, 226); ring(46, 0, 18, "wall", 2.4, 314, 360)
    ring(46, 0, 10, "inlay"); ring(46, 0, 6, "gold", .9); disc(46, 0, 3, "mod"); disc(46, 0, 1, "hot")
    for turn, (fx, fz) in enumerate(((-1, 0), (0, 1), (0, -1))):
        for side in (-8, 0, 8):
            back = 14 if side == 0 else 12
            for u in range(-3, 4):
                kind = "column" if abs(u) > 1 else "glow" if turn == 0 or side == 8 else "sealed"
                put(46 - fx * back + abs(fz) * (side + u), -fz * back + abs(fx) * (side + u), kind)

    # 5 market, west
    rect(-62, -13, -34, 13, "hall", "hall2"); frame(-62, -13, -34, 13, "wall"); rect(-34, -3, -34, 3, "floor")
    rect(-54, -1, -35, 1, "carpet"); frame(-59, -5, -55, 5, "wood"); rect(-58, -4, -56, 4, "hall")
    put(-55, 0, "gold"); put(-55, -3, "glow"); put(-55, 3, "glow")
    for x in (-51, -44, -37):
        for s in (-1, 1):
            z0, z1 = sorted((s * 8, s * 12))
            rect(x - 2, z0, x + 2, z1, "wood"); rect(x - 1, z0 + 1, x + 1, z1 - 1, "carpet"); put(x, s * 8, "gold")

    # 6 archive, north-west
    rect(-47, -47, -27, -27, "hall", "hall2"); frame(-47, -47, -27, -27, "wall")
    for z in (-44, -40, -36, -32):
        rect(-45, z, -40, z, "wood"); put(-39, z, "glow")
    for x in (-36, -32):
        rect(x, -45, x, -41, "wood")
    rect(-35, -38, -32, -35, "mod"); rect(-34, -37, -33, -36, "hot")
    # 7 workshop, south-west
    rect(-47, 27, -27, 47, "hall", "hall2"); frame(-47, 27, -27, 47, "wall")
    ring(-41, 41, 4, "mod", 1.2); put(-41, 41, "brass"); ring(-34, 42, 2, "mod", 1.1); put(-34, 42, "brass")
    rect(-45, 30, -42, 33, "brass"); rect(-44, 31, -43, 32, "glow"); rect(-41, 31, -35, 31, "brass")
    for s in (-1, 1):                                       # doorways on the corner facing the rotunda
        for i in range(0, 5):
            put(-27 - i, 27 * s, "floor"); put(-27, (27 + i) * s, "floor")

    # 8 observatory, north-east, and 9 crystal garden, south-east: broken-off rocks
    disc(37, -37, 10, "floor", "floor2"); ring(37, -37, 10, "wall", 1.1, 0, 200); ring(37, -37, 10, "wall", 1.1, 250, 360)
    ring(37, -37, 6.5, "brass", 1); ring(37, -37, 4, "gold", .9)
    for a in range(0, 360, 60):
        for r in (1, 2, 3):
            put(*polar(37, -37, r, a), "brass")
    put(37, -37, "hot")
    disc(37, 37, 10, "floor", "floor2")
    ring(37, 37, 7, "inlay")
    rnd = random.Random(9)
    for _ in range(26):
        a, r = rnd.uniform(-20, 250), rnd.uniform(3, 9)
        x, z = polar(37, 37, r, a)
        dot(x, z, "crystal", 0); put(x + rnd.choice((0, 1)), z, "glow")
    disc(37, 37, 2, "crystal"); put(37, 37, "hot")
    for a in (285, 345):
        dot(*polar(37, 37, 7, a), "column", 0)


def rock():
    """Broken floating rock showing past the edge of the floors."""
    rnd = random.Random(4)
    floor = set(grid)
    halls = {(x, z) for (x, z) in floor if not is_bridge(x, z)}
    wob = [rnd.uniform(0, 6.28) for _ in range(6)]
    out = {}
    for x, z in halls:
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                q = (x + dx, z + dz)
                if q in floor or q in out:
                    continue
                a = math.atan2(q[1], q[0])
                reach = 2 + 1.1 * math.sin(9 * a + wob[0]) + .8 * math.sin(q[0] * .7 + wob[1]) + .8 * math.sin(q[1] * .8 + wob[2])
                if math.hypot(dx, dz) <= reach:
                    out[q] = "rock" if rnd.random() < .7 else "rock2"
    for cx, cz, r in ((-58, -40, 4), (-62, -34, 2), (60, 42, 4), (55, 50, 2), (-20, 55, 3), (62, -52, 3), (18, 56, 2)):
        for x in range(-6, 7):
            for z in range(-6, 7):
                if math.hypot(x * .8, z) <= r + rnd.uniform(-.8, .6):
                    out.setdefault((cx + x, cz + z), "rock" if rnd.random() < .6 else "rock2")
    for k, v in out.items():
        grid.setdefault(k, v)


def is_bridge(x, z):
    d = math.hypot(x, z)
    if d <= 25.5:
        return False
    if (abs(x) <= 5 and 25 < abs(z) < 32) or (abs(z) <= 5 and 25 < abs(x) < 29):
        return True
    return abs(abs(x) - abs(z)) <= 7 and 25 < d < 38 and abs(x) < 28 and abs(z) < 28


# ------------------------------------------------------------------ drawing
def px(x, z):
    return (x - X0) * S, TOP + (z - Z0) * S


def paths():
    rows = {}
    for (x, z), m in grid.items():
        rows.setdefault((m, z), []).append(x)
    d = {}
    for (m, z), xs in sorted(rows.items()):
        xs.sort()
        i = 0
        while i < len(xs):
            j = i
            while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1:
                j += 1
            a, b = px(xs[i], z)
            d.setdefault(m, []).append(f"M{a} {b}h{(j - i + 1) * S}v{S}H{a}z")
            i = j + 1
    return "".join(f'<path fill="{COLOR[m]}" d="{"".join(p)}"/>' for m, p in d.items())


AREAS = [  # number, name, badge position, label position (blocks), what it is, blocks
    (1, "World Forge", (0, -17.5), None, "A half-made world on the anvil, under a falling hammer, with a hearth on each side. 59 blocks tall, in a round hall 49 blocks wide.",
     "Extended Crafting core and pedestals, Draconic energy core, Powah energizing orb"),
    (2, "Arrival terrace", (0, 54.5), (0, 58.5), "Where you land from your island. The forge's hearth faces you.", None),
    (3, "Tribunal", (-13, -61), (0, -66.5), "Three thrones and benches for the onlookers. A prestige brings the team to the seal in the middle, and the key shop opens.", None),
    (4, "Gate hall", (46, -14), (46, -21.5), "Nine gates to islands: five open for the starting ones, four sealed until more are unlocked.",
     "Mekanism teleporter frame and glass, AE2 spatial pylons, RFTools dimension builder"),
    (5, "Market", (-59, -10), (-48, -16.5), "The coin shop counter and six stalls, one per kind of goods, under striped cloth and a turning coin.", None),
    (6, "Archive", (-29.5, -40), (-37, -50.5), "Bookcases and storage around a glowing core.",
     "AE2 controller, fluix and vibrant glass, Create item vault"),
    (7, "Workshop", (-30, 36), (-37, 51.5), "Great cogwheels and a boiler, seen from the walkway.",
     "Create cogwheels, shafts, casings, fluid tank, girders"),
    (8, "Orrery of Worlds", (37, -29.5), (37, -50.5), "A sphere for every world the team has made: click one to visit it. Finished islands stand along the wall, and the endings by the way in.", None),
    (9, "Crystal garden", (37, 44.5), (37, 51.5), "A quiet broken rock overgrown with amethyst. Scenery.", None),
]


def text(x, y, s, size, fill, anchor="start", extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>'


def wrap(s, n):
    lines, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > n:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def badge(x, y, n):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="17" fill="#11081a" stroke="#d4af37" stroke-width="3"/>'
            + text(x, y + 7, str(n), 20, "#d4af37", "middle", 'font-weight="bold"'))


def main():
    build(); rock()
    rnd = random.Random(1)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         'font-family="Palatino Linotype, Palatino, Georgia, serif" role="img" aria-label="Top-down plan of the hub">',
         f'<rect width="{W}" height="{H}" fill="#11081a"/>']
    mw = W - PANEL
    for _ in range(220):
        x, y = rnd.uniform(0, mw), rnd.uniform(TOP, H)
        o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="3" height="3" fill="#b8b0c8" opacity="{rnd.uniform(.15, .6):.2f}"/>')
    o.append(f'<g shape-rendering="crispEdges">{paths()}</g>')
    # block grid, drawn only over what is built
    gx, gz = px(X0, Z0)
    o.append(f'<defs><pattern id="g" x="{gx}" y="{gz}" width="{S}" height="{S}" patternUnits="userSpaceOnUse">'
             f'<path d="M{S} 0H0V{S}" fill="none" stroke="#11081a" stroke-opacity=".28"/></pattern></defs>'
             f'<rect x="0" y="{TOP}" width="{mw}" height="{H - TOP}" fill="url(#g)"/>')
    o.append(text(40, 62, "THE HUB OF THE NINTH ATHANOR", 40, "#d4af37", extra='letter-spacing="4"'))
    xs, zs = [p[0] for p in grid], [p[1] for p in grid]
    halls = [(x, z) for (x, z), m in grid.items() if not m.startswith("rock")]
    w = max(p[0] for p in halls) - min(p[0] for p in halls) + 1
    d = max(p[1] for p in halls) - min(p[1] for p in halls) + 1
    o.append(text(40, 98, f"Plan from above. One square is one block. Built area {w} by {d} blocks. North is up.", 22, "#b8b0c8"))
    for n, name, (bx, bz), lab, *_ in AREAS:
        if lab:
            x, y = px(*lab)
            o.append(text(x + S / 2, y + 8, name, 26, "#e0dce6", "middle", 'stroke="#11081a" stroke-width="6" paint-order="stroke"'))
        x, y = px(bx, bz)
        o.append(badge(x + S / 2, y + S / 2, n))
    # scale bar
    x, y = px(-66, 58)
    o.append(f'<path d="M{x} {y - 8}v8h{20 * S}v-8" fill="none" stroke="#e0dce6" stroke-width="3"/>' + text(x + 10 * S, y - 12, "20 blocks", 20, "#e0dce6", "middle"))
    # key
    kx, y = mw + 10, 60
    o.append(f'<rect x="{mw}" y="0" width="{PANEL}" height="{H}" fill="#261540"/><path d="M{mw} 0V{H}" stroke="#d4af37" stroke-width="2"/>')
    kx = mw + 30
    for n, name, _, _, what, blocks in AREAS:
        o.append(badge(kx + 18, y - 8, n) + text(kx + 50, y, name, 27, "#d4af37"))
        y += 30
        for l in wrap(what, 50):
            o.append(text(kx + 50, y, l, 20, "#e0dce6")); y += 25
        if blocks:
            for l in wrap("Modded: " + blocks, 52):
                o.append(text(kx + 50, y, l, 19, "#e9a567")); y += 24
        y += 27
    o.append(f'<path d="M{kx} {y - 22}H{W - 30}" stroke="#9a7b20"/>'); y += 14
    legend = [("floor", "Deepslate tile floor"), ("wall", "Blackstone walls"), ("column", "Columns and low walls"),
              ("glow", "Violet glow"), ("gold", "Gold trim"), ("brass", "Copper and brass"), ("mod", "Modded blocks"),
              ("wood", "Shelves and stalls"), ("carpet", "Purple carpet"), ("rock", "Broken rock below")]
    for i, (m, t) in enumerate(legend):
        lx, ly = kx + (i % 2) * 275, y + (i // 2) * 32
        o.append(f'<rect x="{lx}" y="{ly - 16}" width="20" height="20" fill="{COLOR[m]}" stroke="#b8b0c8"/>' + text(lx + 30, ly, t, 19, "#e0dce6"))
    o.append("</svg>\n")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(o))
    print(f"wrote {OUT.relative_to(ROOT)}: {w}x{d} blocks, key ends at {y + 4 * 32} of {H}")


if __name__ == "__main__":
    main()
