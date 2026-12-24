#!/usr/bin/env bash
# C++ の場面を組み立てて mp4 にする（GPU・ブラウザ不要）。
#   scripts/cg/cpp/render.sh out.mp4 --sec 6 --small maiwashi_lo --big tachiuo --depth 70 [--w 1080 --h 1920]
# 魚は Fish Kit（vendor/fishkit2 → vendor/fishkit の順で探す）の glb をそのまま使う。
set -euo pipefail
OUT="$1"; shift
# 指定がなければ マイワシ＋タチウオ（uwscene は最初に見つけた値を使うので末尾に足す）
set -- "$@" --small maiwashi_lo --big tachiuo
D="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$D/../../.." && pwd)"; B="$ROOT/build/cpp"; mkdir -p "$B/m"
g++ -O3 -march=native -Wno-unused-result -std=c++17 -pthread "$D/uwscene.cpp" -o "$B/uwscene"
ARGS=(); while [ $# -gt 0 ]; do
  case "$1" in
    --small|--big)
      k="$1"; id="$2"; shift 2
      if [ "$id" = "none" ]; then ARGS+=("$k" none); continue; fi
      if [ ! -f "$B/m/$id.mesh" ]; then
        g=""; for v in fishkit2 fishkit; do [ -f "$ROOT/scripts/cg/vendor/$v/fish/$id.glb" ] && g="$ROOT/scripts/cg/vendor/$v/fish/$id.glb" && break; done
        [ -n "$g" ] || { echo "Fish Kit に $id がありません" >&2; exit 1; }
        python3 -I "$D/glb2raw.py" "$g" "$B/m/$id" >&2
      fi
      ARGS+=("$k" "$B/m/$id");;
    *) ARGS+=("$1"); shift;;
  esac; done
FPS=30; for ((i=0;i<${#ARGS[@]};i++)); do [ "${ARGS[$i]}" = "--fps" ] && FPS="${ARGS[$((i+1))]}"; done
"$B/uwscene" "${ARGS[@]}" | ffmpeg -v error -y -f image2pipe -framerate "$FPS" -c:v ppm -i - -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p "$OUT"
echo "書き出し: $OUT"
