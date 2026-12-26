"""Which rows of the graphics-text survey (docs/re/graphics.md) are not English yet.

A row is done when gfx/*.tsv draws every file it names, or when its last cell starts with
"kept:" (why the Japanese stays) or "done:" (which tool draws it). One drawn cell is not the whole file (a pressed
button, a scrolled list has tiles of its own): every other piece of a drawn file must stand in gfx/textless.txt as
looked at and without Japanese to redraw. Exit 1 while any row or piece is left.

    python -X utf8 tools/survey.py            check
    python -X utf8 tools/survey.py --look     the pieces not in the list yet, as sheets work/gfx/undrawn_N.png
    python -X utf8 tools/survey.py --accept   put them into gfx/textless.txt, after looking at the sheets
"""
import re
import sys
from pathlib import Path

from PIL import Image

import gfx
import gfx_sheet

ROOT = Path(__file__).resolve().parents[1]
FILE = re.compile(r"(?:BG|OBJ|Event|Cut|Copy|News|Sfx|Sok|Clear|Font)_\w+")
TEXTLESS = ROOT / "gfx" / "textless.txt"


def names(cell):
    """The files a survey cell names: "BG_1_01, _02" gives BG_1_01 and BG_1_02, "Sfx_1 to Sfx_9" or "Sfx_1-9" all of them."""
    out = []
    for part in re.split(r"[,;]\s*|\s+/\s+", cell.replace("*", "")):
        ends = re.findall(r"[A-Za-z]+_\w+|(?<![A-Za-z0-9])_\w+", part)
        full = []
        for name in ends:
            if name[0] == "_" and (out or full):
                base = (full or out)[-1]
                name = base[:-len(name)] + name
            full.append(name)
        if len(full) == 2 and re.search(r" to | \.\. |–", part):
            a, b = (re.fullmatch(r"(.*?)(\d+)", f) for f in full)
            if a and b and a[1] == b[1]:
                full = [f"{a[1]}{n:0{len(a[2])}}" for n in range(int(a[2]), int(b[2]) + 1)]
        out += full
    return out


def table(text):
    """[(files, the row's cells)]"""
    out = []
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        if line.startswith("|") and len(cells) >= 3 and (found := names(cells[0])):
            out.append((found, cells))
    return out


def left():
    drawn = {line.split("\t")[0].split("/")[-1] for path in (ROOT / "gfx").glob("*.tsv")
             for line in path.read_text(encoding="utf-8").splitlines()[1:]}
    out = []
    for found, cells in table((ROOT / "docs" / "re" / "graphics.md").read_text(encoding="utf-8")):
        missing = [f for f in found if f not in drawn]
        if missing and not cells[-1].startswith(("kept:", "done:")):
            out.append((missing, cells))
    return out


def undrawn(files, edits):
    """{(file, first tile byte): (picture, object)} of the pieces of drawn files that no row changes, blank ones left out."""
    out = {}
    for name in sorted({r["file"] for p in gfx.GFX.glob("*.tsv") for r in gfx.rows(p.stem)}):
        if name.endswith(".nsbmd"):
            continue
        picture = gfx.picture_of(files, name)
        new = edits.get(f"{name}.blz/{picture.tile_file}")
        if picture.map_file or new is None:
            continue
        new = gfx_sheet.chars(new)[0]
        for obj in (o for _, _, objs in picture.places for o in objs):
            span = slice(obj[4], obj[4] + obj[2] * obj[3] * picture.bpp // 8)
            if picture.tiles[span] == new[span] and any(new[span]):
                out.setdefault((name, obj[4]), (picture, obj))
    return out


def textless():
    lines = TEXTLESS.read_text(encoding="utf-8").splitlines() if TEXTLESS.exists() else []
    return {(name, int(at)) for name, _, ats in (line.partition("\t") for line in lines if line[:1] not in ("", "#"))
            for at in ats.split()}


def look(pieces):
    pairs = []
    for (name, at), (picture, obj) in pieces.items():
        im = picture.render((obj[2], obj[3], [(0, 0, *obj[2:])]))
        page = Image.new("RGBA", im.size, (96, 96, 112, 255))
        page.alpha_composite(im)
        pairs.append((f"{name.split('/')[-1]} {at}", page.resize((im.width * 2, im.height * 2), Image.NEAREST)))
    return gfx_sheet.sheets(pairs, gfx.WORK / "undrawn", 1500, 1500)


def accept(pieces):
    by_file = {}
    for name, at in sorted(textless() | pieces.keys()):
        by_file.setdefault(name, []).append(str(at))
    TEXTLESS.write_text("# tools/survey.py --accept: pieces (first tile byte) of drawn files that were looked at: no Japanese to redraw\n"
                        + "".join(f"{name}\t{' '.join(ats)}\n" for name, ats in by_file.items()), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    data = gfx_sheet.gamedata()
    known = textless()
    pieces = {k: v for k, v in undrawn(data, gfx.edits(data)).items() if k not in known}
    if "--look" in sys.argv:
        print(f"{look(pieces) if pieces else 0} sheets of {len(pieces)} pieces in {gfx.WORK}")
        sys.exit()
    if "--accept" in sys.argv:
        accept(pieces)
        pieces = {}
    rows = left()
    for missing, cells in rows:
        print(", ".join(missing), "|", " | ".join(cells[1:])[:110])
    print(f"{len(rows)} survey rows are not English yet")
    for name in sorted({name for name, _ in pieces}):
        print(f"{name}: pieces no row draws, not in {TEXTLESS.name}: {[at for n, at in pieces if n == name]}")
    print(f"{len(pieces)} pieces of drawn pictures not looked at")
    sys.exit(bool(rows or pieces))
