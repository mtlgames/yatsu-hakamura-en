# Graphics brief - The Village of Eight Graves (Nintendo DS)

You redraw Japanese text drawn as pictures in English for a fan patch, by writing `gfx/<group>.tsv` for `tools/gfx.py`.
Work only on the groups named in your dispatch, one at a time in the order given, each one finished before the next.
Do all the work yourself; do not dispatch subagents. Read files over ~4 KB in parts (offset/limit).

## Read first
1. The group's section below, and the rows of its files in `docs/re/graphics.md` (what the Japanese says; "(?)" readings
   must be checked at zoom).
2. The head of `tools/gfx.py` (columns, fills, options; run it with `--help`), and the finished groups `gfx/places.tsv`,
   `gfx/chapters.tsv`, `gfx/buttons_story.tsv` (first three rows).
3. `glossary.md` (names, "Interface" table: use those words exactly).

## How to work
- `python -X utf8 tools/gfx.py --dump FILE ..` writes the originals to `work/gfx/jp/`. Make zoomed views with a small PIL script in
  the scratchpad (or `python -X utf8 tools/skill.py sheet.py`) and read coordinates from them.
- One picture file often holds the same button in 4-5 states (normal, dark, pressed, disabled) that share tiles and differ in
  palette: draw only the first, clearest one. The tool prints which other pictures changed with it, and fails if two
  steps want different pixels in one tile. States that do not share tiles need their own rows.
- `python -X utf8 tools/gfx.py <group>` draws the group and prints problems; look at every sheet it writes
  (`work/gfx/<group>/sheet_NN.png`, original beside English): nothing left of the Japanese, every letter readable, art intact,
  text inside its button and centred as the original was. Zoom in on small letters.
- `close:9` takes dark handwriting or print off light paper and keeps its folds and grain (try it first there); give it several
  rectangles that follow a slanted edge, so the edge itself is not eaten. `glow=#rrggbb` lights up the paper behind dark letters.
- `near@#ink:TOL+1` cleans text off other uneven art best; plain `none` for lettering on a transparent ground; `h`/`v` for shading.
  Where a letter hid an edge of the art, copy a clean piece with `X,Y`.
- Pictures with a pen, hand or stamp over them (tutorial animations) share tiles with the plain button: draw the plain one.

## Style
| Class | font | size | ink |
|---|---|---|---|
| Buttons and small brush labels | marker | 13-15 (20 for "Next") | the original's ink colour, `aa` |
| White captions with a black edge (places, name cards) | serif | 14 (names), 12 (small line) | `#f8f8f8`, `outline=#000000:1 aa` |
| Brush headers, chapter cards, title pages | brush | 18-32 | as the original, `aa` |
| Printed newspaper headlines and mastheads | serif | as the space allows, 14+ | as the original, `aa` |
| Newspaper captions, small print, ads | serif-thin or sans-thin | 10-12 | as the original |
| Handwritten notes, letters, lists | hand | 12-16 | as the original, `aa` |
Full words: the tool condenses down to 70 %; use two lines before a smaller size, and report the shortest wording you'd
accept if it still won't fit. Never abbreviate. Text under ~9 px high that was unreadable in the Japanese may stay as
texture; list such pictures in your report.

## You may write only
`gfx/<group>.tsv` and files in `work/gfx/`. Don't edit `tools/`, `glossary.md` or another group's files; don't run the build or an
emulator; don't commit. If you need a change to the tool, describe it in your report.

## Report (your final message)
Per group: pictures done, pictures not done and why, wording you were unsure of, tool changes you need.

