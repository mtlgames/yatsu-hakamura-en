"""The extractor: every text container rebuilds byte-exactly, grows safely, and no Japanese is left outside script/."""
import json
import re
import sys
from pathlib import Path

import ndspy.lz10

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import extract  # noqa: E402
import formats  # noqa: E402
import pack  # noqa: E402

FILES = formats.gamedata(extract.ROM)
CONTAINERS = {n: d for n, d in FILES.items() if n.endswith(formats.TEXT)}
KANA = re.compile(rb"(?:[\x41-\xfe]\x30){3,}")  # 3+ kana or CJK punctuation in UTF-16LE


def leaves(path, data):
    """Every plain file under `data`, through nested NARC and .blz."""
    if data[:4] == b"NARC":
        files = pack.narc_parts(data)[0]
        for name, sub in zip(pack.names(data, len(files)), files):
            yield from leaves(f"{path}/{name}", sub)
    elif path.endswith(".blz"):
        yield from leaves(path, bytes(ndspy.lz10.decompress(data)))
    else:
        yield path, data


def test_roundtrip_is_byte_exact():
    for name, d in CONTAINERS.items():
        same = {key: s for key, s, _, _ in formats.strings(name, d)}
        assert formats.insert(name, d, same) == d, name


def test_longer_strings_read_back():
    for name, d in CONTAINERS.items():
        new = {key: s + r" longer\nline [x9]key[/x]" for key, s, _, _ in formats.strings(name, d)}
        out = formats.insert(name, d, new)
        assert {key: s for key, s, _, _ in formats.strings(name, out)} == new, name
        # pointers to other data (sprite paths, line bytes) still reach the same bytes
        slots, texts = formats.layout(name, d)
        text_at = {off for _, off, _, _ in texts}
        moved = formats.layout(name, out)[0]
        for pos, target in slots.items():
            if target not in text_at:
                assert out[moved[pos]:moved[pos] + 4] == d[target:target + 4], name


def test_a_note_ends_before_the_note_beside_it():
    room = formats.flow_room(CONTAINERS["ScenarioRecord/ScenarioRecord01.srb"], 232)
    assert (room["7"], room["8"], room["9"]) == (212, 96, 110)  # 8 and 9 are the two choices on one line


def test_no_japanese_outside_the_extracted_strings():
    for path, d in (leaf for n, data in FILES.items() for leaf in leaves(n, data)):
        # handwriting-recognition dictionary, never drawn (guess), and the program (its strings: formats.CODE_STRINGS)
        if path in ("Minigame/dltjdb.dat", formats.CODE_FILE):
            continue
        covered = []
        if path in CONTAINERS:
            covered = [(off, formats.zstr(d, off)[1]) for _, off, _, _ in formats.layout(path, d)[1]]
        for m in KANA.finditer(d):
            assert any(a <= m.start() and m.end() <= b for a, b in covered), f"{path} {m.start():#x}"


def test_script_matches_the_dump():
    want = extract.docs(FILES)
    have = {p.relative_to(extract.SCRIPT).as_posix(): json.loads(p.read_text(encoding="utf-8"))
            for p in extract.SCRIPT.rglob("*.json")}
    assert sorted(have) == sorted(want)
    for rel, doc in want.items():
        assert have[rel]["file"] == doc["file"]
        keep = ("id", "jp", "speaker", "box")
        assert [[e[k] for k in keep] for e in have[rel]["entries"]] == [[e[k] for k in keep] for e in doc["entries"]], rel
    ids = [e["id"] for doc in want.values() for e in doc["entries"]]
    assert len(ids) == len(set(ids))
