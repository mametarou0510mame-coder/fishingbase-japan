# 試作の書き出し（bpy・Cycles CPU）： python3 render.py jig|minnow|tight|pencil 開始 終了 出力先 [samples]
import bpy, sys, math, os, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import lures
from lures import sweep, body_geo, treble_geo, hook_geo, _mesh
from mathutils import Matrix, Vector
SHOT,F0,F1,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; SMP=int(sys.argv[5]) if len(sys.argv)>5 else 24
STEP=int(sys.argv[6]) if len(sys.argv)>6 else 1
FPS=24; SLOW={"jig":.40,"minnow":.40,"tight":.40,"pencil":.45}[SHOT]; T0={"jig":1.35,"minnow":1.75,"tight":1.75,"pencil":.45}[SHOT]; T1={"jig":3.9,"minnow":4.3,"tight":4.3,"pencil":3.1}[SHOT]; os.makedirs(OUT,exist_ok=True)
D=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"m.npz"))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine="CYCLES"; cy=sc.cycles; cy.device="CPU"; cy.samples=SMP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
cy.use_denoising=True; cy.denoiser="OPENIMAGEDENOISE"; cy.max_bounces=4; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.transmission_bounces=3; cy.transparent_max_bounces=8
cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.use_persistent_data=True; sc.render.threads_mode="FIXED"; sc.render.threads=1 if os.environ.get("ONE") else 4
sc.render.resolution_x,sc.render.resolution_y=[int(v) for v in os.environ.get("RES","1280x720").split("x")]; sc.render.fps=FPS
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.35
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5
SURF={"jig":9.,"minnow":1.6,"tight":1.6,"pencil":0.}[SHOT]; FLOOR=SURF-{"jig":15.,"minnow":5.,"tight":5.,"pencil":6.}[SHOT]
FOG=.20; DEEP=(.0015,.022,.050); MID=(.008,.115,.185)
# ---- 水のかすみ：カメラからの距離で水の色へ（全部の材質に入れる）
def fogged(m):
    nt=m.node_tree; n,l=nt.nodes,nt.links; out=next(x for x in n if x.type=="OUTPUT_MATERIAL"); src=out.inputs["Surface"].links[0].from_socket
    lp=n.new("ShaderNodeLightPath"); mt=n.new("ShaderNodeMath"); mt.operation="MULTIPLY"; mt.inputs[1].default_value=-FOG; l.new(lp.outputs["Ray Length"],mt.inputs[0])
    ex=n.new("ShaderNodeMath"); ex.operation="EXPONENT"; l.new(mt.outputs[0],ex.inputs[0]); iv=n.new("ShaderNodeMath"); iv.operation="SUBTRACT"; iv.inputs[0].default_value=1; l.new(ex.outputs[0],iv.inputs[1])
    cam=n.new("ShaderNodeMath"); cam.operation="MULTIPLY"; l.new(iv.outputs[0],cam.inputs[0]); l.new(lp.outputs["Is Camera Ray"],cam.inputs[1])
    geo=n.new("ShaderNodeNewGeometry"); sx=n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Incoming"],sx.inputs[0])
    rp=n.new("ShaderNodeMapRange"); rp.inputs[1].default_value=.35; rp.inputs[2].default_value=-.6; l.new(sx.outputs["Z"],rp.inputs[0])
    mc=n.new("ShaderNodeMix"); mc.data_type="RGBA"; l.new(rp.outputs[0],mc.inputs["Factor"]); mc.inputs[6].default_value=(*DEEP,1); mc.inputs[7].default_value=(*MID,1)
    em=n.new("ShaderNodeEmission"); l.new(mc.outputs[2],em.inputs[0]); mx=n.new("ShaderNodeMixShader"); l.new(cam.outputs[0],mx.inputs[0]); l.new(src,mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs["Surface"])
    return m
def mat(name,build):
    m=bpy.data.materials.new(name); m.use_nodes=True; build(m.node_tree,m.node_tree.nodes,m.node_tree.links); return fogged(m)
