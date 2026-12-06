# 3DCG 動画：作りかけの引き継ぎメモ

**どの回のセッションでも、3DCG の作業を始める前にこのファイルを読む。** 作りかけがあれば、新しい企画を選ばずに「次にやること」から続ける。
作業が1つ進むたびに、このファイルのチェックを更新して commit・push する（利用上限で止まっても、別のモデル・別のセッションが続きから再開できるようにするため。2026-11-16 オーナー依頼）。

## 作りかけ（アカデミー）cg-jiseki（12月10日（木）の枠。2026-12-05 定期タスクで登録）
A-2 の1番「魚の年齢は『耳の石』でわかる？ 41歳のクエと木の年輪」（R19）。8分以上・広告の切れ目は 4:00〜5:00（見積もり 3:36 以降。見積もり→本番の倍率は cg-houryu で 1.135）。
- [ ] 原典の数値をもう一度確かめる（長崎県・沖縄県・水産研究・教育機構。fish-knowledge.md「耳石で魚の年齢を読む」）
- [ ] 台本 content/cg/cg-jiseki.json（見積もり 7分20秒以上、2〜3章・章ごとにクイズと「だから釣りでは」）・読み
- [ ] main.js のショット（接頭辞を決める）・サムネ・静止画・--clear
- [ ] ショート short-cg-jiseki.json
- [ ] Blender の場面（クエは Fish Kit にない → 近い魚か模式図。耳石の模式図）
- [ ] cg-video → cg-compress → Blender test → full → 2026-12-10 の slot
- **次にやること**：原典の数値を確かめる → 台本

## 作りかけ（どこに投げる）2本目（12月11日（金）の枠）
- 題材：候補5「満潮と干潮、同じ堤防のどこが変わる？」（候補4「夜の常夜灯」は cg-doko-uchisoto の条件③と重なるので後回し）。cg-michihiki と重ならない：投げる場所の答えを主役に
- 条件（PDCA）：cg-doko-uchisoto と同じ（8分以上・①基本 ②条件2〜3通り ③失敗・広告の切れ目 4:00〜5:00・サムネ「9割が投げる／この場所」・間違いを先に言うタイトル）
- 見本：cg-doko-uchisoto（du_*：同じL字の堤防の上空 duTopBase・断面 duSec・考える時間 duThink・duBig・duCard）。台本は見積もりで7分20秒以上にする（uchisoto は見積もり7分22秒 → 本番 8分18秒、切れ目は見積もり 3:37 → 本番 4:08。倍率 約1.13）
- [x] 事実（2026-12-06）：fish-knowledge.md「満潮と干潮：同じ堤防で投げる場所が変わる」の節（シマノ：干潮に地形を見ておく・水の色が濃い所はかけあがり・岸からは魚が岸近くまで寄りやすい満潮前後がねらい目・潮止まりは動きが鈍い／Honda：潮位でポイントが変わる／BE-PAL：大潮・中潮の満潮・干潮の前後）。slug＝cg-doko-kanman、接頭辞 dk_
- [x] 台本 content/cg/cg-doko-kanman.json（2026-12-06。silent 7分22秒 → 本番 約8分20秒の見込み。広告の切れ目＝dk_low の頭 silent 3:44 → 本番 約4:14。①満潮：ヒント 壁の黒い帯（貝）・干潮で見えた石（早回し）・水の色が変わる線 → 断面 → 答え A 足元の壁と捨て石 ②干潮＝B かけあがり／潮止まり＝底でゆっくり・動き出し／大潮と小潮 ③失敗 干潮でも同じ足元・下見をしない・満ちてくる潮）
- [x] main.js の dk_*（2026-12-06）：dkTop（上空の水面の高さを tide で上下。壁の貝の帯・足元の石と海藻が干潮で出る・色の線）・dkSec（水位 lv。makeSection に lv を足した：既定 0 で他の回は変わらない）・FT_SEQ dk_hit。ショット dk_thumb・hook・miss・h1・h2・h3・sec・abc・ishi・match・ans・toshi・break・low・stop・tai・fail1〜3・sum・back
- [x] 静止画（横・縦）を見て直した：名札の重なり・潮の札の位置・壁の帯の色・ガシラの位置・縦の断面のカメラ。--clear 全ショット 0.34m 以上 OK。口と針の拡大 OK（口の角に針）
- [x] ショート short-cg-doko-kanman.json（silent 31.5秒：問い→満潮の断面→ガシラ→早回しで干潮→かけあがり→答え→short_end）
- [ ] cg-video → cg-compress（8分以上・広告の切れ目）→ 2026-12-11 の slot・固定コメント・dokoni-nageru.md
- **次にやること**：cg-video の書き出しを確かめる → cg-compress → 尺8分以上・chapters の広告の切れ目を確かめる → weekly-slots.json の 2026-12-11 に cg-doko-kanman

