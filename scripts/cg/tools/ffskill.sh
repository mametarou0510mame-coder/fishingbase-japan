#!/usr/bin/env bash
# ffmpeg-skill（github.com/kajisho5/ffmpeg-skill、MIT）を、版を固定して動かす。使い方は .claude/skills/ffmpeg-skill/SKILL.md
#   scripts/cg/tools/ffskill.sh check v.mp4 --platform youtube
# 外部のプログラムなので、鍵（GH_TOKEN など）を渡さず、できるときはネットも切って動かす。
# 版を上げるときは、中身を見てから V と SUM を一緒に変える。
set -euo pipefail
V=5.6.0
SUM=56d1affb36232239b895e933b66af5dc298eac68c0433e7d61a53d82af2d9e70cabf38ab6acd4ed6eeb82393e7b40162d18b15512ebd62daf8f429c64df14238
D="${XDG_CACHE_HOME:-$HOME/.cache}/tsuredoki-ffskill/$V"
if [ ! -f "$D/ok" ]; then
  T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
  curl -fsSL --retry 3 -o "$T/p.tgz" "https://registry.npmjs.org/ffmpeg-skill/-/ffmpeg-skill-$V.tgz"
  echo "$SUM  $T/p.tgz" | sha512sum -c --quiet - || { echo "error: ダウンロードした中身が、確かめた版とちがいます" >&2; exit 1; }
  mkdir -p "$D/home"; tar xzf "$T/p.tgz" -C "$D"; touch "$D/ok"
fi
command -v ffmpeg >/dev/null || { echo "error: ffmpeg がありません（apt-get install -y ffmpeg）" >&2; exit 1; }
NET=(); unshare -rn true 2>/dev/null && NET=(unshare -rn)
exec env -i PATH="$PATH" HOME="$D/home" LANG=C.UTF-8 "${NET[@]}" node "$D/package/bin/ffmpeg-skill.js" "$@"
