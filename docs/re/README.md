# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [debug.md](debug.md) | scene warps, string viewer, what warps can't reach | verified by `scene_states.py regen` on `tools/debug/scenes.tsv` |
| [text.md](text.md) | encoding, containers, pointers, control codes, fonts, space, puzzles | containers verified by `tests/test_recon.py`; fonts per screen in `docs/boxes.tsv` |
| [engine.md](engine.md) | text drawing, balloons, code patches, text boxes, newspapers, handwriting, "found" flags | patches verified in the marker build |
| [graphics.md](graphics.md) | every Japanese element drawn as graphics, plus movies | every row redrawn or marked kept (`tools/survey.py`); formats verified |
