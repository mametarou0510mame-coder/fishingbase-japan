# 3つのルアーの模型（参考画像から輪郭を測った。頭が +x・上が +y・右の面が +z、単位はメートル）
# 塗りは numpy で描く（写真は貼らない）。build(kind, wrap) → dict(L, eye＝糸を結ぶ点, parts, swing)
import bpy, math, numpy as np
from lures import sweep, treble_geo, hook_geo, _mesh
from mathutils import Matrix, Vector
rng = np.random.default_rng(11)
W, H = 2048, 512                                   # 塗りの大きさ（横＝全長、縦＝HW の高さ）
# 輪郭：参考画像の画素（頭の先から尾へ x, 背 y, 腹 y）
OUT = {
 "jig": dict(L=.097, x0=75, x1=764, yc=258, T=.0128,
    top=[(75,234),(82,231),(100,226),(130,215),(170,205),(220,196),(300,187),(400,184),(500,187),(600,195),(700,208),(764,218)],
    bot=[(75,246),(82,262),(92,283),(104,300),(130,309),(180,317),(265,323),(400,328),(500,323),(600,310),(700,288),(750,273),(764,266)]),
 "minnow": dict(L=.125, x0=213, x1=1200, yc=96, T=.0162,
    top=[(213,104),(220,97),(232,91),(250,82),(300,62),(350,45),(400,32),(450,20),(500,12),(560,5),(650,1),(750,3),(850,12),(950,26),(1050,44),(1150,66),(1192,77),(1200,86)],
    bot=[(213,108),(222,120),(240,137),(265,151),(300,153),(400,154),(500,156),(700,157),(850,155),(900,151),(1000,140),(1100,131),(1190,128),(1200,118)]),
 "pencil": dict(L=.160, x0=55, x1=1150, yc=108, T=.0262,
    top=[(55,112),(62,100),(75,85),(100,68),(130,48),(170,33),(220,20),(300,8),(400,2),(500,3),(600,9),(700,20),(800,32),(900,46),(1000,60),(1080,76),(1125,92),(1145,106),(1150,118)],
    bot=[(55,118),(64,131),(80,145),(110,165),(150,180),(200,189),(300,196),(400,196),(500,190),(600,183),(700,175),(800,167),(900,160),(1000,156),(1080,153),(1125,150),(1145,140),(1150,128)]),
}
def prof(k):
    o = OUT[k]; s = o["L"]/(o["x1"]-o["x0"]); from numpy import interp
    def c(p, x): a = np.array(p, float); return -(interp(x, a[:, 0], a[:, 1])-o["yc"])*s
    def g(u):                                      # u＝頭の先から 0〜1 → 上端, 下端（m）
        x = o["x0"]+np.asarray(u)*(o["x1"]-o["x0"]); w = np.minimum(16, np.minimum(x-o["x0"], o["x1"]-x)*.6+1.5); r = lambda p: np.mean([c(p, np.clip(x+d*w, o["x0"], o["x1"])) for d in (-1, -.66, -.33, 0, .33, .66, 1)], 0)
        return r(o["top"]), r(o["bot"])
    return g, s
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def lerp(a, b, m): return a*(1-m[..., None])+np.asarray(b)*m[..., None]
def hsv(h): return np.clip(np.abs((h[..., None]*6+np.array([0, 4, 2])) % 6-3)-1, 0, 1)
class Skin:
    """横から見た塗り。U＝頭から 0〜1、Q＝腹 -1〜背 +1（輪郭の中の割合）、X,Y＝m"""
    def __init__(s, k):
        g, s.px = prof(k); s.L = OUT[k]["L"]; s.HW = s.L*H/W; s.U = np.tile((np.arange(W)+.5)/W, (H, 1)); y = ((np.arange(H)+.5)/H-.5)*s.HW; s.Y = np.tile(y[:, None], (1, W))
        t, b = g(s.U[0]); s.t, s.b = t, b; s.Q = np.clip((s.Y-(t+b)/2)/np.maximum((t-b)/2, 1e-5), -1.3, 1.3); s.X = s.U*s.L
        s.col = np.zeros((H, W, 3)); s.holo = np.zeros((H, W)); s.ph = np.zeros((H, W)); s.h = np.zeros((H, W)); s.rg = np.full((H, W), .2); s.o = OUT[k]
    def at(s, x, y): return (x-s.o["x0"])*s.px, -(y-s.o["yc"])*s.px     # 画像の画素 → m（X は頭から）
    def ramp(s, stops, v): 
        q = [a for a, _ in stops]; c = np.array([c for _, c in stops]); return np.stack([np.interp(v, q, c[:, i]) for i in range(3)], -1)
    def line(s, pts, w, d, col=None, k=.8):
        """みぞ（エラぶたの線）。pts は画像の画素"""
        P = np.array([s.at(*p) for p in pts]); 
        tt = np.linspace(0, len(P)-1, 90); i = np.clip(tt.astype(int), 0, len(P)-2); f = (tt-i)[:, None]
        p0, p1, p2, p3 = P[np.maximum(i-1, 0)], P[i], P[i+1], P[np.minimum(i+2, len(P)-1)]
        C = .5*(2*p1+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3); D = np.full((H, W), 9.)
        for c in C: D = np.minimum(D, (s.X-c[0])**2+(s.Y-c[1])**2)
        m = np.exp(-D/w**2); s.h -= d*m
        if col is not None: s.col = lerp(s.col, col, m*k); s.holo *= 1-m*k
        return C
    def images(s, name):
        def im(n, a, cs):
            i = bpy.data.images.new(n, W, H, float_buffer=(cs != "sRGB")); i.colorspace_settings.name = cs
            i.pixels.foreach_set(np.concatenate([np.clip(a, 0, 1), np.ones((H, W, 1))], -1).astype(np.float32).ravel()); i.pack(); return i
        # 塗りの数字は「見た目の色」（sRGB）で書く
        return im(name+"c", s.col, "sRGB"), im(name+"d", np.stack([s.holo, s.ph, np.clip(s.h*.5+.5, 0, 1)], -1), "Non-Color"), im(name+"r", np.repeat(s.rg[..., None], 3, -1), "Non-Color")
