# 釣れないのだ。#5「サビキで自分だけ釣れない」（cg-nayami-sabiki）の冒頭とサムネイル。scenes/asamazume.py をもとにした（2026-12-09）。
# 昼前の明るい海。帯になったマアジ（Fish Kit aji、CC0）の群れが、きりたんのサビキのまわりを回り、
# 主役（まん中のハリ）が食う → 少し待つ間に、2匹目（上のハリ）・3匹目（下のハリ）が続けて食う（追い食い。イメージ）。
# サムネイルは3匹が連なって掛かった瞬間（口の角に針）。ずんだもんの仕掛け（rig2）はない。
# 動きは時刻 t（秒）だけで決まる。砂の底は z=0（単位 m）。魚の下端は砂から 0.2m 以上（check_scene.py sabiki）。
import math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import lures   # 形の式（numpy だけ。bpy なしで読める）

FISH = "aji"
FISH_LEN = 0.25
LURE = "sabiki"
SABIKI_REAL = True
CAGE = "pura"
HIDE_SINK = True
ENV = "sand"
SEC = 11.0             # 冒頭の章（ns_open の min 9.5秒。セリフ 約6.5秒）より長く
CAM_OFF = (0.30, -1.25, 0.12)
LENS = 40
CAM_KMAX = 3.4
N_HOOK = 5
SAB_POS = [0.6, 1.05, 1.5, 1.95, 2.4]
BR = 0.14
HERO_J = 2
CUR = 0.035
SINK = (0.07, 0.03)
SPREAD = 0.22
Z_TANA = 2.95
SBL = 0.5
T_SHAKE = (0.3, 1.5, 2.7)               # 小さくゆする
T_DASH, T_BITE = 3.0, 3.6
# 追い食い：(ハリの番号, 食う時刻, 群れの中の番号)。主役のあと、少し待つ間に続けて掛かる
FOLLOW = [(3, 5.0, 0), (1, 6.0, 1)]     # となりのハリ（3匹がまとまって画面に入るように）
BITES = {HERO_J: T_BITE, 3: 5.0, 1: 6.0}
T_THUMB = 6.75
THUMB_K = 0.6
THUMB_SHIFT = -0.2
LD = Vector((0.25, 0.0, -1.0)).normalized()
HOOK_TIP = lures.hook_geo(**lures.SB_HOOK)[2]
HOOK_BITE = lures.hook_geo(**lures.SB_HOOK)[3]
CORNER = (0.024, -0.044, 0.08)
SNOUT_FRAC = 0.4995

# うしろの群れ：(x, y, z, 体長, 位相)。0・1 番は追い食いで掛かる魚（FOLLOW）
SCHOOL = [(0.75, 0.45, 2.3, 0.24, 0.3), (0.85, 0.35, 1.85, 0.24, 1.1), (0.25, 1.1, 1.95, 0.23, 2.0), (1.2, 0.4, 1.85, 0.24, 2.9),
          (0.75, 1.4, 2.4, 0.22, 3.7), (1.5, 1.1, 2.05, 0.25, 4.4), (-0.2, 0.7, 2.3, 0.23, 5.2), (1.75, 0.7, 2.25, 0.24, 0.8),
          (0.45, 1.8, 1.75, 0.23, 1.6), (1.35, 1.7, 2.45, 0.22, 2.4), (-0.6, 1.2, 2.0, 0.24, 3.3), (-0.35, 0.3, 1.8, 0.23, 4.9)]


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def cage_z(t):
    z = Z_TANA
    for ts in T_SHAKE:
        u = t - ts
        if 0 <= u < 1.2:
            z += 0.06 * math.sin(2 * math.pi * u / 0.6)
    return z


def cage(t):
    return Vector((0.02 * math.sin(0.7 * t), 0.0, cage_z(t))), Vector((0.03 * math.sin(1.1 * t), 0.0, 1.0)).normalized()


def cage_bottom(t):
    c, up = cage(t)
    return c - up * 0.06


def knot(j, t):
    return cage_bottom(t) + LD * ((3.0 - SAB_POS[j]) * SBL)


def free_dir(j, t):
    return Vector((0.85, 0.10 * math.sin(1.3 * t + 1.7 * j), -0.30 + 0.14 * math.sin(1.7 * t + 2.3 * j))).normalized()


