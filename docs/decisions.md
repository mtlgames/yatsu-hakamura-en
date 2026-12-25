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
