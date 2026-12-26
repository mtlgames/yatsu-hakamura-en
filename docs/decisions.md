# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-26 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order, given name first (owner's standing answer) |
| D2 | 2026-12-26 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons (owner's standing answer) |
| D3 | 2026-12-26 | Credits | stay Japanese, translate | English (owner's standing answer) |
| D4 | 2026-12-26 | Abbreviations | engine work first (default), abbreviate | Engine work first; skill default, not asked |
| D5 | 2026-12-26 | Graphics text left in Japanese | none (default), list | Translate all of it; keep the Japanese logo only if it has no official English version (owner's standing answer) |
| D6 | 2026-12-26 | Specs and plans | need approval, pre-approved | Pre-approved (owner's standing answer) |
| D7 | 2026-12-26 | Review agent | any `agent:model:effort` | `antigravity:gemini-4-neon-high` through `review_agent.py` (harness setting) |
| D8 | 2026-12-26 | English title | "Yatsuhaka Mura", "The Village of Eight Graves" | "The Village of Eight Graves", the novel's published English title, following D2; agent's default, owner may overrule |
| D9 | 2026-12-26 | English lettering | fixed width, variable width | Variable width: the engine reads each letter's width from the font, so no renderer patch (agent's default) |
| D10 | 2026-12-26 | Dialogue length | 2 lines as the original, 3 lines | 3 lines of 216 px; balloons are stretched to fit (agent's default) |
| D11 | 2026-12-26 | Text speed | as the original, faster | Two letters per tick: English has about twice the letters, so a line takes the same time as in Japanese (agent's default) |
| D12 | 2026-12-26 | Fonts | game's ASCII, other fonts | Game's own ASCII for dialogue and menus; Old Standard for newspapers, Patrick Hand for handwriting (`docs/fonts.md`; agent's default) |
| D13 | 2026-12-26 | Newspapers | vertical columns, horizontal | Horizontal text boxes (`tools/newspaper.tsv`); page art is redrawn to match in phase 6 (agent's default) |
| D14 | 2026-12-26 | Numbers | kanji numerals, digits | Digits: "Chapter 5", "6/25" (agent's default) |
| D15 | 2026-12-26 | Crosswords | leave Japanese, English crosswords | New English crosswords, answers written in capital letters: the game's handwriting reader already knows them (agent's default) |
