# Skill gotchas

- emulator-qa.md: DeSmuME QA fork: an `L.on_exec` hook on a `bl` call site inside a function never fired; hooking the callee and filtering on `arm9.r14` did.
- emulator-qa.md: DeSmuME: an in-game save reported success but the run's `.dsv` stayed all 0xFF (cause unverified).
- emulator-qa.md: `scene_states.py` cannot pass `--debugger` or routes to warp runs; per-scene touches go through `L.press` in warp.lua.

- platform-nds.md: ffmpeg decodes `.mods` (Mobiclip) but its filters/png output fail (-40); pipe `-f rawvideo -pix_fmt yuv420p` to Python instead.
- platform-nds.md: ndspy `NARC.save` is not byte-exact here (pads 00 not FF, reorders the FNT) and `ndspy.lz10.compress` differs from the game's packer; own `narc_pack` + LZ10 (farthest longest match, distance >= 2) matched every file (`tools/pack.py`).
- platform-nds.md: files named `.blz` here are plain LZ10, not backward LZ; check the first byte.
- graphics.md: a small NCGR/NCER/NSCR + TEX0 renderer (`tools/gfx_sheet.py`) gives whole, readable images; `tiles.py sweep` is not needed for Nitro files.
- emulator-qa.md: emulator slots are machine-wide: with other agents running, `emu.py` waits minutes for one. Put many scenes in one tour, run it in the background, and don't raise EMU_SLOTS.
- pipeline.md: a UTF-16 scan of ARM9 finds no text when the program keeps printf formats in cp932 (第%s章): scan both encodings.
- platform-nds.md: when the renderer reads the NFTR width table everywhere, a variable-width font is data only: change widths and glyphs, no code.
- platform-nds.md: From Software `.psc` boxes: x, y, w, h (tiles), inner x, y, letter spacing, line spacing, direction (+8), font (+9). Vertical text boxes turn horizontal by data alone.
- platform-nds.md: the C++ unwinder (`__cxa` tables) is a safe code cave in a game that never throws; check callers, pointers and jump tables statically first.
- platform-nds.md: Decuma-style handwriting library (`dltjdb.dat`): the character kinds are a bit mask in the call; mask 2 reads capital letters, so katakana crosswords can become English ones.
- pipeline.md: labels glued together at fixed buffer offsets (label copied to +8, name to +16) need exactly the original's length: a shorter label hides the name. Look at the caller before translating short UI strings.
- pipeline.md: a wrap function that splits on " " must keep leading and double spaces.
- emulator-qa.md: a drag that the game must "grab" first needs the pen held still about 20 frames before it moves; a slide from frame 1 is ignored.
- emulator-qa.md: DeSmuME exec hooks missed some calls of a small leaf function; writing a patched ARM instruction to RAM at warp time (mov r5, 1 at the call's result) worked.
- platform-nds.md: NSCR maps whose width is no multiple of 256 store cut-short 32x32 blocks at the right and bottom edge; a viewer that assumes full blocks shows a scrambled picture that looks "nearly right" at the top.
- platform-nds.md: From Software / Mobiclip `.mods` movies can be re-encoded with mobipeg (`-c:v mobiclip -mobiclip 2 -moflex 0`), and the original sound spliced back in: the split point per frame comes from its ffprobe packet sizes.
- translation.md: `batches.py fix` copies a fix to every identical Japanese line; short replies (はい……, それは……) then answer the wrong question ("Yes, it was..."). List such lines with their own text, or keep them out of the once-only batching.
- graphics.md: "the file is in a redraw TSV" doesn't mean every state is English: pressed buttons, scrolled and highlighted list rows have tiles of their own. List the OAM pieces no row changes and look at them once (`tools/survey.py --look`).
- translation.md: exempting a whole box group from the glossary also switches off its honorific check; name the exempt entries one by one.
- translation.md: `qa_gate.py check` only knows chapters already in the manifest: a chapter the exporter adds later stays unseen until the exporter's set is compared with the manifest.
- graphics.md: an all-black palette in the file is filled at run time: show the palette numbers as greys and redraw by number.
