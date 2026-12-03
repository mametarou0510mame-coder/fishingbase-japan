# 3DCG 動画：作りかけの引き継ぎメモ

**どの回のセッションでも、3DCG の作業を始める前にこのファイルを読む。** 作りかけがあれば、新しい企画を選ばずに「次にやること」から続ける。
作業が1つ進むたびに、このファイルのチェックを更新して commit・push する（利用上限で止まっても、別のモデル・別のセッションが続きから再開できるようにするため。2026-11-16 オーナー依頼）。

## 12/4 投稿予定（オーナー go 済み）：cg-nayami-kakaranai（釣れないのだ。#2「アタリがあるのに掛からない」。2026-12-02〜03 定期タスク）
- [x] 第1回は VRM（scripts/cg/vendor/zunko/）がまだ置かれていないので止まったまま → 次の回の台本に進んだ
- [x] docs/strategy/nayami-series.md を作った（相方＝東北きりたん、題材の順、スコアの流れ）
- [x] 台本案 docs/strategy/scripts/cg-nayami-kakaranai.md（夕方の堤防のちょい投げ・チヌ。3択は「コツンの瞬間、魚は何をしている？」答えB。原因：合わせが早い／糸ふけ／エサが長く針先が隠れる。約2,750字・見積もり約9分〜9分30秒）
- [x] 事実：fish-knowledge.md「堤防のちょい投げ」の節（シマノ・TSURI HACK・Honda・BE-PAL）
- [x] オーナーに全文を送り、承認か直しを頼んだ（2026-12-02）
- [x] オーナー：「アサリで狙うカワハギ釣りにしようか」→ 案2（堤防の足元・胴付き・アサリのカワハギ。結論は「待たずに聞き上げる」）に書き直し、出典を fish-knowledge.md に。カワハギのモデルはオーナー指定の aquarium（CC0）から fishkit2 に取り込み中（fishkit2.yml）
- [x] **台本 案2（カワハギ）をオーナーが承認（2026-12-02）**。モデル：fishkit2 の kawahagi（content の "fish2": ["kawahagi"]）。今までの20種も新しい版に更新（オーナー OK。大きさは同じ、アジ・カタクチイワシが v2、ひれの見た目が変わる。前後比較はオーナーに送った）
- [x] 2026-12-03 content/cg/cg-nayami-kakaranai.json（61場面。セリフは台本と1字も違わないことを確かめた）。narrate.py に読み（胴付き・水管・糸ふけ・聞き上げる・岸壁・針先・0匹・1日・朝寝坊）
- [x] main.js に新しいショット **kh_***（nk_ は cg-nimaishio が使っているので kh＝カワハギ）。ftControl に tipTo（竿先の高さを変えて保つ）、FT_SEQ.kh_slack・kh_taut（オモリ5号、竿を置く→たるむ／糸ふけを取る→ついばみの力→聞き上げ）、frame に小窓（window.__inset：同じ時刻の竿先）、ntHang に魚の種類
- [x] 静止画の確認と直し（--stills は一度に全部だと落ちるので --at で分けた）。魚と海底のすきま：全場面 0.31m 以上（0.8秒おき。針の枝をオモリから 0.55m・0.8m に上げた）
- [x] Blender の場面 scenes/kawahagi.py（check_scene 0.222m）。opening.py に FISH_DIR（fishkit2）とエサ（bait）。test 47009305781 OK（サムネはアサリをくわえたカワハギの寄り＋「待つな」）。そのあと、仕掛けが上がるときカメラが針を追うように直した
- [x] 固定コメント data/sns/yt-comments/cg-nayami-kakaranai.txt・ASIN
- [x] 書き出し 47016266260（9分05秒）・圧縮 47033804735・Blender full 47033819014（1コマ平均 367 秒、最小すきま 0.214m）。long-media に cg-nayami-kakaranai.mp4.part-00/01・.jpg・-chapters.txt、cg/open/cg-nayami-kakaranai-*
- [x] オーナーに確認を頼んだ（2026-12-03）
- [x] 2026-12-03 オーナー指示（例外）：#1・#2 を 12/3・12/4 に1本ずつ投稿（go 済み）。#1 cg-nayami-tonari を long-upload force で投稿 https://youtu.be/CH6Ecfyce8s（記録に extra）。ショート short-cg-nayami-tonari（帯の深さの切り抜き）は cg-short 47088294251 で続けて投稿
- [x] ショート content/cg/short-cg-nayami-kakaranai.json（kh_peck→kh_kiki の切り抜き、29秒）。縦の kh_peck で「かじった回数」と下の注記が重なる（main.js の縦の位置。直すなら別セッションの直しが終わってから）
- [ ] 別のセッション（オーナーとの会話）が 12/3 にカワハギの口と針の位置を直した（e46f645）。**その直しで書き出し直し・Blender が済んだか確かめる**（12/3 19:33 に cg-video 47087201671 が e46f645 で書き出し直し中。終わったら cg-compress を回したか確かめる）（long-media の cg-nayami-kakaranai.mp4 の日付、cg-wip のこの節）。済んでいなければ、直した main.js で cg-video → cg-compress を回す（Blender は冒頭なので差しかえ不要なら前のまま）
- **次にやること**：12/4 の 18:17 ごろ、long-upload.yml を slug=cg-nayami-kakaranai, force=true, track=long で起動（ORDER には入れない）→ long-posts.json の記録に "extra": true → cg-short が起動したか確かめる → オーナーに URL と「収益化をオンに」。広告の切れ目は 4:01（差②の頭）。この節を消して cg-video-plan.md の「制作済み」に1行

## 台本承認待ち：cg-nayami-asamazume（釣れないのだ。#3「朝まずめを逃すと、1日釣れない？」。2026-12-03 定期タスク）
- [x] 台本案1 docs/strategy/scripts/cg-nayami-asamazume.md（堤防のサビキ。3択「朝まずめに釣れやすい、いちばんの理由」答えB＝明るさの変わり目。差：明るさの変わり目にいない／昼は見破られやすい／潮が止まる時間に来た。持ち帰り：潮見表で潮が動く時間を1つ調べて行く。約2,950字）
- [x] 事実：fish-knowledge.md「朝まずめ・時合」の節
- [ ] オーナーの承認か直し（#2 の go と一緒に送った）
- **次にやること**：承認が出るまで本編は作らない。承認後、content/cg/cg-nayami-asamazume.json と nt_*・kh_* を使ったショット（接頭辞を決める）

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
