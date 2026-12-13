# 実物に近いルアー・仕掛け（Blender 用・2026-11-29）。three.js の rl*（main.js の rlBuildTairaba・makeBladeJig・makeMinnowReal）と同じ形・寸法・色。
# サムネイルの寄り（口元のアップ）に耐える細かさ：針のカエシ・ネムリ、ネクタイの厚みとカーリー、ブレードのカップ、スカート40本。
# 形の式（*_geo）は bpy なしで動く（numpy だけ）。python3 scripts/cg/blender/lures.py で寸法と針先の位置を確かめられる。
# 単位はメートル。寸法と出典は docs/strategy/cg-assets.md の「実物に近いルアー（rl*）」。
#
# 使い方（場面 scenes/<scene>.py に LURE = "tairaba" と LURE_REAL = True を書くと、opening.py がこのタイラバを使う）：
#   tr = RealTairaba(mat)                      # 作る
#   tr.update(L, back, side, t, aim=None)      # 毎コマ：L＝ヘッドの中心、back＝スカートが伸びる向き（単位ベクトル）、side＝横の向き
#                                              #   aim＝{針の番号: 魚の引く向き}（掛かった針だけ、その向きへ向ける）
#   tr.hook_tip(k) / tr.hook_bite(k)           # k 番目の針の針先／刺さる所（ワールド）。魚の口の角をここに合わせる
import math
import numpy as np

# ---------------------------------------------------------------- 形の式（bpy なし）


