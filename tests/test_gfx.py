"""The picture tools: map order, texture files, movie container, survey names."""
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import formats
import gfx
import gfx_sheet
import movie
import survey


@pytest.fixture(scope="module")
def files():
    return formats.gamedata(ROOT / "rom" / "Yatsu Hakamura.nds")


def test_map_order_cuts_the_blocks_at_the_edges():
    order = gfx_sheet.map_order(528, 784)  # a newspaper page: 66 x 98 tiles
    assert len(order) == len(set(order)) == 66 * 98
    assert order[1024] == (256, 0) and order[2048] == (512, 0)  # third block: 2 tiles wide
    assert order[2050] == (512, 8) and order[2112] == (0, 256)


def test_unchanged_pictures_write_nothing(files):
    for name in ("Title/OBJ_10_00.nsbmd", "News/News_1_01"):
        picture = gfx.picture_of(files, name)
        assert picture.image(0).size == ((128, 256) if "OBJ" in name else (528, 784))
        assert not picture.edits()


def test_movie_chunks_fill_the_file_up_to_the_sound_tables(files):
    data = bytes(files["Movie/opening.mods"])
    parts = movie.chunks(data)
    tables, keys, count = struct.unpack_from("<III", data, 0x24)
    first = struct.unpack_from("<I", data, keys + 4)[0]
    assert first + sum(4 + len(body) for _, body in parts) == tables
    assert struct.unpack_from("<I", data, keys + 8 * (count - 1))[0] < len(parts)


def test_survey_names():
    assert survey.names("BG_1_01, _02") == ["BG_1_01", "BG_1_02"]
    assert survey.names("Sfx_08 to Sfx_10") == ["Sfx_08", "Sfx_09", "Sfx_10"]
