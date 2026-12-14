# 3DCG 動画の冒頭とサムネイルを Blender（Cycles）で書き出す（2026-11-12 オーナー：冒頭は Blender を共通ルールに）。
#   blender -b -P scripts/cg/blender/opening.py -- --scene jig --range 1 20 --out out/frames
#   blender -b -P scripts/cg/blender/opening.py -- --scene jig --thumb --out out/thumb --samples 160
# 場面は scenes/<scene>.py（動きは時刻 t だけで決まる）。コマを分けて並べて書き出せる。
# 単位はメートル。海底は z=0。魚は Fish Kit（CC0）。魚が海底より下に行かないことを毎コマ記録する。
import bpy, json, math, sys, os, time, importlib.util
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, n=1, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1:i + 1 + n] if n > 1 else argv[i + 1]
    return default

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = arg("--scene", default="tairaba")
spec = importlib.util.spec_from_file_location("scene", os.path.join(HERE, "scenes", SCENE + ".py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
FPS = int(arg("--fps", default="24"))
NF = int(math.ceil(M.SEC * FPS))
THUMB = "--thumb" in argv
if THUMB:
    FRAMES = []
elif arg("--frames"):
    FRAMES = [int(x) for x in arg("--frames").split(",")]
elif arg("--range", 2):
    a, b = arg("--range", 2)
    FRAMES = list(range(int(a), min(int(b), NF) + 1))
else:
    FRAMES = list(range(1, NF + 1))
OUT = arg("--out", default="build/blender/")
SAMPLES = int(arg("--samples", default="64"))
RES = [int(x) for x in arg("--res", 2, default=["1280", "720"])]
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FISH = os.path.join(ROOT, f"scripts/cg/vendor/{getattr(M, 'FISH_DIR', 'fishkit')}/fish/{M.FISH}.glb")   # 2026-12-03 FISH_DIR="fishkit2"（cg-nayami-kakaranai のカワハギ）
os.makedirs(OUT, exist_ok=True)


def sstep(a, b, x):
    x = min(max((x - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


snout, heading, swim, lure_now, cam_target = M.snout, M.heading, M.swim, M.lure_now, M.cam_target
T_BITE = M.T_BITE
ENV = getattr(M, "ENV", "sand")   # "reef"：根（岩礁）と海藻を足す（parts.py）


# ---------------- シーン ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
cy = sc.cycles
cy.device = "CPU"
# GitHub の機械（4コア）で全部使うと、ランナーが応答しなくなって落ちる。1コア残す
sc.render.threads_mode = "FIXED"
sc.render.threads = max((os.cpu_count() or 4) - 1, 1)
cy.samples = SAMPLES
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.02
cy.use_denoising = True
try:
    cy.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
cy.max_bounces = 6
cy.diffuse_bounces = 2
cy.glossy_bounces = 2
cy.transmission_bounces = 2
cy.volume_bounces = 1
cy.transparent_max_bounces = 16
cy.caustics_reflective = False
cy.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = RES
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.render.image_settings.file_format = "PNG"
try:
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
sc.view_settings.exposure = 0.55


def mat(name, build):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    build(nt, nt.nodes, nt.links)
    return m


def principled(nt):
    return nt.nodes.get("Principled BSDF")


# 世界：深い青
world = bpy.data.worlds.new("sea")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.012, 0.05, 0.075, 1)
bg.inputs["Strength"].default_value = 1.0

# 水：散乱（光の筋）と吸収（青くかすむ）
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 6.75))
water = bpy.context.object
water.name = "water"
water.scale = (60, 60, 14.5)


def b_water(nt, n, l):
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    sca = n.new("ShaderNodeVolumeScatter")
    sca.inputs["Color"].default_value = (0.55, 0.85, 0.95, 1)
    sca.inputs["Density"].default_value = 0.055
    sca.inputs["Anisotropy"].default_value = 0.72
    ab = n.new("ShaderNodeVolumeAbsorption")
    ab.inputs["Color"].default_value = (0.22, 0.62, 0.78, 1)
    ab.inputs["Density"].default_value = 0.09
    add = n.new("ShaderNodeAddShader")
    l.new(sca.outputs[0], add.inputs[0])
    l.new(ab.outputs[0], add.inputs[1])
    l.new(add.outputs[0], out.inputs["Volume"])


water.data.materials.append(mat("water", b_water))

# 日光と、水面のゆらぎの影（コースティクスと光の筋になる）
bpy.ops.object.light_add(type="SUN", location=(0, 0, 20))
sun = bpy.context.object
sun.data.energy = 12.0
sun.data.angle = math.radians(0.6)
sun.rotation_euler = (math.radians(12), math.radians(-8), 0)

bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 14.3))
gobo = bpy.context.object
gobo.name = "surface_gobo"
for vis in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
    setattr(gobo, vis, False)

GOBO_W = None


def b_gobo(nt, n, l):
    global GOBO_W
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    tc = n.new("ShaderNodeTexCoord")
    noi = n.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 0.8
    vm = n.new("ShaderNodeVectorMath")
    vm.operation = "MULTIPLY_ADD"
    vm.inputs[1].default_value = (0.25, 0.25, 0.25)
    l.new(noi.outputs["Color"], vm.inputs[0])
    l.new(tc.outputs["Object"], vm.inputs[2])
    l.new(tc.outputs["Object"], noi.inputs["Vector"])
    vor = n.new("ShaderNodeTexVoronoi")
    vor.voronoi_dimensions = "4D"
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 1.8
    l.new(vm.outputs[0], vor.inputs["Vector"])
    GOBO_W = vor.inputs["W"]
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    ramp.color_ramp.elements[1].position = 0.09
    ramp.color_ramp.elements[1].color = (0.75, 0.75, 0.75, 1)
    l.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    big = n.new("ShaderNodeTexNoise")
    big.inputs["Scale"].default_value = 0.22
    big.inputs["Detail"].default_value = 1.0
    l.new(tc.outputs["Object"], big.inputs["Vector"])
    br = n.new("ShaderNodeMapRange")
    br.inputs["From Min"].default_value = 0.42
    br.inputs["From Max"].default_value = 0.6
    br.inputs["To Min"].default_value = 0.55
    br.inputs["To Max"].default_value = 0.0
    l.new(big.outputs["Fac"], br.inputs["Value"])
    mx2 = n.new("ShaderNodeMath")
    mx2.operation = "MAXIMUM"
    mx2.use_clamp = True
    l.new(ramp.outputs["Color"], mx2.inputs[0])
    l.new(br.outputs["Result"], mx2.inputs[1])
    tr = n.new("ShaderNodeBsdfTransparent")
    blk = n.new("ShaderNodeBsdfDiffuse")
    blk.inputs["Color"].default_value = (0, 0, 0, 1)
    mix = n.new("ShaderNodeMixShader")
    l.new(mx2.outputs[0], mix.inputs["Fac"])
    l.new(tr.outputs[0], mix.inputs[1])
    l.new(blk.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], out.inputs["Surface"])


