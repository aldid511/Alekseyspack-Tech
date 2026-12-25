#!/usr/bin/env python3
"""The Dungeon Worldgates' looks: models and textures of the projector, its portal and the recall item, in the prestige
mod, in the pack's colours (docs/theme/THEME.md). Edit this and run it again; don't edit its output.

What takes a tier's colour is drawn in grey here and has tint index 0. The colours are in Dungeon.java."""
import json
import math
import shutil
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "custom-mods/alekseysprestige/src/main/resources"
MOD = "alekseysprestige"
TIERS = 9
RES = 32                # pixels per block of the portal
FRAMES, FRAME_TICKS = 24, 2
WIDE, HIGH = RES, 2 * RES


def write(path, data):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, np.ndarray):
        Image.fromarray(data.clip(0, 255).astype(np.uint8), "RGBA").save(path)
    else:
        path.write_text(json.dumps(data, indent=1) + "\n")


# ---------------------------------------------------------------- the portal
def arch(x, y, inset):
    """How far a point is inside the arched doorway, in pixels: straight sides and a round top, like the island gates."""
    half = WIDE / 2 - inset
    shoulder = HIGH - WIDE / 2
    return np.where(y > shoulder, half - np.hypot(x, y - shoulder), np.minimum(half - abs(x), y - inset))


def portal(frame):
    """One frame as light (0 to 1, coloured in the game), white highlights, and how solid each is."""
    v, u = np.mgrid[0:HIGH, 0:WIDE] + .5
    x, y = u - WIDE / 2, HIGH - v
    turn = 2 * math.pi * frame / FRAMES
    inside = arch(x, y, 2)
    # the island gates' swirl: two arms, a finer ripple and a bright middle, in steps so it stays pixel art
    X, Y = x / RES * 4.4, (y - HIGH * .5) / RES * 2.3
    r, a = np.hypot(X, Y), np.arctan2(Y, X)
    s = .5 + .5 * np.sin(2 * a + 2.6 * r - turn) + .16 * np.sin(5 * a - 4 * r + 2 * turn)
    s = np.clip(s * .7 + .75 * np.exp(-r * 1.3), 0, 1)
    s = np.round(s * 7) / 7
    # what makes it a hologram: scan lines, and a band of light that climbs through it
    lines = np.where(np.floor(v) % 4 == 3, .55, 1)
    band = np.exp(-((((y / HIGH - frame / FRAMES) % 1) - .5) * 14) ** 2)
    light = np.clip((.3 + .7 * s) * lines + .3 * band, 0, 1)
    alpha = np.where(inside > 0, np.clip(.62 + .25 * s + .1 * band, 0, .93) * np.where(lines < 1, .8, 1), 0)
    # a thin bright frame, and marks running along it
    edge = (inside > 0) & (inside <= 1.5)
    light, alpha = np.where(edge, 1, light), np.where(edge, 1, alpha)
    white = np.where((inside > 0) & (s > .7), .75 * (s - .7) / .3, 0) * lines
    side = (y > 6) & (inside > 0)
    along = np.where(y > HIGH - WIDE / 2, HIGH + np.arctan2(x, y - HIGH + WIDE / 2) * 14, np.where(x < 0, y, 2 * HIGH - y))
    white = np.where(edge & side & ((along - frame) % 24 < 3), 1, white)
    white = np.where(side & (inside > 3.5) & (inside <= 4.5) & (np.floor(along / 2) % 6 == 0), .55, white)
    return light, alpha, white


def halves(sheets, name):
    """Cuts a stack of frames into the lower and the upper block."""
    for half, rows in (("upper", slice(0, RES)), ("lower", slice(RES, HIGH))):
        write(f"assets/{MOD}/textures/block/worldgate/{name}_{half}.png", np.vstack([s[rows] for s in sheets]))
        write(f"assets/{MOD}/textures/block/worldgate/{name}_{half}.png.mcmeta", {"animation": {"frametime": FRAME_TICKS}})


def rgba(value, alpha):
    return np.dstack([value * 255] * 3 + [alpha * 255])


