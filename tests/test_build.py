import sys
from pathlib import Path

import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import build  # noqa: E402
import ndsrom  # noqa: E402

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="needs the dump in rom/")


def test_identity_rebuild():
    orig = build.ROM.read_bytes()
    assert ndsrom.save(build.ndspy.rom.NintendoDSRom(orig), orig) == orig
