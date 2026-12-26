"""gfx.py: English lettering on the game's 2D pictures, from gfx/<group>.tsv, drawn onto the ROM's own art at build time.

    python -X utf8 tools/gfx.py GROUP ..          draw the groups: work/gfx/<group>/<file>_<image>.jp.png / .en.png and
                                                  sheet_N.png (original beside English, 3x), and list what is wrong
    python -X utf8 tools/gfx.py --dump FILE ..    the original pictures of these files to work/gfx/jp/ (FILE: "Sfx/Sfx_100")

A row is one step on one picture; rows of the same picture apply in order. Tab-separated columns:
  file    path in GameData.narc without .blz, or a 3D model with its .nsbmd (image = texture number)
  image   cell number in the file, 0 for a background; "0,4-6" repeats the step; "0:1" is only
          object 1 (0 = topmost) of cell 0, for lettering that lies over art other pictures use too, or under
          another object; "0:1+2" is objects 1 and 2 together
  clear   rectangles to clean, "x,y,w,h=FILL;..": FILL is #rrggbb, none (transparent), h or v (blend between the pixels
          left and right / above and below the rectangle), X,Y (copy the art from there) or dark:FILE+FILE (the darkest
          of this and the same spot of other backgrounds: removes bright text over shared art); empty = nothing.
          "FILL@#rrggbb,#rrggbb:TOL+N" touches only pixels within TOL (60) of those ink colours, and N pixels around
          them; there FILL can also be near: each takes the closest pixel that is not ink (best on uneven art);
          close:N[:D] removes dark strokes thinner than N (odd) and D (24) darker than the paper, and keeps the paper
  text    English, \\n = line break; empty = only clean
  box     x,y,w,h the text goes into; a line that is too wide is condensed, down to 70 %
  font    a key of FONTS
  size    pixels
  ink     #rrggbb
  opts    left right top bottom (default: centred), outline=#rrggbb[:width], gap=N (between lines), aa (smooth edges),
          glow=#rrggbb (soft light behind dark letters on dark paper),
          rotate (reads top to bottom)
Pictures that share tiles change together; two steps that want different pixels in one tile are an error.
"""
import argparse
import concurrent.futures
import hashlib
import itertools
import pickle
import random
import re
import struct
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.narc
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import gfx_sheet

ROOT = Path(__file__).resolve().parents[1]
GFX = ROOT / "gfx"
WORK = ROOT / "work" / "gfx"
COLUMNS = ("file", "image", "clear", "text", "box", "font", "size", "ink", "opts")
FONTS = {"serif": "OldStandardTT/OldStandard-Bold.ttf", "serif-thin": "OldStandardTT/OldStandard-Regular.ttf",
         "hand": "PatrickHand/PatrickHand-Regular.ttf", "brush": "KaushanScript/KaushanScript-Regular.ttf",
         "marker": "CaveatBrush/CaveatBrush-Regular.ttf",
         "sans": "LiberationSans/LiberationSans-Bold.ttf", "sans-thin": "LiberationSans/LiberationSans-Regular.ttf"}
NARROWEST = 0.7
_SEEN = {}  # original backgrounds that "dark:" compares with


def rgb(s):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        raise ValueError(f"not a colour: {s!r}")
    return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))


# {picture: {palette bank: bank to draw with}}: the game loads other colours into the first than the file holds
RECOLOURED = {"Sok/Sok_bg_00_01": {2: 0}}


