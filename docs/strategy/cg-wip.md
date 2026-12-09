# 3DCG 動画：作りかけの引き継ぎメモ

**どの回のセッションでも、3DCG の作業を始める前にこのファイルを読む。** 作りかけがあれば、新しい企画を選ばずに「次にやること」から続ける。
作業が1つ進むたびに、このファイルのチェックを更新して commit・push する（利用上限で止まっても、別のモデル・別のセッションが続きから再開できるようにするため。2026-11-16 オーナー依頼）。

## 作りかけ（アカデミー）cg-suzuki-kawa（12月14日（月）の枠）
R20「スズキは子どものとき川で育つ？」（A-2 の1番）。2026-12-09 定期タスクで開始（今日＋7日は水曜なので、取りこぼしの補いとして 12/14（月）の空き枠の分）。
- [x] 資料：京都大学ほか（Journal of Fish Biology 2026、由良川など）と KAKEN 20H00432 を WebFetch で確かめ、fish-knowledge.md に足した（2026-12-09）
- [x] 台本 content/cg/cg-suzuki-kawa.json（silent 7分23秒 → 本番 約8分20秒の見込み。広告の切れ目＝章「大人になると」の頭 silent 3:47 → 本番 約4:17）
- [x] main.js のショット（接頭辞 skw_。sk_ は別の回の関数名と近いので skw_）・skw_thumb。土台は cg-kakou の川の断面 kwGrp
- [x] Blender の場面 scenes/suzuki_kawa.py（jiseki.py をもとに seabass・海藻なし・川の水の色。check_scene 最小すきま 0.524m）
- [x] 静止画の確認（横は全セリフ、縦はショート）・--clear 最小 0.334m
- [x] ショート short-cg-suzuki-kawa.json（silent 30.7秒）
- [x] 固定コメント data/sns/yt-comments/cg-suzuki-kawa.txt
- [x] A-2 に新しい企画3つ（R22 タチウオ・R23 メバル/カサゴ・R24 チヌ）と fish-knowledge の節
- [ ] cg-video 48315141950 → cg-compress（8分以上）→ Blender test 48316485125（OK：サムネ良好・最小すきま 0.641m）→ full 48320340303
- [ ] weekly-slots.json の 2026-12-14 に入れる・A-2 → 制作済み・A-2 に新しい企画3つ
- **次にやること**：cg-video 48315141950 が終わったら cg-compress（run_id 48315141950）。Blender full 48320340303 の完了を待つ（apply は long-media の圧縮後の動画を使う）

## 作りかけ（どこに投げる）cg-doko-kado（2026-12-13（日）の枠）
港の角（堤防が曲がる所）。2026-12-09 の定期タスクで開始（12/13 の日曜の枠が空いていて作りかけもなかったので、取りこぼしの補い）。
題材の候補の順は 4（常夜灯）が後回し、6（ゴロタ浜・小さな磯）は cg-iso（沈み根・サラシ・溝）と答えが重なるので後回しにし、8 を先に作る。
条件は uchisoto・kanman と同じ（8分以上の型の3本目。サムネ「9割が投げる／この場所」・間違いを先に言うタイトル）。12/12（土）の PDCA で「次に変えること」が決まったら、サムネ・タイトルだけ合わせる。
- [x] 事実の確認：fish-knowledge.md「港の角（堤防が曲がる所）」（TSURI HACK 3182・9422・3695、BE-PAL、ダイワ用語集、Honda）
- [x] 台本 content/cg/cg-doko-kado.json：silent 7分24秒（kanman 7分0秒→本番8分30秒なので、本番 約8分50秒の見込み）。広告の切れ目＝条件①の頭（silent 3:53 → 本番 約4:40）
- [x] main.js の dc_*（流れは「正の向き」(a,o) で作り、潮が逆のときは角を通る斜めの線で折り返す。ヨレの静かな水面 dcCalm・泡とゴミ dcFoam・断面 dcSec・ドリフトの ftSim dc_hit）
- [x] 静止画（--stills・--thumb・--clear 最小 0.340m）。直した：ヨレの水面の色・断面の速さの札・まとめの題・3択の札の重なり・失敗③の画角
- [x] ショート short-cg-doko-kado.json（silent 27.6秒。縦の静止画を確認）
- [ ] 書き出し cg-video → cg-compress（Blender の冒頭は使わない予定）
- [ ] weekly-slots.json の 2026-12-13 に入れる・固定コメント・dokoni-nageru.md の制作済み
- [ ] cg-video 48316203197（2026-12-09 13:47 UTC 起動。render 8本は成功、finish は別タスクの Blender full 48320340303 が runner を使っていて 15:40 UTC 時点で待ち）
- [x] 固定コメント data/sns/yt-comments/cg-doko-kado.txt
- **次にやること**：cg-video 48316203197 の finish の結果を見る（失敗なら failed jobs を re-run）→ cg-compress（run_id 48316203197, slug cg-doko-kado）→ long-media の尺8分以上を確かめて 12/13 の slot・固定コメント

