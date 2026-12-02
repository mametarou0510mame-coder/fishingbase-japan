# 3DCG 動画：作りかけの引き継ぎメモ

**どの回のセッションでも、3DCG の作業を始める前にこのファイルを読む。** 作りかけがあれば、新しい企画を選ばずに「次にやること」から続ける。
作業が1つ進むたびに、このファイルのチェックを更新して commit・push する（利用上限で止まっても、別のモデル・別のセッションが続きから再開できるようにするため。2026-11-16 オーナー依頼）。

## 台本承認待ち（特別制作）：cg-nayami-kakaranai（釣れないのだ。#2「アタリがあるのに掛からない」。2026-12-02 定期タスク）
- [x] 第1回は VRM（scripts/cg/vendor/zunko/）がまだ置かれていないので止まったまま → 次の回の台本に進んだ
- [x] docs/strategy/nayami-series.md を作った（相方＝東北きりたん、題材の順、スコアの流れ）
- [x] 台本案 docs/strategy/scripts/cg-nayami-kakaranai.md（夕方の堤防のちょい投げ・チヌ。3択は「コツンの瞬間、魚は何をしている？」答えB。原因：合わせが早い／糸ふけ／エサが長く針先が隠れる。約2,750字・見積もり約9分〜9分30秒）
- [x] 事実：fish-knowledge.md「堤防のちょい投げ」の節（シマノ・TSURI HACK・Honda・BE-PAL）
- [x] オーナーに全文を送り、承認か直しを頼んだ（2026-12-02）
- **次にやること**：承認が出たら content/cg/cg-nayami-kakaranai.json・main.js の新しいショット（接頭辞 nk_、nt_* の部品を使い回す）・ちょい投げ仕掛けの ftSim（糸ふけと合わせ）・Blender の場面（チヌがエサの端をくわえる瞬間＝サムネ）。承認前は本編を作らない。

