# 3DCG 動画：作りかけの引き継ぎメモ

**どの回のセッションでも、3DCG の作業を始める前にこのファイルを読む。** 作りかけがあれば、新しい企画を選ばずに「次にやること」から続ける。
作業が1つ進むたびに、このファイルのチェックを更新して commit・push する（利用上限で止まっても、別のモデル・別のセッションが続きから再開できるようにするため。2026-11-16 オーナー依頼）。

## 投稿の仕組みのメモ（2026-12-22）
- サイトの公開が 12/19 昼で止まっているあいだも投稿できるようにした（8c5b27d）：「明日の釣れる時間」は、サイトの today.json が古ければ ig-images.yml が main のデータからその場で作る。豆知識リールは、サイトに動画が無ければ GitHub の URL で出す。
- 2026-12-29：リールの失敗「2207076」は、サイトの URL を Instagram に渡した回だけで起きていた（12/19・12/29）。reels.media_urls で GitHub の URL を先に使い、動画処理の失敗は1回だけ送り直す（公開前の失敗なので二重にならない）。cg_short.py も同じ。豆知識 No.74〜83 を足した。ig-clips は 1/12（short-cg-rigan-tide）・1/13（short-cg-neuo-time）を足した。
- カルーセルの在庫（12/30）：豆知識14・コラム20。7日分は足りている。
- ig-clips は 1/19 まで入れた。次は 1/20（水）。

## 作りかけ：cg-chakutei（**2027年1月6日（水）18:17 の枠**。「狙いどおりに落ちたのに、なぜルアーはそこにいない？」。2026-12-30 開始）
- 作り方は cg-kata.md の軽い版。型は「リプレイ判定」（同じ1投を上と海の中から時計つきで見直し、2投目で直す）。約2分15秒、広告の切れ目なし、声は青山龍星。**お試しのフック4項目（12/29 オーナー）を使う1本**。
- [x] 12/30：テーマ選び・事実（fish-knowledge.md「投げたルアー・仕掛けの横のずれ」）・台本 docs/strategy/scripts/cg-chakutei.md 第2版（レビュー係1回目の7点を反映）
- [x] 12/31：content/cg/cg-chakutei.json（8場面・無音の見積もり 1:43。声の正本は content。台本第2版から、注意の話を2投目の前へ移し、まとめを問いかけ1文に縮めた）・main.js の ct_*（縦も）・ショート2本（short-cg-chakutei／-b、1/7・1/8）・サムネ3案（thumb_shot v=1〜3、本命は v=2）・固定コメント
- [x] 12/31：動画レビュー2人（静止画、2巡で2人とも納得。音は未確認）・模擬パネル（1位 t2「そっちじゃない」）。魚と砂・根のすきまは最小 0.374m、ガシラの口と針先の差 0
- [x] 書き出し 12/31：cg-video run 52876223344（2:01、-24 LUFS 前後）・cg-short run 52876225932（27秒・28秒）。黒画面・長い無音・止まった画面なし。読みは pyopenjtalk で全文確認（耳では未確認）。project-files claude/cg-chakutei/ に置いた
- [x] 12/31 15時：オーナー指摘「だしが」→「糸の出（いとので）が止まったら」、着底・着水の途切れも直して書き出し直し。cg-video run 52913439265（2:02、公開にはこちらを使う）・cg-short run 52913441740
- [x] **12/31 16:12 オーナー go（カード「OK、予約まで進めて」）** → weekly-slots 2027-01-06。cg-compress(52913439265) → long-upload（publish_at 1/6 18:17）→ サムネ v=2。ショートは 1/7・1/8 21:17 に自動で予約される。**[済] 12/31 16:18 長尺を予約（YouTube W436H_HrpTE、サムネも設定ずみ）**
- [ ] 終了画面（cg-doko-uchisoto qLm8eSoJFHI）・収益化・再生リスト・固定コメントは Studio で

## 作りかけ：cg-shiome-yane（**2027年1月2日（土）18:17 の枠**。「潮目の線だけ狙うのはもったいない？」。2026-12-26 開始）
- 作り方は cg-kata.md の軽い版。型は「ひとつづきのカメラ」（海面の筋 → もぐる → 断面 → ルアーと戻る）。約2分20秒、広告の切れ目なし、声は青山龍星。
- [x] テーマ選び・事実（fish-knowledge.md「潮目の海の中」）・台本 docs/strategy/scripts/cg-shiome-yane.md 第2版（レビュー係1回目の6点を書きかえ文どおり反映）
- [x] 12/27：content/cg/cg-shiome-yane.json（9場面・無音の見積もり 1:57）・main.js の sy_*（PORTRAIT の分岐も）・ショート2本（short-cg-shiome-yane／-b、1/3・1/4）・サムネ3案（thumb_shot v=1〜3）・固定コメント。静止画で横・縦とも確認ずみ
- [x] 動画レビュー・模擬パネル・書き出し（12/27）。**[済] 12/29 オーナー go → 1/2 18:17 に公開予約（YouTube LVFtc7G1yY4）。終了画面・収益化も済み。固定コメントは公開後**

