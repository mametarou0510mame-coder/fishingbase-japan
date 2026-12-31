# 3DCG 動画：使い回せる部品の一覧

新しい動画を作るときは、まずここから選ぶ。部品を足したら、この表に1行足す（2026-11-16 オーナー：「使い回せる素材を作っておくと、制作時間を減らせる」）。
作りかけの動画の引き継ぎは docs/strategy/cg-wip.md。

## 1. three.js（scripts/cg/main.js）：解説の場面

| 部品 | 呼び方 | 中身・使いどころ |
|---|---|---|
| **立体感の絵（奥行きのある水中）** | `dpBase()`（ショットの最初）、`dpEnd(ピントの点, ぼけの強さ)`（最後）、`DPp(x, y, z)`（y=0 が砂の面、+z が手前）、`dpH(x, z)`（砂の高さ）、`DP_ROCKS`（岩の並び）、`DP_FOG`・`DP_FOGC`（水のかすみ・色）、`dpLineSet`（3D の道糸）、`dpPuff`（砂けむり）、`dpShadowOn(obj)`（影を落とす）、`dpLife(T)`（奥の群れ）、`window.__dpRaw = 1`（ぼかしなしで確かめる） | 低い位置のカメラで見る、岩と砂の海底。距離でかすむ水・太陽の影・ピント外のぼかし（被写界深度）・光の筋・浮遊物。岩は Objects Kit（r0〜r3）。魚は Fish Kit、ルアーは rl*、針掛かりは rlHit のまま使える。見本：dp_touch・dp_follow・dp_hit（content/cg/cg-rittai-sample.json）。**書き出しは今の絵の約3倍重い**ので、見せ場だけに使う（cg-video-plan.md） |
| 海の断面と船 | `ftBase()`、`ftBoat`、`ftRodSet`、`ftOthers`、`ftWide`、`ftCam` | 海面・空・砂の底（水深70m）・遊漁船・釣り人・竿。船釣りの回の土台 |
| 仕掛けの動きの計算 | `ftControl`・`ftSim`・`ftRun(name)`、`FT_BODY`・`FT_SEQ` | 重さ・浮力・水の抵抗・糸の張りの2次元モデル。操作の列（free・reel・jerk・wait・mark・fish）を書くと動きが出る。`opt.botf(x, t)` で場所・時刻で変わる海底も入る |
| **根（岩礁）と海藻** | `rfBase()`、`rfH(x)`・`rfY(x)`・`rfY3(x, z)`、`RF_HILLS`、`rfKelp`、`rfClear(gap)` | 砂の底を水深30m（`RF_BOT`）にして、岩の山と海藻を出す。`RF_HILLS`（[中心, 幅, 高さ]）を変えると地形が変わる。`opt.botf: (x) => rfY(x)` で ftSim の底になる。船のカサゴ・アジ・根魚、堤防の根まわりの回に |
| **サビキ・胴付き仕掛け** | `sbPlace(T, S, tip, vel, o)`、`sbRigAt`、`sbRig(T, sim, ts, o)`、`sbHit(j, 魚, 頭の向き, T)`、`FT_BODY.omori30`、`SB_POS` | オモリ（ナス型30号）・幹糸・枝（ハリス）・ハリ・魚の皮・ビーズ。`o.n` でハリの数、`o.vis` で拡大、`o.hooked` で魚が掛かったハリ。`sbRig` の戻り値は `ftCtl` にそのまま渡せる。船のアジ・イワシのサビキ、胴付きのカサゴ・カワハギにも 2026-11-29 第2段：針を実物に近く（アジ針 10号ほど・金・カエシ・糸の巻き・夜光玉、擬餌はハゲ皮の帯／`o.skin: "skin"` でゴムのスキン）。魚の口は sbHit で針先に合わせる。見本：kit_rl2_sabiki・kit_rl2_sb_hit |
| **メバルの群れ・食いつく魚** | `mbAt(i, mx, my, ang, T, o)`、`mbSchool(T, o)`、`mbBiter(i, hk, dt, T, o)`、`mbKasago` | Fish Kit の魚を「口の位置と頭の向き」で置く（`o.id` でほかの魚種にも使える）。根より 0.3m 以上、上に自動で上げる。`mbBiter` は「待つ → 0.7秒前から寄る → 掛かって体を振る」 |
| **岸の断面の土台** | `makeSection({ origin, bed(u), kind(u), depth })`、`secMat(sec, 色)`、`secAngler(sec, u, y)`、`secBase(sec, 夜の強さ)` | 空・水・地形・海面を、地形の式から作る。kind＝0 砂・1 岩・2 コンクリート・3 ぬれて藻のついたコンクリート。夜（nightK=1）は暗くなり、`sec.uni.lamp`（光の中心・半径）の中だけ明るい。新しい釣り場の断面（磯・河口・砂浜の堤防など）はこれで作る |
| **テトラ帯の断面** | `ttBase(夜)`、`ttY(u)`（テトラの上の面・海底）、`ttTip()`（竿先）、`ttWide(t)`、`TT_HOLES`（すき間）、`TT_PINS`（穴・際・沖の境目）、`TTp(u, y, z)` | 防波堤（手すり・釣り人）の沖にテトラの山と砂。釣り人は防波堤の上（テトラには乗らない）。企画「テトラ帯、どこに投げる？」にそのまま使える。見本の絵：cg-assets/kit_tetra.jpg |
| **漁港のスロープの断面** | `spBase(夜)`、`spBed(u)`、`spTip()`、`spWide(t)`、`SP_PINS`（段差・かけあがり・明暗の境目）、`SPp(u, y, z)` | 岸壁（常夜灯・係船柱・釣り人）から坂が下り、終わりに段差、その先は砂のかけあがり。昼と夜。企画「漁港のスロープ、どこに投げる？」に。見本：kit_slope.jpg・kit_slope_night.jpg |
| **捨て石と底（スロープ）** | `SL_ROCKS`・`slRocks`、`slFloor(u, z)`（坂・段差・捨て石のいちばん高い所）、`slKasago`・`slShallow`（浅場の小魚と追う魚）・`slNightFish`（常夜灯のアジ・メバル） | 坂の終わりのすそに石を積む。魚を置く `floor: (x, z) => slFloor(x, z)`、ワームの計算の `opt.botf` にも。cg-slope（sl_*） |
| **魚を置く（どの断面でも）** | `fkPut(id, i, 口のx, 口のy, 向き, T, { at, floor, z, cm })`、`fkSchool(id, T, { at, floor, cx, sx, h0, h1, n, cm, face })` | Fish Kit の魚を口の位置で置く・群れで置く。`floor(x, z)` を渡すと埋まらないように上げる（すきまは `--clear` で確かめられる）。使える魚に seabass（シーバス）を足した |
| **魚の3Dモデル（新しいモデル集 fishkit2、97種）** | content/cg/<slug>.json に `"fish2": ["kawahagi", ...]` を書くと、`fkGet("kawahagi", i, cm)`・`fkPlace`・`fkPut` がそのまま使える（render_cg.py が `?fish2=` を付け、main.js が vendor/fishkit2 から読む） | 2026-12-02 オーナー指定の aquarium（CC0、https://cda-social.github.io/aquarium/models-gallery.html）から fishkit2.yml で取り込み。カワハギ・ウマヅラハギ・シロギス・マハゼ・クサフグ・トラフグ・ヒラメ・マコガレイ・アイナメ・キジハタ・イシダイ・シマアジ・カンパチ・マイワシ・サヨリ・コノシロ・ボラ・アナゴ など（一覧は vendor/fishkit2/SOURCE.txt）。観賞魚は入れていない。今までの20種は vendor/fishkit のまま（見た目を変えないため。アジなどは fishkit2 に新しい版 v2 もある）。three r160 で動くことを確かめた。Blender の冒頭で使うときは glb を vendor/fishkit2/fish/ から読む |
| **潮の流れの粒（船の断面）** | `ftFlow(濃さ, { mid, v1, v2 })` | 深さ mid より上は v1、下は v2 の速さで横に流れる粒（水色＝右、オレンジ＝左）。二枚潮・潮の速さの説明に。見本：kit_flow.jpg |
| **エサ付きの胴付き仕掛け** | `sbRigAt(…, { n: 3, bait: "ebi" })` | サビキの皮の代わりにエビ。カサゴ・メバルのエサ釣りの回に。見本：kit_bait.jpg |
| 船が流れる場面（模式図） | `MB_DRIFT.at(t)`・`MB_DRIFT.ev` | 底から約1mを保ち、当たったら巻き、5秒ごとに取り直す動きを前もって作ったもの |
| タナの帯・全体図・グラフ | `mbBand(x0, x1, lo, hi, a, 濃さ)`、`mbMini(sx, sy, bx)`、`mbGraph(sim, ts, win)` | 根の形に沿った緑の帯、根の入った全体図（水深30m）、底からの高さのグラフ |
| **イワシの群れ（ベイトボール）とまわりの魚** | `iwBall(T, c, { R, n, burst, sc })`、`iwPred(T, c, { keys })`、`IW_PRED`、`iwLink(a3, b3, a)`、`iwBars(P, 題, rows, a, posL, posP, 注)` | rcBase の水の中（海底なし）で、Fish Kit のカタクチイワシが球のように回る。`burst`（0〜1）で外へ散って消える。まわりにマアジ・アカカマス・ブリ・タチウオ・サワラ、群れから点線で結ぶ。棒グラフのカード。cg-iwashi（iw_*）。食物連鎖・資源・ベイトの回に |
| **マアジの群れ・食物の鎖・物差し** | `ajSchool(T, c, { R, n, burst, sc, dir })`、`ajChain(P, items, a, top, 注)`、aj_grow の物差し（Box3 で魚の端から端に黄色の線。カメラを先に決めてから project する） | rcBase の水の中で Fish Kit のマアジが同じ向きにゆったり泳ぐ群れ（`burst` で散って消える）。「食べられる → 食べる」の箱と矢印のカード（縦画面では縦並び）。cg-aji（aj_*）。アジ・サビキ・資源の回に |
| **サワラの群れ・時期の帯** | `szSchool(T, c, { R, n, burst, sc })`、`szBands(P, a)`（2つの帯で「時期が合う」を見せる模式図）、sz_baby の段々カード（日付のバッジ＋全長の比の棒） | rcBase の水の中で Fish Kit のサワラ（64〜76cm）が左向きにゆったり泳ぐ群れ。`n` を時間で減らすと「数が減る」を見せられる。魚の色は加工しない（rcTintObj の深さ 0）。cg-sawara-moshi（sz_*）。サワラ・サゴシ・資源の回に |
| **上から見た海と船・ナブラ** | `nbBase()`・`nbLook(cx, cz, 高さ, 引き)`、`nbBoat(i, x, z, 向き, 速さ, T)`（ftBoat の複製4隻・引き波つき）、`nbNabura(T, x, z, k)`（泡・しぶき・鳥山）、`nbSmallAt`（カヤック・SUP）、`nbRing`・`nbPath`・`nbCast`・`nbArrow`・`nbMini` | 沖の海面を上から。船の近づき方・投げる距離・マナーの回に。cg-nabura（nb_*） |
| **水の中の小魚の群れと突っ込む青物（色の加工なし）** | `nbUnder(T, { raid })`・`nbBall`・`nbRaid` | rcBase の水の中で、カタクチイワシの群れにブリ・サワラが横から突っ込む（T だけで決まる）。cg-nabura |
| **ジャークベイト・キャスティングのジグ（計算）** | `FT_BODY.nbMinnow`・`nbJig`、`FT_SEQ.nb_jerk`・`nb_bite`・`nb_sink`、模型 `nbMinnowM`・`nbJigM`、`nbFollow` | 船から投げて、しゃくって止める／カウントダウンで沈めて速巻き。しゃくりは2次元なので短く速い巻きで入れる |
| **風の流れ・波の立つ海・ルアーが飛ぶ道（計算）** | `kzWind(T, { c, dir, Ls, Lw, y0, y1, at })`（白く光る風の線。どの絵にも使える）、`kzWindTag(向き, 文字)`、`kzSeaBase({ wdir, wamp, swell, right })`・`kzSeaView`（風上の岸からの距離で大きくなる風浪と、岸へ寄るうねり。向こう岸つき）、`kzFly(風, 角度, 横風)`・`kzFlyAt`・`kzFlyDraw`（重さ・空気の抵抗・風の簡単な計算でルアーが飛ぶ道）、`kzTopRig`（上から見た横風の糸ふけ）、`kzDrift`（表面の水の動きの粒） | 2026-11-23 cg-kaze（kz_*）。風・波・投げ方・天気の回に。波の大きさと糸の形は模式図 |
| **昼と夜の砂の海底・底びき網（模式図）** | `hyWater(k)`（k＝0 昼・1 夜。rcBase の水を昼／紺の夜に切りかえ。暗くしすぎない）、`hyFloor`（砂の海底 y=-HY_D、遠くは水にとける）、`hyNetAt(x, z)`（底びき網：口の枠・浮き・ひし形の網目の胴・引く綱）、`hyTai`・`hyTais`（Fish Kit のマダイをその場でゆったり）、`hySun(P, 夜, 文字)`（太陽・月のチップ）、`hyFishCard(名前, 絵)`（サイトの魚の絵 assets/fish の名札） | 2026-11-23 cg-hiruyoru（hy_*）。昼と夜・網の調査・3D モデルのない魚の回に |
| **魚の目の見え方（模式図）** | `skBlur(rect, px, a)`（画面の一部を backdrop-filter でぼかす＝視力の低い目のイメージ。左右で比べる）、`skFan(eye, a0, a1, R, 色, a, "xy"/"xz")`（目から出る見える範囲の扇）、`skEye`（Fish Kit の魚の目の位置の目安）、`skPov`（魚の目の高さから前を見る） | 2026-11-24 cg-shikai（sk_*）。視力・視野・死角・明るさの回に。ぼかしはカードより先に足す（後に足すとカードもぼける） |
| **ノリ養殖の網と垂れる葉・クロダイの群れ** | `nrWater()`（浅い冬の海の水の中・下から見た海面）、`nrNet`（海面のすぐ下の網・浮き・四すみの支柱）、`nrNori`（網の目から垂れるノリの葉。`nrU.cut`・`nrU.cutX` で葉の先が短くなる＝食べた跡）、`nrFish(T, { n, cx, sx, z0, sz, eat })`（Fish Kit のクロダイ。`eat` の割合の魚が頭を上げて葉の先をつつく）、`nrCamBox`（水中カメラの模式図）、`nrCam(t, o)` | 2026-11-24 cg-nori（nr_*）。養殖・海藻・浅い海の回に。網とノリは模式図 |
| **堤防の断面と音の線（模式図）** | `otBase(歩く, T)`・`otWide(t, cu, cy, dist)`・`otBed(u)`・`OTp(u, y, z)`、`otArc(c, R, a0, a1, 色, 太さ, 濃さ, keep)`（音の波の円弧。`otInAir`・`otInWater`・`otInGround` で空気・水・地面の中だけ描く）、`otRay(口, 角度, 長さ, 進み, 色, 太さ, 濃さ, 水へ入る濃さ)`（水面で跳ね返る線）、`otSurf`（水面を光らせる）、`otTalk`（話している印）、`otChinus`（捨て石の前のクロダイ）、`otIn(r, f, up)`（Fish Kit の魚の体の中の位置：内耳・うきぶくろ・側線の模式図） | 2026-11-25 cg-oto（ot_*）。垂直な岸壁（上 +2.0m）・足もとの捨て石・砂の底。音・振動・光の線の説明に |
| **沖の海の断面と浮魚礁（模式図）** | `ktBase()`（ftBase から船と海底を隠す）、`ktFad`（黄色いブイ・柱・灯り・海の底へ下りる係留ロープ。x=0）、`ktLayer(a)`（0〜20m の緑の帯と 20m の黄色い線）、`ktTicks(x, a, [深さ])`（画面に深さの目盛り）、`ktSchool(T, { n, cx, cy, sx, sy, sc, face })`（キハダの群れ。カツオの代わり）、`ktTag`・`ktTagAt`（記録計の模式図）、`ktWide`・`ktNear` | 2026-11-27 cg-katsuo（kt_*）。浮魚礁・沖の表層の魚・深さの話に。カツオの3Dモデルはないので、使うときは「キハダのモデルで表示」と断る |
| **糸の形の計算・潮の層（船の断面）** | `nkSim({ m, dline, cur(y, t), tipX, lift, redrop })`・`nkRun(name)`・`NK_DEF`、`nkTwo(v1, v2, mid)`（二枚潮）、`nkDraw(sim, ts, { col, w, trail, above })`（鎖の糸とオモリの印）、`nkSt`（ftCtl へ）、`nkCross`（2本の糸が重なる所）、`nkView`・`nkRuler`・`nkFast` | 2026-11-27 cg-nimaishio（nk_*）。糸を24本の棒の鎖にした、重さ・水の抵抗・潮の簡単な物理モデル（船は止まっているとして）。オモリの重さ・糸の太さ・二枚潮で糸の形がどう変わるか。ftSim（仕掛け1つの動き）と組み合わせられる |
| **切り口つきの砂の海底・砂の中で眠る小魚（模式図）** | `ikBase()`（hyWater の水の中に、手前を切った砂の海底。z=0 が切り口で、粒の模様と深さの暗さ）、`ikSleep(T, { n, x0, w, dep0, dep1, sc, out })`（切り口に半分出して眠る小魚。`out` で砂から出てくる）、`ikSwim(T, { dive })`（砂の上の群れ。`dive` で砂へもぐる）、`ikPred`（サワラ・ブリ・スズキ）、`ikCam`、`ikRing`（夏眠の1年の輪）・`ikThermo`（温度計）・`ikGrains`（細かい砂と粗い砂の粒と水の矢印）・`ikCatch`（漁獲量の段の模式図） | 2026-11-28 cg-ikanago（ik_*）。砂にもぐる魚（イカナゴ・キス・ヒラメなど）、砂の中のくらしの回に。小魚はカタクチイワシのモデルで代用 |
| **タチウオの立ち泳ぎ・横泳ぎ・背びれの波（模式図）** | `tkFish(i, x, h, z, 向き, 頭の上げ角, T, { cm, mouth })`（Box3 で海底とのすきまを記録・口先の位置を返す）、`tkStand(T, { n, cx, sx, h0, h1, tilt })`（昼の立ち泳ぎの群れ）、`tkCruise(T, { n, h0, h1 })`（夜の横泳ぎ）、`tkBait`（カタクチイワシの小さな群れ）、`tkFin(r, T, a)`（背中に沿って進む光る波の線）、`tkFang()`（返し付きの歯の SVG）、`tkDay(P, a, hl)`（1日の帯・明け方と夕方を光らせる）、`tkLayer`（昼と夜の層の帯） | 2026-11-29 cg-tachiuo-kari（tk_*）。hyWater の水の中。タチウオ・魚の泳ぎ方・時間帯の回に |
| **エギ（陸っぱり・ティップラン）・アオリイカが抱いた絵** | `makeEgi(o)`・`egRiku`・`egTip`・`EG_UNIT`（3.5号＝0.105m）・`egUp(obj, st)`・`egAnim(obj, T, flutter)`・`egKannaTip(obj, i)`（0〜23）、`FT_BODY.egi`・`egiTip`、`FT_SEQ.eg_fall`・`eg_tipfall`・`eg_riku`・`eg_tip`。イカ：`sqkAt(key, T, { motion, home, anchor, floorY, seed })`・`egHug(obj, イカ, shift)`・`egHugPoints(obj, イカ)` | 2026-11-29 第2段で実物に近い形に：Squid Kit の写真から作ったエギ（全長105mm・布の写真・目玉・鉛のシンカー・羽根・カンナ2段×12本・透明チューブ）。ティップラン用はあごの下に追加のシンカー（約10g）と色違い（色相を回す）。頭が +x。イカは Squid Kit のアオリイカを t=0 から dt=1/60 で決まった刻みで進める（Math.random は種つき）ので、分割書き出しでも同じ絵。`motion: "hooked"` で腕で抱いたまま、`"attack"` で触腕を伸ばして抱きつくまで。見本：kit_rl2_egi・kit_rl2_hug（kit-rl2.json） |
| **ドテラ流し・ティップラン（船が横へ流れる）** | `ftSim` の `opt.tipv`（竿先が横へ一定の速さ [m/s]）・`opt.dline`（糸の水の抵抗の係数。`TQ_DLINE`＝PE0.6号ほど）、記録の a[8]＝竿先の x・a[9]＝糸の長さ。`FT_BODY.egiTq`（止めると水平に近い）・`egiTipH`（約30g 重い）、`FT_SEQ.tq_v03`・`tq_v08`・`tq_v08h`（0.3／0.8ノット）。`tqRig(T, sim, ts, { ox, vis, dot })`（横向きの船・竿・糸・エギ）、`tqAngle`（糸の角度の弧）、`tqGraph`（底からの高さ）、`tqTipSvg(mode, u)`（竿先の拡大：bend・modoru・hiki・furue・awase）、`tqBoat2At`（比べる2隻目） | 2026-11-29 cg-tiprun（tq_*）。計算では 0.3ノットで糸の角度 約5〜10°、0.8ノットで 約40°（目安） |
| **アオリイカの目の高さ・抱きつく場面** | `tqPov(T, u)`（hover のイカの前にエギ、カメラは目の高さ・頭の少し前。`tqJump(u)` で跳ねて止まる）、`tqAttack(T, key)`（attack → hold。種 7 で strike 5.70秒・grab 5.75・hold 6.25、`TQ_ATT`）、`tqSlowT`（strike の前後をスロー）、`tqDome`（イカの寄りの水の背景の筒。`tqPovCut = true` のあと `tqBase()`）、`tqBubbles`・`tqBokeh` | 2026-11-29 cg-tiprun。**キットのイカ（a.object）は回さない**（抱いたエギの位置が二重にずれる）。向きはキットのまま（+z）にして、カメラを回す |
| **コマセ・撒き餌の粒・コマセカゴ** | `mkCloud(key, T, { src, shots, cur, sink, spread, bot, top })`、`mkCagePut(x, y, vis, 残り, at, z, kind)`（kind："pura"＝プラカゴ（紡錘形・窓・調整リング・下にオモリ、90×42mm）・"sten"＝ステンカゴ（細かい網・上下のふた・下にオモリ、75×45mm）。戻り値はカゴ） | 2026-11-29 追加・第2段でカゴを実物に近く。カゴから出た粒が潮で流れ、ゆっくり沈む（時刻だけで決まる）。戻り値は最新の1回分の中心＝群れ・ハリスを合わせる位置。中のアミエビは残りの量で減る。見本：kit_komase・kit_rl2_cage |
| **フカセ仕掛け・磯の断面** | `fsRig(T, { at, u, tana, drift, vis, surf, sink, hook, bait })`（ウキ止め・シモリ玉・円すいウキ（直径28mm・高さ34mm・中通し）・からまん棒・サルカン・ガン玉 B／G2／G5・針＋オキアミ）、`fsHit(魚, 頭の向き, T)`、`fsTerm`（針＋オキアミの組。`fsOkiami` は同じもの）、`fsMaki(T, o)`、`fsBase`・`fsBed`・`FSp`・`fsMan` | 2026-11-29 追加・第2段で実物に近く。針はグレ針 5号ほど（hook: "chinu" でチヌ針 2号ほど）、オキアミは体長40mm（頭胸部＋腹の6節・黒い目・触角・脚、尾から刺して腹に針先）。付けエサは沈むほど潮下へ。グレは kuchibuto・onagagure、チヌは kurodai。見本：kit_fukase・kit_rl2_fukase・kit_rl2_fs_hit |
| **魚探の画面（3D と同じ時刻）** | `fdScreen(T, { samp, win, maxD })`、`fdEcho(dx, 深さ, top, half)`、`fdBeamPut(x, top, len, half, a)` | 2026-11-29 追加。探る範囲（円すい）に入った魚だけが、斜めの距離で画面に出る（横切ると山形）。ftFinder（絵だけ）の代わりに。見本：kit_finder |
| **常夜灯の光の円すい** | `ylCone(at, u, R, depth, a, z)`、`ylEdge(u, R, depth, y)`（明暗の境目）、`ylPolePut(at, u, y, z)` | 2026-11-29 追加。どの断面にも置ける（見本は otSec を夜にした）。見本：kit_lamp |
| **夜の堤防の断面・捨て石・メバルとガシラ（模式図）** | `nwBase(夜の強さ, T, { lamp })`・`nwWide(t, cu, cy, dist)`・`nwBed(u)`・`nwFloor(u, z)`（砂と捨て石 `NW_ROCKS` のいちばん高い所）・`NWp(u, y, z)`、`nwMebarus(T, o)`（群れ）・`nwEdgeMebaru`（明暗の境目の暗い側にならぶ）・`nwKasago(i, T, o)`（すき間 `NW_HOLES`。`du`・`dy` で飛び出す）・`nwBait`（光の中の小魚）、`nwShrimpPut`（小エビ＝fsOkiamiGeo の使い回し）、`nwBand`（底に沿った帯）・`nwTag`（線のない名札）・`nwTicks`（深さの目盛り）・`nwPlankton`・`nwEdgeLine`、`nwAtHour(時)`（夕方・夜・朝の夜の強さと魚の高さの式） | 2026-11-29 cg-neuo-fuyu（nw_*）。岸壁（+2.0m）・壁のすその捨て石・砂の底（約-5m）。常夜灯は ylCone・ylEdge・ylPolePut。堤防の根魚・常夜灯・時間帯の回に。サムネ nw_thumb は hyWater(1) の夜の水に ylCone を入れたアップ（メバルが小エビに食い上げる。口の位置は fkMouthAt で合わせる） |
| **実物に近いルアー・仕掛け（rl*）** | タイラバ `rlBuildTairaba`（中身は `trRig`・`trTail`）・`trHookTip(i)`・`trHookAim(i, 向き)`・`trHit(i, 魚, 頭の向き, T)`・`rlTairabaPose(rig, tail, 速さ, T)`、ブレードジグ `makeBladeJig`（`ftJigBlade`）、ミノー `makeMinnowReal`（`nbMinnowM`）、共通 `rlHookTip(obj, i)`・`rlHookBite`・`rlAim`・`rlHang`・`rlHit(obj, i, 魚, 頭の向き, T)`・`fkHookTo`・`fkHookAt`・`fkMouthAt`・`FK_CORNER`（魚ごとの口の角）、形の道具 `rlSweep`・`rlHookGeo`（J字・ネムリ・カエシ）・`rlTrebleGeo`・`rlSplitRing`・`rlSwivel`・`rlEye`・材質 `rlMat` | 2026-11-29 作り直し（オーナー：模型ではなく本物に近く。魚の口が必ず針に掛かる）。実寸（m）。タイラバ：鉛80g＝ヘッド直径24mm・スカート40本・カーリーネクタイ2本（厚み0.6mm）・アシストライン30/40mm・針（全長18mm・ふところ7mm）。ブレードジグ：40g＝48mm・コロラド13×9.5mm（カップ1.6mm）・リアは太軸シングル。ミノー：120mm・リップ10mm・#6トレブル×3。**ヒットの絵は必ず `rlHit`／`trHit` で置く**（魚の向き→針を引く向きへ→針の刺さる所に口を合わせる。ルアーが頭にめりこむときは口先側へ自動でずらす）。見本：kit_rl_*（scripts/cg/kit/kit-rl.json。口元の拡大は view: "mouth"）。Blender は scripts/cg/blender/lures.py（同じ寸法。場面に `LURE_REAL = True` でタイラバを差しかえ） |
| **コマセの煙幕と仕掛けの位置（同調）** | `kmkRigAt(T, 側, x, y, { vis, cageVis, lean, len, hooked, real, tip })`（カゴの下にサビキが垂れる。側 1 は2つめのカゴ・サビキ `kmkCage2`・`kmkUnits2`）、`kmkSabiki`、`kmkPuffs(key, T, sim, 印, o)`（振った時刻から mkCloud の粒とにごり）、`kmkBox`（煙幕の範囲を式で）・`kmkFrame`（緑／赤の枠）・`kmkCount`、`kmkPair`（同調／ずれの左右比較）、`kmkHit(units, j, T)`（sbHit で口の角に針・`__hitGap`）、`kmkTag`（引き出し線なしの札） | 2026-11-29 cg-komase（kmk_*）。コマセ・撒き餌と仕掛けの位置の回に。Blender は scenes/komase.py（SABIKI_REAL・CAGE・komase(t) の粒） |
| **宇宙から見た地球・月・太陽と潮のふくらみ（模式図）** | `smBase({ th, Am, As, spin, moon2, sun, orbit, pin, wa, hl })`（th＝月の角：π 新月・0 満月・π/2 と 3π/2 半月）、`smLook`・`smWide(P, sh, D)`・`smTopCam`、`smForces(kind, src, th, a, { L, off })`（"pull" 月の引力・"spin" 重心を回る力・"tide" 起潮力の矢印。いちばん長い矢印を地球の半径の 0.62 に）、`smH(n, th, Am, As)`（ふくらみの高さ）、`smTideGraph`（釣り場の潮位の線）、`smMeter`（満ち引きの差の棒）、`smBadge`、`SM_OS11`・`SM_OS26`（大阪 2026年11月の潮位差・26日の毎正時） | 2026-11-30 cg-shio-tsuki（sm_*）。潮汐・月・季節の回に。大陸は作った模様（実際の地図ではない）。ふくらみ・距離は誇張。Blender は scenes/shio.py（堤防のすその捨て石の前をマアジの群れが右へ） |
| **ブレードジグの計算・サワラが追う（船のうえから）** | `FT_BODY.bladeJig`（45g）・`bladeJigL`（30g）・`bladeJigH`（60g）、`FT_SEQ.fsw_fast`・`fsw_top`・`fsw_mid`・`fsw_slow`・`fsw_stop`・`fsw_bite`・`fsw_redo`・`fsw_lt`・`fsw_hv`（水深25m `FSW_O`）、`fswBase()`（海底の板を25mに上げる）、`fswRig`（ブレードは巻いている間だけ回る）・`fswRig2`（2本目・船が流れる計算の竿先から糸）、`fswFish`（ジグの後ろを追う → `near` で尾のフックへ・`leave` で向きを変えて離れる）・`fswHooked`（rlHit で尾のフックを口の角に）・`fswCam`、`fswTip`（船の上：竿先の動きの小窓。ぴくぴく → 止まる → ずしん）、`fswFinder`（魚探：小魚の帯の割れ目と上がる影）、`fswBand`（魚のいる深さの帯）、`fswABC`。立体感の絵：`fswDpPut`・`fswDpFish`・`fswDpHit`。Blender：場面に `JIG_BLADE = True`（opening.py がブレードジグの模型に差しかえる。scenes/fune_sawara.py） | 2026-12-07 cg-fune-sawara（fsw_*）。手元と真下を同じ時刻で見せる回に |
| 画面の部品 | `ftMini`・`ftCtl`（竿とリール）・`ftGraph`・`agGraph`・`ftChip`・`ftNote`・`ftCard`・`ftFinder`・`ftThumbText`、`label`・`legend`・`bigText`・`card`・`drawBar` | 左上の全体図、右上の竿とリール、字幕チップ、注記など |
| 魚（Fish Kit） | `fkGet(id, i, cm)`・`fkPlace(f, 位置, 向き, 頭の上げ角, T)`、`endFish` | 写真から作った海水魚20種（2026-11-20 新しいモデル集 https://cda-social.github.io/aquarium/models-gallery.html に入れ替え。全部 `loadFish` で読み込み済み。イサキの幼魚 isaki_young が増えた） |
| **エビ（テナガエビ・レッドビーシュリンプ）** | `vendor/squidkit/shrimp-kit.js` の `createShrimp(id, { folder, home, floorY })` | 2026-11-20 追加。底を歩く・餌をつまむ・泳ぐ・跳ねる。テナガエビ釣り・河口の回に |
| **砂・岩・石・水草** | `vendor/objectskit/objects-kit.js` の `createObjectKit(folder, renderer)` → `kit.load(id)` | 2026-11-20 追加。砂（river_sand・coral_sand）、玄武岩 r0〜r3、風山石 k1〜k4、水草 sword。実寸、y=0 が砂の面 |
| **淡水魚** | `vendor/freshkit/fish-kit.js` | 2026-11-20 追加。オイカワ（オス・メス）ほか。川の回に |
| イカ（Squid Kit） | `loadSquids`・`createSquid` | アオリイカ・コウイカ（cg-video-plan.md の注意を読む） |
| ルアー・仕掛けの模型 | `ftTenya`、`makeJigReal`、`trRig`（タイラバ）、`sfJig` | テンヤ・メタルジグ・タイラバ |
| サーフ | `sfBed`・`sfBase`・`sfRig`・`sfTopView` など | 砂浜の断面と上からの絵（離岸流） |
| **離岸流の浮き・エサの粒・突堤・着色剤（上から見た砂浜）** | `rgBuoys(t, a, trail)`（渦を回る浮き8個＋沖へ出る2個）、`rgDots(t, a)`（渦にたまる黄色い粒）、`rgGroin`（突堤）、`rgDye(L, a)`（黄緑の筋）、`rgSrc(文字)`（出典の札）、水面の `uniforms.tide`（潮位。砂州が干上がると白波が消える） | 2026-11-27 cg-rigan（rg_*）。sfTop・sfFlow と組み合わせる。動きは模式図 |
| **深さで変わる色（水の中の光）** | `rcBase(d)`・`rcAtt(d)`・`rcSee(hex, d)`・`rcTintObj(obj, d)`・`rcFish`・`rcLure`・`rcDepthBar`・`rcSwatch`・`rcDepthChip`、`RC_K` | 深さ d m の水の中（背景・粒・スネルの窓つき海面）と、色の見え方（模式図）。Fish Kit の魚やルアーの色を深さで変える。色ルアー5本（赤・オレンジ・黄・緑・青）、透明度の白い円板（`rcDisk`）、濁った水（`rcMud`）、光の帯（`rcBeams`）。cg-akai（rc_*）。**魚の色を変える加工は、色の見え方が主題の回だけで使う（2026-11-22 オーナー。ほかの回は 3D モデルの色のまま）** |
| **平たい魚の模式図（ヒラメ・カレイ）と変態** | `hmGet(i)`・`hmPut(F, { p, L, yaw, pitch, m, e, tilt, pig, mirror, T })`（m＝体の形 0 仔魚→1 平たい、e＝右目の移動、tilt＝横になる、pig＝体の色、mirror＝左右反転でカレイ）、`hmAdult(i, x, h, z, yaw, T, o)`・`hmLarva(i, x, y, z, yaw, T, 育ち, o)`・`hmStage(育ち)`、`hmEyeW(F, i)`（目の位置。カメラを決めてから）、`hmHead(e, m)`（頭の輪切りの SVG）、`hmBar(rows, max)`（長さの棒）。Blender は `scripts/cg/blender/hirame_mesh.py`（場面に `PROC_FISH = "hirame"`） | Fish Kit にヒラメ・カレイがないので作った（cg-hirame-me、2026-11-30）。土台は `hyWater(0)` の砂の海底。すきまは `rfClear`。目の向きは「左ヒラメ」（-z が体の左側） |
| **ヒラメのしみ（放流魚の目印）・裏返し・マダイの鼻の穴** | `hmPut` の `blk`（裏の黒いしみ＝人が育てた魚の模式図）・`nat`（天然魚に出る胸びれのつけ根・尾びれのしみ）・`wht`（表の白いしみ）。`hrFlat(i, x, h, z, yaw, T, { L, flip, blk, nat, wht })`（水中で flip 0 表→1 裏を上に）、`hrLoc(F, x, y, z)`（体の中の点→ワールド）、`hrMadai(i, x, h, z, yaw, T, o)`・`hrNosePos(f)`（マダイの鼻の穴のあたり）、`hrNose(c, sz)`（鼻の穴の模式図 SVG：c 0 仕切りあり→1 つながる）、`hrBar(rows, max, w, 名前の幅)`。Blender は `hirame_mesh.STAIN`（場面に `HIRAME_STAIN = 1`）＋ `scenes/houryu.py`（下から見上げる白い裏） | cg-houryu（2026-12-05）。しみの形は模式図と画面に出す |
| **モデルのない魚の色・模様（色変え）** | `jzSkin(f, kind)`（fishkit2 の魚1尾の材質に、地の色＋斑点＋波の線をかぶせる。目のまわりは元のまま。体の座標で決まるので泳いでも模様は動かない）、`JZ_SKINS`（sujiara：赤地に青い点、namihata：こげ茶に白い点と波の線。base・base2・spot・rim・cell・r・wave を足せば新しい魚）、`jzTag(f, 名前, 色)`（魚の背の上の名札） | 2026-12-06 オーナー指示「モデルがない魚は、近い形のモデルの色や模様を変えて実物に近づける（今後も）」。色を変えた1尾は fkGet の番号を分けて使う（材質は1尾ごと）。画面に「〇〇は△△の3Dモデルの色と模様を変えたもの」 |
| **耳石（魚の年齢）・クエとアカアマダイ・砂の上の岩** | `jzOto(輪の数, 大きさ, { show, blur, num, pow })`（耳石の断面の模式図 SVG。blur より外の輪はつぶれて見えにくい＝表面から見たとき）、`jzOtoPut(魚, 明るさ, T)`（頭の中で光る耳石。深さを無視して描くので体の中が透けて見える）、`jzLine(series, { xMax, yMax, prog, marks, spans, band })`（年齢と大きさの折れ線）、`jzRocks`・`jzRockShow(dx)`（hmBase の砂の上に置く作った岩）、`jzKue`・`jzAma`（fishkit2 の kue・amadai。すきまは体の箱で測る `jzLow`）。Blender は `scenes/jiseki.py`（昼の根のクエ。FISH_DIR="fishkit2"） | cg-jiseki（2026-12-06）。耳石の形・輪・位置は模式図と画面に出す |
| **川の断面で魚の居場所・耳石の色の帯・割合の点** | `skwSec(T, tip)`・`skwView(t, cx, dist)`・`skwZones()`（cg-kakou の川を縦に切った断面 kwGrp を、上流の川・汽水・海の名札つきで使う）、`skwFish(i, 口x, 口y, 向き, T, { cm, sc })`（断面のシーバス。小さい魚も 2.2m 以上に大きく表示）、`skwFTag`（断面の魚の名札）、`skwArrow(p0, p1, 色)`（画面の矢印）、`skwOto(bands)`（耳石の断面を色の帯＝居場所の記録で描く模式図）、`skwGrid(nA, nB, 色A, 色B)`（点の数で割合）、`skwMonths(月の配列, 色)`（12か月の帯）、`skwMap`（日本地図に調査地の札）、`skwSea`（hmBase の砂の上のシーバス）。Blender は `scenes/suzuki_kawa.py`（川の丸い石の底のシーバス。NO_KELP・WATER_COLOR） | cg-suzuki-kawa（2026-12-09）。断面・帯の色・受信機は模式図と画面に出す |
| **潮目：にごった水の屋根・2色の海面・断面・河口** | `sySurf(T, { noQuay, spread, sz })`（濁った側と青い側の2色の海面、泡と葉が線へ集まる。堤防の先と釣り人）、`syVol(T, { fx, th, fog })`（海の中。にごりの層が頭の上にかぶさる。fx＝線の位置・th＝厚さ。描いたあと `syEnd()`）、`sySec(T, { fx, adv, dots, mode })`（岸〜沖の断面。mode 1＝流れどうしの潮目でさかい目がななめ）、`syOn("top")`（上から見た河口。`tu.k` で広がり）、`syWay`・`syPath`（ルアーの通り道の太い線）、`sySplit`・`syUpDown`（上＝海面、下＝海の中の2分割）、`syRoof`（dp の海の頭の上の濁り） | 2026-12-27 cg-shiome-yane（sy_*）。潮目・河口・濁り・水潮の回に。断面の高さは大げさ（模式図） |

