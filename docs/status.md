# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Last build: identity build, same SHA-1 as the dump (2026-12-26).
- **Done:** phase 0 (repo wiring, DeSmuME qa-6, build/check/smoke commands, decisions D1-D8). `tests/test_build.py` already covers the ROM-level identity rebuild; phase 3 still needs the NARC and `.blz` layers.
- **Next:** recon. First look at the ROM, all from listing file names only (formats are guesses until decoded):
  - Two files: `GameData.narc` (1794 files) and `Sound/sound_data.sdat`. No ARM9 overlays.
  - Text candidates: `Scenario/s00..s99/*.mtb` (386 files, about 1.4 MB), `Scenario/*.nmb`, `Msg/*.fmg` (46), `Msg/News/*.fmg` (31), `ScenarioRecord/*.srb` (12), `Param/`.
  - Fonts: `Font/*.NFTR` (10). Graphics: `.blz` files in `00_Title`, `01_Menu`, `02_Game`, `News`, `Fukidashi`, `Cut_*`, `Event_*`.
  - Movies: `Movie/*.mods` (2, Mobiclip); the intro shows Japanese text (disclaimer, author credit).
  - No earlier English patch found in one web search; a deeper search (GBAtemp, romhacking.net) is still to do.
  - Boot: intro movie, touch `t224,180` skips to the title, then a touch opens the casebook (save slot) screen.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: is "The Village of Eight Graves" the right English title (D8)?
