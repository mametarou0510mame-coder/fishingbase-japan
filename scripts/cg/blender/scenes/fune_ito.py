# 船のタチウオ「同じタナに合わせたのに隣だけ釣れる」（cg-fune-ito 案3、2026-12-13 作り直し）の冒頭：深場（暗く青い海）。
# 手前＝隣の人のテンヤ（主役の仕掛け。群れの高さで誘っている）。奥＝自分のテンヤ（lure2。はじめは同じ高さ、だんだん上へ浮いて群れから外れる）。
# 底の近くに昼のタチウオ（Fish Kit tachiuo、CC0）が頭を上げて立ち泳ぎ。終わり近くに主役のタチウオが隣のテンヤの針をくわえる（食う瞬間・向きはイメージ）。
# テンヤは lures.build_static("tenya")。糸は船の側へ斜め（LINE_DIR）。動きは時刻 t（秒）だけで決まる。opening.py から読む。海底は z=0（単位 m）。
import math
from mathutils import Vector

FISH = "tachiuo"
FISH_LEN = 1.0
LURE = "jig"
JIG_KIND = "tenya"     # opening.py：テンヤの模型（2026-12-13）
JIG_CENTER = 0.0       # 糸の結び目＝模型の原点（オモリの頭）
JIG_LEN = 0.2
JIG_W = 1.0
SEC = 19.5             # 冒頭の章（見積もり約13.9秒）×1.3＋1
CAM_OFF = (0.3, -1.2, -0.03)   # 試し書き出しでテンヤが小さかったので寄せた（-1.55 → -1.2）
LENS = 34
CAM_KMAX = 1.6
LINE_DIR = (-0.75, 0.0, 1.0)   # 糸は船の側へ斜め上（潮に流されている）
NIGHT = 0.35                   # 深場：光を弱く（試し書き出しで暗すぎたので 0.45 → 0.35）
WATER_COLOR = ((0.10, 0.32, 0.55), (0.06, 0.20, 0.42))   # 散乱・吸収：暗い青
FSTOP = 2.8
T_BITE = 14.8
T_DASH = T_BITE - 1.4
T_THUMB = T_BITE + 0.35
THUMB_K = 0.55
THUMB_SHIFT = -0.22
CORNER = 0.06          # 口先から口の角まで（体長の割合。main.js の FK_CORNER tachiuo と同じ）


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


A0 = Vector((-1.9, 0.15, 3.0))   # テンヤの入ってくる所（左上の奥）
A1 = Vector((0.15, 0.0, 1.2))   # 底の近く（タチウオのそば）
T_DOWN = 8.0


def tenya(t):
    """隣のテンヤ：群れの高さで、小さく誘っている（上下にゆっくり）"""
    return A1 + Vector((0.015 * math.sin(1.7 * t), 0.02 * math.sin(1.1 * t + 1.0), 0.05 * math.sin(1.3 * t)))


B0 = Vector((-0.40, 0.75, 1.22))   # 自分のテンヤ：はじめは同じ高さ（奥）
B1 = Vector((-0.50, 0.90, 1.78))   # だんだん上へ浮いて、群れから外れる


def lure2(t):
    """自分のテンヤ（位置, 頭から尾への向き）。opening.py が同じ模型をもう1つ置く"""
    k = sstep(1.0, T_BITE - 1.0, t)
    p = B0.lerp(B1, k) + Vector((0.012 * math.sin(1.5 * t + 2.0), 0.0, 0.04 * math.sin(1.3 * t + 0.6)))
    return p, tenya_axis_free(t + 3.1)


def tenya_axis_free(t):
    """頭から尾への向き：ほぼ水平（2026-12-13 オーナー：テンヤは海底に対して水平のイメージ）。頭は糸の側（-x）、尾と針は +x。頭が少しだけ上"""
    w = 0.08 * math.sin(1.3 * t)
    return Vector((math.cos(w), math.sin(w), -0.12 + 0.03 * math.sin(1.9 * t))).normalized()


S0 = Vector((0.95, 0.35, 1.65))   # 主役の口先（立ち泳ぎ）


def snout_pre(t):
    stand = S0 + Vector((0.03 * math.sin(0.3 * t), 0.03 * math.sin(0.25 * t), 0.05 * math.sin(0.45 * t)))
    hook = tenya(t) + tenya_axis_free(t) * 0.2   # 針のあたり（テンヤの後ろ）
    near = hook + Vector((0.12, 0.05, -0.02))
    return stand.lerp(near, sstep(T_DASH - 4.0, T_DASH, t)).lerp(hook, sstep(T_DASH, T_BITE, t))


SB = snout_pre(T_BITE)