### 見本の場面（部品の確かめ方）
`python3 scripts/video/narrate.py scripts/cg/kit/kit-demo.json --silent` → `python3 scripts/cg/render_cg.py kit-demo --stills` で、部品ごとの見本（kit_*）の静止画ができる（2026-11-29 の部品は kit-parts.json・kit-rl.json・kit-rl2.json）。部品を直したら、これと既存の動画の `--stills` を見て、ほかの動画が変わっていないことを確かめる。見本の絵は docs/strategy/cg-assets/ に置いてある。

## 2. Blender（scripts/cg/blender/）：冒頭とサムネイル

- **実物に近いルアー（2026-11-29・lures.py）**：`RealTairaba(mat)`（update(L, back, side, t, aim, sp)・hook_tip(k)・hook_bite(k)）、`build_static(name, "minnow"|"bladejig", mat, col)`（戻り値：親と針先のローカル座標）。形の式（hook_geo・treble_geo・tie_geo・blade_geo・minnow_geo・bladejig_geo）は bpy なしで動く：`python3 scripts/cg/blender/lures.py` で寸法を確かめる。タイラバは場面に `LURE = "tairaba"` と `LURE_REAL = True` を書くと opening.py が差しかえる（掛かった後は 0 番の針を口先 snout(t) へ向ける。サムネのアップでは、魚の口の角を hook_bite(0) に合わせて置く）。
- **実物に近いエギ・サビキの針・フカセ・コマセカゴ（2026-11-29 第2段・lures.py）**：`build_egi(name, mat, tip, hue)`（Squid Kit の写真を横と上から貼る。UV マップ UVSide・UVTop と属性 wt。戻り値に カンナの針先 24個）、`build_sabiki_hook(name, mat, skin)`、`build_fukase(name, mat, hook, bait)`（ウキと針＋オキアミ）、`build_cage(name, mat, kind)`。形の式（egi_body_geo・egi_kanna_geo・uki_geo・okiami_geo・cage_pura_geo など）は bpy なしで `python3 scripts/cg/blender/lures.py` で確かめられる。bpy の部分は未確認（最初に使う回で cg-blender-open の test で見る）。Blender にアオリイカの形はまだない（Squid Kit は three.js だけ）

