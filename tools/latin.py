"""latin.py: Latin glyphs for the game's fonts (docs/fonts.md). `fonts(files)` -> {path: nftr.Font} for the build.

Run directly it draws a sample of every font to work/tmp/latin.png.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import nftr

ROOT = Path(__file__).resolve().parents[1]
ASCII = "".join(map(chr, range(0x20, 0x7F)))
CHARS = ASCII + "—éōū"
CAPITALS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
SPACE = 4

# marks over FontBase's own letters: (letter, rows of the mark from the row above the letter's top, upwards)
ACCENTS = {"é": ("e", [".#", "..#"]), "ō": ("o", ["", "###"]), "ū": ("u", ["", "###"])}

# font: (TrueType file, size in px, baseline row)
RASTER = {
    "Font/FontNewsA.NFTR": ("OldStandardTT/OldStandard-Regular.ttf", 13, 11),
    "Font/FontNewsB.NFTR": ("OldStandardTT/OldStandard-Bold.ttf", 22, 19),
    "Font/FontTegaki.NFTR": ("PatrickHand/PatrickHand-Regular.ttf", 15, 12),
}


# crossword cells, capitals only, centred like the katakana: (TrueType file, size in px, baseline row, advance)
CELLS = {
    "Font/Font5~5.NFTR": ("PatrickHand/PatrickHand-Regular.ttf", 32, 26, 36),
    "Font/Font7~7.NFTR": ("PatrickHand/PatrickHand-Regular.ttf", 20, 16, 22),
    "Font/Font9~9.NFTR": ("PatrickHand/PatrickHand-Regular.ttf", 17, 13, 18),
}


def base_glyphs(font):
    """{char: rows} of the game's own ASCII in FontBase, plus the accented letters and the dash drawn from it."""
    out = {c: font.pixels(font.cmap[ord(c)]) for c in ASCII}
    top = max(v for rows in out.values() for row in rows for v in row)
    for c, (letter, mark) in ACCENTS.items():
        rows = [list(r) for r in out[letter]]
        first = next(y for y, r in enumerate(rows) if any(r))
        for up, line in enumerate(mark, 1):
            for x, v in enumerate(line):
                if v == "#":
                    rows[first - up][x] = top
        out[c] = rows
    # straight: the game's own mark leans like a closing quote, and English opens with it too; same width
    out['"'] = [[top, top, 0, top, top] if y < 3 else [] for y in range(font.h)]
    dash = next(y for y, r in enumerate(out["-"]) if any(r))
    out["—"] = [[top] * 9 if y == dash else [] for y in range(font.h)]
    return out


def bold(rows):
    """Every pixel also inks its right neighbour, where that leaves a gap before the next stroke."""
    return [[a or (b if r_next == 0 else 0) for a, b, r_next in zip([*r, 0], [0, *r], [*r[1:], 0, 0])] for r in rows]


def raster(ttf, size, baseline, height, char):
    """Rows of 0..3 for one TrueType glyph, ink from column 0."""
    font = ImageFont.truetype(str(ROOT / "fonts" / ttf), size)
    im = Image.new("L", (64, height))
    ImageDraw.Draw(im).text((16, baseline), char, fill=255, font=font, anchor="ls")
    box = im.getbbox()
    if not box:
        return []
    im = im.crop((box[0], 0, box[2], height))
    px = im.load()
    rows = [[min(3, (px[x, y] + 32) // 72) for x in range(im.width)] for y in range(height)]
    while rows[0] and not any(r[0] for r in rows):
        rows = [r[1:] for r in rows]
    return rows


def ink(rows):
    return max((x + 1 for r in rows for x, v in enumerate(r) if v), default=0)


def fonts(files):
    """The fonts with proportional Latin added."""
    out = {k: nftr.Font(files[k]) for k in ("Font/FontBase.NFTR", "Font/Font14px.NFTR", "Font/FontBold.NFTR", *RASTER)}
    own = base_glyphs(out["Font/FontBase.NFTR"])
    for name, font in out.items():
        for c in CHARS:
            if name in RASTER:
                ttf, size, baseline = RASTER[name]
                rows = raster(ttf, size, baseline, font.h, c)
            else:
                rows = own[c]
                if name != "Font/FontBase.NFTR":
                    rows = [[v * 3 for v in row] for row in bold(rows)]  # FontBase inks with 1, the others with 3
                if name == "Font/Font14px.NFTR":
                    rows = [[], *rows]
            font.put(c, rows, ink(rows) + 1 if c != " " else SPACE + (font.h > 20) * 3)
    for name, (ttf, size, baseline, advance) in CELLS.items():
        key = next(k for k in files if k.replace("\x81", "") == name)  # the ROM's file name is not valid cp932
        out[key] = nftr.Font(files[key])
        for c in CAPITALS:
            rows = raster(ttf, size, baseline, out[key].h, c)
            out[key].put(c, rows, advance, (advance - ink(rows)) // 2)
    return out


def sample(fonts, lines=(ASCII[:48], ASCII[48:], "Horror at Yatsuhaka: 'Tell me, Kindaichi-san — who died?' Café, Kyūshū")):
    im = Image.new("RGB", (560, sum((f.h + 3) * len(lines) + 6 for f in fonts.values())), "white")
    y = 2
    for font in fonts.values():
        for line in lines:
            x = 2
            for c in line:
                g = font.cmap[ord(c)]
                for dy, row in enumerate(font.pixels(g)):
                    for dx, v in enumerate(row):
                        if v and x + dx < im.width:
                            im.putpixel((x + dx, y + dy), (255 - v * 85,) * 3)
                x += font.widths[g][2]
            y += font.h + 3
        y += 6
    return im


if __name__ == "__main__":
    import formats
    sheet = sample(fonts(formats.gamedata(ROOT / "rom" / "Yatsu Hakamura.nds")))
    (ROOT / "work/tmp").mkdir(parents=True, exist_ok=True)
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(ROOT / "work/tmp/latin.png")
