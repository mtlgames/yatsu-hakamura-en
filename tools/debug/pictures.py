"""pictures.py [RUN ..] [--rom BUILT] [--out DIR] [--jobs N]: every redrawn picture the story shows, on the game's own screens.

Takes the files named in gfx/*.tsv, finds them in the script's two picture tables (NameData00.nmb, tables 3 and 6) and
shows each with the script's own command (pictures.lua). Writes work/qa/cover/pictures_N/ and work/qa/tour/pictures_N/.
Prints the redrawn files no table names: menus, newspapers and the chart show those (shown.py checks them all).
"""
import argparse
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import formats  # noqa: E402

HOST, PART = "s02_02_11", 24  # a script with room for the commands and records; pictures a run


def redrawn():
    """The files gfx/*.tsv redraws, without extension."""
    rows = [r.split("\t")[0] for p in sorted((ROOT / "gfx").glob("*.tsv")) for r in p.read_text(encoding="utf-8").splitlines()]
    return sorted({r for r in rows if r and r[0] != "#" and r != "file"})


def tables(files):
    """{picture path: command that shows it} from NameData00.nmb; an effect picture with the script's own effect, which
    also places it (the first one in the scripts; 28 when none uses the picture)."""
    out, data = {}, files["Scenario/NameData00.nmb"]
    effects = {a[6]: a[5] for name in sorted(files, reverse=True) if name.endswith(".mtb")
               for a, text in formats.mtb(files[name]) if not text and not a[4] and a[5] and a[9] & 0xF0 == 0x20}
    for table, op in ((6, "fe"), (3, "90")):
        start, end = formats.u32(data, 0x14 + 4 * table), formats.u32(data, 0x18 + 4 * table)
        for k, at in enumerate(range(start, end, 4), 1):
            off = formats.u32(data, at)
            name = data[off:data.index(b"\0", off)].decode("ascii") if off else ""
            if name:
                out.setdefault(name, f"{op} {effects.get(k, 28) if op == 'fe' else 0} {k}")
    papers = {a[2] for name in files if name.endswith(".mtb") for a, text in formats.mtb(files[name]) if a[0] == 56}
    out.update({f"Cut_1/Cut_1_30_{n:02d}": f"fd 0 {n}" for n in papers})
    return out


def backgrounds(files):
    """The numbers (from 1) of the pictures in table 3 whose file exists: the game hangs on the others."""
    data, have = files["Scenario/NameData00.nmb"], {k.lower() for k in files}
    start, end = formats.u32(data, 0x20), formats.u32(data, 0x24)
    names = [data[o:data.index(b"\0", o)].decode("ascii") if o else "" for o in struct.unpack_from(f"<{(end - start) // 4}I", data, start)]
    return [k for k, name in enumerate(names, 1) if f"{name.lower()}.blz" in have]


def play(job, a):
    n, ops, view = job
    ops = ["63 0 4", *ops]  # fade in: some openings leave the screen black
    out, sheets = a.out / "cover" / f"pictures_{n}", a.out / "tour" / f"pictures_{n}"
    for d in (out, sheets):
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.png"):
            old.unlink()
    skill = [sys.executable, "-X", "utf8", str(TOOLS / "skill.py")]
    scripts = [x for f in ("warp", "pictures", "drawlog") for x in ("--script", str(TOOLS / "debug" / f"{f}.lua"))]
    with (out / "run.log").open("w", encoding="utf-8") as log:
        rc = subprocess.call(skill + ["emu.py", str(a.rom), "--out", str(out), *scripts, "--debugger", "--var", f"SCENE='{HOST}'",
                                      "--var", f"OPS='{','.join(ops)}'", "--frames", "9000"], stdout=log, stderr=log)
        if len(list(out.glob("p*.png"))) != len(ops):
            print(f"{len(list(out.glob('p*.png')))} of {len(ops)} commands shown", file=log)
            rc = 1
        rc = rc or subprocess.call(skill + ["sheet.py", *map(str, sorted(out.glob("p*.png"))[1:]), *view,
                                            "--out", str(sheets / "0.png")], stdout=log, stderr=log)
    print(f"pictures_{n}: {'ok' if not rc else f'FAILED ({rc}), see {out}/run.log'}", flush=True)
    return rc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="*", help="only these: 0 1 .. places_0 ..")
    ap.add_argument("--rom", type=Path, default=ROOT / "build" / "yatsu-hakamura_en.nds")
    ap.add_argument("--out", type=Path, default=ROOT / "work" / "qa")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    files = formats.gamedata(a.rom)
    known = tables(files)
    ops = [known[f] for f in redrawn() if f in known]
    print("in no table:", " ".join(f for f in redrawn() if f not in known))
    jobs = [(str(k // PART), ops[k:k + PART], ["--cols", "4", "--div", "1", "--max", "8"]) for k in range(0, len(ops), PART)]
    # the tag at the top of the touch screen names the place of the picture: one look at each
    size, places = 3 * PART, backgrounds(files)
    jobs += [(f"places_{k // size}", [f"90 0 {n}" for n in places[k:k + size]],
              ["--crop", "0,192,128,24", "--zoom", "2", "--cols", "4", "--max", "72"]) for k in range(0, len(places), size)]
    with ThreadPoolExecutor(a.jobs) as pool:
        return max(pool.map(lambda j: play(j, a), [j for j in jobs if not a.runs or j[0] in a.runs]))


if __name__ == "__main__":
    sys.exit(main())
