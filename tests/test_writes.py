"""The English ROM, checked against the clean dump (phase 7): every changed byte is a planned write (romdiff), every
file in GameData.narc is the dump's or an intended edit, and every live string reads back as the script's English."""
import re
import struct
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.rom
import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import build  # noqa: E402
import crossword  # noqa: E402
import engine  # noqa: E402
import formats  # noqa: E402
import latin  # noqa: E402
import movie  # noqa: E402
import ndsrom  # noqa: E402
import pack  # noqa: E402
import romdiff  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="needs the dump in rom/")

U32, PAIR = struct.Struct("<I"), struct.Struct("<II")
JAPANESE = re.compile("[぀-ヿ一-鿿。、「」『』！？…]")  # what an English string must not show
KANA_KANJI = re.compile("[぀-ヿ一-鿿]{2,}")


def plan_writes(orig, edits, code):
    """[(ROM offset, old bytes, new bytes, name)] from the dump and the planned edits alone: what ndsrom.save must do."""
    rom = ndspy.rom.NintendoDSRom(orig)
    gid = rom.filenames.idOf("GameData.narc")
    fat, size = PAIR.unpack_from(orig, 0x48)
    files = [PAIR.unpack_from(orig, fat + 8 * i) for i in range(size // 8)]
    start = files[gid][0]
    after = [i for i, (a, _) in enumerate(files) if a > start]
    assert len(after) == 1, "one file follows GameData.narc and moves with it"
    narc = pack.repack(bytes(rom.files[gid]), dict(edits))
    moved = start + len(narc) + (-(start + len(narc)) % 0x200)
    end = moved + len(rom.files[after[0]])
    writes = []

    def write(at, new, name):
        writes.append((at, orig[at:at + len(new)], new, name))

    write(fat + 8 * gid, PAIR.pack(start, start + len(narc)), "FAT GameData")
    write(fat + 8 * after[0], PAIR.pack(moved, end), "FAT moved file")
    write(0x80, U32.pack(end), "header used size")
    head = orig[:0x80] + U32.pack(end) + orig[0x84:0xBE]
    write(0xBE, ndsrom.crc_fill(head, orig[0xC0:0x15E], struct.unpack_from("<H", orig, 0x15E)[0]), "header CRC filler")
    body = narc + b"\xff" * (moved - start - len(narc)) + bytes(rom.files[after[0]])
    write(start, body + b"\xff" * (max(end, U32.unpack_from(orig, 0x80)[0]) - end), "GameData and the file after it")
    icon = U32.unpack_from(orig, 0x68)[0]
    write(icon, build.banner(orig[icon:icon + 0x840]), "DS menu title")
    arm9 = U32.unpack_from(orig, 0x20)[0]
    writes +=[(arm9 + at, old, new, name) for at, old, new, name in engine.writes(rom.arm9, code)]
    return writes


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    edits, code = build.plan()
    data = build.build(dict(edits), lambda arm9: engine.patch(arm9, code))
    path = tmp_path_factory.mktemp("rom") / "en.nds"
    path.write_bytes(data)
    orig = build.ROM.read_bytes()
    return {"edits": edits, "data": data, "orig": orig, "writes": plan_writes(orig, edits, code),
            "old": formats.gamedata(build.ROM), "new": formats.gamedata(path)}


def errors(built, data):
    return romdiff.check(built["orig"], data, [], built["writes"])[0]


def test_every_changed_byte_is_a_planned_write(built):
    assert len(built["data"]) == len(built["orig"])
    assert errors(built, built["data"]) == []


@pytest.mark.parametrize("where", ["title", "speaker", "hook space"])
def test_stray_byte_is_caught(built, where):
    data = bytearray(built["data"])
    if where == "speaker":
        leaf = built["new"]["Scenario/s02/s02_02_00.mtb"]
        at = data.find(leaf)
        assert at >= 0
        at += formats.u32(leaf, 20) + 16 * 208
    else:
        at = {"title": 0, "hook space": U32.unpack_from(data, 0x20)[0] + engine.HOOKS_END - engine.BASE - 1}[where]
    data[at] ^= 1
    assert errors(built, bytes(data))


def unintended(old, new, edits, path=""):
    """Files of a NARC that are neither the dump's nor the planned edit."""
    (a, names_a), (b, names_b) = pack.narc_parts(old), pack.narc_parts(new)
    assert len(a) == len(b) and names_a == names_b, path or "GameData.narc"
    for name, x, y in zip(pack.names(old, len(a)), a, b):
        key = path + name
        if key in edits:
            if y != edits[key]:
                yield key
        elif any(k.startswith(key + "/") for k in edits):
            if x[:4] != b"NARC":
                x, y = bytes(ndspy.lz10.decompress(x)), bytes(ndspy.lz10.decompress(y))
            yield from unintended(x, y, edits, key + "/")
        elif x != y:
            yield key


def test_every_file_is_the_dumps_or_an_intended_edit(built):
    def narc(data):
        rom = ndspy.rom.NintendoDSRom(data)
        return bytes(rom.files[rom.filenames.idOf("GameData.narc")])

    assert list(unintended(narc(built["orig"]), narc(built["data"]), built["edits"])) == []


@pytest.mark.parametrize("name", ["opening", "ending"])
def test_films_keep_their_sound(built, tmp_path, name):
    """Issue #1: v1.0 had zeros between picture and sound (static), and no word before the sound of a new key frame."""
    old, new, bad = (tmp_path / f"{n}.mods" for n in ("old", "new", "bad"))
    old.write_bytes(built["old"][f"Movie/{name}.mods"])
    new.write_bytes(built["new"][f"Movie/{name}.mods"])
    movie.same_sound(old, new)
    data = bytearray(new.read_bytes())  # as v1.0: the first chunk's sound two bytes late, its size as before
    blocks, body = movie.chunks(data)[0]
    at = struct.unpack_from("<I", data, struct.unpack_from("<I", data, 0x28)[0] + 4)[0] + 4
    end = movie.video_sizes(new)[0]
    data[at:at + len(body)] = body[:end] + b"\0\0" + body[end:-2]
    bad.write_bytes(data)
    with pytest.raises(ValueError, match="wrong sound in 1 of .* the first is 0"):
        movie.same_sound(old, bad)


def crossword_files():
    """Clue files crossword.py writes anew (other string counts): held to expected_clues instead."""
    return {f"Msg/CWQ_00_{n}.fmg" for n in crossword.puzzles()}


def expected_clues(fonts):
    """{file: {string id: text}} read off each English grid here, not taken from crossword.py's own output."""
    wrap = build.clue_wrap(*build.boxes()["clue"], fonts)
    out = {}
    for number, (_, rows, clues) in crossword.puzzles().items():
        across = [word for row in rows for word in re.findall("[^#]{2,}", row)]
        columns = ["".join(column) for column in zip(*rows)]
        down = sorted((m.start(), x, m[0]) for x, column in enumerate(columns) for m in re.finditer("[^#]{2,}", column))
        texts = out[f"Msg/CWQ_00_{number}.fmg"] = {}
        for base, words in (0, across), (50, [word for _, _, word in down]):
            for i, word in enumerate(words):
                texts[base + i], texts[base + 100 + i] = word, wrap(clues[word.lower()])
    return out


def damaged(name, old, new):
    """Pointer positions whose data, up to the next target, is not the dump's. Of a text, only what follows it."""
    slots = formats.layout(name, old)[0]
    moved = formats.layout(name, new)[0]
    text_at = {off for _, off, _, _ in formats.layout(name, old)[1]}
    cuts = sorted(set(slots.values()))
    at = {}
    bad = [pos for pos, target in slots.items() if at.setdefault(target, moved[pos]) != moved[pos]]
    if bad or cuts and at[cuts[0]] != cuts[0]:
        return bad or list(slots)
    ends = [at[c] for c in cuts[1:]] + [len(new)]
    for a, b, end in zip(cuts, cuts[1:] + [len(old)], ends):
        x, y = a, at[a]
        if a in text_at:
            x, y = formats.zstr(old, a)[1], formats.zstr(new, y)[1]
        if old[x:b] != new[y:end]:
            bad += [pos for pos, target in slots.items() if target == a]
    return bad


def test_text_records_keep_everything_but_text_pointers(built):
    speakers = {name: {formats.u32(built["old"][name], 20) + 16 * k: s for k in records}
                for name, records, s in build.SPEAKERS}  # D23
    for name, old in built["old"].items():
        if not name.endswith(formats.TEXT) or name in crossword_files():
            continue
        new = built["new"][name]
        slots, texts = formats.layout(name, old)
        moved = formats.layout(name, new)[0]
        assert moved.keys() == slots.keys(), name  # same tables, same counts
        if not slots:
            assert new == old, name
            continue
        pointers = set(range(4, 8)) | {p + i for p in slots for i in range(4)}
        changed = {i: new[i] for i in range(min(slots.values())) if old[i] != new[i] and i not in pointers}
        assert changed == speakers.get(name, {}), name
        assert damaged(name, old, new) == [], name


def test_damaged_file_name_is_caught(built):
    name = "Scenario/NameData00.nmb"
    new = bytes(built["new"][name])
    assert b"BG_0_00_0" in new
    assert damaged(name, built["old"][name], new.replace(b"BG_0_00_0", b"BG_0_09_0", 1))


def test_every_clue_and_answer_is_in_its_file(built):
    want = expected_clues(latin.fonts(built["old"]))
    assert len(want) == 29
    for name, texts in want.items():
        assert formats.fmg(built["new"][name]) == texts, name


@pytest.mark.parametrize("how", ["missing", "swapped"])
def test_wrong_clue_is_caught(built, how):
    name = "Msg/CWQ_00_00.fmg"
    texts = formats.fmg(built["new"][name])
    if how == "missing":
        del texts[100]
    else:
        texts[100], texts[101] = texts[101], texts[100]
    assert formats.fmg(crossword.fmg(texts)) != expected_clues(latin.fonts(built["old"]))[name]


def test_every_live_string_is_the_english(built):
    want = build.text_edits(built["old"], latin.fonts(built["old"]))
    code = want.pop(formats.CODE_FILE, {})
    bad = []
    for name, old in built["old"].items():
        if not name.endswith(formats.TEXT):
            continue
        new, english = built["new"][name], want.pop(name, {})
        if name == "Msg/CWQ_00_06.fmg":  # a puzzle without a grid: the game never shows it, it stays Japanese
            continue
        if name in crossword_files():  # test_every_clue_and_answer_is_in_its_file checks the text
            bad += [f"{name}:{k}: {s!r}" for k, s, _, _ in formats.strings(name, new) if JAPANESE.search(s)]
            continue
        slots, texts = formats.layout(name, old)
        moved = formats.layout(name, new)[0]
        entry = {off: (key, box) for key, off, _, box in texts}
        cuts = sorted(set(moved.values())) + [len(new)]
        read = set()
        for pos, target in slots.items():
            if target not in entry:  # other data the pointers reach (sprite paths, line bytes), up to the next target
                read.update(range(moved[pos], cuts[cuts.index(moved[pos]) + 1]))
                continue
            key, box = entry[target]
            at = moved[pos]
            got, end = formats.zstr(new, at)
            read.update(range(at, end))
            if box == "unused":  # never drawn (formats.UNUSED, formats.message_box): stays Japanese
                continue
            # answers and clues of the crosswords are checked by test_every_clue_and_answer_is_in_its_file
            expect = english.get(key, formats.show(formats.zstr(old, target)[0]))
            if at % 2 or JAPANESE.search(got) or box not in ("answer", "clue") and formats.show(got) != expect:
                bad.append(f"{name}:{key} at {at:#x}: {got!r}, not {expect!r}")
        # Japanese no pointer reaches: only aligned code units, or English bytes read as kanji
        start = min(slots.values(), default=len(new))
        for m in KANA_KANJI.finditer(new[start + start % 2:].decode("utf-16le", "replace")):
            at = start + start % 2 + 2 * m.start()
            if at not in read:
                bad.append(f"{name}: unreferenced {m[0]!r} at {at:#x}")
    assert not want, sorted(want)  # English for a file that is no text container
    for key, got, _, _ in formats.code_strings(built["new"][formats.CODE_FILE]):
        expect = code.get(key)
        if JAPANESE.search(got) or got != expect:
            bad.append(f"arm9:{key}: {got!r}, not {expect!r}")
    assert not bad, f"{len(bad)} strings:\n" + "\n".join(bad[:20])
