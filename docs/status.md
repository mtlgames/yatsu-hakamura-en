# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check: not started. Last build: whole game in English, text, pictures, crosswords and movies (2026-12-26).
- **Phase 6 done:** all 20,165 strings translated (group `unused` stays Japanese), a codex review per batch and two story passes over every chapter, fixes checked again in context; 29 English crosswords (`script/crosswords.txt`); every survey row in `docs/re/graphics.md` redrawn (`gfx/*.tsv`, `gfx/chart/`) or marked `kept:`; both movies re-encoded with English credits (`tools/movie.py`, `script/credits.txt`).
- **For phase 7:** nearly all of it is in the build already. Left: `docs/polish.md` (1 text line, 4 picture lines open); a `romdiff.py` check of the writes (everything lives in `GameData.narc` and the ARM9 patches of `engine.SITES`).
- **For phase 8:** a save editor or save fixture (`.dsv` stays blank after an in-game save); all 26 capitals drawn with real strokes in a crossword (only L and I tried); the story's way into the cave scene (50020), not reached yet; the ending movie seen at its real place (so far played in the intro's slot, on an earlier test build). Shots in `work/qa/` are local, not in git.
- **For phase 9:** the patch carries the two re-encoded movies, whose sound is the original's: `patchaudit.py` may name them.
- **Tools:** a change to `tools/gfx.py` redraws every picture (about 2 minutes); otherwise a build takes about 20 seconds (`work/gfx/cache/`). mobipeg must be in `tools/mobipeg/` (AGENTS.md, New clone).
- **Not yet done:** wider search for an earlier patch (GBAtemp, romhacking.net).
- **Open bugs:** none.
- **Waiting on the user:** nothing that stops the work. Questions: (1) is "The Village of Eight Graves" the right English title (D8)? (2) text speed doubled to match English length (D11): fine? (3) staff names in the credits use the usual readings, no official ones found (D21): any corrections? (4) short chapter names in the narrow help list (D20): fine?
