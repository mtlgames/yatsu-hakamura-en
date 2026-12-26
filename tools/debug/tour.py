"""tour.py [SCENE..|NAME..] [--rom BUILT] [--out DIR] [--taps N] [--jobs N]: warp to scenes from a cold boot, tap through them.

Without --out: the QA tour, the named lines of tools/debug/tour.tsv (default: all), with the text log, into
work/qa/cover/<name>/ and sheets of 8 frames in work/qa/tour/<name>/.
With --out DIR: any SCENE, frames in DIR/<scene>/ and one sheet DIR/<scene>.png; --log adds the text log.
One shot just before each tap. SCENE as in warp.lua; a `+` after it unlocks everything, and SCENE@X,Y@X,Y.. gives the
points to tap (the last one repeats; default 128,96); X,Y>X,Y slides, X,Y>>X,Y flicks (a key phrase thrown to the top
screen), and "-" only waits.
emu.py queues for the machine's shared emulator slots, so --jobs above 4 only adds waiting.
"""
import argparse
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
QA = ROOT / "work" / "qa"
SETTLE, STEP, HOLD, SLIDE = 750, 150, 8, 40


def touch(point):
    """One route step per frame for "X,Y" (a tap) or "X,Y>X,Y>.." (a slide through those points)."""
    if point == "-":
        return ["1 -\n"]
    ends = [tuple(map(int, p.split(","))) for p in point.replace(">>", ">").split(">")]
    n = HOLD if ">>" in point or len(ends) == 1 else SLIDE
    if len(ends) == 1:
        ends *= 2
    grab = [f"1 t{ends[0][0]},{ends[0][1]}\n"] * 20 if ">>" in point else []  # the game takes a phrase only after a hold
    return grab + [f"1 t{x +(x2 - x) * k // n},{y + (y2 - y) * k // n}\n"
            for (x, y), (x2, y2) in zip(ends, ends[1:]) for k in range(1, n + 1)]


def qa_list():
    """{name: (spec, taps, swap or nothing)} from tour.tsv."""
    rows = [r.split("\t") for r in (TOOLS / "debug" / "tour.tsv").read_text(encoding="utf-8").splitlines() if r and r[0] != "#"]
    return {name: (spec, int(taps), *swap) for name, taps, spec, *swap in rows}


def tour(job, a):
    name, spec, taps, *swap = job
    scene, *points = spec.split("@")
    out, sheet = (a.out / name, a.out / f"{name}.png") if a.out else (QA / "cover" / name, QA / "tour" / name / "0.png")
    if not a.out:
        shutil.rmtree(out, ignore_errors=True)
        shutil.rmtree(sheet.parent, ignore_errors=True)
        sheet.parent.mkdir(parents=True)
    out.mkdir(parents=True, exist_ok=True)
    route = out / "route.txt"
    points += [points[-1] if points else "128,96"] * taps
    skip = "t224,180" if scene.startswith("s0") or scene.startswith("s9") else "-"  # on a menu that corner is "back"
    steps, shots = [f"600 -\n{HOLD} {skip}\n{SETTLE - 600 - HOLD} -\n"], [SETTLE - 2]
    for p in points[:taps]:
        steps += [*touch(p), f"{STEP} -\n"]
        shots.append(shots[-1] + len(touch(p)) + STEP)
    route.write_text("".join(steps), encoding="utf-8")
    run = [sys.executable, "-X", "utf8", str(TOOLS / "skill.py")]
    log = (out / "run.log").open("w", encoding="utf-8")
    drawn = ["--debugger", "--script", str(TOOLS / "debug" / "drawlog.lua")] if a.log or not a.out and not scene.startswith("movie") else []  # a movie draws no text and is too slow there
    if swap:
        drawn = ["--debugger", "--script", str(TOOLS / "debug" / "swap.lua"), "--var", f"SWAP='{swap[0]}'", *drawn[1:]]
    rc = subprocess.call(run + ["emu.py", str(a.rom), "--out", str(out), "--script", str(TOOLS / "debug" / "warp.lua"),
                                *drawn, "--var", f"SCENE='{scene}'", "--route", str(route), "--frames", str(shots[-1] + 2),
                                "--shots", ",".join(map(str, shots))], stdout=log, stderr=log)
    if not rc and "SCENE_OK" not in (out / "log.txt").read_text(encoding="utf-8", errors="replace"):
        rc = 1
    if not rc:
        size = ["--cols", "7", "--max", "21"] if a.out else ["--cols", "4", "--max", "8"]
        rc = subprocess.call(run + ["sheet.py", str(out), "--changed", "0.002", *size, "--div", "1", "--out", str(sheet)],
                             stdout=log, stderr=log)
    print(f"{name}: {'ok' if not rc else f'FAILED ({rc}), see {out}/run.log'}", flush=True)
    return rc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes", nargs="*")
    ap.add_argument("--rom", type=Path, default=ROOT / "build" / "yatsu-hakamura_en.nds")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--taps", type=int, default=20)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--log", action="store_true", help="log every string drawn (drawlog.lua; about 4 times slower)")
    a = ap.parse_args()
    if a.out:
        jobs = [(s.split("@")[0], s, a.taps) for s in a.scenes]
    else:
        known = qa_list()
        jobs = [(n, *known[n]) for n in a.scenes or known]
    with ThreadPoolExecutor(a.jobs) as pool:
        return max(pool.map(lambda j: tour(j, a), jobs))


if __name__ == "__main__":
    sys.exit(main())
