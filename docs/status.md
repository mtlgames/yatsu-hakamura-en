# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started. Last build: identity build, same SHA-1 as the dump, smoke passed (2026-12-26).
- **Phase 3 done:** `tools/pack.py` repacks NARC, nested NARC and `.blz` byte-exactly (`tests/test_build.py`, about 90 s); `build.build({path: bytes})` is the insertion point.
- **Phase 2 done:** `tools/debug/` warps (51 scenes pass regen) and string viewer (`view.py`); `docs/re/debug.md` lists what warps can't reach. No save editor or save fixture yet (lists open empty; `.dsv` stays blank after an in-game save): needed before phase 8 stress saves.
- **Done:** phase 0 (repo wiring, DeSmuME qa-6, build/check/smoke, decisions). Phase 1 recon: `docs/re/text.md` (UTF-16LE; MTB/FMG parsers in `tools/formats.py`, checked by `tests/test_recon.py`), `docs/re/graphics.md` (static sweep, `tools/gfx_sheet.py`). 
- **Next:** phase 4, extract MTB/FMG (plus `.nmb`, `.srb`, `.nws`) to the repo's text format with a roundtrip test.
- **Big items later:** 265k characters of script plus 59k of messages; several hundred graphics rows; crosswords need new English grids and handwriting input of Latin letters (`docs/re/text.md` §Puzzles); ending credits are a Mobiclip movie with no encoder yet.
- **Not yet done:** wider search for an earlier patch (GBAtemp, romhacking.net); boot disclaimer's source not matched.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: (1) is "The Village of Eight Graves" the right English title (D8)? (2) crosswords: default is new English crosswords; (3) ending-movie credits: default is to find a way to show them in English in phase 5 (re-encode, or subtitle overlay).
