---
name: ffmpeg-skill
description: ツレドキの動画ファイルを点検・手直しする道具（音量・黒画面・無音・規格の点検、コマ表、切り出し、縦横の変更、音量そろえ）。書き出した動画を確かめるとき、完成した動画を少しだけ直すときに使う。3DCG の場面や声を作る道具ではない。
---
# ffmpeg-skill（外部の道具。github.com/kajisho5/ffmpeg-skill 5.6.0、MIT）

**かならず `scripts/cg/tools/ffskill.sh` から使う**（`npx ffmpeg-skill` や `setup` を直接打たない）。版を固定し、中身の一致を確かめ、鍵を渡さず、できるときはネットも切って動かす。ffmpeg 6.1 以上が要る。

    F=scripts/cg/tools/ffskill.sh

## 書き出したあとの点検（数秒で終わる。何も書きかえない）
    $F check v.mp4 --platform youtube   # 音量・規格。ショートも youtube のまま
    $F check v.mp4 --content            # 黒画面・止まった絵・1コマだけのちらつき・無音・音の途切れ
    $F look v.mp4 -o sheet.jpg          # 12コマの一覧
    $F look v.mp4 --strip -o strip.png  # 全体を1枚に。場面の変わる時刻も出る
- `check` は合わない項目があると終了コード 1 になる（こわれたのではない）。
- `WARN colour`・`WARN sample rate`（24000Hz）は今のツレドキの動画では毎回出る。
- 絵の中身（字の重なり・切れ・声の読み）は見つけられない。cg-kata.md のチェックの代わりにはならない。

## 手直し（元のファイルは変えず、別の名前で出す）
    $F loudness v.mp4 -o v14.mp4 -I -14 --sample-rate 48000   # 音量をそろえる。絵はそのまま
    $F edit v.mp4 -o part.mp4 --from 0:10 --to 0:40           # 切り出し
    $F edit v.mp4 -o frame.jpg --at 4                         # 1コマ
    $F edit --help／$F NAME --help                            # ほかの機能
- 新しく書き出す動画の音量は、書き出しの最後に scripts/cg/loudness.py が自動でそろえる（-15.5 LUFS 前後）。もう一度 `loudness` をかけない。上の手直しは、2026-12-31 より前に書き出した動画を使い直すときだけ。
- 縦のショートは、横の動画を切り抜かず、今までどおり縦（PORTRAIT）で書き出す。
- 声からの字幕（`--captions auto`）は聞き取りのデータが要るので使えない。字幕は台本から作る。

## 版を上げるとき
新しい版の中身（setup・通信・起動するもの）を見てから、ffskill.sh の V と SUM を一緒に変える。自動では上げない。
