# 釣れないのだ。#1「隣だけ釣れる」（cg-nayami-tonari）の冒頭とサムネイル。scenes/komase.py をもとにした（2026-12-01 特別制作）。
# 堤防の足元、底から2m前後に帯になったマアジ（Fish Kit aji、CC0）の群れ。並んだ2本のサビキ（上カゴ：カゴの下にサビキ）。
# おじさんの仕掛け（主役）は帯のまん中で、カゴを小さくゆすってコマセを少しずつ出す。ずんだもんの仕掛け（rig2）は帯の1m上・右奥で、空振り。
# 主役のアジが終わり近くに、おじさんのハリを食う（イメージ）。口の角が針の刺さる所に来るように口先の位置を式で決める（komase.py と同じ）。
# 2本目の仕掛けは opening.py の rig2・hook_frame2・cage2・trunk2（2026-12-01 に足した）で描く。
# 動きは時刻 t（秒）だけで決まる。砂の底は z=0（単位 m）。魚の下端は砂から 0.2m 以上（check_scene.py tonari）。
import math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import lures   # 形の式（numpy だけ。bpy なしで読める）

FISH = "aji"
FISH_LEN = 0.25
LURE = "sabiki"        # opening.py が parts.Sabiki（枝の糸）を使う
SABIKI_REAL = True     # 針は lures.build_sabiki_hook、カゴは lures.build_cage（opening.py の 2026-11-29 cg-komase の所）
CAGE = "pura"
HIDE_SINK = True       # parts.Sabiki のナス型オモリは出さない（カゴの下に垂れる仕掛け）
ENV = "sand"
SEC = 10.8             # 冒頭の章（nt_open の min 9.5秒。本番の声のセリフは 5.99秒）より長く
CAM_OFF = (0.30, -1.25, 0.12)
LENS = 40
CAM_KMAX = 3.2
N_HOOK = 5
SAB_POS = [0.6, 1.05, 1.5, 1.95, 2.4]   # main.js の SB_POS（オモリ側からの長さ）。カゴからの長さは 3.0 - これ
BR = 0.14
HERO_J = 2                              # 主役が食うハリ（まん中）
CUR = 0.035                             # 潮（ゆるいとき）[m/s]
SINK = (0.07, 0.03)                     # 粒の沈む速さ [m/s]（目安）
SPREAD = 0.22                           # 広がり [m/√s]
Z_TANA = 2.95                           # おじさんのカゴの中心の高さ（砂から）。主役のハリが帯のまん中（約2.1m）に来る
SBL = 0.5                               # サビキの長さの倍率（堤防用の短いサビキの例。main.js の NT_SBL と同じ）
OFF2 = (0.95, 0.55, 1.0)                # ずんだもんの仕掛け：右へ 0.95m・奥へ 0.55m・1m 上
T_SHAKE = (0.6, 2.4, 4.2, 6.0)          # 小さくゆする時刻（コマセを少しずつ出す）
T_DASH, T_BITE = 7.0, 7.6
T_THUMB = T_BITE + 0.45
THUMB_K = 0.55
THUMB_SHIFT = -0.2
LD = Vector((0.25, 0.0, -1.0)).normalized()   # 幹糸（カゴから下へ、潮下へ少し傾く）
HOOK_TIP = lures.hook_geo(**lures.SB_HOOK)[2]
HOOK_BITE = lures.hook_geo(**lures.SB_HOOK)[3]
CORNER = (0.024, -0.044, 0.08)            # main.js FK_CORNER.aji：口の角の [横, 上下, 口先からの奥行き]（体長の割合）
SNOUT_FRAC = 0.4995                       # Fish Kit aji の口先（中心からの体長の割合。glb の x の最大 0.12508 ÷ 長さ 0.25039）

