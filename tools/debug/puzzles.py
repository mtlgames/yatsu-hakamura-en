"""puzzles.py [letters|solve|wrong|clues|NN ..] [--rom BUILT] [--out DIR] [--jobs N]: the crosswords, played with the pen.

letters  A to Z written with real strokes, one square each, on two boards: the shots show what the game read
solve    puzzle 00 filled in and checked; wrong: the same with one wrong letter
clues    every word of every puzzle touched, so that each clue is shown (NN: one puzzle)
Writes work/qa/cover/cw_<run>/ (frames, log.txt with the drawn text) and sheets in work/qa/tour/cw_<run>/.
"""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import crossword  # noqa: E402

# strokes on a 10 x 10 square, y down, as people write capitals
STROKES = {
    "A": "5,0 1,10|5,0 9,10|3,6 7,6", "B": "2,0 2,10|2,0 7,1 7,4 2,5|2,5 8,6 8,9 2,10", "C": "8,1 5,0 2,2 1,5 2,8 5,10 8,9",
    "D": "2,0 2,10|2,0 6,1 8,5 6,9 2,10", "E": "2,0 2,10|2,0 8,0|2,5 7,5|2,10 8,10", "F": "2,0 2,10|2,0 8,0|2,5 7,5",
    "G": "8,2 5,0 2,3 2,7 5,10 8,8 8,6|5,6 8,6", "H": "2,0 2,10|8,0 8,10|2,5 8,5", "I": "5,0 5,10", "J": "6,0 6,8 4,10 2,8",
    "K": "2,0 2,10|8,0 2,6|4,4 8,10", "L": "2,0 2,10 8,10", "M": "1,10 1,0 5,7 9,0 9,10", "N": "2,10 2,0 8,10 8,0",
    "O": "5,0 2,2 1,5 2,8 5,10 8,8 9,5 8,2 5,0", "P": "2,0 2,10|2,0 7,1 7,4 2,5",
    "Q": "5,0 2,2 1,5 2,8 5,10 8,8 9,5 8,2 5,0|6,7 9,10", "R": "2,0 2,10|2,0 7,1 7,4 2,5|3,5 8,10",
    "S": "8,1 5,0 2,2 4,5 7,6 8,8 5,10 2,9", "T": "1,0 9,0|5,0 5,10", "U": "2,0 2,7 5,10 8,7 8,0", "V": "1,0 5,10 9,0",
    "W": "0,0 3,10 5,3 7,10 10,0", "X": "1,0 9,10|9,0 1,10", "Y": "1,0 5,5|9,0 5,5 5,10", "Z": "1,0 9,0 1,10 9,10",
}
STROKES |= {  # more ways to write C (1 to 7) and G (8 to 0)
    "1": "8,1 5,0 2,2 1,5 2,8 5,10 8,9", "2": "8,2 7,1 5,0 3,1 1,3 1,7 3,9 5,10 7,9 8,8", "3": "9,0 4,0 1,3 1,7 4,10 9,10",
    "4": "7,1 4,1 2,3 2,7 4,9 7,9", "5": "9,3 7,1 5,0 3,1 1,4 1,6 3,9 5,10 7,9 9,7", "6": "8,0 2,5 8,10",
    "7": "8,1 6,0 3,1 1,4 1,7 3,9 6,10 9,9", "8": "8,1 5,0 2,2 1,5 2,8 5,10 8,9 8,6 5,6", "9": "8,2 5,0 1,3 1,7 5,10 9,8 9,6|6,6 9,6",
    "0": "8,1 5,0 2,2 1,5 2,8 5,10 8,8|5,6 8,6 8,10",
}
PAD_X, PAD_Y, PAD = 195, 82, 48  # the writing square on the bottom screen
SCENES = {9: ("game_01", 18, 11, 16), 7: ("game_03", 22, 11, 17), 5: ("game_02", 34, 4, 11)}  # by board size: scene,
# pixels per square, the board's corner
START, READ = 760, 100  # frames until the board stands still; from the last stroke to the letter in its square


