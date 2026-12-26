"""The string viewer's host rewrite (tools/debug/view.py). The warps are checked by scene_states.py regen."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools" / "debug")]
import formats  # noqa: E402
import view  # noqa: E402

ROM = ROOT / "rom" / "Yatsu Hakamura.nds"


def test_repoint_fills_from_the_first_shown_record():
    host = formats.gamedata(ROM)[view.HOST_PATH]
    before, after = formats.mtb(host), formats.mtb(view.repoint(host, ["one", "two\nlines"]))
    changed = [(k, a[1]) for k, (a, b) in enumerate(zip(after, before)) if a[1] != b[1]]
    assert changed == [(view.HOST_FIRST, "one"), (view.HOST_FIRST + 1, "two\nlines")]
