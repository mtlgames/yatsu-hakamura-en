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
| D16 | 2026-12-26 | Review agent | same model, codex | codex (the harness's setting) for batch reviews and both story passes |
| D17 | 2026-12-26 | Family names of houses | "Tajimi house", "House of the East/West" | 東屋/西屋 = House of the East / House of the West; 田治見家 = Tajimi family (agent's default) |
| D18 | 2026-12-26 | "Oniisama" | translate, keep | Kept for Noriko to Tatsuya (it is a plot point who calls whom what); other kin terms are English (agent's default) |
| D19 | 2026-12-26 | Place read two ways | one name, both | 姥ヶ市 = Ubagaichi in writing and on the murder list, バンカチ = Bankachi in speech, as in the Japanese (agent's default) |
| D20 | 2026-12-26 | Chapter names in narrow lists | widen, shorten | Full titles on the chapter cards; the help list uses short forms where 96 px is the limit ("Eight Graves Shrine", "Echo Crossroads"); the case record has 212 px, so full titles, only chapter 7 drops a "the". Exceptions to the glossary are named one by one in `tools/batches.py` `SHORT`; non-blocking: tell us if you want the list redrawn wider |
| D21 | 2026-12-26 | Movies | leave Japanese, subtitles, re-encode | Both movies re-encoded with mobipeg (`tools/movie.py`): author's credit in the intro, an English staff roll over the same backdrops. No official romanization of the staff was found: names use the usual readings (`script/credits.txt`), please correct any you know |
| D22 | 2026-12-26 | Text in pictures | all, only what informs | Everything readable is English; calligraphy on scrolls and plaques and illegible handwriting stay (`kept:` rows in `docs/re/graphics.md`). Vertical signs and column titles read top to bottom |
| D24 | 2026-12-26 | Victims miscounted in the original (seven after Haruyo's death, and the last roll call leaves out Kozen) | keep, correct | Corrected to eight, with Kozen, in the order they died: the curse's "eight" depends on it (agent's default) |
| D23 | 2026-12-26 | 1566 flashback names three villagers "shop clerk" in one route (error in the original) | fix the data, leave | Fixed to "Villager" (`SPEAKERS` in `tools/build.py`); the other route has it right (agent's default) |
| D25 | 2026-12-26 | Line breaks in balloons and notes | fill each line, even lengths | Same number of lines, broken at about even lengths, so none ends on a lone short word (`fit.balance`; agent's default) |
| D26 | 2026-12-26 | Two choices side by side in the case record do not fit in full | shorten, move the notes | Shortened: "Stay with them" / "Leave the room", "Sway villagers" / "Seek the killer". The width gate now knows the note beside each note (agent's default) |
| D27 | 2026-12-26 | The game's own font draws `"` leaning, like a closing quote | curly pairs, straight | Straight `"`, drawn anew in the fonts made from `FontBase` (`tools/latin.py`; agent's default) |
| D28 | 2026-12-26 | Title logo at the end of the opening film | leave, English | The English title drawing over the last frames (`logo()` in `tools/movie.py`), as on the title screen (agent's default) |
| D29 | 2026-12-26 | Trees 小梅様の杉 / 小竹様の杉 | Koume's/Kotake's, Oume-sama's/Otake-sama's | "Oume-sama's cedar" and "Otake-sama's cedar" in speech and on the murder list: the trees are not the twins (agent's default) |
| D30 | 2026-12-26 | DS menu title, and the 25 `hmes01` prompts left from the previous game | leave Japanese, translate | Translate both: the menu title is "The Village of / Eight Graves"; a tutorial shows `hmes01:1` in the help bar, so all 25 are translated (agent's default) |
| D31 | 2026-12-29 | v1.1 changes only the sound of the two films: repeat the full screen tour? | repeat it, accept the tour done on v1.0 | Accepted for v1.1 only (owner): inside `GameData.narc` only `Movie/opening.mods` and `Movie/ending.mods` differ from v1.0, and their pictures are identical to v1.0's, frame for frame. Recorded with `qa_gate.py waive`, which holds for the v1.1 ROM's SHA-1 alone; no scene counts as toured again, and the next build needs its tour. Extended the same day (owner) to `textcover` and `boxes`: both read the tour's logs and shots, deleted after v1.0, so v1.0's results are accepted for the same SHA-1 (`WAIVED` in `tools/release.py`); a later build needs the real logs and shots |