（2026-12-05 cg-doko-uchisoto を 2026-12-06（日）の slot に入れて完了。書き出し 47473965869（1回目 47466321389 は広告の切れ目が 3:56 で出し直し）・圧縮 47477677029・Blender なし・8分18秒・広告の切れ目 4:08・最小すきま 0.34m）

## 公開：cg-kawa-amago（カワドキ＝ツレドキ川Ver. #1「禁漁中の渓流、アマゴは冬の間どこで何をしている？」。ブランチ kawadoki-amago。2026-12-05 オーナー依頼）
- [x] 台本 docs/strategy/scripts/cg-kawa-amago.md（オーナー承認 2026-12-05）・事実 fish-knowledge.md「アマゴ・サツキマス」
- [x] 声：冥鳴ひまり（14）・アマゴ先輩＝玄野武宏ノーマル（11）。narrate.py に天ノ川などの読みを追加
- [x] main.js の kd_* ショット（雪の渓谷 KDV・川の縦断面 KDA/KDB・淵の底 KDC・砂利の断面 KDE）。frame() は kd_* でカワドキのロゴ・青緑の帯。魚は Fish Kit2 の amago/yamame（content の fish2）
- [x] 静止画の確認（全76セリフ）
- [x] 書き出し（cg-video 47487070152 → compress → Blender full 47493443875）。手直し：チラつき・魚のすきま・杉の木・映像/読みのチェック役（2026-12-05）。旧メモ：書き出し（cg-video、ブランチ kawadoki-amago）・圧縮・Blender オープニング・ショート → オーナーに確認 → 12/19（土）12:17 の kawa-slots
- [x] オーナー go（2026-12-05「今日投稿」）→ 12/5 に手動で投稿。
- 旧メモ：Blender の冒頭 scenes/amago.py

## go 待ち：cg-nayami-asamazume（釣れないのだ。#3「朝まずめを逃すと、1日釣れない？」。2026-12-03 定期タスク）

- [x] 台本案1 docs/strategy/scripts/cg-nayami-asamazume.md（堤防のサビキ。3択「朝まずめに釣れやすい、いちばんの理由」答えB＝明るさの変わり目。差：明るさの変わり目にいない／昼は見破られやすい／潮が止まる時間に来た。持ち帰り：潮見表で潮が動く時間を1つ調べて行く。約2,950字）
- [x] 事実：fish-knowledge.md「朝まずめ・時合」の節
- [x] オーナーの承認（2026-12-05「Ok」＝#3 と #4 の両方。12/9（水）の枠をめざす）
- [x] Blender の冒頭 scenes/asamazume.py（tonari をもとに、明け方に食う → 早回しで昼 → 群れが離れる。opening.py に light(t, thumb) の仕組みを足した。check_scene 最小すきま 1.599m）
- [x] main.js の am_* ショット（amBase・amClock・AM_PL・amChip）・content/cg/cg-nayami-asamazume.json（silent 7分10秒、差③の頭＝広告の切れ目 本番で約4:40）・静止画1回目の確認と直し
- [x] ショート short-cg-nayami-asamazume.json（am_sea 止まる→動く→am_hit）・固定コメント data/sns/yt-comments/cg-nayami-asamazume.txt（ASIN は affiliate.py の確認済みのもの）
- [x] --clear（すきま）全ショット OK（最小 1.003m）・直したあとの静止画
- [x] 口と針の拡大（am_hit part2 view=mouth）：口の角に針
- [x] 書き出し 47458266730（commit 8c25b06）・圧縮 47473945953：long-media に part-00/01・jpg・chapters。尺 8分02秒（8分以上）。広告の切れ目＝章「差③ 潮が止まっていた」4:20。動画の静止画を見た（公式3Dモデル・スコア・時計 OK。92540e5 の小さな直しは入っていないが、出し直さない）
- [x] Blender test 47461411824（明け方→昼・群れが離れる・サムネ「昼でも、ある」を確認。最小すきま 1.603m）
- [x] Blender full 47463905082（1コマ平均 377秒・最小すきま 1.598m）：冒頭とサムネイルを差しかえ済み（long-media の cg-nayami-asamazume.mp4.part-*・.jpg）。差しかえ後も 8分02秒
- [ ] オーナーの go（2026-12-05 確認を依頼）→ weekly-slots.json の 2026-12-09 に入れて push。ショートは long-upload が投稿のあと cg-short で出す（自分では起動しない）
- [ ] 書き出し（cg-video）・圧縮・Blender test→full・ショート・固定コメント → オーナーに確認 → 12/9 の slot
- **次にやること**：オーナーの go を待つ。go が出たら data/sns/weekly-slots.json の "2026-12-09" に cg-nayami-asamazume を入れて push、cg-video-plan.md の「制作済み」に1行足し、この節を消す

