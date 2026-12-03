# 釣れないのだ。#2「アタリがあるのに掛からない」（cg-nayami-kakaranai）の冒頭とサムネイル（2026-12-03 特別制作）。
# 堤防の足元の砂の上。胴付き仕掛け（下にナス型オモリ、上に針2本）に、アサリのむき身を「だらんと垂らして」付けている（ずんだもんの付け方）。
# カワハギ（fishkit2 kawahagi、CC0）がその場で止まり、垂れたアサリの先をついばむ（イメージ）。ついばむたびにアサリが短くなり、
# 最後は仕掛けが上がって、針だけが残る。サムネイルは、カワハギがアサリをくわえて針先のすぐ前で止まっている瞬間（T_THUMB）。
# 針は lures.build_sabiki_hook（耳が原点、-y が軸、+x がふところ。main.js の針と同じ向き）。アサリは opening.py の bait(t)（球を並べる）。
# 動きは時刻 t（秒）だけで決まる。砂の底は z=0（単位 m）。魚の下端は砂から 0.2m 以上（check_scene.py kawahagi）。
import math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import lures   # 形の式（numpy だけ。bpy なしで読める）

FISH = "kawahagi"
FISH_DIR = "fishkit2"   # opening.py：vendor/fishkit2/fish/kawahagi.glb
FISH_LEN = 0.22
LURE = "sabiki"
SABIKI_REAL = True
ENV = "sand"
SEC = 10.8             # 冒頭の章（kh_open の min 9.5秒）より長く
CAM_OFF = (0.10, -1.0, 0.10)
LENS = 50
CAM_KMAX = 1.4
N_HOOK = 2
SINK_TOP = 0.046                       # parts.Sabiki のオモリ（上の端が原点、下へ 4.6cm）
HPOS = [0.30, 0.55]                    # オモリの上の端から、針の枝の結び目まで [m]
BR = 0.07                              # 枝（ハリス）の長さ
HERO_J = 0
T_BITE = 99.0                          # 針には掛からない（エサだけ取られる）
PK = [1.0, 1.85, 2.7, 3.55, 4.4, 5.25] # ついばむ時刻
BITE = 0.17                            # 1回でかじり取る割合
T_LIFT = (7.0, 9.6)                    # 仕掛けが上がる（針だけ）
T_THUMB = 2.72                         # アサリをくわえて止まった瞬間（3回目のついばみ。まだ半分ほど残る）
THUMB_K = 0.42
THUMB_SHIFT = -0.2
HOOK_TIP = lures.hook_geo(**lures.SB_HOOK)[2]
SNOUT_FRAC = 0.5008                    # kawahagi.glb の x の最大 0.10980 ÷ 長さ 0.21927
DARA_LEN = 0.034                       # 垂れたアサリの長さ（main.js と同じ）
N_DARA = 12
SCHOOL = [(-0.9, 0.55, 0.42, 0.20, 1.3)]   # 奥を泳ぐもう1匹


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lift(t):
    return 0.5 * sstep(T_LIFT[0], T_LIFT[1], t)


def sink_top(t):
    return Vector((0.0, 0.0, SINK_TOP + lift(t)))


def knot(j, t):
    return sink_top(t) + Vector((0.0, 0.0, HPOS[j]))


def branch_dir(j, t):
    return Vector((0.55 + 0.08 * math.sin(1.3 * t + 1.7 * j), 0.0, -0.70 + 0.06 * math.sin(1.7 * t + 2.3 * j))).normalized()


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


def left(t):
    n = sum(1 for p in PK if t >= p + 0.04)
    k = sum(sstep(p + 0.0, p + 0.12, t) for p in PK)   # かじる瞬間に少しずつ減る
    return max(0.0, 1.0 - BITE * k)


def _dara(j, t, lf):
    """垂れたアサリの球の列：[(中心, 半径)]。水管（針の耳の近く）から下へ垂れる。かじられると下から短くなる"""
    E, x, y, z = hook_frame(j, t)
    S = E + x * 0.0006 + y * (-0.0034)
    out = []
    L = max(lf, 0.0)
    if L <= 0.02:
        return out
    for i in range(N_DARA):
        f = i / (N_DARA - 1) * L
        p = S + Vector((0.0012 * math.sin(f * 5) + 0.0015 * f * math.sin(2.3 * t + 3 * f), 0.0, -f * DARA_LEN))
        r = 0.0026 if i == 0 else 0.0036 * (1 - 0.2 * f)
        out.append((p, r))
    return out


