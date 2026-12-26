"""build.py [--marker [STRETCH]] [--out FILE]: rom/ dump + script/ English + fonts + ARM9 patches -> build/yatsu-hakamura_en.nds.

--marker replaces every untranslated string with "<id> The quick brown fox..." at STRETCH (2.2) times the Japanese
length and writes build/marker.nds: a box without an id shows text that is not extracted.
"""
import argparse
import json
import re
import struct
import zlib
from pathlib import Path

import ndspy.rom
from ndspy import _common

import chart
import check_rom
import engine
import fit
import crossword
import formats
import gfx
import latin
import movie
import ndsrom
import newspaper
import pack

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Yatsu Hakamura.nds"
# (script file, records, speaker number): the original gives these villagers of 1566 to a shop clerk of 1948;
# the same scene on the other route (s02_02_00:71-73) has it right
SPEAKERS = [("Scenario/s02/s02_02_11.mtb", (63, 64, 65), 0x16)]
OUT = ROOT / "build" / "yatsu-hakamura_en.nds"
SCRIPT = ROOT / "script"
FOX = "The quick brown fox jumps over the lazy dog while Kindaichi scratches his head and waits. "
BOXES = ROOT / "docs" / "boxes.tsv"
TITLE = "The Village of\nEight Graves\nFROMSOFTWARE"


def build(edits=None, arm9=None):
    """ROM bytes with `edits` {path in GameData.narc: bytes} and `arm9` (patch function) applied."""
    check_rom.check()
    orig = ROM.read_bytes()
    rom = ndspy.rom.NintendoDSRom(orig)
    gamedata = rom.filenames.idOf("GameData.narc")
    left = dict(edits or {})
    rom.files[gamedata] = pack.repack(bytes(rom.files[gamedata]), left)
    if left:
        raise ValueError(f"not in GameData.narc: {sorted(left)}")
    if arm9:
        rom.arm9 = arm9(rom.arm9)
    if edits:  # the identity build keeps the dump's
        rom.iconBanner = banner(rom.iconBanner)
    return ndsrom.save(rom, orig)


def banner(old):
    """The DS menu's title, English in all six language slots (+0x240, 0x100 bytes each); CRC-16 of +0x20..+0x83F at +2."""
    out = bytearray(old)
    out[0x240:0x840] = TITLE.encode("utf-16le").ljust(0x100, b"\0") * 6
    struct.pack_into("<H", out, 2, _common.crc16(out[0x20:0x840]))
    return bytes(out)