def pull_dir(j, t):
    """掛かった後、魚に引かれる枝の向き（潮下・下へ）。首を振る（ハリごとに位相をずらす）"""
    u = t - BITES[j]
    yb = {2: 0.4, 3: -0.4, 1: 0.0}.get(j, 0.0)     # 3匹が重ならないように、前後へ少しずらして垂れる
    return Vector((0.62 + 0.12 * math.sin(2 * math.pi * 2.1 * u + j), yb + 0.10 * math.sin(2 * math.pi * 1.6 * u + 2 * j), -0.78)).normalized()


def hooked_k(j, t):
    return sstep(BITES[j], BITES[j] + 0.3, t) if j in BITES else 0.0


def branch_dir(j, t):
    if j not in BITES or t < BITES[j]:
        return free_dir(j, t)
    return free_dir(j, t).lerp(pull_dir(j, t), hooked_k(j, t)).normalized()


def free_end(j, t):
    return knot(j, t) + branch_dir(j, t) * BR


def _frame(d, side_hint):
    y = -d
    x = side_hint - y * side_hint.dot(y)
    x = x.normalized() if x.length > 1e-4 else Vector((0.0, -1.0, 0.0))
    return x, y, x.cross(y)


def hook_frame(j, t):
    d = branch_dir(j, t)
    if j in BITES and t >= BITES[j]:
        hint = _fish_axes(heading_j(j, t))[1]
    else:
        hint = Vector((0.0, -1.0, 0.0))
    x, y, z = _frame(d, hint)
    return free_end(j, t), x, y, z


def hook_bite(j, t):
    E, x, y, z = hook_frame(j, t)
    return E + x * HOOK_BITE[0] + y * HOOK_BITE[1] + z * HOOK_BITE[2]


def _fish_axes(d):
    up = Vector((0.0, 0.0, 1.0))
    Z = up - d * up.dot(d)
    Z = Z.normalized() if Z.length > 1e-4 else Vector((1.0, 0.0, 0.0))
    Y = Z.cross(d)
    return d, Y, Z


def mouth_corner_to_nose(bite, d, L=FISH_LEN):
    X, Y, Z = _fish_axes(d)
    s = 1.0 if Y.y <= 0 else -1.0
    off = X * ((0.47 - CORNER[2]) * L - SNOUT_FRAC * L) + Y * (s * CORNER[0] * L) + Z * (CORNER[1] * L)
    return bite - off


BASE_D = Vector((-1.0, 0.0, 0.06)).normalized()


def heading_j(j, t):
    """掛かった魚の向き（頭は枝の根元の側、体は引く向きへ）"""
    hk = -pull_dir(j, t)
    return BASE_D.lerp(hk, sstep(BITES[j] - 0.05, BITES[j] + 0.3, t)).normalized()


def heading(t):
    if t < T_DASH:
        return BASE_D
    if t < T_BITE:
        to = free_end(HERO_J, t) - snout_pre(t)
        to = to.normalized() if to.length > 1e-4 else BASE_D
        return BASE_D.lerp(to, sstep(T_DASH, T_BITE - 0.08, t)).normalized()
    return heading_j(HERO_J, t)


def home(t):
    return free_end(HERO_J, t) + Vector((0.42 + 0.04 * math.sin(0.9 * t), -0.06, -0.05 + 0.04 * math.sin(0.7 * t)))


S0 = Vector((1.1, 0.4, 2.0))


def snout_pre(t):
    wob = Vector((0.03 * math.sin(0.7 * t), 0.0, 0.02 * math.sin(0.9 * t)))
    if t < 0.8:
        return S0 + wob
    if t < T_DASH:
        return (S0 + wob).lerp(home(t), sstep(0.8, 2.6, t))
    return home(t).lerp(free_end(HERO_J, t) + Vector((0.01, 0.0, -0.004)), sstep(T_DASH, T_BITE, t))


def snout(t):
    if t < T_BITE:
        return snout_pre(t)
    hooked = mouth_corner_to_nose(hook_bite(HERO_J, t), heading(t))
    return snout_pre(T_BITE).lerp(hooked, hooked_k(HERO_J, t))


def lure_now(t):
    return free_end(HERO_J, t)


def rig(t):
    c, up = cage(t)
    return c + up * 0.055, [(knot(j, t), free_end(j, t)) for j in range(N_HOOK)]


def trunk(t):
    return cage_bottom(t), knot(0, t) + LD * 0.12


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
    amp = 0.05 + 0.05 * sstep(T_DASH - 0.2, T_DASH, t) - 0.03 * sstep(T_BITE, T_BITE + 0.3, t)
    return cyc, amp


