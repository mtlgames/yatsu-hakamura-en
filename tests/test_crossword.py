"""tools/crossword.py rebuilds the original Japanese puzzles byte for byte, and the English ones are sound."""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import crossword  # noqa: E402
import formats  # noqa: E402
from build import ROM  # noqa: E402

pytestmark = pytest.mark.skipif(not ROM.exists(), reason="needs the ROM")


@pytest.fixture(scope="module")
def files():
    return formats.gamedata(ROM)


def original(files, number):
    """(rows, keyword squares, texts) of a Japanese puzzle."""
    d, texts = files[f"Minigame/CWL_00_{number}.dat"], formats.fmg(files[f"Msg/CWQ_00_{number}.fmg"])
    w, h = d[0] >> 4, d[0] & 15
    cells, rows, seen = [d[1 + 3 * i:4 + 3 * i] for i in range(w * h)], [], {}
    for i, (across, down, _) in enumerate(cells):
        letters = set()
        for word in {across, down} - {crossword.NONE}:
            letters.add(texts[word][seen.get(word, 0)])
            seen[word] = seen.get(word, 0) + 1
        assert len(letters) < 2, (number, i)
        rows.append(letters.pop() if letters else "#")
    squares = [((n - 1) % w, (n - 1) // w) for n in d[2 + 3 * w * h:]]
    return ["".join(rows[y * w:y * w + w]) for y in range(h)], squares, texts


def test_original_puzzles_rebuild_byte_for_byte(files):
    numbers = re.findall(r"CWL_00_(\d\d)\.dat", " ".join(files))
    assert len(numbers) == 29
    for number in numbers:
        rows, squares, texts = original(files, number)
        assert crossword.grid(rows, squares) == bytes(files[f"Minigame/CWL_00_{number}.dat"]), number
        assert crossword.fmg(texts) == bytes(files[f"Msg/CWQ_00_{number}.fmg"]), number


def test_english_puzzles_spell_their_keyword(files):
    edits = crossword.edits(files, lambda text: text)
    for number, (keyword, rows, clues) in crossword.puzzles().items():
        files_en = {path: edits[path] for path in (f"Minigame/CWL_00_{number}.dat", f"Msg/CWQ_00_{number}.fmg")}
        got, squares, texts = original(files_en, number)
        assert got == rows
        assert "".join(rows[y][x] for x, y in squares) == keyword
        assert all(re.fullmatch("[A-Z]{2,9}", t) for i, t in texts.items() if i < 100)
        assert not any(w in clue.lower().split() for w, clue in clues.items()), number  # a clue never gives its word away
