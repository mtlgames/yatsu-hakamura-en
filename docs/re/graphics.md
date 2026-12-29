# Graphics-text survey

Static sweep of every 2D file and 3D texture (`python -X utf8 tools/gfx_sheet.py <GameData folder>..` -> `work/sweep/`), read by eye at 1:1.
Readings marked (?) / "illegible" must be re-read at zoom before redrawing. Each `.blz` is LZ10(NARC) of NCGR/NCLR/NCER/NSCR.
All files are under `GameData.narc` in the folder named by the prefix (`OBJ_*`/`BG_*` in the section's folder).

## Outside the sweep sheets
| source | Japanese | what |
|---|---|---|
| Movie/opening.mods | 原作 横溝正史 | credit in the intro movie, frames 156 to 304 | done: tools/movie.py |
| Movie/opening.mods | 八つ墓村 | title logo flying in, frame 1623 to the end (missed by the survey, found by phase-8 QA) | done: tools/movie.py |
| Movie/ending.mods | scrolling staff credits, 2m11s | ending movie; D3 says English: needs an encoder or a replacement screen | done: tools/movie.py, script/credits.txt |
| Title/OBJ_10_00*.nsbmd, OBJ_10_01_l.nsbmd | 捜査手帳 (+ small author line), 目次 | 3D textures: title-screen notebook | done: gfx/textures.tsv |
| Title/OBJ_10_03.nsbmd | 未使用 | label on an empty save notebook ("Empty"), shown on the save-select screen | done: gfx/textures.tsv |
| Dungeon/*.ns* , Gion, Cut_0 | none | kept: no text |

## Menus, title, puzzles, name plates

| file | Japanese text (all distinct strings in that file) | what it is |
|---|---|---|
| **00_Title** BG_01_00 | 八つ墓村 ; ©横溝正史 | title logo, copyright |
| Title BG_10_01 | 捜査手帳 | notebook screen header |
| Title OBJ_05_01 | すすむ | button |
| Title OBJ_10_00 | 名前入力スペース ; 捜査手帳 ; small author line under it (illegible) | name-entry placeholder, notebook cover |
| Title OBJ_10_01 | 目次 | notebook page header |
| Title OBJ_10_02 | データを消す ; やめる | buttons |
| Title OBJ_10_05 | 決定 | button (other frames are icons) |
| Title OBJ_10_10 | 前回の記録場所 ; プレイ時間 | save-info panel labels |
| Title OBJ_10_15 | 前回の続きから ; 各章のはじめから ; 設定 ; 重要語録 ; 相関図 ; 新聞一覧 ; 捜査記録 ; この手帳を捨てる ; 目次へ | notebook menu labels |
| **01_Menu** BG_10_01 | 新聞一覧 | header |
| Menu BG_10_05 | 正解していないマスがあります ; パズルを続けますか？ | dialog text |
| Menu BG_10_20 | クロスワードパズル集 ; クロスワードパズル (small, on pictured sheet) | header, art |
| Menu BG_10_21 | 虫食い算演習 | header |
| Menu BG_15_02 | 重要語録 | header |
| Menu BG_30_01 | 捜査記録 | header |
| Menu BG_99_10 | 天狗の鼻 ; 猿の腰掛 | cave map labels |
| Menu BG_99_20 | 木霊の辻 ; 天狗の鼻 | cave map labels |
| Menu BG_99_30 | 狐の穴 ; 鬼火の淵 | cave map labels |
| Menu BG_99_50 | 狐の穴 ; 竜の顎 | cave map labels |
| Menu OBJ_01_02 | メニュー ; すすむ ; 重要語 ; 登場人物 ; 履歴 ; 重要語録 ; 相関図 ; 新聞一覧 ; 捜査記録 ; 設定 ; 推理 ; 保存 | buttons |
| Menu OBJ_01_03 | 質問中 | "questioning" indicator |
| Menu OBJ_01_06 | 保存しています。電源を切らないで下さい ; 保存を完了しました。 | save messages (animated dots) |
| Menu OBJ_01_07 | すすむ ; 終了 | buttons |
| Menu OBJ_01_08 | すすむ ; 終了 | buttons |
| Menu OBJ_01_10 | すすむ ; 地図 ; 保存 ; 前進 ; 右回転 ; 左回転 ; 後退 ; メニュー | cave navigation buttons |
| Menu OBJ_10_01 | 山陽日報 ; 吉備新報 ; 報日新聞 ; クロスワードパズル集 ; 虫食い算演習 ; パズル続きから ; 良 ; 優 ; 済 | newspaper and puzzle banners, stamps |
| Menu OBJ_10_02 | tiny newspaper mastheads (illegible) | scroll-tutorial miniatures |
| Menu OBJ_10_10 | パズルを解く | button |
| Menu OBJ_10_11 | 戻る | button |
| Menu OBJ_10_12 | 上下切替 | button |
| Menu OBJ_10_13 | パズルを解く | button |
| Menu OBJ_10_14 | はい ; いいえ ; タイトルに戻る ; 続ける ; 終了 | dialog buttons |
| Menu OBJ_10_17 | データを初期化しタイトルに戻る | button |
| Menu OBJ_10_18 | タイトルへ | button |
| Menu OBJ_10_19 | 映像終了 | button |
| Menu OBJ_10_20 | 優 ; 良 | grade marks on list rows |
| Menu OBJ_11_01 | チェック | checkbox button |
| Menu OBJ_15_01 | この場面を閉じる | button |
| Menu OBJ_15_02 | 日東ビル ; 寺田辰弥 ; 諏訪法律事務所 ; 野村荘吉 ; 第一章 ; 発言者 金田一耕助 ; 発言者 店員 ; 発言者 諏訪 | keyword-list tutorial miniatures; tiles of their own: the panels, two half panels while it scrolls (images 3, 5, 10, 12), the highlighted panel under the pen (14) |
| Menu OBJ_20_01 | 明るさ ; 音量 (?) ; 効果音 (?) ; 文字速度 (?) ; ステレオ ; モノラル ; 初期状態に戻す | settings labels, black silhouettes (verify at zoom) | done: gfx/settings.tsv |
| Menu OBJ_30_02 | この場面から履歴を再開しますか？ (?) ; はい/いいえ (?) ; tiny headers (illegible) | log-screen tutorial miniatures | kept: the dialog is under the pen in every frame, headers illegible |
| **02_Game** BG_02_01 | クロスワードパズル | header |
| Game BG_12_01 | 虫食い算 | header |
| Game OBJ_02_01 | ヨコカギ ; タテカギ ; tiny numerals in tiles (一 to 九, partly legible) | clue panel headers, grid numbers |
| Game OBJ_02_02 | 戻る ; 解答照合 ; 文字を消す ; 縦書き ; 横書き ; はい ; いいえ ; 一 二 三 四 五 六 七 八 九 | puzzle buttons, numerals |
| Game OBJ_02_03 | 優 | grade stamp |
| Game OBJ_02_04 | 良 | grade stamp |
| Game OBJ_02_05 | 優 | small grade stamp |
| Game OBJ_02_06 | 良 | small grade stamp |
| Sok_0_01_1 | きんだいち こうすけ 金田一耕助 | name plate (relation chart) |
| Sok_0_02_1 | てらだ たつや 寺田辰弥 | name plate |
| Sok_0_03_1 | いそかわ つねじろう 磯川常次郎 | name plate |
| Sok_0_04_1 | さわい 沢井（刑事） | name plate |
| Sok_0_05_1 | かわせ 川瀬（刑事） | name plate |
| Sok_1_01_1 | たじみ こたけ 田治見小竹 | name plate |
| Sok_1_02_1 | たじみ こうめ 田治見小梅 | name plate |
| Sok_1_03_1 | たじみ ひさや 田治見久弥 | name plate |
| Sok_1_04_1 | たじみ はるよ 田治見春代 | name plate |
| Sok_1_05_1 | くの つねみ 久野恒実 | name plate |
| Sok_1_06_1 | さとむら しんたろう 里村慎太郎 | name plate |
| Sok_1_07_1 | さとむら のりこ 里村典子 | name plate |
| Sok_1_08_1 | しま お島 | name plate |
| Sok_1_09_1 | いかわ うしまつ 井川丑松 | name plate |
| Sok_1_10_1 | くの 久野（妻） | name plate |
| Sok_2_01_1 | もり みやこ 森美也子 | name plate |
| Sok_2_02_1 | のむら そうきち 野村荘吉 | name plate |
| Sok_2_03_1 | かたおか きちぞう 片岡吉蔵 | name plate |
| Sok_2_04_1 | すわ 諏訪 | name plate |
| Sok_2_05_1 | しゅう 周 | name plate |
| Sok_2_06_1 | てつ 鉄 | name plate |
| Sok_2_07_1 | しん 信 | name plate |
| Sok_3_01_1 | みょうれん 妙蓮 | name plate |
| Sok_3_02_1 | ばいこう 梅幸 | name plate |
| Sok_3_03_1 | こうぜん 洪禅 | name plate |
| Sok_3_04_1 | ちょうえい 長英 | name plate |
| Sok_3_05_1 | えいせん 英泉 | name plate |
| Sok_3_06_1 | あらい しゅうへい 新居修平 | name plate |
| Sok_3_07_1 | てんいん 店員 | name plate |
| Sok_3_08_1 | たじみ しょうざえもん 田治見庄左衛門 | name plate |
| Sok_3_09_1 | たじみ ようぞう 田治見要蔵 | name plate |
| Sok_3_10_1 | たじみ 田治見おきさ | name plate |
| Sok_3_11_1 | いかわ つるこ 井川鶴子 | name plate |
| Sok_3_12_1 | かめい よういち 亀井陽一 | name plate |
| Sok_3_13_1 | てらだ とらぞう 寺田虎造 | name plate |
| Sok_3_14_1 | さとむら しゅうじ 里村修二 | name plate |
| Sok_3_15_1 | たつお 達雄 | name plate |
| Sok_bg_00_01s | 人物相関図 | relation-chart seal header |
| Sok_bg_01_00 .. _48 | 夫婦, 妾, 妻, 息子, 娘, 妹, 親戚, 子孫, 主治医... ; group names 田治見家, 久野家, 里村家... | **missed by the static sweep.** The big relation chart: 4bpp tiles and palette in _00 (1024 tiles, 631 used), and 49 tilemaps (`.NSCR`, header says 1144x904 px; the entry order is not row by row, unknown). The game merges the map of each link found into one (0x2077CD0: non-zero entries win) | done: tools/chart.py, gfx/chart/labels.tsv |

Sheets read: 00_Title_00, 01_Menu_00 to 04, 02_Game_00, Sok_00 to 02, Font_00, test_00 (no Japanese in the last two or Sok_02). (?) and illegible = read at sheet scale only; open source PNGs to confirm.

## Backgrounds, characters, events

| file | Japanese text | what it is |
|---|---|---|
| BG_0_11_0 | none legible | not counted: household clutter, no readable text | kept: no readable text |
| BG_0_19_0 | small writing on sack and tub, illegible | in-world labels | kept: illegible marks on sack and tub |
| BG_0_20_0 | 3 large brush characters, possibly 不点画 (uncertain) | in-world hanging scroll | kept: calligraphy on a scroll |
| BG_3_03_0 | horizontal brush characters, illegible at this size | in-world framed plaque over room | kept: calligraphy on a plaque |
| BG_3_21_0 | same plaque, tilted, illegible | in-world plaque, ransacked room | kept: calligraphy on a plaque |
| BG_3_12_0 | 無量寿 (reading uncertain, right to left) | in-world framed plaque | kept: calligraphy on a plaque |
| BG_7_01_0 | コーリ, plus other small sign lettering | in-world shop signs |
| BG_8_02_0 | 諏訪法律事務所 | in-world sign on building (Suwa law office) |
| Event_0_00_0 | 八つ墓村 | title logo |
| Event_1_00_0 | 第一章 尋ね人 | chapter card |
| Event_2_00_0 | 第二章 疑惑の人 | chapter card |
| Event_3_00_0 | 第三章 八つ墓明神 | chapter card |
| Event_4_00_0 | 第四章 四番目の犠牲者 | chapter card |
| Event_5_00_0 | 第五章 鎧の中 | chapter card |
| Event_6_00_0 | 第六章 春代の激情 | chapter card |
| Event_7_00_0 | 第七章 木霊(こだま)の辻の恐怖 | chapter card with furigana |
| Event_8_00_0 | 第八章 絶体絶命 | chapter card |
| Event_1_11_0, Event_1_11_s | vertical handwriting, illegible at this size | letter (_s is a darkened thumbnail) | done: gfx/documents.tsv; the dark thumbnail _s is unreadable and stays |
| Event_1_13_0 | small labels and notes, illegible | hand-drawn cave map/document | kept: illegible map notes |
| Event_2_14_0 | same labels, illegible | same map, faded flashback | kept: illegible map notes |
| Event_2_15_0 | small street signs, illegible | in-world signs behind couple | kept: illegible street signs |
| Event_4_04_0, Event_4_04_s | paired list: 双児杉, 博労, 分限者, 坊主, 尼, each with two names, some struck in red (names need full-res check) | murder list document | done: gfx/documents.tsv; the dark thumbnail _s is unreadable and stays |
| Event_4_27_0 | 双児杉, two tree names | list excerpt over two cedars |
| Event_4_28_0 | 博労, 井川丑松, 片岡吉蔵 (approx.) | list excerpt with two portraits |
| Event_4_29_0 | 分限者, two names including 野村荘吉 (approx.) | list excerpt with two portraits |
| Event_4_30_0, Event_4_30_s | 坊主, two temple priests' names (approx.) | list excerpt with two portraits | done: gfx/documents.tsv; the dark thumbnail _s is unreadable and stays |
| Event_4_31_0 | 尼, two nuns' names including 濃茶の尼 (approx.) | list excerpt with two portraits |
| Event_8_08_0 | dense vertical handwriting, illegible | written pages/manuscript | kept: illegible handwriting |
| Event_8_13_0 | small writing on paper slip, illegible | tag on an object | kept: illegible handwriting |
| Event_8_14_0 | 双児, 小梅様, 小竹様 (approx.) | list strip between twins |
| Event_8_15_0 | 医者, two doctors' names including 新居修平 (approx.) | list strip between two men |
| Event_8_18_0 | 坊主, two names (approx.) | list strip between two priests |
| Event_l_021, Event_l_021u, Event_l_021d | 阪急電車のりば, 大阪…電車のりば vertical signs, 大阪… top sign (partly illegible; u/d are halves) | in-world Osaka station building signs |
| Event_l_060u, Event_l_062d | 新聞, 6月6日, 第19152号, 報日新聞, 新聞定価 1ヶ月45円 1部売り1円50銭, 繊維業界, 生糸、綿製品の…, article body (060u goes on for 232 px below its map, drawn from the tiles after the map's, and seen when the page scrolls); 062d adds 上下切替, パズルを解く, 戻る | newspaper close-up with buttons |
| Event_l_060d, Event_l_061d, Event_l_080d | newspaper page headlines (生糸、綿製品の苦戦続く etc.); 上下切替, パズルを解く, 戻る | newspaper view with buttons |
| Event_l_062u | same newspaper headlines | newspaper view, no buttons |
| Event_l_061u | クロスワードパズル; 言葉を埋めて下さい。数字が付けられたマスを順番に読めば、パズルの答えが判明します。 | newspaper puzzle box |
| Event_l_080u | 判じ物, クロスワードパズル; 好評クロスワードパズルコーナー。数字で指定された白いマスへ文字を入れ、作られる言葉を答えてください。 | newspaper puzzle column |
| Event_l_070d, Event_l_071d | 解答照合, 縦書き, 横書き, 文字を消す, 戻る, 一二三 cell marks | crossword input screen |
| Event_l_072d | as above, grid filled シュウメイ | crossword input screen |
| Event_l_073d | as above, シ ヨ ウ メ イ | crossword input screen |
| Event_l_074d | as above, シ, ヨーヨー, ウ, メ, イ | crossword input screen |
| Event_l_075d | as above, full grid: シ/チノケ/ヨーヨー/ウ/コベヤ/メジ/ルリ/イコンテ | crossword solved grid; puzzle depends on kana |
| Event_l_070u, Event_l_071u, Event_l_072u | クロスワードパズル, 一二三, タテカギ, ヨコカギ, 正真〇〇〇〇〇 | crossword clue screen |
| Event_l_073u | same headings; 正真〇〇〇〇〇; 昭和初期に流行した玩具 犬の散歩という妙技あり | crossword clue screen |
| Event_l_074u | same headings; ダイナマイトの発明者; 昭和初期に流行した玩具 犬の散歩という妙技あり | crossword clue screen |
| Event_l_075u | same headings, ジケン; これがいるから貰い手がいる | crossword clue and answer screen |
| Event_l_090u, Event_l_091d | 人物相関図; 091d adds 上下切替, 戻る | character relationship chart overview |
| Event_l_090d, Event_l_091u | 遠縁, 依頼, 金田一耕助(きんだいちこうすけ), 諏訪(すわ) | relationship chart name plates |
| Event_l_100d, Event_l_101d | 解答照合, 文字を消す, 戻る | arithmetic puzzle input screen |
| Event_l_100u, Event_l_101u | 虫食い算 | arithmetic puzzle title |

Sheets read: 40_BG_00, 41_BG_00, 41_BG_01, 42_BG_00, 43_BG_00, 44_BG_00, 45_BG_00, Chara_0_00-03, Chara_1_00-02, Chara_2_00-02, Chara_3_00, Event_0_00 to Event_8_01, Event_l_00-03 (all in `H:\translation\yatsu-hakamura-en\work\sweep`; Chara: no text found, though Chara_2_07 has an unreadable shirt mark; small or "approx." readings not verified at full resolution; dark Event `_s` thumbnails not checked for text).

## Newspapers, location/name cards, cut-ins

| file | Japanese text | what it is |
|---|---|---|
| Cut_1_30_01 | unreadable | printed slip or envelope | kept: illegible |
| Cut_1_30_02 | unreadable embroidered characters | amulet pouch | kept: embroidery on an amulet |
| Cut_1_30_03, _11 | small map labels, unreadable | cave maze map | kept: illegible map notes |
| Cut_1_30_05 | handwritten letter, mostly unreadable (「二十六年」「八つ墓村」(?)) | letter |
| Cut_1_30_06 | faint vertical writing behind face, unreadable | possible background writing | kept: illegible |
| Cut_1_30_10 | handwritten body paragraph, mostly unreadable | letter |
| Cut_1_30_13 | 双児 / 小竹様(?) / 小梅様 | torn memo, one name struck in red |
| Cut_1_30_14 | handwritten body, unreadable; 岡山 (?) | letters | kept: handwriting as texture |
| Cut_1_30_16 | 医者 / 久野恒実(?) / 新居修平 | torn memo |
| Cut_1_30_17 | 杉 (小梅様の杉 / 小竹様の杉(?)), 博労 (井川丑松 / 片岡吉蔵), 分限者, 坊主, 尼 (濃茶の尼…); partly unreadable | paired-name victim list |
| Cut_1_30_23 | 八つ墓村 未解決 | red-on-black label |
| Clear_01 | 優 / 良 | grade stamps |
| Clear_05 | unreadable fragment | stamp fragment | kept: 8x8 fragment of a stamp |
| Copy_04, _17, _20, _21, _23, _25, _38, _39, _40 | 天気予報 [朝][昼][晩] 晴/曇 | weather forecast boxes |
| Copy_06 | ゲーム用品の会; 青木屋; small body | ad |
| Copy_09 | ドリームカー; バラの花香油; small body | ad |
| Copy_10 | せきに…; 鎮咳袪痰剤 バグサン; 株式会社 丹平商会 | medicine ad |
| Copy_15 | 夕刊 昭日新聞 | masthead |
| Copy_18 | 電流計 電圧計; 佐々木工場; 横田電業株式会社(?); small body | ad |
| Copy_19 | 新二の工具; 各種ビス ボルト ナット挽物; 東部金属挽物工業協議会(?) | ad |
| Copy_22 | 最後の舞踏会; 赤い蛾(?); body | book or film ad |
| Copy_24 | 八人目の淑女; 幽霊島; body | book ad |
| Copy_26 | 帽子とネクタイ(?); 新宿 助商会; prices | shop ad |
| Copy_29 | 花嫁の悲劇; 鹿を食った連中; body | film ad |
| Copy_30 | かぜねつに 丸リブヘン(?); 二丹 | medicine ad |
| Copy_31 | 天拝印 硯 墨 文鎮(?); 富士の山和堂(?); ひび しもやけ あかぎれに ムスタム | ads |
| Copy_32 | づつうに スッキリ; 林小製薬株式会社 | medicine ad |
| Copy_33 | 新型ラジオ; 冬の工作; 子供の科学; 無線と実験(?); 学生の科学(?); 農耕と園芸; 光文堂新光社 | magazine ad |
| Copy_34 | 尋ね人; body paragraph (寺田虎造の長男 寺田辰弥…) | missing-person notice |
| Copy_35 | 栄養…疲労に …ビタミン錠 (partly unreadable) | medicine ad |
| Copy_37 | 農業に 船舶に ス 須藤マグネトー; body | ad |
| Copy_41 | 小学講義録; 老人の世界; body | book ad |
| Copy_42 | ジャッキ; 白井産業株式会社; body | ad |
| Copy_43 | 低蛋白血症に! ニクロン | medicine ad |
| Copy_44 | 純良アラビヤ ゴリラ糊 | glue ad |
| Copy_45 | 日本最高のスタッフに依る ジャズカルメン; 東劇; cast body | theatre ad |
| Copy_46 | カメラ 月光堂; 銅真鍮; 新書画美術品; 小川商店 | ads |
| Copy_47 | オール日本 既製服展示会; 丸大 犬川; small body | ad |
| Copy_59 | ツバキ歯磨; 家庭器物は 山陽アルミ | ads |
| News_11_01 | 報日新聞; 新聞定価 1ヶ月45円 1部売り1円50銭; 情報手帳; 懸賞パズル; クロスワードパズル | newspaper page template |
| News_12_01, News_13_01 | same as News_11_01 | newspaper page templates |
| News_11_01_2 | 福井県で大地震; 開店 2月17日 … コウヅレミシン(?) 報日銀行; 7月1日 第19189号 | headline, ad, date |
| News_11_01_3 | 被災地の状況 | photo caption |
| News_11_01_s | side headline 死傷者多数、痛ましい惨状(?) | page thumbnail, body unreadable |
| News_11_02_2 | 福井地震、深い傷跡; イトダーランプ(?); 7月3日 第19191号 | headline, ad, date |
| News_11_02_3 | 焼け跡となった福井市の惨状 | photo caption |
| News_11_02_s | side headline 被害拡大、水害の危険も(?) | page thumbnail |
| News_11_03_2 | 犬神佐兵衛氏死去○; 朝 昼 晩; 11月17日 第12345号 | headline, weather labels, date |
| News_11_03_3 | 死んだ犬神佐兵衛氏 | photo caption |
| News_11_03_s | 那須タイムス; 犬神財閥の創始者; 犬神佐兵衛氏死去 | page thumbnail |
| News_12_01_2 | ソ連、ベルリンを封鎖; 太宰治氏自殺; 宿・時刻表 ad (small text); 6月25日 第618号 | headlines, ad, date |
| News_12_01_3 | 封鎖された西ベルリン | photo caption |
| News_12_01_s | 孤立した西ベルリン | page thumbnail |
| News_12_02_2 | 食糧局でもスト; 結果は良好?; 暮れの大売出し 羽子板 ad; 7月16日 第19204号 | headlines, ad, date |
| News_12_02_3 | ストにより静まりかえった庁舎 | photo caption |
| News_12_02_s | side headline 職員ゼネストの限界(?) | page thumbnail |
| News_12_03_2 | ロンドンオリンピック開幕; 福井地震続報; ビタミンD ad; 時計 雑貨 ad; 7月29日 第19217号 | headlines, ads, date |
| News_12_03_3 | 開催地のロンドン | photo caption |
| News_12_03_s | side headline 震源の現地では?(?) | page thumbnail |
| News_13_01_2 | 繊維業界に明暗; 母子手帳配布; 日光渦巻ポンプ / コット鉛筆 ad; 6月6日 第19152号 | headlines, ad, date |
| News_13_01_3 | 経営に苦しむ生糸工場 | photo caption |
| News_13_01_4 | 役立ちノート | column frame label |
| News_13_01_s | 生糸、綿製品苦戦続く(?) | page thumbnail |
| News_13_02_2 | 運賃値上げ、二・五五倍; 映画人気に波紋; 鉛筆 ad; 電球ハメトメ(?) ad; 7月2日 第19190号 | headlines, ads, date |
| News_13_02_3 | 値上げ前、混雑が予想される上野行き列車 | photo caption |
| News_13_02_s | side headline unreadable | page thumbnail |
| News_1_01, News_2_01, News_3_01 | 山陽日報; 新聞定価1ヶ月45円 1部売り(朝刊)1円50銭; 昭和23年; 出来事 (column title, partly hidden); パズル通信; 虫食い算; News_3_01 also 全国ニュース | newspaper page templates |
| News_1_01_2 | 医師が事件に関与か; 7月15日 第20070号; image 2: halftone photo of stylised lettering, unreadable at 4x too, stays | headline, date, decorative title |
| News_1_01_3 | 捜査が続く妙蓮さんの尼寺 | photo caption |
| News_1_01_s | 不安高まる八つ墓村住民 | page thumbnail |
| News_1_02_2 | 久野の足取り掴めず; 7月19日 第20083号 | headline, date |
| News_1_02_3 | 県警による捜索が続く鍾乳洞 | photo caption |
| News_1_02_s | 村民総出の捜索も成果無し(?) | page thumbnail |
| News_1_03_2 | 不安高まる八つ墓村; 7月29日 第20086号 | headline, date |
| News_1_03_3 | 亡くなった久野氏(右下)と現場で見つかったメモ; in photo 医者 久野恒実 / 新居修平 | caption and memo |
| News_1_03_s | 七人目の被害者、深まる謎 | page thumbnail |
| News_1_04 | 昭日新聞; 昭日報社; 平成20年; 生活特集 (partly hidden); クロスワードパズル; 判じ物; same price line | newspaper page template |
| News_1_04_2 | DSで新たな連続殺人; 10月9～12日 特別配信号; 〇ふわ丸(?) | headline, date, snack bag label |
| News_1_04_3 | 公開された遺言状 | photo caption |
| News_1_04_s | 八つ墓村で連続殺人事件; 四百年前の落ち武者の祟りか | page thumbnail |
| News_21_01, News_22_01, News_23_01 | 吉備新報; price line; 本日の天気; 岡山便り; News_23_01 also 昭和23年, 全国ニュース, 朝/昼/晩 晴/曇 | newspaper page templates |
| News_2_01_2 | 八つ墓村でまた毒殺事件; 7月3日 第20068号 | headline, date |
| News_2_01_3 | 現場となった田治見家の座敷 | photo caption |
| News_2_01_s | 通夜の席で酔客が毒殺される(?) | page thumbnail |
| News_2_02_2 | 八つ墓村、四人目の被害者; 7月4日 第20069号 | headline, date |
| News_2_02_3 | 事件現場となった慶勝院 | photo caption |
| News_2_02_s | 現場から奇怪なメモ見つかる | page thumbnail |
| News_2_03_2 | ついに八人目の被害者; 7月30日 第20095号 | headline, date |
| News_2_03_3 | 暴動で壊された村内の田治見家 | photo caption |
| News_2_03_s | 被害者の弟が犯行に関与か?(?) | page thumbnail |
| News_3_01_2 | 男性、毒殺される; 6月11日 第20047号 | headline, date |
| News_3_01_3 | 事件現場となった日東ビル | photo caption (building sign unreadable) |
| News_3_01_s | 孫との再会直後の悲劇 | page thumbnail |
| News_3_02_2 | 田治見家当主、死亡; 6月27日 第20047号 | headline, date |
| News_3_02_3 | 亡くなられた田治見久弥氏 | photo caption |
| News_3_02_s | 死因には不審な点も?(?) | page thumbnail |
| News_3_03_2 | 目撃情報、別人だった; 7月16日 第20082号 | headline, date |
| News_3_03_3 | 逃亡中の久野(右下)と八つ墓村遠景 | photo caption |
| News_3_03_s | 久野の疑惑深まる(?) | page thumbnail |
| News_3_04_2 | 学生社長、自殺す; 11月26日 第22826号 | headline, date |
| News_3_04_3 | 現場にて発見された遺書; cursive note unreadable | caption and suicide note |
| News_3_04_s | 負債三千万円、金策尽きて(?) | page thumbnail |
| game_11_1, _11_2, _12_1, _12_2, _12_3, _13_1, _13_2, _13_3 | kanji clue numbers (一, 二, 三…) | crossword grids |
| Sfx_100–119 (in order) | 八つ墓村 / 田治見家 / 野村家 / 濃茶の尼寺 / 駐在所 / 里村家 / 八つ墓明神 / 猿の腰掛 / 天狗の鼻 / 木霊の辻 / 鬼火の淵 / 狐の穴 / 竜の顎 / 久野家 / 慶勝院 / 神戸・三宮駅 / たばこ屋 / 諏訪法律事務所 / 警察署 / 列車内 | location name plates |
| Sfx_50–63 (in order, furigana included) | 探偵 金田一耕助 / 寺田辰弥 / 警部 磯川常次郎 / 刑事 沢井 / 刑事 川瀬 / 辰弥の大伯母 田治見小竹 / 辰弥の大伯母 田治見小梅 / 田治見家当主 田治見久弥 / 辰弥の姉 田治見春代 / 医師 久野恒実 / 辰弥の従兄弟 里村慎太郎 / 慎太郎の妹 里村典子 / 女中 お島 / 博労 井川丑松 | character name cards |
| Sfx_64–77, 79–82 (in order) | 久野の妻 / 森美也子 / 西屋当主 野村荘吉 / 博労 片岡吉蔵 / 弁護士 諏訪 / 西屋若者頭 周 / 牛方 鉄 / 牛方 信 / 濃茶の尼 妙蓮 / 慶勝院の尼 梅幸 / 蓮光寺の和尚 洪禅 / 麻呂尾寺の住持 長英 / 長英の名代 英泉 / 医師 新居修平 / 庄屋 田治見庄左衛門 / 田治見家当主 田治見要蔵 / 田治見おさき / 辰弥の母 井川鶴子 | character name cards |
| Sfx_203 | ヨコカキ; 昭和初期に流行した玩具 犬の散歩という妙技あり; タテカキ; 正真〇〇〇〇〇; 優 / 良 | puzzle clue panels and small stamps |
| Sfx_204, Sfx_205 | 優 / 良 | grade stamps |
| Sfx_208, Sfx_232 | シ, ュ, ヨ, ー, バ, テ, パ | katakana puzzle tiles |
| Sfx_224 | チェック; 神戸の弁護士 金田一に仕事を依頼; 戻る; 上下切替; one red button unreadable | memo UI |
| Sfx_225 | 上下切替; 戻る; パズルを解く | UI buttons |
| Sfx_226 | シ (stroke by stroke) | handwriting animation |
| Sfx_231 | 戻る; 解答照合; 読込(?); 文字を消す; 縦書き; 横書き | puzzle UI buttons |
| Sfx_233 | 戻る; 解答照合; 読込(?); 文字を消す; 縦書き; 横書き; 正解していないマスがあります パズルを続けますか？; はい; いいえ | puzzle UI and dialog |

Sheets read: Cut_1_00, Fukidashi_00 (no text found), News_00–07, Sfx_00–01; (?) marks low-confidence readings, especially small ad and thumbnail text, so verify those against zoomed crops before translating.

## Formats (verified: `tests/test_gfx.py`, redraws seen in the emulator)
- **Tile maps (NSCR)** are stored in blocks of 32x32 tiles; at the right and bottom edges of a picture whose size is no multiple of 256 the blocks are cut short (`gfx_sheet.map_order`). Newspaper pages are 66x98 tiles, the relation chart 143x113.
- **Relation chart** (`Sok_bg_01_00..48`): tiles (from byte 48 of the NCGR) and palette sit in `_00`; 49 maps lie over each other and entry 0 means "nothing here". `tools/chart.py` draws `gfx/chart/labels.tsv`.
- **Palettes that are all black in the file** (settings screen, `01_Menu/OBJ_20_01`) are set by the game: `gfx.py` shows the colour numbers as greys, 0 = white, and the redraw keeps the numbers.
- **3D models** (`Title/*.nsbmd`): `gfx.py` takes the file name with its extension; the image number is the texture's.
- **Movies** (`Movie/*.mods`, MODSN3, Mobiclip video + SX codebook sound, 256x192, 29.97 fps; layout from mobipeg's `libavformat/mods.c`): header with frame count at 8, largest chunk at 0x20, sound codebook offset 0x24, key frame table 0x28 (frame, offset) and its length 0x2C. Each chunk is `u32 size << 14 | sound blocks`, then the video, then the sound; where the video ends is known only by decoding it (`ffprobe` of mobipeg reports it). `tools/movie.py` encodes new video with mobipeg v5.0 and keeps every sound byte. The key frames must stay where they are: the sound restarts there. The player reads the sound from the halfword where the picture's bits end, so the encoder's zero padding must be cut off; and in every key frame (first bit of the picture set, in the table or not) it skips 4 bytes before the sound, so a key frame that was none before needs a word of zeros there (issue #1: v1.0 had neither right and played static; `movie.same_sound` checks both, `tools/debug/listen.py` hears it in an emulator).

## Notes from the marker tour (phase 5)
- Newspapers now have horizontal text (`docs/re/engine.md`). Redraw the page art to match: rule lines and vertical ornaments cross the text on 01 (y ~490), 02 (y ~236), 03 (y ~283), 12 (y ~284), 13 (y ~236), and the ornamental frame at x 320-390, y 668-768 on every page. `python -X utf8 tools/newspaper.py 13` draws the text plan over a page.
- Pictures with Japanese that text extraction can't reach, seen on screen: the tutorial's newspaper and crossword example (正真○○○○○), the small lists on the help panels of the quote, newspaper and record screens, "保存しています。電源を切らないで下さい..." (saving), 続ける / 終了 / はい / いいえ, chapter cards ("第一章 尋ね人"), place captions such as 列車内, name plates on the relationship chart (たじみ ようぞう / 田治見要蔵) and its link labels (夫婦, 妾, 息子, 娘, 妹, 親戚), この手帳を捨てる.
- No string is drawn on screen that is neither in `script/` nor a picture, in the scenes toured.
