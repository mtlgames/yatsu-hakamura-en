"""formats.py: readers for the game's text containers (docs/re/text.md). All little-endian, text is UTF-16LE."""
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