gobo.data.materials.append(mat("gobo", b_gobo))

# 海底：砂（ゆるい起伏と砂紋）
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
sand = bpy.context.object
sand.name = "sand"
sub = sand.modifiers.new("sub", "SUBSURF")
sub.subdivision_type = "SIMPLE"
sub.levels = sub.render_levels = 7
tex = bpy.data.textures.new("dune", "CLOUDS")
tex.noise_scale = 1.6
dis = sand.modifiers.new("disp", "DISPLACE")
dis.texture = tex
dis.strength = getattr(M, "SAND_DISP", 0.06)   # 2026-12-14 小さい魚の場面（cg-kawa-ayu）は起伏を弱く
dis.mid_level = 0.5
sand.location.z = -0.03


def b_sand(nt, n, l):
    p = principled(nt)
    tc = n.new("ShaderNodeTexCoord")
    wav = n.new("ShaderNodeTexWave")
    wav.inputs["Scale"].default_value = 3.2
    wav.inputs["Distortion"].default_value = 6.0
    wav.inputs["Detail"].default_value = 2.0
    l.new(tc.outputs["Object"], wav.inputs["Vector"])
    noi = n.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 140.0
    noi.inputs["Detail"].default_value = 8.0
    l.new(tc.outputs["Object"], noi.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.30, 0.27, 0.20, 1)
    ramp.color_ramp.elements[1].color = (0.62, 0.57, 0.44, 1)
    l.new(noi.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.95
    mx = n.new("ShaderNodeMath")
    mx.operation = "ADD"
    l.new(wav.outputs["Fac"], mx.inputs[0])
    l.new(noi.outputs["Fac"], mx.inputs[1])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.01
    l.new(mx.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])


sand.data.materials.append(mat("sand", b_sand))

# 遠くの岩（魚の通り道からは離す）
def b_rock(nt, n, l):
    p = principled(nt)
    p.inputs["Base Color"].default_value = (0.13, 0.13, 0.11, 1)
    p.inputs["Roughness"].default_value = 0.9
    noi = n.new("ShaderNodeTexNoise")
    noi.inputs["Scale"].default_value = 12
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    l.new(noi.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])


rockm = mat("rock", b_rock)
for i, (x, y, s) in enumerate([] if not getattr(M, "ROCKS", True) else [(3.5, 7.0, 1.1), (6.0, 9.5, 1.6), (5.0, 4.5, 0.7), (9.0, 12.0, 2.0)]):  # 魚の後ろに重ならないよう右奥だけ。2026-12-14 ROCKS=False で岩なし（砂浜の回）
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=s, location=(x, y, s * 0.15))
    r = bpy.context.object
    r.scale = (1.0, 0.8, 0.55)
    t2 = bpy.data.textures.new(f"rk{i}", "VORONOI")
    t2.noise_scale = 0.5
    d2 = r.modifiers.new("d", "DISPLACE")
    d2.texture = t2
    d2.strength = 0.35 * s
    r.data.materials.append(rockm)

# 根（岩礁）と海藻（使い回せる部品。場面に ENV = "reef" と reef_h(x, y) があれば作る）
kelp = None
if ENV == "tetra":   # テトラ（消波ブロック）。場面の TETRA に並べ方を書く（parts.build_tetra）
    import parts
    parts.build_tetra(M.TETRA, mat)
if ENV == "nori":   # 2026-11-24 ノリ養殖の網と垂れる葉（場面に NET_Z）。葉は kelp と同じく毎コマゆらす
    import parts
    kelp = parts.build_nori(M.NET_Z, mat)
if ENV == "fad":   # 2026-11-27 浮魚礁の係留ロープ（場面に FAD_ROPES。parts.build_fad）
    import parts
    parts.build_fad(M.FAD_ROPES, mat)
if ENV == "reef":
    import parts
    parts.REEF_BRIGHT = getattr(M, "REEF_BRIGHT", 1.0)
    parts.build_reef(M.reef_h, mat, step=getattr(M, "REEF_STEP", 0.07), rough=getattr(M, "REEF_ROUGH", 1.0))   # 2026-12-07 REEF_STEP・REEF_ROUGH（cg-nayami-negakari）
    if not getattr(M, "NO_KELP", False):   # 2026-12-05 川（カワドキ）は海藻なし
        kelp = parts.Kelp(parts.kelp_roots(M.reef_h, keep_out=getattr(M, "kelp_keep_out", None)), mat)

# マリンスノー（漂う粒）：点に小さな球を並べる
rng = np.random.default_rng(7)
pts = np.column_stack([rng.uniform(-3, 3, 2600), rng.uniform(-2.5, 3.5, 2600), rng.uniform(0.05, 7.5, 2600)])
me = bpy.data.meshes.new("snowpts")
me.from_pydata([tuple(p) for p in pts], [], [])
snow = bpy.data.objects.new("snow", me)
sc.collection.objects.link(snow)
snow.instance_type = "VERTS"
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.0035)
flake = bpy.context.object
flake.parent = snow


def b_flake(nt, n, l):
    p = principled(nt)
    p.inputs["Base Color"].default_value = (0.8, 0.85, 0.8, 1)
    p.inputs["Roughness"].default_value = 0.6
    p.inputs["Alpha"].default_value = 0.55


flake.data.materials.append(mat("flake", b_flake))

# 魚（Fish Kit、CC0）。ヒーロー1匹と、場面によってはうしろの群れ
# 2026-11-28：Blender 4.2 の glTF 読み込みは、2成分（VEC2）の独自の頂点属性（katakuchi の _JAW）で止まる。
# 読み込む前に、その属性だけを外した一時ファイルを作る（形・色は変わらない。three.js 側は元のファイルのまま）
def _strip_vec2(src):
    import struct, tempfile
    b = open(src, "rb").read()
    L = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + L])
    hit = False
    for m in j.get("meshes", []):
        for pr in m["primitives"]:
            for k in [k for k, v in pr["attributes"].items() if k.startswith("_") and j["accessors"][v]["type"] == "VEC2"]:
                del pr["attributes"][k]
                hit = True
    if not hit:
        return src
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    rest = b[20 + L:]
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + len(rest)) + struct.pack("<II", len(js), 0x4E4F534A) + js + rest
    dst = os.path.join(tempfile.gettempdir(), "fk_" + os.path.basename(src))
    open(dst, "wb").write(out)
    return dst


if getattr(M, "PROC_FISH", None) == "hirame":   # 2026-11-30 Fish Kit にない魚は、ここで形を作る（hirame_mesh.py。cg-hirame-me）
    import hirame_mesh
    hirame_mesh.STAIN = getattr(M, "HIRAME_STAIN", 0.0)   # 2026-12-05 cg-houryu：裏の黒いしみ
    fish = hirame_mesh.build(M.FISH_LEN or 0.45)
