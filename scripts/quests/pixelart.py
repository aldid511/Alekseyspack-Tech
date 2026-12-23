"""Tiny pixel-art renderer for quest book banners and labels (no fonts or outside art needed).

Text uses a built-in 5x7 bitmap font. Images are drawn at 1 pixel per "texel" and scaled up with
nearest-neighbour, so they stay crisp in game.
"""
from PIL import Image

# 5x7 glyphs, one string per row, '#' = filled.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": [".#.", "##.", ".#.", ".#.", ".#.", ".#.", "###"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    ":": [".", "#", ".", ".", ".", "#", "."],
    "'": ["#", "#", ".", ".", ".", ".", "."],
    "-": ["....", "....", "....", "####", "....", "....", "...."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}


def hexrgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(c1, c2, t):
    return tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


def text_width(text):
    return sum(len(FONT[ch][0]) + 1 for ch in text) - 1


def draw_text(img, x, y, text, color, shadow=None):
    px = img.load()
    for ch in text:
        glyph = FONT[ch]
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    if shadow:
                        px[x + gx + 1, y + gy + 1] = shadow
                    px[x + gx, y + gy] = color
        x += len(glyph[0]) + 1


# Theme colours, from docs/theme/THEME.md
PANEL, VOID = hexrgb("261540"), hexrgb("11081a")
GOLD, GOLD_DIM = hexrgb("d4af37"), hexrgb("9a7b20")
MUTED = hexrgb("b8b0c8")


def banner(title, subtitle="", scale=6):
    """Chapter title plate: gold-framed violet panel, gold title with a drop shadow."""
    title = title.upper()
    subtitle = subtitle.upper()
    text_w = max(text_width(title), text_width(subtitle) if subtitle else 0)
    w = text_w + 16
    h = 7 + 10 + (9 if subtitle else 0)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y in range(h):
        for x in range(w):
            if x in (0, w - 1) and y in (0, h - 1):
                continue
            if x in (0, w - 1) or y in (0, h - 1):
                px[x, y] = GOLD_DIM
            elif x in (1, w - 2) or y in (1, h - 2):
                px[x, y] = VOID
            else:
                px[x, y] = mix(PANEL, VOID, (y / h) * 0.6)
    tx = (w - text_width(title)) // 2
    draw_text(img, tx, 5, title, GOLD, shadow=VOID)
    if subtitle:
        sx = (w - text_width(subtitle)) // 2
        draw_text(img, sx, 15, subtitle, MUTED, shadow=VOID)
    return img.resize((w * scale, h * scale), Image.NEAREST)


def label(text, scale=6):
    """Small section label: gold text on a thin underline, transparent background."""
    text = text.upper()
    base = GOLD
    w = text_width(text) + 2
    h = 11
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_text(img, 0, 0, text, mix(base, (255, 255, 255, 255), 0.35), shadow=mix(base, (0, 0, 0, 255), 0.7))
    px = img.load()
    for x in range(w):
        px[x, 9] = base
        if x % 2 == 0:
            px[x, 10] = mix(base, (0, 0, 0, 255), 0.5)
    return img.resize((w * scale, h * scale), Image.NEAREST)