def snout(t):
    if t < T_BITE:
        return snout_pre(t)
    u = t - T_BITE
    # 掛かると頭をふりながら、横へ少し引く（体は底にふれない高さ）
    return SB + Vector((0.12 * u, 0.05 * math.sin(2 * math.pi * 2.4 * u), 0.02 * u))


def heading(t):
    if t < T_DASH - 4.0:
        a = 1.2 + 0.06 * math.sin(0.35 * t)   # 立ち泳ぎ：頭を約70°上げる
        return Vector((-math.cos(a) * 0.6, 0.0, math.sin(a))).normalized()
    if t < T_BITE:
        to = (tenya(t) + tenya_axis_free(t) * 0.2) - snout(max(t - 0.8, 0.0))   # 少し前の口先から針へ（向きが近すぎて暴れないように）
        up = Vector((-0.35, 0.0, 0.94)).normalized()
        d = up.lerp(to.normalized() if to.length > 1e-3 else up, sstep(T_DASH - 4.0, T_DASH - 1.0, t))
        return d.normalized()
    u = t - T_BITE
    yaw = 0.35 * math.sin(2 * math.pi * 2.2 * u)
    d = Vector((-0.8, math.sin(yaw) * 0.5, 0.35)).normalized()
    return d


def bj_mouth(t):
    """くわえたあと：口の角（口先から少し奥）。opening.py がここにテンヤの針先を合わせる"""
    if t < T_BITE:
        return None
    return snout(t) - heading(t) * (CORNER * FISH_LEN)


def lure_now(t):
    return tenya(t)


def lure_axis(t):
    if t < T_BITE:
        return tenya_axis_free(t)
    u = t - T_BITE
    a = tenya_axis_free(t)
    return Vector((a.x + 0.1 * math.sin(2 * math.pi * 2.4 * u), a.y, a.z)).normalized()


def swim(t):
    def freq(x):
        if x < T_DASH - 4.0:
            return 0.9
        if x < T_BITE:
            return 1.8
        return 3.2
    n = max(int(t * 120), 1)
    cyc = sum(freq(i * t / n) for i in range(n)) * t / n
    amp = 0.035 + 0.03 * sstep(T_DASH - 2, T_DASH, t) + 0.03 * sstep(T_BITE, T_BITE + 0.3, t)
    return cyc, amp


def sep(t):
    return min((lure_now(t) - snout(t)).length, 2.5)


def cam_target(t):
    def c(x):
        body = snout(x) - heading(x) * 0.3
        return tenya(x).lerp(body, 0.25 + 0.3 * sstep(T_DOWN - 3, T_DASH, x))
    acc = Vector((0, 0, 0))
    for i in range(9):
        acc += c(t + (i - 4) * 0.1)
    return acc / 9


def focus(t):
    return tenya(t).lerp(snout(t), sstep(T_DOWN - 2, T_DASH, t))


# うしろのタチウオ（立ち泳ぎ。主役とテンヤからは離す）：(x, y, 口先の高さ, 向き ±1, 位相, 長さ)
SCHOOL = [(-1.4, 2.2, 1.7, 1, 0.0, 0.95), (1.9, 2.8, 2.0, -1, 1.7, 1.05), (0.4, 3.6, 1.85, 1, 3.1, 0.9),
          (-2.6, 3.4, 2.1, -1, 2.2, 1.0), (2.9, 1.9, 1.75, 1, 4.4, 0.95)]


def school(i, t):
    x, y, z, s, ph, ln = SCHOOL[i]
    a = 1.2 + 0.06 * math.sin(0.35 * t + ph)
    p = Vector((x + 0.04 * math.sin(0.3 * t + ph), y + 0.03 * math.sin(0.25 * t + ph), z + 0.06 * math.sin(0.4 * t + ph)))
    d = Vector((s * math.cos(a), 0.08 * math.sin(0.3 * t + ph), math.sin(a))).normalized()
    return p, d, (0.8 * t + ph, 0.03), ln


# 上のほうを回るカタクチイワシの小さな群れ（奥。模式図）
def _iw(i):
    def f(t):
        th = i * 0.52 + 0.45 * t
        r = 0.55 + 0.12 * math.sin(i * 1.7)
        c = Vector((0.3, 3.0, 3.3 + 0.25 * math.sin(i * 2.3)))
        p = c + Vector((r * math.cos(th), r * math.sin(th) * 0.6, 0.1 * math.sin(t + i)))
        d = Vector((-math.sin(th), math.cos(th) * 0.6, 0.0)).normalized()
        return p, d, (3.0 * t + i, 0.1)
    return f


EXTRA = [("katakuchi", 0.12, _iw(i)) for i in range(12)]