| 部品 | 場所 | 中身・使いどころ |
|---|---|---|
| 共通の海・光・砂・魚・カメラ | `opening.py` | 水の散乱と光の筋、砂、マリンスノー、Fish Kit の魚（主役と群れ）、カメラ。場面の `LURE`・`ENV` で切りかえる |
| **根（岩礁）** | `parts.build_reef(hfn, mat)` | 高さの式 `reef_h(x, y)` から岩の地形を作る。場面に `ENV = "reef"` と `reef_h` を書くだけ。`REEF_STEP`（細かさ）・`REEF_ROUGH`（ごつごつの強さ、丸い捨て石は 0.2。scenes/negakari.py）も書ける |
| **海藻** | `parts.Kelp`・`parts.kelp_roots(hfn, keep_out=...)` | 根の上に帯の葉を生やし、毎コマゆらす。`kelp_keep_out(x, y)` で魚の通り道をあける |
| **サビキ仕掛け** | `parts.Sabiki`（場面に `LURE = "sabiki"`・`N_HOOK`・`rig(t)`） | オモリ・幹糸・ハリス・ハリ・魚の皮・ビーズ。`rig(t)` が（オモリの上の端, [(結び目, ハリスの先)]）を返す |
| タイラバ・メタルジグ | `opening.py` の `place_lure`・`place_jig`（`LURE = "tairaba"` / `"jig"`） | |
| **テトラ（消波ブロック）** | `parts.build_tetra(TETRA, mat)`・`parts.tetra_dist(p, TETRA)`（場面に `ENV = "tetra"` と `TETRA = [(x, y, z, rx, ry, rz, 大きさ)]`） | テトラを並べる。`check_scene.py` が魚とテトラの距離も確かめる |
| **ワーム（ジグヘッド＋ワーム）** | 場面に `LURE = "jig"`・`JIG_MAT = "worm"` | オレンジの胴と鉛の頭。アシストフックとリングは出さない |
| 場面 | `scenes/tairaba.py`（マダイ）、`scenes/jig.py`（ブリと群れ）、`scenes/surf.py`（マゴチ）、`scenes/mebaru.py`（メバルの群れ・根・サビキ）、`scenes/akai.py`（マダイと赤いタイラバ・遠くのマダイ。食わない）、`scenes/tetra.py`（テトラのすそのカサゴとワーム）、`scenes/slope.py`（坂の終わりの段差と捨て石のカサゴ・ワーム。ENV="reef" の reef_h で段差と石を作る） | 動きは時刻 t だけの式。新しい場面はいちばん近いものをコピーして作る |
| **仕掛けなしの場面** | 場面に `LURE = "none"` | 道糸も出さない。魚の群れだけの冒頭に。`scenes/iwashi.py`（カタクチイワシ64匹のベイトボール。終わりに散って消える）、`scenes/aji.py`（マアジ40匹が輪をえがいて泳ぎ、終わりに散って消える）、`scenes/sawara.py`（サワラ14匹が大きな輪をえがき、終わりに散って消える）。`scenes/nabura.py`（中層を速巻きで上がるジグをブリが追って食う・うしろをブリの群れ）、`scenes/kaze.py`（nabura の魚をシーバス suzuki にしたもの）、`scenes/hiruyoru.py`（昼の砂の海底をマダイ7匹がゆったり左から右へ） |
| **ノリ養殖の網と垂れる葉** | 場面に `ENV = "nori"`・`NET_Z`（`parts.build_nori`。網は Wireframe、葉は `Kelp` を下向きに） | `scenes/nori.py`（網の下にクロダイ10匹、主役が頭を上げて葉の先をつつく）。2026-11-24 cg-nori |
| **浮魚礁の係留ロープ** | 場面に `ENV = "fad"`・`FAD_ROPES = [(x, y, 太さ)]`（`parts.build_fad`） | `scenes/katsuo.py`（キハダ16匹がロープの手前で輪をえがく。カツオの代わり）。2026-11-27 cg-katsuo |
| **潮で斜めの糸と、沈んでくるサビキ** | `scenes/nimai.py`（mebaru をもとに、`LINE_DIR` で道糸を斜めに・`knot` を糸に沿って並べる。オモリが潮上から沈んで根の上で止まる） | 2026-11-27 cg-nimaishio。`parts.Sabiki.update(…, line_dir)` に糸の向きを足した（ふだんは真上で今までと同じ） |
| **堤防のすそ（岸壁と捨て石）** | `scenes/oto.py`（`ENV = "reef"`、reef_h に高さ 3.5m の壁と捨て石。クロダイ6匹、仕掛けなし） | 2026-11-25 cg-oto。堤防の足もとの回に |
| **砂の海底すれすれの小魚の群れ** | `scenes/ikanago.py`（iwashi をもとに、カタクチイワシ48匹が平たい群れで砂の上 0.3〜0.8m を回り、終わりに砂へ近づく。散らさない） | 2026-11-28 cg-ikanago（イカナゴの代わり・断り書きあり） |
| **立ち泳ぎのタチウオ** | `scenes/tachiuo.py`（タチウオ 1m が9匹、頭を上にして砂の上 0.6m 以上でゆらゆら。仕掛けなし） | 2026-11-29 cg-tachiuo-kari |
| **夜・常夜灯・ほかの種類の魚・エサのエビ** | 場面に `NIGHT`（0〜1。日光と空を暗く）、`LAMPS = [(x, y, z, 強さW, 広がり度)]`（真下へのスポットライト＝光の筋）、`EXTRA = [(id, 長さ, fn(t))]`（主役と別の種類の魚。fn は (口先, 向き, (位相, 振れ))）、`prey(t)`（約4cmの小エビ。(頭の位置, 向き) か None＝食べられた後） | 2026-11-29 opening.py に追加（ふだんは何も変わらない）。`scenes/neuo.py`（夜の堤防のすそ：常夜灯の光の筋・境目の暗い側のメバル8匹・捨て石のすき間のカサゴ、主役のメバルが小エビに食い上げる）。check_scene.py は EXTRA も見る。bpy の部分は未確認（最初の test で光の強さ LAMPS を確かめる） |
| 題とサムネイルの文字 | `apply_opening.py` | 冒頭の章を差しかえ、題を重ね、サムネイルを作る |