else:
    bpy.ops.import_scene.gltf(filepath=_strip_vec2(FISH))
    fish = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
fish.parent = None
fish.rotation_mode = "QUATERNION"
V0 = np.zeros(len(fish.data.vertices) * 3)
fish.data.vertices.foreach_get("co", V0)
V0 = V0.reshape(-1, 3)
if M.FISH_LEN:
    V0 *= M.FISH_LEN / float((V0.max(0) - V0.min(0)).max())
ext = V0.max(0) - V0.min(0)
AX_LEN = int(np.argmax(ext))
AX_SIDE = int(np.argmin(ext))
SNOUT = float(V0[:, AX_LEN].max())
LEN_M = float(ext[AX_LEN])
print("fish extents", ext, "len axis", AX_LEN, "side axis", AX_SIDE, "snout", SNOUT)
for m in fish.data.materials:
    p = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
    if p:
        p.inputs["Roughness"].default_value = 0.32
        try:
            p.inputs["Coat Weight"].default_value = 0.35
            p.inputs["Coat Roughness"].default_value = 0.15
        except KeyError:
            pass

mates = []
for i in range(len(M.SCHOOL)):
    o = fish.copy()
    o.data = fish.data.copy()
    sc.collection.objects.link(o)
    mates.append(o)


# 2026-11-29 ほかの種類の魚（場面に EXTRA = [(id, 長さ, fn(t) → (口先, 向き, (位相, 振れ)))]。cg-neuo-fuyu のカサゴ）
extras_f = []
for _eid, _elen, _efn in getattr(M, "EXTRA", []):
    bpy.ops.import_scene.gltf(filepath=_strip_vec2(os.path.join(ROOT, f"scripts/cg/vendor/fishkit/fish/{_eid}.glb")))
    _eo = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    _eo.parent = None
    _eo.rotation_mode = "QUATERNION"
    _EV = np.zeros(len(_eo.data.vertices) * 3)
    _eo.data.vertices.foreach_get("co", _EV)
    _EV = _EV.reshape(-1, 3)
    _EV *= _elen / float((_EV.max(0) - _EV.min(0)).max())
    _ee = _EV.max(0) - _EV.min(0)
    _axl, _axs = int(np.argmax(_ee)), int(np.argmin(_ee))
    for m in _eo.data.materials:
        p = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if p:
            p.inputs["Roughness"].default_value = 0.4
    extras_f.append((_eo, _EV, _axl, _axs, float(_EV[:, _axl].max()), float(_ee[_axl]), _efn))


def place_extra(t):
    for eo, EV, axl, axs, sn, ln, efn in extras_f:
        nose, d, (cyc, amp) = efn(t)
        s = (sn - EV[:, axl]) / ln
        A = 0.10 + 0.90 * s * s
        V = EV.copy()
        V[:, axs] += ln * amp * A * np.sin(2 * np.pi * (s / 1.05 - cyc))
        eo.data.vertices.foreach_set("co", V.ravel())
        eo.data.update()
        q = d.to_track_quat("X", "Z")
        eo.rotation_quaternion = q
        nv = Vector((0, 0, 0))
        nv[axl] = sn
        eo.location = nose - q @ nv


def bend(ob, cyc, amp, scale=1.0):
    s = (SNOUT - V0[:, AX_LEN]) / LEN_M
    A = 0.10 + 0.90 * s * s
    V = V0 * scale
    V[:, AX_SIDE] += LEN_M * scale * amp * A * np.sin(2 * np.pi * (s / 1.05 - cyc))
    ob.data.vertices.foreach_set("co", V.ravel())
    ob.data.update()


def put(ob, nose_at, d, scale=1.0):
    q = d.to_track_quat("X", "Z")
    ob.rotation_quaternion = q
    nose = Vector((0, 0, 0))
    nose[AX_LEN] = SNOUT * scale
    ob.location = nose_at - q @ nose


def place_fish(t):
    cyc, amp = swim(t)
    bend(fish, cyc, amp)
    put(fish, snout(t), heading(t))
    for i, o in enumerate(mates):
        p, d, (c2, a2), ln = M.school(i, t)
        k = ln / LEN_M
        o.rotation_mode = "QUATERNION"
        bend(o, c2, a2, k)
        put(o, p, d, k)


# タイラバ：ヘッド・スカート・ネクタイ・ハリ・道糸
def b_head(nt, n, l):
    p = principled(nt)
    p.inputs["Base Color"].default_value = (0.85, 0.12, 0.03, 1)
    p.inputs["Metallic"].default_value = 0.5
    p.inputs["Roughness"].default_value = 0.22
    try:
        p.inputs["Coat Weight"].default_value = 1.0
    except KeyError:
        pass


def b_rubber(col, sub=0.4):
    def f(nt, n, l):
        p = principled(nt)
        p.inputs["Base Color"].default_value = col
        p.inputs["Roughness"].default_value = 0.35
        try:
            p.inputs["Subsurface Weight"].default_value = sub
            p.inputs["Subsurface Radius"].default_value = (0.004, 0.002, 0.001)
        except KeyError:
            pass
    return f


def b_line(nt, n, l):
    p = principled(nt)
    p.inputs["Base Color"].default_value = (0.9, 0.85, 0.2, 1)
    try:
        p.inputs["Emission Color"].default_value = (0.9, 0.85, 0.2, 1)
        p.inputs["Emission Strength"].default_value = 0.6
    except KeyError:
        pass


def b_hook(nt, n, l):
    p = principled(nt)
    p.inputs["Base Color"].default_value = (0.15, 0.15, 0.17, 1)
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = 0.25


bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.016)
head = bpy.context.object
if M.LURE != "tairaba":
    head.hide_render = True
bpy.ops.object.shade_smooth()
head.data.materials.append(mat("head", b_head))
for sx in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.0045)
    e = bpy.context.object
    e.scale = (1, 1, 0.35)
    e.parent = head
    e.location = (0.0, sx * 0.0145, 0.003)
    e.rotation_euler = (math.radians(90), 0, 0)
    e.hide_render = M.LURE != "tairaba"
    e.data.materials.append(mat("eye", lambda nt, n, l: (principled(nt).inputs["Base Color"].__setattr__("default_value", (0.95, 0.85, 0.1, 1)), principled(nt).inputs["Roughness"].__setattr__("default_value", 0.15))))

bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.0005, depth=1.0)
line = bpy.context.object
line.data.materials.append(mat("line", b_line))


def make_curve(name, npts, bevel, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel
    cu.bevel_resolution = 2
    cu.resolution_u = 8
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(npts - 1)
    for bp in sp.bezier_points:
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, cu)
    sc.collection.objects.link(ob)
    cu.materials.append(m)
    return ob


