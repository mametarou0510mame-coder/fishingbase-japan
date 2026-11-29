# 3DCG 動画：作りかけの引き継ぎメモ

**どの回のセッションでも、3DCG の作業を始める前にこのファイルを読む。** 作りかけがあれば、新しい企画を選ばずに「次にやること」から続ける。
作業が1つ進むたびに、このファイルのチェックを更新して commit・push する（利用上限で止まっても、別のモデル・別のセッションが続きから再開できるようにするため。2026-11-16 オーナー依頼）。

## 作りかけ：cg-neuo-fuyu（特別制作。2026-11-29 オーナー指示。**ORDER には入れない・オーナーの go 待ち**）
「冬の堤防、メバルとガシラはどこにいる？」。台本はオーナー承認済み（Projects の claude/cg-handoff/cg-neuo-fuyu.md）。push できないセッションで書き出しの直前まで作り、patch（claude/cg-handoff/cg-neuo-fuyu-work.patch）で渡した。
- [x] content/cg/cg-neuo-fuyu.json（無音の見積もり 約2分31秒）・short-cg-neuo-fuyu.json（約37秒＋声で伸びる）
- [x] main.js の nw_*（nwSec の断面・捨て石・常夜灯・時間の式 nwAtHour）とサムネ nw_thumb（常夜灯の明暗の境目で、メバルが小エビに下から食い上げるアップ。注釈の丸・線なし）
- [x] Blender の場面 scenes/neuo.py（opening.py に NIGHT・LAMPS・EXTRA・prey を足した。bpy は未確認）、check_scene.py neuo（最小 0.250m）
- [x] 事実（fish-knowledge.md「冬の堤防のメバル・ガシラ」）、固定コメント data/sns/yt-comments/cg-neuo-fuyu.txt と affiliate.py、企画表の行
- [x] ローカルで --stills・--thumb・ショート --portrait --stills・--clear（最小 0.34m）
- [ ] push（この節と patch の中身）
- [ ] cg-video.yml（slug=cg-neuo-fuyu, chunks=8）→ cg-compress.yml → long-media を確かめる
- [ ] cg-blender-open.yml mode=test（常夜灯の光の筋の強さ LAMPS・夜の暗さ NIGHT・カサゴと小エビが出るか・サムネで口とエビ）→ 直してから mode=full
- [ ] オーナーに確認用の報告（動画・サムネ）。go が出たら ORDER へ（それまで入れない）

使い回せる部品の一覧は docs/strategy/cg-assets.md。

**魚の色は 3D モデルのまま（2026-11-22 オーナー）**：魚の色を水中の見え方に加工しない。色の見え方が主題の回だけ加工あり。くわしくは cg-video-plan.md の共通ルール。

## 作りかけ：cg-tairaba-awasenai（特別制作）
2026-11-29 オーナー指示の1回きりの特別制作（毎日の「3DCG動画の制作」とは別。ORDER にはオーナーの go が出てから入れる）。台本はプロジェクト「ツレドキ」の claude/cg-handoff/cg-tairaba-awasenai.md。
- [x] 部品の差分3つ（parts-83bab43・parts1-ba9d185・parts2-16bce7e）を main に当てた（1コミット。cg-tachiuo-kari の後ろにつないだ）
- [x] 事実確認 → fish-knowledge.md「タイラバのアタリと合わせ」。確かめられなかった2つ（アタリが止まっても同じ魚がまた食う・合わせると口から抜ける）は台本から外し、言い方を変えた
- [x] content/cg/cg-tairaba-awasenai.json・short-cg-tairaba-awasenai.json（46秒）
- [x] main.js の ta_*（FT_SEQ.ta_awase・ta_maki、ftControl に awase）とサムネ ta_thumb。ローカルで --stills・--thumb・ショートの --portrait --stills・--clear（最小 2.07m）を確認。ヒットは rlHit（口の角に針、拡大で確認）
- [x] 固定コメント data/sns/yt-comments/cg-tairaba-awasenai.txt・affiliate.py（ASIN は検索結果で照合のみ。掲載前に目で確かめる）
- [x] Blender のサムネ用の場面 scenes/tairaba_awase.py（LURE_REAL = True。bpy は未確認）
- [ ] push（2026-11-29 の実行ではリポジトリへの書き込み権限がなく push できなかった。差分はプロジェクトの claude/cg-handoff/cg-tairaba-awasenai-work.patch）
- [ ] cg-video.yml（slug=cg-tairaba-awasenai, chunks=8）→ cg-compress.yml → long-media を確かめる
- [ ] cg-blender-open.yml mode=test samples=24 → サムネの口の角と針を確かめる → mode=full samples=64、check 画像と最小すきま 0.2m 以上
- [ ] オーナーに報告して go を待つ（go が出たら ORDER へ）

