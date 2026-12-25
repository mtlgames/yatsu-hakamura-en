# Skill gotchas

- platform-nds.md: ffmpeg decodes `.mods` (Mobiclip) but its filters/png output fail (-40); pipe `-f rawvideo -pix_fmt yuv420p` to Python instead.
- platform-nds.md: files named `.blz` here are plain LZ10, not backward LZ; check the first byte.
- graphics.md: a small NCGR/NCER/NSCR + TEX0 renderer (`tools/gfx_sheet.py`) gives whole, readable images; `tiles.py sweep` is not needed for Nitro files.