def _norm(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def sweep(pts, rad, n=8, caps=True):
    """中心線 pts（N×3）にそって、太さ rad(s)（s=0〜1）の管を作る。戻り値 (verts, faces)"""
    pts = np.asarray(pts, float)
    m = len(pts)
    T = np.array([_norm(pts[min(m - 1, i + 1)] - pts[max(0, i - 1)]) for i in range(m)])
    Nn = np.array([0.0, 0.0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    Nn = _norm(Nn - T[0] * Nn.dot(T[0]))
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    tot = seg[-1] or 1.0
    verts, faces = [], []
    for i in range(m):
        if i > 0:
            Nn = _norm(Nn - T[i] * Nn.dot(T[i]))
        B = np.cross(T[i], Nn)
        r = rad(seg[i] / tot)
        for j in range(n):
            a = 2 * math.pi * j / n
            verts.append(pts[i] + (Nn * math.cos(a) + B * math.sin(a)) * r)
    for i in range(m - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    if caps:
        for i, sg in ((0, -1), (m - 1, 1)):
            c = len(verts)
            verts.append(pts[i])
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                faces.append((c, a, b) if sg > 0 else (c, b, a))
    return np.array(verts), faces


def merge(parts):
    V, F, off = [], [], 0
    for v, f in parts:
        V.append(np.asarray(v, float))
        F += [tuple(i + off for i in fc) for fc in f]
        off += len(v)
    return np.vstack(V), F


def hook_geo(length=0.018, gap=0.0072, wire=0.00078, pt=None, inb=None):
    """J字の針（1本）。軸の上端が原点、軸は -y、曲がりは +x、針先は上を向き少し内向き（ネムリ）。カエシは針先の内側。
    戻り値 (verts, faces, tip, bite)。bite＝針先から少し根元（ここを魚の口の角に合わせると、針先とカエシが皮の外に見える）"""
    pt = pt if pt is not None else length * 0.38
    inb = inb if inb is not None else gap * 0.16
    wr, r = wire / 2, gap / 2
    sL = length - r - wr
    pts = [(0, -sL * i / 10, 0) for i in range(11)]
    for i in range(1, 21):
        a = math.pi + math.pi * i / 20
        pts.append((r + r * math.cos(a), -sL + r * math.sin(a), 0))
    for i in range(1, 13):
        f = i / 12
        pts.append((gap - inb * f * f, -sL + pt * f, 0))
    sPt = 31 / len(pts)
    v, f = sweep(pts, lambda s: wr if s < sPt else wr * (1 - 0.9 * ((s - sPt) / (1 - sPt)) ** 1.4), 10)
    # カエシ：針先から 1/3 の内側、軸の方（下）へ向く小さなとげ（三角すい）
    bh = wr * 3.2
    bx, by = gap - inb * 0.45 - wr * 0.2, -sL + pt * 0.62
    d = _norm(np.array([-math.sin(0.5), -math.cos(0.5), 0.0]))    # 下向きで少し内側
    base = np.array([bx, by, 0.0])
    ring = [base + np.array([0, 0, 1.0]) * wr * 0.8 * math.cos(2 * math.pi * k / 6) + np.cross(d, [0, 0, 1.0]) * wr * 0.8 * math.sin(2 * math.pi * k / 6) for k in range(6)]
    bv = np.array(ring + [base + d * bh])
    bf = [(k, (k + 1) % 6, 6) for k in range(6)] + [tuple(range(6))[::-1]]
    v, f = merge([(v, f), (bv, bf)])
    tip = np.array(pts[-1], float)
    bite = np.array([gap - inb * 0.3, -sL + pt * 0.55, 0.0])
    return v, f, tip, bite


def treble_geo(**k):
    """トレブル（3本イカリ）：上にアイ、120° ずつ。戻り値 (verts, faces, tips, bites)"""
    er = k.pop("eye_r", 0.0012)
    v, f, tip, bite = hook_geo(**k)
    parts, tips, bites = [], [], []
    for n in range(3):
        a = 2 * math.pi * n / 3
        R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        sh = np.array([0, -er * 1.6, 0])
        parts.append(((v + sh) @ R.T, f))
        tips.append((tip + sh) @ R.T)
        bites.append((bite + sh) @ R.T)
    ring = [(er * math.cos(2 * math.pi * i / 24), er * math.sin(2 * math.pi * i / 24), 0) for i in range(25)]
    parts.append(sweep(ring, lambda s: k.get("wire", 0.0008) * 0.45, 6, caps=False))
    V, F = merge(parts)
    return V, F, tips, bites


def tie_geo(length=0.056, curl_r=0.011, sgn=1, n=40, width=0.0035, thick=0.0006):
    """カーリーネクタイ：根元はまっすぐ、先が丸く巻く平たい鎌の形（厚み 0.6mm）。原点＝根元、-y へ伸びる。戻り値 (verts, faces, u)"""
    c, w = [], []
    for i in range(n + 1):
        s = i / n
        ll = s * (length + curl_r * 2.6)
        if ll <= length:
            p = (0.0, -ll)
        else:
            a = (ll - length) / curl_r
            p = (sgn * curl_r * (1 - math.cos(a)), -length - curl_r * math.sin(a))
        c.append(p)
        w.append(width * (1 - 0.55 * s) * (1 - (s - 0.92) / 0.08 * 0.85 if s > 0.92 else 1) + 0.0003)
    verts, u = [], []
    for i in range(n + 1):
        a, b = np.array(c[max(0, i - 1)]), np.array(c[min(n, i + 1)])
        t = _norm(b - a)
        nn = np.array([-t[1], t[0]])
        for side in (1, -1):
            for z in (-thick / 2, thick / 2):
                q = np.array(c[i]) + nn * w[i] * side
                verts.append((q[0], q[1], z))
                u.append(i / n)
    faces = []
    for i in range(n):
        a, b = i * 4, (i + 1) * 4
        faces += [(a + 1, a + 3, b + 3, b + 1), (a, b, b + 2, a + 2), (a, a + 1, b + 1, b), (a + 2, b + 2, b + 3, a + 3)]
    faces += [(0, 2, 3, 1), (n * 4, n * 4 + 1, n * 4 + 3, n * 4 + 2)]
    return np.array(verts), faces, np.array(u)


def blade_geo(w=0.0095, h=0.013, cup=0.0016, n=18, m=26):
    """コロラドブレード（13×9.5mm・カップ 1.6mm）：上の穴が原点、-y へ。戻り値 (verts, faces)"""
    verts, faces = [], []
    for i in range(n + 1):
        for j in range(m):
            r, a = i / n, 2 * math.pi * j / m
            verts.append((math.cos(a) * r * w / 2, math.sin(a) * r * h / 2 - h / 2, cup * (1 - r * r) - cup * 0.5))
    for i in range(n):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m
            faces.append((a, b, b + m, a + m))
    return np.array(verts), faces


def body_geo(length, prof, nl=64, nr=32):
    """ルアーの胴：x が長さ（頭が +x、中心 0）、prof(f)→(高さの半分, 厚みの半分, 中心の上下, 腹の深さの倍率)。f：0＝尾 1＝頭"""
    verts, faces = [], []
    for i in range(nl + 1):
        f = i / nl
        h, t, cy, belly = prof(f)
        for j in range(nr):
            a = 2 * math.pi * j / nr
            sy, cz = math.sin(a), math.cos(a)
            hh = h * (belly if sy < 0 else 1.0)
            verts.append(((f - 0.5) * length, cy + hh * sy, t * cz * (1 - 0.18 * sy * sy)))
    for i in range(nl):
        for j in range(nr):
            a, b = i * nr + j, i * nr + (j + 1) % nr
            faces.append((a, a + nr, b + nr, b))
    return np.array(verts), faces


def minnow_geo(L=0.120, H=0.022, W=0.013):
    def prof(f):
        nose = math.sqrt(max(0.0, 1 - ((f - 0.9) / 0.1) ** 2)) if f > 0.9 else 1.0
        tail = 0.32 + 0.68 * (f / 0.18) ** 0.9 if f < 0.18 else 1.0
        mid = 0.82 + 0.18 * math.sin(math.pi * min(1.0, (f - 0.1) / 0.85))
        return (H / 2 * mid * tail * (0.15 + 0.85 * nose), W / 2 * mid * tail ** 1.4 * (0.2 + 0.8 * nose), -0.0012 * math.sin(math.pi * f), 1.06)
    return body_geo(L, prof)


def bladejig_geo(L=0.048, H=0.015, T=0.0085):
    def prof(f):
        env = math.sin(math.pi * min(1.0, f ** 0.75)) ** 0.6
        h = H / 2 * (0.18 + 0.82 * env) * (1 - (f - 0.92) / 0.08 * 0.35 if f > 0.92 else 1)
        return (h, T / 2 * (0.25 + 0.75 * env), -0.18 * h * math.sin(math.pi * f), 1.27)
    return body_geo(L, prof, 48, 28)


# タイラバの寸法（three.js の rlBuildTairaba と同じ）
TR = dict(head_r=0.012, n_skirt=40, skirt_len=(0.052, 0.060), tie_len=(0.056, 0.061), tie_curl=(0.011, 0.010),
          assist=(0.030, 0.040), hook=dict(length=0.018, gap=0.0072, wire=0.00078, pt=0.0068),
          col_head=(1.0, 0.30, 0.07), col_skirt=[(1.0, 0.48, 0.10), (1.0, 0.70, 0.10), (0.85, 0.15, 0.10)], col_tie=(1.0, 0.18, 0.12))
# ミノー・ブレードジグのフック（吊り元はルアーの中の位置、頭が +x）
MINNOW_HOOKS = [(0.060 - 0.032, "belly"), (0.060 - 0.066, "belly"), (-0.060, "tail")]   # 頭から 32mm・66mm、尾
MINNOW_TREBLE = dict(length=0.014, gap=0.0055, wire=0.00075, pt=0.0052, eye_r=0.0012)   # #6 ほど
BLADE_REAR = dict(length=0.019, gap=0.0075, wire=0.0011, pt=0.007)   # 太軸のシングル

# ---------------------------------------------------------------- Blender の部品


def _mesh(name, vf, m):
    import bpy
    v, f = vf[0], vf[1]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(fc) for fc in f])
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if m is not None:
        me.materials.append(m)
    return ob


def _principled(nt):
    return nt.nodes.get("Principled BSDF")


def _set(p, name, value):
    try:
        p.inputs[name].default_value = value
    except (KeyError, TypeError):
        pass


def b_paint(col, metal=0.3, rough=0.25, coat=1.0, flake=True):
    """塗装＋クリア＋ラメ（タイラバのヘッド）"""
    def f(nt, n, l):
        p = _principled(nt)
        _set(p, "Base Color", (*col, 1)); _set(p, "Metallic", metal); _set(p, "Roughness", rough); _set(p, "Coat Weight", coat)
        if flake:   # ラメ：細かいボロノイで法線をゆらす
            vo = n.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 2500
            bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.35
            l.new(vo.outputs["Distance"], bu.inputs["Height"]); l.new(bu.outputs["Normal"], p.inputs["Normal"])
    return f


def b_silicone(col, sub=0.5):
    def f(nt, n, l):
        p = _principled(nt)
        _set(p, "Base Color", (*col, 1)); _set(p, "Roughness", 0.3)
        _set(p, "Subsurface Weight", sub); _set(p, "Subsurface Radius", (0.004, 0.002, 0.001))
        _set(p, "Transmission Weight", 0.15)
    return f


def b_steel(col=(0.16, 0.16, 0.18), rough=0.2):
    def f(nt, n, l):
        p = _principled(nt)
        _set(p, "Base Color", (*col, 1)); _set(p, "Metallic", 1.0); _set(p, "Roughness", rough)
    return f


class RealTairaba:
    """遊動式タイラバ：ヘッド（鉛 80g＝直径 24mm、ラメ塗装＋クリア、目玉）・ビーズ・バンド・スカート 40本・カーリーネクタイ 2本・アシストライン 2本・針 2本（カエシつき）"""

    def __init__(self, mat):
        import bpy
        from mathutils import Vector
        self.Vector = Vector
        R = TR["head_r"]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=R)
        self.head = bpy.context.object
        bpy.ops.object.shade_smooth()
        self.head.scale = (1, 1, 0.97)
        self.head.data.materials.append(mat("rl_head", b_paint(TR["col_head"])))
        self.parts = [self.head]
        for sx in (-1, 1):   # 目玉シール（ドーム）
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.0042)
            e = bpy.context.object
            e.scale = (1, 1, 0.3)
            e.parent = self.head
            d = Vector((0.3, sx * 1.0, 0.12)).normalized()
            e.location = d * R * 0.985
            e.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            e.data.materials.append(mat("rl_eye", b_paint((0.97, 0.91, 0.75), 0.2, 0.15, 1.0, False)))
        hookm, linem = mat("rl_hook", b_steel()), mat("rl_assist", b_silicone((1.0, 0.44, 0.23), 0.1))
        sk = [mat(f"rl_skirt{i}", b_silicone(c)) for i, c in enumerate(TR["col_skirt"])]
        self.skirt = [_mesh(f"rl_sk{i}", sweep([(0, 0, 0), (0, -0.5, 0), (0, -1, 0)], lambda s: 0.0005, 4), sk[i % 3]) for i in range(TR["n_skirt"])]
        self.ties = []
        for k in range(2):
            v, f, u = tie_geo(TR["tie_len"][k], TR["tie_curl"][k], -1 if k == 0 else 1)
            ob = _mesh(f"rl_tie{k}", (v, f), mat("rl_tie", b_silicone(TR["col_tie"], 0.6)))
            ob.rotation_mode = "QUATERNION"
            ob["u"] = list(map(float, u))
            self.ties.append((ob, v, u))
        hv, hf, self.tip0, self.bite0 = hook_geo(**TR["hook"])
        self.hooks = []
        for k in range(2):
            ob = _mesh(f"rl_hook{k}", (hv, hf), hookm)
            ob.rotation_mode = "QUATERNION"
            self.hooks.append(ob)
        self.assist = [_mesh(f"rl_as{k}", sweep([(0, 0, 0), (0, -0.5, 0), (0, -1, 0)], lambda s: 0.0003, 6), linem) for k in range(2)]
        self.parts += [o for o, _, _ in self.ties] + self.skirt + self.hooks + self.assist
        self._q = [None, None]

    def hide(self, h=True):
        for o in self.parts:
            o.hide_render = h

    def update(self, L, back, side, t, aim=None, sp=0.25):
        """L：ヘッドの中心、back：スカートの向き、side：横、sp：動く速さ [m/s]（速いほどスカートがすぼむ）"""
        Vector = self.Vector
        R = TR["head_r"]
        back, side = back.normalized(), side.normalized()
        side2 = back.cross(side).normalized()
        self.head.location = L
        self.head.rotation_euler = (0, 0, 0.3 * math.sin(1.4 * t))
        knot = L + back * (R + 0.0105)
        close = 1.0 - 0.55 * min(1.0, sp / 0.6)
        # スカート：根元の輪から少し開いて垂れ、先ほど大きく揺れる（波は根元から先へ流れる）
        for i, ob in enumerate(self.skirt):
            a = 2 * math.pi * i / len(self.skirt) + 0.12 * math.sin(i * 7.3)
            ln = TR["skirt_len"][0] + (TR["skirt_len"][1] - TR["skirt_len"][0]) * (0.5 + 0.5 * math.sin(i * 3.7))
            fl = (0.14 + 0.08 * (0.5 + 0.5 * math.sin(i * 5.1))) * close
            rad = side * math.cos(a) + side2 * math.sin(a)
            tan = side2 * math.cos(a) - side * math.sin(a)
            pts = []
            for j in range(9):
                s = j / 8
                w = 0.0045 * s * s * math.sin(5 * s - 7 * t + i)
                p = knot + back * (math.cos(fl) * ln * s) + rad * (0.0021 + math.sin(fl) * ln * s + 0.0015 * s * s) + tan * w
                pts.append(tuple(p))
            v, f = sweep(pts, lambda s: 0.0005 * (1 - 0.3 * s), 4)
            ob.data.vertices.foreach_set("co", np.asarray(v, float).ravel())
            ob.data.update()
        # ネクタイ：根元を knot に、板の面は side2、くねりは厚みの向きへ（先ほど大きく）
        for k, (ob, v0, u) in enumerate(self.ties):
            sg = -1 if k == 0 else 1
            q = back.to_track_quat("-Y", "Z")   # ローカル -y を back へ
            ob.rotation_quaternion = q
            ob.location = knot + side * (sg * 0.0012) + side2 * (sg * 0.0012)
            v = v0.copy()
            v[:, 2] += 0.006 * u * u * np.sin(4.5 * u - 8 * t + k * 2.2)
            v[:, 0] += 0.0015 * u * np.sin(1.7 * t + k)
            ob.data.vertices.foreach_set("co", v.ravel())
            ob.data.update()
        # アシストライン＋針：根元から back の向き（掛かった針は aim の向き）へ垂れる
        for k in range(2):
            ll = TR["assist"][k]
            d = back.copy()
            if aim and k in aim:
                d = Vector(aim[k]).normalized()
            else:
                d = (d + side * (0.05 * math.sin(3.1 * t + 2 * k)) + side2 * (0.06 * math.cos(2.6 * t + k))).normalized()
            P0 = knot + side * (0.0006 * (-1 if k == 0 else 1))
            P1 = P0 + d * ll
            mid = P0.lerp(P1, 0.5) + side * 0.0006
            v, f = sweep([tuple(P0), tuple(mid), tuple(P1)], lambda s: 0.0003, 6)
            self.assist[k].data.vertices.foreach_set("co", np.asarray(v, float).ravel())
            self.assist[k].data.update()
            h = self.hooks[k]
            h.location = P1 - d * 0.003
            # 針の軸（ローカル -y）を d へ、ふところ（ローカル +x）は横（左右の針で反対）へ
            from mathutils import Matrix
            sx = side * (-1 if k == 0 else 1)
            ax = (sx - d * sx.dot(d)).normalized()
            ay = -d
            az = ax.cross(ay).normalized()
            h.rotation_quaternion = Matrix((ax, ay, az)).transposed().to_quaternion()

    def hook_tip(self, k):
        h = self.hooks[k]
        return h.matrix_world @ self.Vector(tuple(self.tip0))

    def hook_bite(self, k):
        h = self.hooks[k]
        return h.matrix_world @ self.Vector(tuple(self.bite0))


