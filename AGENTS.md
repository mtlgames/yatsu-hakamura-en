# The Village of Eight Graves (Nintendo DS) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder, `python tools/skill.py <script>.py ARGS` runs one of its scripts. Read its SKILL.md before ROM, text or QA work. Never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Build:    `python -X utf8 tools/build.py`  -> build/yatsu-hakamura_en.nds (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Text fit: `python -X utf8 tools/widths.py`  (every English string against its box in `docs/boxes.tsv`)
- Marker:   `python -X utf8 tools/build.py --marker`  -> build/marker.nds (each string shows its id); tours: `tools/debug/tour.py`, `docs/re/debug.md`
- Extract:  `python -X utf8 tools/extract.py`  -> script/**.json (keeps existing `en`)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/yatsu-hakamura_en.nds --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/yatsu-hakamura_en.nds --warp tools/debug/warp.lua --out work/states --jobs 4`; one scene / any string: `docs/re/debug.md` (never ask the user to play to a scene)
- QA tour:  `python -X utf8 tools/debug/lines.py`, `tour.py`, `pictures.py`, `puzzles.py`, `cycle.py` (same folder; name scripts or rows to run only those), then `tools/debug/shown.py` (what no run showed) and `python -X utf8 tools/skill.py qa_gate.py check work/qa/manifest.tsv work/qa/verdicts`: `docs/re/debug.md`
- Release:  `python -X utf8 tools/release.py --version X.Y`  -> release/*.zip (never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- New clone: `git config core.hooksPath tools/hooks`; `python -X utf8 tools/skill.py fetch_emu.py desmume --dest tools`; `pip install ndspy pytest pillow numpy keystone-engine unicorn`; mobipeg v5.0 (movies) unpacked into `tools/mobipeg/`, URL in `tools/movie.py`

## Paths
- Original ROM: `rom/Yatsu Hakamura.nds` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: DeSmuME QA fork `qa-6` in `tools/desmume/` (gitignored; URL in its `SOURCE.txt`). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (crosswords `script/crosswords.txt`, staff roll `script/credits.txt`). Text in pictures: `gfx/*.tsv`, drawn by `tools/gfx.py GROUP` (sheets in `work/gfx/`), survey check `tools/survey.py`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- The game is touch-driven: during the intro movie only the bottom-right button (`t224,180`) responds; Start does nothing.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