## 作りかけ：cg-kawa-bachi（カワドキ #4。**2027年1月2日（土）12:17 のカワドキの枠**。「バチ抜け」。2026-12-26 開始）
- 作り方は cg-kata.md の軽い版。型は「一夜のリレー」（ゴカイ → 潮 → スズキ → 釣り人）。約2分10秒、声は青山龍星。
- [x] テーマ選び・事実（fish-knowledge.md「バチ抜け」）・台本 docs/strategy/scripts/cg-kawa-bachi.md 第2版（レビュー係1回目の7点を書きかえ文どおり反映）
- [x] 12/28：content（8場面・無音の見積もり 2:04）・main.js の kb_*・ショート2本（short-cg-kawa-bachi／-b）・サムネ3案・固定コメント（ca3a608）
- [x] 動画レビュー2人（静止画。2人とも条件付き → 指摘を全部反映）・サムネ模擬パネル（1位 t1「泥の底から出てきた」）
- [x] 書き出し：cg-video run 52197032154（2:27、-24.1 LUFS、黒画面・静止・長い無音なし）・cg-short run 52197034675（38秒・37秒）。project-files claude/cg-kawa-bachi/ に置いた
- [x] 12/29 オーナー go → 1/2 12:17 に公開予約（YouTube -BJqtsURQaY）。サムネ・再生リスト「カワドキ｜川シリーズ」・終了画面（fKPq7cc4UJw、2:17〜）は設定済み。収益化もオン（12/29 オーナー了解、申告は該当なし）。ショートは Instagram に 1/2（1本目）・1/19（-b）。固定コメントは公開後に貼る（data/sns/yt-comments/cg-kawa-bachi.txt）
- [x] 12/28 11時すぎに最終チェックを依頼 → 12/29 09:58 オーナー go

## 作りかけ：cg-shiodomari（**2026年12月30日（水）18:17 の枠**。「満潮なのに、潮が止まらない海がある」。2026-12-23 開始）
- 作り方は cg-kata.md の軽い版（台本1人 → 動画2人 最大2巡 → サムネ模擬パネル → オーナー）。型は「同じ時刻の2つの海」（左右分割と時計）。約2分半、広告の切れ目なし。
- [x] テーマ選び（候補3つと理由は台本の頭）・事実の確認（fish-knowledge.md「満潮・干潮と、潮が止まる時刻（転流）のずれ」。神戸と江井の満潮の差は public/data/tides から計算）
- [x] 台本 docs/strategy/scripts/cg-shiodomari.md 第3版（台本レビュー係が2回目で承認、条件も反映ずみ）
- [x] 12/24：content/cg/cg-shiodomari.json（全場面 nodim、voice 青山龍星）・main.js の sd_*（PORTRAIT 分岐も）・ショート2本（12/31・1/1）。注：神戸の満潮 8:38 に「播磨灘は止まっている」絵を作らない（左の海は「潮見表のイメージ」）
- [ ] できれば 2027-01-09 の明石海峡の転流時刻を海上保安庁の潮流推算（https://www1.kaiho.mlit.go.jp/KAN5/tyouryuu/stream_akashi.html）で照合（この環境からは通信が許可されていない。確かめるまで「目安では11時半ごろ」のまま）
- [x] 静止画（横・縦）、サムネ3案（thumb_shot v=1〜3）、固定コメント
- [x] 第1版 cg-video 51475220190（2:32）→ 動画レビュー2人（1巡目、2人とも条件付き）→ 第2版で直した（地図を11:30で止める、転流の瞬間に海面の絵、堤防は左右2分割で泡と道糸の差、冒頭2秒に2つの海、13:21以降の札、食いつき、まとめの言い方）。サムネの模擬パネルは済み（本命 v2）
- [x] 第2版 cg-video 51489013120（2:34）→ 2巡目も2人「条件付き」→ 第3版で全部直した（冒頭の分割を3秒・「神戸は、満潮」、例の時刻 13:50、泡の形、まとめを1行ずつ＋問いかけは堤防の絵、次の動画の枠にチヌ）。2巡で打ち切り
- [x] 第3版 cg-video **51501764655**（2:34。go 後の cg-compress はこの run_id。12/24 に圧縮済み 51511353009）・cg-short 51501767822（49秒・34秒）。全カット確認ずみ。12/24 14時ごろオーナーに最終チェックを依頼、**12/24 21:38 JST オーナー go（カード、サムネ1位）**
- **[済] YouTube vh2kTD9SCMw、公開予約 12/30 18:17（long-upload 51586866266、thumbnail ok）。残りは自動のショートとオーナーの Studio 作業だけ。**
- （済）go のあと：weekly-slots.json 2026-12-30 → long-upload → yt-thumb（thumb_shot v=2 を docs/strategy/thumbs/ に。オーナーが別の案を選んだらその v）。ショートは 12/31・1/1
- 済み：サムネ＋模擬パネル → **12/28 までにオーナーの最終チェック**（go まで weekly-slots に入れない）