def build_static(name, kind, mat, col=(0.12, 0.39, 0.79)):
    """ミノー（kind="minnow"）・ブレードジグ（"bladejig"）・テンヤ（"tenya"、2026-12-13）を1つのオブジェクトの組で作る（頭が +x、原点が胴の中心）。
    戻り値 (親オブジェクト, 針先のローカル座標の配列)。針は吊り元から真下に垂れた形（掛かった絵は場面で回す）"""
    import bpy
    paint = mat(f"{name}_paint", b_paint(col, 0.7, 0.12, 1.0, False))
    hookm, steel = mat("rl_hook", b_steel()), mat("rl_steel", b_steel((0.8, 0.82, 0.85), 0.14))
    tips, parts = [], []
    if kind == "minnow":
        parts.append(_mesh(f"{name}_body", minnow_geo(), paint))
        tv, tf, ttips, tbites = treble_geo(**dict(MINNOW_TREBLE))
        for x, where in MINNOW_HOOKS:
            off = np.array([x - 0.004, -0.0012, 0.0]) if where == "tail" else np.array([x, -0.0012 - 0.0117 - 0.0050, 0.0])
            parts.append(_mesh(f"{name}_tr", (tv + off, tf), hookm))
            tips += [tuple(tp + off) for tp in ttips]
    elif kind == "tenya":
        # 2026-12-13 cg-fune-ito：テンヤ（40号＝150g ほど。全長約20cm）。three.js の ftTenya と同じ形：
        # 原点＝オモリの頭の中心（+x が頭）。頭は鉛の卵形（長さ7.2cm）＋とがった鼻、後ろへ長い軸（約16.5cm）、
        # 軸の上にエサのイワシ（細い針金を6回巻く）、軸の先に大きな針（ふところ約2.4cm）。針先は上（エサの側）を向く
        lead = mat(f"{name}_lead", b_paint((0.86, 0.95, 0.74), 0.2, 0.3, 1.0, True))
        head = body_geo(0.075, lambda f: (0.021 * math.sin(math.pi * min(1.0, f ** 0.8)) ** 0.7 + 0.001, 0.017 * math.sin(math.pi * min(1.0, f ** 0.8)) ** 0.7 + 0.001, 0.0, 1.0), 40, 24)
        parts.append(_mesh(f"{name}_head", (head[0] + np.array([0.02, 0, 0]), head[1]), lead))
        parts.append(_mesh(f"{name}_shank", sweep([(-0.01, -0.004, 0), (-0.15, -0.004, 0)], lambda s: 0.0022, 8), steel))
        def bait_prof(f):
            env = math.sin(math.pi * min(1.0, f ** 0.9)) ** 0.55
            return (0.0135 * env + 0.0004, 0.0085 * env + 0.0004, 0.0, 1.0)
        bv, bf = body_geo(0.136, bait_prof, 48, 24)
        bait = mat(f"{name}_bait", b_steel((0.82, 0.86, 0.9), 0.18))
        parts.append(_mesh(f"{name}_bait", (bv + np.array([-0.075, 0.0125, 0]), bf), bait))
        back = mat(f"{name}_baitback", b_paint((0.16, 0.32, 0.45), 0.6, 0.2, 0.5, False))
        bv2 = bv.copy(); bv2[:, 1] = np.maximum(bv2[:, 1], 0.004) * 1.02
        parts.append(_mesh(f"{name}_baitb", (bv2 + np.array([-0.075, 0.0125, 0]), bf), back))
        wire = mat(f"{name}_wire", b_steel((0.85, 0.65, 0.25), 0.15))
        for i in range(6):
            x0 = -0.03 - i * 0.019
            ring = [(x0 + 0.003 * math.sin(a), 0.0075 + 0.0165 * math.sin(a), 0.0115 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)]
            parts.append(_mesh(f"{name}_w{i}", sweep(ring, lambda s: 0.00055, 6, False), wire))
        hv, hf, tip, bite = hook_geo(length=0.05, gap=0.024, wire=0.0022, pt=0.016)
        R = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]])   # 軸を -x（後ろ）へ、曲がりは +y（上）へ。針先は頭の方
        Rm = R
        off = np.array([-0.15, -0.004, 0.0])
        hv2 = (hv @ Rm.T)
        hv2[:, 0] = -hv2[:, 0]   # 軸が後ろへのびるように x を反転
        hf2 = [tuple(reversed(fc)) for fc in hf]   # 反転で面の向きが変わるので並びを戻す
        parts.append(_mesh(f"{name}_hook", (hv2 + off, hf2), hookm))
        tp = (np.array(tip) @ Rm.T); tp[0] = -tp[0]
        tips.append(tuple(tp + off))
    else:
        parts.append(_mesh(f"{name}_body", bladejig_geo(), paint))
        hv, hf, tip, bite = hook_geo(**BLADE_REAR)
        R = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.0]])   # 軸を -x（尾の方）へ
        off = np.array([-0.024 - 0.0048, 0, 0])
        parts.append(_mesh(f"{name}_rear", ((hv @ R.T) + off, hf), hookm))
        tips.append(tuple(tip @ R.T + off))
        bv, bf = blade_geo()
        parts.append(_mesh(f"{name}_blade", ((bv @ R.T) + off + np.array([-0.012, 0, 0]), bf), mat("rl_blade", b_steel((0.95, 0.77, 0.29), 0.06))))
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for o in parts:
        o.parent = root
    return root, tips