## Groups
### buttons_story
`01_Menu/OBJ_01_02` (keep the three rows that are there), `OBJ_01_03`, `OBJ_01_06`, `OBJ_01_07`, `OBJ_01_08`, `OBJ_01_10`.
メニュー Menu; すすむ Next; 重要語 Key Phrases; 登場人物 Characters; 履歴 Log; 重要語録 Key Quotes; 相関図 Relations; 新聞一覧 Newspapers;
捜査記録 Case Record; 設定 Settings; 推理 Deduce; 保存 Save; 質問中 Asking; 終了 End; 地図 Map; 前進 Forward; 後退 Back;
右回転 Turn Right; 左回転 Turn Left; 保存しています。電源を切らないで下さい "Saving. Do not turn off\nthe power" (with its animated dots);
保存を完了しました。 "Saved."
### buttons_other
`01_Menu/OBJ_10_10` to `OBJ_10_14`, `OBJ_10_17`, `OBJ_10_18`, `OBJ_10_19`, `OBJ_11_01`, `OBJ_15_01`; `00_Title/OBJ_05_01`, `OBJ_10_02`, `OBJ_10_05`,
`OBJ_10_10`, `OBJ_10_15`; `02_Game/OBJ_02_01`, `OBJ_02_02`.
パズルを解く Solve Puzzle; 戻る Back; 上下切替 Swap Screens; はい Yes; いいえ No; タイトルに戻る Return to Title; 続ける Continue; 終了 End;
データを初期化しタイトルに戻る Erase Data and Return to Title; タイトルへ To Title; 映像終了 End Movie; チェック Check; この場面を閉じる Close Scene;
すすむ Next; データを消す Erase Data; やめる Cancel; 決定 OK; 前回の記録場所 Last Saved At; プレイ時間 Play Time; 前回の続きから Continue;
各章のはじめから Start of a Chapter; 設定 Settings; 重要語録 Key Quotes; 相関図 Relation Chart; 新聞一覧 Newspapers; 捜査記録 Case Record;
この手帳を捨てる Discard This Casebook; 目次へ To Contents; ヨコカギ Across; タテカギ Down; 解答照合 Check Answers; 文字を消す Erase Letter;
縦書き Write Down; 横書き Write Across; 一..九 digits 1..9 (also the tiny numerals in the grid squares).
### headers
`00_Title/BG_10_01`; `01_Menu/BG_10_01`, `BG_10_05`, `BG_10_20`, `BG_10_21`, `BG_15_02`, `BG_30_01`, `BG_99_10`, `BG_99_20`, `BG_99_30`, `BG_99_50`;
`02_Game/BG_02_01`, `BG_12_01`; `Sok/Sok_bg_00_01s`.
捜査手帳 Casebook; 新聞一覧 Newspapers; dialog "Some squares are not correct.\nKeep working on the puzzle?"; クロスワードパズル集 Crossword Collection;
虫食い算演習 Worm-Eaten Arithmetic; 重要語録 Key Quotes; 捜査記録 Case Record; クロスワードパズル Crossword Puzzle; 人物相関図 Relation Chart; cave map
labels: Monkey's Seat, Tengu's Nose, Crossroads of Echoes, Fox's Den, Will-o'-the-Wisp Pool, Dragon's Jaws.
### namecards
`Sfx/Sfx_50` to `Sfx_77` and `Sfx_79` to `Sfx_82`: white captions, a small line for the role (if there is one) and the name in one or two
lines; no phonetic reading. Roles: 探偵 Detective -> "Private Detective" if it fits, 警部 Inspector, 刑事 Detective, 辰弥の大伯母 Tatsuya's
Great-Aunt, 田治見家当主 Head of the Tajimis, 辰弥の姉 Tatsuya's Sister, 医師 Doctor, 辰弥の従兄弟 Tatsuya's Cousin, 慎太郎の妹 Shintaro's Sister, 女中 Maid,
博労 Cattle Trader, 西屋当主 Head of the House of the West, 弁護士 Lawyer, 西屋若者頭 Foreman, House of the West, 牛方 Cattle Drover, 濃茶の尼 The
Koicha Nun, 慶勝院の尼 Nun of Keisho-in, 蓮光寺の和尚 Abbot of Renko-ji, 麻呂尾寺の住持 Head Priest of Maroo-ji, 長英の名代 Choei's Deputy, 庄屋
Village Headman, 辰弥の母 Tatsuya's Mother. 信 is "Shin", 田治見おさき/おきさ "Okisa Tajimi", 久野の妻 "Kuno's Wife". Full names, given name first.
### nameplates
`Sok/Sok_0_01_1` .. `Sok_3_15_1` (all `Sok_*_1` files; three pictures each, normal / marked / other): cyan plate 64x32, name in serif 12-13 on
two lines ("Kosuke\nKindaichi"); (刑事) -> "Detective\nSawai", 久野（妻） -> "Kuno's\nWife", お島 "Oshima", 店員 "Shop\nClerk". Names from the glossary.
### ads
`News/Copy_04` to `Copy_47`, `Copy_59` with Japanese (see the survey): period newspaper ads and weather boxes. Translate headline and brand; small
unreadable body text may become short English filler in the sense of the ad. 1948 tone. 天気予報 Weather, 朝 AM, 昼 Noon, 晩 PM, 晴 Fair, 曇 Cloudy.
`Copy_15` is a masthead (夕刊 昭日新聞 "Shonichi Shimbun - Evening Edition"), `Copy_34` the missing-person notice: "Missing Person: Tatsuya Terada, eldest son of
Torazo Terada ... Suwa Law Office, 4th floor, Nitto Building, 3-chome, Kitanagasa-dori".
### headlines
`News/News_*_2` (headline, date and issue number, small ads) and `News/News_*_3`, `News_13_01_4` (photo captions). Headlines must read exactly as in
`script/Param/NewsPaperData.json` where the same one is there. Dates: "June 6, 1948 - No. 19152". Vertical headlines become horizontal inside the same
picture, in as many lines as needed; use `rotate` only where the picture is a thin vertical strip.
### documents
`Event_4/Event_4_04_0`, `_04_s`, `_27_0` to `_31_0`, `_30_s`; `Event_8/Event_8_14_0`, `_15_0`, `_18_0`; `Cut_1/Cut_1_30_13`, `_16`, `_17`, `_23` and the other `Cut_1_30_*` with
writing (folder name: see `python -X utf8 tools/gfx_sheet.py` labels / the ROM path in `work/tmp/gfxinfo.txt`); `Event_1/Event_1_11_0`, `_11_s`, `_13_0`; `Event_2/Event_2_14_0`;
`Event_8/Event_8_08_0`, `_13_0`. The murder list, handwritten in pairs, keep the red strokes: "Twin Cedars: Koume's Cedar / Kotake's Cedar"; "Cattle
Traders: Ushimatsu Ikawa / Kichizo Kataoka"; "Rich Men: House of the East, Hisaya Tajimi / House of the West, Sokichi Nomura"; "Priests: Choei of
Maroo-ji / Kozen of Renko-ji"; "Nuns: Myoren of Koicha / Baiko of Bankachi"; "Doctors: Tsunemi Kuno / Shuhei Arai"; "Twins: Koume / Kotake" (check
who stands where, and who is struck out, at zoom). Letters that are only texture may stay.
### signs
In-world signs on backgrounds: `40_BG` to `45_BG` files named `BG_*` in the survey, `Event_l/Event_l_021*`, `Event_2/Event_2_15_0`. 諏訪法律事務所 Suwa Law
Office, 阪急電車のりば Hankyu Line, コーリ "Ice". Hanging scrolls and temple plaques stay Japanese: they are calligraphy, not information.
### tutorial
The crossword, arithmetic and chart tutorials: pre-drawn screens that must look like the finished English screens. Copy the words, font,
size and ink of the buttons and headers from `gfx/buttons_other.tsv` (Game/OBJ_02_01, OBJ_02_02) and `gfx/headers.tsv`: "Crossword Puzzle",
"Down", "Across", "Check Answers", "Write Down" / "Write Across", "Erase Letter", "Back", "Swap Screens", "Worm-Eaten Arithmetic" (use the
wording those files really have). `work/qa/cw/game_01+.png` shows the real English crossword screen.
Files: `Event_l/Event_l_070u .. 075u`, `070d .. 075d`, `100u/d`, `101u/d`, `090u`, `090d`, `091u`, `091d`; `Sfx/Sfx_203, 208, 225, 226, 231, 232, 233`.
The narration (`script/Scenario/s91/s91_00_93.json`) and the pictures must agree. The English example puzzle has the same black squares:

    N # E R A      column 1 down NYLON, row 2 across YOYO, last column rows 3-5 down TOY (first written wrongly as TOP)
    Y O Y O #      numbered squares: 1 = row 4 col 2 (H), 2 = row 1 col 5 (A), 3 = row 5 col 3 (T); answer HAT
    L # E A T      070d, 071d: empty; 072d: column 1 reads N I L O N (his mistake); 073d: N Y L O N; 074d: also YOYO in row 2
    O H # D O      075d: everything filled in; 075u: answer boxes H A T
    N E T # Y      number marks 一二三 become 1 2 3 everywhere, letters in `sans-thin` or `hand`, as large as the kana were

