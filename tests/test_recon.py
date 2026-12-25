"""Holds the recon findings in docs/re/text.md to the dump: containers parse and their strings fill the text range."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import formats  # noqa: E402

FILES = formats.gamedata(ROOT / "rom" / "Yatsu Hakamura.nds")


def test_mtb_strings_are_contiguous_to_end_of_file():
    seen = 0
    for name, d in FILES.items():
        if not name.endswith(".mtb"):
            continue
        count = int.from_bytes(d[14:16], "little")
        table = formats.u32(d, 20)
        assert table == 0x20 + 4 * int.from_bytes(d[12:14], "little"), name
        pos = table + 16 * count
        for off in sorted({formats.u32(d, table + 16 * k + 12) for k in range(count)} - {0}):
            assert off == pos, name
            pos = formats.zstr(d, off)[1]
            seen += 1
        assert pos == len(d), name
    assert seen == 17233  # distinct strings; 22470 records point at them (records share)


def test_fmg_all_parse():
    tables = [formats.fmg(d) for name, d in FILES.items() if name.endswith(".fmg")]
    assert len(tables) == 77
    assert sum(1 for t in tables for s in t.values() if s) > 500


def test_mtb_control_codes():
    """The only codes are #X[n] ... #x (keyword) and #W[n] (wait)."""
    for name, d in FILES.items():
        if name.endswith(".mtb"):
            for _, s in formats.mtb(d):
                assert "#" not in re.sub(r"#[XW]\[\d+\]|#x", "", s or ""), name