# ================================================================ 第2段（2026-11-29）：エギ・サビキの針・フカセ（ウキ・針・オキアミ）・コマセカゴ
# three.js の makeEgi（Squid Kit の写真のエギ）・sbUnits・fsUki／fsTerm／fsOkiamiGeo・mkCageBuild と同じ形・寸法。
# 向きはミノーと同じ：頭が +x、上が +y、横が z（原点は胴の中心）。場面で回して使う。
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
EGI_JSON = os.path.join(_HERE, "..", "vendor", "squidkit", "egi", "egi.json")
EGI_IMG = {k: os.path.join(_HERE, "..", "vendor", "squidkit", "egi", f"egi_{k}.webp") for k in ("side", "top", "full")}
SB_HOOK = dict(length=0.013, gap=0.005, wire=0.0006, pt=0.005)                    # アジ針 10号ほど（金）
FS_HOOK = {"gure": dict(length=0.013, gap=0.0052, wire=0.00068, pt=0.0052),          # グレ針 5号ほど
           "chinu": dict(length=0.0145, gap=0.006, wire=0.00078, pt=0.0058)}         # チヌ針 2号ほど
EGI_KANNA = dict(y=-0.000729, r_tip=10.5, n=12, tiers=[dict(zb=-10.4, zf=-1.5, tip=-0.7, rot=0.0), dict(zb=-20.0, zf=-12.6, tip=-11.0, rot=math.pi / 12)])


def _sample(arr, u):
    """Squid Kit の sample：配列を 0〜1 で線形補間"""
    n = len(arr) - 1
    x = min(max(u, 0.0), 1.0) * n
    i = min(int(x), n - 1)
    return arr[i] + (arr[i + 1] - arr[i]) * (x - i)


def _kit2local(p):
    """キットの座標（x 横・y 上・z 頭、m）→ この部品の座標（x 頭・y 上・z 横）"""
    p = np.asarray(p, float)
    return np.stack([p[..., 2], p[..., 1], -p[..., 0]], -1)


def egi_shape():
    with open(EGI_JSON, encoding="utf-8") as f:
        return json.load(f)


def egi_body_geo(sh=None, nl=72, nr=32):
    """エギの胴（写真から測った高さ・幅）。戻り値 (verts, faces, uv_side, uv_top, wt)。uv は写真の貼り方（キットの bake と同じ式）、wt は上の写真の重み（法線の上向き^2.5）"""
    sh = sh or egi_shape()
    L, B, ps, pt = sh["len"], sh["body"], sh["side"], sh["top"]
    kv, uvs, uvt = [], [], []
    for i in range(nl + 1):
        u = i / nl                       # 0＝頭の先、1＝尾
        z = (0.5 - u) * L
        top, bot, w = _sample(B["top"], u), _sample(B["bot"], u), _sample(B["w"], u)
        for j in range(nr):
            a = 2 * math.pi * j / nr
            ca, sa = math.cos(a), math.sin(a)
            x, y = w * ca, (top if sa > 0 else bot) * sa
            kv.append((x, y, z))
            uvs.append(((ps["x0"] + (L / 2 - z) * ps["k"]) / ps["w"], 1 - (ps["yc"] - y * ps["k"]) / ps["h"]))
            uvt.append(((pt["x0"] + (L / 2 - z) * pt["k"]) / pt["w"], 1 - (pt["yc"] + x * pt["k"]) / pt["h"]))
    faces = []
    for i in range(nl):
        for j in range(nr):
            a, b = i * nr + j, i * nr + (j + 1) % nr
            faces.append((a, b, b + nr, a + nr))
    kv = np.array(kv)
    # 上の写真の重み：法線の上向き成分（おおまかに、胴の断面の向きから）
    wt = []
    for i in range(nl + 1):
        u = i / nl
        top, bot, w = _sample(B["top"], u), _sample(B["bot"], u), _sample(B["w"], u)
        for j in range(nr):
            a = 2 * math.pi * j / nr
            nx, ny = math.cos(a) / max(w, 1e-5), math.sin(a) / max(top if math.sin(a) > 0 else bot, 1e-5)
            nn = math.hypot(nx, ny) or 1
            wt.append(max(0.0, ny / nn) ** 2.5)
    return _kit2local(kv), faces, np.array(uvs), np.array(uvt), np.array(wt)