## 制作中：cg-nayami-negakari（釣れないのだ。#4「根掛かりばかりする」。12/12（土）の枠の予定）
- [x] 台本案1 docs/strategy/scripts/cg-nayami-negakari.md（オーナー承認 2026-12-05）・事実 fish-knowledge.md「根掛かり」
- [x] content/cg/cg-nayami-negakari.json（2026-12-06。台本どおり。silent 7分37秒 → 本番 約8分35秒の見込み。差③の章の頭＝広告の切れ目 silent 3:49 → 本番 約4:20。直前の ng_count part3 に min 6.5 で間）
- [x] ftSim に opt.wall（石の壁は横に進めない）・opt.wedge（すき間で壁に当たると「挟まった」で止める）を足した（ふだんの動きは変わらない）
- [x] main.js の ng_*（捨て石の山 NG_ROW・ngFloor・FT_SEQ ng_drag/ng_slack/ng_kiri/ng_redo・身エサ・ngLost「なくした仕掛け」の行・ガシラ ngHomeFish/ngHitFish）。nt_talk に lost の行
  - 計算の結果：ずるずる＝着底 u12.23 → 3.1秒で u11.59 のすき間に挟まる／たるみ＝流されて u13.08 のすき間へ／きりたん＝数えて u12.05 に着底 → ふわっと 10.43・9.71・9.27（挟まらない）／やり直し＝12.20 → 10.51 → 9.87
- [x] 静止画1回目（2026-12-06）：石を丸い岩の形に直した・数える場面と砂地と糸を切る場面のカメラを直した
- [ ] 静止画の直し：ng_ans・ng_aoru・ng_say(deep)・ng_free でオモリが石の陰に隠れる → カメラを上から少しのぞく角度に。ng_hit・ng_catch・ng_win・ng_redo・ng_next・ng_thumb はまだ見ていない。口と針の拡大（ng_hit part2 view=mouth）
- [ ] --clear（ガシラは石の上に乗るので neuo と同じく下限を下げ、静止画で埋まっていないか確かめる）
- [ ] Blender の場面 scenes/negakari.py（オモリがすき間に落ちる・横の影のガシラ。サムネ「すぐ隣に、いる」）・check_scene
- [ ] ショート short-cg-nayami-negakari.json（ng_drag→ng_vs の切り抜き案）・固定コメント data/sns/yt-comments/cg-nayami-negakari.txt
- [ ] cg-video → cg-compress（8分以上・広告の切れ目）→ Blender test → full → オーナーに確認 → go で weekly-slots の 2026-12-12
- **次にやること**：静止画の直し（上の5つ）→ 残りの静止画 → --clear → Blender の場面

（2026-12-05 週の投稿枠の切りかえ（yt_long.py の SLOTS_FROM=2026-12-06・weekly-slots.json・weekly-slots.md）は済んでいることを確かめた。12/6〜12/12 は slot も ORDER の在庫もなく、long は出ない見込み）