NSK = 26
skirt_cols = [(0.95, 0.35, 0.02, 1), (0.85, 0.08, 0.03, 1)]
skm = [mat(f"skirt{i}", b_rubber(c)) for i, c in enumerate(skirt_cols)]
skirt = [make_curve(f"sk{i}", 4, 0.0006, skm[i % 2]) for i in range(NSK if M.LURE == "tairaba" else 0)]


def make_ribbon(name, n, m):
    verts = [(0, 0, 0)] * (n * 2)
    faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    me.materials.append(m)
    sol = ob.modifiers.new("s", "SOLIDIFY")
    sol.thickness = 0.0008
    return ob


NR = 28
tiem = mat("tie", b_rubber((0.9, 0.06, 0.04, 1), 0.5))
ties = [make_ribbon(f"tie{i}", NR, tiem) for i in range(2 if M.LURE == "tairaba" else 0)]
hookm = mat("hook", b_hook)
hooks = [make_curve(f"hook{i}", 4, 0.0007, hookm) for i in range(2 if M.LURE == "tairaba" else 0)]


# 2026-11-29：実物に近いタイラバ（lures.RealTairaba：鉛80g＝直径24mm・スカート40本・カーリーネクタイ・カエシつきの針）。
# 場面に LURE_REAL = True と書いたときだけ使う（書かない場面は今までどおり）。針先は real_tr.hook_tip(k)
real_tr = None
if M.LURE == "tairaba" and getattr(M, "LURE_REAL", False):
    import lures
    real_tr = lures.RealTairaba(mat)
    for o in [head, *head.children, *skirt, *ties, *hooks]:
        o.hide_render = True

sabiki = None
if M.LURE == "sabiki":
    import parts
    sabiki = parts.Sabiki(M.N_HOOK, mat, make_curve, make_ribbon, hookm, line)
    if getattr(M, "SINK_SCALE", 1.0) != 1.0:   # 2026-12-07 オモリを大きく表示（cg-nayami-negakari）
        sabiki.sink.scale = (M.SINK_SCALE,) * 3

# 2026-11-29 cg-komase：実物に近いサビキの針（lures.build_sabiki_hook）・コマセカゴ（lures.build_cage）・カゴの下の幹糸・コマセの粒。
# 場面に SABIKI_REAL = True と hook_frame(j, t)（耳の位置と針の3つの軸）、CAGE と cage(t)、trunk(t)、komase(t)（[(x, y, z, 大きさ)]）を書いたときだけ使う
from mathutils import Matrix
sb_real, cage_ob, trunk_cu, kom = [], None, None, None
if sabiki is not None and getattr(M, "SABIKI_REAL", False):
    import lures
    for i in range(M.N_HOOK):
        root, _tip, _bite = lures.build_sabiki_hook(f"sbr{i}", mat)
        root.rotation_mode = "QUATERNION"
        sb_real.append(root)
    for o in sabiki.hook + sabiki.skin + sabiki.bead:   # 線で描いた簡単な針と皮は出さない
        o.hide_render = True
    if getattr(M, "HIDE_SINK", False):
        sabiki.sink.hide_render = True
    if getattr(M, "CAGE", None):
        cage_ob = lures.build_cage("cage", mat, M.CAGE)
        cage_ob.rotation_mode = "QUATERNION"
    if hasattr(M, "trunk"):
        trunk_cu = make_curve("sb_trunk", 2, 0.00035, sabiki.branch[0].data.materials[0])
# 2026-12-01 cg-nayami-tonari：2本目のサビキ（場面に rig2(t)・hook_frame2(j, t)・cage2(t)・trunk2(t) を書いたときだけ。道糸は line の写し）
sabiki2, sb_real2, cage2_ob, trunk2_cu = None, [], None, None
if sabiki is not None and hasattr(M, "rig2"):
    line2 = line.copy()
    sc.collection.objects.link(line2)
    sabiki2 = parts.Sabiki(M.N_HOOK, mat, make_curve, make_ribbon, hookm, line2)
    if getattr(M, "SABIKI_REAL", False):
        for i in range(M.N_HOOK):
            root, _tip, _bite = lures.build_sabiki_hook(f"sbr2_{i}", mat)
            root.rotation_mode = "QUATERNION"
            sb_real2.append(root)
        for o in sabiki2.hook + sabiki2.skin + sabiki2.bead:
            o.hide_render = True
    if getattr(M, "HIDE_SINK", False):
        sabiki2.sink.hide_render = True
    if getattr(M, "CAGE", None) and hasattr(M, "cage2"):
        cage2_ob = lures.build_cage("cage2", mat, M.CAGE)
        cage2_ob.rotation_mode = "QUATERNION"
    if hasattr(M, "trunk2"):
        trunk2_cu = make_curve("sb_trunk2", 2, 0.00035, sabiki.branch[0].data.materials[0])


if hasattr(M, "komase"):
    def b_komase(nt, n, l):
        p = principled(nt)
        p.inputs["Base Color"].default_value = (0.86, 0.47, 0.33, 1)
        p.inputs["Roughness"].default_value = 0.45
        try:
            p.inputs["Subsurface Weight"].default_value = 0.35
            p.inputs["Subsurface Radius"].default_value = (0.003, 0.0015, 0.001)
        except KeyError:
            pass
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    _ico = bpy.context.object
    KOM_IV = np.array([v.co[:] for v in _ico.data.vertices])
    KOM_IF = [tuple(pl.vertices) for pl in _ico.data.polygons]
    bpy.data.objects.remove(_ico)
    _nv = len(KOM_IV)
    _me = bpy.data.meshes.new("komase")
    _me.from_pydata(np.zeros((M.N_KOMASE * _nv, 3)).tolist(), [], [tuple(i * _nv + f for f in fc) for i in range(M.N_KOMASE) for fc in KOM_IF])
    kom = bpy.data.objects.new("komase", _me)
    sc.collection.objects.link(kom)
    _me.materials.append(mat("komase", b_komase))


