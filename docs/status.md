# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. Last build: English fonts, ARM9 patches and the program's own strings, script still Japanese (2026-12-26).
- **Phase 5 done:** variable-width fonts, 3-line balloons, digits, horizontal newspapers, capital-letter handwriting (`docs/re/engine.md`); marker and torture builds (`build.py --marker`, `--torture`); a measured box with a shot for each of the 28 text groups (`docs/boxes.tsv`), checked by `tools/widths.py` and the skill's `boxes.py`.
- **For phase 6, text:** 20,165 strings to translate (group `unused` stays Japanese). Write one line with no breaks of your own: the build wraps to the box. `[x9]word[/x]` = key phrase to tap. Limits: `tools/widths.py`; tightest are hmes (5 lines of 120 px), soukan (2 x 120), chapter names (92 px), keywords (145 px and 29 characters), speakers (19). `tools/batches.py` is not set up yet (template: skill's `assets/batches.py`).
- **For phase 6, crosswords:** new English words, grids (`Minigame/CWL_*.dat`) and clues for 29 puzzles; the grid format is not decoded yet.
- **For phase 6, graphics:** `docs/re/graphics.md`. Newspaper page art has to follow the new text boxes (section "Notes from the marker tour"). The relation chart's link labels (`Sok_bg_01_*`) are 49 merged tilemaps whose order is unknown. Ending credits are a Mobiclip movie with no encoder: default is to find a way to show them in English (re-encode, or our own screen).
- **Earlier phases:** 0 setup, 1 recon, 2 debug tool (`docs/re/debug.md`: warps, tours, a save made inside one run), 3 identity build, 4 extraction.
- **Phase 8 needs:** a save editor or save fixture (`.dsv` stays blank after an in-game save); all 26 capitals drawn with real strokes in a crossword (only L and I tried); the story's way into the cave scene (50020), not reached yet. The box shots in `work/qa/shots/` are local, not in git.
- **Not yet done:** wider search for an earlier patch (GBAtemp, romhacking.net).
- **Open bugs:** none.
- **Waiting on the user:** nothing blocking. Non-blocking: (1) is "The Village of Eight Graves" the right English title (D8)? (2) crosswords: default is new English crosswords (D15); (3) ending-movie credits: see above; (4) text speed doubled to match English length (D11): fine?
