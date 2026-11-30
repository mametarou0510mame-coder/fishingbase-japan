# cg-tairaba-awasenai2：タイラバ「合わせると？」の作り直し（2026-11-30 オーナー指示）

オーナー：「昨日投稿した動画は今から作り直して」「今すぐ作り直して投稿まで実行しよう」「ショートは変更なし」。
元の動画（11/29 投稿の cg-tairaba-awasenai）は、**オーナーがもう非公開にした**（非公開のお願いは不要。元の動画には触れない）。

## 添付の2つの patch（どちらも `git am -3`。順番が大事）
1. `1-cg-rittai-sample-work.patch.txt`：立体感の絵（dp_*）の部品。main の 94bf578 の上の1コミット。cg-rittai-sample は見本なので、書き出さない・ORDER に入れない・Blender を動かさない。縦の構図の直しは今回は後回し（cg-wip.md の節に残す）。
2. `2-cg-tairaba-awasenai2-work.patch.txt`：タイラバの作り直し。1 の上の1コミット（cg-wip.md の差分は 1 の節を目印にしている）。

main が進んで当たらないときは、patch の中身を手で入れる（main.js は window.frame の直前に dp_* の節と ta2_* の節、rlMat の3か所、window.frame の2か所）。

## 作り直しの中身
- content/cg/cg-tairaba-awasenai2.json：セリフ・題・Blender の冒頭・サムネの設定は元の回と同じ。場面だけ変えた
  - 「アタリの正体」ta_atari → ta2_atari（ネクタイを追い、コツコツかじる）
  - 「合わせると」の3行目 → ta2_leave（タイラバが上へ跳ね、マダイが離れていく）
  - 「巻き続けると」の3行目 → ta2_hit（口の角にハリ。rlHit）
- scripts/cg/main.js：ta2_atari・ta2_leave・ta2_hit
- data/sns/yt-comments/cg-tairaba-awasenai2.txt（固定コメント。元と同じ文面）

## やること
1. 2つの patch を順に当てる → 静止画を全部確かめる（ta2_* の名札の重なり・魚のはみ出し、ヒットは口の角と針を拡大で、魚と海底のすきま）→ push
2. cg-video.yml（slug=cg-tairaba-awasenai2, chunks=8。dp_* の場面は重いので、時間切れなら増やす）→ cg-compress.yml
3. cg-blender-open.yml（mode=full, frames_run=46238806418 で差しかえだけ。冒頭のセリフは元の回と同じ。だめなら test → full）
4. **投稿まで進める（オーナーの許可ずみ）**：大きな問題がなければ、long-upload.yml を slug=cg-tairaba-awasenai2 の指定で1本だけ出す。ほかの回の順番・定時の投稿は変えない。**ショートは作らない・出さない。** 大きな問題（魚が埋まる・針が口からずれる・真っ暗など）が直せなかったときだけ、投稿せずにオーナーに知らせる。
5. オーナーに報告：新しい動画のURL、固定コメントの文面、確認した静止画2〜3枚、自信がなかった点。
6. cg-wip.md のこの回の節を消し、cg-video-plan.md の制作済みに1行。

## 未確認（このセッションで確かめてほしい）
- 全コマの魚と海底のすきま、ヒットの拡大（window.__hitGap）
- 本番の声での長さ（--silent の見積もりは 174.7 秒）
