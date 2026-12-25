# アカデミー R19「魚の年齢は『耳の石』でわかる？」（cg-jiseki）の冒頭：昼の根（大きな岩）のあいだのクエ。
# neuo をもとに、夜・常夜灯・群れ・エサをなくし、主役を fishkit2 の kue（CC0）にした。
# クエは奥の岩のそばに浮いていて、ゆっくり向きを変えながら手前（カメラの左）へ出てくる。T_THUMB は顔がこちらを向く瞬間（サムネイル「このクエ 何歳？」）。
# 地形は模式図、魚の動きはイメージ。動きは時刻 t（秒）だけで決まる。opening.py から読む。砂の底は z=0（単位 m）。
# 確かめ：python3 scripts/cg/blender/check_scene.py jiseki（魚の下端は岩から 0.2m 以上）
import math
from mathutils import Vector

FISH = "kue"
FISH_DIR = "fishkit2"
FISH_LEN = 0.9
LURE = "none"
ENV = "reef"
SEC = 16.0          # 冒頭の章（silent 13.0 秒、セリフ 11.0 秒）。本番の声で約15秒 → 16×1.12 で足りる
TT = 12.6           # 顔がいちばんこちらを向く時刻
T_THUMB = TT
CAM_OFF = (0.6, -1.85, 0.05)   # test 1（2026-12-06）でクエが小さく遠かったので寄せた
LENS = 35
CAM_KMAX = 2.0
T_BITE = TT
THUMB_SHIFT = -0.28   # test 2：題の「エ」がクエの口にかかったので右へ
THUMB_K = 0.45      # サムネイル：頭のアップ（test 1 の 0.62 では小さかった）

# 岩：(x, y, 半径, 高さ)
STONES = [(1.9, 2.3, 0.9, 0.8), (0.2, 2.6, 1.0, 0.9), (2.9, 0.7, 0.7, 0.6), (-1.3, 1.7, 0.8, 0.7),
          (-0.5, 3.6, 1.2, 1.0), (3.3, 2.7, 1.0, 0.9), (-2.3, 0.5, 0.6, 0.5), (1.0, 4.2, 1.1, 1.1)]
SCHOOL = []
A = Vector((1.55, 1.35, 1.0))    # 最初にいる所（奥の岩のそば）
B = Vector((0.35, 0.25, 0.9))    # 手前に出てくる所


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def reef_h(x, y):
    st = 0.0
    for sx, sy, r, h in STONES:
        d2 = ((x - sx) ** 2 + (y - sy) ** 2) / (r * r)
        if d2 < 1.0:
            st = max(st, h * math.sqrt(1.0 - d2))
    rough = 0.04 * math.sin(4.1 * x + 1.7 * y) * math.sin(3.3 * y - 0.9 * x)
    return max(0.0, st + rough * min(st / 0.2, 1.0))


def kelp_keep_out(x, y):
    """海藻は奥の岩の上だけ（魚の通り道にはおかない）"""
    return y < 3.2 or (x - 0.9) ** 2 + (y - 1.0) ** 2 < 2.0   # test 1 で手前の海藻がクエにかぶったので奥だけに


H0 = Vector((-1.0, -0.15, 0.0)).normalized()   # 最初の向き（左）
H1 = Vector((-0.35, -1.0, 0.06)).normalized()  # こちら（カメラ）を向く


def move(t):
    return sstep(2.0, TT, t)


def snout(t):
    w = Vector((0.04 * math.sin(0.4 * t), 0.03 * math.sin(0.31 * t + 1.0), 0.03 * math.sin(0.53 * t)))
    return A.lerp(B, move(t)) + w


def heading(t):
    h = H0.lerp(H1, sstep(6.0, TT, t)) + Vector((0.03 * math.sin(0.4 * t), 0.0, 0.02 * math.sin(0.5 * t)))
    return h.normalized()


def swim(t):
    return 0.9 * t + 1.2 * move(t), 0.04 + 0.05 * (sstep(2.0, 4.0, t) - sstep(TT - 1.0, TT + 1.0, t))


def lure_now(t):
    return snout(t)


def lure_axis(t):
    return None


W0 = Vector((1.2, 1.6, 0.9))     # 引きの絵の中心（岩とクエ）


def cam_target(t):
    acc = Vector((0, 0, 0))
    for i in range(9):
        x = t + (i - 4) * 0.08
        acc += snout(x) - heading(x) * 0.3
    hero = acc / 9
    return W0.lerp(hero, sstep(1.0, TT - 2.0, t))


def sep(t):
    return 1.6 * (1.0 - sstep(1.0, TT - 1.5, t))


def focus(t):
    return snout(t)


def light(t, thumb=False):
    """opening.place_all へ：（太陽の強さの倍率, 空の明るさの倍率, 太陽の色）。test 1 で暗く見えたので少し明るく"""
    return 1.35, 1.3, (1.0, 0.98, 0.94)


def school(i, t):
    return None
