"""gfx_sheet.py DIR..  -- render every 2D graphic under GameData.narc folders DIR to work/sweep/DIR[_n].png.

Each .blz is LZ10(NARC) of Nitro files. A cell bank (NCER) is drawn cell by cell from its NCGR; a screen (NSCR)
as its map; a lone NCGR as a raw sheet. Labels are the .blz names. For the graphics-text survey (docs/re/graphics.md).
"""
import struct
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.narc
import ndspy.rom
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Yatsu Hakamura.nds"
SIZES = [[(8, 8), (16, 16), (32, 32), (64, 64)], [(16, 8), (32, 8), (32, 16), (64, 32)],
         [(8, 16), (8, 32), (16, 32), (32, 64)]]


def gamedata():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    narc = ndspy.narc.NARC(rom.files[rom.filenames.idOf("GameData.narc")])
    return dict(walk(narc, narc.filenames))


def walk(narc, folder, prefix=""):
    for i, name in enumerate(folder.files):
        yield prefix + name, narc.files[folder.firstID + i]
    for name, sub in folder.folders:
        yield from walk(narc, sub, prefix + name + "/")


def palette(d):
    o = d.find(b"TTLP")
    size, off = struct.unpack_from("<II", d, o + 16)
    data = d[o + 8 + off:o + 8 + off + size]
    cols = struct.unpack("<%dH" % (len(data) // 2), data[:len(data) // 2 * 2])
    return [((c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3) for c in cols]


def chars(d):
    """(tile bytes, bits per pixel, width in tiles or 0, linear flag, 1D boundary shift)"""
    o = d.find(b"RAHC")
    h, w, fmt, _, mapping, flag, size, off = struct.unpack_from("<HHIHHIII", d, o + 8)
    shift = (mapping >> 4) & 7  # DISPCNT 1D boundary: 32 << shift bytes per tile number
    return d[o + 8 + off:o + 8 + off + size], 4 if fmt == 3 else 8, 0 if w == 0xFFFF else w, flag & 1, shift


def pixels(tiles, bpp, start, count):
    if bpp == 8:
        return tiles[start:start + count]
    return bytes(v for b in tiles[start:start + count // 2] for v in (b & 15, b >> 4))


def block(tiles, bpp, linear, start, w, h):
    """w x h pixel palette indices from byte offset start."""
    raw = pixels(tiles, bpp, start, w * h).ljust(w * h, b"\0")
    im = Image.frombytes("P", (w, h), bytes(w * h))
    if linear:
        return Image.frombytes("P", (w, h), raw)
    for t in range(w * h // 64):
        im.paste(Image.frombytes("P", (8, 8), raw[t * 64:t * 64 + 64]), (t % (w // 8) * 8, t // (w // 8) * 8))
    return im


def colour(im, pal, bank, bpp):
    base = bank * 16 if bpp == 4 else 0
    pal = (pal[base:base + 256] or pal[:256])
    im.putpalette([v for c in pal for v in c])
    out = im.convert("RGBA")
    out.putalpha(Image.frombytes("L", im.size, bytes(0 if v == 0 else 255 for v in im.tobytes())))
    return out


def cells(d, tiles, bpp, linear, shift, pal):
    o = d.find(b"KBEC")
    n, attr, off = struct.unpack_from("<HHI", d, o + 8)
    step = 16 if attr & 1 else 8
    table = o + 8 + off
    oam = table + n * step
    for i in range(n):
        cnt, _, first = struct.unpack_from("<HHI", d, table + i * step)
        objs = []
        for k in range(cnt):
            a0, a1, a2 = struct.unpack_from("<HHH", d, oam + first + 6 * k)
            y = (a0 & 255) - (256 if a0 & 128 else 0)
            x = (a1 & 511) - (512 if a1 & 256 else 0)
            if a0 >> 14 == 3:
                continue
            w, h = SIZES[a0 >> 14][a1 >> 14]
            im = colour(block(tiles, bpp, linear, (a2 & 1023) << (5 + shift), w, h), pal, a2 >> 12, bpp)
            if not a0 & 256:
                if a1 & 0x1000:
                    im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                if a1 & 0x2000:
                    im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            objs.append((x, y, im))
        if not objs:
            continue
        x0, y0 = min(o_[0] for o_ in objs), min(o_[1] for o_ in objs)
        out = Image.new("RGBA", (max(x + im.width for x, _, im in objs) - x0,
                                 max(y + im.height for _, y, im in objs) - y0))
        for x, y, im in reversed(objs):
            out.alpha_composite(im, (x - x0, y - y0))
        out.info["origin"] = x0, y0  # top-left corner relative to where the game places the cell
        yield out


def map_order(w, h):
    """Pixel position of each map entry: blocks of 32x32 tiles, the ones at the right and bottom edges cut short."""
    return [(x, y) for by in range(0, h, 256) for bx in range(0, w, 256)
            for y in range(by, min(by + 256, h), 8) for x in range(bx, min(bx + 256, w), 8)]


def hidden_rows(w, h, tiles):
    """Rows of tiles under a 256x256 map: a map entry can only number 1024, so the game draws the rest of a tall picture
    from the tiles in order (the scrolling Event_l pictures)."""
    return (tiles - 1024) // 32 if (w, h) == (256, 256) and tiles > 1024 else 0


def screen(d, tiles, bpp, linear, pal):
    o = d.find(b"NRCS")
    w, h, _, size = struct.unpack_from("<HHII", d, o + 8)
    entries = struct.unpack_from("<%dH" % (size // 2), d, o + 20)
    tb = 8 * bpp
    below = hidden_rows(w, h, len(tiles) // tb)
    out = Image.new("RGBA", (w, h + 8 * below))
    if below:
        out.paste(colour(block(tiles, bpp, linear, 1024 * tb, w, 8 * below), pal, 0, bpp), (0, h))
    for (x, y), e in zip(map_order(w, h), entries):
        im = colour(block(tiles, bpp, linear, (e & 1023) * tb, 8, 8), pal, e >> 12, bpp)
        if e & 0x400:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if e & 0x800:
            im = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        out.paste(im, (x, y))
    return out


def images(blz):
    narc = ndspy.narc.NARC(ndspy.lz10.decompress(blz))
    files = dict(walk(narc, narc.filenames)) if narc.filenames.files or narc.filenames.folders else {}
    by = {}
    for name, d in files.items():
        by.setdefault(d[:4], {})[name.rsplit(".", 1)[0]] = d
    ncgr, nclr = by.get(b"RGCN", {}), by.get(b"RLCN", {})
    for stem, g in ncgr.items():
        pal_file = nclr.get(stem) or next(iter(nclr.values()), None)
        pal = palette(pal_file) if pal_file else [(i, i, i) for i in range(256)]
        tiles, bpp, wt, linear, shift = chars(g)
        cer = by.get(b"RECN", {}).get(stem)
        scr = by.get(b"RCSN", {}).get(stem)
        if cer:
            yield from cells(cer, tiles, bpp, linear, shift, pal)
        elif scr:
            yield screen(scr, tiles, bpp, linear, pal)
        else:
            w = (wt or 32) * 8
            h = len(tiles) * 8 // bpp // w // 8 * 8
            if h:
                yield colour(block(tiles, bpp, linear, 0, w, h), pal, 0, bpp)


def names(d, o):
    """(entry bytes, name) pairs of a Nitro resource dictionary at o."""
    count = d[o + 1]
    data = o + 8 + struct.unpack_from("<H", d, o + 6)[0] - 4
    data = o + 12 + count * 4
    esize = struct.unpack_from("<H", d, data)[0]
    first = data + 4
    for i in range(count):
        n = first + count * esize + i * 16
        yield d[first + i * esize:first + (i + 1) * esize], d[n:n + 16].rstrip(b"\0").decode("latin1")


def textures(d):
    """(name, image) of each texture in an nsbtx/nsbmd TEX0 block; 4x4-compressed ones are yielded as None."""
    t = d.find(b"TEX0")
    if t < 0:
        return
    u16 = lambda o: struct.unpack_from("<H", d, t + o)[0]
    u32 = lambda o: struct.unpack_from("<I", d, t + o)[0]
    tex, pal = t + u32(0x14), t + u32(0x38)
    pals = {name: struct.unpack_from("<H", e)[0] << 3 for e, name in names(d, t + u16(0x34))}
    for i, (entry, name) in enumerate(names(d, t + u16(0x0E))):
        p = struct.unpack_from("<I", entry)[0]
        off, w, h, fmt = (p & 0xFFFF) << 3, 8 << (p >> 20 & 7), 8 << (p >> 23 & 7), p >> 26 & 7
        if fmt == 5:
            yield name, None
            continue
        poff = pals.get(name + "_pl", list(pals.values())[min(i, len(pals) - 1)] if pals else 0)
        raw = d[tex + off:tex + off + w * h * [0, 8, 2, 4, 8, 0, 8, 16][fmt] // 8]
        cols = [struct.unpack_from("<H", d, pal + poff + 2 * k)[0] for k in range(256)
                if pal + poff + 2 * k + 2 <= len(d)]
        if fmt == 7:
            idx, cols = range(w * h), struct.unpack("<%dH" % (w * h), raw)
        elif fmt == 1:
            idx = [b & 31 for b in raw]
        elif fmt == 6:
            idx = [b & 7 for b in raw]
        else:
            bits = {2: 2, 3: 4, 4: 8}[fmt]
            idx = [b >> s & ((1 << bits) - 1) for b in raw for s in range(0, 8, bits)]
        im = Image.new("RGBA", (w, h))
        px = []
        for k, v in enumerate(idx):
            c = cols[v] if v < len(cols) else 0
            a = (raw[k] >> 5) * 36 if fmt == 1 else (raw[k] >> 3) * 8 if fmt == 6 else 255
            px.append(((c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3, a))
        im.putdata(px)
        yield name, im


def sheets(items, out, width=1280, height=1600):
    """items: (label, image). Shelf-pack at 1:1 on a mid-grey ground."""
    pages, page, x, y, row = [], None, 0, 0, 0
    for label, im in items:
        w, h = max(im.width, 6 * len(label)) + 4, im.height + 14
        if page is None or x + w > width:
            x, y, row = 0, y + row, 0
        if page is None or y + h > height:
            page, x, y, row = Image.new("RGBA", (width, height), (96, 96, 112, 255)), 0, 0, 0
            pages.append(page)
        ImageDraw.Draw(page).text((x + 2, y), label, fill=(255, 255, 0, 255))
        page.alpha_composite(im.crop((0, 0, min(im.width, width - 4), min(im.height, height - 14))), (x + 2, y + 12))
        x, row = x + w, max(row, h)
    for i, p in enumerate(pages):
        p.convert("RGB").save(f"{out}_{i:02d}.png")
    return len(pages)


if __name__ == "__main__":
    files = gamedata()
    outdir = ROOT / "work" / "sweep"
    outdir.mkdir(parents=True, exist_ok=True)
    for folder in sys.argv[1:]:
        items, failed = [], []
        for name in sorted(files):
            if name.startswith(folder + "/") and name.endswith(".blz"):
                try:
                    items += [(name.split("/")[-1][:-4], im) for im in images(files[name])]
                except Exception as e:  # listed, so a skipped file is never read as "no text"
                    failed.append(f"{name}: {e!r}")
        for name in sorted(files):
            if name.startswith(folder + "/") and name.endswith((".nsbtx", ".nsbmd")):
                for tex, im in textures(files[name]):
                    label = f"{name.split('/')[-1]}:{tex}"
                    if im is None:
                        failed.append(f"{label}: 4x4 compressed")
                    else:
                        items.append((label, im))
        print(folder, len(items), "images",sheets(items, outdir / folder), "sheets", len(failed), "failed", failed[:3])
