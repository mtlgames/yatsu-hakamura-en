# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/OldStandardTT/OldStandard-Regular.ttf | https://github.com/google/fonts/tree/main/ofl/oldstandardtt (main, 2026-12-26) | OFL 1.1 (`OFL.txt` beside it) | yes, as rendered glyphs | FontNewsA (newspaper text), 13 px | rendered to 2bpp by `tools/latin.py` |
| fonts/OldStandardTT/OldStandard-Bold.ttf | same | OFL 1.1 | yes, as rendered glyphs | FontNewsB (newspaper headlines), 22 px | same |
| fonts/PatrickHand/PatrickHand-Regular.ttf | https://github.com/google/fonts/tree/main/ofl/patrickhand (main, 2026-12-26) | OFL 1.1 (`OFL.txt` beside it) | yes, as rendered glyphs | FontTegaki (chart, 15 px) and the capitals of the crossword cells (Font5~5, 7~7, 9~9) | same |
| FontBase's own ASCII glyphs | the game's ROM | the game's; read from the player's ROM at build time | only as part of the patched font file, like every other changed file | FontBase, Font14px, FontBold | trimmed to their ink (variable width); bold = the glyph plus itself 1 px to the right; accents (é ō ū) and the dash drawn in `tools/latin.py` |