def marker(entry, stretch):
    """Stress text for one string: its id, then filler to `stretch` times the Japanese length."""
    jp = fit.CODE.sub("", entry["jp"]).replace("\\n", "")
    size = round(stretch * len(jp))
    name = entry["id"].replace("_", ".")
    text = (name + " " + FOX * (size // len(FOX) + 1))[:max(size, len(name))].rstrip()
    word = re.search(r"\[x\d+\]", entry["jp"])  # a keyword to tap
    return f"{word[0]}{name}[/x]{text[len(name):]}" if word else text


def torture(n):
    """Every character the script may use, double spaces and capitals side by side; string `n` starts further in."""
    chars = [c for c in latin.CHARS if c not in "#[]\\ "]
    groups = ["".join(chars[k:k + 9]) for k in range(0, len(chars), 9)] + [" WAVE", "ToTAVA.", "\"fjy\"", "ffi", "'Tis"]
    n = n * 5 % len(groups)
    return " ".join((groups[n:] + groups[:n]) * 9)


def boxes():
    """{text group: (font file, widest line in px, lines)} from docs/boxes.tsv."""
    rows = [r.split("\t") for r in BOXES.read_text(encoding="utf-8").splitlines() if r and r[0] != "#"]
    return {r[0]: (f"Font/{r[5]}.NFTR", int(r[2]), int(r[6])) for r in rows}


def box_of(files, doc, entry, known, papers):
    """(font file, px, lines) of the box an entry is drawn in."""
    key = entry["id"].split(":", 1)[1]
    if entry["box"] == "news":
        letter, px, lines = papers[entry["id"].removeprefix("news_").split("_")[0], int(key)]
        return f"Font/FontNews{letter}.NFTR", px, lines
    font, px, lines = known[entry["box"]]
    if entry["box"] == "flow":  # px = right edge of the notebook page; every note starts at its own x
        return font, formats.flow_room(files[doc["file"]], px)[key], entry["jp"].count("\\n") + 1
    if entry["box"] == "dialog":  # narration cards have the screen to themselves and hold as many lines as the Japanese
        lines = max(lines, entry["jp"].count("\\n") + 1)
    return font, px, lines


def text_edits(files, fonts, mark=0):
    """{file: {key: English, wrapped}} for every container with English in script/ (`mark`: marker stretch, 0 = none)."""
    out, known, papers = {}, boxes(), newspaper.limits()
    advances = {name: font.advances() for name, font in fonts.items()}
    for path in sorted(SCRIPT.rglob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for n, e in enumerate(doc["entries"]):
            text = e["en"] or (torture(n) if mark < 0 else marker(e, mark) if mark else "")
            if text and e["box"] != "unused":
                font, px, lines = box_of(files, doc, e, known, papers)
                text = fit.wrap(text, px, advances[font])
                if e["box"] == "ticker" and not text.endswith(" "):
                    text += " "  # the hints scroll by one after another
                if mark < 0:
                    text = "\\n".join(text.split("\\n")[:lines])
                out.setdefault(doc["file"], {})[e["id"].split(":", 1)[1]] = text
    return out


def clue_wrap(font, px, lines, fonts):
    advances = fonts[font].advances()

    def wrap(text):
        out = fit.wrap(text, px, advances).split("\\n")
        if len(out) > lines or max(fit.width(line, advances) for line in out) > px:
            raise ValueError(f"crossword clue too long: {text}")
        return "\n".join(out)
    return wrap


def string_ids(entries=None):
    """{string id: number} for textcover.py, which wants a hex number per string: CRC-32 of the id.

    Without the crosswords' answers (the game compares them with the squares and never draws them) and the Japanese
    clues that the English puzzles have no word for."""
    clues = {f"CWQ_00_{n}:{k}" for n, puzzle in crossword.puzzles().items() for k in crossword.build(*puzzle)[1]}
    ids = entries or [e["id"] for path in sorted(SCRIPT.rglob("*.json"))
                      for e in json.loads(path.read_text(encoding="utf-8"))["entries"]
                      if e["box"] not in ("unused", "answer") and (not e["id"].startswith("CWQ_") or e["id"] in clues)]
    out = {i: zlib.crc32(i.encode()) for i in ids}
    if len(set(out.values())) != len(ids):
        raise ValueError("two strings share a number")
    return out


def english(mark=0):
    edits, code = plan(mark)
    return build(edits, lambda arm9: engine.patch(arm9, code))


def plan(mark=0):
    """(edits for GameData.narc, English for the program's strings): everything the build is going to change."""
    files = formats.gamedata(ROM)
    fonts = latin.fonts(files)
    text = text_edits(files, fonts, mark)
    code = text.pop(formats.CODE_FILE, {})
    edits = {name: formats.insert(name, bytes(files[name]), new) for name, new in text.items()}
    for name, records, speaker in SPEAKERS:
        d = edits[name] = bytearray(edits.get(name, files[name]))
        for k in records:
            d[formats.u32(d, 20) + 16 * k] = speaker
    font, px, lines = boxes()["clue"]
    for part in ({name: font.save() for name, font in fonts.items()}, newspaper.edits(files),
                 crossword.edits(files, clue_wrap(font, px, lines, fonts)), gfx.edits(files), chart.edits(files),
                 movie.edits(files)):
        if clash := edits.keys() & part.keys():
            raise ValueError(f"written twice: {sorted(clash)}")
        edits.update(part)
    return edits, code


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marker", nargs="?", type=float, const=2.2, default=0, metavar="STRETCH")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--torture", dest="marker", action="store_const", const=-1, help=torture.__doc__)
    a = ap.parse_args()
    out = a.out or (OUT.with_name("marker.nds") if a.marker else OUT)
    data = english(a.marker)
    if a.marker >= 0 and len(data) > ROM.stat().st_size:
        raise SystemExit(f"{len(data)} bytes: larger than the 32 MB cartridge")
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(data)
    if not a.marker:
        rows = [f"{i}\t{n:08x}\n" for i, n in string_ids().items()]
        out.with_name("strings.tsv").write_text("".join(rows), encoding="utf-8", newline="\n")
    print(f"wrote {out} ({len(data)} bytes)")
