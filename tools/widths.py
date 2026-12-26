"""widths.py [--out work/text.tsv]: the pixel gate. Every English string must fit its box (docs/boxes.tsv).

Writes "id<TAB>group<TAB>jp<TAB>en" for the skill's boxes.py, which checks that every group has a measured box with a
shot. Exit 1 when a string has too many lines or characters, a word wider than the box, or a letter its font lacks.
"""
import argparse
import json
import sys
from pathlib import Path

import build
import fit
import formats
import latin
import newspaper


MOST = {"keyword": 29, "speaker": 19, "quote_mark": 1, "quote_speaker": 4}  # characters: the game's buffers (engine.md)


def problem(text, box, font, px, lines, advances):
    """What is wrong with `text` in that box, or None."""
    if len(text) > MOST.get(box, 999) or box == "quote_speaker" and len(text) != MOST[box]:
        return f"{len(text)} characters, the game has room for {MOST[box]}"
    try:
        wrapped = fit.wrap(text, px, advances[font]).split("\\n")
        wide = max(fit.width(line, advances[font]) for line in wrapped)
    except KeyError as e:
        return f"{font} has no {e}"
    if "#" in text:
        return "holds '#', which starts a control code"
    if wide > px:
        return f"{wide} px in a box of {px}"
    return f"{len(wrapped)} lines in a box of {lines}" if len(wrapped) > lines else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=build.ROOT / "work" / "text.tsv")
    a = ap.parse_args()
    files = formats.gamedata(build.ROM)
    advances = {name: font.advances() for name, font in latin.fonts(files).items()}
    known, papers, rows, bad = build.boxes(), newspaper.limits(), [], 0
    for path in sorted(build.SCRIPT.rglob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for e in doc["entries"]:
            if e["box"] == "unused":
                continue
            rows.append("\t".join((e["id"], e["box"], e["jp"], e["en"])))
            why = e["en"] and problem(e["en"], e["box"], *build.box_of(files, doc, e, known, papers), advances)
            if why:
                bad += 1
                print(f"{e['id']} ({e['box']}): {why}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(rows)} strings, {bad} do not fit")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