## 公開：cg-kawa-amago（カワドキ＝ツレドキ川Ver. #1「禁漁中の渓流、アマゴは冬の間どこで何をしている？」。ブランチ kawadoki-amago。2026-12-05 オーナー依頼）
- [x] 台本 docs/strategy/scripts/cg-kawa-amago.md（オーナー承認 2026-12-05）・事実 fish-knowledge.md「アマゴ・サツキマス」
- [x] 声：冥鳴ひまり（14）・アマゴ先輩＝玄野武宏ノーマル（11）。narrate.py に天ノ川などの読みを追加
- [x] main.js の kd_* ショット（雪の渓谷 KDV・川の縦断面 KDA/KDB・淵の底 KDC・砂利の断面 KDE）。frame() は kd_* でカワドキのロゴ・青緑の帯。魚は Fish Kit2 の amago/yamame（content の fish2）
- [x] 静止画の確認（全76セリフ）
- [x] 書き出し（cg-video 47487070152 → compress → Blender full 47493443875）。手直し：チラつき・魚のすきま・杉の木・映像/読みのチェック役（2026-12-05）。旧メモ：書き出し（cg-video、ブランチ kawadoki-amago）・圧縮・Blender オープニング・ショート → オーナーに確認 → 12/19（土）12:17 の kawa-slots
- [x] オーナー go（2026-12-05「今日投稿」）→ 12/5 に手動で投稿。
- 旧メモ：Blender の冒頭 scenes/amago.py

（2026-12-06 オーナー go で cg-nayami-asamazume（#3）を 2026-12-09（水）の slot に入れて完了。書き出し 47458266730・圧縮 47473945953・Blender full 47463905082・8分02秒・広告の切れ目 4:20。ショートは long-upload が投稿のあと cg-short で出す）

## 確認待ち：cg-nayami-negakari（釣れないのだ。#4「根掛かりばかりする」。12/12（土）の枠の予定）
- [x] 台本案1 docs/strategy/scripts/cg-nayami-negakari.md（オーナー承認 2026-12-05）・事実 fish-knowledge.md「根掛かり」
- [x] content/cg/cg-nayami-negakari.json（2026-12-06。台本どおり。silent 7分37秒 → 本番 約8分35秒の見込み。差③の章の頭＝広告の切れ目 silent 3:49 → 本番 約4:20。直前の ng_count part3 に min 6.5 で間）
- [x] ftSim に opt.wall（石の壁は横に進めない）・opt.wedge（すき間で壁に当たると「挟まった」で止める）を足した（ふだんの動きは変わらない）
- [x] main.js の ng_*（捨て石の山 NG_ROW・ngFloor・FT_SEQ ng_drag/ng_slack/ng_kiri/ng_redo・身エサ・ngLost「なくした仕掛け」の行・ガシラ ngHomeFish/ngHitFish）。nt_talk に lost の行
  - 計算の結果：ずるずる＝着底 u12.23 → 3.1秒で u11.59 のすき間に挟まる／たるみ＝流されて u13.08 のすき間へ／きりたん＝数えて u12.05 に着底 → ふわっと 10.43・9.71・9.27（挟まらない）／やり直し＝12.20 → 10.51 → 9.87
- [x] 静止画1回目（2026-12-06）：石を丸い岩の形に直した・数える場面と砂地と糸を切る場面のカメラを直した
- [x] 静止画の直し（2026-12-07）：ng_ans・ng_aoru・ng_say(deep)・ng_free は ngGapCam（上から斜めにのぞく）でオモリがすき間に見える。ng_catch・ng_win は上がったガシラが映るカメラに。ng_hit part2 の注記を上へ・ng_redo の「なくした仕掛け」を左へ・ng_next の次回札を上へ。口と針の拡大（view=mouth）：針は口の端に掛かっている（__hitGap 0）
- [ ] --clear（ガシラは石の上に乗るので neuo と同じく下限を下げ、静止画で埋まっていないか確かめる）
- [x] Blender の場面 scenes/negakari.py（2026-12-07。胴付き＝kawahagi.py の形、捨て石＝丸い石の並び。0〜4.4秒ずるずる → 4.7秒すき間に挟まる → 合わせても動かない → 横の石の影のガシラ。身エサは opening.py の bait の新しい種類 kirimi・kawa。parts.build_reef に rough・step を足した（ふだんは変わらない））・check_scene 最小すきま 0.215m
- [x] ショート short-cg-nayami-negakari.json（ng_snag→ng_drag→ng_vs→short_end、silent 約36秒。縦の静止画を確認、なくした仕掛けの行を縦では上へ）・固定コメント data/sns/yt-comments/cg-nayami-negakari.txt（道具は確かめ済みの ASIN だけ：ブラクリ・ライフジャケット）
- [x] cg-video → cg-compress → Blender test → full 47734801502（1コマ平均 382秒・最小すきま 0.215m・差しかえ済み）
- [ ] オーナーに確認を頼んだ（2026-12-07）→ go で weekly-slots の 2026-12-12
- [x] 書き出し cg-video 47732245770（2026-12-07。前の 47728435975 はガシラが石に4cm埋まっていたので取り消し → 石の影のガシラを 6cm 上げて、すきま +0.016m（neuo と同じく石の上の魚の例外））。Blender test 3回（47728945435：暗い・オモリが小さい → 47730952096：明るく・オモリ1.6倍 → 47732981067：ガシラを横顔に。サムネ OK、最小すきま 0.218m）。圧縮 47752941345：8分37秒・広告の切れ目 4:17（差③の章の頭）。Blender full 47734801502（12/7 起動）
- **次にやること**：オーナーの go を待つ（直しが来たら直す）。go が出たら weekly-slots.json の 2026-12-12 に cg-nayami-negakari を入れて push、この節を消して cg-video-plan.md の「制作済み」に1行

