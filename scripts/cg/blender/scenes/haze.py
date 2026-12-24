# アカデミー R21「マハゼの1年」（cg-haze）の冒頭とサムネイル：昼の河口の砂泥の底、すぐ上を泳ぐマハゼ。
# suzuki_kawa.py をもとに、主役を fishkit2 の mahaze（mahaze.glb、CC0）にし、根（岩）をなくして砂の底（ENV="sand"）、
# 水を河口の少しにごった青緑（WATER_COLOR）にした。マハゼは奥から手前（カメラの左）へ出てきて、顔がこちらを向く（T_THUMB＝サムネイル）。
# 魚の動きはイメージ。動きは時刻 t（秒）だけで決まる。opening.py から読む。砂の底は z=0（単位 m）。
# 確かめ：python3 scripts/cg/blender/check_scene.py haze（魚の下端は砂から 0.2m 以上）
import math
from mathutils import Vector

FISH = "mahaze"
FISH_DIR = "fishkit2"   # opening.py：vendor/fishkit2/fish/mahaze.glb
FISH_LEN = 0.16
LURE = "none"
ENV = "sand"
WATER_COLOR = ((0.66, 0.82, 0.80), (0.34, 0.52, 0.52))   # 河口の汽水の青緑（少しにごり）。suzuki_kawa と同じ
SEC = 18.0          # 冒頭の章（silent 14.4 秒）。本番の声で約16秒 → 1.3倍＋1秒の目安より少し短め（suzuki_kawa と同じ比）
TT = 13.6           # 顔がいちばんこちらを向く時刻
T_THUMB = TT
CAM_OFF = (0.13, -0.42, 0.03)
LENS = 40
CAM_KMAX = 2.0
T_BITE = TT
THUMB_SHIFT = -0.28
THUMB_K = 0.55
FSTOP = 5.0        # test 1（2026-12-10）：サムネイルの顔がぼけたので、ぼけを弱く
SCHOOL = []
A = Vector((0.34, 0.30, 0.30))    # 最初にいる所（奥）
B = Vector((0.07, 0.05, 0.28))    # 手前に出てくる所


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


H0 = Vector((-1.0, -0.15, 0.0)).normalized()   # 最初の向き（左）
H1 = Vector((-0.35, -1.0, 0.05)).normalized()  # こちら（カメラ）を向く


def move(t):
    return sstep(2.0, TT, t)


def snout(t):
    w = Vector((0.01 * math.sin(0.4 * t), 0.008 * math.sin(0.31 * t + 1.0), 0.008 * math.sin(0.53 * t)))
    return A.lerp(B, move(t)) + w


def heading(t):
    h = H0.lerp(H1, sstep(6.0, TT, t)) + Vector((0.03 * math.sin(0.4 * t), 0.0, 0.02 * math.sin(0.5 * t)))
    return h.normalized()


def swim(t):
    return 1.6 * t + 1.5 * move(t), 0.05 + 0.05 * (sstep(2.0, 4.0, t) - sstep(TT - 1.0, TT + 1.0, t))


def lure_now(t):
    return snout(t)


def lure_axis(t):
    return None


W0 = Vector((0.26, 0.32, 0.25))     # 引きの絵の中心


def cam_target(t):
    acc = Vector((0, 0, 0))
    for i in range(9):
        x = t + (i - 4) * 0.08
        acc += snout(x) - heading(x) * 0.065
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
    return None
