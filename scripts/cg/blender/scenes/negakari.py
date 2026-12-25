# 釣れないのだ。#4「根掛かりばかりする」（cg-nayami-negakari）の冒頭とサムネイル（2026-12-07）。scenes/kawahagi.py（胴付き仕掛け）と neuo.py（捨て石）をもとにした。
# 堤防の少し先の捨て石の山（丸い石の並び。地形は模式図）。胴付き仕掛け（下にナス型オモリ、上に針2本・身エサ）が、
# 石の上をずるずる手前へ引かれ（0〜4.4秒）、石と石のすき間に落ちて挟まる（コツッ 4.7秒）。合わせても動かない（5.3・6.3秒）。
# カメラが寄ると、そのすぐ横、石の影からガシラ（カサゴ。Fish Kit kasago、CC0）がのぞいている（イメージ）。サムネイルは「挟まったオモリと、すぐ隣のガシラ」。
# 動きは時刻 t（秒）だけで決まる。砂の底は z=0（単位 m）。カメラは -y 側から +y を見る。手前（岸壁）は -x。
# 確かめ：python3 scripts/cg/blender/check_scene.py negakari（魚の下端は石・砂から 0.2m 以上）
import math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import lures   # 形の式（numpy だけ。bpy なしで読める）

FISH = "kasago"
FISH_LEN = 0.24
LURE = "sabiki"         # parts.Sabiki のナス型オモリと枝・針（胴付き仕掛けとして使う。kawahagi.py と同じ）
SABIKI_REAL = True
ENV = "reef"            # parts.build_reef：捨て石を高さの式 reef_h で作る
NO_KELP = True
REEF_STEP = 0.035       # 丸い石の形がなめらかに出るよう細かく（ふだん 0.07）
REEF_ROUGH = 0.2        # ごつごつは小さく（オモリが石に埋まったり浮いたりしないように。ずれは 2cm ほど）
SEC = 10.8              # 冒頭の章（ng_open の min 9.5秒。セリフの見積もり 3.0秒）より長く
CAM_OFF = (0.12, -0.85, 0.34)   # 手前の少し上から見下ろす（すき間の中が見えるように）
LENS = 40
CAM_KMAX = 2.0
N_HOOK = 2
SINK_SCALE = 1.6        # オモリは大きく表示（main.js と同じく。opening.py の SINK_SCALE）
SINK_LEN = 0.046 * SINK_SCALE   # parts.Sabiki のオモリ（上の端が原点、下へ 4.6cm、最大の半径 1.15cm）
SINK_R = 0.0115 * SINK_SCALE
REEF_BRIGHT = 2.6       # 石を明るく（main.js の石の色に近づける。暗い画面にしない）
FSTOP = 5.0             # ぼけを弱く（オモリとガシラの両方にピントが合うように）
PROF = 0.75             # 石の断面の形 h×(1−d²)^PROF（縁がなめらかに砂へ）
HPOS = [0.36, 0.62]     # オモリの上の端から、道糸（幹糸）に沿って針の枝の結び目まで [m]
BR = 0.07
HERO_J = 0
T_BITE = 99.0           # 魚は掛からない（冒頭は根掛かりの場面）
LINE_DIR = (-0.55, 0.0, 1.0)   # 道糸：手前（岸壁）の上へ
LD = Vector(LINE_DIR).normalized()
T_DRAG = (1.0, 4.4)     # ずるずる引く
T_FALL = (4.4, 4.7)     # すき間へ落ちる（4.7秒 コツッ）
T_AWASE = (5.3, 6.3)    # 合わせる（少し動いて、また止まる）
T_PEEK = (7.4, 9.0)     # ガシラが少し顔を出す
T_THUMB = 9.8
THUMB_K = 0.78
THUMB_SHIFT = -0.3
SCHOOL = []

