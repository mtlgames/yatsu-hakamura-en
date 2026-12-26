# Debug tool: scene warps and string viewer

## Commands
- Warp: `python -X utf8 tools/skill.py emu.py build/yatsu-hakamura_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='s05_01_00'" --frames 900`
- All scenes (states + proof shots in `work/states/`): `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/yatsu-hakamura_en.nds --warp tools/debug/warp.lua --out work/states --jobs 4`
- String viewer: `python -X utf8 tools/debug/view.py "Msg/soukan_01.fmg:0" "Scenario/s91/s91_00_93.mtb:5"` (up to 23 a run; shots in `work/qa/view/`)
- Tour with touches, one sheet per scene: `python -X utf8 tools/debug/tour.py "soukan_01+@230,20>110,60@30,180@60,96" s05_01_00 --rom build/marker.nds --out work/qa/x --taps 8`. `@X,Y` taps, `@X,Y>X,Y` slides (bottom screen).
- Marker build: `python -X utf8 tools/build.py --marker 2.2` (every string shows its id) and `--torture --out build/torture.nds` (every glyph).

## Scene names beyond `Param/SceneList.prm`
| Name | Opens |
|---|---|
| `sCC_SS_PP` | that story script |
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
| dungeon (50020) | needs map data from a script | `cave_01` shows the cave controls; find the story's cave entry before phase 8 |
| trial, DebugMenu, scenarioselect | demo / stripped developer screens | - |
| minigameselect, news_select | no SceneInfo file: dead ids | - |

## Gaps and tricks
- No save editor or save fixture: the in-game save reports success but DeSmuME's `.dsv` stays all 0xFF (cause unverified: backup type autodetect or no flush on exit). Inside one run the save works (`data_select~data_select~..`), and `NAME+` fills the lists. Needed before phase 8 stress saves.
- Tour flick: `X,Y>>X,Y` holds the pen 20 frames, then moves fast. Throwing a key phrase in `s01_02_00`: nine taps, `60,180` (重要語), `110,50>>110,5`.
- Kindaichi's random thought (help 5000-5002) instead of the chapter's hint: write `0xe3a02000` (mov r2, 0) to 0x2059DF0.
