"""pack.py: byte-exact repack of the game's containers: NARC, nested NARC, and .blz (LZ10 around a NARC).

ndspy's NARC.save pads with 00 (the game uses FF) and reorders the name table; narc_pack keeps that table verbatim.
Only .blz files are compressed (Param/SceneList.prm starts with 0x10 but is a plain table).
"""
import struct

import ndspy.lz10
import ndspy.narc


def narc_parts(d):
    """(files by id, BTNF section as stored)"""
    count = struct.unpack_from("<H", d, 0x18)[0]
    fnt = 0x1C + 8 * count
    img = fnt + struct.unpack_from("<I", d, fnt + 4)[0] + 8
    fat = struct.unpack_from("<%dI" % (2 * count), d, 0x1C)
    return [d[img + a:img + b] for a, b in zip(fat[::2], fat[1::2])], d[fnt:img - 8]


def narc_pack(d, files):
    """NARC bytes: header and name table of `d`, contents `files`."""
    fat, img = bytearray(), bytearray()
    for f in files:
        fat += struct.pack("<II", len(img), len(img) + len(f))
        img += f
        img += b"\xff" * (-len(img) % 4)
    btaf = b"BTAF" + struct.pack("<II", 12 + len(fat), len(files)) + fat
    body = btaf + narc_parts(d)[1] + b"GMIF" + struct.pack("<I", 8 + len(img)) + img
    return d[:8] + struct.pack("<I", 16 + len(body)) + d[12:16] + body


def compress(u):
    """LZ10 as the game's packer does it: greedy longest match, farthest first, distance >= 2, no padding."""
    out = bytearray(b"\x10" + len(u).to_bytes(3, "little"))
    i, n = 0, len(u)
    while i < n:
        flags, at = 0, len(out)
        out.append(0)
        for bit in range(8):
            if i >= n:
                break
            start, best, length, most = max(0, i - 0x1000), 0, 3, min(18, n - i)
            while length <= most:
                found = u.find(u[i:i + length], start, i - 2 + length)
                if found < 0:
                    break
                start, best = found, length  # no earlier position can match any longer
                while best < most and u[found + best] == u[i + best]:
                    best += 1
                pos, length = found, best + 1
            if best:
                dist = i - pos - 1
                out += bytes(((best - 3) << 4 | dist >> 8, dist & 255))
                flags |= 0x80 >> bit
                i += best
            else:
                out.append(u[i])
                i += 1
        out[at] = flags
    return bytes(out)


def names(d, count):
    """[path or id string] by file id."""
    table = ndspy.narc.NARC(d).filenames
    return [table.filenameOf(i) or str(i) for i in range(count)]


def repack(d, edits, path="", full=False):
    """`d` (a NARC) with the files in `edits` {path: bytes} replaced; a path crosses containers with "/"
    ("40_BG/x.blz/y.NCGR"). Untouched containers are kept as they are, unless `full` rebuilds every one of them.
    Pops what it uses from `edits`, so leftovers are wrong paths."""
    # shortcut: one core, about 90 s to compress all 1026 .blz; compress in a process pool if builds get slow
    files, _ = narc_parts(d)
    out = []
    for name, data in zip(names(d, len(files)), files):
        key = path + name
        if key in edits:
            data = edits.pop(key)
        elif full or any(k.startswith(key + "/") for k in edits):
            if data[:4] == b"NARC":
                data = repack(data, edits, key + "/", full)
            elif name.endswith(".blz"):
                plain = bytes(ndspy.lz10.decompress(data))
                new = repack(plain, edits, key + "/", full)
                if full or new != plain:
                    data = compress(new)
        out.append(data)
    return narc_pack(d, out)
