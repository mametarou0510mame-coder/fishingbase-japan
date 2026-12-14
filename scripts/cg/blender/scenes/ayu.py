# カワドキ #2「冬、アユは川にいない？」（cg-kawa-ayu）の冒頭とサムネイル：12月の砂浜の浅い海、砂の底のすぐ上を泳ぐ稚アユの群れ。
# haze.py をもとに、主役を fishkit2 の ayu（ayu.glb、CC0）を体長 3.5cm にしたもの（稚アユのイメージ。色は3Dモデルのまま）にし、
# まわりに同じ大きさの群れ（SCHOOL）を置いた。砂の底（ENV="sand"）、水は冬の砂浜の澄んだ青緑（WATER_COLOR）。
# 主役は奥から手前へ出てきて、顔がこちらを向く（T_THUMB＝サムネイル）。魚の動きはイメージ。動きは時刻 t（秒）だけで決まる。opening.py から読む。単位 m。
# 確かめ：python3 scripts/cg/blender/check_scene.py ayu（魚の下端は砂から 0.2m 以上）
import math
from mathutils import Vector

FISH = "ayu"
FISH_DIR = "fishkit2"
FISH_LEN = 0.035
LURE = "none"
ENV = "sand"
ROCKS = False       # 2026-12-14 砂浜なので奥の岩を出さない
CLIP_START = 0.004  # 2026-12-14 カメラが魚から 5〜10cm。既定の 0.1m だと頭が切れて黒く写り、サムネに魚が写らなかった（test 49185352156）
SAND_DISP = 0.012   # 2026-12-14 体長 3.5cm の目線では 0.06 の起伏が大岩に見えるので弱く
WATER_COLOR = ((0.60, 0.86, 0.88), (0.26, 0.46, 0.50))   # 冬の砂浜の澄んだ青緑
SEC = 13.0          # 冒頭（silent 9.0 秒 × 1.3 ＋ 1）
TT = 10.0           # 顔がいちばんこちらを向く時刻
T_THUMB = TT
CAM_OFF = (0.03, -0.1, 0.008)
LENS = 40
CAM_KMAX = 2.0
T_BITE = TT
THUMB_SHIFT = -0.28
THUMB_K = 0.55
FSTOP = 4.0
THUMB_FSTOP = 22.0   # 2026-12-14 サムネはカメラが魚から約5cmでピントが浅く、魚全体がぼけた（test 49187916372）
A = Vector((0.085, 0.075, 0.335))    # 最初にいる所（奥）
B = Vector((0.018, 0.012, 0.325))    # 手前に出てくる所
# 群れ：(x, y, z, 体長, 位相)。主役のうしろ・まわり（砂から 0.3m 以上。2026-12-14 +0.075m 上げた）
SCHOOL = [(0.10, 0.12, 0.345, 0.034, 0.0), (0.14, 0.09, 0.325, 0.031, 0.9), (0.07, 0.16, 0.365, 0.036, 1.7), (0.17, 0.14, 0.355, 0.033, 2.4),
          (0.12, 0.19, 0.315, 0.030, 3.1), (0.20, 0.10, 0.375, 0.035, 3.9), (0.05, 0.21, 0.335, 0.032, 4.6), (0.16, 0.22, 0.385, 0.034, 5.3),
          (0.23, 0.17, 0.335, 0.031, 0.5), (0.09, 0.26, 0.365, 0.033, 1.3), (0.26, 0.24, 0.355, 0.036, 2.0), (0.19, 0.29, 0.325, 0.030, 2.8)]


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


H0 = Vector((-1.0, -0.15, 0.0)).normalized()   # 最初の向き（左）
H1 = Vector((-0.35, -1.0, 0.05)).normalized()  # こちら（カメラ）を向く


def move(t):
    return sstep(2.0, TT, t)


def snout(t):
    w = Vector((0.003 * math.sin(0.4 * t), 0.002 * math.sin(0.31 * t + 1.0), 0.002 * math.sin(0.53 * t)))
    return A.lerp(B, move(t)) + w


def heading(t):
    h = H0.lerp(H1, sstep(6.0, TT, t)) + Vector((0.03 * math.sin(0.4 * t), 0.0, 0.02 * math.sin(0.5 * t)))
    return h.normalized()


def swim(t):
    return 3.2 * t + 1.5 * move(t), 0.06 + 0.05 * (sstep(2.0, 4.0, t) - sstep(TT - 1.0, TT + 1.0, t))


def lure_now(t):
    return snout(t)


def lure_axis(t):
    return None


W0 = Vector((0.12, 0.14, 0.345))     # 引きの絵の中心


def cam_target(t):
    acc = Vector((0, 0, 0))
    for i in range(9):
        x = t + (i - 4) * 0.08
        acc += snout(x) - heading(x) * 0.015
    hero = acc / 9
    return W0.lerp(hero, sstep(1.0, TT - 2.0, t))


def sep(t):
    return 1.6 * (1.0 - sstep(1.0, TT - 1.5, t))


def focus(t):
    return snout(t)


def light(t, thumb=False):
    """opening.place_all へ：（太陽の強さの倍率, 空の明るさの倍率, 太陽の色）"""
    return 1.35, 1.3, (1.0, 0.98, 0.94)


def school(i, t):
    x0, y0, z0, ln, ph = SCHOOL[i]
    # 群れはゆっくり左（-x）へ。ひとりずつ少しゆれる
    p = Vector((x0 - 0.006 * t + 0.006 * math.sin(0.7 * t + ph), y0 + 0.005 * math.sin(0.5 * t + 2 * ph), z0 + 0.004 * math.sin(0.9 * t + ph)))
    d = Vector((-1.0, 0.12 * math.cos(0.6 * t + ph), 0.05 * math.sin(0.7 * t + ph))).normalized()
    return p, d, (3.2 * t + ph, 0.07), ln