def P(nt): return next(x for x in nt.nodes if x.type=="BSDF_PRINCIPLED")
def simple(col,metal=0,rough=.4,coat=0,emit=0):
    def f(nt,n,l):
        p=P(nt); p.inputs["Base Color"].default_value=(*col,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough; p.inputs["Coat Weight"].default_value=coat
        if emit: p.inputs["Emission Color"].default_value=(*col,1); p.inputs["Emission Strength"].default_value=emit
    return f
def paint(back,side,belly,hh,scale=260,stripe=None):
    """背・横・腹の塗り分け＋ホロのウロコ（体の座標 y＝上）"""
    def f(nt,n,l):
        p=P(nt); tc=n.new("ShaderNodeTexCoord"); s=n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Object"],s.inputs[0])
        mr=n.new("ShaderNodeMapRange"); mr.inputs[1].default_value=-hh; mr.inputs[2].default_value=hh; l.new(s.outputs["Y"],mr.inputs[0])
        r=n.new("ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.12; e[0].color=(*belly,1); e[1].position=.80; e[1].color=(*back,1)
        for q,c in((.30,side),(.60,side)): x=e.new(q); x.color=(*c,1)
        l.new(mr.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs["Base Color"])
        p.inputs["Metallic"].default_value=.9; p.inputs["Roughness"].default_value=.2; p.inputs["Coat Weight"].default_value=1; p.inputs["Coat Roughness"].default_value=.04
        v=n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=scale; l.new(tc.outputs["Object"],v.inputs["Vector"])
        b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.35; b.inputs["Distance"].default_value=.0006; l.new(v.outputs["Distance"],b.inputs["Height"]); l.new(b.outputs[0],p.inputs["Normal"])
    return f
steel=mat("steel",simple((.75,.77,.80),1,.15)); black=mat("hook",simple((.42,.43,.46),1,.22))
def ball(name,p,r,m,sq=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=r,location=p); o=bpy.context.object; o.scale=sq; o.name=name; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def ring(p,R,r,m,rot=(math.pi/2,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=20,minor_segments=8,location=p,rotation=rot); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
root=bpy.data.objects.new("lure",None); sc.collection.objects.link(root); parts=[]; swing=[]
iris=mat("iris",simple((.95,.78,.18),.6,.25,1)); pupil=mat("pupil",simple((.01,.01,.01),0,.1,1))
def eyes(x,y,z,r):
    f=x/L+.5; h_,t_,c_,_=pr(f); q=min(1,abs(y-c_)/max(h_,1e-6)); z=t_*math.sqrt(1-q*q)*(1-.18*q*q)-r*.12
    for s in(1,-1): parts.append(ball("eye",(x,y,s*z),r,iris,(1,1,.45))); parts.append(ball("pup",(x+r*.08,y,s*(z+r*.24)),r*.56,pupil,(1,1,.5)))
def treble(x,y,k=1.,tail=False):
    v,f,_,_=treble_geo(length=.017*k,gap=.0068*k,wire=.0009*k,pt=.006*k,eye_r=.0014*k); e=bpy.data.objects.new("sw",None); sc.collection.objects.link(e); e.parent=root; e.location=(x,y,0)
    o=_mesh("tr",(np.array(v)+np.array([0,-.0065*k,0]),f),black); o.parent=e; r=ring((0,-.0032*k,0),.0032*k,.0005*k,steel); r.parent=e; swing.append((e,tail))
if SHOT=="jig":
    L=.150
    def pr(f):
        env=min(1,(f/.16)**.75 if f>0 else 0)*min(1,((1-f)/.30)**.62 if f<1 else 0); return (.0135*env+.0012,.0050*env+.0010,.0018*math.sin(math.pi*f),1.12)
    parts.append(_mesh("body",body_geo(L,pr,90,40),mat("jb",paint((.02,.16,.55),(.80,.84,.90),(.90,.92,.95),.013,300))))
    eyes(L*.385,.001,.0043,.0033); EYE=L/2
    parts+= [ring((L/2+.0012,0,0),.0022,.0007,steel),ring((-L/2-.0012,0,0),.0022,.0007,steel),ring((L/2+.0062,0,0),.0038,.0007,steel,(0,0,0))]
    cord=mat("cord",simple((.85,.12,.08),0,.7))
    for s in(1,-1):   # アシストフック（頭のリングから短い糸と針）
        e=bpy.data.objects.new("as",None); sc.collection.objects.link(e); e.parent=root; e.location=(L/2+.0085,0,0)
        o=_mesh("c",sweep([(0,0,0),(-.006,.004*s,.006*s),(-.016,.007*s,.012*s),(-.026,.007*s,.013*s)],lambda q:.0011,8),cord); o.parent=e
        hv,hf,_,_=hook_geo(length=.026,gap=.0105,wire=.0012,pt=.009); hv=np.array(hv)
        R=np.array([[0,1,0],[-1,0,0],[0,0,1.]]); o=_mesh("h",(hv@R.T+np.array([-.024,.007*s,.013*s]),hf),black); o.parent=e; swing.append((e,True))
elif SHOT in("minnow","tight"):
    L=.120
    def pr(f):
        nose=math.sqrt(max(0,1-((f-.80)/.20)**2)) if f>.80 else 1; tl=.30+.70*(f/.35)**.9 if f<.35 else 1
        return (.0105*tl*(.06+.94*nose),.0066*tl**1.2*(.08+.92*nose),-.0010*math.sin(math.pi*f),1.08)
    parts.append(_mesh("body",body_geo(L,pr,90,40),mat("mb",paint((.03,.20,.10),(.82,.86,.82),(.95,.55,.28),.0105,330))))
    eyes(L*.375,.0014,.0050,.0036); EYE=L/2
    def lip(nt,n,l):
        p=P(nt); p.inputs["Base Color"].default_value=(.85,.95,1,1); p.inputs["Transmission Weight"].default_value=.92; p.inputs["Roughness"].default_value=.03; p.inputs["IOR"].default_value=1.2
    V=[];F=[]; n_=14
    for th in(0,.0011):
        for i in range(n_+1):
            for j in(-1,1):
                u=i/n_; w=.0048+.0032*math.sin(min(1,u*1.25)*math.pi/2) if u<.8 else .0080*math.sqrt(max(0,1-((u-.8)/.2)**2))+.0004
                V.append((L/2-.010+u*.017,-.0048-u*.0125+th,j*w))
    m_=2*(n_+1)
    for i in range(n_):
        a=2*i; F+=[(a,a+1,a+3,a+2),(a+m_,a+m_+2,a+m_+3,a+m_+1),(a,a+2,a+m_+2,a+m_),(a+1,a+m_+1,a+m_+3,a+3)]
    parts.append(_mesh("lip",(np.array(V),F),mat("lip",lip)))
    parts.append(ring((L/2+.0010,-.0004,0),.0017,.0005,steel)); treble(.022,-.0118,.85); treble(-.012,-.0112,.85); treble(-L/2-.001,.001,.85,True)
else:
    L=.170
    def pr(f):
        nose=math.sqrt(max(0,1-((f-.86)/.14)**2)) if f>.86 else 1; tl=.26+.74*(f/.62)**.85 if f<.62 else 1
        return (.0158*tl*(.10+.90*nose),.0145*tl*(.10+.90*nose),-.0022*max(0,(f-.8)/.2),1.0)
    parts.append(_mesh("body",body_geo(L,pr,100,44),mat("pb",paint((.03,.10,.32),(.78,.84,.92),(.95,.96,.97),.0158,240))))
    eyes(L*.37,.003,.0118,.0046); EYE=L/2
    parts.append(ring((L/2+.0014,-.002,0),.0026,.0008,steel)); treble(.018,-.0158,1.35); treble(-L/2-.002,0,1.35,True)
for o in parts: o.parent=root
# ---- 動き（計算の結果）→ 位置と向き
o=D[{"jig":"jig","minnow":"ms","tight":"mt","pencil":"pencil"}[SHOT]]; T=o[:,0]
def at(t,c): return float(np.interp(t,T,o[:,c]))
WF=np.concatenate([[0],np.cumsum(np.abs(np.diff(T))*np.hypot(o[1:,4],o[1:,5]))])   # 進んだ道のり（首振り・傾きの位相は速さに比例）
def pose(t):
    x,y,a,va,vn,w=[at(t,i) for i in(1,2,3,4,5,6)]; sp=math.hypot(va,vn); s=float(np.interp(t,T,WF))
    if SHOT=="jig":
        M=Matrix.Translation((x,0,y))@Matrix.Rotation(math.pi/2,4,"X").to_4x4()     # 体の上(+y)→世界の +z
        R=Matrix.Rotation(-a,4,"Y")@Matrix.Rotation(math.pi/2,4,"X")
        hz=abs(math.cos(a)); roll=hz*(math.radians(62)+math.radians(38)*math.sin(2*math.pi*.2*s/.027)) + (1-hz)*math.radians(15)*math.sin(4*t)   # 横を向くと平たい面で水を受け、ゆれる
        return Matrix.Translation((x,0,y))@R@Matrix.Rotation(roll,4,"X")
    if SHOT in("minnow","tight"):
        ph=2*math.pi*s/.105; am=min(1,sp/.6); roll=am*math.radians(17)*math.sin(ph)-max(-1.15,min(1.15,.16*w*1.0+1.1*vn/.35*min(1,abs(vn)/.1)))*(1 if SHOT=="minnow" else .5)
        yaw=a+am*math.radians(6.5)*math.sin(ph)
        return Matrix.Translation((x,y,-.03*math.sin(min(1,t/5)*math.pi)))@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(math.radians(7)*min(1,sp/.8),4,"Y")@Matrix.Rotation(math.pi/2,4,"X")@Matrix.Rotation(roll,4,"X")
    # ダイビングペンシル：鉛直面の計算＋左右のS字（水平面の計算で出た周期：進む道のり約1.9mで1往復・±25度）
    k=min(1,max(0,va-.2)/.8)*max(0,math.cos(a)); ph=2*math.pi*s/1.25
    lat=pose.lat(t); yaw=math.radians(24)*k*math.cos(ph)
    return Matrix.Translation((x,lat,y))@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(-a,4,"Y")@Matrix.Rotation(math.pi/2,4,"X")@Matrix.Rotation(-math.radians(28)*k*math.cos(ph)+math.radians(6)*math.sin(3*t),4,"X")
if SHOT=="pencil":
    k=np.clip((o[:,4]-.2)/.8,0,1)*np.clip(np.cos(o[:,3]),0,1); lt=np.concatenate([[0],np.cumsum(np.diff(T)*np.maximum(o[1:,4],0)*np.sin(np.radians(24)*k[1:]*np.cos(2*np.pi*WF[1:]/1.25)))]); pose.lat=lambda t: float(np.interp(t,T,lt))
root.rotation_mode="QUATERNION"
# ---- 糸（ゆるむと、たわむ）
LV=mat("line",simple((.75,.95,.85),0,.3,1,.25)); cu=bpy.data.curves.new("line","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.00035 if SHOT!="pencil" else .0008; sp_=cu.splines.new("POLY"); sp_.points.add(39); lo=bpy.data.objects.new("line",cu); sc.collection.objects.link(lo); cu.materials.append(LV)
def line(t,M):
    e=M@Vector((EYE+.004+(.007 if SHOT=="jig" else 0),0,0)); slack=max(0.,-at(t,8)); 
    tip={"jig":Vector((0,0,5.5)),"minnow":Vector((at(t,1)+4,0,.9)),"tight":Vector((at(t,1)+4,0,.9)),"pencil":Vector((at(t,1)+5,0,.45))}[SHOT]
    sag=min(.55,math.sqrt(max(0,slack)*.6)); side=M.to_quaternion()@Vector((0,0,1))
    for i in range(40):
        u=(i/39)**1.6; p=e.lerp(tip,u); b=4*u*(1-u)
        q=p+Vector((.35*sag*b*math.sin(5*u),(.45*sag*b*math.sin(7*u+1)),0 if SHOT!="jig" else -.0*b))
        if SHOT=="pencil": q.z=max(min(q.z,.012+.10*u) if slack>.03 else q.z,q.z if u<.02 else -.5)
        sp_.points[i].co=(*q,1)
# ---- 水面（下から見上げる）・空
def surf(nt,n,l):
    for x in list(n): n.remove(x)
    out=n.new("ShaderNodeOutputMaterial"); g=n.new("ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value=1.33; g.inputs["Roughness"].default_value=0.02; g.inputs["Color"].default_value=(.62,.93,1,1)
    tc=n.new("ShaderNodeTexCoord"); nz=n.new("ShaderNodeTexNoise"); nz.noise_dimensions="4D"; nz.inputs["Scale"].default_value=5; nz.inputs["Detail"].default_value=2; l.new(tc.outputs["Object"],nz.inputs["Vector"]); nz.name="W"
    b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.32; b.inputs["Distance"].default_value=.05; l.new(nz.outputs[0],b.inputs["Height"]); l.new(b.outputs[0],g.inputs["Normal"])
    tr=n.new("ShaderNodeBsdfTransparent"); lp=n.new("ShaderNodeLightPath"); mx=n.new("ShaderNodeMixShader"); l.new(lp.outputs["Is Shadow Ray"],mx.inputs[0]); l.new(g.outputs[0],mx.inputs[1]); l.new(tr.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs["Surface"])
G=180; g=np.linspace(-9,9,G); X,Y=np.meshgrid(g+1.5,g,indexing="ij"); idx=np.arange(G*G).reshape(G,G); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)   # 法線は上（空気の側）
def wave(x,y,t):
    z=0
    for A,k,d,w,p in((.045,1.3,.3,3.6,0),(.022,2.7,-.7,5.1,1),(.012,5.1,1.2,7.0,2),(.006,9.3,.1,9.5,3)): z=z+A*np.sin(k*(x*math.cos(d)+y*math.sin(d))-w*t+p)
    return z
sm=bpy.data.meshes.new("s"); sm.from_pydata(np.stack([X.ravel(),Y.ravel(),0*X.ravel()],-1).tolist(),[],q.tolist()); sm.polygons.foreach_set("use_smooth",[True]*len(sm.polygons)); so=bpy.data.objects.new("surf",sm); sc.collection.objects.link(so); so.location.z=SURF; smat=mat("surf",surf); sm.materials.append(smat)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; nt=w.node_tree; n,l=nt.nodes,nt.links; bg=next(x for x in n if x.type=="BACKGROUND")
ge=n.new("ShaderNodeNewGeometry"); sx=n.new("ShaderNodeSeparateXYZ"); l.new(ge.outputs["Incoming"],sx.inputs[0]); r=n.new("ShaderNodeValToRGB"); mr=n.new("ShaderNodeMapRange"); mr.inputs[1].default_value=1; mr.inputs[2].default_value=-1; l.new(sx.outputs["Z"],mr.inputs[0]); l.new(mr.outputs[0],r.inputs[0])
e=r.color_ramp.elements; e[0].position=.2; e[0].color=(.001,.012,.028,1); e[1].position=1; e[1].color=(.75,1.45,1.9,1)
for q_,c in((.44,(.002,.03,.06)),(.62,(.010,.13,.21)),(.88,(.06,.40,.62))): x=e.new(q_); x.color=(*c,1)
l.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.15
# ---- 太陽：ゆらぐ網目の光（水面のコースティクスの代わり）
bpy.ops.object.light_add(type="SUN",rotation=(math.radians(22),math.radians(-18),0)); sun=bpy.context.object; sun.data.energy=9; sun.data.angle=.02
bpy.ops.object.light_add(type="AREA",location=(1,-2.5,.8),rotation=(math.radians(70),0,0)); fl=bpy.context.object; fl.data.energy=22; fl.data.size=2.5; fl.data.color=(.6,.9,1)
def gobo(nt,n,l):
    for x in list(n): n.remove(x)
    out=n.new("ShaderNodeOutputMaterial"); tc=n.new("ShaderNodeTexCoord"); m=n.new("ShaderNodeMapping"); m.name="V"; l.new(tc.outputs["Object"],m.inputs[0])
    z=n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value=1.7; z.inputs["Detail"].default_value=1; l.new(m.outputs[0],z.inputs["Vector"])
    s1=n.new("ShaderNodeMath"); s1.operation="SUBTRACT"; s1.inputs[1].default_value=.5; l.new(z.outputs[0],s1.inputs[0]); ab=n.new("ShaderNodeMath"); ab.operation="ABSOLUTE"; l.new(s1.outputs[0],ab.inputs[0])
    r=n.new("ShaderNodeMapRange"); r.inputs[1].default_value=.0; r.inputs[2].default_value=.11; r.inputs[3].default_value=1; r.inputs[4].default_value=.22; l.new(ab.outputs[0],r.inputs[0]); t=n.new("ShaderNodeBsdfTransparent"); l.new(r.outputs[0],t.inputs[0]); l.new(t.outputs[0],out.inputs["Surface"])
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,SURF+.6)); go=bpy.context.object; gm=bpy.data.materials.new("g"); gm.use_nodes=True; gobo(gm.node_tree,gm.node_tree.nodes,gm.node_tree.links); go.data.materials.append(gm)
for v in("visible_camera","visible_diffuse","visible_glossy","visible_transmission"): setattr(go,v,False)
# ---- 海底（岩まじりの砂）
from mathutils import noise
N=170; gx=np.linspace(-11,13,N); gy=np.linspace(-4,20,N); V=[]
for a_ in gx:
    for b_ in gy:
        h=.35*noise.noise((a_*.25,b_*.25,3)); rk=max(0,noise.noise((a_*.55,b_*.55,9))-.08); h+=2.6*rk*(.7+.5*abs(noise.noise((a_*2.1,b_*2.1,5))))+.10*noise.noise((a_*3.1,b_*3.1,1)); V.append((a_,b_,FLOOR+h))
idx=np.arange(N*N).reshape(N,N); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4).tolist()
def sea(nt,n,l):
    p=P(nt); tc=n.new("ShaderNodeTexCoord"); z=n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value=3; z.inputs["Detail"].default_value=2; l.new(tc.outputs["Object"],z.inputs["Vector"]); r=n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(.05,.06,.04,1); r.color_ramp.elements[1].position=.65; r.color_ramp.elements[1].color=(.36,.31,.20,1); l.new(z.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs["Base Color"]); p.inputs["Roughness"].default_value=.95
    _mesh("sea",(np.array(V),q),mat("sea",sea))
# ---- 漂う粒・泡
rng=np.random.default_rng(3); ico=[]
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); io=bpy.context.object; IV=np.array([v.co for v in io.data.vertices]); IF=np.array([p.vertices for p in io.data.polygons]); bpy.data.objects.remove(io)
def balls(name,p,r,m):
    v=(p[:,None]+IV[None]*r[:,None,None]).reshape(-1,3); f=(IF[None]+np.arange(len(p))[:,None,None]*len(IV)).reshape(-1,3); return _mesh(name,(v,f.tolist()),m)
