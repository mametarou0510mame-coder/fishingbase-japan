# 3DCG 動画：作りかけの引き継ぎメモ

**どの回のセッションでも、3DCG の作業を始める前にこのファイルを読む。** 作りかけがあれば、新しい企画を選ばずに「次にやること」から続ける。
作業が1つ進むたびに、このファイルのチェックを更新して commit・push する（利用上限で止まっても、別のモデル・別のセッションが続きから再開できるようにするため。2026-11-16 オーナー依頼）。

## 作りかけ：cg-neuo-fuyu（特別制作。2026-11-29 オーナー指示。オーナー OK（もう少し明るく → NIGHT 0.6・常夜灯 200000W で full 中））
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
