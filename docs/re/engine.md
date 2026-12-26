# Engine: how text is drawn, and what the build patches

Addresses are ARM9, base 0x02000000. "Guess" marks what was not checked in the game. Patches: `tools/engine.py`; glyphs: `tools/latin.py`; newspaper boxes: `tools/newspaper.py`.

## Text drawing
- One character: 0x2025250 (fixed text) / 0x20254FC (whole string). Measure: 0x2025578, 0x2026D90 (returns w | h << 16). Newline 0x2024D2C, right limit 0x2024EB8 (breaks mid-word, so English is stored pre-wrapped).
- Text object: +0xA8 next character, +0xAC countdown, +0xAD ticks per letter, +0x29 line height, +0x3A / +0x3C letter / line spacing, +0x28 direction, +0x36 right limit. The typewriter is 0x2027500.
- The width table of the NFTR is honoured everywhere, so the variable-width font is data only: no renderer patch. Line pitch in dialogue is 13 px.
- `#` starts a control code and `]` ends one while measuring: English must not contain `#`; `[` and `]` are the script's own markup.
- printf: 0x2026EB8 (cp932 format, at most 127 bytes, writes UTF-16 to the caller's stack buffer). Kanji numerals come from 0x20190F0.

## Balloons (0x20566E8)
Horizontal scale = text width / 160. The original never scales vertically: 1 line uses picture `F_ss_1`, 2 lines `_2`. English needs 3 lines, so the patch stretches `_2`, centres it on the text and keeps the text inside x 12..244, y 8..182. Height 0x40 and up (4 lines) goes to another canvas: keep dialogue to 3 lines.

## Patches (`engine.SITES`)
| Address | What |
|---|---|
| 0x20190F0 | numbers as digits (0..999) instead of kanji numerals |
| 0x2038CC4, 0x2038D00..0x2038DA0 (every 0x10) | crossword handwriting reads capital letters instead of katakana |
| 0x207FA9C, 0x207FAAC | "Chapter N" of a key quote gets a 48-byte buffer (was 16) |
| 0x2027580 | two letters per typewriter tick; English has about twice the letters |
| 0x2056880, 0x2056C10, 0x2056BC0, 0x2056BC4 | 3-line balloons |
| 0x2024F20 (`line_limit`) | a line may fill its box's whole width (8 px a tile). The box keeps width - 4 at +0x36, also used to centre lines, so only the break test adds the 4 back. The game breaks a line, in mid-word, when a letter's edge reaches the limit; every Latin letter ends 1 px before its advance, so a line as wide as its box just fits. Before this, newspaper lines of 197-400 px lost their last letter to the next line |

Hooks and the program's own strings (`formats.CODE_STRINGS`, `script/arm9.json`) live at 0x2017B94..0x2018440, the C++ exception unwinder. Only a `throw` reaches it (checked statically: no other caller, pointer or jump table).

## Text boxes ("canvases")
`SceneInfo/<screen>.narc` holds `.psc` (boxes) and `.psi` (placed objects). Both have a table at 0x40 of 12-byte rows: id, data offset, name offset.
- `.psc` data, 12 bytes: x, y, w, h (tiles), x and y of the text inside (px, guess), letter spacing, line spacing (signed), direction (1 = vertical), font index, ?, palette.
- `.psi` data, 8 bytes: kind (0x08 picture, 0x14 text on a newspaper, 0x18 text on a menu), picture or box id, ?, ?, s16 x, s16 y.
- Font index: 0 FontBase, 1 Font14px (guess from its use), 2 FontBold (guess), 3 FontNewsA, 4 FontNewsB, 8 FontTegaki.
- Measured widths per text group: `docs/boxes.tsv`.

## Limits in characters, besides pixels (`widths.MOST`)
- Keywords: 29. A key phrase thrown at the top screen is shown under the talk (0x205751C) and in the log (0x2052150): both build quote + name + quote in 64 bytes on the stack.
- Speakers: 19. A key-quote card (0x207FAE4) copies the name into 40 bytes, 4 characters after the start of its label; the label is copied right before it, so it must stay exactly 4 characters long (`arm9:207fb74`), and each quote mark exactly 1.
- ROM: the English must fit the 32 MB cartridge; the dump leaves 1.1 MB, and a build with 2.2 times the Japanese length still fits. `build.py` stops when it doesn't.

## Crosswords
- Recogniser: library at 0x205E000..0x2077000, dictionary `Minigame/dltjdb.dat`. 0x2060298 recognises; the character kinds are a bit mask at +4 of its second argument: 0x20000 katakana (original crosswords), 4 digits (arithmetic puzzles), 2 capital letters (tried: a drawn "L" and "I" came back as L and I). 0x206116C adds extra shapes to a character; the crossword added 11 katakana ones, now off.
- 0x203C048 puts the result into the square; nothing after it checks for kana. All 26 letters still need a test with real strokes (phase 8).
- Squares are drawn with Font5~5, 7~7 and 9~9; the build adds A-Z to them.
- Answers are `Msg/CWQ_*.fmg` ids below 100, the grid (`Minigame/CWL_*.dat`) holds the squares: the English words, grids and clues are in `script/crosswords.txt`, written by `tools/crossword.py`. The pre-drawn example in the tutorial (正真○○○○○) is a picture (`gfx/tutorial.tsv`).

## Kindaichi's thoughts (推理)
0x204E854. A script sets a hint id (story object +0x1F6; 0 = no hint, then help 5000-5002 at random). After 2000 px of rubbing in one touch the text of `hmesNN` (NN = chapter) appears in a cloud whose picture is scaled to the text, at most 108 x 60 px.

## Newspapers
Scene 50010 (0x202D608) loads `/Msg/News/news_XX_YY.fmg` and draws strings 110.. into the boxes of `news_XX.psc`. XX and YY are bytes +1C and +1D of the global object at *0x20B7AE4. The boxes are vertical; `tools/newspaper.tsv` moves them and makes them horizontal, shared by all pages of a paper. `python -X utf8 tools/newspaper.py 01 ..` draws the plan over the page art.
- Only papers 01, 02, 03, 11, 12 and 13 exist: 21-23 and 99 name pictures that are not in the ROM (previous game).
- Mastheads, banners, captions, ads and dates are pictures (`docs/re/graphics.md`). Redraw them for a horizontal page; rule lines of the page art that now cross text have to go too.
- The tutorial (scene 50040, `s91_00_91`) shows a pre-drawn picture of a newspaper, not this scene.

## "Found" flags
The save object at *0x20B7AE4 keeps bit arrays at +4 and +8. Its tests (0x2019940, 0x2019970, 0x20199A0, 0x2019A44, 0x2019A74, 0x2019AA4, 0x2019AD8) return 0 or 1; a warp to `<scene>+` makes them all return 1, which fills the lists.
