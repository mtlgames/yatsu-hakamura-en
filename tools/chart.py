"""chart.py: English labels on the relation chart (Sok/Sok_bg_01_00 .. _48).

One tile set and palette (_00) and 49 maps of 143x113 tiles, one per link; the game lays the maps of the links found so
far over each other, map entry 0 = nothing there. A map is stored in blocks of 32x32 tiles, cut at the right and bottom.
`gfx/chart/labels.tsv` columns: map, box of the label in tiles (x,y,w,h; at least the Japanese box), text, font size.
The box is drawn as new paper with a thin border.

    python -X utf8 tools/chart.py     every map before and after: work/gfx/chart/sheet_NN.png
"""
import random
import struct
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.narc
from PIL import Image, ImageDraw

import gfx
import gfx_sheet

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "gfx" / "chart" / "labels.tsv"
W, H, COUNT = 143, 113, 49
TILES = 48  # offset of the 1024 tiles in the NCGR
PLACES = [(x, y) for by in range(0, H, 32) for bx in range(0, W, 32)
          for y in range(by, min(by + 32, H)) for x in range(bx, min(bx + 32, W))]
INDEX = {place: n for n, place in enumerate(PLACES)}
PAPER, INK = (11, 12, 13), 1  # palette numbers


def part(files, n, kind):
    """(name in the .blz, its bytes) of the NCGR, NCLR or NSCR in file n."""
    narc = ndspy.narc.NARC(ndspy.lz10.decompress(files[f"Sok/Sok_bg_01_{n:02}.blz"]))
    return next((name, d) for name, d in gfx_sheet.walk(narc, narc.filenames) if name.endswith(kind))


def cells(d):
    return list(struct.unpack_from(f"<{W * H}H", d, 36))


def labels():
    out = {}
    for line in LABELS.read_text(encoding="utf-8").splitlines()[1:]:
        n, box, text, size = line.split("\t")
        out.setdefault(int(n), []).append((tuple(map(int, box.split(","))), text, int(size)))
    return out


def label(w, h, text, size, colours):
    """{(tile x, tile y): 32 bytes} of a label of w x h tiles."""
    pick = random.Random(1)
    im = Image.new("RGBA", (w * 8, h * 8))
    im.putdata([(*colours[pick.choice(PAPER)], 255) for _ in range(w * h * 64)])
    ImageDraw.Draw(im).rectangle((1, 1, w * 8 - 2, h * 8 - 2), outline=(*colours[INK], 255))
    gfx.letter(im, text, f"3,1,{w * 8 - 6},{h * 8 - 2}", "hand", size, "#100000", "aa gap=0")
    near = {}
    px = [near.get(c) or near.setdefault(c, min(range(1, 15), key=lambda v: sum((a - b) ** 2 for a, b in zip(colours[v], c))))
          for c in im.getdata()]
    out = {}
    for ty in range(h):
        for tx in range(w):
            v = [px[(ty * 8 + y) * w * 8 + tx * 8 + x] for y in range(8) for x in range(8)]
            out[tx, ty] = bytes(a | b << 4 for a, b in zip(v[::2], v[1::2]))
    return out


def edits(files):
    """{path in GameData.narc: bytes}"""
    tile_name, d = part(files, 0, "NCGR")
    d, colours = bytearray(d), gfx_sheet.palette(bytes(part(files, 0, "NCLR")[1]))
    start = TILES
    maps = [part(files, n, "NSCR") for n in range(COUNT)]
    entries = [cells(m) for _, m in maps]
    drawn, new = set(), {}
    for n, boxes in labels().items():
        for (x, y, w, h), text, size in boxes:
            for (tx, ty), tile in label(w, h, text, size, colours).items():
                entries[n][INDEX[x + tx, y + ty]] = tile
        drawn.add(n)
    used = {e & 1023 for m in entries for e in m if isinstance(e, int)}
    free = [t for t in range(1, 1024) if t not in used]
    out = {}
    for n in drawn:
        for i, e in enumerate(entries[n]):
            if isinstance(e, bytes):
                if e not in new:
                    new[e] = free.pop(0)  # IndexError: more than 1024 different tiles
                    d[start + 32 * new[e]:start + 32 * new[e] + 32] = e
                entries[n][i] = new[e]
        name, m = maps[n]
        out[f"Sok/Sok_bg_01_{n:02}.blz/{name}"] = m[:36] + struct.pack(f"<{W * H}H", *entries[n]) + m[36 + 2 * W * H:]
    out[f"Sok/Sok_bg_01_00.blz/{tile_name}"] = bytes(d)
    return out


def picture(tiles, colours, entries):
    """The part of a map that holds something, with its position in tiles."""
    here = [p for p, e in zip(PLACES, entries) if e]
    if not here:
        return None
    x0, y0 = min(x for x, _ in here), min(y for _, y in here)
    im = Image.new("RGB", ((max(x for x, _ in here) + 1 - x0) * 8, (max(y for _, y in here) + 1 - y0) * 8), (90, 60, 120))
    px = im.load()
    for (x, y), e in zip(PLACES, entries):
        for i in range(64 if e else 0):
            b = tiles[(e & 1023) * 32 + i // 2]
            u, v = 7 - i % 8 if e & 1024 else i % 8, 7 - i // 8 if e & 2048 else i // 8
            if c := b >> 4 if i & 1 else b & 15:
                px[(x - x0) * 8 + u, (y - y0) * 8 + v] = colours[c]
    return x0, y0, im


def main():
    files = gfx_sheet.gamedata()
    colours = gfx_sheet.palette(bytes(part(files, 0, "NCLR")[1]))
    new = edits(files) if LABELS.exists() else {}
    shots = []
    for n in range(COUNT):
        for tag in ("", "EN"):
            tiles, m = part(files, 0, "NCGR")[1], part(files, n, "NSCR")
            if tag:
                tiles = new.get(f"Sok/Sok_bg_01_00.blz/{part(files, 0, 'NCGR')[0]}", tiles)
                m = m[0], new.get(f"Sok/Sok_bg_01_{n:02}.blz/{m[0]}", m[1])
            if (p := picture(tiles[TILES:],colours, cells(m[1]))) and (not tag or new):
                x, y, im = *p[:2], p[2].convert("RGBA")
                shots.append((f"{n}: {x},{y} {tag}", im if im.width > 200 else im.resize((im.width * 2, im.height * 2), 0)))
    out = ROOT / "work" / "gfx" / "chart"
    out.mkdir(parents=True, exist_ok=True)
    print(gfx_sheet.sheets(shots, out / "sheet", 1100, 1500), "sheets in", out)


if __name__ == "__main__":
    sys.exit(main())
