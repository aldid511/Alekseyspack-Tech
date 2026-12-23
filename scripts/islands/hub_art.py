#!/usr/bin/env python3
"""Makes the hub's paintings and the skins of its people, and writes both into the prestige mod.

Paintings are cut from the pack's own artwork: docs/theme/reference and scripts/quests/art. Each needs a crop (as
fractions: left, top, right, bottom) and a size in blocks. Skins are drawn here.
Run: python3 scripts/islands/hub_art.py [folder with the pictures]   (needs pillow)
"""
import json, pathlib, shutil, sys

from PIL import Image, ImageDraw, ImageEnhance

ROOT = pathlib.Path(__file__).resolve().parents[2]
RES = ROOT / "custom-mods/alekseysprestige/src/main/resources"
MOD = "alekseysprestige"
FOLDERS = [pathlib.Path(p) for p in sys.argv[1:]] + [ROOT / "docs/theme/reference", ROOT / "scripts/quests/art"]
FULL = (0, 0, 1, 1)
# name: picture, crop, blocks wide, blocks high, brightness
PAINTINGS = {
    "backdrop_left": ("hero", (0, .02, .5, .845), 16, 15, 1.7), "backdrop_right": ("hero", (.5, .02, 1, .845), 16, 15, 1.7),
    "island_classic": ("classic", (.2, .16, .8, .76), 5, 5, 1.5), "island_lone_tree": ("lonetree", (.2, .18, .8, .78), 5, 5, 1.5),
    "island_sapling": ("sapling", (.27, .27, .73, .73), 5, 5, 1.5), "island_pond": ("pond", (.18, .18, .82, .82), 5, 5, 1.5),
    "island_old_school": ("oldschool", (.2, .16, .8, .76), 5, 5, 1.5), "sigil": ("sigil", (.12, .12, .88, .88), 5, 5, 1.2),
    "judge_left": ("tribunal", (.19, .16, .37, .88), 3, 7, 1.3), "judge_middle": ("tribunal", (.41, .04, .59, .76), 3, 7, 1.3),
    "judge_right": ("tribunal", (.64, .16, .82, .88), 3, 7, 1.3), "tribunal": ("tribunal", (.1, .05, .9, .95), 8, 5, 1.3),
    "stranded": ("island_life", (.12, .02, .88, .98), 4, 4, 1.4), "sifting": ("ores_from_dust", (.1, .02, .9, .98), 4, 3, 1.3),
    "crops": ("mystical_breeding", (.05, .02, .6, .98), 3, 4, 1.3), "aqueduct": ("create", (.3, .02, 1, .72), 4, 3, 1.3),
    "cogs": ("create", (.1, .5, .7, 1), 4, 3, 1.3), "menagerie": ("resource_animals", (.0, .05, 1, .85), 8, 5, 1.4),
    "foundry": ("immersive_engineering", (0, .1, 1, .95), 4, 3, 1.4), "laboratory": ("mekanism", (0, .0, .62, .85), 4, 4, 1.3),
    "library": ("storage", (.12, .02, .88, .98), 4, 4, 1.3), "crystals": ("storage", (.3, .05, .7, .95), 3, 5, 1.3),
    "harbour": ("gear", (.42, .0, 1, .56), 5, 4, 1.5), "airship": ("gear", (0, .5, .5, 1), 4, 3, 1.5),
    "arena": ("beyond_the_wither", (.05, .02, .95, .98), 8, 6, 1.5), "worlds": ("new_worlds", (.14, 0, .86, .98), 8, 8, 1.6),
    "heavens": ("hero", (.02, .03, .5, .6), 8, 6, 1.7), "sigil_small": ("sigil", (.12, .12, .88, .88), 3, 3, 1.25),
    "sigil_banner": ("sigil", (.3, .1, .7, .9), 2, 4, 1.25),
}


