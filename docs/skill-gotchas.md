# Skill gotchas

- emulator-qa.md: DeSmuME QA fork: an `L.on_exec` hook on a `bl` call site inside a function never fired; hooking the callee and filtering on `arm9.r14` did.
- emulator-qa.md: DeSmuME: an in-game save reported success but the run's `.dsv` stayed all 0xFF (cause unverified).
- emulator-qa.md: `scene_states.py` cannot pass `--debugger` or routes to warp runs; per-scene touches go through `L.press` in warp.lua.

- platform-nds.md: ffmpeg decodes `.mods` (Mobiclip) but its filters/png output fail (-40); pipe `-f rawvideo -pix_fmt yuv420p` to Python instead.
- platform-nds.md: ndspy `NARC.save` is not byte-exact here (pads 00 not FF, reorders the FNT) and `ndspy.lz10.compress` differs from the game's packer; own `narc_pack` + LZ10 (farthest longest match, distance >= 2) matched every file (`tools/pack.py`).
- platform-nds.md: files named `.blz` here are plain LZ10, not backward LZ; check the first byte.
- graphics.md: a small NCGR/NCER/NSCR + TEX0 renderer (`tools/gfx_sheet.py`) gives whole, readable images; `tiles.py sweep` is not needed for Nitro files.
