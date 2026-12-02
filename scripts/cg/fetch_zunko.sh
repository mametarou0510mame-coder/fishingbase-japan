#!/bin/bash
# 東北きりたんの公式 MMD モデル（無料・zunko.jp）を、書き出しのときだけ取ってくる。
# 公開リポジトリには入れない（再配布しない。.gitignore 済み）。利用条件 https://zunko.jp/guideline.html
set -e -o pipefail
D="$(cd "$(dirname "$0")" && pwd)/vendor/zunko"
[ -f "$D/kiritan_pmx_1/kiritan.pmx" ] && exit 0
for i in 1 2 3; do
  curl -sSLf -A "TsuredokiKansai/0.1" -o /tmp/kiritan_pmx_1.zip https://zunko.jp/sozai/model/kiritan_pmx_1.zip && break
  sleep 10
done
(cd "$D" && unzip -o -q /tmp/kiritan_pmx_1.zip)
ls -l "$D/kiritan_pmx_1/kiritan.pmx"

# ずんだもん（人型）の MMD モデル：オーナーが用意したものを暗号化して置いている（zundamon.tar.enc）。鍵は Secrets の ZUNKO_KEY
if [ ! -f "$D/zundamon/zundamon.pmx" ] && [ -f "$D/zundamon.tar.enc" ]; then
  if [ -n "$ZUNKO_KEY" ]; then
    openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass env:ZUNKO_KEY -in "$D/zundamon.tar.enc" | tar -x -C "$D"
    ls -l "$D/zundamon/zundamon.pmx"
  else
    echo "::warning::ZUNKO_KEY がないので、ずんだもんは仮の人形のまま"
  fi
fi