def paintings():
    art, data = RES / f"assets/{MOD}/textures/painting", RES / f"data/{MOD}/painting_variant"
    for d in (art, data):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
    cache = {}
    for name, (src, (l, t, r, b), w, h, light) in PAINTINGS.items():
        if src not in cache:
            found = [f for d in FOLDERS for f in sorted(d.glob(src + ".jp*g"))]
            if not found:
                sys.exit(f"no picture called {src} in {', '.join(map(str, FOLDERS))}")
            cache[src] = Image.open(found[0]).convert("RGB")
        im = cache[src]
        im = im.crop((round(l * im.width), round(t * im.height), round(r * im.width), round(b * im.height)))
        k = min(im.width / w, im.height / h)                    # keep the middle, so nothing is stretched
        x, y = (im.width - k * w) / 2, (im.height - k * h) / 2
        px = 32 if max(w, h) > 8 else 48
        im = im.resize((w * px, h * px), Image.LANCZOS, (x, y, x + k * w, y + k * h))
        im = ImageEnhance.Brightness(im).enhance(light)
        if not name.startswith("backdrop"):                     # a thin gold frame
            d = ImageDraw.Draw(im)
            for i, c in enumerate(("#6d5318", "#d4af37", "#d4af37", "#9a7b20", "#1b0d32")):
                d.rectangle((i, i, im.width - 1 - i, im.height - 1 - i), outline=c)
        im.quantize(128, dither=Image.Dither.NONE).save(art / f"{name}.png")
        (data / f"{name}.json").write_text(json.dumps({"asset_id": f"{MOD}:{name}", "width": w, "height": h}) + "\n")
    print(len(PAINTINGS), "paintings")


# role: robe, robe shadow, trim, skin, hood up, mask, apron
PEOPLE = {
    "exile": ("#5f3591", "#4a2673", "#8a6a3a", "#c49a7c", True, False, None),
    "exile_grey": ("#4d4458", "#3a3344", "#7e5379", "#8a5f48", True, False, None),
    "exile_wine": ("#6b2f5a", "#522244", "#9a7b20", "#e0b898", False, False, None),
    "forgemaster": ("#33283f", "#261d30", "#d4af37", "#a87455", False, False, "#6d463c"),
    "smith": ("#4a3a55", "#392c42", "#8a6a3a", "#c49a7c", False, False, "#5a4030"),
    "quartermaster": ("#4b2478", "#371858", "#e6c65c", "#dcb08e", False, False, "#8a6a3a"),
    "merchant": ("#7a4a2a", "#5f381f", "#d4af37", "#8a5f48", True, False, "#4b2478"),
    "archivist": ("#2f3a6b", "#232c52", "#d4af37", "#e0b898", True, False, None),
    "gatekeeper": ("#2b1247", "#1f0c34", "#b56cff", "#c49a7c", True, True, None),
    "stargazer": ("#1f2a5c", "#161e44", "#f0c4ff", "#a87455", True, False, None),
    "herald": ("#6a38a6", "#54298a", "#d4af37", "#dcb08e", False, False, "#d4af37"),
    "guard": ("#2b2138", "#1c1428", "#d4af37", "#c49a7c", True, True, None),
    "gardener": ("#3f5a35", "#2f4527", "#8a6a3a", "#c49a7c", True, False, "#5a4030"),
}


