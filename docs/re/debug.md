# Debug tool: scene warps and string viewer

## Commands
- Warp: `python -X utf8 tools/skill.py emu.py build/yatsu-hakamura_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='s05_01_00'" --frames 900`
- All scenes (states + proof shots in `work/states/`): `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/yatsu-hakamura_en.nds --warp tools/debug/warp.lua --out work/states --jobs 4`
- String viewer: `python -X utf8 tools/debug/view.py "Msg/soukan_01.fmg:0" "Scenario/s91/s91_00_93.mtb:5"` (up to 23 a run; shots in `work/qa/view/`)
- Tour with touches, one sheet per scene: `python -X utf8 tools/debug/tour.py "soukan_01+@230,20>110,60@30,180@60,96" s05_01_00 --rom build/marker.nds --out work/qa/x --taps 8`. `@X,Y` taps, `@X,Y>X,Y` slides (bottom screen).
- QA tour (phase 8), each into `work/qa/cover/<name>/` (frames, log) and `work/qa/tour/<name>/` (sheets); an image change re-runs all but `lines.py`, which skips scripts whose file did not change:
  - `tools/debug/lines.py [sCC_SS_PP ..]`: every line of the story scripts in its own balloon, without portraits (about 17,000; an hour). `work/qa/lines_index.tsv` says which tile is which string.
  - `tools/debug/tour.py [NAME ..]`: menus, newspapers, case record, caves, tutorials, movies (list: `tools/debug/tour.tsv`; a 4th column `500=502` makes the game show help message 502 for 500, `ADDR:WORD,..` patches the game's code: `swap.lua`)
  - `tools/debug/pictures.py`: every redrawn picture the story shows, and the place tag of the 322 backgrounds that have a file (the game hangs on the other 95 numbers)
  - `tools/debug/puzzles.py letters solve wrong clues`: crosswords, written with the pen; `tools/debug/cycle.py hmes01 .. soukan_01`: every hint and chart note
  - `tools/debug/shown.py`: which strings and pictures none of them showed (exit 1 while any is left, a label of `tools/debug/centred.tsv` is off its middle, or the game broke a line in mid-word)
- Sound: `python -X utf8 tools/debug/listen.py run ROM --core CORE.dll --out DIR [--movie ending]` plays a film from power-on in melonDS or DeSmuME (libretro cores, URL in the script), `listen.py compare DIR_ORIGINAL DIR_BUILD` compares it with the original second by second. The QA tour only looks at pictures: run this after any change to `tools/movie.py`.
- Newspaper pages without the emulator, English text and its boxes: `python -X utf8 tools/newspaper.py build/yatsu-hakamura_en.nds 01_01 ..` -> `work/tmp/paper_XX_YY.png` (only pages with their own full picture)
- Marker build: `python -X utf8 tools/build.py --marker 2.2` (every string shows its id) and `--torture --out build/torture.nds` (every glyph).

## Scene names beyond `Param/SceneList.prm`
| Name | Opens |
|---|---|
| `sCC_SS_PP` | that story script |
| `movie1`, `movie2` | the opening and the ending film (film number = byte +0x11 of the object at 0x20B7AE4); without `--debugger`, which leaves them black |
| `sums_List` | the arithmetic puzzles' list (scene 107; the game calls both puzzle lists `game_List`) |
| `s91_00_NN` | the tutorials, in their own screens (scene 50040) |
| `news_XX_YY` | newspaper `Msg/News/news_XX_YY.fmg` |
| `outline_N` | "the story so far", record N of `OutlineData.olb`; seen blank for 1 and 40 on a new save: use `data_select+~data_select`, then tap a chapter and wait 15 s |
| `NAME+` | with everything found: lists, chart, puzzles, 推理 (hint id 1000, or `--var HINT=n`; 0 = no hint) |
| `NAME%` | with every other entry found |
| `A~B` | A, then 設定 (settings) in its story menu opens B |
| `data_select~data_select~sCC_SS_PP` | new save slot, that script, and the slot again: a real save inside one run |

## How it works (verified: the regen run)
- `0x020297B4` changeScene(obj, u16 scene id, flag): stores the id at obj+0x10. Every screen change goes through it; warp.lua rewrites the id of the first one (boot, title_04 -> movie).
- Scene ids and names: `Param/SceneList.prm`, records of (u32 id, u32 name offset, u32 description offset) from 0x40.
- `0x020277B0` loads `/SceneInfo/<name>.narc` (r1 = name): the proof a scene started.
- Story scripts: scene 50000 opens `Scenario/sCC/sCC_SS_PP.mtb`; the path is built by the sprintf (`0x02020500`) that returns to `0x0205AEF0` (r2, r3 = chapter, stack = section, part). An exec hook on the call site never fired.
- A script does not show records in table order (s05_01_00 starts at record 15).

## Not reachable by warp (blank from a cold boot)
| Scene | Why (guess) | Instead |
|---|---|---|
| game_00 | crossword tutorial overlay | `puzzle_from_list` shows the tutorial |
| save_dialog | overlay | `save_from_story` |
| dungeon (50020) | no script names it | `cave_01` with the cave's number written over r1 at `0x2079C80` (10, 20 .. = `Dungeon/DungeonNN.ddb`), the starting square over r5 at `0x2079CC8` (x) and `0x2079CD8` (y): rows `cave_map_NN` of `tour.tsv`. The words spoken in caves are the scripts `s04_99_00`, `s05_99_01/02`, `s06_99_10/20/21/23/30`, `s07_99_22/40`, `s08_99_50/51/55`; their command 0x58 waits for the player, so `lines.lua` leaves it out |
| trial, DebugMenu, scenarioselect | demo / stripped developer screens | - |
| minigameselect, news_select | no SceneInfo file: dead ids | - |

## The script interpreter (0x205B0A8; verified by lines.lua and pictures.lua)
Script object = r6 at `0x02020500` when r14 = `0x0205AEF0`; `[obj+4]` = the .mtb in memory, `[obj+8]` = the current command. In memory: +0xC u16 commands, +0xE u16 records, +0x10 commands (absolute), +0x14 records (16 bytes each).
A command is 4 bytes: op, byte, u16 argument.

| Op | Does |
|---|---|
| 00 01 10 | variables |
| 20-2F | jumps (20 always) |
| 42 | chapter card |
| 44 C NNNN | go to chapter C, script NNNN (`9910` = `99_10`) |
| 49 54 91 | newspaper, puzzle scenes |
| 62 / 63 0 N | fade out / in, N frames |
| 7F 0 N | wait N frames |
| 80 0 N | message record N; the pointer rests here while it shows |
| 85 8A 8B | sound (guess; opens no picture) |
| 90 0 N | picture N (from 1) of NameData00 table 3 |

A message record without words drives the art: byte 4 `4x` / `8x` = a character comes / goes; byte 5 = effect, byte 6 = picture of NameData00 table 6, from 1 (`Sfx`: name and place cards), byte 9 `22` = comes, `62` = goes. Speaker 56 (byte 0) is a paper Kindaichi holds up: byte 2 = N of `Cut_1/Cut_1_30_NN`, byte 3 = `05`/`06` comes, `09`/`0A` goes; the game fetches those as the script loads. In a record with words, byte 9 bit 1 = goes on by itself.

Exec hooks under the JIT miss often: poll memory from `L.on_frame`, or run emu.py with `--debugger` (4 times slower) as drawlog.lua needs.

## Gaps and tricks
- No save editor or save fixture: the in-game save reports success but DeSmuME's `.dsv` stays all 0xFF (cause unverified: backup type autodetect or no flush on exit). Inside one run the save works (`data_select~data_select~..`), and `NAME+` fills the lists. The stress saves of phase 8 are therefore runs, not files: `save_used`, `save_chapters`, `list_*` in `tour.tsv` (every list full, a used slot). There are no stats or items in this game.
- Tour flick: `X,Y>>X,Y` holds the pen 20 frames, then moves fast. Throwing a key phrase in `s01_02_00`: nine taps, `60,180` (重要語), `110,50>>110,5`.
- Kindaichi's random thought (help 5000-5002) instead of the chapter's hint: write `0xe3a02000` (mov r2, 0) to 0x2059DF0.