def skin_mat(name, sk, wrap, bump=.0004, metal=.85, hk=(1.7, 2.6), sat=.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n, l = nt.nodes, nt.links; p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    C, D, R = sk.images(name); uv = n.new("ShaderNodeUVMap"); uv.uv_map = "uv"; T = []
    for i in (C, D, R): t = n.new("ShaderNodeTexImage"); t.image = i; t.extension = "EXTEND"; l.new(uv.outputs[0], t.inputs[0]); T.append(t)
    sp = n.new("ShaderNodeSeparateColor"); l.new(T[1].outputs[0], sp.inputs[0])
    # ホロ：見る角度で色相が流れる
    g = n.new("ShaderNodeNewGeometry"); vt = n.new("ShaderNodeVectorTransform"); vt.vector_type = "VECTOR"; vt.convert_from = "WORLD"; vt.convert_to = "OBJECT"; l.new(g.outputs["Incoming"], vt.inputs[0])
    dt = n.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = (hk[0], hk[1], 0); l.new(vt.outputs[0], dt.inputs[0])
    ad = n.new("ShaderNodeMath"); l.new(sp.outputs[1], ad.inputs[0]); l.new(dt.outputs["Value"], ad.inputs[1]); fr = n.new("ShaderNodeMath"); fr.operation = "FRACT"; l.new(ad.outputs[0], fr.inputs[0])
    hs = n.new("ShaderNodeCombineColor"); hs.mode = "HSV"; hs.inputs[1].default_value = sat; hs.inputs[2].default_value = 1; l.new(fr.outputs[0], hs.inputs[0])
    mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(sp.outputs[0], mx.inputs["Factor"]); l.new(T[0].outputs[0], mx.inputs[6]); l.new(hs.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], p.inputs["Base Color"])
    b = n.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 1; b.inputs["Distance"].default_value = bump; l.new(sp.outputs[2], b.inputs["Height"]); l.new(b.outputs[0], p.inputs["Normal"])
    l.new(T[2].outputs[0], p.inputs["Roughness"]); p.inputs["Metallic"].default_value = metal; p.inputs["Coat Weight"].default_value = 1; p.inputs["Coat Roughness"].default_value = .03
    return wrap(m)
