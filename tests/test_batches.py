"""The game-specific part of tools/batches.py: one translation per repeated line, limits, honorifics."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import batches  # noqa: E402


@pytest.fixture
def repo(tmp_path, monkeypatch):
    line = {"speaker": "周", "box": "dialog", "jp": "春代さんは[x9]離れ[/x]だ。", "en": ""}
    entries = [{**line, "id": f"a:{n}"} for n in range(3)] + [{**line, "id": "a:3", "speaker": "鉄"},
                                                              {**line, "id": "a:4", "box": "unused"}]
    path = tmp_path / "script/Scenario/s01/a.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"file": "a.mtb", "entries": entries}), encoding="utf-8")
    (tmp_path / "glossary.md").write_text("| 春代 | Haruyo | | | |\n", encoding="utf-8")
    monkeypatch.setattr(batches, "ROOT", tmp_path)
    monkeypatch.setattr(batches, "TL", tmp_path / "work/tl")
    monkeypatch.setattr(batches, "SCRIPT", tmp_path / "script")
    monkeypatch.setattr(batches, "GLOSSARY", tmp_path / "glossary.md")
    return tmp_path


@pytest.mark.parametrize("jp", ["……。", "！？", "…[w30]…。[w30]"])
def test_a_line_of_punctuation_needs_english(jp):
    assert batches.needs_english({"jp": jp, "en": "", "box": "dialog"})
    assert not batches.needs_english({"jp": jp, "en": "...", "box": "dialog"})


def english(repo):
    doc = json.loads((repo / "script/Scenario/s01/a.json").read_text(encoding="utf-8"))
    return [e["en"] for e in doc["entries"]]


def test_repeated_line_is_translated_once(repo):
    batches.split(3500)
    assert [r[0] for r in batches.read_tsv(repo / "work/tl/b001.tsv")] == ["a:0", "a:3"]
    batches.split(3500)
    assert len(batches.existing()) == 1
    (repo / "work/tl/b001.out.tsv").write_text(
        "a:0\tHaruyo-san is in the [x9]annex[/x].\na:3\tShe's in the [x9]annex[/x], Haruyo-san is.\n", encoding="utf-8")
    assert batches.main(["merge", "b001"]) == 0
    one, other = "Haruyo-san is in the [x9]annex[/x].", "She's in the [x9]annex[/x], Haruyo-san is."
    assert english(repo) == [one, one, one, other, ""]
    (repo / "fix.tsv").write_text("a:1\tHaruyo-san? The [x9]annex[/x].\n", encoding="utf-8")
    assert batches.main(["fix", "fix.tsv"]) == 0
    assert english(repo)[:3] == ["Haruyo-san? The [x9]annex[/x]."] * 3


def test_labels_are_checked_too():
    """Honorifics and terms hold for key phrases; only the entries named in SHORT may shorten a term."""
    entries, terms = batches.index(), batches.glossary()
    short = entries["NameData00:0.26"]
    assert not batches.problems(short, short["en"], terms)
    assert batches.problems({**short, "id": "s02_05_00:40"}, short["en"], terms)
    assert "honorific さん needs -san" in batches.problems(entries["NameData00:0.60"], "Look in on Haruyo", terms)
    assert batches.problems(entries["ScenarioRecord99:3"], "3. Eight Graves Shrine", terms)  # the title, not the place


def test_story_chapters(repo):
    (repo / "synopsis.md").write_text("## Who is who\n\n## One\nscripts: Scenario/s01/*.json\n\n## Interface: crosswords\n",
                                      encoding="utf-8")
    texts, placed = batches.chapter_texts(repo / "synopsis.md")
    assert list(texts) == ["02_one.txt", "03_interface_crosswords.txt"] and "a:3" in placed
    puzzles = batches.crossword.puzzles()
    assert all(f"{word.upper()}: {clue}" in texts["03_interface_crosswords.txt"]
               for _, _, clues in puzzles.values() for word, clue in clues.items())
    sha = batches.hashlib.sha1(texts["02_one.txt"].encode()).hexdigest()
    (repo / "manifest.tsv").write_text(f"02_one\tx\t{sha}\t0\n04_gone\tx\t0\t0\n", encoding="utf-8")
    assert batches.unreviewed(repo / "manifest.tsv", repo / "synopsis.md") == ["03_interface_crosswords", "04_gone"]


@pytest.mark.parametrize("en, why", [
    ("Haruyo is in the [x9]annex[/x].", "honorific"), ("Haruyo-san is in the annex.", "control codes"),
    ("Haruyo-san is in the [x9]annex[/x]. " + "And so on and on. " * 9, "lines in a box of 3"),
    ("Haruyo-san is in the [x9]annex[/x]…", "unencodable")])
def test_problems(repo, en, why):
    assert any(why in p for p in batches.problems(batches.index()["a:0"], en, batches.glossary()))
