# The Village of Eight Graves English translation

Unofficial English fan translation of **Yatsuhaka Mura** (八つ墓村; Nintendo DS, FromSoftware, 2009): the source text
and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue / story | English |
| Menus, hints, newspapers, system messages | English |
| Crossword puzzles | 29 new English puzzles |
| Title screen, logos, graphics with text | English (a few decorative items kept Japanese) |
| Movies, credits roll | English credits and title logo; original sound |

Base ROM: `Yatsu Hakamura.nds` (game code CK8J), 33,554,432 bytes, CRC32 505561F6, MD5
efd5cfdc2098e9380dc0a0e7bcc0704c, SHA-1 f055407afb8a190ccc7fd60486326eade8c752c1. Tested in DeSmuME
(the whole game's screens on v1.0; the opening movie's picture and sound on v1.1) and in the melonDS DS core (v1.1: both
movies' picture and sound). Not tested on a real console.

## What's here

| Path | What it is |
|---|---|
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/yatsu-hakamura-en
cd yatsu-hakamura-en
pip install ndspy pytest pillow numpy keystone-engine unicorn
# unpack mobipeg v5.0 into tools/mobipeg/ (URL in tools/movie.py)
# copy your dump to: rom/Yatsu Hakamura.nds
#   (33554432 bytes, SHA-1 f055407afb8a190ccc7fd60486326eade8c752c1; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/yatsu-hakamura_en.nds
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text is FromSoftware's and is included only so the
translation can be checked against it. Yatsuhaka Mura is (c) FromSoftware and the original rights holders; this project
is not affiliated with them. Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
