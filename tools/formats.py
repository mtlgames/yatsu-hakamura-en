"""formats.py: the game's text containers (docs/re/text.md). All little-endian, text is UTF-16LE.

`strings` extracts a container's text, `insert` writes new text back (unchanged text gives the original bytes).
In the script, control codes are [x9] keyword [/x], [w30] wait, [r] carriage return, and \\n is a line break.
"""
import re
import struct

import ndspy.narc
import ndspy.rom


def gamedata(rom_path):
    """{path: bytes} of every file in GameData.narc."""
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    narc = ndspy.narc.NARC(rom.files[rom.filenames.idOf("GameData.narc")])
    return dict(walk(narc, narc.filenames))


def walk(narc, folder, prefix=""):
    for i, name in enumerate(folder.files):
        yield prefix + name, narc.files[folder.firstID + i]
    for name, sub in folder.folders:
        yield from walk(narc, sub, prefix + name + "/")


def u32(d, o):
    return struct.unpack_from("<I", d, o)[0]


def zstr(d, o):
    """(string, offset after its terminator)"""
    end = o
    while d[end:end + 2] != b"\0\0":
        if end >= len(d):
            raise ValueError(f"unterminated string at {o:#x}")
        end += 2
    return d[o:end].decode("utf-16le"), end + 2


def fmg(d):
    """{string id: string or None}"""
    if d[:4] != b"\0\0\x01\0" or u32(d, 4) != len(d):
        raise ValueError("not an FMG")
    groups, table = u32(d, 12), u32(d, 20)
    out = {}
    for g in range(groups):
        index, first, last = struct.unpack_from("<III", d, 28 + 12 * g)
        for sid in range(first, last + 1):
            off = u32(d, table + 4 * (index + sid - first))
            out[sid] = zstr(d, off)[0] if off else None
    return out


def mtb(d):
    """[(12 bytes of record attributes, string or None)]. See docs/re/text.md for the record."""
    if d[:4] != b"MTB\0" or u32(d, 4) != len(d):
        raise ValueError("not an MTB")
    count = struct.unpack_from("<H", d, 14)[0]
    table = u32(d, 20)
    out = []
    for k in range(count):
        rec = table + 16 * k
        off = u32(d, rec + 12)
        out.append((d[rec:rec + 12], zstr(d, off)[0] if off else None))
    return out


TEXT = (".mtb", ".fmg", ".nmb", ".srb", ".nws")

CODES = [(r"#X\[(\d+)\]", r"[x\1]"), (r"#x", "[/x]"), (r"#W\[(\d+)\]", r"[w\1]"), ("\r", "[r]"), ("\n", r"\\n")]
UNCODES = [(r"\[x(\d+)\]", r"#X[\1]"), (r"\[/x\]", "#x"), (r"\[w(\d+)\]", r"#W[\1]"), (r"\[r\]", "\r"), (r"\\n", "\n")]


def show(s):
    """Game string -> script string."""
    if "\\" in s or "\t" in s or "[" in re.sub(r"#[XW]\[\d+\]", "", s):
        raise ValueError(f"script markup already in {s!r}")
    for pattern, new in CODES:
        s = re.sub(pattern, new, s)
    return s


def unshow(s):
    """Script string -> game string."""
    for pattern, new in UNCODES:
        s = re.sub(pattern, new, s)
    return s