## オーナーの go 待ち（特別制作）：cg-nayami-tonari（2026-12-01 手動起動の指示。新しい連載「釣れないのだ。」の第1回・ショートなし・ORDER に入れない）
- [x] 台本：オーナーが 2026-12-01 夜の手動起動で全文を渡したので docs/strategy/scripts/cg-nayami-tonari.md に置いた
- [x] dp_* の部品が main にあることを確認
- [x] 「確かめるところ」：大きくしゃくる→ずれる は シマノ（一気に出しすぎると流れたエサにアジが付いて離れる）・Honda（寄せエサとハリが同じ層が大前提、軽く1〜2回シャクる）で確かめた。「潮下が有利」は資料が見つからず、ナレーションに「潮下は、エサが流れてくるから有利、と言われるのだ。」を足した（fish-knowledge.md）
- [x] content/cg/cg-nayami-tonari.json・main.js の nt_*（dp の世界の x=-60 に堤防。外の場面も dp の光と影）・Blender の場面 scenes/tonari.py（2本のサビキ。opening.py に rig2 を足した）
- [x] 師匠の声：narrate.py に話者の切りかえ（guide.speaker・scene.speaker）を足した。ずんだもん 3・師匠 13（青山龍星）・速さ 1.05
- [x] 静止画の確認（口と針の拡大：nt_small・nt_redo の view=mouth で確認、__hitGap 0）
- [x] cg-video（chunks 16）46647274931（6分9秒）→ cg-compress 46658785847 → cg-blender-open test 46647737117・46651112329（2本が入るよう引いた）
- [x] cg-blender-open full：コマ 46661222966（260コマ・平均 368秒/コマ）。差しかえ（apply）は Install が40分止まったので取り消し、frames_run=46661222966 で 46693902987 を流して完了。最小すきま 1.498m。long-media の cg-nayami-tonari.mp4.part-00/01・cg-nayami-tonari.jpg が差しかえ後
- [x] 固定コメント data/sns/yt-comments/cg-nayami-tonari.txt（ASIN を affiliate.py に追加）
- [x] オーナーに送った（2026-12-01）。**go 待ち**：ORDER に入れない・投稿しない。go が出たら ORDER へ（ショートなし）
- 尺：本番の声で約6分10秒（台本の言葉を自然な速さで読むと 約5分30秒。間を足して約6分）。オーナーの「8分以上・約9分」に届かないので、報告で相談する。
- ヒットの見せ場を Blender にする仕組みはないので、ヒットは dp の three.js（nt_redo）。Blender は冒頭（nt_open、9.5秒）とサムネイルだけ。
- 2026-12-01 夜 オーナーの直し：①「◯メートル上」は「うえ」（narrate.py 済み）②8分以上にする（きりたんのコツを4つ足す）③隣の人と師匠を **東北きりたん**（公式3Dモデル）1人にまとめ、冒頭に2人がゲームのように出てきて会話するパートを足す。そのあとの実践は今の 3D。台本案 docs/strategy/scripts/cg-nayami-tonari-v3.md（オーナー確認待ち）
- 公式の3Dモデル（この環境からは zunko.jp・booth.pm につながらない → オーナーにダウンロードを頼んだ）：ずんだもん（人型）VRM https://tohozunko.booth.pm/items/3733351 、東北きりたん VRM https://tohozunko.booth.pm/items/1051851（MMD の無料 zip https://zunko.jp/sozai/model/kiritan_pmx_1.zip もある）。置き場所 scripts/cg/vendor/zunko/。利用条件 https://zunko.jp/guideline.html（個人の YouTube の広告は非商用の範囲・申請なし。アフィリエイトが範囲内かは未確認）
- 2026-12-01 夜 オーナー「進めといて」→ 台本 v3 で JSON を作り直した（会話 nt_talk ×6、きりたんのコツ nt_tip1〜4、師匠のセリフはきりたんの言葉に）。見積もり 約8分03秒（きりたんの新しいセリフは本番の声の長さ未確認）。
- narrate.py：話者を名前で書ける（"speaker": "東北きりたん" → エンジンの /speakers から番号を引く）。
- main.js：scripts/cg/vendor/zunko/zundamon.vrm・kiritan.vrm があれば GLTFLoader で読み、骨と表情（口の「あ」・まばたき）を VRM の拡張から引いて動かす（ntChar・ntVrmPose）。なければ仮の人形。**VRM での見た目はまだ一度も確かめていない**（向き・腕の角度・手の位置・カメラの寄りは、届いてから合わせる）。
- 2026-12-02 オーナーと相談：きりたんの VRM は有料（3,300円）→ **公式の無料 MMD モデル（zunko.jp の kiritan_pmx_1.zip）を使う**（オーナー選択）。モデルは公開リポジトリに入れず、書き出しのとき fetch_zunko.sh で取ってくる。MMDLoader（r160）を vendor/addons に追加し、main.js の ntPmxLoad で読む。静止画の確認は cg-stills.yml（cg-stills ブランチ）。ずんだもんの VRM は無料（pixiv ログインが要る）→ オーナーが帰ってから用意。**公開リポジトリに置けないので、置き場所を相談中**。
- 2026-12-02 昼：オーナーがずんだもん（人型）の MMD 版（Zundamon_2025_MMD_A.pmx と tex/ の png 2枚）をチャットに添付 → このセッションのローカル（scripts/cg/vendor/zunko/zundamon/、.gitignore）で読めることを確認。MMD の向きは +z が正面・左腕が +x、腕は左 z 負・右 z 正で下がる、x 負で前（pmx_check で確認）。きりたんは拡散色が黒の古いモデルなので白に直して色が出た（cg-stills 46880xxxxx の at 12・30・60）。**ずんだもんのファイルを書き出し（GitHub Actions）で読む置き場所がない**（公開リポジトリに置けない）→ オーナーが「暗号化して置く」を選んだ。zundamon.tar.enc を置き、fetch_zunko.sh が Secrets の ZUNKO_KEY で戻す（cg-video・cg-stills）。オーナーが ZUNKO_KEY を登録済み（2026-12-02）。cg-stills で2人とも公式モデルで出ることを確認。腰巻きライフジャケット（ntPmxVest）と肌の明るさ（emissiveMap）を足した。cg-video 46892358141 は VOICEVOX の古い版（cpu-ubuntu20.04）に東北きりたんの声がなく失敗 → cg-video.yml を cpu-latest にして **46892883297 で完了（8分02秒）**。cg-compress 46910734396 完了。Blender 差しかえ（frames_run=46661222966）46913439580 完了（最小すきま 1.498m）。long-media の cg-nayami-tonari.mp4.part-00/01・cg-nayami-tonari.jpg が公式モデル版。**オーナーに確認用（720p）を送った（2026-12-02）。go 待ち**：ORDER に入れない・投稿しない。登録されたら cg-stills で2人並びの静止画を全部見て直す → cg-video（chunks 20）→ cg-compress → Blender 差しかえ（frames_run=46661222966）→ オーナーに送る。
- **次にやること**：オーナーが VRM を置いたら → ローカルで静止画（nt_talk・nt_pier 系）を見て直す → cg-video（chunks 20）→ cg-compress → Blender は前のコマ（frames_run=46661222966）で差しかえだけ（冒頭の章の長さが変わらないので使える）→ オーナーに送る。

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
