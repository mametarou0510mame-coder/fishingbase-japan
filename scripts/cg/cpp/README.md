# C++ の水中場面（scripts/cg/cpp）

群れ・光・粒子が主役の場面を、three.js（main.js）を読まずに軽く作るための道具。依存なし（g++ と ffmpeg だけ）。
魚が主役のカット（口に針・掛かって暴れる等）は今までどおり Fish Kit（main.js）／Blender で作る。

## いつ使う
- ベイトの群れ（カタクチ・マイワシ）が渦を巻く、上から光の筋・コースティクス、深場の暗い水の空気感。
- 捕食魚が群れの外を回る遠景（`--big`）。アップには向かない。
- 1カット1主題。6秒前後の短い差しこみが基本。

## 使いかた
```
# 横 1280x720（既定）。深さで水の色・光が変わる（5m 以下は水面とコースティクスあり、35m 超で暗い）
scripts/cg/cpp/render.sh out.mp4 --sec 6 --small maiwashi_lo --big tachiuo --depth 70
# 縦（ショート・リール）
scripts/cg/cpp/render.sh out.mp4 --w 1080 --h 1920 --small katakuchi_lo --big none
# 既存の動画の 開始秒 から差しこむ（音はそのまま）
python3 scripts/cg/cpp/insert_clip.py in.mp4 clip.mp4 42.0 out.mp4
```
- オプション：`--fps 30 --sec 6 --n 2500（群れの数） --small 魚ID --big 魚ID|none --big-scale 1.1 --depth 8 --seed 7`
- 魚ID は vendor/fishkit2 → vendor/fishkit の glb 名（拡張子なし）。build/cpp/m/ に変換して使う。
- 目安：720p 6秒で約1分（4コア）。
- 冒頭に入れるときは Blender 冒頭（cg-blender-open.yml）と同じく、書き出し後の動画に insert_clip.py で重ねる。
