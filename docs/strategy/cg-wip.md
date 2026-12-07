# 3DCG 動画：作りかけの引き継ぎメモ

**どの回のセッションでも、3DCG の作業を始める前にこのファイルを読む。** 作りかけがあれば、新しい企画を選ばずに「次にやること」から続ける。
作業が1つ進むたびに、このファイルのチェックを更新して commit・push する（利用上限で止まっても、別のモデル・別のセッションが続きから再開できるようにするため。2026-11-16 オーナー依頼）。

## オーナーの go 待ち（船のうえから）cg-fune-sawara（12月15日（火）の枠の予定。2026-12-05（土）定期タスク。12/8 には間に合わないため 12/7 に枠を直した）
「船のサワラ、巻く速さで海の中はどう変わる？」。題材の候補1番目：承認待ちのまま未制作の cg-sawara-hikaku を、シリーズの型で8分以上に作り直す（新しい slug。cg-sawara-hikaku には触らない）。3択「サワラが追ってきた瞬間、手元は？」答えC＝速いまま巻き続ける。② 速すぎたら少し落とす ③ 深さ・ジグの重さ ④ ボイルにはミノーで止める間。広告の切れ目＝答え①の終わり。
- [x] シリーズの正本 docs/strategy/funenoue.md（PDCA タスクが 12/5 に作ったものに、シリーズの定義を足した）
- [x] 事実：fish-knowledge.md「船のサワラ（ブレードジギング）」（シマノ 2023・TSURI HACK）
- [x] 台本案1 docs/strategy/scripts/cg-fune-sawara.md（約3,050字。フック5案・タイトル・サムネ「手を止めない」・ショート案）
- [x] オーナーの承認（2026-12-06 オーナー「台本は承認」。12/7 にリポジトリへ反映）
- [x] ブレードジグ：模型は 11/29 の makeBladeJig（ftJigBlade）を使用。FT_BODY.bladeJig（45g）・L（30g）・H（60g）、FT_SEQ.fsw_*（水深25m）、ヒットは rlHit の尾のフック（拡大でずれ 0.0mm）
- [x] content/cg/cg-fune-sawara.json（26場面・台本どおり。silent 7分14秒 → 本番 約8分40秒の見込み。広告の切れ目＝fsw_q2 の頭 silent 3:30 → 本番 約4:12）・main.js の fsw_*・fsw_thumb・ショート short-cg-fune-sawara（5場面・silent 39秒）・Blender scenes/fune_sawara.py（opening.py に JIG_BLADE）
- [x] 静止画を見て直した（2回）。--clear
- [x] 1回目の書き出し 47769568308（chunks=8・約2時間半。dp の場面が重い）・圧縮 47792358361：本番 8分04秒、広告の切れ目 3:54 → 4:00 前なので、絵だけの間（min）を7場面に足して作り直し（見込み 8分28秒・切れ目 4:06）
- [x] 2回目の書き出し 47795845806（chunks=16）・圧縮 47809413939：本番 約8分28秒、広告の切れ目 4:06（答え② の章の頭）
- [x] Blender test 47798955625（底の近く・寄り。くわえたら尾の針先を口の角へ bj_mouth。最小すきま 0.47m）
- [x] Blender full 47812391118（540コマ・1コマ平均 373秒・魚の最小すきま 0.39m）。long-media の cg-fune-sawara.mp4.part-*・cg-fune-sawara.jpg を差しかえ済み
- [x] 2026-12-07 オーナーに確認を依頼
- [ ] オーナーの go → data/sns/weekly-slots.json の 2026-12-15 に cg-fune-sawara（long-upload.yml の force・cg-short.yml は起動しない）→ この節を消し、cg-video-plan.md と funenoue.md の制作済みに1行
- **次にやること**：オーナーの go を待つ（直しが来たら直して書き出し直す）。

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