def uvmesh(name, V, F, UV, mats, mi=None):
    o = _mesh(name, (np.array(V), F), mats[0]); me = o.data; [me.materials.append(x) for x in mats[1:]]
    if mi is not None: me.polygons.foreach_set("material_index", mi)
    u = me.uv_layers.new(name="uv"); vi = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", vi); u.data.foreach_set("uv", np.array(UV)[vi].astype(np.float32).ravel())
    return o
def simple(name, wrap, col, metal=0, rough=.4, coat=0, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Metallic"].default_value = metal; p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat
    for a, v in k.items(): p.inputs[a.replace("_", " ")].default_value = v
    return wrap(m)
def tube(name, pts, r, m): return _mesh(name, sweep(pts, lambda q: r, 12), m)
def loop(name, c, R, r, m, plane="xy", el=1.):
    a = np.linspace(0, 2*math.pi, 41); z = 0*a; p = {"xy": (el*np.cos(a), np.sin(a), z), "xz": (el*np.cos(a), z, np.sin(a)), "yz": (z, np.cos(a), np.sin(a))}[plane]; return tube(name, np.array(c)+R*np.stack(p, -1), r, m)
def build(k, wrap=lambda m: m):
    L = OUT[k]["L"]; s = OUT[k]["L"]/(OUT[k]["x1"]-OUT[k]["x0"]); parts = []; swing = []
    steel = simple("steel", wrap, (.80, .81, .83), 1, .13); tin = simple("tin", wrap, (.72, .73, .75), 1, .24)
    P = lambda x, y, z=0.: (L/2-(x-OUT[k]["x0"])*s, -(y-OUT[k]["yc"])*s, z)     # 画像の画素 → 模型の座標
    sc = bpy.context.scene
    def piv(p, tail=False):
        e = bpy.data.objects.new("sw", None); sc.collection.objects.link(e); e.location = p; swing.append((e, tail)); return e
    def treble(p, length, gap, wire, R, tail=False):
        """スプリットリング（2重巻き）＋太軸トレブル"""
        e = piv(p, tail); 
        for d in (-1, 1): r = loop("sr", (0, -R*.80, d*wire*.32), R, wire*.33, steel, "xy"); r.parent = e
        v, f, _, _ = treble_geo(length=length, gap=gap, wire=wire, pt=length*.36, eye_r=wire*1.25); a = math.radians(35); v = np.array(v); v = np.stack([v[:, 0]*math.cos(a)+v[:, 2]*math.sin(a), v[:, 1], -v[:, 0]*math.sin(a)+v[:, 2]*math.cos(a)], -1)
        o = _mesh("tr", (v+np.array([0, -R*1.75-wire*1.2, 0]), f), tin); o.parent = e
    g, _ = prof(k); sk = Skin(k); U, Q, X, Y = sk.U, sk.Q, sk.X, sk.Y
    nu = 220; us = .5-.5*np.cos(np.linspace(0, math.pi, nu)); us = .5*us+.5*np.linspace(0, 1, nu)
    if k == "jig":
        # ---- 表：丸くふくらむ面＋頭のエラぶたの段。裏：頭がわは2枚の斜面、尾がわは平らな面
        nq = 49; qs = np.sin(np.linspace(-1, 1, nq)*math.pi/2); T = OUT[k]["T"]; V = []; UV = []; F = []; mi = []
        def tz(u): return np.minimum(1, (.42+.58*ss(0, .22, u)))*(1-.35*ss(.62, 1, u))
        def face(sd, u, q):
            e = (1-abs(q)**2.3)**.55 if abs(q) < 1 else 0
            if sd < 0: return -(.56*T*tz(u)*e+.0004)
            roof = 1.0-.80*abs(q+.04); flat = 1.02-.72*ss(.40, .86, u); m_ = -math.log(math.exp(-26*roof)+math.exp(-26*flat))/26
            return .46*T*(.42+.58*ss(0, .22, u))*min(m_, 1.4*e)+.0004
        for sd in (1, -1):
            for u in us:
                t, b = g(u); yc, h = (t+b)/2, (t-b)/2
                for q in qs:
                    z = face(sd, u, q)
                    if abs(q) == 1: z = .0004*sd
                    V.append((L/2-u*L, yc+q*h, z)); UV.append((u, (yc+q*h)/sk.HW+.5))
        n1 = nu*nq
        for sd in (0, 1):
            for i in range(nu-1):
                for j in range(nq-1):
                    a = sd*n1+i*nq+j; f = (a, a+1, a+nq+1, a+nq); F.append(f if sd else f[::-1]); mi.append(1-sd)
        for j0 in (0, nq-1):
            for i in range(nu-1): a = i*nq+j0; f = (a, a+nq, a+n1+nq, a+n1); F.append(f if j0 else f[::-1]); mi.append(0)
        for i0 in (0, nu-1):
            for j in range(nq-1): a = i0*nq+j; f = (a, a+1, a+n1+1, a+n1); F.append(f if i0 else f[::-1]); mi.append(0)
        BLUE, CY, SIL, PK = (.06, .42, .64), (.42, .74, .84), (.93, .94, .96), (.95, .38, .74)
        def scales(sk, cx=.00305, cy=.00285, dark=None):
            jj = np.floor(Y/cy); xx = X/cx; ii = np.floor(xx); a, b = xx-ii-.5, Y/cy-jj-.5; r2 = (a*a+b*b)*4
            dome = np.clip(1-r2, 0, 1)**.5; rnd = np.abs(np.sin(ii*12.9898+jj*78.233)*43758.5453) % 1
            return dome, rnd, a, b
        def eye(sk, cx, cy, w, h, tilt, flip=1):
            x0, y0 = sk.at(cx, cy); c, s_ = math.cos(tilt), math.sin(tilt); a = ((X-x0)*c+(Y-y0)*s_)/(w*sk.px); b = (-(X-x0)*s_+(Y-y0)*c)/(h*sk.px)
            e = a*a+(b*(1+.55*np.clip(a, -1, 1)*1.0))**2                                  # 前がとがる、つり目
            m = 1-ss(.92, 1.06, e); sk.col = lerp(sk.col, (.06, .07, .09), 1-ss(1.05, 1.30, e)); sk.col = lerp(sk.col, (.62, .50, .26), m)
            e2 = ((a-.03)/.87)**2+((b-.07)/.93)**2; sk.col = lerp(sk.col, (.015, .015, .02), 1-ss(.85, 1.05, e2)); sk.h = np.where(e < 1.2, .5+.5*np.sqrt(np.clip(1-e/1.2, 0, 1)), sk.h); z = e < 1.25; sk.holo[z] = 0; sk.rg[z] = .08
        gill = [(228, 197), (248, 222), (262, 246), (270, 272), (266, 298), (252, 318)]
        # 表
        dome, rnd, a, b = scales(sk); y = -(Y/sk.px)+sk.o["yc"]
        sk.col = sk.ramp([(-1, PK), (-.84, PK), (-.72, (.80, .78, .88)), (-.60, SIL), (.10, (.82, .90, .93)), (.38, CY), (.62, (.25, .62, .78)), (.85, BLUE), (1, (.07, .36, .58))], Q)
        low = 1-ss(-.02, .25, Q); body = ss(.262, .285, U+.03*Q*Q); gap = 1-np.clip(dome*2.2, 0, 1)
        sk.col = lerp(sk.col, (.10, .10, .13), gap*low*body*(ss(-.93, -.80, Q))*.85)
        sk.h = dome*(.45+.55*low)*body+.30*dome*(1-body); sk.col = lerp(sk.col, (.98, .99, 1.), .55*np.exp(-((a*a+b*b)**.5-.40)**2/.006)*(a+b > .1)*(1-low)*ss(.95, .6, Q)*body); sk.col = lerp(sk.col, (.99, .99, 1.), .5*low*body*np.exp(-((a+.12)**2+(b-.14)**2)/.03)); sk.holo = (.08+.36*low)*np.clip(dome*1.6, 0, 1)*ss(-.86, -.72, Q)*(1-ss(.55, .8, Q)); sk.ph = (.55*rnd+a*.5+b*.5) % 1
        sk.line(gill, .00045, 1.0, (.90, .45, .72), .85); sk.line([(p[0]+6, p[1]) for p in gill], .0005, .8, (.10, .25, .36), .75)
        sk.line([(100, 232), (112, 262), (112, 292)], .0004, .5, (.75, .55, .75), .5); m1 = skin_mat("jigA", sk, wrap, .00075, .68, sat=.42)
        # 裏
        sk = Skin(k); dome, rnd, a, b = scales(sk, .0036, .0034); roof = 1.0-.80*np.abs(Q+.04); flat = 1.02-.72*ss(.40, .86, U); sil = ss(-.03, .03, roof-flat); up = ss(-.10, .02, Q)
        A = sk.ramp([(-1, PK), (-.55, (.93, .52, .80)), (-.30, (.80, .68, .84)), (-.05, (.66, .72, .84))], Q); B = sk.ramp([(-.05, (.62, .83, .90)), (.18, (.28, .62, .82)), (.6, (.08, .43, .70)), (1, (.05, .32, .55))], Q)
        sk.col = A*(1-up[..., None])+B*up[..., None]; sk.col = lerp(sk.col, SIL, sil); edge = ss(-1.0, -.86, Q); sk.col = lerp(sk.col, PK, 1-edge); sk.col = lerp(sk.col, BLUE, ss(.88, .98, Q))
        hd = (1-ss(.235, .25, U+.04*Q*Q)); sk.col = lerp(sk.col, sk.ramp([(-1, PK), (-.6, (.88, .72, .86)), (-.2, SIL), (.35, (.70, .84, .91)), (.8, (.15, .50, .70))], Q), hd)
        sk.h = dome*(.35+.35*sil)*(1-.4*up*(1-sil)); sk.holo = (.10+.22*sil)*np.clip(dome*1.6, 0, 1)*edge; sk.ph = (.5*rnd+a*.5+b*.5) % 1
        sk.line(gill, .00042, .9, (.80, .60, .78), .7); sk.line([(p[0]+5, p[1]) for p in gill], .0004, .5, (.15, .45, .65), .6); m2 = skin_mat("jigB", sk, wrap, .00075, .68, sat=.42)
        parts.append(uvmesh("body", V, F, UV, [m1, m2], mi))
        # アイ：体の先の中心から出て、丸く回って戻る1本のワイヤー（根元は体の中）
        for sg, u0 in ((1, 0.), (-1, 1.)):
            t, b = g(u0); py = (t+b)/2; px = sg*L/2; R = .0030; cx = px+sg*.0040; a = np.linspace(math.radians(142), math.radians(-142), 41)
            pts = [(px-sg*.007, py+.0008, 0), (px-sg*.0004, py+.0009, 0)]+[(cx+sg*R*math.cos(q), py+R*math.sin(q), 0) for q in a]+[(px-sg*.0004, py-.0009, 0), (px-sg*.007, py-.0008, 0)]
            parts.append(tube("eye", pts, .00070, steel))
        # 目：ふつうの丸い目（黒い縁・金銀の虹彩・黒い瞳）
        rim = simple("rim", wrap, (.012, .012, .015), 0, .2, 1); iris = simple("iris", wrap, (.86, .74, .42), .9, .25, 1); pup = simple("pup", wrap, (.004, .004, .005), 0, .06, 1)
        x, y, _ = P(143, 250); u = .5-x/L; t, b = g(u); q = (y-(t+b)/2)/((t-b)/2); er = .0027
        for sd in (1, -1):
            z = face(sd, u, q); dx = (face(sd, u-.03, q)-face(sd, u+.03, q))/(.06*L); dy = (face(sd, u, q+.12)-face(sd, u, q-.12))/(.24*(t-b)/2)
            nv = Vector((-dx*sd, -dy*sd, 1.)).normalized()*sd; nv.x *= .2; nv.y *= .3
            e = bpy.data.objects.new("eye", None); sc.collection.objects.link(e); e.location = Vector((x, y, z))-nv*er*(-.10); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = nv.to_track_quat("Z", "Y"); parts.append(e)
            for r_, zz, mm, sq in ((1.12, 0, rim, .30), (.97, .055, iris, .34), (.58, .30, pup, .24)):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=r_*er); o = bpy.context.object; o.scale = (1, 1, sq); o.location = (0, 0, zz*er); bpy.ops.object.shade_smooth(); o.data.materials.append(mm); o.parent = e
        t, b = g(0.); ex, ey = L/2+.0040+.0030, (t+b)/2; so = loop("solid", (ex+.0020, ey, 0), .0029, .00080, steel, "xz"); parts.append(so)
        # アシストフック：ソリッドリングから、編んだ赤い糸と太い針2本
        cord = simple("cord", wrap, (.62, .03, .03), 0, .75)
        for d in (1, -1):   # 体の左右の面にそって1本ずつ。曲がりは体の前から4割ほど、針先は腹の側
            e = piv((ex+.0046, ey, 0), True); zz = .0086*d; o = _mesh("c", sweep([(-.0175*q, .0012*math.sin(q*math.pi), zz*math.sin(min(1, q*1.25)*math.pi/2)) for q in np.linspace(0, 1, 16)], lambda q: .00085, 10), cord); o.parent = e
            hv, hf, _, _ = hook_geo(length=.030, gap=.0118, wire=.0014, pt=.0115); hv = np.array(hv); R = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]]); o = _mesh("h", (hv@R.T+np.array([-.0165, .0012, zz]), hf), tin); o.parent = e
            o = tube("wrap", [(-.0160, .0011, zz), (-.0245, .0012, zz)], .00125, cord); o.parent = e
        eye_p = (ex+.0048, ey, 0)
    else:
        nq = 64; V = []; UV = []; F = []; T = OUT[k]["T"]; mi = None
        def hw(u):
            if k == "minnow": return .5*T*(math.sqrt(max(0, 1-(1-min(1, u/.20))**2.1))*.93+.07)*(1-.62*ss(.38, 1., u))*(1 if u < .985 else .75)
            return .5*T*(math.sqrt(max(0, 1-(1-min(1, u/.26))**2.0))*.94+.06)*(1-.50*ss(.36, .98, u))*math.sqrt(max(.03, 1-max(0, (u-.965)/.036)**2))
        for u in us:
            t, b = g(u); yc, h = (t+b)/2, (t-b)/2; w = hw(u)
            for j in range(nq):
                a = 2*math.pi*j/nq; c_, s_ = math.cos(a), math.sin(a); n_ = .80 if k == "minnow" else .92      # ミノーは少し角ばった（平たい側面の）断面
                y = yc+h*np.sign(s_)*abs(s_)**(1. if k == "pencil" else .96); z = w*np.sign(c_)*abs(c_)**n_
                V.append((L/2-u*L, y, z)); UV.append((u, y/sk.HW+.5))
        for i in range(nu-1):
            for j in range(nq): a, b = i*nq+j, i*nq+(j+1) % nq; F.append((a, a+nq, b+nq, b))
        F += [tuple(range(nq)), tuple(range((nu-1)*nq, nu*nq))[::-1]]
        if k == "minnow":
            sk.col = sk.ramp([(-1, (.88, .90, .92)), (-.75, (.80, .87, .91)), (-.45, (.66, .80, .87)), (-.15, (.74, .84, .90)), (.12, (.62, .78, .86)), (.34, (.38, .66, .76)), (.50, (.05, .34, .44)), (.62, (.02, .13, .18)), (.72, (.012, .03, .045)), (1, (.01, .015, .02))], Q)
            # ウロコ：細かい「く」の字の筋（縦に細い）
            w_ = X/.00135+1.6*np.abs(((Y/.0021) % 1)-.5); r_ = np.abs((w_ % 1)-.5)*2; bd = ss(.125, .16, U)*(1-ss(.985, 1, U)); sk.h = .55*r_*bd
            sk.col *= (1-.16*(1-r_)*bd)[..., None]; band = np.exp(-((Q-.02)/.38)**2); sk.holo = bd*(.05+.15*band)*(1-ss(.45, .62, Q)); sk.ph = (X*9+.55*Q+.06*(np.floor(w_)*.618 % 1)) % 1
            for qc, qw, cc, am in ((.27, .045, (.97, .98, 1.), .85), (.15, .045, (.36, .60, .76), .7), (.03, .055, (.97, .96, 1.), .85), (-.10, .04, (.70, .66, .86), .6), (-.24, .06, (.98, .98, .96), .8), (-.38, .045, (.38, .62, .74), .7), (-.52, .05, (.96, .98, 1.), .8), (-.68, .05, (.46, .66, .76), .6), (-.84, .05, (.93, .95, .97), .6), (.42, .05, (.08, .46, .58), .7)): sk.col = lerp(sk.col, cc, am*np.exp(-((Q-qc)/qw)**2)*bd)   # 横に流れる光の帯
            # 頬のピンク、のどのオレンジ、エラぶた
            x0, y0 = sk.at(335, 116); sk.col = lerp(sk.col, (.93, .48, .72), .72*np.exp(-((X-x0)/.0052)**2-((Y-y0)/.0036)**2)); th = (1-ss(.06, .17, U))*(1-ss(-.93, -.72, Q)); sk.col = lerp(sk.col, (.96, .42, .14), th); sk.holo *= 1-th
            sk.line([(322, 74), (352, 82), (369, 102), (366, 126), (345, 146)], .00045, .6, (.45, .60, .70), .45); sk.line([(312, 86), (330, 100), (330, 122), (318, 140)], .0004, .4, (.70, .55, .68), .4)
            m1 = skin_mat("mn", sk, wrap, .00028, .70, (2.2, 2.0), .55); parts.append(uvmesh("body", V, F, UV, [m1]))
            ex, ey, er = 279, 109, .0034
        else:
            sk.col = sk.ramp([(-1, (.80, .78, .83)), (-.6, (.88, .80, .87)), (-.25, (.90, .83, .89)), (-.04, (.80, .84, .80)), (.04, (.70, .78, .62)), (.20, (.42, .62, .52)), (.30, (.20, .56, .62)), (.42, (.24, .66, .80)), (.62, (.10, .50, .68)), (.85, (.06, .34, .52)), (1, (.04, .24, .42))], Q)
            bd = ss(.225, .25, U)*(1-ss(.90, .97, U)); w_ = X/.0029+Y/.0062; jj = np.floor(Y/.0040); fx = w_ % 1; fy = Y/.0040-jj; r_ = np.clip(1-np.abs(fx-.5)*2.6, 0, 1)*np.clip(1-np.abs(fy-.5)*2.1, 0, 1)
            sk.h = bd*(.5*np.clip(r_*2, 0, 1)); lo = 1-ss(.18, .32, Q); sk.holo = bd*lo*(.05+.75*np.clip(r_*1.8, 0, 1))*ss(-.85, -.5, Q); sk.ph = (.35*(np.floor(w_)*.618 % 1)+.3*jj*.37+X*6) % 1
            sk.col *= (1-.10*(1-np.clip(r_*2, 0, 1))*bd*lo)[..., None]
            hd = (1-ss(.02, .16, U+.03*Q)); sk.col = lerp(sk.col, (.86, .84, .34), .85*hd); sk.col = lerp(sk.col, (.10, .16, .16), .75*ss(.955, .995, U)*ss(-.6, .3, Q))
            for i in range(7): x0, y0 = sk.at(387+i*91.7, 92+.9*i); m_ = 1-ss(.78, 1.1, ((X-x0)**2+(Y-y0)**2)/(.00178**2)); sk.col = lerp(sk.col, (.01, .01, .015), m_); sk.holo *= 1-m_; sk.h *= 1-m_
            sk.line([(200, 68), (246, 64), (285, 82), (312, 112), (316, 150), (303, 186)], .0007, 1.0, (.22, .27, .28), .75); sk.line([(200, 68), (202, 92), (232, 118), (246, 150), (236, 184)], .00055, .8, (.25, .30, .30), .7); sk.line([(150, 172), (176, 170), (184, 182)], .0005, .6, (.3, .35, .3), .5)
            m1 = skin_mat("pn", sk, wrap, .0006, .66, (1.8, 2.4), .62); parts.append(uvmesh("body", V, F, UV, [m1]))
            ex, ey, er = 126, 117, .0043
        # 目：黒い縁・金の虹彩・黒い瞳・透明のドーム
        rim = simple("rim", wrap, (.012, .012, .015), 0, .2, 1); iris = simple("iris", wrap, (.80, .52, .16) if k == "minnow" else (.62, .42, .16), .9, .28, 1); pup = simple("pup", wrap, (.004, .004, .005), 0, .06, 1)
        x, y, _ = P(ex, ey); u = .5-x/L; t, b = g(u); q = (y-(t+b)/2)/((t-b)/2); du = .01; z = hw(u)*(1-abs(q)**2)**.45; dz = (hw(u+du)-hw(u-du))/(2*du*L)*(1-abs(q)**2)**.45; yaw = math.atan(dz); pit = math.atan2(q*hw(u)*1.0, (t-b)/2*max(.3, math.sqrt(1-q*q)))
        for sd in (1, -1):
            e = bpy.data.objects.new("eye", None); sc.collection.objects.link(e); e.location = (x, y, sd*(z-er*.10)); e.rotation_euler = (-sd*pit*1.0, sd*yaw, 0); parts.append(e)
            for r, zz, m, sq in ((1.10, 0, rim, .30), (.97, .055, iris, .34), (.58, .30, pup, .24)):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=18, radius=r*er); o = bpy.context.object; o.scale = (1, 1, sq); o.location = (0, 0, sd*zz*er); bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent = e
        if k == "minnow":
            clear = simple("lip", wrap, (.93, .97, 1.), 0, .02, 1, Transmission_Weight=.96, IOR=1.42)
            # 透明リップ：根元は細く、先へ丸く広がる板（先ほど薄い）
            A = np.array(P(262, 134)[:2]); B = np.array(P(0, 194)[:2]); d = B-A; ll = np.linalg.norm(d); d /= ll; nn = np.array([-d[1], d[0]]); nn = nn if nn[1] > 0 else -nn; V = []; F = []; ni, nj = 40, 14
            for sd in (1, -1):
                for i in range(ni+1):
                    a = i/ni; w = .0040+.0045*ss(.12, .62, a); w = w if a < .62 else .0085*math.sqrt(max(0, 1-((a-.62)/.385)**2)); th = (.0014-.0009*a)
                    for j in range(nj+1): v = 2*j/nj-1; c = A+d*(a*ll)+nn*(sd*th*(1-.65*v**4)+.0010*(1-v*v)*math.sin(math.pi*min(1, a))); V.append((c[0], c[1], v*w))
            m0 = (ni+1)*(nj+1)
            for sd in (0, 1):
                for i in range(ni):
                    for j in range(nj): a = sd*m0+i*(nj+1)+j; f = (a, a+1, a+nj+2, a+nj+1); F.append(f if sd else f[::-1])
            for i in range(ni):
                for j in (0, nj): a = i*(nj+1)+j; f = (a, a+nj+1, a+nj+1+m0, a+m0); F.append(f if j else f[::-1])
            for j in range(nj): a = ni*(nj+1)+j; F.append((a, a+1, a+1+m0, a+m0)); a = j; F.append((a+1, a, a+m0, a+1+m0))
            parts.append(_mesh("lip", (np.array(V), F), clear))
            c = P(212, 132); bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=1); o = bpy.context.object; o.scale = (.0062, .0027, .0036); o.rotation_euler[2] = math.radians(18); o.location = c; bpy.ops.object.shade_smooth(); o.data.materials.append(clear); parts.append(o)   # リップの付け根のふくらみ
            parts.append(loop("eye", P(153, 124), .0021, .00055, steel)); eye_p = P(145, 116)
            parts += [tube("w1", [P(486, 148), P(470, 160), P(470, 172), P(483, 181), P(496, 172), P(496, 160), P(486, 148)], .0006, steel), loop("w2", P(1212, 101), .0021, .0006, steel)]
            treble(P(483, 176), .0225, .0098, .00125, .0027); treble(P(1216, 108), .0225, .0098, .00125, .0027, True)
        else:
            parts += [loop("eye", P(30, 112), .0036, .0009, steel), tube("w1", [P(545, 170), P(540, 205), P(552, 225), P(572, 231), P(589, 222), P(595, 200), P(590, 170)], .00085, steel), loop("w2", P(1172, 122), .0040, .00085, steel), loop("cup", P(1152, 122), .0022, .0006, steel, "yz")]
            eye_p = P(6, 112); treble(P(570, 226), .031, .0140, .0019, .0036); treble(P(1192, 134), .031, .0140, .0019, .0036, True)
    return dict(L=L, eye=eye_p, parts=parts, swing=swing)