# うしろの群れ：(x, y, z, 体長, 位相)。煙幕のまわり（カゴの下・潮下）
SCHOOL = [(0.55, 0.55, 2.2, 0.24, 0.3), (0.95, 0.85, 2.35, 0.25, 1.1), (0.25, 1.1, 1.95, 0.23, 2.0), (1.2, 0.4, 1.85, 0.24, 2.9),
          (0.75, 1.4, 2.4, 0.22, 3.7), (1.5, 1.1, 2.05, 0.25, 4.4), (-0.2, 0.7, 2.3, 0.23, 5.2), (1.75, 0.7, 2.25, 0.24, 0.8),
          (0.45, 1.8, 1.75, 0.23, 1.6), (1.35, 1.7, 2.45, 0.22, 2.4), (-0.6, 1.2, 2.0, 0.24, 3.3), (-0.35, 0.3, 1.8, 0.23, 4.9)]


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def cage_z(t):
    """カゴの中心の高さ。タナで止めて、ときどき小さく（約8cm）ゆする"""
    z = Z_TANA
    for ts in T_SHAKE:
        u = t - ts
        if 0 <= u < 1.2:
            z += 0.08 * math.sin(2 * math.pi * u / 0.6)
    return z


def cage(t):
    """（カゴの中心, 上の向き）。少し揺れる"""
    return Vector((0.02 * math.sin(0.7 * t), 0.0, cage_z(t))), Vector((0.03 * math.sin(1.1 * t), 0.0, 1.0)).normalized()


def cage_bottom(t):
    c, up = cage(t)
    return c - up * 0.06


def knot(j, t):
    return cage_bottom(t) + LD * ((3.0 - SAB_POS[j]) * SBL)


def free_dir(j, t):
    return Vector((0.85, 0.10 * math.sin(1.3 * t + 1.7 * j), -0.30 + 0.14 * math.sin(1.7 * t + 2.3 * j))).normalized()


def pull_dir(t):
    """掛かった後、魚に引かれる枝の向き（幹糸から離れて、潮下・下へ）。首を振る"""
    u = t - T_BITE
    return Vector((0.62 + 0.12 * math.sin(2 * math.pi * 2.1 * u), 0.10 * math.sin(2 * math.pi * 1.6 * u), -0.78)).normalized()


def hooked_k(t):
    return sstep(T_BITE, T_BITE + 0.3, t)


def branch_dir(j, t):
    if j != HERO_J or t < T_BITE:
        return free_dir(j, t)
    return free_dir(j, t).lerp(pull_dir(t), hooked_k(t)).normalized()


def free_end(j, t):
    return knot(j, t) + branch_dir(j, t) * BR


def _frame(d, side_hint):
    """針の向き：耳が原点、-y が軸（枝の先の向き d）、+x がふところ（side_hint の側）。戻り値 (x, y, z) の3つの軸（ワールド）"""
    y = -d
    x = side_hint - y * side_hint.dot(y)
    x = x.normalized() if x.length > 1e-4 else Vector((0.0, -1.0, 0.0))
    return x, y, x.cross(y)


def hook_frame(j, t):
    """opening.py へ：j 番目の針の（耳の位置, x 軸, y 軸, z 軸）"""
    d = branch_dir(j, t)
    hint = Vector((0.0, -1.0, 0.0)) if (j != HERO_J or t < T_BITE) else _fish_axes(heading(t))[1]
    x, y, z = _frame(d, hint)
    return free_end(j, t), x, y, z


def hook_bite(j, t):
    E, x, y, z = hook_frame(j, t)
    return E + x * HOOK_BITE[0] + y * HOOK_BITE[1] + z * HOOK_BITE[2]


def _fish_axes(d):
    """opening.put の向き（to_track_quat("X", "Z")）と同じ：X＝頭の向き、Z＝上に近い向き、Y＝Z×X（カメラ側＝-y になる）"""
    up = Vector((0.0, 0.0, 1.0))
    Z = up - d * up.dot(d)
    Z = Z.normalized() if Z.length > 1e-4 else Vector((1.0, 0.0, 0.0))
    Y = Z.cross(d)
    return d, Y, Z


def mouth_corner_to_nose(bite, d):
    """口の角（カメラ側のほお）を bite に合わせたときの口先の位置"""
    X, Y, Z = _fish_axes(d)
    s = 1.0 if Y.y <= 0 else -1.0     # カメラ（-y）側のほお
    L = FISH_LEN
    off = X * ((0.47 - CORNER[2]) * L - SNOUT_FRAC * L) + Y * (s * CORNER[0] * L) + Z * (CORNER[1] * L)
    return bite - off