c0={"jig":(0.2,-.2),"minnow":(1.3,0),"tight":(1.3,0),"pencil":(1.5,-.5)}[SHOT]; k=1500
pp=np.stack([rng.uniform(-3,3,k)+c0[0],rng.uniform(-1.3,3,k),rng.uniform(-2,2,k)+c0[1]],-1); pp=pp[pp[:,2]<SURF-.05]; balls("snow",pp,rng.uniform(.0005,.0016,len(pp)),mat("snow",simple((.8,.85,.75),0,.8,0,.12)))
bm=mat("bub",lambda nt,n,l:(P(nt).inputs["Transmission Weight"].__setattr__("default_value",.85),P(nt).inputs["IOR"].__setattr__("default_value",.76),P(nt).inputs["Roughness"].__setattr__("default_value",.02),P(nt).inputs["Emission Color"].__setattr__("default_value",(.75,.95,1,1)),P(nt).inputs["Emission Strength"].__setattr__("default_value",.22)))
BB=[]
if SHOT=="pencil":   # 頭が水面を割って潜るとき、空気を抱えこむ → 体の後ろに泡の筋。大きい泡ほど速く浮く
    for i in range(1,len(T)):
        va,z=o[i,4],o[i,2]; hd=z+.075*math.sin(o[i,3])
        rate=26*max(0,va-.5)*math.exp(-max(0,-hd-.02)/.16)
        for _ in range(rng.poisson(rate*.25)):
            M=pose(T[i]); p=M@Vector((rng.uniform(-.09,.06),*(rng.normal(0,.013,2)))); r_=float(np.clip(rng.lognormal(-6.25,.5),.0006,.0065)); u=min(.32,.10+34*r_); BB.append((T[i],*p,r_,u,*(rng.normal(0,.035,2)),va*.35*math.cos(o[i,3])))
