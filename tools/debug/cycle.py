"""cycle.py [hmes01 .. | soukan_01 ..] [--limit N] [--rom BUILT] [--out DIR] [--jobs N]: hints and chart notes, every one.

Opens the box the game shows a hint (rubbing Kindaichi's head) or a chart note (touching a line) in, again and again;
cycle.lua hands it the next string of the file each time. Default: every hint file and the chart.
Writes work/qa/cover/<file>_<part>/ (cNNNN.png by string id, log.txt) and sheets in work/qa/tour/<file>_<part>/.
Exit 1 when a string was not shown.
"""
import argparse
import json
import random
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
PART = 25  # strings a run


def hints(n):
    """Skip the first line, open the menu; then choose Deduce, rub his head and leave with the lower right button."""
    rng = random.Random(1)
    out = ["600 -", "8 t224,180", "142 -", "8 t240,175", "150 -"]
    for _ in range(n):
        out += ["8 t20,180", "110 -"] + [f"1 t{44 + k % 2 * 46},{60 + rng.randrange(16)}" for k in range(60)]
        out += ["110 -", "8 t240,175", "90 -"]
    return out


def notes(n):
    """Slide the frame to a person, swap the screens, then touch that person: note, closed, note.."""
    slide = [f"1 t{230 - 3 * k},{20 + k}" for k in range(40)]
    return ["750 -"] + slide + ["60 -", "8 t30,180", "150 -"] + ["8 t60,96", "110 -"] * (3 * n)


def play(job, a):
    name, part, ids = job
    out = a.out / "cover" / f"{name}_{part}"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    hint = name != "soukan_01"
    route = (hints if hint else notes)(len(ids) + 3)
    (out / "route.txt").write_text("\n".join(route) + "\n", encoding="utf-8")
    skill = [sys.executable, "-X", "utf8", str(TOOLS / "skill.py")]
    scripts = [x for f in ("warp", "cycle", "drawlog") for x in ("--script", str(TOOLS / "debug" / f"{f}.lua"))]
    with (out / "run.log").open("w", encoding="utf-8") as log:
        rc = subprocess.call(skill + ["emu.py", str(a.rom), "--out", str(out), *scripts, "--debugger",
                                      "--var", "SCENE='s01_03_10+'" if hint else "SCENE='soukan_01+'",
                                      *(["--var", f"HMES={int(name[4:])}"] if name.startswith("hmes") else []),
                                      # help 5000 to 5002: his thought when the chapter has no hint (never found)
                                      *(["--script", str(TOOLS / "debug" / "swap.lua"), "--var", "SWAP='2059df0:e3a02000'"]
                                        if name == "help" else []), "--var", f"FILE='{name}'",
                                      "--var", f"ITEMS='{','.join(map(str, ids))}'", "--route", str(out / "route.txt"),
                                      "--shot-every", "600"], stdout=log, stderr=log)
    text = (out / "log.txt").read_text(encoding="utf-8", errors="replace") if (out / "log.txt").exists() else ""
    missing = set(ids) - {int(i) for i in re.findall(r"^CYCLE (\d+)", text, re.M)}
    if not rc:
        sheet = a.out / "tour" / f"{name}_{part}" / "0.png"
        shutil.rmtree(sheet.parent, ignore_errors=True)
        sheet.parent.mkdir(parents=True)
        with (out / "run.log").open("a", encoding="utf-8") as log:
            rc = subprocess.call(skill + ["sheet.py", *map(str, sorted(out.glob("c*.png"))), "--cols", "4", "--max",
                                          "20", "--crop", "0,192,256,192", "--out", str(sheet)], stdout=log, stderr=log)
    print(f"{name}_{part}: {'ok' if not (rc or missing) else f'FAILED ({rc}), not shown: {sorted(missing)}'}", flush=True)
    return bool(rc or missing)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", default=[f"hmes{n:02d}" for n in range(1, 10)] + ["soukan_01", "help"])
    ap.add_argument("--limit", type=int, help="only the first N strings of each file")
    ap.add_argument("--rom", type=Path, default=ROOT / "build" / "yatsu-hakamura_en.nds")
    ap.add_argument("--out", type=Path, default=ROOT / "work" / "qa")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    jobs = []
    for name in a.files:
        doc = json.loads((ROOT / "script" / "Msg" / f"{name}.json").read_text(encoding="utf-8"))
        ids = [int(e["id"].split(":")[1]) for e in doc["entries"] if e["box"] in ("hmes", "soukan", "thought")][:a.limit]
        jobs += [(name, k // PART, ids[k:k + PART]) for k in range(0, len(ids), PART)]
    with ThreadPoolExecutor(a.jobs) as pool:
        return max(pool.map(lambda j: play(j, a), jobs))


if __name__ == "__main__":
    sys.exit(main())