### 書き出し済みの映像（long-media ブランチ。`blender_open.clip` にパスを書くと、書き出さずにそのまま使える）
| 映像 | パス | 中身 |
|---|---|---|
| タイラバとマダイ | `cg/open/cg-fune-tairaba-open.mp4` | 10秒 |
| ジグとブリ | `cg/open/cg-fune-aomono-open.mp4` | 13秒 |
| サーフのジグとマゴチ | `cg/open/cg-surf-open.mp4` | 11秒 |
| 根の上のメバルとサビキ | `cg/open/cg-fune-mebaru-open.mp4`（full の書き出しが終わるとできる） | 10秒。根魚・メバルの回、ショートの頭、長尺のアイキャッチに使える |

文字のないサムネイル用の絵は `cg/open/<slug>-thumb.png`。

## 3. 確かめる道具

| 道具 | 使い方 | 何を確かめるか |
|---|---|---|
| 静止画 | `python3 scripts/cg/render_cg.py <slug> --stills`（縦は `--portrait`）、`--at 秒,秒`、`--thumb` | 画面の重なり・はみ出し |
| **魚と海底のすきま** | `python3 scripts/cg/render_cg.py <slug> --clear` | 0.4秒おきに全編を見て、場面ごとの最小のすきまを出す（0.3m 以上） |
| **並べて見る** | `sh scripts/cg/tools/sheet.sh out.jpg a.jpg b.jpg c.jpg d.jpg` | 静止画4枚を1枚に（確認の手間と読む量を減らす） |
| **仕掛けの計算** | `node scripts/cg/tools/sim_check.mjs <FT_SEQ の名前>…` | ブラウザなしで、底からの高さ・糸の張り・着底の時刻・印を出す |
| **Blender の式** | `python3 scripts/cg/blender/check_scene.py <scene>` | Blender なしで、全コマの式・魚と根のすきま（0.2m 以上）・食う前に突き抜けないこと |
| Blender の試し書き出し | `cg-blender-open.yml`（mode=test。video_run は何でもよい） | 6コマとサムネイルを低画質で。long-media の `cg/open/test/<slug>/` |