BB=np.array(BB) if BB else np.zeros((0,9)); bobj=None
def bubbles(t):
    global bobj
    if not len(BB): return
    if bobj: me=bobj.data; bpy.data.objects.remove(bobj); bpy.data.meshes.remove(me); bobj=None
    a=t-BB[:,0]; k=a>0; b=BB[k]; a=a[k]
    if not len(b): return
    p=np.stack([b[:,1]+b[:,8]*.18*(1-np.exp(-a/.18))+b[:,6]*a**.5*.6,b[:,2]+b[:,7]*a**.5*.6+.004*np.sin(9*a+b[:,1]*60),b[:,3]+b[:,5]*np.maximum(0,a-.08)],-1); top=wave(p[:,0],p[:,1],t)-.004; ok=(p[:,2]<top)|(p[:,2]-top<.12*b[:,5]*4); p[:,2]=np.minimum(p[:,2],top); 
    if ok.sum(): bobj=balls("bub",p[ok],b[ok,4],bm)
SCH=[]
if SHOT!="pencil":
    ld=lambda p:p
    src=os.environ.get("REPO","/home/user/fishingbase-japan")+"/scripts/cg/vendor/fishkit/fish/katakuchi.glb"
    try:
        import json,struct,tempfile
        by=open(src,"rb").read(); Lj=struct.unpack("<I",by[12:16])[0]; js=json.loads(by[20:20+Lj])
        for m_ in js["meshes"]:
            for pr_ in m_["primitives"]:
                for k_ in [k_ for k_ in pr_["attributes"] if k_.startswith("_")]: del pr_["attributes"][k_]
        jb=json.dumps(js,separators=(",",":")).encode(); jb+=b" "*((4-len(jb)%4)%4); rest=by[20+Lj:]
        fp=os.path.join(tempfile.gettempdir(),f"kt{os.getpid()}.glb"); open(fp,"wb").write(struct.pack("<III",0x46546C67,2,20+len(jb)+len(rest))+struct.pack("<II",len(jb),0x4E4F534A)+jb+rest)
        bpy.ops.import_scene.gltf(filepath=fp); fo=[o_ for o_ in bpy.context.selected_objects if o_.type=="MESH"][0]
        C=np.zeros(len(fo.data.vertices)*3); fo.data.vertices.foreach_get("co",C); C=C.reshape(-1,3); ex=C.max(0)-C.min(0); ax_=int(np.argmax(ex)); print("fish axis",ax_,ex)
        fk=.12/ex[ax_]
        for m_ in fo.data.materials: fogged(m_)
        for i in range(190):
            o_=bpy.data.objects.new("f",fo.data); sc.collection.objects.link(o_); g_=rng.normal(0,1,3); SCH.append((o_,g_*np.array((.95,.40,.34)),rng.uniform(0,6.28),rng.uniform(.85,1.15)*fk))
        fo.hide_render=True
    except Exception as ex_: print("fish Error",ex_)
