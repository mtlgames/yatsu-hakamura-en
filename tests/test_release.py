"""The v1.1 waiver of textcover and boxes (docs/decisions.md, D31) holds for that one ROM: any other build runs them."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import release  # noqa: E402


@pytest.mark.parametrize("name", ["textcover", "boxes"])
def test_waiver_holds_for_one_build(monkeypatch, name):
    monkeypatch.setattr(release.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=1))
    monkeypatch.setattr(release, "sums", lambda path: (0, "", release.WAIVED[name]))
    assert release.run(name, "") is None
    assert release.run("smoke", "") == "exit 1"  # no other step is waived
    monkeypatch.setattr(release, "sums", lambda path: (0, "", "0" * 40))
    assert release.run(name, "") == "exit 1"