def layout(name, d):
    """(slots, texts): `slots` {position of a u32 pointer: offset it points to} for every pointer into the data
    after the headers, `texts` [(key, offset, speaker, box)] for the strings the player can read."""
    slots, texts, seen = {}, [], set()

    def point(pos, key=None, speaker=0, box=""):
        off = u32(d, pos)
        if off:
            slots[pos] = off
            if key is not None and off not in seen:  # strings shared by several pointers are one entry
                seen.add(off)
                texts.append((key, off, speaker, box))

    ext = name[-4:]
    if ext == ".mtb":
        mtb(d)  # magic and size check
        table = u32(d, 20)
        for k in range(struct.unpack_from("<H", d, 14)[0]):
            rec = table + 16 * k
            point(rec + 12, str(k), d[rec], "dialog")  # speaker: low byte of the u16, 1-based into the name table
    elif ext == ".fmg":
        fmg(d)
        groups, table = u32(d, 12), u32(d, 20)
        box = name.rsplit("/", 1)[-1].split("_")[0].split(".")[0].rstrip("0123456789").lower()
        positions = set()
        for g in range(groups):
            index, first, last = struct.unpack_from("<III", d, 28 + 12 * g)
            for sid in range(first, last + 1):
                pos = table + 4 * (index + sid - first)
                positions.add(pos)
                point(pos, str(sid), box=box)
        if len(positions) != u32(d, 16):
            raise ValueError(f"{name}: offset table entries outside the groups")
    elif ext in (".srb", ".nws"):
        if d[:4] != ext[1:].upper().encode() + b"\0" or u32(d, 4) != len(d):
            raise ValueError(f"{name}: not an {ext[1:].upper()}")
        version, count = struct.unpack_from("<HH", d, 8)
        size, text = (20, 12) if ext == ".srb" and version == 2 else (12, 8)
        for k in range(count):
            rec = 0x10 + size * k
            point(rec + text, str(k), box="flow" if ext == ".srb" else "headline")
            if size == 20:
                point(rec + 16)  # line-connection bytes stored after the strings
    elif ext == ".nmb":
        if d[:4] != b"NMB\0" or u32(d, 4) != len(d):
            raise ValueError(f"{name}: not an NMB")
        tables = [u32(d, o) for o in range(0x14, u32(d, 0x14), 4)]
        # tables 0-2: keywords, places, speakers (UTF-16); 3-6: sprite and sound paths (ASCII); the rest is not text
        for t, box in enumerate(("keyword", "place", "speaker", None, None, None, None)):
            for i, pos in enumerate(range(tables[t], tables[t + 1], 4)):
                point(pos, f"{t}.{i}" if box else None, box=box)
    else:
        raise ValueError(f"{name}: not a text container")
    return slots, texts


def speakers(d):
    """Names by speaker number - 1, from Scenario/NameData00.nmb's third table."""
    start, end = u32(d, 0x1C), u32(d, 0x20)
    return [zstr(d, u32(d, o))[0] if u32(d, o) else "" for o in range(start, end, 4)]


def strings(name, d):
    """[(key, script string, speaker number, box)] of one container."""
    return [(key, show(zstr(d, off)[0]), speaker, box) for key, off, speaker, box in layout(name, d)[1]]


def insert(name, d, new):
    """`d` with the strings in `new` {key: script string} replaced. The strings are the file's tail, so it is cut at
    every pointer target and reassembled, and the pointers and size field follow."""
    slots, texts = layout(name, d)
    offsets = {key: off for key, off, _, _ in texts}
    edits = {offsets[key]: unshow(s).encode("utf-16le") + b"\0\0" for key, s in new.items()}  # KeyError: unknown key
    cuts = sorted(set(slots.values()))
    if not cuts:
        return d
    if max(slots) >= cuts[0]:
        raise ValueError(f"{name}: pointer inside the string data")
    out, moved = bytearray(d[:cuts[0]]), {}
    for a, b in zip(cuts, cuts[1:] + [len(d)]):
        moved[a] = len(out)
        if a in edits:
            end = zstr(d, a)[1]
            if end > b:
                raise ValueError(f"{name}: a pointer lands inside the string at {a:#x}")
            out += edits[a] + d[end:b]
        else:
            out += d[a:b]
    for pos, target in slots.items():
        struct.pack_into("<I", out, pos, moved[target])
    struct.pack_into("<I", out, 4, len(out))
    return bytes(out)
