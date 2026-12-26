"""nftr.py: read and write the game's NFTR fonts. `python -X utf8 tools/nftr.py` lists every font in the dump."""
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Font:
    """glyphs: [bytes of one cell], widths: [(left bearing, ink width, advance)], cmap: {code: glyph index}."""

    def __init__(self, d):
        d = bytes(d)
        head, count = struct.unpack_from("<HH", d, 12)
        self.header, self.order, self.maps, off = d[:head], [], [], head
        self.widths = None
        for _ in range(count):
            magic, size = d[off:off + 4], struct.unpack_from("<I", d, off + 4)[0]
            body = d[off + 8:off + size]
            self.order.append(magic)
            if magic == b"FNIF":
                self.info = bytearray(body)
            elif magic == b"PLGC":
                self.w, self.h, self.size = body[0], body[1], struct.unpack_from("<H", body, 2)[0]
                self.cglp = body[4:8]  # baseline, max advance, bpp, rotation
                self.bpp = body[6]
                self.count = (len(body) - 8) // self.size
                self.glyphs = [bytes(body[8 + self.size * i:8 + self.size * (i + 1)]) for i in range(self.count)]
                self.glyph_tail = body[8 + self.size * self.count:]
            elif magic == b"HDWC":
                first, last = struct.unpack_from("<HH", body, 0)
                if first or self.widths is not None:
                    raise ValueError("width table split in blocks: not handled")
                self.widths = [struct.unpack_from("<bBB", body, 8 + 3 * i) for i in range(last + 1)]
            elif magic == b"PAMC":
                self.maps.append(bytes(body))
            else:
                raise ValueError(f"unknown block {magic}")
            off += size
        del self.glyphs[len(self.widths):]  # block padding can look like a last glyph

    def proportional(self):
        """Give printable ASCII its ink width + 1 px. FontBase stores every glyph's ink from column 0 and centres it
        in a 6 px advance with the left bearing, so only the width table changes."""
        for code, glyph in self.cmap.items():
            if 0x21 <= code < 0x7F:
                ink = self.widths[glyph][1]
                self.widths[glyph] = (0, ink, ink + 1)
            elif code == 0x20:
                self.widths[glyph] = (0, 0, 4)

    def put(self, char, rows, advance, left=0):
        """Add or replace `char`: rows of pixel values with the ink from column 0 (missing rows and columns = empty)."""
        bits = 0
        for y in range(self.h):
            for x in range(self.w):
                row = rows[y] if y < len(rows) else []
                bits = bits << self.bpp | (row[x] if x < len(row) else 0)
        cell = (bits << (8 * self.size - self.bpp * self.w * self.h)).to_bytes(self.size, "big")
        ink = max((x + 1 for row in rows for x, v in enumerate(row) if v), default=0)
        if ink > self.w or any(v for row in rows[self.h:] for v in row):
            raise ValueError(f"{char!r} does not fit a {self.w}x{self.h} cell")
        glyph = self.cmap.get(ord(char))
        if glyph is None:
            glyph = len(self.glyphs)
            self.glyphs.append(b"")
            self.widths.append(None)
            self.glyph_tail = b""
            k = next(i for i, m in enumerate(self.maps) if m[4:6] == b"\2\0")
            n = struct.unpack_from("<H", self.maps[k], 12)[0]
            pairs = struct.unpack_from("<%dH" % (2 * n), self.maps[k], 14)
            pairs = sorted([*zip(pairs[::2], pairs[1::2]), (ord(char), glyph)])
            self.maps[k] = self.maps[k][:12] + struct.pack("<%dH" % (1 + 2 * len(pairs)), len(pairs), *sum(pairs, ()))
        self.glyphs[glyph] = cell
        self.widths[glyph] = (left, ink, advance)

    def advances(self):
        return {chr(c): self.widths[g][2] for c, g in self.cmap.items()}

    def save(self):
        """NFTR bytes; an unchanged font gives its original bytes."""
        blocks, maps, offsets, at = [], iter(self.maps), {}, len(self.header)
        for magic in self.order:
            if magic == b"FNIF":
                body = bytes(self.info)
            elif magic == b"PLGC":
                body = struct.pack("<BBH", self.w, self.h, self.size) + self.cglp + b"".join(self.glyphs) + self.glyph_tail
            elif magic == b"HDWC":
                body = struct.pack("<HHI", 0, len(self.widths) - 1, 0) + b"".join(struct.pack("<bBB", *w) for w in self.widths)
            else:
                body = next(maps)
            body += b"\0" * (-len(body) % 4)
            offsets.setdefault(magic, []).append(at + 8)
            blocks.append([magic, body])
            at += 8 + len(body)
        # pointers: FNIF -> glyphs, widths, first map; each map -> the next
        maps_at, k = offsets[b"PAMC"] + [0], 0
        for block in blocks:
            if block[0] == b"FNIF":
                block[1] = block[1][:8] + struct.pack("<III", offsets[b"PLGC"][0], offsets[b"HDWC"][0], maps_at[0]) + block[1][20:]
            elif block[0] == b"PAMC":
                k += 1
                block[1] = block[1][:8] + struct.pack("<I", maps_at[k]) + block[1][12:]
        out = b"".join(m + struct.pack("<I", 8 + len(b)) + b for m, b in blocks)
        return self.header[:8] + struct.pack("<I", len(self.header) + len(out)) + self.header[12:] + out

    @property
    def cmap(self):
        out = {}
        for m in self.maps:
            first, last, kind = struct.unpack_from("<HHH", m, 0)
            if kind == 0:
                start = struct.unpack_from("<H", m, 12)[0]
                out.update((c, start + c - first) for c in range(first, last + 1))
            elif kind == 1:
                table = struct.unpack_from("<%dH" % (last - first + 1), m, 12)
                out.update((first + i, g) for i, g in enumerate(table) if g != 0xFFFF)
            else:
                n = struct.unpack_from("<H", m, 12)[0]
                pairs = struct.unpack_from("<%dH" % (2 * n), m, 14)
                out.update(zip(pairs[::2], pairs[1::2]))
        return out

    def pixels(self, index):
        """Rows of pixel values (0 = empty)."""
        bits = int.from_bytes(self.glyphs[index], "big")
        total, mask = 8 * self.size, (1 << self.bpp) - 1
        return [[bits >> (total - self.bpp * (y * self.w + x + 1)) & mask for x in range(self.w)] for y in range(self.h)]


def fonts():
    import formats
    files = formats.gamedata(ROOT / "rom" / "Yatsu Hakamura.nds")
    return {k: Font(v) for k, v in files.items() if k.startswith("Font/") and k.upper().endswith(".NFTR")}


if __name__ == "__main__":
    for name, f in fonts().items():
        cmap = f.cmap
        ascii_ = {chr(c): f.widths[g] for c, g in cmap.items() if 0x20 <= c < 0x7F}
        print(name, f"{f.w}x{f.h} {f.bpp}bpp glyphs={len(f.glyphs)} advances={sorted({w[2] for w in f.widths})}",
              f"info={f.info.hex()} maps={[m[:6].hex() for m in f.maps]}")
        print("   ASCII", " ".join(f"{c}{w[2]}" for c, w in ascii_.items()) or "none")
        print("   ", "".join(map(chr, sorted(cmap)))[:60])
