#!/bin/bash
# 東北きりたんの公式 MMD モデル（無料・zunko.jp）を、書き出しのときだけ取ってくる。
# 公開リポジトリには入れない（再配布しない。.gitignore 済み）。利用条件 https://zunko.jp/guideline.html
set -e -o pipefail
D="$(cd "$(dirname "$0")" && pwd)/vendor/zunko"
# 2026-12-14：zunko.jp につながらない日に、きりたんを使わない回（cg-kawa-ayu）まで書き出しが止まった。
#   「釣れないのだ。」は打ち切り（2026-12-11）なので、取れなくても警告だけで先へ進む（きりたんは仮の人形になる）
if [ ! -f "$D/kiritan_pmx_1/kiritan.pmx" ]; then
  ok=0
  for i in 1 2; do
    curl -sSLf --connect-timeout 20 -m 120 -A "TsuredokiKansai/0.1" -o /tmp/kiritan_pmx_1.zip https://zunko.jp/sozai/model/kiritan_pmx_1.zip && { ok=1; break; }
    sleep 5
  done
  if [ $ok = 1 ]; then
    (cd "$D" && unzip -o -q /tmp/kiritan_pmx_1.zip)
    ls -l "$D/kiritan_pmx_1/kiritan.pmx"
  else
    echo "::warning::zunko.jp につながらないので、きりたんのモデルなしで書き出します"
  fi
fi

# ずんだもん（人型）の MMD モデル：オーナーが用意したものを暗号化して置いている（zundamon.tar.enc）。鍵は Secrets の ZUNKO_KEY
if [ ! -f "$D/zundamon/zundamon.pmx" ] && [ -f "$D/zundamon.tar.enc" ]; then
  if [ -n "$ZUNKO_KEY" ]; then
    openssl enc -d -aes-256-cbc -pbkdf2 -iter 200000 -pass env:ZUNKO_KEY -in "$D/zundamon.tar.enc" | tar -x -C "$D"
    ls -l "$D/zundamon/zundamon.pmx"
  else
    echo "::warning::ZUNKO_KEY がないので、ずんだもんは仮の人形のまま"
  fi
fi
