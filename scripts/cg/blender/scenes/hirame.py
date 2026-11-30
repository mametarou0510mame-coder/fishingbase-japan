# アカデミー R17「ヒラメの目は、生まれたときは両側にある？」（cg-hirame-me）の冒頭：砂の海底の少し上を、大人のヒラメ（模式図）が
# 体を上下に波打たせながら、ゆっくり左（-x）へ泳ぐ。目のある側（左側）を上に、お腹を手前（カメラ側 -y）に向けるので「左ヒラメ」の向き。
# Fish Kit にヒラメがないので、形は hirame_mesh.py（main.js の hmMake と同じ式）で作る（PROC_FISH）。仕掛けはなし（LURE = "none"）。
# 動きは時刻 t（秒）だけで決まる。opening.py から読む。海底は z=0（単位 m）。体の下端は海底から 0.2m 以上（check_scene.py で確かめる）
import math
from mathutils import Vector

FISH = "hirame"
PROC_FISH = "hirame"
FISH_LEN = 0.45
LURE = "none"
SEC = 13.5          # 冒頭の章（見積もり 8.5秒のセリフ → 本番の声で 12秒ほど）＋1秒
T_THUMB = 6.0
CAM_OFF = (-0.42, -0.78, 0.42)   # 前（-x）・手前（-y）・上から：目のある上の面と頭が見える
LENS = 32
CAM_KMAX = 1.0
T_BITE = 99.0
THUMB_SHIFT = -0.24
THUMB_K = 1.08
SCHOOL = []

X0, V = 0.55, 0.085   # はじめの位置と泳ぐ速さ（m/s、ゆっくり）
Z0 = 0.40             # 体の中心の高さ


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def center(t):
    return Vector((X0 - V * t, 0.05 * math.sin(0.25 * t), Z0 + 0.025 * math.sin(0.55 * t)))


def heading(t):
    v = center(t + 0.05) - center(t - 0.05)
    h = Vector((v.x, v.y, 0.4 * v.z))
    return h.normalized() if h.length > 1e-6 else Vector((-1, 0, 0))


def snout(t):
    return center(t) + heading(t) * (0.5 * FISH_LEN)


def school(i, t):
    return Vector((0, 0, 1)), Vector((1, 0, 0)), (0.0, 0.0), 0.1


def swim(t):
    # 平たい魚は体を上下に波打たせて泳ぐ（opening.py の曲げは厚みの向き＝上下）
    return 0.9 * t, 0.045


def lure_now(t):
    return center(t)


def lure_axis(t):
    return None


def cam_target(t):
    return center(t) + Vector((-0.04, 0.0, -0.05))


def sep(t):
    return 0.0


def focus(t):
    return snout(t)