def school(t):
    for o_,g_,ph,k_ in SCH:
        cx={"jig":-1.6+.55*(t-T0)*1.0,"minnow":.2+.5*(t-T0),"tight":.2+.5*(t-T0)}[SHOT]; cz={"jig":-.15,"minnow":-.25,"tight":-.25}[SHOT]; y0=3.2
        o_.location=(cx+g_[0]+.04*math.sin(2*t+ph),y0+g_[1]+.05*math.sin(1.3*t+ph),cz+g_[2]+.05*math.sin(1.1*t+ph)); o_.rotation_mode="XYZ"; o_.rotation_euler=(0,.10*math.sin(1.1*t+ph),.12*math.sin(9*t+ph)); o_.scale=(k_,)*3
# ---- カメラ
cd=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",cd); sc.collection.objects.link(cam); sc.camera=cam; cd.dof.use_dof=True; cd.clip_start=.02
def smooth(t,c,w=.5):
    ts=np.linspace(t-w,t+w,31); return float(np.mean(np.interp(ts,T,o[:,c])))
def camera(t):
    if SHOT=="jig": p=Vector((smooth(t,1),0,smooth(t,2,.13))); a=-.42+.16*t; d=.62; e=p+Vector((d*math.sin(a),-d*math.cos(a),-.13)); cd.lens=38
    elif SHOT in("minnow","tight"): p=Vector((smooth(t,1,.35)+.02,smooth(t,2,.35),-.03)); e=p+Vector((.36-.05*t,-.36,.10)); cd.lens=34
    else: p=Vector((smooth(t,1,.45)+.06,pose.lat(t)*.8,min(-.10,smooth(t,2,.4)-.03))); p.z+=.05; e=p+Vector((.30-.10*t,-.50,-.46)); cd.lens=27
    cam.location=e; cam.rotation_mode="QUATERNION"; cam.rotation_quaternion=(p-e).to_track_quat("-Z","Y"); cd.dof.focus_distance=(root.matrix_world.translation-e).length if False else (p-e).length; cd.dof.aperture_fstop=14