## 4. 新しい回を作るときの近道（船釣り・根まわり）
1. cg-wip.md に「作りかけ」を書く（slug・構成・確かめた事実）。
2. main.js：`rfBase()`（根）か `ftBase()`（砂）を土台に、仕掛けは `FT_BODY`・`FT_SEQ` に足して `sim_check.mjs` で確かめる。魚は `mbAt` の `o.id` を変えて置く。
3. 台本は content/cg/cg-fune-mebaru.json をコピーして直す。ショートは short-cg-fune-mebaru.json。
4. Blender：`scenes/mebaru.py` をコピーして魚（`FISH`）と動きを変える。`check_scene.py` → `cg-blender-open.yml` の test。
5. `--stills`・`--clear` → cg-video → cg-blender-open（full）→ 投稿。

## 釣れないのだ。#2（cg-nayami-kakaranai、kh_*）で足した使い回せる部品（2026-12-03）
| 部品 | 使い方 | メモ |
|---|---|---|
| **竿先の小窓** | `khInset(T, { who: "z"・"k", tap, lift, rest, slack })` をショットの中で呼ぶ | 海の中の絵の右上（576×324）に、同じ時刻の堤防の上の竿先を描く（frame の `window.__inset`。dpPost で小窓だけ描く）。道糸は SVG で小窓の中だけ |
| **竿先の高さを変えて保つ** | `FT_SEQ` に `{ tipTo: -0.6, dur: 1.2 }` | 竿を置く・聞き上げる。tipTo を使わない列は今までと同じ |
| **胴付き2本針（堤防）** | `khRig(T, side, オモリの位置, { vis, bait: "dara"・"maru"・"none", left: [針0, 針1], hooked })`、計算から置くのは `khRigSim(T, side, z, ftRun("kh_slack"・"kh_taut"), ts)` | オモリ5号ほど（`FT_BODY.omori5`）。たるみ（L−距離）を道糸のふくらみで描く（`khLine`） |
| **アサリのむき身** | 針の組 hk の子（sbUnits・kmkUnits2 の 0・1 番）。`khAsariSet(un, "dara"・"maru", 残り, T)` | dara＝水管から垂れる（なめらかな管＋ベロ＋ワタ、下から短くなる）、maru＝小さく丸く（針先はワタの中） |
| **カワハギ（fishkit2）** | `khFishAt(f, 口の位置, 頭の向き, T)`、`khPeckFish`（ついばむ）、`khHitFish`（rlHit で口に針。`FK_CORNER.kawahagi`） | 掛かった魚は `khHookCam`（+z の側から横顔） |
| **竿先のコツ（計算）** | `khTap(sim, ts)`：計算の糸の張りの増え方 | たるんでいると 0（竿先に出ない） |
| **横からの外のカメラ** | `khSide("z"・"k", k, o)` | 竿と竿先が画面に入る |
| Blender のエサ | 場面に `N_BAIT` と `bait(t)`（球の列と種類）→ opening.py が球のメッシュを作る。`FISH_DIR = "fishkit2"` で新しいモデル集の魚。種類に `kirimi`・`kawa`（身エサの身と皮）も | scenes/kawahagi.py・negakari.py |
| 根掛かり（three.js） | `ngLost`（なくした仕掛けの行。スコアの下、毎回同じ位置）・`ngGapCam`（石のすき間をのぞくカメラ）・ftSim の `opt.wall`／`opt.wedge`（石の壁・すき間に挟まる） | main.js の ng_*（cg-nayami-negakari） |
| 時計の輪（釣れないのだ。#5〜） | `nsRing(m, 帯きりたん, 帯ずんだもん, a, o)`：群れがいた時間（既定15分）を輪にして、2人の「仕掛けが海の中にあった時間」を外の輪（きりたん・橙）／内の輪（ずんだもん・緑）で重ねる。m までだけ描き、下に合計の分。右上（横 top 128・縦 top 500＝スコアの下）。`o.span`・`o.title`・`o.hi`・`o.sub`。見本ショット `ns_ring_demo`。#5 の帯 `NS_SEG_K`（11分）・`NS_SEG_Z`（4分）・`NS_SEG_Z2`（やり直し10分） | amClock と同じ場所なので同時に出さない。表示は「模式図（この日の例）」 |
| 釣れないのだ。#5（ns_*） | `nsKiri`（きりたんのサビキ・コマセ・追い食い）・`nsHits(units, T, t, [[j, t0]…])`（1本のサビキに順に掛かる。口の角に針）・`nsTangle(c, T, k)`（空中でからまった仕掛け・模式図）・`nsHud`（s.score・s.ring・s.rm0→s.rm）・`nsNote`（会話の窓があるときの注記の位置）。Blender は scenes/sabiki.py（FOLLOW で群れの魚を追い食いで掛ける） | 掛かったアジは sc 1.6（群れと同じくらいに見せる） |

