"""shown.py: what the QA tour (work/qa/cover/) has shown: every string, and every redrawn picture.

Turns the DRAW and FETCH lines of drawlog.lua into the TEXT lines the skill's textcover.py reads (dialogue is logged by
lines.py), runs it with docs/text_unshown.tsv, and compares the FILE lines with the files gfx/*.tsv redraws
(docs/gfx_unshown.tsv: file<TAB>why no screen shows it). centred.tsv: run, number of the shot in it from 0, box x,y,w,h,
ink colour, tolerance in px, label: measured with the skill's inkbox.py. Exit 1 while anything is missing, a label is off
its middle, or the game had to break a line that was too long for its box.
"""
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(TOOLS / "debug"))
import build  # noqa: E402
import fit  # noqa: E402
import formats  # noqa: E402
import pictures  # noqa: E402
import skill  # noqa: E402

sys.path.append(skill.SCRIPTS)
import inkbox  # noqa: E402

COVER = ROOT / "work" / "qa" / "cover"


def plain(text):
    """The words of a string, whatever its line breaks and codes."""
    return " ".join(re.sub(r"#[XW]\[\d+\]|#x", "", fit.CODE.sub("", text)).replace("\\n", " ").split())


def strings():
    """({plain text: ids} of everything but dialogue, [(pattern, id)] of the printf formats, {(file, number): id})"""
    by_text, formats, by_number = collections.defaultdict(set), [], {}
    for path in sorted(build.SCRIPT.rglob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for e in doc["entries"]:
            if e["box"] in ("unused", "dialog"):
                continue
            if doc["file"] == "arm9.bin" and "%" in e["en"]:
                formats.append((re.compile(r"\d+".join(map(re.escape, re.split(r"%\d*[sd]", e["en"])))), e["id"]))
            by_text[plain(e["en"])].add(e["id"])
            if doc["file"].endswith(".fmg"):
                by_number[doc["file"][4:-4], e["id"].split(":")[1]] = e["id"]
    return by_text, formats, by_number


def read(log, known):
    """Replace the TEXT lines a tour's log.txt got from here; returns the files it opened."""
    by_text, formats, by_number = known
    lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
    if not any(line.startswith(("DRAW ", "FETCH ")) for line in lines):
        return set()  # lines.py wrote its own
    run = log.with_name("run.log")
    if run.exists() and "exit " not in run.read_text(encoding="utf-8", errors="replace"):
        print(f"still running, left alone: {log.parent.name}")  # writing to its log now would lose lines
        return set()
    ids = set()
    for line in lines:
        kind, _, rest = line.partition(" ")
        if kind == "DRAW":
            text = plain(bytes.fromhex(rest)[: len(rest) // 4 * 2].decode("utf-16be", "replace").replace("\n", " "))
            if text.startswith("\u2014 "):  # a quote card draws its label and the speaker's name as one string
                ids |= {"arm9:207fb74"} | by_text.get(text[2:], set())
            if len(text) > 2 and text[0] == text[-1] == '"' and text[1:-1] in by_text:  # a key phrase thrown at someone
                ids |= {"arm9:2057664", "arm9:2057668"} if log.parent.name != "throw_log" else {"arm9:2052400", "arm9:2052404"}
            ids |= by_text.get(text, set()) | {i for pattern, i in formats if pattern.fullmatch(text)}
        elif kind == "FETCH":
            ids.add(by_number.get(tuple(rest.split())))
    numbers = build.string_ids(sorted(ids - {None}))
    kept = [line for line in lines if not line.startswith("TEXT ")]
    log.write_text("\n".join(kept + [f"TEXT {n:08x}" for n in numbers.values()]) + "\n", encoding="utf-8", newline="\n")
    return {re.sub(r"^(ARC:)?/|\.\w+$", "", line.split()[1]) for line in lines if line.startswith("FILE ")}


def speakers():
    """Name plates: one with every line lines.py showed. Writes work/qa/cover/speakers/log.txt."""
    files, seen = formats.gamedata(build.OUT), set()
    scripts = {Path(p).stem: p for p in files if p.endswith(".mtb")}
    for run in COVER.glob("s[0-9]*/[0-9]*/log.txt"):
        records = formats.mtb(files[scripts[run.parts[-3]]])
        seen |= {records[int(k)][0][0] for k in re.findall(r"^SHOW (\d+)", run.read_text(encoding="utf-8", errors="replace"), re.M)}
    out = COVER / "speakers" / "log.txt"
    out.parent.mkdir(exist_ok=True)
    known = {e["id"] for e in json.loads((ROOT / "script/Scenario/NameData00.json").read_text(encoding="utf-8"))["entries"]}
    numbers = build.string_ids(sorted({f"NameData00:2.{n - 1}" for n in seen if n} & known))
    out.write_text("".join(f"TEXT {n:08x}\n" for n in numbers.values()), encoding="utf-8", newline="\n")


def centred():
    """Rows of centred.tsv whose lettering is not in the middle of its box, or not there."""
    out = []
    for row in (TOOLS / "debug" / "centred.tsv").read_text(encoding="utf-8").splitlines():
        if row and row[0] != "#":
            run, shot, rect, ink, tol, what = row.split("\t")
            shots = sorted((COVER / run).glob("[fp][0-9]*.png"))
            ok = int(shot) < len(shots) and not inkbox.check(
                str(shots[int(shot)]), [tuple(map(int, rect.split(",")))], int(tol), ink=tuple(map(int, ink.split(","))))
            out += [] if ok else [f"{run} {what}"]
    return out


def main():
    off = centred()
    print(f"{len(off)} centred labels off their middle: {'; '.join(off)}")
    speakers()
    known, opened, broken = strings(), set(), []
    for log in COVER.rglob("log.txt"):
        opened |= read(log, known)
        # kana: hidden test strings the game measures while a screen loads
        if re.search(r"^BREAK [0-2]", log.read_text(encoding="utf-8", errors="replace"), re.M):
            broken.append(log.parent.name)
    print(f"{len(broken)} runs where the game broke a line itself, in mid-word: {' '.join(broken)}")
    text = subprocess.run([sys.executable, "-X", "utf8", str(TOOLS / "skill.py"), "textcover.py", str(COVER),
                           str(ROOT / "build" / "strings.tsv"), "--waive", str(ROOT / "docs" / "text_unshown.tsv")]).returncode
    waived = ROOT / "docs" / "gfx_unshown.tsv"
    rows = [r.split("\t") for r in waived.read_text(encoding="utf-8").splitlines() if r and r[0] != "#"] if waived.exists() else []
    known_unshown = {r[0] for r in rows if len(r) > 1 and r[1].strip()}
    stems = {f.rsplit("/", 1)[-1] for f in opened}
    missing = [f for f in pictures.redrawn() if f.rsplit("/", 1)[-1].split(".")[0] not in stems and f not in known_unshown]
    print(f"{len(pictures.redrawn())} redrawn pictures, {len(missing)} not opened by any run: {' '.join(missing)}")
    return bool(text or missing or broken or off)


if __name__ == "__main__":
    sys.exit(main())
