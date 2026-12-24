# 書き出し済みの長尺（またはショート）の途中の映像を、C++ などで作った別の映像に差しかえる。音（ナレーション）はそのまま。
#   python3 scripts/cg/cpp/insert_clip.py in.mp4 clip.mp4 開始秒 out.mp4
# clip の長さぶんだけ差しかえる（clip は in と同じ縦横・同じ fps にしておく）。
import subprocess, sys
src, clip, t0, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip]).strip())
f = f"[1:v]setpts=PTS-STARTPTS+{t0}/TB[c];[0:v][c]overlay=enable='between(t,{t0},{t0 + dur})':eof_action=pass[v]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", clip, "-filter_complex", f, "-map", "[v]", "-map", "0:a?",
                "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", out], check=True)
print(f"差しかえ: {t0:.2f}〜{t0 + dur:.2f} 秒 → {out}")