## 作りかけ：cg-kanpa（**2026年12月26日（土）18:17 の枠**。「冬の海の中で何が起きている？ 鳴門では8℃を切るとマダイが浮くことも」。2026-12-19 開始）
- 12/19 11:58 JST オーナー「長尺、作り出しておいて」→ 同じ日に制作を始めた。作り方は cg-kata.md（フルのチェック）・cg-lessons.md。
- [x] 台本 docs/strategy/scripts/cg-kanpa.md 第5版（謎の連鎖）。台本レビュー役3人（事実／引きつけ・テンポ／方針・重なり）を3巡、3人とも承認。
- [x] content/cg/cg-kanpa.json（9場面、無音 1:41）・short-cg-kanpa（浮き鯛は何℃？）・short-cg-kanpa-b（冷えたマダイはエサを食べる？、fish2 kawahagi）。main.js の kp_*（kpTherm 温度計・kpCold・kpCurrent・kpMadai、断面は cg-suion の dio）。ローカルの静止画で全場面と縦を確認。Blender の冒頭は使わない（cg-ito-mieru と同じく three.js だけ）。
- [x] サムネ5案＋模擬パネル（thumb-panel.md 2026-12-19。1位 t3 → 直した t5 を thumb_shot に）。画像はプロジェクト資料 claude/cg-kanpa/。固定コメント data/sns/yt-comments/cg-kanpa.txt。
- [x] 書き出し第1版 cg-video 50436177721 → 動画レビュー役5人を7巡（第2〜8版、毎回5人とも「条件付き」、指摘は細かくなった）→ 第9版 cg-video 50478230782（12/19 20:2x JST）。残りの指摘は一覧にしてオーナーへ。
- [x] オーディエンス100人（第8版のコマ表）：開く55%・平均視聴71%（開いた人）・次の動画へ47%（開いた人。全体では28%）。
- [ ] ショート cg-short（publish=false、第9版のコードで）→ オーナーの最終チェック（12/24 まで）。**[済] 12/21 オーナー go、YouTube KdE2PomvNsQ を 12/26 18:17 に予約ずみ。** ショートは 12/27・12/28 21:17。
- カワドキの 12/26（土）12:17 枠は空き（間に合わなければ 1/2（土）へ）。

## 作りかけ：cg-kawa-wakasagi（カワドキ #3。**2026年12月26日（土）12:17 のカワドキの枠**。間に合わなければ 2027-01-02（土）。2026-12-20 開始）
- 12/20 定期タスク：今日＋7日までにカワドキ 12/26 の枠が空いていたので、早い日付から補う決まりで始めた。作り方は cg-kata.md の軽い版（台本1人 → 動画2人 最大2巡 → サムネ模擬パネル → オーナー）。
- [x] テーマ選び（3候補：ワカサギ／冬の河口のシーバス／寒ブナ → ワカサギ。理由は台本の頭）。事実は fish-knowledge.md「ワカサギ」の節（2026-12-20 追記）。
- [x] 台本 docs/strategy/scripts/cg-kawa-wakasagi.md 第3版（型：1匹の1年を早回しで追う。約3分）。台本レビュー係1回目・2回目とも「直しが要る」→ 2回目の書きかえ文どおり直して承認の条件を満たした。
- [x] content/cg/cg-kawa-wakasagi.json（8場面・無音の見積もり 2:14）・short-cg-kawa-wakasagi（冬のワカサギは何歳？）・-b（急に釣れなくなったら？）・main.js の kw_*（部品は wg*。**Fish Kit にワカサギは無い**ので同じキュウリウオ科の shishamo のモデルを使い、画面に「ワカサギに近いなかまの3Dモデル」と出す）。ローカルの静止画で全場面と縦を確認して直した（2026-12-21）。
- [x] サムネ3案＋模擬パネル（thumb-panel.md 2026-12-21。1位 t3 左右比較「2月 川 1mm｜12月 湖 10cm たった10か月!?」→ 赤札「ワカサギ」と「卵（イメージ）」を足して本命、thumb_shot v=3）。画像はプロジェクト資料 claude/cg-kawa-wakasagi/。説明欄 yt_lead・固定コメント data/sns/yt-comments/cg-kawa-wakasagi.txt。
- [x] 第1版 cg-video 50702225259（2:36）→ 動画レビュー2人（視聴維持・オーナー目線）1巡目：2人とも「条件付き」→ 第2版で直した（まとめ・地図を詰め、使い分けの表と仔魚の昼夜を削る、冒頭と砂利の止め絵に動き、メーカーの解説の具体を注に）。
- [x] 第2版 cg-video 50707172697（1:59）・ショート cg-short 50707174964（27秒・30秒、publish=false、long-media preview/）→ 2巡目も2人「条件付き」→ 第3版で直した（地図を湖へ の次へ移して2行、まとめの言い直しを削る、暗いコマ、群れのカット、「アタリが止まったら」）。2巡で打ち切り（軽い版の上限）。
- [x] 第3版 cg-video 50716816487（1:47、success）→ **12/21 12:3x JST オーナーに最終チェックを依頼ずみ（本編・ショート2本・サムネ3案）。go 待ち**。go まで kawa-slots に入れない。go のあと：kawa-slots の 2026-12-26 → cg-compress（run_id・slug）→ long-upload → yt-thumb（サムネは thumb_shot v=3 を docs/strategy/thumbs/ に）。ショートは第2版のコードで書き出し済み（直した場面は本編だけ）
- [ ] 12/21 17:45 オーナー「編集前のカットが一瞬映るところが複数ある」→ 原因は render_cg.py が最初のセリフの前（約0.6秒）を kmap ではなく 0 番の絵で描いていたこと（消した問い・まとめの絵が出た）。f4a112d で直した。第4版 cg-video 50763209387（1:47、success。**go 後の cg-compress はこの run_id**）・ショート cg-short 50763213397（27秒・30秒）。全カットを1コマずつ確認ずみ。18:4x JST に送って go 待ち。