def cam_target(t):
    def c(x):
        body = snout(x) - heading(x) * 0.10
        wide = free_end(HERO_J, x) + Vector((0.35, 0.3, 0.05))
        hero = free_end(HERO_J, x) * 0.55 + body * 0.45
        three = knot(HERO_J, x) + Vector((0.14, 0.0, -0.05))     # 3匹が入るように、仕掛けのまん中
        p = wide.lerp(hero, sstep(1.0, 3.2, x))
        return p.lerp(three, sstep(T_BITE + 0.6, FOLLOW[0][1] + 0.4, x)) + Vector((0, 0, -0.04))
    acc = Vector((0, 0, 0))
    for i in range(9):
        acc += c(t + (i - 4) * 0.08)
    return acc / 9


def sep(t):
    """はじめは引き、食う前に寄り、追い食いが始まると3匹が入るように少し引く"""
    return 3.6 * (1 - sstep(1.0, 3.2, t)) + 1.0 * sstep(T_BITE + 0.6, FOLLOW[0][1] + 0.4, t) + 0.6 * (lure_now(t) - snout(t)).length * (1 - sstep(T_BITE, T_BITE + 0.5, t))


def lure_axis(t):
    return None


def focus(t):
    return snout(t)


def _school_free(i, t):
    x0, y0, z0, ln, ph = SCHOOL[i]
    p = Vector((x0 + 0.08 * math.sin(0.5 * t + ph) + 0.01 * t, y0 + 0.05 * math.sin(0.4 * t + 2 * ph), z0 + 0.05 * math.sin(0.8 * t + ph)))
    d = Vector((-1.0, 0.06 * math.cos(0.5 * t + ph), 0.05 * math.sin(0.6 * t + ph))).normalized()
    return p, d


def school(i, t):
    x0, y0, z0, ln, ph = SCHOOL[i]
    for j, tb, si in FOLLOW:
        if si != i:
            continue
        # 追い食い：群れの位置 → 枝の先へ寄って（0.6秒）、食う → 口の角に針（イメージ）
        p0, d0 = _school_free(i, min(t, tb - 0.6))
        if t < tb - 0.6:
            return p0, d0, (2.0 * t + ph, 0.06), ln
        if t < tb:
            # 主役の体を避けて、手前（-y）か奥（+y）から回りこんで食う
            k = sstep(tb - 0.6, tb - 0.05, t)
            tgt = free_end(j, t) + Vector((0.01, 0.0, -0.004))
            side = tgt + Vector((0.18, 0.3 if j == 3 else -0.3, 0.0))
            pos = p0.lerp(side, min(1.0, 2 * k)) if k < 0.5 else side.lerp(tgt, 2 * k - 1)
            to = (tgt - pos) if k < 0.98 else (tgt - side)
            dd = d0.lerp(to.normalized() if to.length > 1e-4 else d0, min(1.0, 1.5 * k)).normalized()
            return pos, dd, (2.0 * t + ph + 3.0 * k, 0.09), ln
        dh = heading_j(j, t)
        hooked = mouth_corner_to_nose(hook_bite(j, t), dh, ln)
        pre = free_end(j, tb) + Vector((0.01, 0.0, -0.004))
        return pre.lerp(hooked, hooked_k(j, t)), dh, (2.0 * t + ph + 4.5 * (t - tb), 0.04), ln
    p, d = _school_free(i, t)
    return p, d, (2.0 * t + ph, 0.06), ln


def light(t, thumb=False):
    """昼前の明るい海（ずっと同じ）"""
    return 1.0, 1.0, (1.0, 1.0, 1.0)


if __name__ == "__main__":
    for t in (T_BITE + 0.3, T_THUMB, SEC - 0.5):
        d = heading(t)
        X, Y, Z = _fish_axes(d)
        L = FISH_LEN
        nose = snout(t)
        corner = nose + X * ((0.47 - CORNER[2]) * L - SNOUT_FRAC * L) + Y * (CORNER[0] * L) + Z * (CORNER[1] * L)
        print(f"t={t:.2f} 主役 口の角と刺さる所のずれ {(corner - hook_bite(HERO_J, t)).length * 1000:.2f} mm  口先 z={nose.z:.2f}")
        for j, tb, si in FOLLOW:
            if t < tb + 0.3:
                continue
            p, dd, _, ln = school(si, t)
            X, Y, Z = _fish_axes(dd)
            s = 1.0 if Y.y <= 0 else -1.0
            c2 = p + X * ((0.47 - CORNER[2]) * ln - SNOUT_FRAC * ln) + Y * (s * CORNER[0] * ln) + Z * (CORNER[1] * ln)
            print(f"   追い食い j={j} ずれ {(c2 - hook_bite(j, t)).length * 1000:.2f} mm")
