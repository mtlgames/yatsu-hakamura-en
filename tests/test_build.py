"""Identity build (phase 3): unpack and repack every layer with no edits gives the dump back."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import ndspy.lz10
import ndspy.rom
import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import build  # noqa: E402
import pack  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="needs the dump in rom/")


def gamedata(rom_bytes):
    rom = ndspy.rom.NintendoDSRom(rom_bytes)
    return bytes(rom.files[rom.filenames.idOf("GameData.narc")])


def files(narc):
    data = pack.narc_parts(narc)[0]
    return dict(zip(pack.names(narc, len(data)), data))


def test_build_is_identical():
    assert build.build() == build.ROM.read_bytes()


def test_every_narc_and_lz10_layer_repacks_identical():
    orig = gamedata(build.ROM.read_bytes())
    data = pack.narc_parts(orig)[0]
    jobs = zip(*[(name, d, {}, True) for name, d in zip(pack.names(orig, len(data)), data)])
    with ProcessPoolExecutor(4) as pool:  # 90 s of LZ10 on one core
        assert pack.narc_pack(orig, list(pool.map(pack.member, *jobs, chunksize=16))) == orig


def test_edit_reaches_its_file_only():
    inner = "SceneInfo/balloon.narc"
    orig = gamedata(build.ROM.read_bytes())
    old = files(orig)
    member = next(iter(files(old[inner])))
    packed = "40_BG/BG_0_00_0.blz"
    palette = "BG_0_00_0.NCLR"
    new = files(gamedata(build.build({f"{inner}/{member}": b"inner", f"{packed}/{palette}": b"packed!!"})))
    assert [n for n in old if old[n] != new[n]] == [packed, inner]
    assert files(new[inner])[member] == b"inner"
    unpacked = [files(bytes(ndspy.lz10.decompress(d[packed]))) for d in (old, new)]
    assert unpacked[1] == {**unpacked[0], palette: b"packed!!"}


def test_wrong_edit_path_fails():
    with pytest.raises(ValueError):
        build.build({"40_BG/no_such.blz/x": b""})
