# アカデミー R18「釣れたヒラメは放流魚？」（cg-houryu）の冒頭：砂の海底から少し上を、大人のヒラメ（模式図）がゆっくり右（+x）へ泳ぎ、
# カメラは魚の下（砂の近く）から見上げる。白い裏側に、人が育てた魚に出ることがある「黒いしみ」（模式図、HIRAME_STAIN）が見える。
# 形は hirame_mesh.py（main.js の hmMake と同じ式）。仕掛けはなし。動きは時刻 t（秒）だけで決まる。海底は z=0（m）。
# 体の下端は海底から 0.2m 以上（check_scene.py で確かめる）
import math
from mathutils import Vector

FISH = "hirame"
PROC_FISH = "hirame"
HIRAME_STAIN = 1.0
FISH_LEN = 0.5
LURE = "none"
SEC = 17.5          # 冒頭の章（見積もり 12.5秒 → 本番の声で 15秒ほど）＋余り
T_THUMB = 8.0
CAM_OFF = (0.30, -0.50, -0.42)   # 前（+x）・手前（-y）・下から見上げる：白い裏側と黒いしみが見える（test 1回目の構図。横寄りにすると裏が見えにくかった）
LENS = 30
CAM_KMAX = 1.0
T_BITE = 99.0
THUMB_SHIFT = -0.2
THUMB_K = 1.05
SCHOOL = []

X0, V = -0.7, -0.075    # はじめの位置と泳ぐ速さ（m/s、ゆっくり）
Z0 = 0.95               # 体の中心の高さ（カメラが下に入れるように高め）


def center(t):
    return Vector((X0 - V * t, 0.04 * math.sin(0.22 * t), Z0 + 0.03 * math.sin(0.5 * t)))


def heading(t):
    v = center(t + 0.05) - center(t - 0.05)
    h = Vector((v.x, v.y, 0.4 * v.z))
    return h.normalized() if h.length > 1e-6 else Vector((1, 0, 0))


def snout(t):
    return center(t) + heading(t) * (0.5 * FISH_LEN)


def school(i, t):
    return Vector((0, 0, 1)), Vector((1, 0, 0)), (0.0, 0.0), 0.1


def swim(t):
    return 0.85 * t, 0.045


def lure_now(t):
    return center(t)


def lure_axis(t):
    return None


def cam_target(t):
    return center(t) + Vector((0.03, 0.0, 0.0))


def sep(t):
    return 0.0


def focus(t):
    return center(t)
