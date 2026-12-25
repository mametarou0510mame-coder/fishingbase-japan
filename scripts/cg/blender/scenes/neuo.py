# 見える化「冬の堤防、メバルとガシラはどこにいる？」（cg-neuo-fuyu）の冒頭：夜の堤防の足もと。
# oto（岸壁のすそと捨て石）をもとに、夜の暗い水（NIGHT）、上から差す常夜灯の光の筋（LAMPS のスポットライト）、
# 光の境目の暗い側に浮くメバルの群れ（Fish Kit mebaru、CC0）、捨て石のすき間のカサゴ（EXTRA、Fish Kit kasago）。
# 主役のメバルは、光の中から境目へ流れてきた小さなエビ（prey）に、下から食い上げる（T_THUMB がその瞬間＝サムネイル）。
# 仕掛けはなし（LURE = "none"）。地形・光は模式図、魚の動きはイメージ。動きは時刻 t（秒）だけで決まる。opening.py から読む。砂の底は z=0（単位 m）。
# 確かめ：python3 scripts/cg/blender/check_scene.py neuo（魚の下端は石・壁から 0.2m 以上）
import math
from mathutils import Vector

FISH = "mebaru"
FISH_LEN = 0.22
LURE = "none"
ENV = "reef"        # parts.build_reef：堤防のすその壁と捨て石を高さの式 reef_h で作る
NIGHT = 0.6         # 夜（日光と空の明るさを落とす。opening.py）。test（2026-11-29）で暗すぎたので 0.85→0.75→0.6（オーナー：もう少し明るく）
# 常夜灯：真下へ向けたスポットライト（x, y, z, 強さW, 広がり度）。水の散乱で光の筋になる。強さは test で確かめて直す
LAMPS = [(-0.2, 1.2, 13.5, 200000.0, 16.0)]  # test で光の筋が見えなかったので 40000→120000→200000
SEC = 12.0          # 冒頭の章の見積もり（narrate.py --silent 約8.3秒）×1.3＋1秒＝約11.8秒より長く
TT = 9.6            # 食い上げる（口がエビに届く）時刻
T_THUMB = TT - 0.04
CAM_OFF = (0.30, -1.50, -0.15)
LENS = 32
CAM_KMAX = 2.4
T_BITE = TT
THUMB_SHIFT = -0.22
THUMB_K = 0.42      # サムネイル：主役の頭とエビのアップ

# 捨て石：(x, y, 半径, 高さ)。oto と同じ並びに、カサゴのすき間の両わきの石を足した
STONES = [(-0.80, -0.7, 0.32, 0.45), (-0.70, 0.45, 0.36, 0.50), (-0.95, 1.45, 0.34, 0.48), (-1.05, 2.5, 0.38, 0.55),
          (-1.20, -1.6, 0.32, 0.42), (-0.65, 3.4, 0.30, 0.40), (-1.30, 0.95, 0.32, 0.50), (-1.25, 3.3, 0.34, 0.5),
          (-0.60, 1.30, 0.28, 0.42), (0.22, 1.50, 0.28, 0.40)]
# うしろのメバルの群れ（x0, y0, z0, 長さ, 位相）。光の境目の暗い側（x > 1.4）、カメラ（-y 側）から 1.5〜3.5m 奥
SCHOOL = [(1.7, 1.3, 1.45, 0.20, 0.0), (2.2, 1.6, 1.85, 0.21, 1.3), (1.9, 2.2, 2.35, 0.19, 2.6), (2.7, 1.4, 1.35, 0.22, 3.4),
          (2.5, 2.6, 2.05, 0.20, 4.1), (3.1, 2.0, 2.6, 0.21, 5.0), (2.0, 3.0, 1.6, 0.20, 0.7), (3.0, 3.2, 2.3, 0.19, 1.9)]
A = Vector((1.75, 0.35, 1.55))    # 主役が待つ所（暗い側）
B = Vector((1.25, 0.30, 2.05))    # 食い上げてエビに届く所（境目）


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