def egi_sinker_geo(sh=None, nl=30, nr=16):
    """あごの下の鉛のシンカー（キットと同じ式）"""
    sh = sh or egi_shape()
    L, sk, B = sh["len"], sh["sinker"], sh["body"]
    r = max(max(B["w"]), max((a + b) / 2 for a, b in zip(B["top"], B["bot"])))
    half = min(0.0035, r * 0.35)
    kv, faces = [], []
    for i in range(nl + 1):
        t = i / nl
        u = sk["u0"] + (sk["u1"] - sk["u0"]) * t
        z = (0.5 - u) * L
        topY, botY = _sample(sk["top"], t) + 0.002, -_sample(sk["bot"], t)
        h = max(4e-4, (topY - botY) / 2)
        end = math.sin(math.pi * min(1, max(0, t))) ** 0.35
        yc = (topY + botY) / 2
        for j in range(nr):
            a = 2 * math.pi * j / nr
            kv.append((half * max(0.3, end) * math.cos(a), yc + h * end * math.sin(a), z))
    for i in range(nl):
        for j in range(nr):
            a, b = i * nr + j, i * nr + (j + 1) % nr
            faces.append((a, b, b + nr, a + nr))
    return _kit2local(np.array(kv)), faces


def egi_kanna_geo():
    """カンナ：軸（半径 1.5mm）と段の間の太い所、2段×12本の針（太さ 0.6mm、針先は頭の方へ外向き）、根元の透明チューブ。
    戻り値 (metal (v, f), tube (v, f), tips[24], bites[24])（この部品の座標）"""
    L, mm, zt, y0 = 0.105, 0.001, -0.105 / 2, EGI_KANNA["y"]
    parts, tips, bites = [], [], []

    def cyl(r, z0, z1, n=16):
        return sweep([(0, y0, zt + z0 * mm), (0, y0, zt + z1 * mm)], lambda s: r * mm, n)
    parts += [cyl(1.5, -1.5, -20.2), cyl(1.8, -10.4, -12.6)]
    for t in EGI_KANNA["tiers"]:
        path = [(2.2, t["zf"] - t["zb"]), (2.2, (t["zf"] - t["zb"]) * 0.5), (2.2, 2), (2.35, 0.7), (2.9, -0.15), (4, -0.45), (5.3, -0.05), (7, 1.6), (8.7, 4.4), (9.9, 7.2), (10.5, t["tip"] - t["zb"])]
        # 中心線を細かく（キットは Catmull-Rom）。ここでは線形補間を 4 倍に
        fine = []
        for k in range(len(path) - 1):
            for q in range(4):
                f = q / 4
                fine.append((path[k][0] + (path[k + 1][0] - path[k][0]) * f, path[k][1] + (path[k + 1][1] - path[k][1]) * f))
        fine.append(path[-1])
        for i in range(EGI_KANNA["n"]):
            a = t["rot"] + i / EGI_KANNA["n"] * 2 * math.pi
            c, sn = math.cos(a), math.sin(a)
            pts = [(c * r * mm, y0 + sn * r * mm, zt + (t["zb"] + dz) * mm) for r, dz in fine]
            parts.append(sweep(pts, lambda s: 0.3 * mm * (1 - 0.85 * max(0, (s - 0.85) / 0.15) ** 1.3), 6))
            tips.append(pts[-1])
            bites.append((c * 9.9 * mm, y0 + sn * 9.9 * mm, zt + (t["zb"] + 7.2) * mm))
    tube = sweep([(0, y0, zt + 3.3 * mm), (0, y0, zt - 1.5 * mm)], lambda s: 2.6 * mm, 24)
    mv, mf = merge(parts)
    return (_kit2local(mv), mf), (_kit2local(tube[0]), tube[1]), _kit2local(np.array(tips)), _kit2local(np.array(bites))


def egi_tip_sinker_geo():
    """ティップラン用の追加シンカー（涙形の鉛の板。長さ 28mm・高さ 9mm・幅 6mm＝約10g）。three.js の egTipSinker と同じ位置"""
    mm, prof = 0.001, []
    for i in range(25):
        f = i / 24
        prof.append((max(0.0002, 4.5 * mm * math.sin(math.pi * f ** 0.7) ** 0.8), (f - 0.5) * 28 * mm))
    kv, faces, nr = [], [], 28
    for r, zz in prof:
        for j in range(nr):
            a = 2 * math.pi * j / nr
            kv.append((r * math.cos(a) * 6 / 9, -16.8 * mm + r * math.sin(a), 36 * mm - zz))
    for i in range(len(prof) - 1):
        for j in range(nr):
            a, b = i * nr + j, i * nr + (j + 1) % nr
            faces.append((a, b, b + nr, a + nr))
    return _kit2local(np.array(kv)), faces