## 水中の光と群れ（2026-12-13 追加、cg-fune-ito で作った使い回せる部品）
参考の技法：/mnt/project-files/claude/cg-refs/README.md（光の筋・水面のゆらぎ・ベイトボール・群れを割る大型魚・深さで青く暗く）。他の人の映像・構図は真似しない。
| 部品 | 使い方 | メモ |
|---|---|---|
| **深さで変わる水** | `uwBase(深さm, { open, camY, rayMax, surfY })`（dpBase の上に作る） | 霧の色と濃さ・光の強さを深さで変える（浅い 0x2a93b8 → 深い 0x03172b）。30m より浅いと光の筋（dpRays）。`open:true` で底と岩を隠す（中層だけ見せる）。dpBase の終わりで `window.__uwReset` を呼んで元に戻す |
| **水面の裏側のゆらぎ** | `uwSurf(T, a)` | 下から見上げた水面のさざ波とコースティクス風の明るさ（シェーダ）。`UW.surfY` が水面の高さ |
| **ベイトボール** | `uwBall(T, 中心, { R, Hh, n(≤1600), len, sp, preds:[{p,r}], sway, vis })` | InstancedMesh の小魚。時刻だけで決まる渦（毎コマ同じ絵になる）。`preds` の位置に穴をあける＝大型魚が群れを割る |
| **群れを割る大型魚** | `uwCross(始点, 終点, 0〜1)` が位置と向き `{p, d}`、カメラは `uwCrossCam(p, d, { side, low, back, up, fov })` | 魚の色はモデルのまま。「イメージ」と表示する |
| **深さの帯** | `uwDepthBar(深さ, a, 最大の深さ=80, o)` | 画面の端に今の深さ（水面〜底）。深い場面ほど暗い青 |
| **リールのカウンター** | `fiLCD(値, a, { mode:"水面から"・"底から", pos, w })` | 船のリール表示を模した窓。数字は台本の例か計算のどちらかを明記 |
| **糸の角度と本当の深さ** | nkSim に `o.stopL`（糸の長さで止める）・`o.liftL`（着底後 m 巻く）。名前つき `NK_DEF.fi_calm`・`fi_cur`・`fi_thick`・`fi_lift` | 数字は画面で言わない（「簡単な物理モデルの計算」）。結果と条件は fish-knowledge.md の「船のタチウオ：カウンターと糸の角度」 |
| **タチウオの群れ（断面図）** | `fiTachiSchool(T, { n, sc:11, pitch:0.35, ... })`、断面の土台 `fiBase`・目盛り `fiRuler` | 断面図では魚を大きく（sc 11）しないと見えない |
| **テンヤの口掛け** | `fiDpHit(...)`：fkHookAt で針先（`fiHookTip`）をタチウオの口に合わせる（`window.__hitGap` にずれ） | FK_CORNER.tachiuo を使う |
| **Blender のテンヤ** | lures.py `build_static("tenya")`（原点＝オモリの頭、+x が頭）。場面で `LURE="jig"`・`JIG_KIND="tenya"`・`JIG_CENTER=0.0` | テンヤのときはリングとアシストフックを隠す（opening.py の place_jig）。見本 scenes/fune_ito.py（斜めに沈むテンヤ・底近くで立つタチウオ・上を回るカタクチの群れ） |
| **C++ の場面（群れ・光・深場の空気）** | `scripts/cg/cpp/render.sh out.mp4 --small maiwashi_lo --big tachiuo --depth 70`、差しこみは `insert_clip.py 元 クリップ 開始秒 出力` | 2026-12-13 オーナー go：次の動画から群れ・光の場面は C++ で作る（main.js を読まずに済みトークンが少ない）。魚のアップ・口掛けは Fish Kit／Blender のまま。詳細 scripts/cg/cpp/README.md |