# 2026-12-03 cg-nayami-kakaranai：針に付けたエサ（アサリのむき身）。場面に N_BAIT と bait(t)（[(x, y, z, 半径x, 半径y, 半径z, 種類)]）を書いたときだけ。
# 球を N_BAIT 個まとめた1つのメッシュ。種類（mantle・foot・wata・siph）で材質を毎コマ切りかえる
bait_ob, BAIT_KIND = None, {"mantle": 0, "foot": 1, "wata": 2, "siph": 3, "kirimi": 4, "kawa": 5}   # 2026-12-07 kirimi・kawa：身エサ（切り身の身と皮。cg-nayami-negakari）
if hasattr(M, "bait"):
    def _b_bait(col, ss=0.3):
        def f(nt, n, l):
            p = principled(nt)
            p.inputs["Base Color"].default_value = col
            p.inputs["Roughness"].default_value = 0.38
            try:
                p.inputs["Subsurface Weight"].default_value = ss
                p.inputs["Subsurface Radius"].default_value = (0.003, 0.0015, 0.001)
            except KeyError:
                pass
        return f
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
    _ico = bpy.context.object
    BAIT_IV = np.array([v.co[:] for v in _ico.data.vertices])
    BAIT_IF = [tuple(pl.vertices) for pl in _ico.data.polygons]
    bpy.data.objects.remove(_ico)
    _nv, _nf = len(BAIT_IV), len(BAIT_IF)
    _me = bpy.data.meshes.new("bait")
    _me.from_pydata(np.zeros((M.N_BAIT * _nv, 3)).tolist(), [], [tuple(i * _nv + f for f in fc) for i in range(M.N_BAIT) for fc in BAIT_IF])
    for pl in _me.polygons:
        pl.use_smooth = True
    bait_ob = bpy.data.objects.new("bait", _me)
    sc.collection.objects.link(bait_ob)
    for nm, col, ss in (("b_mantle", (0.86, 0.74, 0.58, 1), 0.35), ("b_foot", (0.82, 0.44, 0.2, 1), 0.3), ("b_wata", (0.13, 0.12, 0.05, 1), 0.1), ("b_siph", (0.74, 0.55, 0.34, 1), 0.3), ("b_kirimi", (0.93, 0.84, 0.78, 1), 0.35), ("b_kawa", (0.5, 0.58, 0.66, 1), 0.05)):
        _me.materials.append(mat(nm, _b_bait(col, ss)))


def place_bait(t):
    P = M.bait(t)
    C = np.array([p[:3] for p in P], dtype=float)
    R = np.array([p[3:6] for p in P], dtype=float)
    Vb = C[:, None, :] + BAIT_IV[None, :, :] * R[:, None, :]
    bait_ob.data.vertices.foreach_set("co", Vb.ravel())
    mi = np.repeat(np.array([BAIT_KIND.get(p[6], 0) for p in P], dtype=np.int32), len(BAIT_IF))
    bait_ob.data.polygons.foreach_set("material_index", mi)
    bait_ob.data.update()


def place_komase_rig(t):
    """サビキの針・カゴ・幹糸・コマセの粒を置く（cg-komase）"""
    for j, root in enumerate(sb_real):
        E, x, y, z = M.hook_frame(j, t)
        root.location = E
        root.rotation_quaternion = Matrix((tuple(x), tuple(y), tuple(z))).transposed().to_quaternion()
    if cage_ob is not None:
        c, up = M.cage(t)
        cage_ob.location = c
        cage_ob.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(Vector(tuple(up)))
    if trunk_cu is not None:
        a, b = M.trunk(t)
        bp = trunk_cu.data.splines[0].bezier_points
        bp[0].co, bp[1].co = a, b
    if sabiki2 is not None:
        sabiki2.update(*M.rig2(t), t, getattr(M, "LINE_DIR", None))
        for j, root in enumerate(sb_real2):
            E, x, y, z = M.hook_frame2(j, t)
            root.location = E
            root.rotation_quaternion = Matrix((tuple(x), tuple(y), tuple(z))).transposed().to_quaternion()
        if cage2_ob is not None:
            c, up = M.cage2(t)
            cage2_ob.location = c
            cage2_ob.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(Vector(tuple(up)))
        if trunk2_cu is not None:
            a, b = M.trunk2(t)
            bp = trunk2_cu.data.splines[0].bezier_points
            bp[0].co, bp[1].co = a, b
    if kom is not None:
        P = np.array(M.komase(t), dtype=float)
        Vk = P[:, None, :3] + KOM_IV[None, :, :] * P[:, None, 3:4]
        kom.data.vertices.foreach_set("co", Vk.ravel())
        kom.data.update()


def place_lure(t):
    L = lure_now(t)
    hooked = t >= T_BITE
    if real_tr is not None:
        line.location = L + Vector((0, 0, 0.012)) + Vector((0, 0, 6.0))
        line.scale = (1, 1, 12.0)
        bk = (Vector((0, 0, -1)) * 0.75 + (-heading(t)) * 0.25).normalized() if hooked else Vector((0, 0, -1))
        sd = bk.cross(Vector((1, 0, 0)))
        sd = (sd if sd.length > 1e-3 else bk.cross(Vector((0, 1, 0)))).normalized()
        knot = L + bk * 0.0225
        aim = {0: (snout(t) - knot).normalized()} if hooked and (snout(t) - knot).length > 1e-4 else None
        real_tr.update(L, bk, sd, t, aim=aim, sp=0.05 if hooked else 0.25)
        return
    up = Vector((0, 0, 1))
    if hooked:
        d = heading(t)
        back = (Vector((0, 0, -1)) * 0.75 + (-d) * 0.25).normalized()   # ヘッドから口（ハリ）を通って下へ垂れる
    else:
        back = Vector((0, 0, -1))
    head.location = L
    head.rotation_euler = (0, 0, 0.3 * math.sin(1.4 * t))
    top = L + Vector((0, 0, 0.016))
    line.location = top + up * 6.0
    line.scale = (1, 1, 12.0)
    # 左右・前後の基準
    side = back.cross(Vector((1, 0, 0)))
    if side.length < 1e-3:
        side = back.cross(Vector((0, 1, 0)))
    side.normalize()
    side2 = back.cross(side).normalized()
    knot = L + back * 0.018
    for i, ob in enumerate(skirt):
        th = 2 * math.pi * i / NSK + 0.1 * math.sin(i * 7.3)
        radial = side * math.cos(th) + side2 * math.sin(th)
        ln = 0.075 + 0.012 * math.sin(i * 3.7)
        pts = ob.data.splines[0].bezier_points
        for j, bp in enumerate(pts):
            s = j / (len(pts) - 1)
            w = 0.004 * s * math.sin(2 * math.pi * (3.1 * t - 1.4 * s) + i)
            bp.co = knot + back * (ln * s) + radial * (0.004 + 0.016 * s + w)
    for k, ob in enumerate(ties):
        sgn = -1 if k == 0 else 1
        n = NR
        co = []
        for j in range(n):
            s = j / (n - 1)
            ln = 0.11 + 0.01 * k
            # カーリー：先へ行くほど大きくうねる（水の抵抗で）。波は根元から先へ流れる
            lat = (0.003 + 0.016 * s * s) * math.sin(2 * math.pi * (2.2 * s - 3.4 * t) + k * 1.7)
            curl = 0.010 * sstep(0.75, 1.0, s) * math.sin(2 * math.pi * (5 * s - 3.4 * t))
            c = knot + back * (0.006 + ln * s) + side * (sgn * 0.006 + lat) + side2 * (0.004 * sgn + curl)
            wv = side2 * (0.0042 if s < 0.85 else 0.0042 * (1 - (s - 0.85) / 0.15 * 0.6))
            co += [c - wv, c + wv]
        ob.data.vertices.foreach_set("co", np.array([tuple(v) for v in co]).ravel())
        ob.data.update()
    for k, ob in enumerate(hooks):
        sgn = -1 if k == 0 else 1
        base = knot + back * 0.028 + side * (sgn * 0.004)
        pts = ob.data.splines[0].bezier_points
        shape = [(0, 0), (0.016, 0), (0.022, 0.007), (0.014, 0.010)]
        for j, bp in enumerate(pts):
            a, b = shape[j]
            bp.co = base + back * a + side * (sgn * b)