class Route:
    def __init__(self):
        self.steps, self.at, self.shots = [], 0, []

    def step(self, frames, spec):
        self.steps.append(f"{frames} {spec}\n")
        self.at += frames

    def tap(self, x, y, wait=30):
        self.step(6, f"t{x},{y}")
        self.step(wait, "-")

    def shoot(self):
        self.shots.append(self.at - 2)

    def write(self, letter):
        for stroke in STROKES[letter].split("|"):
            points = [[round(o + PAD * int(v) / 10) for o, v in zip((PAD_X, PAD_Y), p.split(","))] for p in stroke.split()]
            for (x, y), (x2, y2) in zip(points, points[1:]):
                for k in range(6):
                    self.step(1, f"t{x + (x2 - x) * k // 6},{y + (y2 - y) * k // 6}")
            self.step(2, f"t{x2},{y2}")
            self.step(8, "-")
        self.step(READ, "-")


def square(size, x, y):
    _, px, left, top = SCENES[size]
    return left + px * x + px // 2, top + px * y + px // 2


def plan(run):
    """(puzzle number, board size, Route) of one run."""
    puzzles, r = crossword.puzzles(), Route()
    number = run if run in puzzles else "00"
    rows = puzzles[number][1]
    size = max(len(rows), len(rows[0]))
    r.step(START, "-")
    r.shoot()
    if run.startswith("letters"):
        cells = [(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c != "#"]
        for (x, y), letter in zip(cells, {"letters1": "ABCDEFGHIJKLM", "letters2": "NOPQRSTUVWXYZ",
                                       "letters3": "1234567890"}[run]):
            r.tap(*square(size, x, y))
            r.write(letter)
            r.shoot()
    elif run in ("solve", "wrong"):
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c != "#":
                    r.tap(*square(size, x, y))
                    r.write("X" if run == "wrong" and (x, y) == (0, 0) else c)
        r.shoot()
        r.tap(220, 14, 200)  # Check Answers
        r.shoot()
        for _ in range(8):
            r.tap(128, 96, 150)
            r.shoot()
    else:  # touch a square of every word; a square shows both words that cross it
        left = {("across", cells[0], tuple(cells)) for cells, _ in crossword.runs(rows)}
        left |= {("down", cells[0], tuple(cells)) for cells, _ in crossword.down_runs(rows)}
        while left:
            cells = {c for word in left for c in word[2]}
            best = max(sorted(cells), key=lambda c: sum(c in word[2] for word in left))
            left = {word for word in left if best not in word[2]}
            r.tap(*square(size, *best), 40)
            r.shoot()
    r.step(4, "-")
    return int(number), size, r


def play(run, a):
    number, size, route = plan(run)
    out, sheets = a.out / "cover" / f"cw_{run}", a.out / "tour" / f"cw_{run}"
    for d in (out, sheets):
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.png"):
            old.unlink()
    (out / "route.txt").write_text("".join(route.steps), encoding="utf-8")
    skill = [sys.executable, "-X", "utf8", str(TOOLS / "skill.py")]
    debug = TOOLS / "debug"
    with (out / "run.log").open("w", encoding="utf-8") as log:
        rc = subprocess.call(skill + ["emu.py", str(a.rom), "--out", str(out), "--script", str(debug / "warp.lua"),
                                      "--script", str(debug / "crossword.lua"), "--script", str(debug / "drawlog.lua"),
                                      "--debugger", "--var", f"SCENE='{SCENES[size][0]}+'", "--var", f"PUZZLE={number}",
                                      "--route", str(out / "route.txt"), "--frames", str(route.at),
                                      "--shots", ",".join(map(str, route.shots))], stdout=log, stderr=log)
        if f"CWQ_00_{number:02d}.fmg" not in (out / "log.txt").read_text(encoding="utf-8", errors="replace"):
            log.write(f"puzzle {number} did not open\n")
            rc = 1
        rc = rc or subprocess.call(skill + ["sheet.py", str(out), "--cols", "4", "--div", "1", "--max", "8",
                                            "--out", str(sheets / "0.png")], stdout=log, stderr=log)
    print(f"{run}: {'ok' if not rc else f'FAILED ({rc}), see {out}/run.log'}", flush=True)
    return rc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="*", default=["letters", "solve", "wrong", "clues"])
    ap.add_argument("--rom", type=Path, default=ROOT / "build" / "yatsu-hakamura_en.nds")
    ap.add_argument("--out", type=Path, default=ROOT / "work" / "qa")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    groups = {"letters": ["letters1", "letters2", "letters3"], "clues": list(crossword.puzzles())}
    runs = [r for name in a.runs for r in groups.get(name, [name])]
    with ThreadPoolExecutor(a.jobs) as pool:
        return max(pool.map(lambda r: play(r, a), runs))


if __name__ == "__main__":
    sys.exit(main())