Clues: Down (正真○○○○○ in 070u-073u and Sfx_203) "What a lady's stockings are made of"; Across (昭和初期に流行した玩具…, 073u, 074u, Sfx_203) "A toy that
can walk the dog"; Down in 074u (ダイナマイトの発明者) "It runs from town to town and never moves" (ROAD); Down in 075u (これがいるから貰い手がいる) "A child's New Year gift" (fits TOP and TOY).
Sprites, one Japanese character each: シ -> N, ュ -> I, ヨ -> Y, ー -> O, バ -> P, テ -> Y; the writing animation of シ in Sfx_226 becomes N, drawn
stroke by stroke in the same number of steps. 遠縁 "Distant Kin", 依頼 "Hires", name plates as in `gfx/nameplates.tsv`, 人物相関図 as in `gfx/headers.tsv`.
### newspages
The page art of the newspapers. The English body text is horizontal and is drawn by the game into the boxes of `tools/newspaper.tsv`;
`python -X utf8 tools/newspaper.py 01 02 ..` draws the boxes over each page to `work/tmp/paper_XX.png`.
1. Pages `News/News_1_01, 1_04, 2_01, 3_01, 11_01, 12_01, 13_01, 21_01, 22_01, 23_01` (528x784; scattered blocks at the bottom or in odd places
   are tiles of other parts, leave them): masthead, date ("July 15, 1948" with "No. 20070"), price line ("48 yen a month, 1.50 yen a
   copy": use the real figures), weather box ("Weather" / "Morning" "Noon" "Evening"), "Today's Events" (出来事), "Puzzle Corner" (パズル通信), "Worm-Eaten
   Arithmetic", "Crossword Puzzle" and so on. Take mastheads and weather wording from `gfx/headlines.tsv` and `gfx/ads.tsv`, which already
   drew the same words. Paper names (`glossary.md`): 報日新聞 Honichi Shimbun, 山陽日報 Sanyo Nippo, 吉備新報 Kibi Shimpo, 昭日新聞 Shonichi Shimbun.
   Then make the art fit the boxes: rule lines, frames and vertical ornaments that cross a box are cleaned or moved (see "Notes from the
   marker tour" at the end of `docs/re/graphics.md`). A page may use at most 1024 different tiles: reuse plain paper.
   Vertical text that cannot be horizontal in its space may use `rotate`.
2. Thumbnails `News/News_*_s` (112x168): the whole page as a miniature on the lower screen. Draw the masthead, the big headline and
   the side headline in English (wording from `gfx/headlines.tsv` and `script/Msg/News/*.json` string 110); vertical body lines that are only
   texture may stay.
3. Tutorial newspaper: `Event_l/Event_l_060u, 060d, 061u, 061d, 062u, 062d, 080u, 080d`. Buttons as in `gfx/buttons_story.tsv`; page and puzzle texts from
   the matching English strings (`grep` the Japanese in `script/Msg/News/news_13_01.json` and the crossword intro strings), horizontal, short
   enough to read; the example grid stays.
### misc
Everything small that is left: `python -X utf8 tools/survey.py` lists it; do every row except Event_l_060-101, Sfx_203/208/226/231-233, News_*,
OBJ_10_00 / OBJ_10_01_l / OBJ_10_03 (3D textures) and Sok_bg_01. That is: grade stamps 優 "A" and 良 "B" (all sizes: one bold letter inside the same
wreath, in `serif`); `Menu/OBJ_10_01, 10_20, 15_02, 20_01, 30_02`, `Title/OBJ_10_00, 10_01, BG_01_00`, `Event_0/Event_0_00_0` (title logo: "The Village of" small, "Eight
Graves" large, `brush`, in the logo's own colours; ©横溝正史 "© Seishi Yokomizo"), `Game/OBJ_02_03 .. 06`, `game_11_1 ..` (clue numbers), `Clear_01`, `Clear_05`, `Sfx_204,
205, 224, 225`, `Sok/Sok_bg_00_01` (large 人物相関図, like the small one `Sok_bg_00_01s` in `gfx/headers.tsv`; add it to the survey list in your report), `Event_l_021`
(station signs: "Osaka", "Hankyu Line"), `BG_7_01`, `BG_0_19`, `Event_2_15`, `Cut_1_30_*`, thumbnails `Event_1_11_s`, `Event_4_04_s`, `Event_4_30_s` (smaller, dark copies
of the pictures in `gfx/documents.tsv`). Look at each at zoom 3+. When a picture holds no readable Japanese, or is calligraphy on a plaque or
scroll, don't draw it: list it in your report as `NAME kept: reason` (one line each), so the survey can say so.
