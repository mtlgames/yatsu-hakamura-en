"""tour.py SCENE.. [--rom BUILT] [--out DIR] [--taps N] [--jobs N]: warp to each scene from a cold boot and tap through it.

One shot just before each tap, in DIR/<scene>/, and one sheet per scene (DIR/<scene>.png). SCENE as in warp.lua; a `+`
after it unlocks everything, and SCENE@X,Y@X,Y.. gives the points to tap (the last one repeats; default 128,96);
X,Y>X,Y slides, X,Y>>X,Y flicks (a key phrase thrown to the top screen).
emu.py queues for the machine's shared emulator slots, so --jobs above 4 only adds waiting.
"""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
SETTLE, STEP, HOLD, SLIDE = 750, 150, 8, 40


def touch(point):
    """One route step per frame for "X,Y" (a tap) or "X,Y>X,Y>.." (a slide through those points)."""
    ends = [tuple(map(int, p.split(","))) for p in point.replace(">>", ">").split(">")]
    n = HOLD if ">>" in point or len(ends) == 1 else SLIDE
    if len(ends) == 1:
        ends *= 2
    grab = [f"1 t{ends[0][0]},{ends[0][1]}\n"] * 20 if ">>" in point else []  # the game takes a phrase only after a hold
    return grab + [f"1 t{x +(x2 - x) * k // n},{y + (y2 - y) * k // n}\n"
            for (x, y), (x2, y2) in zip(ends, ends[1:]) for k in range(1, n + 1)]


def tour(spec, a):
    scene, *points = spec.split("@")
    out = a.out / scene
    out.mkdir(parents=True, exist_ok=True)
    route = out / "route.txt"
    points += [points[-1] if points else "128,96"] * a.taps
    skip = "t224,180" if scene.startswith("s0") or scene.startswith("s9") else "-"  # on a menu that corner is "back"
    steps, shots = [f"600 -\n{HOLD} {skip}\n{SETTLE - 600 - HOLD} -\n"], [SETTLE - 2]
    for p in points[:a.taps]:
        steps += [*touch(p), f"{STEP} -\n"]
        shots.append(shots[-1] + len(touch(p)) + STEP)
    route.write_text("".join(steps), encoding="utf-8")
    run = [sys.executable, "-X", "utf8", str(TOOLS / "skill.py")]
    log = (out / "run.log").open("w", encoding="utf-8")
    rc = subprocess.call(run + ["emu.py", str(a.rom), "--out", str(out), "--script", str(TOOLS / "debug" / "warp.lua"),
                                "--var", f"SCENE='{scene}'", "--route", str(route), "--frames", str(shots[-1] + 2),
                                "--shots", ",".join(map(str, shots))], stdout=log, stderr=log)
    if not rc and "SCENE_OK" not in (out / "log.txt").read_text(encoding="utf-8", errors="replace"):
        rc = 1
    if not rc:
        rc = subprocess.call(run + ["sheet.py", str(out), "--changed", "0.002", "--cols", "7", "--max", "21", "--div", "1",
                                    "--out", str(a.out / f"{scene}.png")], stdout=log, stderr=log)
    print(f"{scene}: {'ok' if not rc else f'FAILED ({rc}), see {out}/run.log'}", flush=True)
    return rc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes", nargs="+")
    ap.add_argument("--rom", type=Path, default=ROOT / "build" / "yatsu-hakamura_en.nds")
    ap.add_argument("--out", type=Path, default=ROOT / "work" / "qa" / "tour")
    ap.add_argument("--taps", type=int, default=20)
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    with ThreadPoolExecutor(a.jobs) as pool:
        return max(pool.map(lambda s: tour(s, a), a.scenes))


if __name__ == "__main__":
    sys.exit(main())