def lathe_geo(prof, n=48):
    """縦の断面 prof [(半径, 高さ)…] を y 軸のまわりに回した形"""
    v, f = [], []
    for r, y in prof:
        for j in range(n):
            a = 2 * math.pi * j / n
            v.append((r * math.cos(a), y, r * math.sin(a)))
    for i in range(len(prof) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            f.append((a, b, b + n, a + n))
    return np.array(v), f


UKI_PROF = [(1.2, -34), (1.6, -33.5), (2.2, -31), (4.5, -26), (7.5, -19), (10.5, -12), (12.8, -6.5), (13.9, -3.2), (14, -2.4), (13.2, -1.1), (10.5, -0.3), (6, 0.2), (2.4, 0.35), (1.1, 0.3), (1.1, -34)]
UKI_CAP = [(1.1, 0.35), (2.4, 0.4), (6, 0.25), (10.5, -0.25), (13.2, -1.05), (14.05, -2.35), (14.05, -2.6)]


def uki_geo():
    """円すいウキ（直径 28mm・高さ 34mm・中通し）。上の端が原点、-y へ。戻り値 (胴, 上の色の面)"""
    mm = 0.001
    return lathe_geo([(r * mm, y * mm) for r, y in UKI_PROF]), lathe_geo([(r * mm, y * mm) for r, y in UKI_CAP])


def okiami_geo(L=0.04, ns=96, nr=24):
    """オキアミ（体長 40mm）。中心線は -y（尾の切り口が y=0、頭が y=-L）、腹は +x、背は -x。戻り値 (verts, faces, colors)。three.js の fsOkiamiGeo と同じ式"""
    def cl(s):
        return np.array([0.0042 * max(0, s - 0.5) ** 2 * 4 + 0.0005 * math.sin(math.pi * s), -L * s, 0.0])
    segB = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.62]

    def groove(s):
        if s >= 0.62:
            return 0.0
        d = min(abs(s - b) for b in segB)
        return math.exp(-(d / 0.012) ** 2)

    def rxz(s):
        if s < 0.62:
            rx = 0.0017 + 0.0011 * (s / 0.62) ** 0.7
            rz = rx * 0.82
        else:
            f = (s - 0.62) / 0.38
            rx, rz = 0.0029 + 0.0005 * math.sin(math.pi * min(1, f * 1.3)), 0.0026 + 0.0002 * math.sin(math.pi * f)
        tip = math.sqrt(max(0.04, 1 - ((s - 0.95) / 0.05) ** 2)) if s > 0.95 else 1
        gr = 1 - 0.12 * groove(s)
        return rx * tip * gr, rz * tip * gr
    base, back, spot, gut = (0.9, 0.55, 0.45), (0.86, 0.3, 0.2), (0.7, 0.08, 0.05), (0.25, 0.2, 0.12)
    lerp = lambda a, b, k: a + (b - a) * k
    V, C = [], []
    for i in range(ns + 1):
        s = i / ns
        c, (rx, rz) = cl(s), rxz(s)
        t = cl(min(1, s + 0.01)) - cl(max(0, s - 0.01))
        nx, ny = -t[1] / np.hypot(t[0], t[1]), t[0] / np.hypot(t[0], t[1])
        hump = 0.00035 * math.sin(math.pi * (s - 0.62) / 0.38) if s > 0.62 else 0
        for j in range(nr):
            a = 2 * math.pi * j / nr
            ca, sa = math.cos(a), math.sin(a)
            r = rx + hump * -ca if ca < 0 else rx
            V.append((c[0] + nx * ca * r, c[1] + ny * ca * r, sa * rz))
            dors = min(1, max(0, -ca * 1.2))
            segK = math.exp(-(((s % 0.1) - 0.075) / 0.014) ** 2) * min(1, max(0, -ca - 0.3)) * (1 if abs(sa) < 0.6 else 0) if s < 0.62 else 0
            gutK = 0.45 * min(1, max(0, -ca + 0.2)) * math.exp(-((s - 0.78) / 0.08) ** 2) if 0.66 < s < 0.9 else 0
            cc = [lerp(base[k], back[k], dors * 0.75) for k in range(3)]
            cc = [lerp(cc[k], spot[k], segK * 0.9) for k in range(3)]
            cc = [lerp(cc[k], gut[k], gutK) * (1 - 0.08 * groove(s)) for k in range(3)]
            C.append(cc)
    F = []
    for i in range(ns):
        for j in range(nr):
            a, b = i * nr + j, i * nr + (j + 1) % nr
            F.append((a, a + nr, b + nr, b))
    return np.array(V), F, np.array(C)


def cage_pura_geo(n=48, nl=30):
    """プラカゴ（紡錘形・長さ 90mm・直径 42mm）。縦長の窓（8列×3段）は面を抜いてある。戻り値 (verts, faces)"""
    mm, L = 0.001, 0.09
    prof = [(21 * mm * math.sin(math.pi * (0.08 + 0.84 * f)) ** 0.55, (f - 0.5) * L) for f in (i / nl for i in range(nl + 1))]
    v, f0 = lathe_geo(prof, n)
    faces = []
    for i in range(nl):
        vv = (i + 0.5) / nl
        for j in range(n):
            q = ((j + 0.5) / n * 8) % 1 - 0.5
            win = abs(q) < 0.18 and (0.22 < vv < 0.38 or 0.44 < vv < 0.6 or 0.66 < vv < 0.8)
            if not win:
                faces.append(f0[i * n + j])
    return v, faces


def cage_sten_grid(R=0.0225, L=0.067, nx=70, ny=33):
    """ステンカゴの網（格子の線だけ。Blender では Wireframe 修飾で太さ 0.3mm にする）。戻り値 (verts, faces)"""
    v, f = [], []
    for i in range(ny + 1):
        for j in range(nx):
            a = 2 * math.pi * j / nx
            v.append((R * math.cos(a), (i / ny - 0.5) * L, R * math.sin(a)))
    for i in range(ny):
        for j in range(nx):
            a, b = i * nx + j, i * nx + (j + 1) % nx
            f.append((a, b, b + nx, a + nx))
    return np.array(v), f


