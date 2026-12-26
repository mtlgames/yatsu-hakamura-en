# The Village of Eight Graves - English translation v{VERSION}

Unofficial English fan translation of **Yatsuhaka Mura** (八つ墓村; Nintendo DS, FromSoftware, 2009).

No game data is included. You need your own dump of the Japanese game. Do not share patched ROMs.

## What is translated

| Part | Status |
|---|---|
| Story, dialogue, choices | English |
| Menus, hints, newspapers, system messages | English |
| Crossword puzzles | 29 new English puzzles |
| Title screen, chapter cards, maps, chart and other pictures with text | English (a few decorative items kept Japanese) |
| Movies and credits | English credits and title logo; the sound is the original's |
| DS menu title | English |

## Base ROM

{BASE}

## Patched ROM

{PATCHED}

## How to patch

The patch is an xdelta3 (VCDIFF) file. Use any of:

- Command line: `xdelta3 -d -s "Yatsu Hakamura.nds" yatsu-hakamura_en_v{VERSION}.xdelta "Yatsu Hakamura (English).nds"`
- A graphical patcher such as Delta Patcher.

The patcher refuses a wrong or already-patched dump.

Start from a cold boot (in-game save), not from an emulator savestate made on the Japanese ROM.

## Testing

Tested in DeSmuME (headless QA build). Not tested on real hardware.

## Known issues

- Text speed is twice the original's, to match the longer English text.
- Staff names in the credits use the usual readings; no official romanization was found.
- Bug reports: https://github.com/mtlgames/yatsu-hakamura-en/issues

## Credits

English translation and tools: mtlgames (Minh-Nhat Ton-That), made with extensive AI assistance (Claude by Anthropic, reviews
also by OpenAI Codex). Fonts: Old Standard TT, Patrick Hand, Kaushan Script, Caveat Brush, Liberation Sans (all OFL 1.1).
Yatsuhaka Mura is (c) FromSoftware and the original rights holders; this project is not affiliated with them.
