# 見える化「大潮・小潮はなぜ起きる？」（cg-shio-tsuki）の冒頭：堤防のすその捨て石の前を、マアジ（Fish Kit aji、CC0）の群れが
# 潮の流れに乗るように左から右へ泳ぐ（潮が動くと魚も動くと言われる、のイメージ）。地形は oto.py の堤防のすそと捨て石を使い回し。
# 仕掛けはなし（LURE = "none"）。地形は模式図、魚の動きはイメージ。動きは時刻 t（秒）だけで決まる。opening.py から読む。砂の底は z=0（単位 m）。
# 確かめ：python3 scripts/cg/blender/check_scene.py shio（魚の下端は石・壁から 0.2m 以上）
import math
from mathutils import Vector

FISH = "aji"
FISH_LEN = 0.26
LURE = "none"
ENV = "reef"
SEC = 13.5          # 冒頭の章の見積もり（narrate.py --silent 約9.2秒）×1.3＋1秒より長く
T_THUMB = 7.0
CAM_OFF = (0.35, -1.45, -0.1)
LENS = 30
CAM_KMAX = 1.0
T_BITE = 99.0
THUMB_SHIFT = -0.25
THUMB_K = 0.72   # サムネは主役のマアジに寄る

# 捨て石：(x, y, 半径, 高さ)
STONES = [(-0.80, -0.7, 0.32, 0.45), (-0.70, 0.45, 0.36, 0.50), (-0.95, 1.45, 0.34, 0.48), (-1.05, 2.5, 0.38, 0.55),
          (-1.20, -1.6, 0.32, 0.42), (-0.65, 3.4, 0.30, 0.40), (-1.30, 0.95, 0.32, 0.50), (-1.25, 3.3, 0.34, 0.5)]
# （oto.py のクロダイの並び。ここでは使わない）（x0, y0, z0, 長さ, 位相）。カメラ（-y 側）から 2〜4.5m 奥。左から右へ
SCHOOL_OTO = [(-0.9, 2.0, 1.25, 0.40, 0.0), (-0.5, 2.9, 1.55, 0.44, 1.7), (-0.2, 3.6, 1.15, 0.38, 3.1),
          (-0.9, 4.2, 1.75, 0.42, 4.4), (0.3, 4.8, 1.35, 0.40, 2.2)]


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def reef_h(x, y):
    """砂の底からの高さ。左は堤防のすそ（壁、高さ 3.5m）、その前に捨て石"""
    wall = sstep(-1.55, -1.8, x) * 3.5
    st = 0.0
    for sx, sy, r, h in STONES:
        d2 = ((x - sx) ** 2 + (y - sy) ** 2) / (r * r)
        if d2 < 1.0:
            st = max(st, h * math.sqrt(1.0 - d2))
    rough = 0.03 * math.sin(5.1 * x + 1.7 * y) * math.sin(4.3 * y - 0.9 * x)
    v = max(wall, st)
    return max(0.0, v + rough * min(v / 0.2, 1.0))


def kelp_keep_out(x, y):
    """海藻は壁のすそだけ（魚の通り道にはおかない）"""
    return x > -1.45


def h(i, k):
    v = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return v - math.floor(v)


N = 22
SCHOOL = list(range(N))
SP = 0.22   # 群れが右へ進む速さ（m/s）


def snout(t):
    """主役の口先：石の上を左から右へ（潮に乗るイメージ）。底から 1.05m 前後"""
    x = -0.55 + SP * t + 0.02 * math.sin(0.9 * t)
    y = 0.05 + 0.04 * math.sin(0.5 * t + 0.4)
    z = 1.05 + 0.03 * math.sin(0.7 * t)
    return Vector((x, y, z))


def heading(t):
    v = snout(t + 0.05) - snout(t - 0.05)
    return v.normalized() if v.length > 1e-6 else Vector((1, 0, 0))


def swim(t):
    return 2.4 * t, 0.07


def lure_now(t):
    return snout(t)


def lure_axis(t):
    return None


def cam_target(t):
    acc = Vector((0, 0, 0))
    for i in range(9):
        x = t + (i - 4) * 0.08
        acc += snout(x) - heading(x) * 0.1
    return acc / 9 + Vector((0.05, 0.25, 0.08))


def sep(t):
    return 0.0


def focus(t):
    return snout(t)


def school(i, t):
    """群れ：主役のまわりと奥（y 0.3〜2.6m）。高さは石の上 0.5m 以上になるように底から 0.95〜1.9m"""
    ox = -1.15 + 3.0 * h(i, 1)
    oy = 0.35 + 2.3 * h(i, 2)
    oz = 0.95 + 0.95 * h(i, 3)
    ph = 6.283 * h(i, 4)
    ln = 0.22 + 0.06 * h(i, 5)
    sp = SP * (0.92 + 0.16 * h(i, 6))
    p = Vector((ox + sp * t + 0.03 * math.sin(0.8 * t + ph), oy + 0.05 * math.sin(0.5 * t + ph), oz + 0.04 * math.sin(0.7 * t + ph)))
    d = Vector((1.0, 0.06 * math.cos(0.5 * t + ph), 0.05 * math.cos(0.7 * t + ph))).normalized()
    return p, d, (2.4 * t + ph, 0.07), ln
