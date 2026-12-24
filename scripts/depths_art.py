#!/usr/bin/env python3
"""The Athanor rift blocks: textures and models in the prestige mod, in the pack's colours (docs/theme/THEME.md).
Edit this and run it again; don't edit its output."""
import json
import math
import random
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "custom-mods/alekseysprestige/src/main/resources"
MOD = "alekseysprestige"
FRAMES = 16


def rgb(code):
    return tuple(int(code[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def rift(stops):
    """A two-armed swirl that turns once per loop, one frame under the next."""
    strip = Image.new("RGBA", (16, 16 * FRAMES))
    for f in range(FRAMES):
        for y in range(16):
            for x in range(16):
                dx, dy = x - 7.5, y - 7.5
                r = math.hypot(dx, dy)
                wave = 0.5 + 0.5 * math.sin(2 * math.atan2(dy, dx) + r * 0.9 - 2 * math.pi * f / FRAMES)
                t = max(0.0, min(0.999, wave * 0.75 + max(0.0, 1 - r / 6) * 0.6 - 0.1))
                i = t * (len(stops) - 1)
                strip.putpixel((x, f * 16 + y), mix(rgb(stops[int(i)]), rgb(stops[int(i) + 1]), i - int(i)))
    return strip


def plate(base, shade, light, seed):
    """A bevelled plate with a little grain."""
    rng = random.Random(seed)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            c = mix(rgb(base), rgb(shade), rng.random() * 0.5)
            if x == 0 or y == 0:
                c = rgb(light)
            if x == 15 or y == 15:
                c = rgb(shade)
            img.putpixel((x, y), c)
    return img


def box(a, b, texture):
    return {"from": a, "to": b, "faces": {side: {"texture": texture} for side in
                                          ("north", "south", "east", "west", "up", "down")}}


def model(name):
    elements = [box([0, 0, 0], [16, 3, 16], "#stone"), box([0, 13, 0], [16, 16, 16], "#stone")]
    for x in (0, 13):
        for z in (0, 13):
            elements.append(box([x, 3, z], [x + 3, 13, z + 3], "#metal"))
    elements.append(box([3, 3, 3], [13, 13, 13], "#rift"))
    return {"parent": "minecraft:block/block",
            "textures": {"particle": f"{MOD}:block/depths/{name}_rift", "stone": f"{MOD}:block/depths/stone",
                         "metal": f"{MOD}:block/depths/{name}_metal", "rift": f"{MOD}:block/depths/{name}_rift"},
            "elements": elements}


def write(path, data):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, Image.Image):
        data.save(path)
    else:
        path.write_text(json.dumps(data, indent=1) + "\n")


def main():
    tex = f"assets/{MOD}/textures/block/depths"
    write(f"{tex}/stone.png", plate("261540", "11081a", "492c55", 1))
    looks = {"depths_rift": ("out", ["11081a", "2e1149", "b56cff", "f0c4ff"], ("8a6a3a", "4d3a1f", "d4af37")),
             "depths_way_back": ("back", ["11081a", "2b1d3d", "d4af37", "f0c4ff"], ("d4af37", "9a7b20", "f0e2a0"))}
    for block, (name, stops, metal) in looks.items():
        write(f"{tex}/{name}_rift.png", rift(stops))
        write(f"{tex}/{name}_rift.png.mcmeta", {"animation": {"frametime": 2}})
        write(f"{tex}/{name}_metal.png", plate(*metal, seed=2))
        write(f"assets/{MOD}/models/block/{block}.json", model(name))
        write(f"assets/{MOD}/blockstates/{block}.json", {"variants": {"": {"model": f"{MOD}:block/{block}"}}})
    write(f"assets/{MOD}/models/item/depths_rift.json", {"parent": f"{MOD}:block/depths_rift"})
    write(f"data/{MOD}/loot_table/blocks/depths_rift.json", {"type": "minecraft:block", "pools": [
        {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MOD}:depths_rift"}]}]})


if __name__ == "__main__":
    main()