# メタルジグ（約17cm）：細長く平たい体、背は青・腹は銀のホロ。頭にアシストフック2本
def b_jig(nt, n, l):
    p = principled(nt)
    tc = n.new("ShaderNodeTexCoord")
    sep_ = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sep_.inputs[0])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.40
    ramp.color_ramp.elements[0].color = (0.85, 0.88, 0.92, 1)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (0.05, 0.22, 0.75, 1)
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.012
    mr.inputs["From Max"].default_value = 0.012
    l.new(sep_.outputs["X"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Metallic"].default_value = 1.0
    p.inputs["Roughness"].default_value = 0.12
    vor = n.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 900
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    l.new(vor.outputs["Distance"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])


jigob = None
ahooks = []
WORM = getattr(M, "JIG_MAT", None) == "worm"   # 2026-11-18：ジグの代わりにワーム（テトラ帯の回）
if M.LURE == "jig":
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=24, radius=1.0)
    jigob = bpy.context.object
    bpy.ops.object.shade_smooth()
    # 頭から尾が -Z。頭を原点に：長さ JIG_LEN、幅 2.6cm、厚み 1.4cm
    JW = getattr(M, "JIG_W", 1.0)   # 小さいジグは幅と厚みも細く（ふだんは 1）
    jigob.data.transform(__import__("mathutils").Matrix.Diagonal((0.012 * JW, (0.012 if WORM else 0.007) * JW, M.JIG_LEN / 2, 1.0)))
    jigob.data.transform(__import__("mathutils").Matrix.Translation((0, 0, -M.JIG_LEN / 2)))
    jigob.rotation_mode = "QUATERNION"
    if WORM:   # ワーム（ジグヘッド＋やわらかい胴）：胴はオレンジのゴム、頭に鉛の球
        jigob.data.materials.append(mat("worm", b_rubber((0.95, 0.38, 0.06, 1), 0.5)))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.0085)
        wormhead = bpy.context.object
        bpy.ops.object.shade_smooth()
        wormhead.data.materials.append(mat("wormhead", lambda nt, n, l: (principled(nt).inputs["Base Color"].__setattr__("default_value", (0.32, 0.33, 0.34, 1)), principled(nt).inputs["Metallic"].__setattr__("default_value", 0.7), principled(nt).inputs["Roughness"].__setattr__("default_value", 0.35))))
    else:
        jigob.data.materials.append(mat("jig", b_jig))
    ahooks = [make_curve(f"ahook{i}", 5, 0.0009, hookm) for i in range(2)]
    # 2026-11-13 オーナー指摘（実物の写真）：ジグのアイ → スプリットリング → ソリッドリング。アシストフックは
    # ソリッドリングから短い糸（約3.5cm）＋赤い熱収縮チューブ＋針で垂れる
    def _b_cord(nt, n, l):
        q = principled(nt); q.inputs["Base Color"].default_value = (0.93, 0.91, 0.84, 1); q.inputs["Roughness"].default_value = 0.8

    def _b_tube(nt, n, l):
        q = principled(nt); q.inputs["Base Color"].default_value = (0.7, 0.05, 0.06, 1); q.inputs["Roughness"].default_value = 0.4
    cordm, tubem = mat("cord", _b_cord), mat("tube", _b_tube)
    acords = [make_curve(f"acord{i}", 3, 0.0007, cordm) for i in range(2)]
    atubes = [make_curve(f"atube{i}", 2, 0.0019, tubem) for i in range(2)]
    arings = []
    for rr, rm in ((0.0045, 0.0006), (0.004, 0.0009)):  # スプリットリング・ソリッドリング
        bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=rm, major_segments=24, minor_segments=8)
        o = bpy.context.object
        o.rotation_mode = "QUATERNION"
        o.data.materials.append(hookm)
        arings.append(o)


# 2026-12-07 cg-fune-sawara：場面に JIG_BLADE = True と書いたときだけ、ジグをブレードジグの模型（lures.build_static("bladejig")：
# 低重心の胴・お尻にブレードと針。頭が +x、原点が胴の中心）に差しかえる。前のリングとアシストフックはそのまま使う
bj_root = None
# 2026-12-13 cg-fune-ito：JIG_KIND = "tenya" でテンヤ（lures.build_static("tenya")。原点＝オモリの頭、針は後ろ）。JIG_CENTER＝糸の結び目から模型の原点までの長さ
JIG_KIND = getattr(M, "JIG_KIND", "bladejig" if getattr(M, "JIG_BLADE", False) else None)
JIG_CENTER = getattr(M, "JIG_CENTER", 0.024)
JIG_UP = "Y" if JIG_KIND == "tenya" else "Z"   # テンヤは水平の姿勢で、針の曲がり（模型の +y）を上に向ける（2026-12-13 オーナー）
if M.LURE == "jig" and JIG_KIND:
    import lures
    bj_root, _bj_tips = lures.build_static("bjig", JIG_KIND, mat, (0.17, 0.71, 0.36))
    bj_root.rotation_mode = "QUATERNION"
    bj_blade = [o for o in bj_root.children if o.name.startswith("bjig_blade")]
    jigob.hide_render = True
# 2026-12-13 cg-fune-ito 案3：もう1つの仕掛け（隣の人のテンヤなど）。場面に lure2(t) → (位置, 頭から尾への向き) があれば、同じ模型をもう1つ置く。糸は LINE_DIR の向き
bj2_root, line2 = None, None
if bj_root is not None and hasattr(M, "lure2"):
    bj2_root, _ = lures.build_static("bjig2", JIG_KIND, mat, (0.17, 0.71, 0.36))
    bj2_root.rotation_mode = "QUATERNION"
    line2 = line.copy()
    bpy.context.scene.collection.objects.link(line2)


