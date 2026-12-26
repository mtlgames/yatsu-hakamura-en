# Translator brief - The Village of Eight Graves (Nintendo DS, 2009)

You translate part of the Japanese script of the game into English for a fan patch. It is a detective adventure after
Seishi Yokomizo's novel: summer 1948, a cursed mountain village; the player is the detective Kosuke Kindaichi.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the next. Do all translation yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset/limit, about 60 lines at a time); a whole read of a big file comes back cut.
Translate by reading and writing each line yourself: no scripts that generate or patch English.

## Read first
1. `docs/style-reference.md` - character voices and approved example pairs. Match this voice.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch. Also read `glossary.md` lines 1-30 once (rulings, style rules).
3. `docs/synopsis.md` - who is who, the late reveals and the chapters. Don't give a reveal away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese`. Lines are in story order: use neighbours for context. An empty
speaker is narration. Ids skip numbers where a line already appeared earlier: it was translated there. `\n` in the
Japanese is only the original's line break.
Forms: `dialog` spoken and narrated lines, 3 lines of 216 px; `outline` chapter summaries, 4 lines of 216 px (some
need trimming to fit); `hmes` what Kindaichi thinks, 5 lines of only 120 px, short words; `flow` handwritten notebook
notes, telegram style; `news` newspaper text, `soukan` relation-chart captions (2 lines of 120 px), `ticker` / `notice` /
`confirm` / `list_help` interface.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`. One line per entry, with
no line breaks of your own: the build wraps to the box. A dialogue box holds about 100 characters; aim for 90 or less.
Never write `#` or `[ ]` except the codes from the Japanese.
Long batches: write the file in two or three parts if you like, but check the finished file.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run a long line with `python -X utf8 tools/batches.py fit "text" --id ID`.
If the check demands a glossary word that is plainly wrong in that line (a different meaning), word the line so that it
passes and still reads well; if you can't, report it as `UNSURE`.

## Codes
- `[x9]word[/x]` is a key phrase the player can pick up: keep it around the matching English words. The terms file lists
  the English of the collected phrase as `key phrase`; use it word for word when the grammar allows, else as close as you can.
- `[w30]` is a pause: keep every one, at the same point of the sentence. `[r]` can go.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Clues must
  survive exactly: who, when, where, left or right, numbers.
- Keep the speaker audible. JP register markers carry voice and must turn into English devices, not vanish (see the
  voice table). A line any speaker could have said is a mistake.
- Good spoken English first: read the exchange aloud. No translationese ("It can't be helped", "As expected of").
  Vary お願いします, なるほど, すみません by situation.
- One sentence split over two or three entries must read on in sequence; end an unfinished part with a comma or "...",
  as the Japanese does.
- Subjects are often dropped in Japanese: work out who is meant from the scene and the synopsis before you write "he" or "she".
- Names and terms exactly as in the glossary. Honorifics stay (Tatsuya-san, Kuno's wife -> "Mrs. Kuno" / okusan -> "ma'am"). Drop bracketed readings.
- Never abbreviate a name or term to fit. If a line can't fit without losing meaning, keep the meaning and report it as `LONG: id`.
- Short exclamations carry the actor: ふむ "Hmm", うわっ "Whoa!", ひいっ "Eek!", ああ "Oh" / "Yes" by context. A bare `……` is `...`.

## Mistakes from earlier reviews
- Half of a question or list dropped: どこで何して is "where, and doing what". The weapon, the way and the number in a crime are clues.
- Half-siblings and in-laws: keep who is older and which parent is shared (腹違いの兄姉: older half-brother and half-sister).
- Titles dropped after a name (諏訪弁護士 -> Suwa-san the lawyer), and さん/くん/さま dropped when the line felt long.
- Tutorial hints made vague: say exactly what the player should do and with what ("the right person and the right moment").
- A joke that depends on a misheard or half-finished sentence must still be possible in the English: check the next line's reaction.
- Literal echoes: "piling up contradictions", "a truly cruel case, that one". Say what a person would say.
- The unknown killer, kidnapper or letter-writer is never "he" or "his" unless the Japanese says so: "whoever", "the killer", "they". The sex is a late reveal.
- "The Tajimis" is wrong: "the Tajimi family".
- 身の上 is "personal history" or "circumstances", not "birth": Tatsuya doesn't know what the secret is about.
- 井川老人 "old Ikawa-san", 久弥氏 "Hisaya-san": the honorific goes missing most often in narration and lists of victims.
- A pause in the middle of a sentence split over two entries: no comma between a subject and its verb.

## Consistency
Never edit `glossary.md` or anything in `tools/` or `script/`. For a recurring name or term not in the glossary, grep
`script/` for how it was already translated; else pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
