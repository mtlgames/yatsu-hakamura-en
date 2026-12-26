# Playtester brief - The Village of Eight Graves (NDS)

You play the translated build turn by turn and report what a player would trip over. Play only: no edits to the repo,
no git, no subagents. Work from `H:/translation/yatsu-hakamura-en`. The moment you find an issue, append its line to
`SESSION/report.md` with your file-write tool, then return the whole report as your final message.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom build/rc_play.nds --state work/states/sNN_00_00.dst     # new session
python -X utf8 tools/skill.py play.py SESSION T256,576 --gap 90                                              # tap, wait
python -X utf8 tools/skill.py play.py SESSION T256,576 T256,576 T256,576 T256,576 --gap 150 --every 75       # several pages, sheets
python -X utf8 tools/skill.py play.py SESSION --back 2                                                       # undo
```
Each call prints PNG paths. Read them, then decide. Never read a PNG in the same batch of calls as the command that
makes it. One session dir per chapter: `work/playtest/chNN`.

## Controls and screens
- Touch only. `T<X>,<Y>` is the pixel on the 512x768 shot (bottom screen = lower half).
- The big "Next" arrows in the middle of the lower screen (about T256,576) advance the story. Small buttons along the
  bottom edge: Index, Key Phrases, Newspapers, Save, Log, Menu (open each once in your first chapter and back out;
  "Back" is at the bottom right). The buttons read Deduce, Key Phrases, Characters, Save, Log, Menu; newspapers are
  inside Menu.
- Red words in the text are key phrases. To ask about one, flick it to the top (bottom-screen coords, Y = its row):
  `"t130,Y*20" "t130,39*1" "t130,27*1" "t130,16*1" "t130,5*1" --gap 0`. A slow drag snaps back.
- Choices are tapped. Crossword puzzles and caves may appear: caves have Forward/Back/Left/Right arrows. Do not try to
  solve a whole puzzle; leave it with "Back".
- The game types text out: if a box is still filling, wait with `--wait 60`.

## Goal and budget
Play each chapter named in your dispatch from its start, reading every page you pass. Budget: your dispatch's number of
calls per chapter. Batch taps with `--every` to read many pages per call.

## Watch for
- Japanese text left on screen; garbage or missing glyphs; text clipped by or spilling out of its box or bubble; a line
  cut mid-word; an empty box where text belongs.
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't say what it does,
  a choice whose answer doesn't match the question.
- Freezes, black screens that never end, input that does nothing.
Before reporting a freeze or black screen, wait (`--wait 600`) and try other taps: many scenes have long pauses.

## Report
### Route
What you reached, calls used, last step number per session.
### Issues
Most severe first, one line each: `- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`.
Severity: blocker, text, wording. Cite the session dir. "none" if none.
### Notes
Controls learned.