（2026-12-04 cg-nayami-kakaranai（釣れないのだ。#2）を例外の2本目として long-upload force で投稿して完了 https://youtu.be/MU8iM586k7Y（47308120010、記録に extra）。ショートは cg-short 47309608863 で続けて投稿）

（2026-12-02 cg-nayami-tonari（釣れないのだ。#1）をオーナー go で ORDER に入れて完了。公式3Dモデル：きりたん＝zunko.jp の無料 MMD を書き出しのとき取得、ずんだもん＝オーナーの MMD を暗号化（zundamon.tar.enc、鍵は Secrets の ZUNKO_KEY）。書き出し 46892883297（VOICEVOX cpu-latest）・圧縮 46910734396・Blender 差しかえ 46913439580・8分02秒・ショートなし）

（作りかけ（特別制作）はなし。2026-12-01 定期タスクで立体感の絵（dp_*）の取り込みを完了：縦（ショート）の構図を直した。dp_follow・dp_hit の操作チップは縦で章名の下（DP_CHIP_P＝270）、dp_follow は縦で R 2.3・注目点を上げる、dp_hit は縦で R×1.7、名札「ネクタイ・スカートをかじる」は縦で上に。横の絵は変わらない）

（2026-12-01 未明 非公開の3本を「全体を立体感（dp_*）」で作り直して投稿して完了：cg-komase2 https://youtu.be/DTFmY7L51C4・cg-tiprun2 https://youtu.be/u_2gPDVW53U・cg-neuo-fuyu2 https://youtu.be/Cg3Kr9Br7k0。ショートなし。komase は dpOver（今までの場面の海だけ dp に差しかえ）。neuo のガシラは石の上に乗せたので --clear 0.05m（静止画で埋まっていないことを確認））

（2026-11-30 夜 タイラバ「合わせると？」の作り直し cg-tairaba-awasenai2 を、オーナーの指示で slug 指定で投稿して完了（https://youtu.be/qNVRcWkWf5M）。書き出し 46414732312・圧縮 46424563182・Blender 差しかえ 46425908136（コマは 46238806418）・最小すきま 0.241m。ショートなし。元の回はオーナーが非公開に）

（作りかけ（どこに投げる）はなし。2026-11-30 定期タスクで cg-doko-ashimoto（水 12/2）・cg-doko-gyoko（土 12/5）を DOKO に入れて完了。書き出し 46420804012・46423291015、圧縮 46423472978・46426209249、Blender なし）

（作りかけはなし。2026-11-30 アカデミー R17「ヒラメの目は、生まれたときは両側にある？」cg-hirame-me を ORDER に入れて完了。書き出し 46355549543・圧縮 46357277720・Blender test 4回・full 46363248724（1コマ平均 410 秒）・最小すきま 0.352m。ヒラメは Fish Kit にないので three.js（hmMake）と Blender（hirame_mesh.py）で模式図を作った。A-2 に新しい企画（耳石・スズキと川・マハゼ）を追記）

（作りかけはなし。2026-11-30 見える化「大潮・小潮はなぜ起きる？」cg-shio-tsuki を ORDER に入れて完了。書き出し 46330622384・圧縮ずみ・Blender full 46334074723（1コマ平均 313 秒で約2時間半）・最小すきま 0.711m）

（2026-11-29 特別制作 4本（cg-tairaba-awasenai・cg-komase・cg-neuo-fuyu・cg-tiprun）と cg-tachiuo-kari を、オーナーの「今日作った動画を全部投稿」で YouTube に投稿して完了。ショートも long-upload から続けて投稿。tairaba は冒頭の章 13.24 秒に前作の clip が足りず、clip の使い回しをやめ SEC 14 で書き出し（full 46238806418）。neuo はオーナー指示で明るく（NIGHT 0.6・常夜灯 200000W、full 46238821958）。long-upload は concurrency で待ちが1本までなので、slug 指定で出すときは1本ずつ）

（2026-11-29 特別制作 cg-komase・cg-tiprun をオーナー OK で ORDER に入れて完了。komase：書き出し 46227521324・Blender full 46231237049・最小すきま 2.568m。tiprun：書き出し 46227524591・Blender なし。ショートは cg-short 46229213110 で書き出し済み・未投稿）

