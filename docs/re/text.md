# Text: encoding, containers, pointers

Dump in `rom.sha1`: 32 MiB image, 32,321,088 bytes used, game code K8J? (`KK YATSUHAKACK8J`). ARM9 736,760 bytes at 0x02000000, no overlays. All game data is in `GameData.narc`. Readers: `tools/formats.py`.

## Encoding (verified: `tests/test_recon.py` decodes every MTB/FMG)
- UTF-16LE, NUL-terminated, everywhere. No custom table. Newline `\n`; 11 script strings use `\r\n`.
- Control codes, MTB only: `#X[n]`word`#x` = tappable keyword (n = 9 seen), `#W[n]` = wait n frames (guess: unit).
- Symbols seen: full-width punctuation, `……`, `―`, `×`, ASCII digits/brackets/space. Script lines are at most 30 characters; boxes are 2 lines, rarely up to 7.

## MTB: script (`Scenario/sNN/sNN_NN_NN.mtb`, 386 files; verified)
| off | type | meaning |
|---|---|---|
| 0 | `MTB\0` | |
| 4 | u32 | file size |
| 8 | u16 | 0x21 style counter (guess, unused by the reader) |
| 12 | u16 | script command count; commands are 4 bytes from 0x20 |
| 14 | u16 | message record count |
| 16 | u32 | command offset (0x20) |
| 20 | u32 | record table offset (= 0x20 + 4 * commands) |

Record, 16 bytes: byte 0 speaker (1-based index into NameData00's speaker table, 0 = narration; 2 = Tatsuya, 51 = shop clerk), 5 balloon position, 6 balloon style (0 = plain narration, no balloon), 8 balloon tail, 9 flags, u32 at 12 **absolute file offset** of the string (0 = command record). The other bytes are unknown.

`tools/formats.py` `insert` cuts the file at every pointer target, swaps strings and moves the pointers and size field (verified: `tests/test_extract.py`, byte-exact when unchanged). Script markup: `[x9]`word`[/x]` = `#X[9]`, `[w30]` = `#W[30]`, `[r]` = CR, `\n` = line break.
- Strings follow the table with no gaps to end of file; records may share one (22,470 records, 17,233 strings, about 12,100 distinct texts, 265k characters).
- Not for the player (group `unused`, never translated): the developer scripts and leftovers in `formats.UNUSED` and `formats.message_box`: animation checks, a background list (`野村家_離れ`), hints 1-140 and pages 21-23/99 of the previous game, `blank` outlines.

## FMG: messages (`Msg/*.fmg` 46, `Msg/News/*.fmg` 31; verified parse)
`00 00 01 00`, u32 size, u32 1, u32 group count, u32 string count, u32 offset-table offset, u32 0; groups of (u32 first index, u32 first id, u32 last id) from 0x1C; u32 absolute string offsets (0 = empty).
- `CWQ` crossword clues and answers (15.7k chars), `News` (17.7k), `Outline` (12.7k), `hmes` hints (9.6k), `help` (1.8k), `soukan` relationship chart (1.1k), `CWL` (cell numbers, not text), `MMQ`.
- `Test.fmg` is mostly debug text, but ids 20-22 are live: the boot disclaimer, "touch the screen" and "write your name".
- `help.fmg` serves many boxes; `formats.HELP` splits it by id.

## Other containers
| File | Holds | Pointers |
|---|---|---|
| `Scenario/NameData0{0,1}.nmb` | 12 table offsets at 0x14: tables 0 keywords, 1 places, 2 speakers (UTF-16LE), 3-6 sprite/sound paths (ASCII), 7-11 not text | u32 absolute offsets; every string referenced (verified) |
| `ScenarioRecord/*.srb` | investigation-record flowchart; u16 version at 8, u16 count at 10, records from 0x10. v2 (20 bytes): text pointer +12, +16 pointer to line bytes after the strings. v1 (12 bytes, only `ScenarioRecord10`, looks like a leftover of the Inugami game, guess): text +8 | u32 absolute offsets (verified) |
| `Param/NewsPaperData.nws` | headlines; u16 count at 10, 12-byte records from 0x10, text +8 | u32 absolute offsets (verified) |
| `Param/OutlineData.olb` | ids only, no text | |
| `Param/*.prm`, `SceneInfo/*.narc` | Shift-JIS developer labels; guess: never shown | |
| `Param/MiniGameList0{0,1}.pzl` | puzzle kinds in the puzzle lists; u16 count at 10, 8-byte records from 0x10, text +4 | u32 absolute offsets (verified) |
| `arm9.bin` | 16 short strings: cp932 printf formats (第%s章, %2d月%2d日...) and a few UTF-16 labels | literal pool; `formats.CODE_STRINGS` -> `script/arm9.json` |

## Archive layers (verified: `tests/test_build.py`, packer in `tools/pack.py`)
- `GameData.narc` holds 83 nested `.narc` and 1026 `.blz` (plain LZ10, one NARC inside each).
- NARC: files 4-aligned, padded 0xFF (ndspy pads 00); name table mixes files and folders in an order ndspy does not keep, so it is copied verbatim.
- LZ10: greedy longest match, farthest among equals, distance >= 2, no end padding; matches all 1026 blocks.
- `Param/SceneList.prm` starts with 0x10 but is not compressed.

## Space
NitroFS is rebuilt by the packer, so strings may grow; the ROM has 1.2 MiB free inside 32 MiB and the header allows 64 MiB. Larger files load: the marker build's biggest script (62,744 bytes; the dump's biggest has 40,712) and `Outline.fmg` at twice its size play normally. Room for ARM9 hooks: `docs/re/engine.md`.

## Fonts (`Font/*.NFTR`, verified header read; which screen uses which is not)
| File | Cell | Glyphs | Note |
|---|---|---|---|
| FontBase | 12x12 | 7110 | has ASCII 0x20-0x7E; `FontList.prm` entry 基本 (default) |
| Font14px | 14x14 | 487 | 大きめ; no ASCII range |
| FontBold | 12x13 | 167 | 太字; no ASCII range |
| fontd | 12x12 | 217 | ASCII + Latin-1 (guess: debug) |
| FontNewsA / B | 16x14 / 26x25 | 1230 / 168 | newspaper; no ASCII range |
| FontTegaki | 16x16 | 459 | handwriting; no ASCII range |
| Font5~5, 7~7, 9~9 | up to 26x31 | 96 | katakana; guess: crossword input |

The renderer honours proportional widths; `tools/latin.py` adds Latin glyphs to every font but the crossword ones (`docs/re/engine.md`, `docs/fonts.md`).

## Puzzles (engine risk, phases 5-6)
- Crosswords: `Msg/CWQ_*.fmg` answers are Japanese words in katakana; grids are `Minigame/CWL_*.dat` (8x8, 12x12, 15x15 + header, guess). English needs new grids and clues, not a translation.
- Input is handwriting recognition; it reads capital letters too, and the build switches it to them (`docs/re/engine.md` §Crosswords).
- Arithmetic puzzles (`MMQ_*`) are digits only: just the UI strings and graphics.
