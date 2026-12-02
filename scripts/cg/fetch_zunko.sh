#!/bin/bash
# 東北きりたんの公式 MMD モデル（無料・zunko.jp）を、書き出しのときだけ取ってくる。
# 公開リポジトリには入れない（再配布しない。.gitignore 済み）。利用条件 https://zunko.jp/guideline.html
set -e
D="$(cd "$(dirname "$0")" && pwd)/vendor/zunko"
[ -f "$D/kiritan_pmx_1/kiritan.pmx" ] && exit 0
for i in 1 2 3; do
  curl -sSLf -A "TsuredokiKansai/0.1" -o /tmp/kiritan_pmx_1.zip https://zunko.jp/sozai/model/kiritan_pmx_1.zip && break
  sleep 10
done
(cd "$D" && unzip -o -q /tmp/kiritan_pmx_1.zip)
ls -l "$D/kiritan_pmx_1/kiritan.pmx"