## 予約：cg-ito-mieru（「魚に釣り糸は見えている？」2分38秒。2026-12-18 オーナー依頼の特別制作）
- **2026-12-19 6:06 JST オーナー go。「ハゼの回と差し替え。ハゼの回は無し」→ 12/19（土）18:17 の枠を cg-haze から cg-ito-mieru に入れかえた。** cg-haze の記録は long-posts-retired.json へ（YouTube lMTwCE9oPdg の予約はオーナーが Studio で取り消す）。cg-haze を別の枠に入れ直さない。ショート short-cg-haze・-b も出さない。
- 第8版（cg-video 50312208068）。動画レビュー役5人「納得」、オーディエンス100人（模擬）は 開く61%・平均視聴62%・次の動画へ30%。サムネは docs/strategy/thumbs/cg-ito-mieru.jpg（im_thumb の案7。12/19 7:03 JST オーナー OK。yt-thumb で 20-Hsdm5pGs に付けた。long-media の .jpg は古い絵なので、アップロード後に yt-thumb で差しかえる）。固定コメント data/sns/yt-comments/cg-ito-mieru.txt。ショートは作っていない。終了画面（潮目の動画 XvL8P2kFZEE）はオーナーが Studio で付ける。
- **12/19 7:07 JST オーナー「ショートも作っておいて」→ short-cg-ito-mieru（見分けたのはどっち？）・short-cg-ito-mieru-b（先に沈む糸はどれ？）を main に入れた。12/20（日）・12/21（月）21:17 に reserve-shorts が自動で出す。** im_* は縦の画面に対応（imPop・imLab・imDuoNames・im_race の PORTRAIT 分岐）。試しの書き出し cg-short 50399148981（publish=false、long-media preview/）。オーナーはハゼの回を非公開にし、収益化をオンにした（12/19）。YouTube 20-Hsdm5pGs、公開 12/19 18:17。
- 9:23 の定期タスクは、この枠・cg-haze を触らない。

## 作りかけ：cg-fune-ito（船タチウオ「カウンター70mにテンヤはいる？」。**12月16日（水）の枠：cg-fune-ito を臨時タスクで制作中（2026-12-13〜）**）
- **2026-12-13 14:00 JST オーナーの最終チェック：「全然面白くない。台本から修正。型にとらわれず、引きつけ方と情報の取捨選択を。8分にならなくてもよい、ダレるよりまし」→ 案2 の動画（cg-video 49056759647 など）は出さない。Blender full 49065572043 は取り消した。**
- **2026-12-13 14:45 JST オーナー「なるほど、作り直してみて」→ 案3で 3D を作り直した**（content/cg の3本・main.js の f3_*・Blender scenes/fune_ito.py は2つのテンヤ（opening.py に lure2）・固定コメント・yt_lead・thumb-panel.md）。nkSim で確かめた：底から10m巻いたあと3分でテンヤは約12m浮く／底を取り直すとほぼ元の高さに戻り、カウンターは増える（redrop のとき liftL をもう一度巻くように直した）。
- **書き出し（案3）**：cg-video 49074006402 → cg-compress → cg-blender-open full（video_run＝49074006402。test 49074040162 は成功、すきま 0.645m）。ショート cg-short 49074008319（publish=false）。本編は無音の見積もり 2分49秒（声で3分強）。広告の切れ目なし。
- 書き出し済み（案3）：本編 3分07秒（cg-compress 49079519457、long-media に cg-fune-ito.mp4.part-*）・ショート A 37秒／B 36秒（preview/）。Blender full は 12/13 16:1x JST に実行（cg-blender-open の最新の run。終わると冒頭とサムネが差しかわる）。**12/13 16:2x JST オーナーに最終チェックを依頼ずみ**。
- **12/13 18:5x JST オーナー「テンヤは海底に対して水平のイメージ」→ 水平の姿勢に直して描き直し（1471694。main.js の fiDpHit・fi_hit・f3_hook・f3_thumb、opening.py の JIG_UP、scenes/fune_ito.py）**。cg-video 49095000190 → cg-compress 49104238004（本編 3分07秒、章は同じ）→ cg-blender-open full 49105183846（20:4x JST 開始、video_run＝49095000190。失敗したら frames_run で差しかえだけ）。test 49095020567 成功。ショート cg-short 49095001951（publish=false）。前の full 49080361563 は取り消した。オーナーに再チェックを依頼ずみ、go 待ち（go まで weekly-slots に入れない）。
- **12/13 20:58 JST オーナー go（「Ok」）。[済] ①〜④（Blender full 成功、12/14 1:5x JST に 12/16 の枠へ入れた）。⑤ も [済]：12/15 4:36 JST の long-upload 49372761979 で予約アップロード（YouTube 3QXW_MPBULM、公開予約 12/16 18:17 JST、thumbnail ok、posted.json に記録）。オーナーに「投稿テストの結果」を報告ずみ。この回の制作は終わり（ショートは 12/17・12/18 21:17 に自動）**：① cg-blender-open full 49105183846 の成功を確かめる（23:15 JST 時点で 15組中5組終わり、まだ描画中。失敗したら frames_run で差しかえだけやり直す）→ ② long-media の cg-fune-ito.jpg と冒頭を見る（テンヤは水平、針は口元）→ ③ data/sns/weekly-slots.json の "2026-12-16" に "cg-fune-ito" を入れて push（ほかの日付は触らない）→ ④ `python scripts/sns/yt_long.py week-plan 2026-12-13 7` で確かめる → ⑤ 12/15 12:47 JST ごろの long-upload のあと、long-posts.json で公開予約 12/16 18:17・サムネ・重複の関所を確かめ、臨時タスクのスレッドに「投稿テストの結果」を報告。ショートは 12/17・12/18 21:17。臨時タスクのスレッドが先に済ませていたらこの行に [済] が付く。
- **次にやること**：書き出しが終わったらオーナーに最終チェックを送る（go が出るまで slot に入れない）。9:23 の定期タスクは、この回を勝手に進めない（返事は臨時タスクのスレッドに来る）。
- オーナー指示 2026-12-13：旧プロジェクトの作りかけ（パッチ）は使わず一から作り直す。ツレドキ2 で最初の制作＝投稿テスト。**9:23 の定期タスクは同じ回を作らない**（続きがあればこの節の「次にやること」から）。
- go が出るまで weekly-slots.json に入れない・予約アップロードしない。ショートは 12/17（木）・12/18（金）21:17 の予定。
- [x] 台本 docs/strategy/scripts/cg-fune-ito.md → 台本レビュー係の承認（2回目で承認。事実は fish-knowledge.md「船のタチウオ：カウンターと糸の角度」）
- [x] 水中の光と群れの部品（cg-assets.md「水中の光と群れ（2026-12-13 追加）」：uw*・fi*・Blender のテンヤ lures.py "tenya"）
- [x] content/cg/cg-fune-ito.json（25場面、無音 7:45 → 声で約9:18の見込み、広告の切れ目は fi_q2「答え②」の頭＝無音 3:49 → 声で約4:35）・short-cg-fune-ito.json・short-cg-fune-ito-b.json・main.js の fi_*/uw*。Blender の冒頭 scenes/fune_ito.py（check_scene OK 0.363m）
- [x] 書き出し：cg-video 49056759647（8分25秒、広告の切れ目 4:08「答え②」）→ cg-compress 49064561062 → Blender test 49056199704（すきま 0.631m、NIGHT 0.45→0.35 に直した）→ **Blender full 49065572043（12/13 13:14 JST 開始。終わったら long-media の cg-fune-ito.mp4・.jpg が Blender の冒頭とサムネに差しかわる。失敗したら frames_run で差しかえだけやり直す）**。ショート cg-short 49056761399（publish=false、long-media preview/）
- [x] サムネ4案・模擬パネル（thumb-panel.md 2026-12-13。1位 t1 口掛けのアップ＝本番は Blender、2位 t2 断面「その70m、ほんと？」。画像はプロジェクト資料 claude/cg-fune-ito/）・固定コメント data/sns/yt-comments/cg-fune-ito.txt
- [ ] オーナーの最終チェック（12/13 13:5x JST に依頼ずみ。Blender の冒頭の前の版で確認をお願いした。go が出たら weekly-slots.json の 12/16（水）18:17 に入れて予約アップロードを確かめる＝投稿テストの結果）

