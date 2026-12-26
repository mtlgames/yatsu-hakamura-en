"""lines.py [SCRIPT..] [--rom BUILT] [--out DIR] [--jobs N]: every line of the story scripts in its own balloon.

SCRIPT = s05_01_00 (default: all). Runs lines.lua, one cold boot per script (more when a script has more lines than
commands), skipping scripts whose text, engine and fonts have not changed. Writes
  work/qa/cover/<script>/<first record>/  rNNN.png per record, log.txt with the TEXT lines textcover.py reads
  work/qa/tour/<script>/NN.png            sheets of 20 top screens; a line whose words and balloon an earlier script
                                          already showed is left out
and work/qa/lines_index.tsv: sheet, tile, string id. Exit 1 when a script did not show every line.
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import build  # noqa: E402
import formats  # noqa: E402
import skill  # noqa: E402

sys.path.append(skill.SCRIPTS)
import pool  # noqa: E402

COLS, ROWS, GAP = 4, 5, 4


def lines_of(name, data):
    """[(record number, string id, what the balloon looks like)] of the strings of one script, each once."""
    records = formats.mtb(data)
    return [(int(key), f"{name}:{key}", (bytes(records[int(key)][0][:1] + records[int(key)][0][4:]), text))
            for key, text, _, box in formats.strings(f"Scenario/{name}.mtb", data) if box != "unused"]


def play(name, rom, out, wanted):
    """Run one script until every record in `wanted` was shown. 0 when it was."""
    shutil.rmtree(out, ignore_errors=True)
    first, last = 0, max(wanted)
    while first <= last:
        run = out / f"{first:03d}"
        run.mkdir(parents=True)
        cmd = [sys.executable, "-X", "utf8", str(TOOLS / "skill.py"), "emu.py", str(rom), "--out", str(run),
               "--script", str(TOOLS / "debug" / "warp.lua"), "--script", str(TOOLS / "debug" / "lines.lua"),
               "--var", f"SCENE='{name}'", "--var", f"FROM={first}", "--frames", str(3000 + 60 * len(wanted))]
        rc = pool.run_cmd(cmd, run / "run.log", 900)
        log = (run / "log.txt").read_text(encoding="utf-8", errors="replace") if (run / "log.txt").exists() else ""
        held = re.search(r"^LAST (\d+)", log, re.M)
        if rc or not held or not re.search(r"^DONE", log, re.M):
            return rc or 1
        shown = {int(k) for k in re.findall(r"^SHOW (\d+)", log, re.M)}
        ids = build.string_ids([f"{name}:{k}" for k in sorted(shown & set(wanted))])
        with (run / "log.txt").open("a", encoding="utf-8") as f:
            f.writelines(f"TEXT {n:08x}\n" for n in ids.values())
        first = int(held[1]) + 1
    done = {int(p.stem[1:]) for p in out.rglob("r*.png")}
    return int(bool(set(wanted) - done))


def sheets(name, shots, out):
    """Contact sheets of the top screens in `shots` [(id, png)]; returns index rows."""
    rows, size = [], COLS * ROWS
    out.mkdir(parents=True)
    for n in range(0, len(shots), size):
        part = shots[n:n + size]
        sheet = Image.new("RGB", (COLS * (256 + GAP), -(-len(part) // COLS) * (192 + GAP)), (90, 0, 90))
        for k, (sid, png) in enumerate(part):
            with Image.open(png) as shot:
                sheet.paste(shot.convert("RGB").crop((0, 0, 256, 192)), (k % COLS * (256 + GAP), k // COLS * (192 + GAP)))
            rows.append(f"{name}/{n // size:02d}\t{k + 1}\t{sid}\n")
        sheet.save(out / f"{n // size:02d}.png")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scripts", nargs="*")
    ap.add_argument("--rom", type=Path, default=build.OUT)
    ap.add_argument("--out", type=Path, default=ROOT / "work" / "qa")
    ap.add_argument("--jobs", type=int, default=pool.default_workers())
    a = ap.parse_args()
    files = formats.gamedata(a.rom)
    scripts = {Path(p).stem: lines_of(Path(p).stem, d) for p, d in sorted(files.items())
               if p.endswith(".mtb") and Path(p).stem not in formats.UNUSED}
    scripts = {name: lines for name, lines in scripts.items() if lines}
    look = hashlib.sha1(files[formats.CODE_FILE] + files["Font/FontBase.NFTR"]
                        + (TOOLS / "debug" / "lines.lua").read_bytes())
    runs, tour = a.out / "cover", a.out / "tour"

    def key(name):
        h = look.copy()
        h.update(files[f"Scenario/{name[:3]}/{name}.mtb"])
        return h.hexdigest()

    names = a.scripts or list(scripts)
    if none := [n for n in names if n not in scripts]:
        raise SystemExit(f"lines.py: no script with text: {' '.join(none)}")
    results = pool.run_pool(names, lambda n: play(n, a.rom, runs / n, [k for k, _, _ in scripts[n]]), workers=a.jobs,
                            key=key, marker=lambda n: runs / n / "done", cost=lambda n: len(scripts[n]))
    bad = [n for n, result in results.items() if result.startswith("FAIL")]
    tour.mkdir(parents=True, exist_ok=True)
    seen, index = set(), []
    for name, lines in scripts.items():
        shots = []
        for k, sid, look_of in lines:
            png = next((runs / name).glob(f"*/r{k:03d}.png"), None)
            if png and look_of not in seen:
                seen.add(look_of)
                shots.append((sid, png))
        shutil.rmtree(tour / name, ignore_errors=True)
        if shots:
            index += sheets(name, shots, tour / name)
    (a.out / "lines_index.tsv").write_text("".join(index), encoding="utf-8", newline="\n")
    print(json.dumps({"scripts": len(names), "failed": bad, "lines on sheets": len(index)}))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
