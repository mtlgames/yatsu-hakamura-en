# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Last build: identity build, same SHA-1 as the dump (2026-12-26).
- **Done:** phase 0 (repo wiring, DeSmuME qa-6, build/check/smoke, decisions). Phase 1 recon: `docs/re/text.md` (UTF-16LE; MTB/FMG parsers in `tools/formats.py`, checked by `tests/test_recon.py`), `docs/re/graphics.md` (static sweep, `tools/gfx_sheet.py`). `tests/test_build.py` covers ROM-level identity; phase 3 still needs the NARC and LZ10 layers.
- **Next:** phase 2, debug tool. Leads: `Param/SceneList.prm` (scene names), MTB internal names, script commands at MTB 0x20; savestates via `emu.py`; boot: touch `t224,180` skips the intro, then a touch opens the casebook (save slot) screen.
- **Big items later:** 265k characters of script plus 59k of messages; several hundred graphics rows; crosswords need new English grids and handwriting input of Latin letters (`docs/re/text.md` §Puzzles); ending credits are a Mobiclip movie with no encoder yet.
- **Not yet done:** wider search for an earlier patch (GBAtemp, romhacking.net); boot disclaimer's source not matched.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: (1) is "The Village of Eight Graves" the right English title (D8)? (2) crosswords: default is new English crosswords; (3) ending-movie credits: default is to find a way to show them in English in phase 5 (re-encode, or subtitle overlay).
