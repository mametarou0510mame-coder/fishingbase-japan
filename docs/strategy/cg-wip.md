# 3DCG 動画：作りかけの引き継ぎメモ

**どの回のセッションでも、3DCG の作業を始める前にこのファイルを読む。** 作りかけがあれば、新しい企画を選ばずに「次にやること」から続ける。
作業が1つ進むたびに、このファイルのチェックを更新して commit・push する（利用上限で止まっても、別のモデル・別のセッションが続きから再開できるようにするため。2026-11-16 オーナー依頼）。

## 作りかけ（どこに投げる）cg-doko-massugu（dm_*）2026-11-30 開始
題材：dokoni-nageru.md の題材1「まっすぐな堤防」。上から見えるヒント3つ＝①先端の泡の筋（潮目）②水の色の境目（濃い＝深い）③堤防の継ぎ目 → 断面：先端の沖のかけあがりと筋の下の小魚／足元の継ぎ目のすき間と捨て石。A＝先端から正面の遠く（よくある間違い）、B＝先端の泡の筋、C＝足元の継ぎ目。Blender の冒頭はなし（0秒から上空）。
- [x] main.js に dm_* と dm_thumb
- [x] content/cg/cg-doko-massugu.json（2分59秒）・short-cg-doko-massugu.json（27.9秒）
- [x] fish-knowledge.md に出典を追記（「まっすぐな堤防の見どころ」）・固定コメント data/sns/yt-comments/cg-doko-massugu.txt
- [x] ローカルの静止画の確認（長尺・ショート・サムネ。最小すきま 0.34m。ヒットは口に針を拡大で確認）
- [ ] cg-video（chunks=8）→ 実行ID：46368963602（2026-11-30 15:48 起動）→ cg-compress
- [ ] DOKO・NOT_BEFORE（2026-12-02 水）・dokoni-nageru.md
次にやること：cg-video 46368963602 の完了を待ち、 cg-compress（run_id・slug）。long-media に mp4.part-*・jpg・chapters を確かめてから DOKO に入れる

## 作りかけ（アカデミー）R17「ヒラメの目は、生まれたときは両側にある？」cg-hirame-me（hm_*）2026-11-30 開始
企画：cg-video-plan.md A-2 の1番。事実は fish-knowledge.md「ヒラメの目の移動」だけ。ヒラメは Fish Kit にないので、three.js で作る模式図のヒラメ（hmFish：仔魚→変態→稚魚）と、Blender では同じ式で形を作る scripts/cg/blender/hirame_mesh.py を使う。
- [x] main.js に hm_* と hm_thumb（模式図のヒラメ hmMake・hmPut・hmLarva・hmAdult・hmHead）
- [x] content/cg/cg-hirame-me.json・short-cg-hirame-me.json
- [x] Blender の場面 scenes/hirame.py（形は hirame_mesh.py で作る。opening.py の PROC_FISH）。check_scene 最小すきま 0.295m
- [x] ローカルの静止画の確認（長尺・ショート・サムネ。three.js の最小すきま 0.302m）
- [x] cg-video（chunks=8）→ 実行ID：46355549543（成功）
- [x] cg-compress → 46357277720（成功。long-media に cg-hirame-me.mp4.part-*・.jpg・-chapters.txt。長さ 3分38秒、冒頭の章 0:12）
- [ ] Blender test → full → test 4回（46355565226・46357268635・46359071451・46361244252。目の大きさ・色・ひれの色・向きを直した。最後は右向き）。full（samples=64）46363248724 を起動（2026-11-30 15:00ごろ。2時間ほど）
- [ ] ORDER・固定コメント・cg-video-plan.md の表
次にやること：full 46363248724 の完了を待ち、cg/open/cg-hirame-me-check-*.jpg と summary（すきま 0.2m 以上）を見てから ORDER に入れる（cg-ikanago のあとの未投稿の cg-* の最後）。cg-video-plan.md の A-2 から消して制作済みへ
- 固定コメント data/sns/yt-comments/cg-hirame-me.txt は push ずみ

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
