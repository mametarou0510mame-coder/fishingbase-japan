# カワドキ #2「放流ニジマスは2時間でどこへ消える？」（cg-kawa-trout）の冒頭：冬の淵の底。
# amago.py（#1）と同じ淵の底で、大きな石の陰（下流側）にじっと集まるニジマス（Fish Kit2 nijimasu、CC0）。「釣れなくなった魚は、まだここにいる」の絵。
# 水は冷たい冬の川の色（WATER_COLOR）。仕掛け・エサはなし。地形は模式図、魚の動きはイメージ。動きは時刻 t（秒）だけで決まる。
# 確かめ：python3 scripts/cg/blender/check_scene.py amago（魚の下端は石から 0.2m 以上）
import math
from mathutils import Vector

FISH = "nijimasu"
FISH_DIR = "fishkit2"
FISH_LEN = 0.30
LURE = "none"
ENV = "reef"
NO_KELP = True       # 川なので海藻なし（opening.py）
NIGHT = 0.25          # 冬の曇り空の淵（少し暗く）
WATER_COLOR = ((0.62, 0.82, 0.9), (0.30, 0.55, 0.68))   # （散乱, 吸収）冬の川の青緑
SEC = 12.5            # 冒頭の章（kd_tr_hook）は声入りで 11.33 秒（2026-12-09 full が「映像が短い」で失敗）＋1秒
TT = 8.6
T_THUMB = 7.0
CAM_OFF = (0.35, -1.45, -0.05)
LENS = 32
CAM_KMAX = 2.4
T_BITE = TT
THUMB_SHIFT = -0.2
THUMB_K = 0.45

# 淵の底の石：(x, y, 半径, 高さ)。主役は大きな石（0.9, 1.2）の下流側（-x）で休む
STONES = [(0.95, 1.25, 0.62, 0.70), (-1.6, 2.6, 0.40, 0.42), (2.2, 2.9, 0.45, 0.48), (-0.6, 3.6, 0.35, 0.36),
          (1.8, 0.2, 0.28, 0.25), (-2.2, 0.9, 0.30, 0.30), (0.2, 4.4, 0.50, 0.55), (2.9, 1.6, 0.32, 0.3),
          (-1.2, -0.4, 0.22, 0.2), (0.6, -0.8, 0.2, 0.16), (-2.9, 3.4, 0.45, 0.5), (3.4, 3.9, 0.5, 0.52)]
SCHOOL = [(-0.9, 2.2, 0.38, 0.28, 0.0), (1.9, 2.4, 0.62, 0.27, 1.7), (-0.35, 1.75, 0.34, 0.29, 3.1)]   # うしろの仲間（石の近くでじっと）。放流ニジマスは数匹で集まる
A = Vector((0.05, 0.62, 0.36))   # 大きな石の下流側（-x）・手前（-y）。カメラとの間に石が入らない


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def reef_h(x, y):
    """川底からの高さ。丸い石＋細かい砂利の凸凹"""
    st = 0.0
    for sx, sy, r, h in STONES:
        d2 = ((x - sx) ** 2 + (y - sy) ** 2) / (r * r)
        if d2 < 1.0:
            st = max(st, h * math.sqrt(1.0 - d2))
    grav = 0.05 + 0.02 * math.sin(9.1 * x + 2.3 * y) * math.sin(7.7 * y - 1.9 * x)   # 0.02 より高く：砂に沈めず、全面を小石の底に
    return st + grav


def kelp_keep_out(x, y):
    """川なので海藻は生やさない（いちばん奥の石の上だけ、苔のように少し）"""
    return y < 4.2


H0 = Vector((1.0, 0.02, 0.02)).normalized()   # 上流（+x）を向いて休む


def snout(t):
    w = Vector((0.03 * math.sin(0.35 * t), 0.02 * math.sin(0.27 * t + 1.0), 0.015 * math.sin(0.41 * t)))
    return A + H0 * (FISH_LEN * 0.5) + w


def heading(t):
    return (H0 + Vector((0, 0.04 * math.sin(0.3 * t), 0.02 * math.sin(0.45 * t)))).normalized()


def swim(t):
    return 0.9 * t, 0.035


def lure_now(t):
    return snout(t)


def lure_axis(t):
    return None


W0 = Vector((0.4, 1.6, 0.55))


def cam_target(t):
    hero = snout(t) - heading(t) * 0.1
    return W0.lerp(hero, sstep(1.0, 7.0, t))


def sep(t):
    return 2.2 * (1.0 - sstep(1.0, 7.0, t))


def focus(t):
    return snout(t)


def school(i, t):
    x0, y0, z0, ln, ph = SCHOOL[i]
    p = Vector((x0 + 0.03 * math.sin(0.2 * t + ph), y0 + 0.02 * math.sin(0.3 * t + ph), z0 + 0.015 * math.sin(0.4 * t + ph)))
    d = Vector((1.0, 0.05 * math.cos(0.3 * t + ph), 0.02)).normalized()
    return p, d, (0.8 * t + ph, 0.03), ln