class Picture:
    """One .blz: `images` are its cells or its one background as RGBA, `write` puts an edited image back into the tiles."""

    def __init__(self, name, blz):
        self.name = name
        narc = ndspy.narc.NARC(ndspy.lz10.decompress(blz))
        self.files = {n: bytearray(d) for n, d in gfx_sheet.walk(narc, narc.filenames)}
        kinds = {bytes(d[:4]): n for n, d in self.files.items()}
        self.tile_file, self.map_file = kinds[b"RGCN"], kinds.get(b"RCSN")
        d = self.files[self.tile_file]
        self.tiles, self.bpp, _, self.linear, shift = gfx_sheet.chars(bytes(d))
        self.tiles, self.step = bytearray(self.tiles), 32 << shift
        self.colours = gfx_sheet.palette(bytes(self.files[kinds[b"RLCN"]])) if b"RLCN" in kinds else []
        self.written, self.changed = {}, set()
        if self.map_file:
            self.places = [self.screen()]
        elif b"RECN" in kinds:
            self.places = list(self.cells(bytes(self.files[kinds[b"RECN"]])))
        elif self.linear:  # one plain bitmap; the header counts its size in tiles
            high, wide = struct.unpack_from("<HH", d, d.find(b"RAHC") + 8)
            self.places = [(wide * 8, high * 8, [(0, 0, wide * 8, high * 8, 0, 0, False, False)])]
        else:
            raise ValueError(f"{name}: neither cells nor a map")
        self.original = {}

    def place(self, i):
        """Image `i`: a number, or (number, object, ..) for some objects of a cell alone."""
        if isinstance(i, int):
            return self.places[i]
        w, h, objs = self.places[i[0]]
        return w, h, [objs[k] for k in i[1:]]

    def image(self, i):
        """Image `i` as it was before any write."""
        if i not in self.original:
            if self.changed:
                raise ValueError(f"{self.name}: image {i} read after a write")
            self.original[i] = self.render(self.place(i))
        return self.original[i]

    # a "place" is (width, height, [(x, y, w, h, first tile byte, palette bank, flip x, flip y)] topmost first)
    def cells(self, d):
        o = d.find(b"KBEC")
        n, attr, off = struct.unpack_from("<HHI", d, o + 8)
        size = 16 if attr & 1 else 8
        table = o + 8 + off
        for i in range(n):
            count, _, first = struct.unpack_from("<HHI", d, table + i * size)
            objs = []
            for k in range(count):
                a0, a1, a2 = struct.unpack_from("<HHH", d, table + n * size + first + 6 * k)
                if a0 >> 14 == 3:
                    continue
                w, h = gfx_sheet.SIZES[a0 >> 14][a1 >> 14]
                plain = not a0 & 256
                objs.append(((a1 & 511) - (512 if a1 & 256 else 0), (a0 & 255) - (256 if a0 & 128 else 0), w, h,
                             (a2 & 1023) * self.step, a2 >> 12, bool(plain and a1 & 0x1000), bool(plain and a1 & 0x2000)))
            if objs:  # numbered as gfx_sheet.py shows them: cells without objects are skipped
                x0, y0 = min(o_[0] for o_ in objs), min(o_[1] for o_ in objs)
                objs = [(x - x0, y - y0, *rest) for x, y, *rest in objs]
                yield max(o_[0] + o_[2] for o_ in objs), max(o_[1] + o_[3] for o_ in objs), objs

    def screen(self):
        d = self.files[self.map_file]
        o = d.find(b"NRCS")
        w, h, _, size = struct.unpack_from("<HHII", d, o + 8)
        self.map_at = o + 20
        objs = [(x, y, 8, 8, (e & 1023) * 8 * self.bpp, e >> 12, bool(e & 0x400), bool(e & 0x800))
                for (x, y), e in zip(gfx_sheet.map_order(w, h), struct.unpack_from("<%dH" % (size // 2), d, o + 20))]
        below = gfx_sheet.hidden_rows(w, h, len(self.tiles) // (8 * self.bpp))
        self.mapped = len(objs)
        return w, h + 8 * below, objs + [(t % 32 * 8, t // 32 * 8, 8, 8, t * 8 * self.bpp, 0, False, False)
                                         for t in range(1024, 1024 + 32 * below)]

    def at(self, obj, x, y):
        """(byte offset, nibble) of the pixel x, y of an object."""
        _, _, w, h, start, _, fx, fy = obj
        x, y = w - 1 - x if fx else x, h - 1 - y if fy else y
        n = y * w + x if self.linear else (y // 8 * (w // 8) + x // 8) * 64 + y % 8 * 8 + x % 8
        return (start + n, None) if self.bpp == 8 else (start + n // 2, n & 1)

    def get(self, obj, x, y):
        at, half = self.at(obj, x, y)
        b = self.tiles[at] if at < len(self.tiles) else 0
        return b if half is None else b >> 4 if half else b & 15

    def bank(self, obj):
        base = obj[5] * 16 if self.bpp == 4 else 0
        colours = self.colours[base:base + (1 << self.bpp)] or self.colours[:1 << self.bpp]
        if len(set(colours[1:])) == 1:  # the game sets the colours itself: show the numbers as greys, 0 = white
            return [(255 - 255 * i // (len(colours) - 1),) * 3 for i in range(len(colours))]
        return colours

    def render(self, place):
        w, h, objs = place
        im = Image.new("RGBA", (w, h))
        px = im.load()
        for obj in reversed(objs):
            bank = self.bank(obj)
            for y in range(obj[3]):
                for x in range(obj[2]):
                    v = self.get(obj, x, y)
                    if v and v < len(bank) and obj[0] + x < w and obj[1] + y < h:
                        px[obj[0] + x, obj[1] + y] = (*bank[v], 255)
        return im

    def write(self, i, new):
        """Put the changed pixels of image `i` into the tiles, each in the nearest colour of its object's palette."""
        w, h, objs = self.place(i)
        old, now, near = self.image(i).load(), new.load(), {}
        if self.map_file:
            return self.write_map(new)
        for y in range(h):
            for x in range(w):
                if old[x, y] == now[x, y]:
                    continue
                over = [o for o in objs if o[0] <= x < o[0] + o[2] and o[1] <= y < o[1] + o[3]]
                if not over:
                    raise ValueError(f"{self.name} {i}: {x},{y} is outside the picture's objects")
                obj = next((o for o in over if self.get(o, x - o[0], y - o[1])), over[0])
                self.put(self.at(obj, x - obj[0], y - obj[1]), self.nearest(obj, now[x, y], near), i)

    def nearest(self, obj, colour, near):
        if colour[3] < 128:
            return 0
        key = obj[5], colour
        if key not in near:
            first = 0 if self.map_file and not obj[5] and self.bpp == 8 else 1
            near[key] = min(range(first, len(self.bank(obj))),
                            key=lambda v: sum((a - b) ** 2 for a, b in zip(self.bank(obj)[v], colour)))
        return near[key]

    def put(self, at, v, image):
        if self.written.setdefault(at, (v, image))[0] != v:
            raise ValueError(f"{self.name}: image {image} and image {self.written[at][1]} share a tile and want different pixels")
        n, half = at
        self.tiles[n] = v if half is None else self.tiles[n] & 15 | v << 4 if half else self.tiles[n] & 240 | v
        self.changed.add(self.tile_file)

    def touched(self):
        """Numbers of the images that show a written tile, drawn on or not."""
        size = 8 * self.bpp
        tiles = {at // size for at, _ in self.written}
        return [i for i, (_, _, objs) in enumerate(self.places)
                if any(not tiles.isdisjoint(range(o[4] // size, (o[4] + o[2] * o[3] * self.bpp // 8) // size)) for o in objs)]

    def write_map(self, new):
        """A background: tiles that changed are stored anew, in slots nothing else shows any more, then at the end."""
        d, size, near = self.files[self.map_file], 8 * self.bpp, {}
        old, now = self.image(0).load(), new.load()
        entries, fresh = [], {}
        for k, obj in enumerate(self.places[0][2]):
            x0, y0 = obj[:2]
            spots = [(x, y) for y in range(8) for x in range(8)]
            if all(old[x0 + x, y0 + y] == now[x0 + x, y0 + y] for x, y in spots):
                entries.append(None)
                continue
            obj = (*obj[:5], RECOLOURED.get(self.name, {}).get(obj[5], obj[5]), *obj[6:])
            moved = obj[5] != self.places[0][2][k][5]
            values = [self.get(obj, x, y) if old[x0 + x, y0 + y] == now[x0 + x, y0 + y] and not moved
                      else self.nearest(obj, now[x0 + x, y0 + y], near) for x, y in spots]
            if self.bpp == 4:
                values = [a | b << 4 for a, b in zip(values[::2], values[1::2])]
            entries.append(bytes(values))
        used = {obj[4] // size for obj, e in zip(self.places[0][2], entries) if e is None}
        for obj, tile in list(zip(self.places[0][2], entries))[self.mapped:]:  # under the map: each tile has its place
            used.add(obj[4] // size)
            if tile is not None:
                self.tiles[obj[4]:obj[4] + size] = tile
        free = [t for t in range(len(self.tiles) // size) if t not in used]
        index = {(x, y): n for n, (x, y) in self.map_positions().items()}
        for obj, tile in zip(self.places[0][2][:self.mapped], entries):
            if tile is None:
                continue
            if tile not in fresh:
                if not free:
                    free = [len(self.tiles) // size]
                    self.tiles += bytes(size)
                fresh[tile] = free.pop(0)
                self.tiles[fresh[tile] * size:(fresh[tile] + 1) * size] = tile
            if fresh[tile] > 1023:
                raise ValueError(f"{self.name}: more than 1024 different tiles")
            bank = RECOLOURED.get(self.name, {}).get(obj[5], obj[5])
            struct.pack_into("<H", d, self.map_at + 2 * index[obj[0], obj[1]], fresh[tile] | bank << 12)
        self.changed |= {self.tile_file, self.map_file}

    def map_positions(self):
        """{map entry number: (x, y)}, the order `screen` reads."""
        w, h = self.places[0][:2]
        size = struct.unpack_from("<I", self.files[self.map_file], self.map_at - 4)[0] // 2
        return dict(enumerate(gfx_sheet.map_order(w, h)[:size]))

    def edits(self):
        """{path in GameData.narc: bytes} of the changed files."""
        if self.tile_file in self.changed:
            d = self.files[self.tile_file]
            o = d.find(b"RAHC")
            size, off = struct.unpack_from("<II", d, o + 24)
            grown = len(self.tiles) - size
            if grown:  # whole rows of 32 tiles, as the header counts them
                row = 32 * 8 * self.bpp
                self.tiles += bytes(-len(self.tiles) % row)
                grown = len(self.tiles) - size
                if o + 8 + off + size != o + struct.unpack_from("<I", d, o + 4)[0]:
                    raise ValueError(f"{self.name}: data after the tiles")
                struct.pack_into("<HH", d, o + 8, len(self.tiles) // row, 32)
                struct.pack_into("<I", d, o + 24, len(self.tiles))
                struct.pack_into("<I", d, o + 4, struct.unpack_from("<I", d, o + 4)[0] + grown)
                struct.pack_into("<I", d, 8, struct.unpack_from("<I", d, 8)[0] + grown)
            d[o + 8 + off:o + 8 + off + size] = self.tiles
        return {f"{self.name}.blz/{n}": bytes(self.files[n]) for n in self.changed}


class Texture(Picture):
    """A 3D model file (.nsbmd): image i is its texture i. 16- and 256-colour textures only."""

    def __init__(self, name, data):
        self.name = self.tile_file = name
        self.map_file, self.linear, self.tiles = None, True, bytearray(data)
        self.written, self.changed, self.original, self.places, self.banks = {}, set(), {}, [], []
        t = data.find(b"TEX0")
        tex, pal = (t + struct.unpack_from("<I", data, t + o)[0] for o in (0x14, 0x38))
        pals = [struct.unpack_from("<H", e)[0] << 3 for e, _ in gfx_sheet.names(data, t + struct.unpack_from("<H", data, t + 0x34)[0])]
        for i, (entry, _) in enumerate(gfx_sheet.names(data, t + struct.unpack_from("<H", data, t + 0x0E)[0])):
            p = struct.unpack_from("<I", entry)[0]
            w, h, kind = 8 << (p >> 20 & 7), 8 << (p >> 23 & 7), p >> 26 & 7
            if kind not in (3, 4):
                raise ValueError(f"{name}: texture {i} is of kind {kind}")
            at = pal + pals[min(i, len(pals) - 1)]
            many = min({3: 16, 4: 256}[kind], (len(data) - at) // 2)
            self.banks.append([tuple((c >> s & 31) * 255 // 31 for s in (0, 5, 10)) for c in struct.unpack_from(f"<{many}H", data, at)])
            self.places.append((w, h, [(0, 0, w, h, tex + ((p & 0xFFFF) << 3), i, False, False)]))
            self.small = getattr(self, "small", set()) | ({i} if kind == 3 else set())

    def bank(self, obj):
        return self.banks[obj[5]]

    def at(self, obj, x, y):
        n = y * obj[2] + x
        return (obj[4] + n // 2, n & 1) if obj[5] in self.small else (obj[4] + n, None)

    def touched(self):
        return sorted({i for _, i in self.written.values()})

    def edits(self):
        return {self.name: bytes(self.tiles)} if self.changed else {}


def picture_of(files, name):
    return Texture(name, bytes(files[name])) if name.endswith(".nsbmd") else Picture(name, files[f"{name}.blz"])


def inked(im, rect, only):
    """Mask of the pixels in `rect` close to one of the colours in "#rrggbb,#rrggbb[:tolerance][+N]", grown by N pixels."""
    spec, _, grow = only.partition("+")
    names, _, far = spec.partition(":")
    colours, far = [rgb(c) for c in names.split(",")], int(far or 60) ** 2
    x, y, w, h = rect
    mask, px = Image.new("L", im.size), im.load()
    for v in range(y, y + h):
        for u in range(x, x + w):
            if px[u, v][3] and any(sum((a - b) ** 2 for a, b in zip(px[u, v], c)) <= far for c in colours):
                mask.putpixel((u, v), 255)
    for _ in range(int(grow or 0)):
        inside = mask.filter(ImageFilter.MaxFilter(3)).crop((x, y, x + w, y + h))
        mask.paste(inside, (x, y))
    return mask


def nearest_clean(im, rect, mask):
    """Each masked pixel takes the colour of the closest pixel that is not masked."""
    x, y, w, h = rect
    old, m = im.copy().load(), mask.load()
    ring = sorted(((a, b) for a in range(-12, 13) for b in range(-12, 13)), key=lambda p: p[0] ** 2 + p[1] ** 2)
    for v in range(y, y + h):
        for u in range(x, x + w):
            if m[u, v]:
                for a, b in ring:
                    if 0 <= u + a < im.width and 0 <= v + b < im.height and not m[u + a, v + b]:
                        im.putpixel((u, v), old[u + a, v + b])
                        break


def clean(im, spec, files):
    """Fill one "x,y,w,h=FILL" rectangle."""
    rect, _, fill = spec.partition("=")
    x, y, w, h = map(int, rect.split(","))
    if x < 0 or y < 0 or x + w > im.width or y + h > im.height:
        raise ValueError(f"{spec} is outside the {im.width}x{im.height} picture")
    fill, _, only = fill.partition("@")
    if only:
        mask = inked(im, (x, y, w, h), only)
        done = im.copy()
        if fill in ("near", "soft"):
            nearest_clean(done, (x, y, w, h), mask)
            for _ in range(400 if fill == "soft" else 0):  # the surroundings flow into the hole, no hard edges
                done.paste(done.filter(ImageFilter.BoxBlur(1)), (0, 0), mask)
        else:
            clean(done, f"{rect}={fill}", files)
        im.paste(done, (0, 0), mask)
        return
    px = im.load()
    if fill == "none":
        im.paste((0, 0, 0, 0), (x, y, x + w, y + h))
    elif fill in ("h", "v"):
        for b in range(h if fill == "h" else w):
            n = w if fill == "h" else h
            spot = (lambda a: (x + a, y + b)) if fill == "h" else (lambda a: (x + b, y + a))
            ends = [px[p] for p in (spot(-1), spot(n)) if 0 <= p[0] < im.width and 0 <= p[1] < im.height]
            if not ends:
                raise ValueError(f"{spec}: nothing beside the rectangle to blend from")
            for a in range(n):
                t = (a + 1) / (n + 1)
                px[spot(a)] = tuple(round(p * (1 - t) + q * t) for p, q in zip(ends[0], ends[-1]))
    elif fill[:1] == "#":
        im.paste((*rgb(fill), 255), (x, y, x + w, y + h))
    elif fill[:6] == "close:":
        # ink = strokes thinner than N that are darker than the paper around them; each takes a clean pixel close by
        n, _, darker = fill[6:].partition(":")
        n, soft = int(n), im.convert("L").filter(ImageFilter.GaussianBlur(0.8))
        paper = soft.filter(ImageFilter.MaxFilter(n)).filter(ImageFilter.MinFilter(n))
        ink = ImageChops.subtract(paper, soft).point(lambda p: 255 * (p > int(darker or 24)))
        old, m, pick = im.copy().load(), ink.filter(ImageFilter.MaxFilter(3)).load(), random.Random(1)
        ring = sorted(((a, b) for a in range(-12, 13) for b in range(-12, 13)), key=lambda p: p[0] ** 2 + p[1] ** 2)
        for v in range(y, y + h):
            for u in range(x, x + w):
                if m[u, v]:
                    near = (old[u + a, v + b] for a, b in ring
                            if 0 <= u + a < im.width and 0 <= v + b < im.height and not m[u + a, v + b])
                    px[u, v] = pick.choice(list(itertools.islice(near, 8)) or [px[u, v]])
    elif fill[:5] == "dark:":
        rect = (x, y, x + w, y + h)
        part = im.crop(rect)
        for name in fill[5:].split("+"):
            if name not in _SEEN:
                _SEEN[name] = Picture(name, files[f"{name}.blz"]).image(0)
            other = _SEEN[name].crop(rect)
            part.putdata([min(p, q, key=lambda c: sum(c[:3])) for p, q in zip(part.getdata(), other.getdata())])
        im.paste(part, (x, y))
    else:
        u, v = map(int, fill.split(","))
        im.paste(im.crop((u, v, u + w, v + h)), (x, y))


def options(text):
    out = {}
    for word in text.split():
        key, _, value = word.partition("=")
        if key not in ("left", "right", "top", "bottom", "outline", "glow", "gap", "aa", "rotate"):
            raise ValueError(f"unknown option {word!r}")
        out[key] = value or True
    return out


def letter(im, text, box, font, size, ink, opts):
    """Draw `text` into the box."""
    x, y, w, h = map(int, box.split(","))
    o = options(opts)
    if o.get("rotate"):
        w, h = h, w
    face = ImageFont.truetype(str(ROOT / "fonts" / FONTS[font]), int(size))
    edge, _, wide = o["outline"].partition(":") if "outline" in o else ("", "", "0")
    wide = int(wide or 1)
    up, down = face.getmetrics()
    lines, gap = text.split("\\n"), int(o.get("gap", 0))
    ink_top = min(face.getbbox(t, anchor="ls")[1] for t in lines)
    ink_low = max(face.getbbox(t, anchor="ls")[3] for t in lines)
    pitch = ink_low - ink_top + 2 * wide + gap
    if pitch * len(lines) - gap > h:
        raise ValueError(f"{text!r}: {pitch * len(lines) - gap} px high in a box of {h}")
    layer = Image.new("RGBA", (w, h))
    top = 0 if o.get("top") else h - (pitch * len(lines) - gap) if o.get("bottom") else (h - (pitch * len(lines) - gap)) // 2
    for n, line in enumerate(lines):
        long = max(1, round(face.getlength(line))) + 2 * wide + 2
        masks = []
        for stroke in ([wide] if wide else []) + [0]:
            m = Image.new("L", (long + 8, pitch + up + down))
            d = ImageDraw.Draw(m)
            d.fontmode = "L" if o.get("aa") else "1"
            d.text((4 + wide, wide - ink_top), line, fill=255, font=face, anchor="ls", stroke_width=stroke)
            masks.append(m)
        box_ = masks[0].getbbox() or (0, 0, 1, 1)
        masks = [m.crop((box_[0], 0, box_[2], pitch)) for m in masks]
        width = masks[0].width
        if width > w:
            if width * NARROWEST > w:
                raise ValueError(f"{line!r}: {width} px wide in a box of {w}")
            masks = [m.resize((w, m.height), Image.LANCZOS) for m in masks]
            if not o.get("aa"):
                masks = [m.point(lambda v: 255 if v > 110 else 0) for m in masks]
            width = w
        left = 0 if o.get("left") else w - width if o.get("right") else (w - width) // 2
        for m, colour in zip(masks, ([edge] if wide else []) + [ink]):
            layer.paste(Image.new("RGBA", m.size, (*rgb(colour), 255)), (left, top + n * pitch), m)
    if o.get("rotate"):
        layer = layer.transpose(Image.Transpose.ROTATE_270)
    if "glow" in o:
        light = Image.new("L", im.size)
        light.paste(layer.getchannel("A"), (x, y))
        light = light.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2)).point(lambda p: p * 7 // 10)
        im.paste(Image.new("RGBA", im.size, (*rgb(o["glow"]), 255)), (0, 0), light)
    im.alpha_composite(layer, (x, y))


def rows(group):
    """[{column: value}] of gfx/<group>.tsv, short rows padded."""
    out = []
    for n, line in enumerate((GFX / f"{group}.tsv").read_text(encoding="utf-8").splitlines(), 1):
        if line and line[0] != "#" and not line.startswith("file\t"):
            cells = line.split("\t")
            if len(cells) > len(COLUMNS):
                raise ValueError(f"{group}.tsv:{n}: {len(cells)} columns")
            out.append({"line": n, **dict(zip(COLUMNS, cells + [""] * (len(COLUMNS) - len(cells))))})
    return out


def numbers(spec):
    for part in spec.split(","):
        if ":" in part:
            yield tuple(map(int, re.split("[:+]", part)))
            continue
        a, _, b = part.partition("-")
        yield from range(int(a), int(b or a) + 1)


def draw(files, group):
    """({name: Picture} with the group's rows drawn, {(name, image): RGBA}, [problems])"""
    pictures, images, bad = {}, {}, []
    for r in rows(group):
        try:
            name = r["file"]
            if name not in pictures:
                pictures[name] = picture_of(files, name)
            for i in numbers(r["image"]):
                if (name, i) not in images:
                    images[name, i] = pictures[name].image(i).copy()
                im = images[name, i]
                for spec in filter(None, r["clear"].split(";")):
                    clean(im, spec, files)
                if r["text"]:
                    letter(im, r["text"], r["box"], r["font"], r["size"], r["ink"], r["opts"])
        except (ValueError, KeyError, IndexError) as e:
            bad.append(f"{group}.tsv:{r['line']}: {e!r}")
    for (name, i), im in images.items():
        try:
            pictures[name].write(i, im)
        except ValueError as e:
            bad.append(f"{group}: {e}")
    return pictures, images, bad


def group_edits(files, path):
    """{path in GameData.narc: bytes} of one group."""
    pictures, _, bad = draw(files, path.stem)
    if bad:
        raise ValueError("\n".join(bad))
    return {name: bytes(data) for picture in pictures.values() for name, data in picture.edits().items()}


def edits(files):
    """{path in GameData.narc: bytes} for every group."""
    out, paths = {}, sorted(GFX.glob("*.tsv"))
    code = b"".join((ROOT / "tools" / n).read_bytes() for n in ("gfx.py", "gfx_sheet.py"))
    # a group is drawn again only when its rows or the code change (`files` always come from the one checked dump)
    caches = {p: WORK / "cache" / f"{p.stem}.{hashlib.sha1(code + p.read_bytes()).hexdigest()}" for p in paths}
    todo = [p for p in paths if not caches[p].exists()]
    if todo:
        (WORK / "cache").mkdir(parents=True, exist_ok=True)
        with concurrent.futures.ProcessPoolExecutor(min(4, len(todo))) as pool:
            for path, new in zip(todo, pool.map(group_edits, [files] * len(todo), todo)):
                for old in caches[path].parent.glob(f"{path.stem}.*"):
                    old.unlink()
                caches[path].write_bytes(pickle.dumps(new))
    for path in paths:
        new = pickle.loads(caches[path].read_bytes())
        if clash := new.keys() & out.keys():
            raise ValueError(f"{path.name}: {sorted(clash)} is drawn by two groups")
        out.update(new)
    return out


def save(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    ground = Image.new("RGBA", im.size, (96, 96, 112, 255))
    ground.alpha_composite(im)
    ground.convert("RGB").save(path)


def show(files, group):
    """Draw a group and write its pictures as the game will hold them."""
    pictures, images, bad = draw(files, group)
    out, pairs = WORK / group, []
    for name, i in images:
        stem = f"{name.replace('/', '-')}_{i}".replace(":", "-")
        picture = pictures[name]
        if picture.map_file:
            picture.places = [picture.screen()]
        jp, en = picture.image(i), picture.render(picture.place(i))
        save(jp, out / f"{stem}.jp.png")
        save(en, out / f"{stem}.en.png")
        pairs += [(stem, jp.resize((jp.width * z, jp.height * z), Image.NEAREST)) for z in [2 if jp.width > 200 else 3]]
        pairs += [("EN", en.resize((en.width * z, en.height * z), Image.NEAREST)) for z in [2 if en.width > 200 else 3]]
    for name, picture in pictures.items():
        if not picture.map_file:
            print(f"{name}: these pictures changed: {picture.touched()}")
    if pairs:
        count = gfx_sheet.sheets([(n, im) for n, im in pairs], out / "sheet", 1100, 1500)
        print(f"{group}: {len(images)} pictures, {count} sheets in {out}")
    print("\n".join(bad) or f"{group}: no problems")
    return bool(bad)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="+")
    ap.add_argument("--dump", action="store_true")
    a = ap.parse_args()
    data = gfx_sheet.gamedata()
    if a.dump:
        for name in a.names:
            picture = picture_of(data, name)
            for i in range(len(picture.places)):
                im = picture.image(i)
                save(im, WORK / "jp" / f"{name.replace('/', '-')}_{i}.png")
                print(name, i, im.size)
        sys.exit()
    sys.exit(max(show(data, g) for g in a.names))