def place_jig(t):
    if bj2_root is not None:
        p2, ax2 = M.lure2(t)
        bj2_root.location = p2 + ax2 * JIG_CENTER
        bj2_root.rotation_quaternion = (-ax2).to_track_quat("X", JIG_UP)
        ld2 = Vector(getattr(M, "LINE_DIR", (0, 0, 1))).normalized()
        line2.rotation_mode = "QUATERNION"
        line2.rotation_quaternion = ld2.to_track_quat("Z", "Y")
        line2.location = p2 + ld2 * 6.0
        line2.scale = (1, 1, 12.0)
    J = lure_now(t)
    ax = M.lure_axis(t)
    if bj_root is not None and hasattr(M, "bj_mouth") and M.bj_mouth(t) is not None:
        # くわえたあと：お尻の針先（_bj_tips[0]）が魚の口の角（M.bj_mouth）にくるように、ジグ全体をずらす
        q = (-ax).to_track_quat("X", JIG_UP)
        tip_w = J + ax * JIG_CENTER + q @ Vector(_bj_tips[0])
        J = J + (M.bj_mouth(t) - tip_w)
    jigob.location = J
    jigob.rotation_quaternion = (-ax).to_track_quat("Z", "Y")
    if bj_root is not None:
        bj_root.location = J + ax * JIG_CENTER
        bj_root.rotation_quaternion = (-ax).to_track_quat("X", JIG_UP)
        for o in bj_blade:   # ブレードは胴の軸のまわりに回る
            o.rotation_mode = "XYZ"
            o.rotation_euler = (28.0 * t, 0.0, 0.0)
    ld = getattr(M, "LINE_DIR", None)   # 糸の向き（サーフは岸の竿先へ、ほぼ横）。ふだんは真上
    if ld:
        ld = Vector(ld).normalized()
        line.rotation_mode = "QUATERNION"
        line.rotation_quaternion = ld.to_track_quat("Z", "Y")
        line.location = J + ld * 6.0
    else:
        line.location = J + Vector((0, 0, 6.0))
    line.scale = (1, 1, 12.0)
    if WORM:   # ワーム：頭の鉛から糸。リングとアシストフックは使わない（ハリは胴の中）
        wormhead.location = J + ax * 0.004
        for o in arings + ahooks + acords + atubes:
            o.hide_render = True
        if ld:
            line.location = J + ld * 6.0
        return
    if JIG_KIND == "tenya":   # テンヤ：リングとアシストフックは使わない（糸はオモリの頭に結ぶ）
        for o in arings + ahooks + acords + atubes:
            o.hide_render = True
        return
    side = ax.cross(Vector((0, 0, 1)))
    if side.length < 1e-3:
        side = Vector((1, 0, 0))
    side.normalize()
    # リング：頭の前にスプリットリング、その先にソリッドリング（道糸とアシストフックをつなぐ）
    RS, RD = J - ax * 0.006, J - ax * 0.0125
    arings[0].location = RS
    arings[0].rotation_quaternion = Vector((0, 0, 1)).to_track_quat("Z", "Y")
    arings[1].location = RD
    arings[1].rotation_quaternion = side.to_track_quat("Z", "Y")
    line.location = RD + Vector((0, 0, 6.0))
    # 垂れる向き：真下 0.65 ＋ 尾の側 0.35（水に流される）
    dn = (Vector((0, 0, -1)) * 0.65 + ax * 0.35).normalized()
    back = (ax - dn * ax.dot(dn))
    back = back.normalized() if back.length > 1e-4 else side
    for k, ob in enumerate(ahooks):
        sgn = -1 if k == 0 else 1
        sw = side * (sgn * 0.002 + 0.003 * math.sin(2 * math.pi * 2.3 * t + k))
        C0 = RD + dn * 0.003
        C1 = RD + dn * 0.034 + sw
        cp = acords[k].data.splines[0].bezier_points
        for j, q in enumerate([C0, C0.lerp(C1, 0.5) + sw * 0.5, C1]):
            cp[j].co = q
        tp = atubes[k].data.splines[0].bezier_points
        tp[0].co, tp[1].co = C1 - dn * 0.002, C1 + dn * 0.009
        # 針：チューブの中から軸がまっすぐ下へ、曲がって針先が上を向く
        S = C1 + dn * 0.006
        f = back * sgn
        shape = [S, S + dn * 0.018, S + dn * 0.025 + f * 0.004, S + dn * 0.021 + f * 0.0085, S + dn * 0.012 + f * 0.009]
        pts = ob.data.splines[0].bezier_points
        for j, bp in enumerate(pts):
            bp.co = shape[j]


# 2026-11-29 夜と常夜灯（場面に NIGHT＝0〜1、LAMPS＝[(x, y, z, 強さW, 広がり度)]。真下へ向けたスポットライトが水の散乱で光の筋になる）
NIGHT = getattr(M, "NIGHT", 0.0)
if NIGHT > 0:
    sun.data.energy *= (1.0 - 0.93 * NIGHT)
    bg.inputs["Strength"].default_value = 1.0 - 0.85 * NIGHT
    for nd in water.data.materials[0].node_tree.nodes:
        if nd.type == "VOLUME_ABSORPTION":
            nd.inputs["Color"].default_value = (0.10, 0.30, 0.50, 1)
# 2026-12-05 川（カワドキ）：水の色を場面の WATER_COLOR＝（散乱, 吸収）で変える
if getattr(M, "WATER_COLOR", None):
    _sc, _ab = M.WATER_COLOR
    for nd in water.data.materials[0].node_tree.nodes:
        if nd.type == "VOLUME_SCATTER":
            nd.inputs["Color"].default_value = (*_sc, 1)
        if nd.type == "VOLUME_ABSORPTION":
            nd.inputs["Color"].default_value = (*_ab, 1)
for _lx, _ly, _lz, _le, _ldeg in getattr(M, "LAMPS", []):
    bpy.ops.object.light_add(type="SPOT", location=(_lx, _ly, _lz))
    _lp = bpy.context.object
    _lp.data.energy = _le
    _lp.data.color = (1.0, 0.88, 0.66)
    _lp.data.spot_size = math.radians(_ldeg)
    _lp.data.spot_blend = 0.45
    _lp.data.shadow_soft_size = 0.2
    _lp.rotation_euler = (0, 0, 0)   # スポットは -Z（真下）を向く