def portal_model(half):
    def pane(z, texture, tint):
        face = {"texture": texture, "uv": [0, 0, 16, 16], **({"tintindex": 0} if tint else {})}
        return {"from": [0, 0, z], "to": [16, 16, z], "shade": False, "faces": {"north": face, "south": face},
                "neoforge_data": {"block_light": 15, "sky_light": 15}}
    tex = f"{MOD}:block/worldgate"
    # the highlights lie just off both sides of the light, so they never share a plane with it
    return {"render_type": "minecraft:translucent", "ambientocclusion": False,
            "textures": {"particle": f"{MOD}:block/sculpt/glow", "light": f"{tex}/light_{half}", "white": f"{tex}/white_{half}"},
            "elements": [pane(8, "#light", True), pane(7.9, "#white", False), pane(8.1, "#white", False)]}


# ---------------------------------------------------------------- the projector
def box(a, b, texture, glow=False, tint=False, only=None):
    face = {"texture": "#" + texture, **({"tintindex": 0} if tint else {})}
    e = {"from": a, "to": b, "faces": {s: dict(face) for s in only or ("north", "south", "east", "west", "up", "down")}}
    if glow:
        e.update({"shade": False, "neoforge_data": {"block_light": 15, "sky_light": 15}})
    return e


def turned(e, angle, axis="y", origin=(8, 0, 8)):
    return {**e, "rotation": {"angle": angle, "axis": axis, "origin": list(origin)}}


def projector():
    """An eight-sided steel dish with a gold rim, four claws and a lens that shines in the tier's colour."""
    parts = []
    for angle in (0, 45):                                               # two crossed plates make eight sides
        lift = angle / 4500                                             # so their tops don't fight over the same height
        parts += [turned(box([4.4, 0, 1], [11.6, 1.6 + lift, 15], "steel"), angle),
                  turned(box([1, 0, 4.4], [15, 1.6 + lift, 11.6], "steel"), angle),
                  turned(box([5, 1.6, 2], [11, 2.2 + lift, 14], "gold"), angle),
                  turned(box([2, 1.6, 5], [14, 2.2 + lift, 11], "gold"), angle),
                  turned(box([5.4, 2.2, 3.2], [10.6, 2.9 + lift, 12.8], "stone"), angle),
                  turned(box([3.2, 2.2, 5.4], [12.8, 2.9 + lift, 10.6], "stone"), angle)]
    for x in (0, 1):                                                    # a light in the middle of each side
        a, b = ([7, .5, .9], [9, 1.2, 15.1]) if x else ([.9, .5, 7], [15.1, 1.2, 9])
        parts.append(box(a, b, "lens", glow=True, tint=True))
    parts += [box([5.8, 2.9, 5.8], [10.2, 3.5, 10.2], "gold"), box([6.3, 3.5, 6.3], [9.7, 4, 9.7], "lens", glow=True, tint=True),
              box([7.2, 4, 7.2], [8.8, 4.4, 8.8], "spark", glow=True)]
    for quarter in range(4):                                            # claws, leaning in over the lens
        for a, b, t in (([7.3, 2.2, 1.6], [8.7, 4, 3.4], "gold"), ([7.4, 3.8, 2.2], [8.6, 5, 4.2], "steel"),
                        ([7.6, 4.6, 3.8], [8.4, 5.2, 4.8], "spark")):
            for _ in range(quarter):
                a, b = [16 - b[2], a[1], a[0]], [16 - a[2], b[1], b[0]]
            parts.append(box(a, b, t, glow=t == "spark"))
    return parts


def beam():
    """The cone of light from the lens up to the foot of the portal: two crossed panes."""
    parts = []
    for angle in (45, -45):
        parts.append(turned(box([0, 4, 8], [16, 16, 8], "beam", glow=True, tint=True, only=("north", "south")), angle))
        for face in parts[-1]["faces"].values():
            face["uv"] = [0, 0, 16, 12]
    return parts


def projector_model(with_beam):
    sculpt, own = f"{MOD}:block/sculpt", f"{MOD}:block/worldgate"
    return {"parent": "minecraft:block/block", "render_type": "minecraft:translucent", "ambientocclusion": False,
            "textures": {"particle": f"{sculpt}/steel", "steel": f"{sculpt}/steel", "gold": f"{sculpt}/gold", "stone": f"{sculpt}/stone",
                         "lens": f"{own}/lens", "spark": f"{own}/spark", "beam": f"{own}/beam"},
            "elements": projector() + (beam() if with_beam else [])}


