# cg-tairaba-awasenai のサムネイル用（2026-11-29）：scenes/tairaba.py をもとに、実物に近いタイラバ（lures.RealTairaba）を使い、
# マダイがタイラバをネクタイごとくわえて反転する瞬間（T_THUMB）を寄りで撮る。冒頭の映像もこの場面で書き出す（前作の 10 秒の映像では章の長さに足りなかった）。
# 掛かったあとは opening.py が 0 番の針を口先 snout(t) へ向ける。口の角と hook_bite(0) が合っているかは cg-blender-open の mode=test で必ず見る（bpy の部分は未確認）。
# 動きは時刻 t（秒）だけで決まる。opening.py から読む。
import math
from mathutils import Vector

FISH = "madai"
FISH_LEN = None     # モデルのまま（45cm）
LURE = "tairaba"
LURE_REAL = True
SEC = 14.0          # 冒頭の章が声入りで 13.24 秒（2026-11-29 full が「映像が短い」で失敗）→ 前作の映像の使い回しをやめ、この場面を書き出す
T_THUMB = 8.75
CAM_OFF = (0.22, -1.1, -0.12)
LENS = 50
THUMB_K = 0.75
THUMB_SHIFT = -0.12
SCHOOL = []


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


RISE = 0.55        # 等速巻きの上がる速さ m/s
T_DASH, T_BITE = 7.9, 8.3
LEN = 0.451        # マダイの長さ（モデルのまま 45cm）


def lure(t):
    """タイラバの頭の位置。着底 → 0.4 秒で巻き始め（タッチ＆ゴー）→ 等速で上がる"""
    z = 0.045 + RISE * max(t - 0.4, 0.0)
    return Vector((0.012 * math.sin(2.1 * t), 0.010 * math.sin(1.3 * t + 1.0), z))


def follow(t):
    """追う位置（口の先）：タイラバの少し後ろ下。ゆっくり左右に揺れる。海底近くでは下げすぎない"""
    f = lure(t) + Vector((-0.30 + 0.04 * math.sin(1.7 * t), 0.10 * math.sin(0.8 * t), -0.20 + 0.03 * math.sin(1.1 * t)))
    f.z = max(f.z, 0.42)
    return f


S0 = Vector((-1.7, 1.0, 0.45))


def snout_pre(t):
    if t < 3.4:
        return S0.lerp(follow(t), sstep(0.0, 3.4, t))
    if t < T_DASH:
        return follow(t)
    # 食いつく：スカートの下へ一気に寄る
    return follow(t).lerp(lure(t) + Vector((0, 0, -0.03)), sstep(T_DASH, T_BITE, t))


SB = snout_pre(T_BITE)


def snout(t):
    if t < T_BITE:
        return snout_pre(t)
    u = t - T_BITE
    # 掛かった後：糸に引かれて上がりながら、首を振る
    return SB + Vector((0.03 * math.sin(2 * math.pi * 2.6 * u), 0.04 * math.sin(2 * math.pi * 1.9 * u + 0.6), 0.30 * u))


def lure_now(t):
    """掛かったあとは、ハリが口にかかり、ヘッドは口の少し上（遊動式：糸がヘッドを通る）"""
    if t < T_BITE:
        return lure(t)
    k = sstep(T_BITE, T_BITE + 0.25, t)
    return snout(t).lerp(snout(t) + Vector((0, 0, 0.045)) + heading(t) * 0.006, k)


def heading(t):
    S = snout(t)
    if t < T_BITE:
        v = (snout(t + 0.05) - snout(t - 0.05))
        v = v.normalized() if v.length > 1e-6 else Vector((1, 0, 0))
        to = lure(t) - S
        to = to.normalized() if to.length > 1e-4 else v
        d = v.lerp(to, sstep(1.6, 3.4, t)).normalized()
    else:
        d = Vector((1, 0, 0))
    u = t - T_BITE
    # 掛かると糸に引かれて頭がやや上（約25°）。マダイ特有の首振り（叩き）で左右に振る（2026-11-12 オーナー：ヒットの絵を自然に）
    yaw = 0.45 * math.sin(2 * math.pi * 2.2 * u) + 1.1 * sstep(T_BITE, T_BITE + 0.5, t) * math.exp(-max(0.0, u - 0.5) * 2.0)   # 反転（くわえて向きを変える）
    hk = Vector((0.9 * math.cos(yaw), 0.9 * math.sin(yaw), 0.45)).normalized()
    k = sstep(T_BITE - 0.05, T_BITE + 0.35, t)
    return d.lerp(hk, k).normalized()


def swim(t):
    """尾を振る位相（回）と振れ幅。追う 2Hz、突っ込む 5Hz、掛かると 4Hz で大きく"""
    def freq(x):
        if x < T_DASH:
            return 2.1
        if x < T_BITE:
            return 5.0
        return 4.0
    n = max(int(t * 200), 1)
    cyc = sum(freq(i * t / n) for i in range(n)) * t / n
    amp = 0.06 + 0.06 * sstep(T_DASH - 0.2, T_DASH, t) + 0.03 * sstep(T_BITE, T_BITE + 0.3, t)
    return cyc, amp


def cam_target(t):
    def c(x):
        body = snout(x) - heading(x) * 0.2   # 魚の体の真ん中
        return lure_now(x) * 0.4 + body * 0.6 + Vector((0, 0, 0.03))
    acc = Vector((0, 0, 0))
    for i in range(9):
        acc += c(t + (i - 4) * 0.08)
    return acc / 9




def sep(t):
    return (lure_now(t) - snout(t)).length


def lure_axis(t):
    return None


def focus(t):
    return snout(t)


def school(i, t):
    return None