# 2026-11-29 エサの小さなエビ（場面に prey(t) → (頭の位置, 向き) か None＝食べられた後）。オキアミほどの大きさ（約4cm）
prey_parts = []
if hasattr(M, "prey"):
    def _b_prey(nt, n, l):
        q = principled(nt)
        q.inputs["Base Color"].default_value = (0.95, 0.45, 0.32, 1)
        q.inputs["Roughness"].default_value = 0.35
        try:
            q.inputs["Subsurface Weight"].default_value = 0.5
            q.inputs["Subsurface Radius"].default_value = (0.004, 0.002, 0.001)
        except KeyError:
            pass
    _pm = mat("prey", _b_prey)
    _pe = mat("prey_eye", lambda nt, n, l: principled(nt).inputs["Base Color"].__setattr__("default_value", (0.01, 0.01, 0.01, 1)))
    prey_ob = bpy.data.objects.new("prey", None)
    sc.collection.objects.link(prey_ob)
    prey_ob.rotation_mode = "QUATERNION"
    for i in range(7):   # 頭（+x）から尾へ、少しずつ細く・下へ丸まる体の節
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.0)
        o = bpy.context.object
        r = 0.0034 * (1.0 - 0.09 * i)
        o.scale = (0.0042, r, r * 1.1)
        o.location = (-0.0055 * i, 0, -0.00035 * i * i)
        bpy.ops.object.shade_smooth()
        o.data.materials.append(_pm)
        o.parent = prey_ob
        prey_parts.append(o)
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.004, depth=0.007)   # 尾の扇
    o = bpy.context.object
    o.rotation_euler = (0, math.radians(-90), 0)
    o.scale = (1, 1.0, 0.35)
    o.location = (-0.038, 0, -0.012)
    o.data.materials.append(_pm)
    o.parent = prey_ob
    prey_parts.append(o)
    for sy in (-1, 1):   # 目と触角
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.0012)
        o = bpy.context.object
        o.location = (0.004, sy * 0.0026, 0.0012)
        o.data.materials.append(_pe)
        o.parent = prey_ob
        prey_parts.append(o)
        bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=0.00018, depth=0.03)
        o = bpy.context.object
        o.rotation_euler = (math.radians(90 + sy * 20), math.radians(70), 0)
        o.location = (0.017, sy * 0.005, 0.003)
        o.data.materials.append(_pm)
        o.parent = prey_ob
        prey_parts.append(o)


def place_prey(t):
    if not prey_parts:
        return
    r = M.prey(t)
    for o in prey_parts:
        o.hide_render = r is None
    if r is not None:
        prey_ob.location = r[0]
        prey_ob.rotation_quaternion = r[1].normalized().to_track_quat("X", "Z")


# カメラ（横から少し見上げる）。ピントは魚の口先
cam_d = bpy.data.cameras.new("cam")
cam_d.lens = M.LENS
cam_d.clip_start = getattr(M, "CLIP_START", 0.1)   # 2026-12-14 小さい魚に寄る場面（cg-kawa-ayu、カメラまで 5〜10cm）は近くを切らないように小さく
cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = getattr(M, "FSTOP", 2.2)   # 2026-12-07 場面の FSTOP（ぼけを弱く）
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam


CAM_K = 1.0   # サムネイルでは場面ごとに少し引く（THUMB_K）


def place_cam(t):
    C = cam_target(t)
    # 魚とタイラバが離れているときは引いて、両方が入るようにする
    sep = sum(M.sep(t + (i - 4) * 0.08) for i in range(9)) / 9
    k = min(1.0 + 0.55 * sep, getattr(M, "CAM_KMAX", 2.4)) * CAM_K
    P = C + Vector(M.CAM_OFF) * k
    P.z = max(P.z, 0.14)
    if ENV == "reef":
        P.z = max(P.z, M.reef_h(P.x, P.y) + 0.3)   # カメラが岩にもぐらないように
    cam.location = P
    cam.rotation_euler = (C - P).to_track_quat("-Z", "Y").to_euler()
    cam_d.dof.focus_distance = (M.focus(t) - P).length


# 2026-12-05 時刻で変わる明るさ（場面に light(t, thumb) → (太陽の倍率, 空の倍率, 太陽の色)。cg-nayami-asamazume：明け方 → 昼）
SUN_E0, BG_S0 = sun.data.energy, bg.inputs["Strength"].default_value
LIGHT_THUMB = False


def place_light(t):
    if not hasattr(M, "light"):
        return
    ks, kb, col = M.light(t, LIGHT_THUMB)
    sun.data.energy = SUN_E0 * ks
    sun.data.color = col
    bg.inputs["Strength"].default_value = BG_S0 * kb


def place_all(t):
    GOBO_W.default_value = 0.55 * t
    place_light(t)
    snow.location = (0.004 * t, 0.002 * t, -0.012 * t)
    place_fish(t)
    place_extra(t)
    place_prey(t)
    if kelp:
        kelp.update(t)
    if M.LURE == "tairaba":
        place_lure(t)
    elif M.LURE == "sabiki":
        sabiki.update(*M.rig(t), t, getattr(M, "LINE_DIR", None))
        place_komase_rig(t)
        if bait_ob is not None:
            place_bait(t)
    elif M.LURE == "none":   # 2026-11-20 仕掛けなし（魚の群れだけの場面。cg-iwashi）
        line.hide_render = True
    else:
        place_jig(t)
    place_cam(t)


# ---------------- 書き出し ----------------
def clearance():
    bpy.context.view_layer.update()   # 位置を入れた直後は matrix_world が古いので、先に更新する
    if ENV == "reef":
        # 根のある場面：魚の頂点（4つおき）ごとに、その真下の根の高さとのすきまを見る
        g = 99.0
        for o in [fish] + mates + [e[0] for e in extras_f]:
            mw = o.matrix_world
            for v in list(o.data.vertices)[::4]:
                w = mw @ v.co
                g = min(g, w.z - M.reef_h(w.x, w.y))
        return g
    zs = [min((o.matrix_world @ v.co).z for v in o.data.vertices) for o in [fish] + mates + [e[0] for e in extras_f]]
    return min(zs)


if THUMB:
    # サムネイル：魚を右寄せ（左に文字を置く）。高めの画質で1枚
    t = M.T_THUMB
    CAM_K = getattr(M, "THUMB_K", 1.0)
    sc.frame_set(int(t * FPS) + 1)
    LIGHT_THUMB = True
    place_all(t)
    LIGHT_THUMB = False
    cam_d.shift_x = getattr(M, "THUMB_SHIFT", -0.17)
    cam_d.dof.aperture_fstop = getattr(M, "THUMB_FSTOP", cam_d.dof.aperture_fstop)   # 2026-12-14 寄りすぎてピントが浅い場面（cg-kawa-ayu）はサムネだけ絞る
    z = clearance()
    t0 = time.time()
    sc.render.filepath = os.path.join(OUT, "thumb.png")
    bpy.ops.render.render(write_still=True)
    print(f"thumb t={t:.2f}s {time.time() - t0:.1f}s fishzmin={z:.3f}", flush=True)
clr = []
for f in FRAMES:
    t = (f - 1) / FPS
    sc.frame_set(f)
    place_all(t)
    zmin = clearance()   # 魚の下端と海底のすきま（埋まっていないか）
    clr.append(zmin)
    t0 = time.time()
    sc.render.filepath = os.path.join(OUT, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"frame {f} t={t:.2f}s {time.time() - t0:.1f}s fishzmin={zmin:.3f}", flush=True)
    with open(os.path.join(OUT, f"timing-{FRAMES[0]:04d}.txt"), "a") as fp:
        fp.write(f"{f}\t{time.time() - t0:.1f}\t{zmin:.3f}\n")
if clr:
    print("min fish clearance over frames:", min(clr))