## 2つの海・海峡の潮（2026-12-24 追加、cg-shiodomari の sd_*）
| 部品 | 使い方 | メモ |
|---|---|---|
| **海面の場面** | `sdSea(T, { quay, bridge, rough, foam, bub, adv })` → `look` → `sdSeaEnd()` | 堤防／海峡の橋。`rough` で波、`adv` で泡と模様の流れた距離。`sdSplit` で左右（縦は上下）に2つの海 |
| **大阪湾〜播磨灘の立体地図** | `sdFlowMap(T, { from, sp })`、位置は `sdLL(経度, 緯度)`、札は `sdMapLab` | 海岸線は Natural Earth（パブリックドメイン）。明石海峡は見やすく広げてある＝「模式図」と出す |
| **海峡の断面と水位** | `sdSec(T, 時刻, …)`、水位 `sdE`・`sdWst`、流れ `sdCur` | 2027-01-09 の満潮・干潮の時刻に合わせた式。段差は大げさ |
| **時計** | `sdClock(時刻, x, y, 半径, a, { sub, about })` | about で「約」 |
| **画面の下の注記** | `sdNote(文)` | 大きな文字と重ならない |

## 夜の河口・ゴカイ（2026-12-28 追加、cg-kawa-bachi の kb_*）
| 部品 | 使い方 | メモ |
|---|---|---|
| **夜の河口（水面の上）** | `kbSurf({ noMan, noPost, post, pr })` → `look` → `kbEnd()` | 川上＝左、海＝右、釣り人の岸は手前。`pr` は明かりの広さ |
| **夜の水の中** | `kbVol({ lamp, fog })` → `look` → `kbEnd()` | 街灯の光の柱つき |
| **ゴカイの群れ** | `kbSwarm(T, { n, c, b, len, al, adv })` | `al` 0＝ばらばら〜1＝海へそろう。1コマに1回だけ |
| **ゴカイ1匹** | `kbWorm(i, u => 位置, T, { R, para, eye, wig, side, up })` | `eye`・`para` で泳ぐ体への変化。9匹まで |
| **スズキが吸いこむ** | `kbBass` → `kbSuck(魚, u, [時刻…], T)`、口は `kbBite` | 口の位置へ自動で寄せる |
| **満潮から○分の目盛り** | `kbMin(分, a)` | 30〜50分は秋のイトメの記録。ほかの種類には使わない |
| **2月のカレンダー** | `kbCal(x, y, 幅, 高さ, a, 進み)` | 日付は `KB_NIGHT` |