## 制作中：cg-nayami-sabiki（釣れないのだ。#5「サビキで自分だけ釣れない」。12/16（水）の枠）
- [x] 台本案1 docs/strategy/scripts/cg-nayami-sabiki.md（2026-12-09。セリフ本文 約2,610字＝本番 約9分15秒の見込み。広告の切れ目 約4:30＝差③の頭）・事実 fish-knowledge.md「サビキの追い食い・手返し・コマセ・絡み」
- [x] オーナーに台本の全文を送って承認か直しを頼んだ（2026-12-09）→ **承認（2026-12-09）**。あわせて「サムネイルはこのシリーズであることが分かるように」→ apply_opening.py に series_band（左上の「釣れないのだ。#N」の緑の札・下の緑の帯。cg-nayami-* で自動）
- [x] 承認前の部品：時計の輪 nsRing（main.js・見本 ns_ring_demo。横・縦の静止画で確認、cg-assets.md に追記。2026-12-09）。気づいたこと：縦では ntScore の名前が折り返す（前からの見た目。#5 のショートで直すか確かめる）
- [x] content/cg/cg-nayami-sabiki.json（2026-12-09。台本どおり 54場面・2,606字。silent 7分51秒 → 本番 約8分50秒の見込み。差③の章の頭＝広告の切れ目 silent 4:08 → 本番 約4:40。直前の ns_say（毒のある魚）に min 9.5 で間）
- [x] main.js の ns_*（ns_open〜ns_thumb。nsKiri・nsHits（追い食い）・nsTangle（からまった仕掛け・模式図）・nsHud（スコア・時計の輪）・nsNote）。静止画を全部見て直した（からまりの位置・差①②のカメラ・掛かったアジを sc 1.6 に・札の重なり）。口と針の拡大（ns_redo part2・ns_up の view=mouth）：口の角に掛かっている
- [x] ショート short-cg-nayami-sabiki.json（ns_up → ns_wait 2・3 → short_end、silent 約29秒。縦の静止画を確認。縦でスコアの名前が折り返すのを直した＝ntScore に nowrap、縦で会話の窓と注記が重なるのを nsNote で直した）・固定コメント data/sns/yt-comments/cg-nayami-sabiki.txt（道具は affiliate.py で確かめ済みの ASIN だけ：サビキ HS401・アミ姫・ライフジャケット）
- [x] Blender の場面 scenes/sabiki.py（asamazume.py をもとに、主役 → 4番 → 0番のハリへ追い食い。口の角のずれ 0mm、check_scene 最小すきま 1.348m）
- [x] 魚と海底のすきま（three.js、1秒おき）：最小 1.382m（ns_open）。全場面 0.3m 以上
- [ ] cg-video 48320257940（2026-12-09 23時 JST 起動・ランナー待ちで遅い）→ cg-compress → Blender test 48321130191（samples 24。3匹目が画面の外・コマセが多すぎ → 追い食いを隣のハリ 3・1 に、3匹が重ならないよう前後にずらす（体のすきま 0.11m）、最後のゆすりを外す、サムネを寄りに）→ test 2回目 48348579594（3匹が連なって掛かる・最小すきま 1.638m。サムネの3匹目が下の端で少し切れる → THUMB_K 0.7 に引く）→ full → オーナーに確認（go で weekly-slots の 2026-12-16）
- **次にやること**：書き出し（cg-video slug=cg-nayami-sabiki chunks=8）の結果を見て、圧縮・Blender test・full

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
