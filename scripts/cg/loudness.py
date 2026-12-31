# 書き出しの最後に、音量を YouTube の目安（-14 LUFS 前後）の近くにそろえる（2026-12-31 オーナー決定）。
# それまでの動画は -24 LUFS 前後で、ほかの動画より小さかった。小さい音は YouTube 側では上げてくれない。
# うまくいかないときは元の音のまま進める（投稿を止めない）。
#   python3 scripts/cg/loudness.py in.wav   … 上書きする
import json
import os
import subprocess
import sys

TARGET, PEAK, LRA = -14.0, -1.5, 11.0  # ピークをおさえるので、仕上がりは -15.5 前後になる（狙いを上げても変わらない）


def measure(path):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", f"loudnorm=I={TARGET}:TP={PEAK}:LRA={LRA}:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True).stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])


def apply(wav):
    tmp = wav + ".loud.wav"
    try:
        m = measure(wav)
        before = float(m["input_i"])
        if not -60 < before < 0:  # 声なしの試し書き出しなど
            print(f"音量：{before} LUFS のためそのまま")
            return
        af = (f"loudnorm=I={TARGET}:TP={PEAK}:LRA={LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", af, "-ar", "48000", "-c:a", "pcm_s16le", tmp], check=True)
        after = measure(tmp)
        os.replace(tmp, wav)
        print(f"音量：{before} → {after['input_i']} LUFS（ピーク {after['input_tp']} dBTP）")
    except Exception as e:  # noqa: BLE001
        if os.path.exists(tmp):
            os.remove(tmp)
        print(f"::warning::音量をそろえられなかったので元の音のまま進めます: {e}")


if __name__ == "__main__":
    apply(sys.argv[1])