# ---------------------------------------------------------------- Blender の部品（第2段）
def b_egi_cloth(hue=0.0):
    """エギの布：横の写真と上の写真を、面の上向きで混ぜて貼る（UV マップ UVSide・UVTop、属性 wt）。hue で色相を回す（0〜1、0.5＝反対色）"""
    def f(nt, n, l):
        import bpy
        p = _principled(nt)
        _set(p, "Roughness", 0.78); _set(p, "Sheen Weight", 0.8); _set(p, "Sheen Roughness", 0.45); _set(p, "Sheen Tint", (1, 0.75, 0.5, 1))
        tex = []
        for key, uvn in (("side", "UVSide"), ("top", "UVTop")):
            t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(EGI_IMG[key], check_existing=True); t.extension = "EXTEND"
            u = n.new("ShaderNodeUVMap"); u.uv_map = uvn
            l.new(u.outputs["UV"], t.inputs["Vector"]); tex.append(t)
        at = n.new("ShaderNodeAttribute"); at.attribute_name = "wt"
        mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"
        l.new(at.outputs["Fac"], mx.inputs["Factor"]); l.new(tex[0].outputs["Color"], mx.inputs["A"]); l.new(tex[1].outputs["Color"], mx.inputs["B"])
        out = mx.outputs["Result"]
        if hue:
            hs = n.new("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = (0.5 + hue) % 1.0
            l.new(out, hs.inputs["Color"]); out = hs.outputs["Color"]
        l.new(out, p.inputs["Base Color"])
        # 布の織り目：細かい波で法線をゆらす
        wv = n.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 900
        bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 0.25
        l.new(wv.outputs["Fac"], bu.inputs["Height"]); l.new(bu.outputs["Normal"], p.inputs["Normal"])
    return f


def b_vcol(attr="Col", rough=0.25, sub=0.4):
    """頂点の色で塗る半透明の殻（オキアミ）"""
    def f(nt, n, l):
        p = _principled(nt)
        at = n.new("ShaderNodeVertexColor"); at.layer_name = attr
        l.new(at.outputs["Color"], p.inputs["Base Color"])
        _set(p, "Roughness", rough); _set(p, "Coat Weight", 0.8)
        _set(p, "Subsurface Weight", sub); _set(p, "Subsurface Radius", (0.003, 0.0015, 0.001))
    return f


def b_clear(col, alpha=0.6, rough=0.2):
    def f(nt, n, l):
        p = _principled(nt)
        _set(p, "Base Color", (*col, 1)); _set(p, "Roughness", rough); _set(p, "Transmission Weight", 0.6); _set(p, "Alpha", alpha)
    return f


def _uv_layers(ob, faces, uvs):
    """面ごとの UV を、頂点の UV から作る。uvs：{名前: (N,2)}"""
    me = ob.data
    for name, uv in uvs.items():
        lay = me.uv_layers.new(name=name)
        k = 0
        for poly in me.polygons:
            for vi in poly.vertices:
                lay.data[k].uv = (float(uv[vi][0]), float(uv[vi][1]))
                k += 1


def build_egi(name, mat, tip=False, hue=0.0):
    """エギ（陸っぱり 3.5号。tip=True でティップラン用の追加シンカー）。頭が +x・上が +y・原点が胴の中心（全長 105mm）。
    戻り値 (親オブジェクト, カンナの針先 24 個, 刺さる所 24 個)（親のローカル座標）"""
    import bpy
    sh = egi_shape()
    v, f, uvs, uvt, wt = egi_body_geo(sh)
    body = _mesh(f"{name}_body", (v, f), mat(f"{name}_cloth", b_egi_cloth(hue)))
    _uv_layers(body, f, {"UVSide": uvs, "UVTop": uvt})
    a = body.data.attributes.new("wt", "FLOAT", "POINT")
    for i, x in enumerate(wt):
        a.data[i].value = float(x)
    parts = [body]
    lead = mat("egi_lead", lambda nt, n, l: (_set(_principled(nt), "Base Color", (0.42, 0.43, 0.45, 1)), _set(_principled(nt), "Metallic", 0.55), _set(_principled(nt), "Roughness", 0.42)))
    parts.append(_mesh(f"{name}_sinker", egi_sinker_geo(sh), lead))
    (mv, mf), (tv, tf), tips, bites = egi_kanna_geo()
    parts.append(_mesh(f"{name}_kanna", (mv, mf), mat("egi_kanna", b_steel((0.8, 0.82, 0.85), 0.2))))
    parts.append(_mesh(f"{name}_tube", (tv, tf), mat("egi_tube", b_clear((0.95, 0.85, 0.72), 0.75, 0.25))))
    # 目（ドーム：金の虹彩と黒い瞳）と、鼻先のアイ
    e = sh["eye"]
    z = (0.5 - e["u"]) * sh["len"]
    wA = _sample(sh["body"]["w"], e["u"])
    for side in (1, -1):
        for r, col, dy in ((e["r"], (0.85, 0.66, 0.2), 0.0), (e["r"] * 0.55, (0.01, 0.01, 0.01), 0.0003)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=r)
            o = bpy.context.object
            o.scale = (1, 1, 0.45)
            o.location = tuple(_kit2local(np.array([side * (wA - 0.0004 + dy), e["y"], z])))
            o.rotation_euler = (math.pi / 2 * side, 0, 0)
            o.data.materials.append(mat(f"egi_eye{len(col)}{col[0]:.2f}", lambda nt, n, l, c=col: (_set(_principled(nt), "Base Color", (*c, 1)), _set(_principled(nt), "Roughness", 0.05), _set(_principled(nt), "Coat Weight", 1.0), _set(_principled(nt), "Metallic", 0.6 if c[0] > 0.5 else 0.0))))
            parts.append(o)
    sk = sh["sinker"]
    zE, yE = (0.5 - sk["u0"]) * sh["len"] + 0.0015, -_sample(sk["bot"], 0.05) * 0.6
    ring = [(0.0022 * math.cos(2 * math.pi * i / 24), yE + 0.0022 * math.sin(2 * math.pi * i / 24), zE) for i in range(25)]
    parts.append(_mesh(f"{name}_eye_ring", (_kit2local(sweep(ring, lambda s: 0.00045, 8, caps=False)[0]), sweep(ring, lambda s: 0.00045, 8, caps=False)[1]), mat("egi_ring", b_steel((0.85, 0.85, 0.87), 0.2))))
    # 羽根（左右。オレンジの半透明の板）
    fe = sh["feather"]
    fl, fh = max(0.015, fe["z0"] - fe["z1"]), max(0.008, fe["y1"] - fe["y0"])
    wR = _sample(sh["body"]["w"], fe["u0"])
    for side in (1, -1):
        pv = [(side * (wR + 0.0006), (fe["y0"] + fe["y1"]) / 2 + fh * 0.12 + dy, fe["z0"] - dz) for dz in (0, fl) for dy in (-fh / 2, fh / 2)]
        fo = _mesh(f"{name}_fin{side}", (_kit2local(np.array(pv)), [(0, 1, 3, 2)]), mat("egi_fin", b_clear((1.0, 0.45, 0.1), 0.55, 0.6)))
        parts.append(fo)
    if tip:
        parts.append(_mesh(f"{name}_tipsinker", egi_tip_sinker_geo(), lead))
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for o in parts:
        o.parent = root
    return root, [tuple(t) for t in tips], [tuple(b) for b in bites]


def build_sabiki_hook(name, mat, skin="hage"):
    """サビキの針1本（アジ針 10号ほど・金・糸の巻き・夜光玉・ハゲ皮 or スキン）。耳が原点、軸は -y、曲がりは +x。戻り値 (親, 針先, 刺さる所)"""
    import bpy
    hv, hf, tip, bite = hook_geo(**SB_HOOK)
    parts = [_mesh(f"{name}_hook", (hv, hf), mat("sb_gold", b_steel((0.83, 0.68, 0.32), 0.16)))]
    parts.append(_mesh(f"{name}_wrap", sweep([(0, -0.0002, 0), (0, -0.003, 0)], lambda s: 0.0006, 10), mat("sb_wrap", b_silicone((0.95, 0.94, 0.9), 0.1))))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.001); b = bpy.context.object; b.location = (0, 0.0013, 0)
    b.data.materials.append(mat("sb_bead", b_clear((0.75, 1.0, 0.55), 0.85, 0.1))); parts.append(b)
    if skin == "skin":
        parts.append(_mesh(f"{name}_skin", sweep([(0, -0.001, 0), (0, -0.01, 0)], lambda s: 0.0009 + 0.0002 * s, 12), mat("sb_skin", b_silicone((1.0, 0.48, 0.66), 0.5))))
    else:   # ハゲ皮：長さ 16mm・幅 3mm、先へ細くなる帯（少しねじれる）
        v = []
        for i in range(13):
            t = i / 12
            w = 0.0015 * (1 - 0.6 * t ** 1.5)
            tw = 0.4 * t
            for sd in (-1, 1):
                v.append((-0.0003 + sd * w * math.cos(tw), -0.0012 - 0.016 * t, 0.0004 + sd * w * math.sin(tw)))
        fcs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(12)]
        parts.append(_mesh(f"{name}_hage", (np.array(v), fcs), mat("sb_hage", lambda nt, n, l: (_set(_principled(nt), "Base Color", (0.93, 0.95, 0.97, 1)), _set(_principled(nt), "Roughness", 0.15), _set(_principled(nt), "Thin Film Thickness", 450.0), _set(_principled(nt), "Subsurface Weight", 0.5)))))
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for o in parts:
        o.parent = root
    return root, tuple(tip), tuple(bite)


def build_fukase(name, mat, hook="gure", bait=True, uki_col=(1.0, 0.42, 0.06)):
    """円すいウキ（親 uki：上の端が原点）と、針＋オキアミ（親 term：針の耳が原点、軸は -y、腹は +x）を作る。戻り値 (uki, term, 針先, 刺さる所)"""
    import bpy
    (bv, bf), (cv, cf) = uki_geo()
    uki = bpy.data.objects.new(f"{name}_uki", None); bpy.context.scene.collection.objects.link(uki)
    for o in (_mesh(f"{name}_uki_body", (bv, bf), mat("fs_uki_body", b_paint((0.08, 0.09, 0.11), 0.15, 0.12, 1.0, False))),
              _mesh(f"{name}_uki_cap", (cv, cf), mat("fs_uki_cap", b_paint(uki_col, 0.0, 0.18, 1.0, True)))):
        o.parent = uki
    hv, hf, tip, bite = hook_geo(**FS_HOOK[hook])
    term = bpy.data.objects.new(f"{name}_term", None); bpy.context.scene.collection.objects.link(term)
    parts = [_mesh(f"{name}_hook", (hv, hf), mat("fs_hook", b_steel((0.2, 0.2, 0.22), 0.18)))]
    if bait:
        ov, of, oc = okiami_geo()
        ob = _mesh(f"{name}_okiami", (ov + np.array([0, -0.0012, 0]), of), mat("fs_okiami", b_vcol("Col")))
        ca = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        for i, c in enumerate(oc):
            ca.data[i].color = (float(c[0]), float(c[1]), float(c[2]), 1.0)
        parts.append(ob)
    for o in parts:
        o.parent = term
    return uki, term, tuple(tip), tuple(bite)