def setall(t):
    M=pose(t); root.location=M.to_translation(); root.rotation_quaternion=M.to_quaternion()
    for i,(e,tl) in enumerate(swing):   # 針は水の抵抗で遅れてゆれる
        M0=pose(max(0,t-.07)); dq=(M.to_quaternion().inverted()@M0.to_quaternion()).to_euler(); v=math.hypot(at(t,4),at(t,5)); e.rotation_mode="XYZ"
        back=-1.05*min(1,max(0,at(t,4))/1.0)*(1 if not(SHOT=="jig") else .2)
        e.rotation_euler=(.9*dq.x+.10*math.sin(7*t+i),.8*dq.y,back-(0 if SHOT=="jig" else .9*dq.z)+(-.5 if (tl and SHOT!="jig") else 0))
    line(t,M); camera(t); return M
NF=int((T1-T0)/SLOW*FPS); print("frames",NF)
for f in range(F0,min(F1,NF)+1,STEP):
    t=T0+(f-1)/FPS*SLOW
    for df in(-1,0,1):   # 動きのぶれ用に前後のコマをキーに
        setall(max(0,t+df/FPS*SLOW))
        for ob in[root,cam]+[e for e,_ in swing]:
            ob.keyframe_insert("location",frame=f+df); ob.keyframe_insert("rotation_quaternion" if ob.rotation_mode=="QUATERNION" else "rotation_euler",frame=f+df)
    setall(t); sc.frame_set(f); line(t,pose(t))
    z=wave(X.ravel(),Y.ravel(),t); co=np.stack([X.ravel(),Y.ravel(),z],-1); sm.vertices.foreach_set("co",co.ravel()); sm.update(); gm.node_tree.nodes["V"].inputs[1].default_value=(t*.12,t*.05,t*.45); smat.node_tree.nodes["W"].inputs["W"].default_value=t*.6
    bubbles(t); school(t); t0=time.time(); sc.render.filepath=f"{OUT}/{f:04d}.png"; bpy.ops.render.render(write_still=True); print("F",f,round(time.time()-t0,1),flush=True)
