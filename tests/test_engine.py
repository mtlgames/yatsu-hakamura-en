"""Fonts, line breaks, newspaper boxes and the ARM9 patches."""
import faulthandler
import json
import struct
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
import build  # noqa: E402
import engine  # noqa: E402
import fit  # noqa: E402
import formats  # noqa: E402
import latin  # noqa: E402
import ndspy.rom  # noqa: E402
import newspaper  # noqa: E402
import nftr  # noqa: E402
import widths  # noqa: E402
from build import ROM  # noqa: E402


@pytest.fixture(scope="module")
def fonts():
    return {k: bytes(v) for k, v in formats.gamedata(ROM).items() if k.endswith(".NFTR")}


def test_fonts_roundtrip(fonts):
    assert len(fonts) == 10
    for name, data in fonts.items():
        assert nftr.Font(data).save() == data, name


def test_proportional_ascii(fonts):
    font = nftr.Font(fonts["Font/FontBase.NFTR"])
    font.proportional()
    font = nftr.Font(font.save())
    for code in range(0x21, 0x7F):
        glyph = font.cmap[code]
        ink = max(x + 1 for row in font.pixels(glyph) for x, v in enumerate(row) if v)
        assert font.widths[glyph] == (0, ink, ink + 1), chr(code)


def test_wrap():
    widths = dict.fromkeys("abcdef .", 6)
    assert fit.wrap("aaa bbb ccc", 42, widths) == "aaa bbb\\nccc"
    assert fit.wrap("a [x9]bb[/x] c\\nd", 36, widths) == "a [x9]bb[/x] c\\nd"
    assert fit.wrap("  a  ", 42, widths) == "  a  "
    assert fit.wrap("aa bb cc dd ee f", 90, widths) == "aa bb cc\\ndd ee f"  # even lines, no lone last word
    assert fit.wrap("abcdef " * 9 + "a", 90, widths) == "\\n".join(["abcdef abcdef"] * 4 + ["abcdef a"])
    with pytest.raises(KeyError):
        fit.wrap("aé b", 42, widths)


def test_width_gate():
    advances = {"F": dict.fromkeys("abc ", 10)}
    assert widths.problem("aaa bbb", "dialog", "F", 30, 2, advances) is None
    for text, box, lines in (("aaaa", "dialog", 2), ("aaa bbb", "dialog", 1), ("aé", "dialog", 2),
                             ("a" * 20, "speaker", 99), ("a b", "quote_speaker", 2)):
        assert widths.problem(text, box, "F", 30, lines, advances), text


def test_every_font_has_latin():
    files = formats.gamedata(ROM)
    for name, font in latin.fonts(files).items():
        old, new = nftr.Font(files[name]), nftr.Font(font.save())
        added = set(map(ord, latin.CAPITALS if "~" in name else latin.CHARS))
        was, now = old.cmap, new.cmap
        assert added <= set(now), name
        assert all(old.glyphs[was[c]] == new.glyphs[now[c]] for c in set(was) - added), name


def test_newspaper_boxes():
    edits = newspaper.edits(formats.gamedata(ROM))
    used = {(p.name[5:7], int(e["id"].split(":")[1])) for p in (build.SCRIPT / "Msg/News").glob("*.json")
            for e in json.loads(p.read_text(encoding="utf-8"))["entries"] if e["box"] == "news"}
    assert used == set(newspaper.layout())
    for (paper, sid), (x, y, w, h, _, _) in newspaper.layout().items():
        assert 0 <= x and x + 8 * w <= 512 and 0 <= y and y + 8 * h <= 776, (paper, sid)
        psi = edits[f"SceneInfo/news_{paper}.narc/news_{paper}.psi"]
        psc = edits[f"SceneInfo/news_{paper}.narc/news_{paper}.psc"]
        at = newspaper.rows(psi)[sid]
        box = newspaper.rows(psc)[psi[at + 1]]
        assert struct.unpack_from("<hh", psi, at + 4) == (x, y) and tuple(psc[box + 2:box + 4]) == (w, h)
        assert psc[box + 8] == 0, "still vertical"


def test_number_hook():
    uc = pytest.importorskip("unicorn")
    from unicorn import arm_const as reg
    faulthandler.disable()  # unicorn handles its own access violations on Windows; pytest would print each one
    code, labels = engine.assemble()
    cpu = uc.Uc(uc.UC_ARCH_ARM, uc.UC_MODE_ARM)
    cpu.mem_map(engine.HOOKS & ~0xFFF, 0x2000)
    cpu.mem_write(engine.HOOKS, code)
    out = engine.HOOKS_END
    for n in (0, 7, 10, 99, 100, 105, 135, 999):
        cpu.reg_write(reg.UC_ARM_REG_R0, out)
        cpu.reg_write(reg.UC_ARM_REG_R1, n)
        cpu.reg_write(reg.UC_ARM_REG_LR, out + 0x100)
        cpu.emu_start(labels["number"], out + 0x100)
        assert bytes(cpu.mem_read(out, 8)).split(b"\0")[0] == str(n).encode()


def test_patch_touches_only_its_sites():
    arm9 = ndspy.rom.NintendoDSRom.fromFile(ROM).arm9
    text = {"207fb70": "Chapter %s", "207fb74": "By: "}
    new = engine.patch(arm9, text)
    changed = {engine.BASE + i & ~3 for i, (a, b) in enumerate(zip(arm9, new)) if a != b}
    hooks = set(range(engine.HOOKS, engine.HOOKS_END, 4))
    assert len(new) == len(arm9) and changed <= hooks | set(engine.SITES) | {int(k, 16) for k in text}
    got = {key: s for key, s, _, _ in formats.code_strings(new)}
    assert {k: got[k] for k in text} == text
    with pytest.raises(ValueError):
        engine.patch(arm9, {"207fb70": "Chapter"})