# 石：(x, y, 半径, 高さ)。y=0 の並びが糸の下（main.js の NG_ROW と同じ考え方）。A（x=0）と B（x=0.74）のすき間に挟まる
ROW = [(-0.74, 0.0, 0.38, 0.31), (0.0, 0.0, 0.37, 0.33), (0.74, 0.0, 0.39, 0.32), (1.50, 0.0, 0.38, 0.33), (2.24, 0.0, 0.36, 0.30)]
STONES = ROW + [
    (-0.40, 0.72, 0.34, 0.30), (0.38, 0.78, 0.36, 0.31), (1.12, 0.74, 0.35, 0.30), (1.86, 0.70, 0.33, 0.29), (-1.1, 0.7, 0.33, 0.28),
    (-0.25, 1.45, 0.36, 0.32), (0.55, 1.5, 0.34, 0.30), (1.4, 1.45, 0.37, 0.31), (2.2, 1.4, 0.34, 0.29), (-1.0, 1.4, 0.35, 0.30),
    (-0.36, -0.86, 0.22, 0.20),   # ガシラの影を作る手前の石（ガシラのうしろ）
    (1.30, -0.80, 0.20, 0.17), (2.0, -0.7, 0.22, 0.19), (-1.3, -0.6, 0.24, 0.2),
]


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def reef_h(x, y):
    """砂の底からの高さ。丸い石（つぶれた球）を並べた捨て石の山"""
    st = 0.0
    for sx, sy, r, h in STONES:
        d2 = ((x - sx) ** 2 + (y - sy) ** 2) / (r * r)
        if d2 < 1.0:
            st = max(st, h * (1.0 - d2) ** PROF)
    return st


def _edge(stone, z, side):
    """石の y=0 の断面で、高さ z の所の縁の x（side=+1 右の縁、-1 左の縁）"""
    sx, _sy, r, h = stone
    q = max(0.0, 1.0 - max(z / h, 0.0) ** (1.0 / PROF))
    return sx + side * r * math.sqrt(q)


def _gap_w(z):
    return _edge(ROW[2], z, -1) - _edge(ROW[1], z, +1)


def _wedge():
    """すき間の幅がオモリの太さ（2.3cm）になる高さ。そこにオモリの太い所が挟まる"""
    lo, hi = 0.0, min(ROW[1][3], ROW[2][3]) - 0.001
    for _ in range(60):
        m = (lo + hi) / 2
        if _gap_w(m) < 2 * SINK_R:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


ZW = _wedge()
XW = (_edge(ROW[1], ZW, +1) + _edge(ROW[2], ZW, -1)) / 2
X0 = 1.02                      # 引きはじめ（B の石の上、沖側）
X_EDGE = _edge(ROW[2], ZW + 0.10, -1) + 0.012   # 落ちる手前（B の左の肩）


def bottom(t):
    """オモリの下の端の位置"""
    if t < T_FALL[0]:
        k = sstep(T_DRAG[0], T_DRAG[1], t) if t > T_DRAG[0] else 0.0
        k = 0.85 * k + 0.15 * min(max((t - T_DRAG[0]) / (T_DRAG[1] - T_DRAG[0]), 0.0), 1.0)
        x = X0 + (X_EDGE - X0) * k
        z = reef_h(x, 0.0) + 0.004
        # ずるずる：石の表面の小さな段でコトコト揺れる
        z += 0.004 * abs(math.sin(9.0 * t)) * (1.0 if T_DRAG[0] < t < T_DRAG[1] else 0.0)
        return Vector((x, 0.0, z))
    zt = ZW - 0.35 * SINK_LEN  # 太い所（下から 35%）がすき間の幅に合う高さ
    a = bottom(T_FALL[0] - 1e-4)
    k = sstep(T_FALL[0], T_FALL[1], t)
    p = a.lerp(Vector((XW, 0.0, zt)), k)
    p.z -= 0.006 * math.sin(math.pi * k)
    # 合わせ：糸が引かれて、ほんの少し持ち上がって、また落ちる
    for ta in T_AWASE:
        u = t - ta
        if 0 < u < 0.5:
            p = p + (LD * 0.006 + Vector((0, 0, 0.002))) * math.sin(math.pi * u / 0.5)
    return p


def sink_top(t):
    return bottom(t) + Vector((0.0, 0.0, SINK_LEN))


def knot(j, t):
    return sink_top(t) + LD * HPOS[j]


