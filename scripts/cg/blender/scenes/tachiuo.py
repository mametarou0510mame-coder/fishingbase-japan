# 【3D】タチウオの狩り（cg-tachiuo-kari）の冒頭：昼の明るい砂の海底の少し上で、タチウオ（Fish Kit tachiuo、CC0）が頭を上にして
# 立ち泳ぎ（ホバーリング）をしている。主役の1匹はカメラの近く、うしろに8匹。ほとんどその場から動かず、ゆらゆらと体を傾ける
# （徳島県「太刀魚」2019：昼は海底直上数mで立ち泳ぎ。距離は画面に収まるよう縮めた模式図）。狩りは描かない（下から襲う絵にしない）。
# 仕掛けはなし（LURE = "none"）。動きは時刻 t（秒）だけで決まる。opening.py から読む。海底は z=0（単位 m）。
import math
from mathutils import Vector

FISH = "tachiuo"
FISH_LEN = 1.0      # 体長 1m（最大で約1.5mになる）
LURE = "none"
SEC = 14.5          # 冒頭の章（見積もり 約9.4秒）×1.3＋1秒より長く
T_THUMB = 6.0
CAM_OFF = (0.55, -2.5, -0.35)   # 少し下から見上げる
LENS = 32
CAM_KMAX = 1.0
T_BITE = 99.0
THUMB_SHIFT = -0.28
THUMB_K = 1.0

# うしろのタチウオ（x, y, 口先の高さ, 向き ±1, 位相, 長さ）
SCHOOL = [(-1.3, 1.6, 1.85, 1, 0.0, 0.95), (-0.5, 2.6, 2.15, -1, 1.7, 1.05), (0.7, 1.9, 1.75, 1, 3.1, 0.9),
          (1.6, 3.0, 2.3, -1, 4.4, 1.0), (-2.3, 3.4, 2.05, -1, 2.2, 1.0), (2.5, 2.2, 1.9, 1, 5.3, 0.95),
          (0.2, 4.2, 2.4, 1, 0.9, 1.05), (-1.8, 4.8, 2.2, 1, 3.8, 1.0)]


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def tilt(t, ph=0.0):
    """頭の上げ角（水平から）。約70°前後でゆっくりゆれる"""
    return 1.22 + 0.06 * math.sin(0.35 * t + ph)


def snout(t):
    """主役の口先：ほとんど動かない（立ち泳ぎ）"""
    return Vector((0.12 + 0.03 * math.sin(0.3 * t), 0.0 + 0.02 * math.sin(0.25 * t + 1.0), 1.62 + 0.05 * math.sin(0.45 * t)))


def heading(t):
    a = tilt(t)
    return Vector((math.cos(a), 0.06 * math.sin(0.3 * t), math.sin(a))).normalized()


def swim(t):
    return 0.8 * t, 0.03


def lure_now(t):
    return snout(t)


def lure_axis(t):
    return None


def cam_target(t):
    # 主役の体の中ほどを見る。少しずつ横へ回り込む
    k = sstep(0.0, SEC, t)
    return snout(t) - heading(t) * 0.5 + Vector((-0.25 + 0.35 * k, 0.0, 0.05))


def sep(t):
    return 0.0


def focus(t):
    return snout(t) - heading(t) * 0.4


def school(i, t):
    x, y, z, s, ph, ln = SCHOOL[i]
    a = tilt(t, ph) - 0.05 * (i % 3)
    p = Vector((x + 0.04 * math.sin(0.3 * t + ph), y + 0.03 * math.sin(0.25 * t + ph), z + 0.06 * math.sin(0.4 * t + ph)))
    d = Vector((s * math.cos(a), 0.08 * math.sin(0.3 * t + ph), math.sin(a))).normalized()
    return p, d, (0.8 * t + ph, 0.03), ln
