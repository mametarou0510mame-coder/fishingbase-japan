# ヒラメ（大人の形）の模式図を Blender の中で作る（Fish Kit にヒラメがないため。2026-11-30 cg-hirame-me）。
# 形は main.js の hmMake / hmPut（m=1・e=1）と同じ式。ローカル座標：+X が口、-Y が背、+Z が目のある側（体の左側）＝上。
# opening.py が、場面に PROC_FISH = "hirame" があるときに build(L) を呼ぶ。目は魚の子にする（曲げは頭のあたりではごく小さい）。
import math

import bpy

NU, NV = 72, 32
STAIN = 0.0   # 2026-12-05 cg-houryu：裏（目のない側）の黒いしみ（人が育てた魚の模式図）。opening.py が場面の HIRAME_STAIN を入れる


def sm(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def prof(u):
    k0 = math.sqrt(min(1.0, u / 0.05 + 0.04))
    s = lambda p, q: max(0.0, math.sin(math.pi * min(u, 1.0) ** p)) ** q
    return (0.035 + 0.215 * s(0.9, 0.75)) * k0, (0.010 + 0.028 * s(0.8, 0.8)) * k0


def X(u):
    return 0.5 - 0.8 * u


def fin_d(u):
    return 0.055 * sm(0.06, 0.15, u) * (1 - sm(0.92, 1.0, u))


def fin_v(u):
    return 0.05 * sm(0.28, 0.37, u) * (1 - sm(0.92, 1.0, u))


def P(x, yd, z):
    """(x, 背の向き, 体の右の向き z) → ローカル座標。左側（-z）が +Z（上）、背が -Y"""
    return (x, -yd, -z)


def material(fin=False):
    mt = bpy.data.materials.new("hirame_fin" if fin else "hirame")
    mt.use_nodes = True
    n, l = mt.node_tree.nodes, mt.node_tree.links
    p = n.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 0.45
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep.inputs[0])
    top = n.new("ShaderNodeMapRange")   # 上（目のある側）＝1、裏＝0
    top.inputs[1].default_value, top.inputs[2].default_value = (-1.0, -0.9) if fin else (-0.003, 0.001)   # ひれはいつも表の色（曲げで Z が動いても白くしない）
    l.new(sep.outputs["Z"], top.inputs[0])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 30.0
    nz.inputs["Distortion"].default_value = 0.6
    nz.inputs["Detail"].default_value = 4.0
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    vo = n.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 22.0
    l.new(tc.outputs["Object"], vo.inputs["Vector"])
    spot = n.new("ShaderNodeMapRange")   # 斑点（ボロノイの中心の近く）
    spot.inputs[1].default_value, spot.inputs[2].default_value = 0.12, 0.24
    spot.inputs[3].default_value, spot.inputs[4].default_value = 1.0, 0.0
    l.new(vo.outputs["Distance"], spot.inputs[0])
    mx = n.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    l.new(nz.outputs["Fac"], mx.inputs[0])
    l.new(spot.outputs[0], mx.inputs[1])
    v = n.new("ShaderNodeMath"); v.operation = "MULTIPLY_ADD"   # 0.3 + 0.7 * 模様
    l.new(mx.outputs[0], v.inputs[0])
    v.inputs[1].default_value, v.inputs[2].default_value = 0.7, 0.3
    vt = n.new("ShaderNodeMath"); vt.operation = "MULTIPLY"
    l.new(v.outputs[0], vt.inputs[0])
    l.new(top.outputs[0], vt.inputs[1])
    ramp = n.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.88, 0.87, 0.83, 1)
    cr.elements[1].position, cr.elements[1].color = 1.0, (0.05, 0.035, 0.02, 1)
    for pos, col in ((0.16, (0.88, 0.87, 0.83, 1)), (0.3, (0.52, 0.38, 0.21, 1)), (0.6, (0.34, 0.23, 0.11, 1)), (0.82, (0.12, 0.08, 0.04, 1))):
        e = cr.elements.new(pos)
        e.color = col
    l.new(vt.outputs[0], ramp.inputs[0])
    if STAIN > 0 and not fin:
        # 裏の黒いしみ：大きめのノイズのしきい値 × 裏（1 - top）× STAIN
        n2 = n.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = 7.0
        n2.inputs["Detail"].default_value = 3.0
        n2.inputs["Distortion"].default_value = 0.3
        l.new(tc.outputs["Object"], n2.inputs["Vector"])
        st = n.new("ShaderNodeMapRange")
        st.inputs[1].default_value, st.inputs[2].default_value = 0.56, 0.6
        l.new(n2.outputs["Fac"], st.inputs[0])
        inv = n.new("ShaderNodeMath"); inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        l.new(top.outputs[0], inv.inputs[1])
        m1 = n.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
        l.new(st.outputs[0], m1.inputs[0])
        l.new(inv.outputs[0], m1.inputs[1])
        m2 = n.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
        l.new(m1.outputs[0], m2.inputs[0])
        m2.inputs[1].default_value = 0.93 * STAIN
        mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"
        l.new(m2.outputs[0], mix.inputs["Factor"])
        l.new(ramp.outputs[0], mix.inputs[6])
        mix.inputs[7].default_value = (0.03, 0.025, 0.02, 1)
        l.new(mix.outputs[2], p.inputs["Base Color"])
    else:
        l.new(ramp.outputs[0], p.inputs["Base Color"])
    return mt