（2026-12-13 オーナー go：**cg-haze を 12/19（土）18:17、cg-doko-kado を 12/23（水）18:17 の枠に入れた**（weekly-slots.json）。12/16（水）はオーナーの指示で cg-fune-ito の go を待つ（空けてある）。ショートは自動で haze → 12/20・12/21、doko-kado → 12/24・12/25 の 21:17。サムネは模擬パネル1位にした（long-media の cg-doko-kado.jpg＝t4 左右比較「魚はどっち？」、cg-haze.jpg＝t2「4か月で5倍!?」。前のものは cg/open/*-thumb-old.jpg）。）

（**2026-12-14 12:3x JST オーナー（9分12秒版を見て）：「1:45あたり何も表示されていない」「アユの子どもの図がおかしい」「砕波帯はさいはたい、氷魚はひうお」「長くてだれてる。テンポ良く端的に。8分超えなくていい」→ 作り直し（d7ce2a3）**
- 台本の改訂版 docs/strategy/scripts/cg-kawa-ayu.md の先頭（台本レビュー係 2回目で承認）。無音の見積もり 3分16秒 → 声で約3分40秒。広告の切れ目なし。先輩のセリフなし。
- 仔魚 kyLarva：四角い板のひれ → 膜ひれの形。ky_drift の K0・K6（夜9時）は低い所から見上げ・8倍・少し明るく。
- 書き出し：cg-video 49206971962・cg-short 49206974752（publish=false）。**次**：cg-compress → cg-blender-open（Blender full 49189966850 が終わったら frames_run＝49189966850・video_run＝新しい cg-video で差しかえだけ）→ オーナーに最終チェック（サムネ案に「夏のアユ、いまどこ？」を足す）

（2026-12-14 定期タスク：**cg-kawa-ayu の続き**
- Blender の冒頭：content の blender_open.scene が "amago" のままで、test 49078476469 はアマゴの川で書き出されていた → "ayu" に直した。ayu.py：奥の岩なし（ROCKS=False）・砂の起伏を弱く（SAND_DISP）・魚を +0.075m 上げてすきま 0.3m 以上（test 49185352156：0.306m）・カメラの近くの切り取り CLIP_START=0.004（頭が黒く欠ける・サムネに魚が写らなかった）。**次：test（12/14 10:4x JST 起動）の絵を見て full（video_run＝49048317402）**
- 説明欄の頭（yt_lead・出典10件）と固定コメント data/sns/yt-comments/cg-kawa-ayu.txt（ライフジャケットだけ、ASIN は既存の B09WV3NF12）
- サムネ候補：three.js の ky_thumbv v1〜v4 を描いた（画像はプロジェクト資料 claude/cg-kawa-ayu/）＋ Blender のサムネ。模擬パネル → オーナーの最終チェック（12/17 まで）
- Instagram の3Dリール：data/sns/ig-clips.json に 12/15 short-cg-tachiuo-kari・12/16 short-cg-doko-ashimoto・12/19 short-cg-fune-sawara（YouTube ショートでは出したが Instagram には未投稿）。土にカワドキのショートが出る日は切り抜きを出さない（yt_long._short_plan）
- GitHub の cron が 5〜19 時間遅れ、ig-images の「明日の釣れる時間」が 12/11 から一度も出ていない・カルーセルが1日1件。12/14 は手動起動で補う（12:05 day・18:03 jikan・21:20 long-upload・22:35 night）。根本の直し方はオーナーに相談中）

（2026-12-13 定期タスク：**カワドキ #2 cg-kawa-ayu（12/19（土）12:17 の枠の候補）の3D制作を進めた**。
- [x] 台本の JSON content/cg/cg-kawa-ayu.json（78行。冒頭 ky_open は Blender に差しかえ）・読み（narrate.py READINGS）・ショート2本 content/cg/short-cg-kawa-ayu.json（冬、アユはどこにいる？ 約34秒）・short-cg-kawa-ayu-b.json（琵琶湖のアユは海へ行かない？ 約30秒）
- [x] main.js の ky_*（KDC を 瀬／夜の川／砂浜の砂底／湖 に切りかえる kycSet、ayu を置く kyFishAt、群れ kySchool、右上の生き残りカウンター kyCounter、仔魚の拡大 kyLarva、日本地図 kyJapan）。全セリフの静止画を見て直した（silent 8分09秒 → 本番の声で約9分20秒の見込み。広告の切れ目は「海へ行かないアユ」の章の頭）
- [x] Blender の冒頭 scripts/cg/blender/scenes/ayu.py（砂浜の浅い海の稚アユの群れ。check_scene OK 0.23m）
- [ ] 書き出し：cg-video 49048317402（成功）→ cg-compress（12/13 起動）→ cg-blender-open test（12/13 起動。次：結果の絵を見て full。video_run＝49048317402）。ショートは cg-short 49048319015（publish=false）
- [x] サムネの候補（three.js の控え）ky_thumbv v1 いま海にいる／v2 どこへ消えた!? 秋6億3千万・春81万／v3 夏の瀬⇔12月 消えた!?／v4 海のアユ⇔湖のアユ。本命の背景は Blender のサムネ（ayu.py）。模擬パネルはまだ
- [ ] サムネ候補3〜5案＋模擬パネル → オーナーの最終チェック（12/17 まで。間に合わなければ 12/26（土）へ）
- 次の水・土：12/16（水）cg-doko-kado・12/19（土）cg-haze はオーナーの最終チェック待ちのまま（go の返事はまだ来ていない）。）

（2026-12-12 定期タスク：
- **12/16（水）の枠＝cg-doko-kado、12/19（土）の枠＝cg-haze を提案して、オーナーの最終チェック待ち**（go が出るまで weekly-slots.json に入れない）。ショートは doko-kado → 12/17（木）short-cg-doko-kado・12/18（金）short-cg-doko-kado-b、haze → 12/20（日）short-cg-haze・12/21（月）short-cg-haze-b の案。2本目のショートの台本（-b）は作った。サムネは4案ずつ（docs/strategy/thumb-panel.md。doko-kado 1位 t4 左右比較・2位 t1 断面、haze 1位 t2「4か月で5倍!?」・2位 t1）。画像は今回の scratchpad のみ（オーナーに送った）。
- **カワドキ 12/19（土）の枠の候補：cg-kawa-ayu**（アユの冬：砂浜の波打ちぎわで冬を越す赤ちゃんアユと琵琶湖のアユ）。台本 docs/strategy/scripts/cg-kawa-ayu.md は台本レビュー係の2回目で承認。**次：3D の制作**（新しい絵が要る場面は台本の最後のリスト。中流の瀬のセット・砂浜の稚アユの群れ・琵琶湖の模式図など）。12/17 までにオーナーの最終チェックに出せなければ 12/26（土）にずらす。
- ずんだもん #4：長尺 VP2CKj1ubw4 はすでに公開、ショート hXEOc_sDcyo は 12/12 21:17 の予約のまま。API の鍵に書きかえの権限がない（403 insufficient scopes）。**オーナー回答「今の予約はそのままでいいよ」（12/12）→ 取り消さない。** #5 cg-nayami-sabiki は未アップロード。）

（2026-12-11 方針の切りかえ：長尺は水・土だけ・オーナー go の回だけ。12/12（土）は cg-suzuki-kawa（オーナー go、タイトル・サムネ案2・説明欄の頭は指定どおり）、ショートは 12/13 short-cg-suzuki-kawa・12/14 short-cg-suzuki-kawa-b。12/13・12/14・12/17 の枠は外した（cg-doko-kado・cg-haze は作ったまま。水・土の候補としてオーナーの最終チェックに出す）。**次：12/16（水）の枠が空き**（候補 cg-haze・cg-doko-kado をオーナーに最終チェック依頼）。12/19（土）も空き）

（作りかけ（アカデミー）はなし。2026-12-10 アカデミー R21「マハゼの1年」cg-haze を 2026-12-17（木）の slot に入れて完了。書き出し 48474943427・圧縮 48480446408・Blender test 48475777833・full 48479756563（1コマ平均 355 秒・最小すきま 0.248m）・8分台（まとめの章 8:18）・広告の切れ目 4:25（ハゼは1年で一生を終える？）。R22〜R24 は既存の R1・R4・R2 と題材が重なるので、A-2 に注意を書いた）

（作りかけ（アカデミー）はなし。2026-12-09 アカデミー R20「スズキは子どものとき川で育つ？」cg-suzuki-kawa を 2026-12-14（月）の slot に入れて完了。書き出し 48315141950・圧縮 48320776134・Blender test 48316485125・full 48320340303（1コマ平均 330 秒・最小すきま 0.589m）・8分44秒・広告の切れ目 4:26（大人になると）。A-2 に R22〜R24 を追記）

（作りかけ（どこに投げる）はなし。2026-12-10 cg-doko-kado（港の角）を 2026-12-13（日）の slot に入れて完了。書き出し 48316203197・圧縮 48451177919・Blender なし・8分38秒・広告の切れ目 4:39（条件① 潮の向きが逆））

## 公開：cg-kawa-amago（カワドキ＝ツレドキ川Ver. #1「禁漁中の渓流、アマゴは冬の間どこで何をしている？」。ブランチ kawadoki-amago。2026-12-05 オーナー依頼）
- [x] 台本 docs/strategy/scripts/cg-kawa-amago.md（オーナー承認 2026-12-05）・事実 fish-knowledge.md「アマゴ・サツキマス」
- [x] 声：冥鳴ひまり（14）・アマゴ先輩＝玄野武宏ノーマル（11）。narrate.py に天ノ川などの読みを追加
- [x] main.js の kd_* ショット（雪の渓谷 KDV・川の縦断面 KDA/KDB・淵の底 KDC・砂利の断面 KDE）。frame() は kd_* でカワドキのロゴ・青緑の帯。魚は Fish Kit2 の amago/yamame（content の fish2）
- [x] 静止画の確認（全76セリフ）
- [x] 書き出し（cg-video 47487070152 → compress → Blender full 47493443875）。手直し：チラつき・魚のすきま・杉の木・映像/読みのチェック役（2026-12-05）。旧メモ：書き出し（cg-video、ブランチ kawadoki-amago）・圧縮・Blender オープニング・ショート → オーナーに確認 → 12/19（土）12:17 の kawa-slots
- [x] オーナー go（2026-12-05「今日投稿」）→ 12/5 に手動で投稿。
- 旧メモ：Blender の冒頭 scenes/amago.py

（2026-12-06 オーナー go で cg-nayami-asamazume（#3）を 2026-12-09（水）の slot に入れて完了。書き出し 47458266730・圧縮 47473945953・Blender full 47463905082・8分02秒・広告の切れ目 4:20。ショートは long-upload が投稿のあと cg-short で出す）

（2026-12-10 オーナー go（「4.5OK」）で cg-nayami-negakari（#4）を 2026-12-12（土）、cg-nayami-sabiki（#5）を 2026-12-16（水）の slot に入れて完了。どちらも前日に予約投稿の仕組みが 18:17 公開で上げる。書き出し・Blender の実行IDは cg-video-plan.md の制作済みとこのファイルの履歴）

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

### 2026-12-14 午後 cg-kawa-ayu 仕上げ
- オープニングの題を新しい冒頭に合わせて「夏の川のアユ、/いま どこにいる？」に変更し、Blender のオープニングを付け直した（cg-blender-open 49226388400 成功、frames_run 49189966850）。long-media の cg-kawa-ayu.mp4.part-00 が完成版（3分46秒）。
- オーナーへ最終チェックを依頼済み。go が出るまで kawa-slots.json に入れない（予定枠：12/19 土 12:17）。

- 12/14 夜：オーナー選択で声を青山龍星（男性）に変更。cg-video 49268104246 → compress 49275810582 → blender apply 49277478320、3分39秒。ショート cg-short 49268108263。オーナーの最終チェック待ち。

- 12/15 定期タスク：cg-fune-ito の ⑤ を確かめた［済］（long-upload 49372761979 が 12/15 4:36 JST に予約アップロード。long-posts.json：YouTube 3QXW_MPBULM、公開 12/16 18:17 JST、関所 posted.json に「済み youtube cg-fune-ito」）。ショートは 12/17（木）・12/18（金）21:17。12/19（土）cg-haze 18:17・cg-kawa-ayu 12:17（オーナー go 済み）、12/23（水）cg-doko-kado。**次に空いている枠：12/26（土）の長尺とカワドキ・12/30（水）**（12/19 の実行から制作を始める）。
- 12/15：「明日の釣れる時間」が 12/11 から0件だった原因＝ig_images.py がサイトの /sns/today.json を既定の User-Agent で読み 403。reels.py と同じ User-Agent を付けた。
- 12/15：Instagram の3Dリールの切り抜き short-cg-houryu-madai（cg-houryu の「放流マダイの目印は鼻の穴」の場面、約38秒。事実は長尺と同じ）を作り、静止画で確かめて ig-clips.json の 12/22（火）に入れた。short-cg-fune-sawara は 12/19（土。カワドキのショートの日で出ない）から 12/23（水）へ。**次：12/26（土）（カワドキの枠が空なら切り抜きが要る）・12/29（火）・12/30（水）の切り抜き**。

- 12/16 定期タスク：点検の残り①（Instagram に投稿する job は全部 ig-post、テスト test_dedupe.py にあり、13件通過）を確かめた。②ずんだもん #4 は 12/12 オーナー「今の予約はそのままでいい」で取り消さない（済）。重複の見張り（sns-dup-check 12/16 1:24 JST）は 12/10 以前の既知の重複だけで、新しい重複なし。Instagram の3Dリールの切り抜き short-cg-jiseki-amadai（cg-jiseki のアカアマダイ「大きい『ぐじ』はオス？メス？」、無音 27.5 秒）を作り、縦の静止画で確かめて ig-clips.json の 12/26（土）に入れた。**次：12/29（火）・12/30（水）の切り抜き、12/19 の実行から 12/26（土）の長尺とカワドキの制作**（12/27・12/28 のショートは 12/26 の長尺しだい）。

- 12/17 定期タスク：**12/17 21:17 のショート short-cg-fune-ito の YouTube 予約が cg_short.py の KeyError: 'tags' で失敗し続けていた**（台本に tags がなかった。short-cg-fune-ito-b・short-cg-fune-sawara も同じ）。3本に tags を足し、tags がなくても止まらないようにし、全ショートのキャプションが作れるかのテストを足した（c855d6d）。cg-short を手で起動し直した（12/17 21:17 予約）。重複の見張り（12/16 19:04 JST）は 12/10 以前の既知の重複だけ。Instagram の3Dリールの切り抜き short-cg-tiprun-dotera（cg-tiprun2 のドテラ流し＋クイズ、無音 33.5 秒）を作り、縦の静止画で確かめて ig-clips.json の 12/29（火）に入れた。**次：12/30（水）の切り抜き、12/19 の実行から 12/26（土）の長尺とカワドキの制作**。

- 12/18 定期タスク：重複の見張り（sns-dup-check 12/17 11:59 JST）は 12/10 以前の既知の重複だけ（新しい重複なし）。12/18 21:17 のショート short-cg-fune-ito-b は YouTube _lUYgzX3Q7g で予約済み、12/19 の cg-haze（lMTwCE9oPdg）・cg-kawa-ayu（1u5dF61cSGg）も予約アップロード済み（posted.json）。Instagram の3Dリールの切り抜き short-cg-nagare-find（cg-nagare の「流れの見つけ方」、無音 29 秒）を作り、縦の静止画で確かめて ig-clips.json の 12/30（水）に入れた（縦の nf_find が空と水平線だけだったので、縦のときだけ潮目の見下ろしに直した）。**次：12/19 の実行から 12/26（土）の長尺とカワドキの制作**（12/26 にカワドキが入れば short-cg-jiseki-amadai は次の火・水へ）。 カルーセルの在庫が残り8件（コラム8件、豆知識・ガイド・機能紹介は0）で7日分を切っていたので、fish-knowledge.md で確かめ済みの事実から豆知識を4件足した（trivia.json No.39〜42：タチウオはメスのほうが大きくなる・イカの腕・タチウオの産卵の時期・アオリイカの獲物の大きさ。Instagram に出したリールと題材が重ならないもの）。

- 12/19 定期タスク：重複の見張り（sns-dup-check 50417779741、12/19 9:24 JST）は 12/10 以前の既知の重複だけ（新しい重複なし）。12/18 の失敗2件（long-upload：long-media に cg-ito-mieru.jpg が無かった → 後で compress して解決済み／sns-reels：IG のエラー 2207076）は既知。**12/26（土）の長尺 cg-kanpa の台本を作り、台本レビュー係の承認を得た**（上の「作りかけ：cg-kanpa」）。

- 12/27 定期タスク（追記）：cg-shiome-yane はレビュー（静止画・2人とも条件付き）の指摘を直して第3版（b040768f）。書き出し中：cg-video run 52032845892、cg-short run 52032848194（publish=false）。**次：long-media から取り出して全場面を確かめ、オーナーに最終チェックを頼む。go まで weekly-slots に入れない。** 終了後 12/28 は cg-kawa-bachi の3D（kb_*。main.js の KDL に kb_ を入れたのでロゴ・帯はカワドキになる。水の色は場面の中で決める）。
- 12/27：Instagram の3Dリール 1/6（水）に short-cg-kawa-wakasagi-b（月の目盛りを1月に）。**1/12（火）・1/13（水）の切り抜きは空**。豆知識 No.64〜66 を足した（在庫：豆知識5・コラム17）。
- 12/27 11時：cg-shiome-yane の書き出し成功（本編 116秒・ショート 34秒と30秒、-24〜-25 LUFS、黒画面・静止・長い無音なし、静止画で全場面を確認）。project-files claude/cg-shiome-yane/ に置き、オーナーに最終チェックを依頼。**go 待ち。go が出たら weekly-slots 2027-01-02 → cg-compress(run_id 52032845892) → long-upload → yt-thumb。**
- 12/28 定期タスク：cg-kawa-bachi を書き出して最終チェックを依頼、go 待ち。豆知識 No.67〜73 を足した。次のテーマ選びは 12/30（1/6 水の枠）。
- 12/29 10時：cg-shiome-yane **オーナー go**（「濁った側」を「濁っているほう」に直したら、予約・終了画面・収益化オンまで）。直した版（211577d1）を書き出し中：cg-video run 52421870605。**古い run 52032845892 の動画は使わない。** 成功したら cg-compress(52421870605) → weekly-slots 2027-01-02 → long-upload → yt-thumb → Studio（潮目のスレッドが担当）。
- 12/29 11時：cg-shiome-yane を YouTube に予約（LVFtc7G1yY4、1/2 18:17 公開、サムネ t1）。終了画面＝cg-nagare（1:47〜最後）を設定ずみ。ショートは 1/3・1/4 の 21:17 に自動で予約される。収益化もオンずみ（自己申告は「該当なし」、オーナーがカードで選択）。**残り：公開後の固定コメント（data/sns/yt-comments/cg-shiome-yane.txt。オーナーの了解待ち）。**