## 作りかけ：cg-komase（特別制作）
2026-11-29 オーナー指示の1回きりの特別制作（毎日の「3DCG動画の制作」の企画選びとは別）。台本はプロジェクト「ツレドキ」の claude/cg-handoff/cg-komase.md（承認済み）。**ORDER には入れない。オーナーの go 待ち**。
- [x] 部品（parts の1コミット）の上に作った。接頭辞は km_ が cg-kakou で使われているので **kmk_**
- [x] 事実確認 → fish-knowledge.md「船のアジ釣りのコマセと同調」。確かめられなかった3つ（関西の船アジのカゴの位置・同じタナで煙幕がまとまる・コマセばかり食べる）は台本の言い方を変えた（「つけ方は釣り方・地域で違う。カゴの下にサビキが垂れる例」「一人だけタナがずれると釣れにくい、と言われる」「流れたコマセにアジがついて船から離れる、と言われる」（シマノ））
- [x] content/cg/cg-komase.json（約2分29秒）・short-cg-komase.json（約42秒）
- [x] main.js の kmk_*（FT_SEQ.kmk_douchou・kmk_zure）とサムネ kmk_thumb。ローカルで --stills・--thumb・ショートの --portrait --stills・--clear を確認。ヒット（kmk_doucho の k2・kmk_tana の k1・kmk_thumb）は sbHit（rlHit）で、口の角と針先のずれ 0mm（式）、拡大の静止画でも口に針
- [x] Blender の場面 scenes/komase.py（check_scene.py：最小すきま 2.575m、口の角と刺さる所のずれ 0.00mm）と opening.py のつなぎ込み（SABIKI_REAL・CAGE・trunk・komase の粒）。**bpy の部分は未確認**
- [x] 固定コメント data/sns/yt-comments/cg-komase.txt・affiliate.py（ASIN は検索結果で照合のみ。掲載前に目で確かめる）、narrate.py の読み（潮下・潮上・魚礁・釣り座・甲板・煙幕）
- [ ] push（2026-11-29 の実行ではリポジトリへの書き込み権限がなく push できなかった。差分はプロジェクトの claude/cg-handoff/cg-komase-work.patch）
- [ ] cg-video.yml（slug=cg-komase, chunks=8）→ cg-compress.yml → long-media を確かめる
- [ ] cg-blender-open.yml mode=test（samples=24）→ 6コマとサムネで、カゴ・針・コマセの粒・口の角と針を確かめる（opening.py の新しい所でエラーが出たら直す）→ mode=full（samples=64）、最小すきま 0.2m 以上
- [ ] オーナーに確認用の報告（長尺・ショート・サムネ）→ go が出たら ORDER へ（それまで ORDER に入れない）

## 作りかけ：cg-tiprun（特別制作。2026-11-29 オーナー指示。台本承認済み）
【見える化】ティップランのエギ、アオリイカの目の高さから見るとこう見える（content/cg/cg-tiprun.json・short-cg-tiprun.json、main.js の tq_*）。
**これは A-1 の企画ではない特別制作。ORDER には入れない（オーナーの go 待ち）。** ほかの作りかけより先にこの続きを進めてよい。
- できていること（読み取り専用の予定タスクで作成。claude/cg-handoff/cg-tiprun-work.patch）：台本（事実確認で一部の言い方を直した）、ショット tq_hook〜tq_sum と tq_thumb、ドテラ流しの計算（ftSim の opt.tipv・opt.dline、FT_BODY.egiTq・egiTipH、FT_SEQ.tq_v03・tq_v08・tq_v08h）、イカの目の高さのカメラ（tqPov）、抱く場面（tqAttack：Squid Kit の attack → hold、egHug で egTip を置く。egHugPoints で針先と腕のすきま 1.5〜1.8mm・4mm 以内の針先 21本）、確かめ用の tq_hugcheck、固定コメント data/sns/yt-comments/cg-tiprun.txt、fish-knowledge.md の「船のティップランエギング」の節。ローカルの --stills・--thumb・縦の --stills は確認済み。
- 冒頭とサムネは three.js（tq_hook の最初がイカの目の高さ、tq_thumb は attack の grab の瞬間の寄り）。Blender にアオリイカの形がまだないので、**blender_open は付けていない**（cg-blender-open は回さない）。
- [ ] push（patch を git am したあと）
- [ ] cg-video.yml（slug=cg-tiprun、chunks=8）→ 書き出しの静止画・サムネを見る（Squid Kit の場面は分割の境目の2コマを並べて、つながるか確かめる）
- [ ] cg-compress
- [ ] ショート short-cg-tiprun の書き出し（cg-short.yml の手順どおり。投稿はしない）
- [ ] オーナーに確認用の報告（動画とサムネのリンク）。**go が出るまで ORDER に入れない**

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
