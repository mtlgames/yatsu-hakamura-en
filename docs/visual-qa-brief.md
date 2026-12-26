# Visual-QA reviewer brief - The Village of Eight Graves (Nintendo DS)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`, and `glossary.md`.

## How to look
- Read each sheet whole first. If you can't read a line letter by letter: `issue` "unreadable at sheet scale".
- `python -X utf8 tools/skill.py sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/crop.png` zooms in.

## Judge
The game is black and white with red accents. Tiles are counted row by row from 1. Two kinds of sheet:
- `sNN_NN_NN/...`: 20 top screens (256x192 each, 4 to a row), one spoken line each in the game's own balloon. The lines are
  shown one after another by a debug tool, in table order, over one background: the people in the picture need not be
  the speakers, and neighbours need not follow each other.
- `hmesNN_N/...`, `soukan_01_N/...`: touch screens only. A debug tool puts every hint or chart note of the game into the
  one box, so the note need not match the person or the place on the picture. `cw_...`: crosswords; the debug tool
  touches a square of each word, and the panel shows the clues of the words that cross there.
- all others: whole frames, the top screen above the touch screen, in the order they were reached.

An `issue` is any of:
- Japanese still visible (kana, kanji, Japanese punctuation), except the kept items below;
- text overflowing a balloon or box, touching or crossing its edge, clipped, or running off the screen;
- text off-centre where a box or button clearly centres its label;
- garbage tiles, wrong or missing letters, stray pixels across letters, letters drawn over each other;
- a word split over two lines, or a last line of one short word while the line above is long;
- an empty box where text belongs;
- a cursor or icon covering a letter, two choices joined, text left over from the previous screen;
- a sentence that is broken English, or plainly cut off in the middle with no `...`, dash or comma;
- a name or term that differs from `glossary.md`.

A defect that repeats is an `issue` on every sheet it shows on. "Minor" or "systematic" is never a reason for `ok`.

Standing non-bugs, `ok`:
- a sentence that goes on in the next balloon (it ends in a comma, a dash, `...` or simply continues);
- `sNN_NN_NN/` sheets: white narration over a picture. In the game those lines have a black screen or a dark one; only the
  words and line breaks count there;
- narration without a balloon, white on black, left-aligned;
- the balloon's tail or its ragged brush edge near a letter, as long as every letter is whole and readable;
- a fade, a balloon still appearing, or a list still scrolling;
- grey buttons (not available yet) and the two-tone red lettering of the buttons;
- `194X` and similar dates with an X: the original hides the year the same way;
- brush calligraphy on scrolls, plaques and gravestones inside the artwork, and illegible handwriting in photos of
  letters: kept on purpose;
- case record: a red ring with a cross over the words of a bad ending, and the Back button over the foot of the page;
- `case_...`, `paper_...`, `outline_...`: words cut by the edge of the scrolling page or sliding frame;
- place and name cards (white serif letters, `pictures_...`) over a train or a room they do not belong to: a debug tool
  shows them one by one over one background;
- arithmetic puzzles have letters A, B, C for the hidden digits;
- things the game itself lays over others, as in the original: the "Write Down" and "Write Across" tabs (the grey one is
  half hidden), the red rank and "Done" stamps, the three casebooks, the Back button over the last row of a list, the
  tabs of the open bottom menu over the place name, the moving stylus of the instructions, the frame counter over a scene;
- the small pictures inside pictures: the page on the lower screen of a newspaper (its body text is texture), the
  dialog and lists in the instructions at the top. The big words on them must still be right;
- the hint line between the screens scrolls: words cut at both ends of the screen;
- the relation chart is larger than the screen: labels cut at its edge;
- `case_9`: six endings of the last chapter lie on one spot, because the debug tool unlocks them all;
- the case record's list says "Terror at Crossroads of Echoes", without "the": decided, the full name does not fit;
- the last line of a balloon may be one word when the text needs the line (a second line of "interest?");
- hyphenated words may break at their hyphen (place cards, small advertisements).

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: tile number, the text, what is wrong).