# ---------------------------------------------------------------- the hub recall
def recall():
    """A blue flame in a gold ring, 16 pixels square."""
    art = ["................",
           "......ogggo.....",
           "....ogGoooGgo...",
           "...ogo..b..ogo..",
           "..ogo..bB...ogo.",
           "..go...bBb...go.",
           ".ogo..bBWb...ogo",
           ".oG...bWWBb...Go",
           ".oG..bBWWWb...Go",
           ".ogo.bBWWBb..ogo",
           "..go..bBBb...go.",
           "..ogo..bb...ogo.",
           "...ogo.....ogo..",
           "....ogGoooGgo...",
           "......ogggo.....",
           "................"]
    ink = {".": (0, 0, 0, 0), "o": (43, 29, 61, 255), "g": (212, 175, 55, 255), "G": (240, 226, 160, 255),
           "b": (47, 111, 230, 255), "B": (92, 182, 255, 255), "W": (226, 246, 255, 255)}
    return np.array([[ink[c] for c in row] for row in art], float)


def main():
    assets = OUT / f"assets/{MOD}"
    shutil.rmtree(assets / "textures/block/worldgate", ignore_errors=True)
    shutil.rmtree(assets / "models/block/worldgate", ignore_errors=True)
    for old in OUT.rglob("dungeon_worldgate_*.json"):
        old.unlink()
    frames = [portal(f) for f in range(FRAMES)]
    halves([rgba(light, alpha) for light, alpha, _ in frames], "light")
    halves([rgba(np.ones_like(white), white) for _, _, white in frames], "white")
    y, x = np.mgrid[0:16, 0:16] + .5
    ring = np.hypot(x - 8, y - 8)
    write(f"assets/{MOD}/textures/block/worldgate/lens.png", rgba(np.clip(1.15 - ring / 14, .5, 1), np.ones((16, 16))))
    write(f"assets/{MOD}/textures/block/worldgate/spark.png", rgba(np.ones((16, 16)), np.ones((16, 16))))
    v, u = np.mgrid[0:32, 0:32] + .5
    up = np.clip(1 - v / 24, 0, 1)                                      # 0 at the lens, 1 at the portal
    cone = np.abs(u - 16) < 3 + 12 * up
    write(f"assets/{MOD}/textures/block/worldgate/beam.png",
          rgba(np.ones((32, 32)), np.where(cone & (v < 24), .42 - .3 * up, 0) * np.where(np.floor(v) % 4 == 3, .6, 1)))
    write(f"assets/{MOD}/textures/item/hub_recall.png", recall())

    write(f"assets/{MOD}/models/block/worldgate/projector.json", projector_model(True))
    write(f"assets/{MOD}/models/block/worldgate/projector_item.json", projector_model(False))
    for half in ("lower", "upper"):
        write(f"assets/{MOD}/models/block/worldgate/portal_{half}.json", portal_model(half))
    write(f"assets/{MOD}/models/item/hub_recall.json", {"parent": "minecraft:item/handheld", "textures": {"layer0": f"{MOD}:item/hub_recall"}})
    turns = {"north": 0, "east": 90, "south": 180, "west": 270}
    gate = {"variants": {f"facing={side}": {"model": f"{MOD}:block/worldgate/projector", "y": turn} for side, turn in turns.items()}}
    write(f"assets/{MOD}/blockstates/worldgate_way_back.json", gate)
    write(f"assets/{MOD}/blockstates/worldgate_portal.json", {"variants": {
        f"facing={side},half={half}": {"model": f"{MOD}:block/worldgate/portal_{half}", "y": turn}
        for side, turn in turns.items() for half in ("lower", "upper")}})
    for tier in range(1, TIERS + 1):
        name = f"dungeon_worldgate_{tier}"
        write(f"assets/{MOD}/blockstates/{name}.json", gate)
        write(f"assets/{MOD}/models/item/{name}.json", {"parent": f"{MOD}:block/worldgate/projector_item"})
        write(f"data/{MOD}/loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": [
            {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MOD}:{name}"}]}]})


if __name__ == "__main__":
    main()
