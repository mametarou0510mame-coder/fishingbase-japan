# 船のうえから「船のサワラ、巻く速さで海の中はどう変わる？」（cg-fune-sawara）の冒頭：nabura.py をもとに、着底したブレードジグ（約5cm。
# lures.build_static("bladejig")：低重心の胴・お尻にブレードとフック）を船のほう（-x）へ斜め上に速く巻き上げる。後ろ（+x）・少し下から
# サワラ（Fish Kit sawara、CC0）が1尾ついて来て、終わり近くに追いついて「お尻のフック」をくわえる（口の角に針）。魚の動きはイメージ。
# 動きは時刻 t（秒）だけで決まる。opening.py から読む。海底は z=0（単位 m）。
import math
from mathutils import Vector

FISH = "sawara"
FISH_LEN = 0.70
LURE = "jig"
JIG_BLADE = True      # opening.py：ブレードジグの模型に差しかえる（2026-12-07）
SEC = 22.5          # 冒頭の章（見積もり約16.4秒）×1.3＋1
CAM_OFF = (0.25, -1.0, 0.16)
LENS = 36
CAM_KMAX = 1.5
JIG_LEN = 0.048
JIG_W = 1.0
LINE_DIR = (-1.0, 0.0, 0.8)   # 糸は船（-x）の竿先へ、斜め上

V_R = 0.55                     # 船のほうへ進む速さ m/s（画面の中で追えるように遅め）
VZ = 0.11                      # 上がる速さ m/s（底の近くを斜めに。背景に砂と岩が入るように）
Z0 = 0.45                      # 着底したところから
X0 = 3.0
T_BITE = 19.6
T_DASH = T_BITE - 0.6
T_THUMB = T_BITE + 0.3
THUMB_K = 0.6
THUMB_SHIFT = -0.22
BJ_TAIL = 0.059               # ジグの頭からお尻のフックの先までの長さ（くわえたあと、口の角に針がくるように）


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def jig(t):
    t = max(t, 0.0)
    # 速巻き：一定の速さで、小さく左右にゆれながら、斜め上へ
    return Vector((X0 - V_R * t, 0.03 * math.sin(2 * math.pi * 1.8 * t), Z0 + VZ * t + 0.02 * math.sin(2 * math.pi * 3.6 * t)))


def jig_axis_free(t):
    """頭から尾への向き（頭は進む向き -x・少し上）。速巻きで小さく左右にふるえる"""
    a = Vector((1.0, 0.0, -0.25)).normalized()
    w = 0.22 * math.sin(2 * math.pi * 3.6 * t)
    return Vector((a.x * math.cos(w), a.x * math.sin(w), a.z)).normalized()


def jig_smooth(t):
    acc = Vector((0, 0, 0))
    for i in range(13):
        acc += jig(t - 0.6 + i * 0.1)
    return acc / 13


S0 = Vector((3.6, 0.9, 0.75))


def follow(t):
    """ジグのうしろ（+x）・少し下・少し奥。近づいていく"""
    k = sstep(2.0, T_DASH, t)
    return jig_smooth(t) + Vector((0.5 - 0.25 * k + 0.04 * math.sin(1.1 * t), 0.08 * math.sin(0.7 * t) + 0.08, -0.12 + 0.08 * k))


def snout_pre(t):
    S = S0.lerp(follow(t), sstep(0.0, 2.6, t))
    return S.lerp(jig(t) + jig_axis_free(t) * BJ_TAIL, sstep(T_DASH, T_BITE, t))


SB = snout_pre(T_BITE)

def snout(t):
    if t < T_BITE:
        p = snout_pre(t)
    else:
        u = t - T_BITE
        # 掛かると首を振りながら、糸に引かれて岸側（-x）へ、少し上へ
        p = SB + Vector((-0.5 * u, 0.06 * math.sin(2 * math.pi * 2.6 * u), 0.12 * u))
    return p


def heading(t):
    if t < T_BITE:
        v = snout(t + 0.12) - snout(t - 0.12)
        d = v.normalized() if v.length > 0.01 else Vector((-1, 0, 0))
        to = jig(t) - snout(t)
        if to.length > 1e-4:
            d = d.lerp(to.normalized(), 0.6 * sstep(1.5, 3.2, t)).normalized()
        if d.x > -0.2:   # 前（-x）を向く。うしろ向きに進まない
            d = Vector((-0.2, d.y, d.z)).normalized()
    else:
        d = Vector((-1, 0, 0))
    h = math.hypot(d.x, d.y) or 1.0
    d = Vector((d.x / h, d.y / h, max(-0.35, min(0.35, d.z))))
    u = t - T_BITE
    yaw = 0.4 * math.sin(2 * math.pi * 2.2 * u)
    hk = Vector((-math.cos(yaw), math.sin(yaw), 0.15)).normalized()
    return d.normalized().lerp(hk, sstep(T_BITE - 0.05, T_BITE + 0.35, t)).normalized()


def bj_mouth(t):
    """くわえたあと：口の角（口先から少し奥）。opening.py がここにお尻の針先を合わせる"""
    if t < T_BITE:
        return None
    return snout(t) - heading(t) * 0.025


def lure_now(t):
    if t < T_BITE:
        return jig(t)
    d = heading(t)
    return snout(t) + d * BJ_TAIL


def lure_axis(t):
    if t < T_BITE:
        return jig_axis_free(t)
    a = -heading(t)
    return jig_axis_free(T_BITE).lerp(a, sstep(T_BITE - 0.1, T_BITE + 0.1, t)).normalized()


def swim(t):
    def freq(x):
        if x < T_DASH:
            return 1.6 + 0.4 * sstep(0, 3, x)
        if x < T_BITE:
            return 4.5
        return 3.8
    n = max(int(t * 200), 1)
    cyc = sum(freq(i * t / n) for i in range(n)) * t / n
    amp = 0.07 + 0.05 * sstep(T_DASH - 0.2, T_DASH, t) + 0.03 * sstep(T_BITE, T_BITE + 0.3, t)
    return cyc, amp


def sep(t):
    real = min((lure_now(t) - snout(t)).length, 3.0)
    return 0.8 + (real - 0.8) * sstep(0.5, 2.5, t)


def cam_target(t):
    def c(x):
        body = snout(x) - heading(x) * 0.22
        k = sstep(0.0, 2.0, x)
        return jig_smooth(x).lerp(jig_smooth(x) * 0.5 + body * 0.5, k) + Vector((0, 0, 0.02)) if x < T_BITE else lure_now(x) * 0.4 + body * 0.6
    acc = Vector((0, 0, 0))
    for i in range(9):
        acc += c(t + (i - 4) * 0.08)
    return acc / 9


def focus(t):
    return jig(t).lerp(snout(t), sstep(0.5, 3.0, t))


# うしろを横切るサワラの群れ（主役とジグからは離す：y は 3m 以上うしろ）
SCHOOL = [
    (6.0, 3.2, 1.9, 0.70, 0.0),
    (7.1, 3.9, 2.4, 0.76, 1.3),
    (5.2, 4.6, 2.1, 0.66, 2.1),
]


def school(i, t):
    x0, y0, z0, ln, ph = SCHOOL[i]
    p = Vector((x0 - 1.0 * t, y0 + 0.1 * math.sin(0.5 * t + ph), z0 + 0.15 * math.sin(0.8 * t + ph)))
    d = Vector((-1.0, -0.05 * math.cos(0.5 * t + ph), -0.12 * math.cos(0.8 * t + ph))).normalized()
    return p, d, (1.7 * t + ph, 0.07), ln
