"""The English build writes nothing outside what it means to (phase 7's romdiff): only GameData.narc and the ARM9
ranges of engine.py change, and inside GameData.narc only the files the build edits."""
import struct
import sys
from pathlib import Path

import ndspy.lz10
import ndspy.rom
import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import build  # noqa: E402
import engine  # noqa: E402
import formats  # noqa: E402
import pack  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="needs the dump in rom/")


def stray(old, new, edits, path=""):
    """Paths that differ between two NARCs although the build never asked to edit them."""
    a, b = pack.narc_parts(old)[0], pack.narc_parts(new)[0]
    assert len(a) == len(b) and pack.narc_parts(old)[1] == pack.narc_parts(new)[1], path or "GameData.narc"
    for name, x, y in zip(pack.names(old, len(a)), a, b):
        key = path + name
        if x == y or key in edits:
            continue
        if not any(k.startswith(key + "/") for k in edits):
            yield key
            continue
        if x[:4] != b"NARC":
            x, y = bytes(ndspy.lz10.decompress(x)), bytes(ndspy.lz10.decompress(y))
        yield from stray(x, y, edits, key + "/")


def test_english_build_writes_only_what_it_edits(monkeypatch):
    real, seen = build.build, {}

    def spy(edits=None, arm9=None):
        seen.update(edits)
        return real(edits, arm9)

    monkeypatch.setattr(build, "build", spy)
    data = build.english()
    orig = build.ROM.read_bytes()
    assert len(data) == len(orig)
    a, b = ndspy.rom.NintendoDSRom(orig), ndspy.rom.NintendoDSRom(data)
    gamedata = a.filenames.idOf("GameData.narc")
    assert [i for i, (x, y) in enumerate(zip(a.files, b.files)) if x != y] == [gamedata]
    assert len(a.files) == len(b.files)
    for part in ("arm7", "arm9OverlayTable", "arm7OverlayTable", "iconBanner"):
        assert getattr(a, part) == getattr(b, part), part
    assert list(stray(bytes(a.files[gamedata]), bytes(b.files[gamedata]), seen)) == []

    allowed = set(range(engine.HOOKS, engine.HOOKS_END))
    for at in [*engine.SITES, *formats.CODE_STRINGS]:
        allowed.update(range(at, at + 4))
    assert len(a.arm9) == len(b.arm9)
    changed = [engine.BASE + i for i, (x, y) in enumerate(zip(a.arm9, b.arm9)) if x != y]
    assert [hex(at) for at in changed if at not in allowed][:8] == []
