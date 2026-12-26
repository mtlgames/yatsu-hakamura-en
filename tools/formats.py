"""formats.py: the game's text containers (docs/re/text.md). All little-endian, text is UTF-16LE.

`strings` extracts a container's text, `insert` writes new text back (unchanged text gives the original bytes).
In the script, control codes are [x9] keyword [/x], [w30] wait, [r] carriage return, and \\n is a line break.
"""
import re
import struct

import ndspy.narc
import ndspy.rom


def gamedata(rom_path):
    """{path: bytes} of every file in GameData.narc, and the ARM9 program as "arm9.bin"."""
    rom = ndspy.rom.NintendoDSRom.fromFile(rom_path)
    narc = ndspy.narc.NARC(rom.files[rom.filenames.idOf("GameData.narc")])
    return {**dict(walk(narc, narc.filenames)), CODE_FILE: bytes(rom.arm9)}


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


TEXT = (".mtb", ".fmg", ".nmb", ".srb", ".nws", ".pzl")

CODE_FILE = "arm9.bin"
# literal-pool address of each string the code draws: (its encoding, text group). The cp932 ones are printf formats.
CODE_STRINGS = {
    0x20324BC: ("cp932", "news_count"), 0x203377C: ("cp932", "news_date"), 0x2033964: ("cp932", "news_date"),
    0x2033968: ("cp932", "puzzle_no"), 0x203DD24: ("cp932", "puzzle_count"), 0x203EDBC: ("cp932", "puzzle_no"),
    0x20457BC: ("cp932", "save_slot"), 0x20457C0: ("cp932", "save_slot"), 0x20457C8: ("cp932", "save_slot"),
    0x207FB70: ("cp932", "quote_chapter"), 0x207FB74: ("utf-16le", "quote_speaker"),
    0x207FB6C: ("utf-16le", "keyword"),
    0x2052400: ("utf-16le", "quote_mark"), 0x2052404: ("utf-16le", "quote_mark"),
    0x2057664: ("utf-16le", "quote_mark"), 0x2057668: ("utf-16le", "quote_mark"),
}


def code_strings(arm9):
    """[(key, string, speaker number, text group)] of the strings in the program; the key is the literal's address."""
    out = []
    for at, (encoding, box) in CODE_STRINGS.items():
        off = u32(arm9, at - 0x2000000) - 0x2000000
        text = zstr(arm9, off)[0] if encoding == "utf-16le" else arm9[off:arm9.index(b"\0", off)].decode(encoding)
        out.append((f"{at:x}", text, 0, box))
    return out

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


# developer scripts (animation checks, background list, "event 1") and a flow chart left from the previous game
UNUSED = ("s00_00_03", "s00_00_04", "s00_00_82", "s00_01_06", "s00_12_01", "s00_99_00", "ScenarioRecord10")
HELP = [(1, "notice"), (10, "list_help"), (20, "ticker"), (100, "list_help"), (200, "confirm"), (210, "ticker"),
        # 310, 320, 321 and 351-449 were never seen: no code asks for them by number; translated all the same
        (300, "disclaimer"), (301, "notice"), (311, "name_help"), (320, "notice"), (323, "ticker"), (330, "chapter"), (351, "place"), (500, "confirm"), (5000, "thought"), (5100, "headline")]


def message_box(name, sid):
    """Text group of one FMG message, by file and id (docs/boxes.tsv, docs/re/text.md)."""
    stem = name.rsplit("/", 1)[-1].split(".")[0]
    kind = stem.split("_")[0].rstrip("0123456789").lower()
    if kind == "help":
        return [box for first, box in HELP if first <= sid][-1]
    if kind == "cwq":
        return "answer" if sid < 100 else "clue"
    if kind == "test" and sid >= 20:
        return "disclaimer" if sid == 20 else "notice"  # then "touch the screen" and "write your name"
    if kind == "mmq":
        return "ticker"  # never seen: the arithmetic puzzles show help 220.. instead
    if kind == "hmes" and sid < 1000:
        return "ticker"  # prompts left from the previous game, yet a tutorial shows hmes01:1 in the help bar
    if kind in ("test", "cwl") or kind == "news" and int(stem.split("_")[1]) > 20:  # debug strings, cell numbers,
        return "unused"  # pages whose pictures are not in the ROM
    return kind


def layout(name, d):
    """(slots, texts): `slots` {position of a u32 pointer: offset it points to} for every pointer into the data
    after the headers, `texts` [(key, offset, speaker, box)] for the strings the player can read."""
    slots, texts, seen = {}, [], set()
    unused = name.rsplit("/", 1)[-1][:-4] in UNUSED

    def point(pos, key=None, speaker=0, box=""):
        off = u32(d, pos)
        if off:
            slots[pos] = off
            if key is not None and off not in seen:  # strings shared by several pointers are one entry
                seen.add(off)
                blank = d[off:off + 12] == "blank\0".encode("utf-16le")  # placeholder in Outline.fmg
                texts.append((key, off, speaker, "unused" if unused or blank else box))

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
        positions = set()
        for g in range(groups):
            index, first, last = struct.unpack_from("<III", d, 28 + 12 * g)
            for sid in range(first, last + 1):
                pos = table + 4 * (index + sid - first)
                positions.add(pos)
                point(pos, str(sid), box=message_box(name, sid))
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
    elif ext == ".pzl":
        if d[:4] != b"PZL\0" or u32(d, 4) != len(d):
            raise ValueError(f"{name}: not a PZL")
        for k in range(struct.unpack_from("<H", d, 10)[0]):
            point(0x10 + 8 * k + 4, str(k), box="puzzle_kind")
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


def flow_room(d, edge):
    """{key: px from a note's start to the page's `edge`, or to 6 px before the note beside it} of an .srb."""
    size, text = (20, 12) if d[8] == 2 else (12, 8)
    notes = {}
    for k in range(struct.unpack_from("<H", d, 10)[0]):
        rec = 0x10 + size * k
        words = zstr(d, u32(d, rec + text))[0] if u32(d, rec + text) else ""
        top = struct.unpack_from("<H", d, rec + 8)[0] if size == 20 else 1000 * k  # version 1 keeps no height there
        notes[str(k)] = d[rec + 7], top, top + 16 * (words.count("\n") + 1), bool(words)
    return {key: min([edge] + [x2 - 6 for x2, top2, end2, words in notes.values()
                               if words and x2 > x and top2 < end and top < end2]) - x
            for key, (x, top, end, _) in notes.items()}


def speakers(d):
    """Names by speaker number - 1, from Scenario/NameData00.nmb's third table."""
    start, end = u32(d, 0x1C), u32(d, 0x20)
    return [zstr(d, u32(d, o))[0] if u32(d, o) else "" for o in range(start, end, 4)]


def strings(name, d):
    """[(key, script string, speaker number, box)] of one container."""
    if name == CODE_FILE:
        return code_strings(d)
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