def skin(robe, shade, trim, face, hood, mask, apron):
    """A 64x64 player skin: a long robe, folds, a trimmed hem, and a hood or hair on the outer layer."""
    im = Image.new("RGBA", (64, 64))
    d = ImageDraw.Draw(im)

    def box(u, v, w, h, dep, paint):
        """Calls paint(face name, left, top, width, height) for the six faces of a box in the skin layout."""
        for n, x, y, ww, hh in (("top", u + dep, v, w, dep), ("bottom", u + dep + w, v, w, dep), ("right", u, v + dep, dep, h),
                                ("front", u + dep, v + dep, w, h), ("left", u + dep + w, v + dep, dep, h),
                                ("back", u + 2 * dep + w, v + dep, w, h)):
            paint(n, x, y, ww, hh)

    def fill(x, y, w, h, c):
        if w > 0 and h > 0:
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)

    def cloth(hem, folds=True):
        def paint(n, x, y, w, h):
            fill(x, y, w, h, robe)
            if n in ("top", "bottom"):
                return
            for i in range(x, x + w):
                if folds and (i - x) % 3 == 1:
                    fill(i, y + 1, 1, h - 1, shade)
            if hem:
                fill(x, y + h - 2, w, 1, trim); fill(x, y + h - 1, w, 1, shade)
        return paint

    hair = "#2a1d1a"

    def head(n, x, y, w, h):
        fill(x, y, w, h, face if n in ("front", "bottom") else hair)
        if n in ("right", "left"):
            fill(x + (4 if n == "right" else 0), y + 3, 4, 5, face)
        if n == "front":
            fill(x, y, w, 2, hair)
            if mask:
                fill(x + 1, y + 1, 6, 7, "#c39d34"); fill(x + 3, y + 4, 2, 2, "#e6c65c"); fill(x + 1, y + 7, 6, 1, "#9a7b20")
            eyes = "#f0c4ff" if mask else "#3a1266"
            for ex in (1, 5):
                fill(x + ex, y + 4, 2, 1, "#1b0d32" if mask else "#ffffff"); fill(x + ex + (ex == 1), y + 4, 1, 1, eyes)
            if not mask:
                fill(x + 3, y + 6, 2, 1, "#7a4a3a")
    box(0, 0, 8, 8, 8, head)

    def cowl(n, x, y, w, h):
        if n == "front":
            fill(x, y, w, 2, robe); fill(x, y, 1, h, robe); fill(x + w - 1, y, 1, h, robe); fill(x + 1, y + 2, w - 2, 1, trim)
        elif n != "bottom":
            fill(x, y, w, h, robe)
            for i in range(x + 1, x + w, 3):
                fill(i, y, 1, h, shade)
    if hood:
        box(32, 0, 8, 8, 8, cowl)

    def body(n, x, y, w, h):
        cloth(False)(n, x, y, w, h)
        if n == "front":
            fill(x + 3, y, 2, h, shade); fill(x + 2, y, 1, h, trim); fill(x + 5, y, 1, h, trim)
            if apron:
                fill(x + 1, y + 3, 6, h - 3, apron); fill(x + 1, y + 3, 6, 1, trim)
        if n not in ("top", "bottom"):
            fill(x, y + 9, w, 1, trim)
    box(16, 16, 8, 12, 4, body)
    for u, v in ((40, 16), (32, 48)):                           # arms: sleeves, then hands
        box(u, v, 4, 12, 4, cloth(False))
        box(u, v, 4, 12, 4, lambda n, x, y, w, h: (fill(x, y + 9, w, 1, trim), fill(x, y + 10, w, 2, face)) if n not in ("top", "bottom") else
            fill(x, y, w, h, face) if n == "bottom" else None)
    for u, v in ((0, 16), (16, 48)):
        box(u, v, 4, 12, 4, cloth(True))
    # the skirt of the robe, on the outer layer of the body and legs
    for u, v in ((0, 32), (0, 48)):
        box(u, v, 4, 12, 4, lambda n, x, y, w, h: cloth(True)(n, x, y, w, h - 1) if n not in ("top", "bottom") else None)

    def mantle(n, x, y, w, h):
        if n not in ("top", "bottom"):
            fill(x, y, w, 3, shade); fill(x, y + 3, w, 1, trim)
    box(16, 32, 8, 12, 4, mantle)
    return im


def main():
    paintings()
    out = RES / f"assets/{MOD}/textures/entity/npc"
    out.mkdir(parents=True, exist_ok=True)
    for role, look in PEOPLE.items():
        skin(*look).save(out / f"{role}.png")
    print(len(PEOPLE), "skins")


if __name__ == "__main__":
    main()
