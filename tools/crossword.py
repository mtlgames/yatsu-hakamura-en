"""The English crosswords: script/crosswords.txt -> Minigame/CWL_00_NN.dat (grid) and Msg/CWQ_00_NN.fmg (answers, clues).

crossword.py: check every puzzle and print the count. Formats: docs/re/engine.md, "Crosswords".
"""
import re
import struct
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "script" / "crosswords.txt"
NONE, BLACK, LETTER, ACROSS, DOWN = 0xFF, 0x40, 4, 1, 2


def puzzles():
    """{number: (keyword, rows, {word: clue})}"""
    out = {}
    for block in SOURCE.read_text(encoding="utf-8").split("\n\n")[1:]:
        head, grid, *clues = block.strip().splitlines()
        number, keyword = head.split()
        if number in out:
            raise ValueError(f"crossword {number} is there twice")
        out[number] = keyword, grid.split("/"), dict(line.split(": ", 1) for line in clues)
    return out


def runs(rows):
    """[(cells, word)] of the runs of two or more white squares in each row."""
    return [([(m.start() + i, y) for i in range(len(m[0]))], m[0]) for y, row in enumerate(rows)
            for m in re.finditer("[^#]{2,}", row)]


def down_runs(rows):
    """The same for the columns, in the order the words start in, row by row."""
    out = [([(y, x) for x, y in cells], word) for cells, word in runs(["".join(c) for c in zip(*rows)])]
    return sorted(out, key=lambda r: r[0][0][::-1])


def keyword_squares(keyword, rows):
    """One square for each letter, spread over the grid: the last free square with that letter for every second one."""
    free = [(x, y) for y, row in enumerate(rows) for x in range(len(row))]
    out = []
    for i, letter in enumerate(keyword):
        square = next((c for c in (reversed(free) if i % 2 else free) if rows[c[1]][c[0]] == letter), None)
        if square is None:
            raise ValueError(f"no square left for the {letter} of {keyword}")
        free.remove(square)
        out.append(square)
    return out


def grid(rows, squares):
    """The .dat: size, then across id, down id and flags of each square, then the numbered squares, counted from 1."""
    w, h = len(rows[0]), len(rows)
    ids = {}
    for bit, base, lines in (ACROSS, 0, runs(rows)), (DOWN, 50, down_runs(rows)):
        for n, (cells, _) in enumerate(lines):
            for i, cell in enumerate(cells):
                ids[cell, bit] = base + n, bit * (i == 0)
    out = bytearray([w << 4 | h])
    for y, row in enumerate(rows):
        for x, letter in enumerate(row):
            across, a = ids.get(((x, y), ACROSS), (NONE, 0))
            down, d = ids.get(((x, y), DOWN), (NONE, 0))
            out += bytes([across, down, BLACK if letter == "#" else LETTER | a | d])
    return bytes(out + bytes([len(squares)]) + bytes(y * w + x + 1 for x, y in squares))


def fmg(texts):
    """An FMG with {string id: text}."""
    groups, ids = [], sorted(texts)
    for n, sid in enumerate(ids):
        if groups and sid == groups[-1][2] + 1:
            groups[-1][2] = sid
        else:
            groups.append([n, sid, sid])
    table = 28 + 12 * len(groups)
    strings, offsets = bytearray(), []
    for sid in ids:
        offsets.append(table + 4 * len(ids) + len(strings))
        strings += texts[sid].encode("utf-16le") + b"\0\0"
    size = table + 4 * len(ids) + len(strings)
    pad = -size % 4
    return (struct.pack("<7I", 0x10000, size + pad, 1, len(groups), len(ids), table, 0)
            + b"".join(struct.pack("<3I", *g) for g in groups) + struct.pack(f"<{len(ids)}I", *offsets) + bytes(strings) + bytes(pad))


def build(keyword, rows, clues):
    """(.dat, {string id: text}) of one puzzle."""
    across, down = [w for _, w in runs(rows)], [w for _, w in down_runs(rows)]
    if len({len(r) for r in rows}) != 1 or max(len(across), len(down)) > 50:
        raise ValueError(f"{keyword}: not a grid")
    if sorted(w.lower() for w in across + down) != sorted(clues):
        raise ValueError(f"{keyword}: clues and words differ: {set(clues) ^ {w.lower() for w in across + down}}")
    texts = {}
    for base, words in ((0, across), (50, down)):
        for i, word in enumerate(words):
            texts[base + i], texts[base + 100 + i] = word, clues[word.lower()]
    return grid(rows, keyword_squares(keyword, rows)), texts


def edits(files, wrap):
    """{path in GameData.narc: bytes}; `wrap` breaks a clue into the lines of its box."""
    out = {}
    for number, puzzle in puzzles().items():
        path = f"Minigame/CWL_00_{number}.dat"
        dat, texts = build(*puzzle)
        if dat[0] != files[path][0]:
            raise ValueError(f"crossword {number}: the original has another size")
        out[path] = dat
        out[f"Msg/CWQ_00_{number}.fmg"] = fmg({i: wrap(t) if i >= 100 else t for i, t in texts.items()})
    missing = {p for p in files if re.fullmatch(r"Minigame/CWL_00_\d\d\.dat", p)} - set(out)
    if missing:
        raise ValueError(f"no English for {sorted(missing)}")
    return out


if __name__ == "__main__":
    done = {n: build(*p) for n, p in puzzles().items()}
    print(f"{len(done)} crosswords, {sum(len(t) // 2 for _, t in done.values())} words")
    sys.exit(0)