（作りかけはなし。2026-11-29 3D「タチウオはなぜ立って泳ぐ？」cg-tachiuo-kari を ORDER に入れて完了。書き出し 46204731599・圧縮 46206269802・Blender full 46208088800・最小すきま 0.637m。2つのセッションが同時に続きを進めたので、圧縮と Blender test がだぶった（だぶった分は取り消し）。A-1 に新しい企画 10〜12 を追記）

（作りかけはなし。2026-11-28 アカデミー R16「イカナゴは夏、砂の中で眠る？」cg-ikanago を ORDER に入れて完了。書き出し 46109222828・圧縮 46112150760・Blender full 46112984740・最小すきま 0.231m。カタクチイワシの新しいモデルは _JAW（VEC2）で Blender の glTF 読み込みが止まるので opening.py で外すようにした）

（作りかけはなし。2026-11-27 見える化「サーフの釣れる場所は離岸流で決まる」cg-rigan を作った。書き出し 46019425270（9分29秒）・圧縮 46023411452・Blender（使い回しの cg-surf-open.mp4）46023428678。1回目の書き出し 46012231842 は冒頭の章が長すぎて Blender で止まったので、つかみを2行にして「はじめに」の章を足した。**ORDER にはまだ入れていない：投稿日はオーナーの指示待ち**。ショート short-cg-rigan はまだない）

（作りかけはなし。2026-11-27 CG実験「船の仕掛けはどう沈む？」cg-nimaishio を ORDER に入れて完了。書き出し 45936514602・圧縮 45937792161・Blender full 45968639328・最小すきま 0.548m）


（作りかけはなし。2026-11-27 アカデミー R12「カツオは昼も夜も浅い？」cg-katsuo を ORDER に入れて完了。書き出し 45935747443・Blender full 45938402827・最小すきま 2.830m）


（作りかけはなし。2026-11-25 見える化（A4）「堤防の足音・話し声は魚に届く？」cg-oto を ORDER に入れて完了。書き出し 45519622908・圧縮 45522481605・Blender full 45523680707・最小すきま 0.526m）

（作りかけはなし。2026-11-24 アカデミー R11「冬のチヌはノリを食べに来る？」cg-nori を ORDER に入れて完了。書き出し 45329169274（render 3・6・finish が Install で止まり再実行）・圧縮 45338408379・Blender full 45340723375・最小すきま 1.069m）

（作りかけはなし。2026-11-24 見える化「魚からはどこまで見えている？」cg-shikai を ORDER に入れて完了。書き出し 45299045780（render 2 が Install で止まったので取り消して再実行）・圧縮 45307006335・Blender full 45303771457・最小すきま 0.379m）

（作りかけはなし。2026-11-22 アカデミー R15「もしもサワラがいなくなったら？」cg-sawara-moshi を ORDER に入れて完了。書き出し 44986093157・Blender full 44989380244・最小すきま 1.945m）

（作り直しも完了。2026-11-23 cg-nabura：ミノーの向き・ブリが水面から出る場面を直した。書き出し 45075990834・圧縮 45078185593・Blender 差しかえ 45078860731（コマは 44971302967）。long-posts.json から外して、長尺だけ出し直す（オーナー指示。ショートはそのまま）。古い記録は data/sns/long-posts-retired.json）

（作りかけはなし。2026-11-23 見える化「風の日、釣り場はどう変わる？」cg-kaze を ORDER に入れて完了。書き出し 45090512331・圧縮ずみ・Blender full 45093535691・最小すきま 5.233m）

（作りかけはなし。2026-11-23 アカデミー R9「魚にも『昼型』と『夜型』がいる？」cg-hiruyoru を ORDER に入れて完了。書き出し 45113730520・Blender full 45116440276（1台落ちて失敗ジョブだけ再実行）・最小すきま 0.587m）

（作りかけ（アカデミー）はなし。2026-12-05 アカデミー R18「釣れたヒラメは放流魚？」cg-houryu を 2026-12-07（月）の slot に入れて完了。書き出し 47481115817・圧縮 47484847811・Blender test 47484853984／47486130755・full 47487666782（1コマ平均 276 秒）・8分35秒・広告の切れ目 4:07・最小すきま 0.36m（three.js）／0.892m（Blender））