def heading(t):
    base = Vector((-1.0, 0.0, 0.06)).normalized()   # 潮上（-x）を向いて泳ぐ
    if t < T_DASH:
        return base
    if t < T_BITE:
        to = free_end(HERO_J, t) - snout_pre(t)
        to = to.normalized() if to.length > 1e-4 else base
        return base.lerp(to, sstep(T_DASH, T_BITE - 0.08, t)).normalized()
    hk = -pull_dir(t)                                 # 頭は枝の根元（結び目）の側、体は引く向きへ
    hk = Vector((hk.x, hk.y, hk.z))
    return base.lerp(hk, sstep(T_BITE - 0.05, T_BITE + 0.3, t)).normalized()


def home(t):
    return free_end(HERO_J, t) + Vector((0.42 + 0.04 * math.sin(0.9 * t), -0.06, -0.05 + 0.04 * math.sin(0.7 * t)))


S0 = Vector((1.1, 0.4, 2.0))


def snout_pre(t):
    if t < 2.0:
        return S0 + Vector((0.03 * math.sin(0.7 * t), 0.0, 0.02 * math.sin(0.9 * t)))
    if t < 5.0:
        return (S0 + Vector((0.03 * math.sin(0.7 * t), 0.0, 0.02 * math.sin(0.9 * t)))).lerp(home(t), sstep(2.0, 5.0, t))
    if t < T_DASH:
        return home(t)
    return home(t).lerp(free_end(HERO_J, t) + Vector((0.01, 0.0, -0.004)), sstep(T_DASH, T_BITE, t))


def snout(t):
    if t < T_BITE:
        return snout_pre(t)
    hooked = mouth_corner_to_nose(hook_bite(HERO_J, t), heading(t))
    return snout_pre(T_BITE).lerp(hooked, hooked_k(t))


def lure_now(t):
    return free_end(HERO_J, t)


def rig(t):
    """opening.py の parts.Sabiki に渡す：道糸の下の端（カゴの上）と、[(幹糸の結び目, ハリスの先)]"""
    c, up = cage(t)
    return c + up * 0.055, [(knot(j, t), free_end(j, t)) for j in range(N_HOOK)]


def trunk(t):
    """カゴの下から、いちばん下のハリの少し下まで"""
    return cage_bottom(t), knot(0, t) + LD * 0.12


# ---- ずんだもんの仕掛け（帯の1m上・右奥。空振り）----
def _o2():
    return Vector(OFF2)


def cage2(t):
    c, up = cage(t + 1.3)
    c = Vector((c.x, c.y, Z_TANA)) + _o2() + Vector((0.0, 0.0, 0.03 * math.sin(0.8 * t)))
    return c, up


def knot2(j, t):
    c, up = cage2(t)
    return c - up * 0.06 + LD * ((3.0 - SAB_POS[j]) * SBL)


def free_end2(j, t):
    return knot2(j, t) + free_dir(j, t + 1.3) * BR


def hook_frame2(j, t):
    x, y, z = _frame(free_dir(j, t + 1.3), Vector((0.0, -1.0, 0.0)))
    return free_end2(j, t), x, y, z


def rig2(t):
    c, up = cage2(t)
    return c + up * 0.055, [(knot2(j, t), free_end2(j, t)) for j in range(N_HOOK)]


def trunk2(t):
    c, up = cage2(t)
    return c - up * 0.06, knot2(0, t) + LD * 0.12


# ---- コマセの粒（main.js の mkCloud と同じ考え方）：振るたびに 1.6 秒かけてポロポロ出る。種つきの乱数で決めた粒ごとの値 ----
_N_PER = 260
def _rng(seed):
    s = [seed]
    def r():
        s[0] = (s[0] * 1103515245 + 12345) % 2147483648
        return s[0] / 2147483648.0
    return r
_r = _rng(5501)
KOMASE_Q = [(_r() * 6.283, _r() * 2 - 1, _r() * 2 - 1, _r(), _r(), _r() * 2 - 1) for _ in range(_N_PER * len(T_SHAKE))]
N_KOMASE = len(KOMASE_Q)


