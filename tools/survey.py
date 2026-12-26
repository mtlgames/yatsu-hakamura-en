"""Which rows of the graphics-text survey (docs/re/graphics.md) are not English yet.

A row is done when gfx/*.tsv draws every file it names, or when its last cell starts with
"kept:" (why the Japanese stays) or "done:" (which tool draws it). Exit 1 while any other row is left.

    python -X utf8 tools/survey.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = re.compile(r"(?:BG|OBJ|Event|Cut|Copy|News|Sfx|Sok|Clear|Font)_\w+")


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


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    rows = left()
    for missing, cells in rows:
        print(", ".join(missing), "|", " | ".join(cells[1:])[:110])
    print(f"{len(rows)} survey rows are not English yet")
    sys.exit(bool(rows))
