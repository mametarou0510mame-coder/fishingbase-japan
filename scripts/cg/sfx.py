# 3DCG 動画の音の演出（効果音と、ごく小さな音楽）。すべて numpy で作った音で、外の素材は使わない。
# content/cg/<slug>.json のシーンに書いたときだけ働く（書いていない動画は今までどおり）:
#   "sfx": [[時刻, 種類], ...]   時刻＝シーンの中の秒。"k2+0.3"（3行目のセリフの頭＋0.3秒）・"end-1.5"（シーンの終わりの1.5秒前）も書ける
#                                種類＝whoosh・pop・ding・boom・riser・tick・sparkle・splash
#   "mood": "calm" | "tense" | "none"   そのシーンの音楽（省くと前のシーンと同じ。最初は none）
#   "tail": 秒   セリフのあとの間。この間の音楽は小さく残す（"tailmood": "calm" などで変えられる）
# 2026-12-18 cg-ito-mieru（オーナー：「もっと凝った編集でワクワクする動画に」）で追加。
import wave

import numpy as np

SR = 24000


def _env(n, a=0.01, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.minimum(1, (n / SR - t) / max(r, 1e-4))


def _lp(x, k):
    """かんたんなローパス（移動平均）"""
    k = max(1, int(k))
    return np.convolve(x, np.ones(k, dtype=np.float32) / k, mode="same")


def synth(kind, seed=0):
    rng = np.random.default_rng(100 + seed)
    if kind == "whoosh":
        n = int(0.7 * SR); t = np.arange(n) / SR
        x = rng.standard_normal(n).astype(np.float32)
        lo, hi = _lp(x, 60), _lp(x, 6)
        k = t / t[-1]
        return (lo * (1 - k) + hi * k) * np.sin(np.pi * k) ** 2 * 0.5
    if kind == "riser":
        n = int(1.6 * SR); t = np.arange(n) / SR; k = t / t[-1]
        ph = 2 * np.pi * np.cumsum(180 + 900 * k ** 2) / SR
        x = 0.25 * np.sin(ph) + 0.3 * _lp(rng.standard_normal(n).astype(np.float32), 8) * k
        return x * k ** 1.5 * np.minimum(1, (t[-1] - t) / 0.03) * 0.6
    if kind == "boom":
        n = int(1.2 * SR); t = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(95 * np.exp(-t * 3) + 38) / SR
        return np.sin(ph) * np.exp(-t * 3.2) * 0.9 + 0.15 * _lp(rng.standard_normal(n).astype(np.float32), 40) * np.exp(-t * 9)
    if kind == "ding":
        n = int(1.4 * SR); t = np.arange(n) / SR
        x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((1318, 0.5, 3.5), (1976, 0.25, 5), (2637, 0.18, 6), (3951, 0.08, 8)))
        return x * np.minimum(1, t / 0.004) * 0.5
    if kind == "pop":
        n = int(0.16 * SR); t = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(420 + 500 * np.exp(-t * 40)) / SR
        return np.sin(ph) * np.exp(-t * 28) * 0.5
    if kind == "tick":
        n = int(0.05 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 110) * 0.3
    if kind == "sparkle":
        n = int(0.9 * SR); t = np.arange(n) / SR; x = np.zeros(n, dtype=np.float32)
        for i, f in enumerate((2093, 2637, 3136, 4186)):
            t0 = i * 0.09; m = t >= t0
            x[m] += 0.22 * np.sin(2 * np.pi * f * (t[m] - t0)) * np.exp(-(t[m] - t0) * 7)
        return x * 0.6
    if kind == "splash":
        n = int(0.8 * SR); t = np.arange(n) / SR
        x = _lp(rng.standard_normal(n).astype(np.float32), 5) - _lp(rng.standard_normal(n).astype(np.float32), 80)
        return x * np.minimum(1, t / 0.01) * np.exp(-t * 5) * 0.5
    if kind == "drag":  # リールが鳴る（細かいクリックの連なり）
        n = int(1.6 * SR); t = np.arange(n) / SR
        rate = 38 + 30 * np.exp(-t * 1.5); ph = np.cumsum(rate) / SR
        clk = (np.mod(ph, 1.0) < 0.12).astype(np.float32)
        return clk * _lp(rng.standard_normal(n).astype(np.float32), 3) * np.minimum(1, t / 0.02) * np.exp(-t * 1.6) * 0.55
    if kind == "bubbles":
        n = int(1.4 * SR); t = np.arange(n) / SR; x = np.zeros(n, dtype=np.float32)
        for i in range(9):
            t0 = 0.05 + i * 0.14 + 0.05 * rng.random(); m = (t >= t0) & (t < t0 + 0.09); tt = t[m] - t0
            x[m] += 0.3 * np.sin(2 * np.pi * (420 + 260 * rng.random() + 2600 * tt) * tt) * np.sin(np.pi * tt / 0.09)
        return x * 0.5
    return np.zeros(1, dtype=np.float32)