def build_cage(name, mat, kind="pura"):
    """コマセカゴ（"pura"：プラカゴ・紡錘形・窓・調整リング・下にオモリ、"sten"：ステンカゴ・網・ふた・下にオモリ）。中心が原点、上に輪"""
    import bpy
    lead = mat("egi_lead", lambda nt, n, l: (_set(_principled(nt), "Base Color", (0.42, 0.43, 0.45, 1)), _set(_principled(nt), "Metallic", 0.55), _set(_principled(nt), "Roughness", 0.42)))
    steel = mat("rl_steel", b_steel((0.8, 0.82, 0.85), 0.14))
    parts, mm = [], 0.001
    if kind == "sten":
        L = 0.075
        g = _mesh(f"{name}_net", cage_sten_grid(), steel)
        wf = g.modifiers.new("wire", "WIREFRAME"); wf.thickness = 0.0003
        parts.append(g)
        for y in (L / 2 - 4 * mm, -L / 2 + 4 * mm):
            parts.append(_mesh(f"{name}_lid", lathe_geo([(0, y - 4 * mm), (23.1 * mm, y - 4 * mm), (23.1 * mm, y + 4 * mm), (0, y + 4 * mm)]), steel))
        parts.append(_mesh(f"{name}_w", lathe_geo([(0, -L / 2 - 18 * mm), (11 * mm, -L / 2 - 18 * mm), (15 * mm, -L / 2), (0, -L / 2)]), lead))
    else:
        L = 0.09
        parts.append(_mesh(f"{name}_shell", cage_pura_geo(), mat("cage_pura", b_clear((1.0, 0.5, 0.1), 0.7, 0.25))))
        parts.append(_mesh(f"{name}_w", lathe_geo([(r * mm, -L / 2 + 2 * mm + y * mm) for r, y in [(0.5, -18), (8, -16), (10.5, -10), (9, -2), (5, 0)]]), lead))
        for fy in (0.3, -0.3):
            r = 21 * mm * math.sin(math.pi * (0.08 + 0.84 * (fy + 0.5))) ** 0.55
            ring = [(r * math.cos(2 * math.pi * i / 48), fy * L, r * math.sin(2 * math.pi * i / 48)) for i in range(49)]
            parts.append(_mesh(f"{name}_ring", sweep(ring, lambda s: 1.2 * mm, 8, caps=False), mat("cage_ring", b_paint((0.16, 0.42, 0.84), 0.0, 0.3, 0.6, False))))
    ring = [(3 * mm * math.cos(2 * math.pi * i / 24), L / 2 + 4 * mm + 3 * mm * math.sin(2 * math.pi * i / 24), 0) for i in range(25)]
    parts.append(_mesh(f"{name}_eye", sweep(ring, lambda s: 0.6 * mm, 8, caps=False), steel))
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    for o in parts:
        o.parent = root
    return root


# ---------------------------------------------------------------- 確かめ（bpy なし）
if __name__ == "__main__":
    for nm, (v, f, tip, bite) in {"tairaba_hook": hook_geo(**TR["hook"]), "blade_rear": hook_geo(**BLADE_REAR)}.items():
        span = v.max(0) - v.min(0)
        print(f"{nm}: 頂点 {len(v)}・面 {len(f)}・大きさ {np.round(span * 1000, 1)} mm・針先 {np.round(tip * 1000, 1)} mm・刺さる所 {np.round(bite * 1000, 1)} mm")
    v, f, tips, bites = treble_geo(**dict(MINNOW_TREBLE))
    print(f"treble #6: 頂点 {len(v)}・大きさ {np.round((v.max(0) - v.min(0)) * 1000, 1)} mm・針先 3つ")
    for k in range(2):
        v, f, u = tie_geo(TR["tie_len"][k], TR["tie_curl"][k], 1)
        print(f"tie{k}: 頂点 {len(v)}・大きさ {np.round((v.max(0) - v.min(0)) * 1000, 1)} mm")
    for nm, (v, f) in {"minnow": minnow_geo(), "bladejig": bladejig_geo(), "blade": blade_geo()}.items():
        print(f"{nm}: 頂点 {len(v)}・大きさ {np.round((v.max(0) - v.min(0)) * 1000, 1)} mm")
    # 面の番号が頂点の範囲に入っているか
    for nm, (v, f) in {"hook": hook_geo()[:2], "tie": tie_geo()[:2], "minnow": minnow_geo()}.items():
        assert max(max(fc) for fc in f) < len(v), nm
    # 第2段
    sh = egi_shape()
    v, f, uvs, uvt, wt = egi_body_geo(sh)
    print(f"egi body: 頂点 {len(v)}・大きさ {np.round((v.max(0) - v.min(0)) * 1000, 1)} mm・UV の範囲 side {np.round(uvs.min(0), 2)}〜{np.round(uvs.max(0), 2)}")
    (mv, mf), (tv, tf), tips, bites = egi_kanna_geo()
    print(f"egi kanna: 頂点 {len(mv)}・針先 {len(tips)}・針先の半径 {np.round(np.hypot(tips[:, 1] - EGI_KANNA['y'], tips[:, 2]).mean() * 1000, 2)} mm・x {np.round(tips[:, 0].min() * 1000, 1)}〜{np.round(tips[:, 0].max() * 1000, 1)} mm")
    sv, sf = egi_sinker_geo(sh); tv2, tf2 = egi_tip_sinker_geo()
    print(f"egi sinker: 大きさ {np.round((sv.max(0) - sv.min(0)) * 1000, 1)} mm・追加シンカー {np.round((tv2.max(0) - tv2.min(0)) * 1000, 1)} mm")
    (bv, bf), (cv, cf) = uki_geo()
    print(f"uki: 大きさ {np.round((bv.max(0) - bv.min(0)) * 1000, 1)} mm")
    ov, of, oc = okiami_geo()
    print(f"okiami: 頂点 {len(ov)}・大きさ {np.round((ov.max(0) - ov.min(0)) * 1000, 1)} mm・色 {np.round(oc.min(0), 2)}〜{np.round(oc.max(0), 2)}")
    pv, pf = cage_pura_geo(); gv, gf = cage_sten_grid()
    print(f"cage pura: 面 {len(pf)}（窓を抜いた）・大きさ {np.round((pv.max(0) - pv.min(0)) * 1000, 1)} mm／sten 網 {len(gf)} 目")
    for nm, (vv, ff) in {"egi": (v, f), "kanna": (mv, mf), "sinker": (sv, sf), "uki": (bv, bf), "okiami": (ov, of), "pura": (pv, pf), "sten": (gv, gf), "sb_hook": hook_geo(**SB_HOOK)[:2]}.items():
        assert max(max(fc) for fc in ff) < len(vv), nm
    print("ok")