H0 = Vector((-1.0, 0.05, 0.12)).normalized()   # 待つときの向き（光の方＝左を見る）
HL = (B - A).normalized()                      # 食い上げる向き（左上）


def snout(t):
    w = Vector((0.04 * math.sin(0.5 * t), 0.03 * math.sin(0.37 * t + 1.0), 0.035 * math.sin(0.61 * t)))
    p = A + w * (1.0 - sstep(TT - 1.6, TT - 0.6, t))
    p = p.lerp(B, sstep(TT - 1.4, TT, t))
    p = p + HL * (0.12 * sstep(TT, TT + 0.8, t)) - Vector((0, 0, 0.12)) * sstep(TT + 0.8, TT + 3.0, t)
    return p


def heading(t):
    h = H0.lerp(HL, sstep(TT - 1.7, TT - 0.9, t)).lerp(H0, sstep(TT + 0.4, TT + 2.0, t))
    h = h + Vector((0, 0.04 * math.sin(0.4 * t), 0.03 * math.sin(0.55 * t)))
    return h.normalized()


def swim(t):
    k = sstep(TT - 1.6, TT - 1.2, t) * (1.0 - sstep(TT + 0.2, TT + 1.2, t))
    return 1.3 * t + 2.2 * sstep(TT - 1.6, TT + 1.0, t), 0.05 + 0.08 * k


def prey(t):
    """小さなエビ：光の中から境目へ流れてきて、TT に主役の口へ。食べられた後は None"""
    if t > TT + 0.05:
        return None
    k = sstep(0.0, TT - 0.2, t)
    start = Vector((0.75, 0.25, 2.45))
    end = B - HL * 0.004            # 頭が口の中へ少し入る
    p = start.lerp(end, k) + Vector((0.02 * math.sin(1.3 * t), 0.015 * math.sin(0.9 * t), 0.02 * math.sin(1.1 * t))) * (1.0 - k)
    d = Vector((1.0, 0.1 * math.sin(0.8 * t), -0.25 + 0.2 * math.sin(1.2 * t))).lerp(-HL, sstep(TT - 1.0, TT - 0.1, t))
    return p, d


def lure_now(t):
    return snout(t)


def lure_axis(t):
    return None


W0 = Vector((0.45, 1.3, 1.35))     # 引きの絵の中心（壁のすそ・石・群れ・光が入る）


def cam_target(t):
    acc = Vector((0, 0, 0))
    for i in range(9):
        x = t + (i - 4) * 0.08
        acc += snout(x) - heading(x) * 0.08
    hero = acc / 9 + Vector((0.0, 0.0, 0.02))
    return W0.lerp(hero, sstep(TT - 4.5, TT - 0.8, t))


def sep(t):
    """カメラの引き（opening.py の place_cam が 1＋0.55×sep 倍に引く）。最初は引き、食い上げに向けて寄る"""
    return 2.4 * (1.0 - sstep(TT - 4.5, TT - 0.8, t))


def focus(t):
    return snout(t)


def school(i, t):
    x0, y0, z0, ln, ph = SCHOOL[i]
    p = Vector((x0 + 0.12 * math.sin(0.21 * t + ph), y0 + 0.08 * math.sin(0.33 * t + ph), z0 + 0.06 * math.sin(0.47 * t + ph)))
    d = Vector((-1.0, 0.12 * math.cos(0.33 * t + ph), 0.08 + 0.05 * math.cos(0.47 * t + ph))).normalized()
    return p, d, (1.1 * t + ph, 0.05), ln


def kasago(t):
    """捨て石のすき間のカサゴ：頭を手前に出して止まっている（えらと尾がわずかに動く）"""
    nose = Vector((-0.17 + 0.01 * math.sin(0.3 * t), 0.86, 0.31 + 0.01 * math.sin(0.5 * t)))
    d = Vector((0.25, -1.0, 0.04)).normalized()
    return nose, d, (0.35 * t, 0.02)


EXTRA = [("kasago", 0.24, kasago)]