NOTE = {"A2": 110.0, "C3": 130.81, "D3": 146.83, "E3": 164.81, "F2": 87.31, "F3": 174.61, "G2": 98.0, "G3": 196.0, "A3": 220.0, "B3": 246.94, "C4": 261.63, "D4": 293.66, "E4": 329.63, "G4": 392.0, "A4": 440.0}
CHORDS = [("A2", "E3", "A3", "C4", "E4"), ("F2", "C3", "F3", "A3", "C4"), ("C3", "G3", "C4", "E4", "G4"), ("G2", "D3", "G3", "B3", "D4")]


def music(total, moods):
    """moods：[(開始秒, 終了秒, "calm"|"tense"|"none")]。やわらかい和音（4秒ごと）＋ tense のときだけ細かい刻み"""
    n = round(total * SR); t = np.arange(n) / SR  # int だと丸めで1サンプル短くなり、声と長さが合わず止まることがある（2026-12-24）
    bar = 4.0
    pad = np.zeros(n, dtype=np.float32); arp = np.zeros(n, dtype=np.float32)
    nb = int(total / bar) + 1
    for b in range(nb):
        ch = CHORDS[b % 4]; i0 = int(b * bar * SR); i1 = min(n, int((b + 1) * bar * SR) + int(0.5 * SR))
        if i0 >= n:
            break
        tt = np.arange(i1 - i0) / SR
        e = np.minimum(1, tt / 0.8) * np.minimum(1, (tt[-1] - tt) / 0.6 + 1e-6)
        for j, nm in enumerate(ch):
            f = NOTE[nm]
            pad[i0:i1] += (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.004 * tt + 1) + 0.18 * np.sin(2 * np.pi * 2 * f * tt)) * e * (0.5 if j == 0 else 0.3)
        for s in range(16):  # 8分の刻み（和音の音を上がり下がり）
            f = NOTE[ch[1 + (s * 3) % 4]] * 2; j0 = i0 + int(s * bar / 16 * SR); j1 = min(n, j0 + int(0.22 * SR))
            if j0 >= n:
                break
            ts = np.arange(j1 - j0) / SR
            arp[j0:j1] += np.sin(2 * np.pi * f * ts) * np.exp(-ts * 14) * (0.5 if s % 4 == 0 else 0.32)
    gp = np.zeros(n, dtype=np.float32); ga = np.zeros(n, dtype=np.float32)
    for a, b, m in moods:
        i0, i1 = int(a * SR), min(n, int(b * SR))
        if m in ("calm", "tense"):
            gp[i0:i1] = 1.0
        if m == "low":  # 無音の間：音楽を消しきらず、小さく残す
            gp[i0:i1] = 0.35
        if m == "tense":
            ga[i0:i1] = 1.0
    sm = np.ones(int(0.35 * SR), dtype=np.float32); sm /= sm.sum()
    gp, ga = np.convolve(gp, sm, mode="same"), np.convolve(ga, sm, mode="same")
    out = _lp(pad, 6) * gp * 0.035 + arp * ga * 0.03
    fade = np.minimum(1, np.minimum(t / 1.5, (total - t) / 2.5 + 1e-6))
    return (out * np.clip(fade, 0, 1)).astype(np.float32)


def _at(spec, it):
    if isinstance(spec, (int, float)):
        return it["start"] + spec
    s = str(spec)
    if s.startswith("end"):
        return it["end"] + float(s[3:] or 0)
    if s.startswith("k"):
        i = 1
        while i < len(s) and s[i].isdigit():
            i += 1
        k = int(s[1:i]); off = float(s[i:] or 0)
        cues = it["cues"]
        return (cues[min(k, len(cues) - 1)][0] if cues else it["start"]) + off
    return it["start"] + float(s)


def apply(path, timeline, total):
    """ナレーションの wav に、効果音と音楽を重ねる。台本に sfx・mood が1つもなければ何もしない"""
    if not any(it["scene"].get("sfx") or it["scene"].get("mood") for it in timeline):
        return False
    with wave.open(path) as w:
        assert w.getframerate() == SR
        voice = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    n = len(voice)
    fx = np.zeros(n, dtype=np.float32)
    moods, cur = [], "none"
    for si, it in enumerate(timeline):
        s = it["scene"]
        cur = s.get("mood", cur)
        tail = s.get("tail", 0)
        moods.append((it["start"], it["end"] - tail, cur))
        if tail:
            moods.append((it["end"] - tail, it["end"], s.get("tailmood", "low")))  # tailmood：間の音楽（既定は小さく残す）
        for j, (spec, kind) in enumerate(s.get("sfx", [])):
            x = synth(kind, si * 10 + j).astype(np.float32)
            i0 = int(max(0, _at(spec, it)) * SR)
            if i0 < n:
                fx[i0:i0 + len(x)] += x[: n - i0] * 0.5
    out = np.clip(voice + fx + music(n / SR, moods)[:n], -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    return True