def komase(t):
    """[(x, y, z, 大きさ)]（出ていない粒は大きさ 0）。大きさは見やすく 0.004〜0.009m（アミエビの粒の目安）"""
    out = []
    for k, ts in enumerate(T_SHAKE):
        src = cage(ts + 0.3)[0] + Vector((0.0, 0.0, -0.03))
        for i in range(_N_PER):
            a, b, c, s, q, e = KOMASE_Q[k * _N_PER + i]
            age = t - ts - 0.1 - q * 1.6
            if age <= 0:
                out.append((src.x, src.y, src.z, 0.0))
                continue
            sink = SINK[1] + (SINK[0] - SINK[1]) * s
            rr = SPREAD * math.sqrt(age) * (0.3 + 0.7 * abs(b))
            x = src.x + CUR * age + rr * math.cos(a)
            y = src.y + rr * math.sin(a) * 0.8
            z = max(0.02, src.z - sink * age + rr * c * 0.5)
            out.append((x, y, z, (0.004 + 0.005 * q) * min(1.0, age / 0.3)))
    return out


def komase_center(t):
    pts = [p for p in komase(t) if p[3] > 0]
    if not pts:
        return cage(t)[0]
    n = len(pts)
    return Vector((sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n))


def swim(t):
    def freq(x):
        if x < T_DASH:
            return 2.0
        if x < T_BITE:
            return 5.5
        return 4.5
    n = max(int(t * 200), 1)
    cyc = sum(freq(i * t / n) for i in range(n)) * t / n
    amp = 0.05 + 0.05 * sstep(T_DASH - 0.2, T_DASH, t) - 0.03 * sstep(T_BITE, T_BITE + 0.3, t)   # 掛かった後は頭が振れすぎないように小さく
    return cyc, amp


def cam_target(t):
    def c(x):
        body = snout(x) - heading(x) * 0.10
        both = free_end(HERO_J, x).lerp(cage2(x)[0], 0.42) + Vector((0.1, 0, 0))   # はじめは2本の仕掛け（帯の中と1m上）が入るように
        hero = free_end(HERO_J, x) * 0.55 + body * 0.45
        return both.lerp(hero, sstep(4.4, 7.0, x)) + Vector((0, 0, -0.04))
    acc = Vector((0, 0, 0))
    for i in range(9):
        acc += c(t + (i - 4) * 0.08)
    return acc / 9


def sep(t):
    """カメラの引き（opening.place_cam：1＋0.55×sep、最大 CAM_KMAX）。はじめは2本が入るように引き、食う前に寄る"""
    return 4.2 * (1 - sstep(4.4, 7.0, t)) + 0.6 * (lure_now(t) - snout(t)).length


def lure_axis(t):
    return None


def focus(t):
    return snout(t)


def school(i, t):
    x0, y0, z0, ln, ph = SCHOOL[i]
    p = Vector((x0 + 0.08 * math.sin(0.5 * t + ph) + 0.02 * t, y0 + 0.05 * math.sin(0.4 * t + 2 * ph), z0 + 0.05 * math.sin(0.8 * t + ph) - 0.015 * t))
    d = Vector((-1.0, 0.06 * math.cos(0.5 * t + ph), 0.05 * math.sin(0.6 * t + ph))).normalized()
    return p, d, (2.0 * t + ph, 0.06), ln


if __name__ == "__main__":
    # 確かめ：掛かった後、口の角（式）と針の刺さる所のずれ
    for t in (T_BITE + 0.3, T_THUMB, SEC - 0.5):
        d = heading(t)
        X, Y, Z = _fish_axes(d)
        L = FISH_LEN
        nose = snout(t)
        corner = nose + X * ((0.47 - CORNER[2]) * L - SNOUT_FRAC * L) + Y * (CORNER[0] * L) + Z * (CORNER[1] * L)
        print(f"t={t:.2f} 口の角と刺さる所のずれ {(corner - hook_bite(HERO_J, t)).length * 1000:.2f} mm  口先 z={nose.z:.2f}")