def branch_dir(j, t):
    return Vector((0.45 + 0.08 * math.sin(1.3 * t + 1.7 * j), 0.0, -0.80 + 0.06 * math.sin(1.7 * t + 2.3 * j))).normalized()


def free_end(j, t):
    return knot(j, t) + branch_dir(j, t) * BR


def _frame(d, side_hint):
    y = -d
    x = side_hint - y * side_hint.dot(y)
    x = x.normalized() if x.length > 1e-4 else Vector((0.0, -1.0, 0.0))
    return x, y, x.cross(y)


def hook_frame(j, t):
    """opening.py へ：j 番目の針の（耳の位置, x 軸, y 軸, z 軸）。ふところ（+x）はカメラの側（-y）"""
    x, y, z = _frame(branch_dir(j, t), Vector((0.0, -1.0, 0.0)))
    return free_end(j, t), x, y, z


def rig(t):
    return sink_top(t), [(knot(j, t), free_end(j, t)) for j in range(N_HOOK)]


# opening.py の bait(t)：身エサ（切り身）。針の軸に沿った身（kirimi）と、カメラ側の皮（kawa）
N_BAIT = 2 * N_HOOK


def bait(t):
    out = []
    for j in range(N_HOOK):
        E, x, y, z = hook_frame(j, t)
        c = E + y * 0.012 + x * 0.001
        out.append((c.x, c.y, c.z, 0.0042, 0.0019, 0.0125, "kirimi"))
        out.append((c.x, c.y - 0.0016, c.z, 0.0040, 0.0006, 0.0118, "kawa"))
    return out


# ガシラ：手前の石（-0.36, -0.86）の影、A の石の手前。すき間（XW, 0）の方を向いている
K_IN = Vector((0.10, -0.42, 0.285))
K_OUT = Vector((0.20, -0.38, 0.29))


def heading(t):
    tg = Vector((XW + 0.15, -0.28, 0.24))   # すき間の方へ横を向く（カメラに横顔）
    d = (tg - snout(t))
    d.z = 0.0
    d = d.normalized() + Vector((0.0, 0.0, 0.05 + 0.02 * math.sin(0.5 * t)))
    return (d + Vector((0.05 * math.sin(0.31 * t), 0.04 * math.sin(0.43 * t), 0.0))).normalized()


def snout(t):
    w = Vector((0.006 * math.sin(0.5 * t), 0.005 * math.sin(0.37 * t + 1.0), 0.004 * math.sin(0.61 * t)))
    return K_IN.lerp(K_OUT, sstep(T_PEEK[0], T_PEEK[1], t)) + w


def swim(t):
    return 0.45 * t + 1.2 * sstep(T_PEEK[0], T_PEEK[1], t), 0.018


def lure_now(t):
    return bottom(t)


def lure_axis(t):
    return None


def cam_target(t):
    """はじめはオモリを追う。止まってから、オモリとガシラのあいだへ"""
    acc = Vector((0.0, 0.0, 0.0))
    for i in range(9):
        x = t + (i - 4) * 0.08
        s = bottom(x) + Vector((0.0, 0.0, 0.05))
        both = s.lerp(snout(x) + Vector((-0.06, 0.0, -0.02)), 0.5)
        acc += s.lerp(both, sstep(6.6, 8.6, x))
    return acc / 9


def sep(t):
    """引きの量（opening.py が 1＋0.55×sep 倍に引く）。引く → 落ちる所で寄る → ガシラが入るように少し引く"""
    return 1.6 * (1.0 - sstep(3.2, 4.8, t)) + 0.55 * sstep(6.6, 8.6, t)


def focus(t):
    return bottom(t).lerp(snout(t), sstep(6.6, 8.6, t))


if __name__ == "__main__":
    print(f"wedge z={ZW:.3f} x={XW:.3f} gap0={_gap_w(0.0):.3f} edge={X_EDGE:.3f}")
    for t in (0.0, 1.0, 2.5, 4.3, 4.5, 4.7, 5.5, 8.0, T_THUMB):
        b = bottom(t)
        print(f"t={t:.2f} bottom=({b.x:.3f},{b.z:.3f}) floor={reef_h(b.x, 0.0):.3f} snout={tuple(round(v, 3) for v in snout(t))}")
