"""newspaper.py: horizontal text boxes for the newspaper pages (docs/re/engine.md, "Newspapers").

`layout.tsv` columns: paper, string id, x, y (page pixels), w, h (tiles), font (A body, B headline), gap (px between lines).
All pages of a paper (news_XX_01..04) share one layout. Run directly with paper numbers it draws each page's background
with its boxes to work/tmp/paper_XX.png.
"""
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = ROOT / "tools" / "newspaper.tsv"
FONTS = {"A": 3, "B": 4}
LINE = {"A": 14, "B": 25}


def rows(d):
    """{id: offset of its data} from a .psc (12-byte text boxes) or .psi (8-byte placed objects) file."""
    first = struct.unpack_from("<I", d, 0x44)[0]
    return dict(struct.unpack_from("<II", d, at) for at in range(0x40, first - 11, 12))


def layout():
    """{(paper, string id): (x, y, w, h, font letter, gap)}"""
    out = {}
    for line in LAYOUT.read_text(encoding="utf-8").splitlines()[1:]:
        paper, sid, x, y, w, h, font, gap = line.split("\t")
        out[paper, int(sid)] = (int(x), int(y), int(w), int(h), font, int(gap))
    return out


def limits():
    """{(paper, string id): (font letter, width in px, lines)} of each text box."""
    return {k: (f, 8 * w, (8 * h + gap) // (LINE[f] + gap)) for k, (_, _, w, h, f, gap) in layout().items()}


def edits(files):
    """{path in GameData.narc: bytes} of the page descriptions with every box in the layout moved and made horizontal,
    and of two other screens with even letter spacing."""
    out = {}
    for (paper, sid), (x, y, w, h, font, gap) in layout().items():
        base = f"SceneInfo/news_{paper}.narc/news_{paper}"
        for ext in (".psc", ".psi"):
            if base + ext not in out:
                out[base + ext] = bytearray(member(files, base + ext))
        psi, psc = out[base + ".psi"], out[base + ".psc"]
        at = rows(psi)[sid]
        if psi[at] != 0x14:
            raise ValueError(f"news_{paper}: {sid} is not a text box")
        struct.pack_into("<hh", psi, at + 4, x, y)
        box = rows(psc)[psi[at + 1]]
        psc[box + 2:box + 9] = bytes((w, h, 0, 0, 0, gap, 0))
        psc[box + 9] = FONTS[font]
    # letter spacing meant for kanji: +2 in the notebook's flow chart, -1 and -2 on the save card and its chapter list
    for name in ("event_List", "data_select"):
        path = f"SceneInfo/{name}.narc/{name}.psc"
        out[path] = bytearray(member(files, path))
        for box in rows(out[path]).values():
            out[path][box + 6] = 0
    return {k: bytes(v) for k, v in out.items()}


def member(files, path):
    import ndspy.narc
    outer, name = path.rsplit("/", 1)
    return ndspy.narc.NARC(files[outer]).getFileByName(name)


if __name__ == "__main__":
    import sys

    from PIL import ImageDraw

    import formats
    import gfx_sheet
    files = formats.gamedata(ROOT / "rom" / "Yatsu Hakamura.nds")
    art = {k.lower(): v for k, v in files.items() if k.startswith("News/")}
    for paper in sys.argv[1:]:
        pictures = member(files, f"SceneInfo/news_{paper}_01.narc/news_{paper}_01.psd")
        pictures = {i: pictures[o:].split(b"\0", 1)[0].decode().removesuffix("_s").lower() + ".blz"
                    for i, o in rows(pictures).items()}
        page = pictures.pop(20).replace("_s.", ".").replace("news/news_0", "news/news_")
        im = next(i for i in gfx_sheet.images(art[page]) if i.width > 500).convert("RGBA")
        psi = bytes(member(files, f"SceneInfo/news_{paper}.narc/news_{paper}.psi"))
        cells = {k: gfx_sheet.images(art[v]) for k, v in pictures.items()}
        for at in rows(psi).values():
            kind, picture, x, y = struct.unpack_from("<BBxx2h", psi, at)
            if kind == 8 and picture in cells and (cell := next(cells[picture], None)):  # placed in cell order
                dx, dy = cell.info["origin"]
                im.paste(cell, (x + dx, y + dy), cell)
        draw = ImageDraw.Draw(im)
        for (p, sid), (x, y, w, h, font, _) in layout().items():
            if p == paper:
                draw.rectangle((x, y, x + 8 * w, y + 8 * h), outline="red")
                draw.text((x + 2, y + 2), f"{sid} {font}", fill="blue")
        im.save(ROOT / f"work/tmp/paper_{paper}.png")
