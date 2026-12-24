"""Draws the pack's night sky: the moon is replaced by a small solar system (a ringed violet giant with
its moons), so it needs no mod and shows with shaders on and off.

Writes kubejs/assets/minecraft/textures/environment/moon_phases.png, a 4x2 sheet of 128px cells. The game
draws the moon additively, so black is see-through. Each night is one cell, and the moons move along their
orbits from one to the next.

    python3 scripts/art/gen_sky.py
"""
import math
import random
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "kubejs/assets/minecraft/textures/environment/moon_phases.png"
CELL = 128
MID = CELL // 2
TILT = math.radians(-22)

# Dark to light
GIANT = [(46, 17, 73), (86, 44, 128), (132, 74, 186), (181, 108, 255), (240, 196, 255)]
GOLD = [(96, 72, 24), (154, 122, 32), (212, 175, 55), (255, 228, 140)]
ASH = [(52, 40, 66), (110, 92, 128), (170, 154, 188), (232, 224, 240)]
EMBER = [(70, 22, 40), (140, 48, 72), (214, 92, 104), (255, 170, 160)]
TIDE = [(18, 46, 76), (38, 96, 140), (84, 168, 196), (186, 240, 244)]


def turn(x, y):
    c, s = math.cos(TILT), math.sin(TILT)
    return x * c - y * s, x * s + y * c


def sphere(img, cx, cy, r, ramp, bands=0.0, seed=0):
    """A lit ball in flat pixel-art steps, light from the upper left."""
    rng = random.Random(seed)
    wobble = [rng.uniform(-0.55, 0.55) for _ in range(64)]
    for py in range(int(cy - r) - 1, int(cy + r) + 2):
        for px in range(int(cx - r) - 1, int(cx + r) + 2):
            x, y = (px + 0.5 - cx) / r, (py + 0.5 - cy) / r
            d = x * x + y * y
            if d > 1:
                continue
            light = max(0.0, -0.5 * x - 0.55 * y + 0.67 * math.sqrt(1 - d))
            if bands:
                lat = -x * math.sin(TILT) + y * math.cos(TILT)
                light += bands * wobble[int((lat + 1) * 11 + 0.6 * math.sin(x * 5)) % 64]
            step = min(len(ramp) - 1, max(0, int(light * len(ramp))))
            img.putpixel((px, py), ramp[step] + (255,))


def ring(img, front):
    """The giant's gold ring. The far half is drawn before the ball and the near half after it."""
    for py in range(CELL):
        for px in range(CELL):
            x, y = px + 0.5 - MID, py + 0.5 - MID
            u = x * math.cos(TILT) + y * math.sin(TILT)
            v = -x * math.sin(TILT) + y * math.cos(TILT)
            e = math.hypot(u, v / 0.26)
            if not 37 <= e <= 54 or (v > 0) != front or 45 <= e < 47:
                continue
            shade = GOLD[1] if e < 40.5 else GOLD[2] if e < 45 else GOLD[3] if e < 50.5 else GOLD[1]
            img.putpixel((px, py), shade + (255,))


def orbit(img, radius):
    """A faint dotted path for a moon."""
    steps = int(radius * 2.2)
    for i in range(steps):
        a = 2 * math.pi * i / steps
        x, y = turn(math.cos(a) * radius, math.sin(a) * radius * 0.55)
        px, py = int(MID + x), int(MID + y)
        if 0 <= px < CELL and 0 <= py < CELL and img.getpixel((px, py))[:3] == (0, 0, 0):
            img.putpixel((px, py), (92, 60, 130, 255))


def cell(night):
    img = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 255))
    ring(img, front=False)
    sphere(img, MID, MID, 29, GIANT, bands=0.14, seed=9)
    ring(img, front=True)
    # radius, size, colours, start angle (degrees), eighths of a turn each night
    moons = [(55, 7.5, ASH, 200, 1), (59, 5.5, EMBER, 20, 2), (61, 4.5, TIDE, 110, 3)]
    for radius, size, ramp, start, speed in moons:
        orbit(img, radius)
        a = math.radians(start + 45 * speed * night)
        x, y = turn(math.cos(a) * radius, math.sin(a) * radius * 0.55)
        sphere(img, MID + x, MID + y, size, ramp)
    for x, y in [(14, 22), (108, 14), (24, 104), (112, 108), (96, 30)]:
        for dx, dy, c in [(0, 0, ASH[3]), (1, 0, ASH[1]), (-1, 0, ASH[1]), (0, 1, ASH[1]), (0, -1, ASH[1])]:
            if img.getpixel((x + dx, y + dy))[:3] == (0, 0, 0):
                img.putpixel((x + dx, y + dy), c + (255,))
    return img


def main():
    sheet = Image.new("RGBA", (CELL * 4, CELL * 2))
    for night in range(8):
        sheet.paste(cell(night), (night % 4 * CELL, night // 4 * CELL))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT)


if __name__ == "__main__":
    main()