def eye_mat(name, col, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = col
    p.inputs["Roughness"].default_value = rough
    return m


def build(L=0.45):
    verts, faces = [], []
    # 体（輪切りの楕円をつないだ筒）
    for i in range(NU + 1):
        u = i / NU
        h, w = prof(u)
        for j in range(NV):
            a = j / NV * 2 * math.pi
            verts.append(P(X(u), h * math.cos(a), w * math.sin(a)))
    for i in range(NU):
        for j in range(NV):
            a, b = i * NV + j, i * NV + (j + 1) % NV
            faces.append((a, b, b + NV, a + NV))
    NFB = len(faces)   # ここから先の面はひれ
    # 背びれ・しりびれ（体のふちから外へ、厚み0の面）
    for sg, fn in ((1, fin_d), (-1, fin_v)):
        base = len(verts)
        for i in range(NU + 1):
            u = i / NU
            h, _ = prof(u)
            f = fn(u)
            verts.append(P(X(u), sg * h * 0.96, 0.0))
            verts.append(P(X(u) - f * 0.25, sg * (h + f), 0.0))
        for i in range(NU):
            a = base + i * 2
            faces.append((a, a + 2, a + 3, a + 1))
    # 尾びれ（扇）
    base = len(verts)
    h1, _ = prof(1.0)
    for i in range(9):
        aa = i / 8
        for j in range(7):
            b = j / 6 * 2 - 1
            x = -0.3 - 0.2 * aa * (1 - 0.04 * abs(b))
            verts.append(P(x, b * (h1 * 0.9 + (0.13 - h1 * 0.9) * aa), 0.0))
    for i in range(8):
        for j in range(6):
            a = base + i * 7 + j
            faces.append((a, a + 7, a + 8, a + 1))
    verts = [(x * L, y * L, z * L) for x, y, z in verts]
    me = bpy.data.meshes.new("hirame")
    me.from_pydata(verts, [], faces)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = True
    ob = bpy.data.objects.new("hirame", me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material())
    me.materials.append(material(True))
    for poly in me.polygons:
        if poly.index >= NFB:
            poly.material_index = 1
    # 目（金色の球と黒いひとみ）。左目は左側に、右目は背のふち近くの左側に（移動のあと）
    mg = eye_mat("eye_gold", (0.30, 0.21, 0.07, 1), 0.25)
    mb = eye_mat("eye_black", (0.01, 0.01, 0.012, 1), 0.08)
    er = 0.025
    ue = 0.14
    h, w = prof(ue)
    for phi in (-(math.pi / 2 - 0.42), -(math.pi / 2 - 0.95)):
        yd = h * math.cos(phi) * 0.82 + 0.03
        z = w * math.sin(phi)
        ny, nz = math.cos(phi) / h, math.sin(phi) / w
        nl = math.hypot(ny, nz)
        ny, nz = ny / nl, nz / nl
        c = (X(ue) - 0.01, yd + ny * er * 0.35, z + nz * er * 0.35)
        cl = P(*c)
        nloc = P(0, ny, nz)
        for r, m, off in ((er, mg, 0.0), (er * 0.72, mb, er * 0.42)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=r * L)
            e = bpy.context.object
            e.location = ((cl[0] + nloc[0] * off) * L, (cl[1] + nloc[1] * off) * L, (cl[2] + nloc[2] * off) * L)
            e.data.materials.append(m)
            bpy.ops.object.shade_smooth()
            e.parent = ob
    return ob
