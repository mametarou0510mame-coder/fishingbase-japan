#!/usr/bin/env bash
# 長尺を1本 YouTube に上げて、long-posts.json の記録を push する（long-upload.yml から）。
#   bash scripts/sns/long_upload_one.sh <slug> <publish_at（RFC3339。空ならすぐ公開）>
set -eo pipefail
S="$1"; W="$2"
# long-media は動画がたまって大きい。中身は要る物だけ取りに行く（--filter=blob:none。全部取ると20分以上止まることがあった。2026-12-29）
git fetch -q --depth 1 --filter=blob:none origin +long-media:refs/remotes/origin/long-media
mkdir -p out
for f in "$S.jpg" "$S-chapters.txt"; do git show "origin/long-media:$f" > "out/$f" || { echo "::error::long-media に $f がありません"; exit 1; }; done
# 100MB を超える動画は分割して保存してある（$S.mp4.part-00, -01 …）
if git cat-file -e "origin/long-media:$S.mp4" 2>/dev/null; then
  git show "origin/long-media:$S.mp4" > "out/$S.mp4"
else
  : > "out/$S.mp4"
  for p in $(git ls-tree --name-only origin/long-media | grep "^$S.mp4.part-" | sort); do git show "origin/long-media:$p" >> "out/$S.mp4"; done
fi
[ -s "out/$S.mp4" ] || { echo "::error::動画がありません: $S"; exit 1; }
A=(); [ -n "$W" ] && A=(--publish-at="$W")
python scripts/sns/yt_long.py "$S" "out/$S.mp4" "out/$S.jpg" "out/$S-chapters.txt" --publish "${A[@]}" 2>&1 | tee /tmp/up.log || { echo "::error::$(tail -c 600 /tmp/up.log | tr '\n' ' ')"; exit 1; }
grep -q "invalid_grant" /tmp/up.log && { echo "::error::YouTube の鍵（refresh token）が無効です（invalid_grant）"; exit 1; }
rm -f "out/$S.mp4"
git config user.name "github-actions[bot]"
git config user.email "41898283+github-actions[bot]@users.noreply.github.com"
git add data/sns/long-posts.json data/sns/yt-comments 2>/dev/null || true
git commit -qm "長尺動画の${W:+予約}投稿記録: $S${W:+（公開 $W）}" || exit 0
for i in 1 2 3 4 5; do git pull --rebase -X theirs origin main && git push && exit 0; sleep 10; done
exit 1