def tail(t):
    pts = _dara(HERO_J, t, left(t))
    return pts[-1][0] if pts else hook_frame(HERO_J, t)[0]


# opening.py の bait(t)：[(x, y, z, 半径x, 半径y, 半径z, 種類)]。種類 "mantle"・"foot"・"wata"・"siph"。数は N_BAIT で決まり（足りない分は大きさ 0）
N_BAIT = 2 * (N_DARA + 2)


def bait(t):
    out = []
    for j, lf in ((HERO_J, left(t)), (1, 1.0)):
        pts = _dara(j, t, lf)
        for i, (p, r) in enumerate(pts):
            kind = "siph" if i == 0 else ("wata" if i >= N_DARA - 2 and lf > 0.8 else "mantle")
            out.append((p.x, p.y, p.z, r, r * 0.85, r * 1.35, kind))
        if lf > 0.55 and pts:
            p = pts[len(pts) // 2][0]
            out.append((p.x + 0.0016, p.y - 0.001, p.z, 0.0042, 0.0036, 0.0068, "foot"))
    while len(out) < N_BAIT:
        out.append((0.0, 0.0, -1.0, 0.0, 0.0, 0.0, "mantle"))
    return out[:N_BAIT]


def reach(t):
    r = 0.0
    for p in PK:
        d = t - p
        if -0.3 < d < 0.5:
            r = max(r, (sstep(-0.3, 0.0, d)) if d < 0 else (1.0 if d < 0.12 else 1 - sstep(0.12, 0.5, d)))
    return r


HOME = Vector((0.055, -0.004, 0.006))   # エサの先から見た、ふだんいる所（口の位置）


def heading(t):
    return Vector((-1.0, 0.04 * math.sin(0.7 * t), -0.16 + 0.03 * math.sin(0.9 * t))).normalized()


def snout(t):
    if t < 0.6:   # はじめは少し右から寄ってくる
        far = tail(0.0) + HOME + Vector((0.25, 0.05, 0.03))
        return far.lerp(tail(t) + HOME, sstep(0.0, 0.6, t))
    if t < T_LIFT[0]:
        return tail(t) + HOME * (1 - reach(t))
    # 仕掛けが上がるあいだは、その場に残る（少し下がる）
    return tail(T_LIFT[0]) + HOME + Vector((0.03 * sstep(T_LIFT[0], T_LIFT[1], t), 0.0, 0.0))


def swim(t):
    return 3.2 * t, 0.025 + 0.01 * sum(reach(t) for _ in [0])


def lure_now(t):
    return free_end(HERO_J, t)


def lure_axis(t):
    return None


def cam_target(t):
    acc = Vector((0.0, 0.0, 0.0))
    for i in range(9):
        x = t + (i - 4) * 0.08
        c = hook_frame(HERO_J, x)[0].lerp(snout(x) - heading(x) * 0.08, 0.5)
        if x > T_LIFT[0]:
            c = c.lerp(hook_frame(HERO_J, x)[0] + Vector((0.0, 0.0, -0.02)), sstep(T_LIFT[0], T_LIFT[1] - 0.6, x))
        acc += c
    return acc / 9 + Vector((0.0, 0.0, -0.01))


def sep(t):
    return 0.0


def focus(t):
    return snout(t)


def school(i, t):
    x0, y0, z0, ln, ph = SCHOOL[i]
    p = Vector((x0 + 0.04 * t, y0 + 0.03 * math.sin(0.4 * t + ph), z0 + 0.02 * math.sin(0.8 * t + ph)))
    return p, Vector((1.0, 0.03 * math.cos(0.4 * t), 0.0)).normalized(), (2.4 * t + ph, 0.04), ln


if __name__ == "__main__":
    for t in (0.0, 1.0, T_THUMB, 5.3, 6.5, 9.0):
        print(f"t={t:.2f} left={left(t):.2f} snout z={snout(t).z:.3f} tail z={tail(t).z:.3f} reach={reach(t):.2f}")