## 沈み根・着水と着底のずれ（2026-12-31 追加、cg-chakutei の ct_*）
| 部品 | 使い方 | メモ |
|---|---|---|
| **沈み根のある海の中** | `ctUW(T, { depth, root, fish })` → `look` → `dpEnd` | 根は x=-2、深さ10m |
| **海面と根の影** | `ctSurf(T, { shade })` → `look` → `syEnd()` | 泡は `ctFoam(p, T, a, 大きさ)`、着水は `ctSplash(p, 秒, 大きさ)` |
| **上＝海面／下＝海の中** | `ctUpDown(A, B, 上の割合)` | `A.lab(pj)`・`B.lab(pj)` で枠ごとの札。横の縮尺は両方の `wid` でそろえる |
| **ジグヘッド＋ワーム** | `ctLure(p, 頭の角度, 倍率, T, { heavy, yaw, wag, noBody })`、糸は `ctRope` | `rlHit(ctG.w[0], …)` で針に掛かる |
| **長さの線・札・矢印** | `ctMeas`・`ctTag`・`ctArr` | 引き出し線なし |
| **堤防の後ろから** | `ctQuay(T, { cam })` | 沖＝−x、右＝−z |
| **すきまの測定** | `ctClr(魚, 名前)` | `--clear` の時だけ動く。砂と根の両方を見る |
