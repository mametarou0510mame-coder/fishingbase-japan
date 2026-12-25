# 本編の書き出し（bpy・Cycles CPU）： python3 film.py カット名 開始 終了 出力先 [samples] [とばし]   カットは clips.py
import bpy, sys, math, os, time, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))   # lures.py
import lures
from lures import sweep, body_geo, treble_geo, hook_geo, _mesh
from mathutils import Matrix, Vector
import clips
CL,F0,F1,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; SMP=int(sys.argv[5]) if len(sys.argv)>5 else 24
STEP=int(sys.argv[6]) if len(sys.argv)>6 else 1
C=clips.CLIPS[CL]; SHOT=C["env"]; FPS=24; os.makedirs(OUT,exist_ok=True)
TM=lambda f: float(np.interp(f,[q[0]*FPS for q in C["tm"]],[q[1] for q in C["tm"]]))    # コマ番号 → 動きの時刻
D=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"acts.npz")); HIT=C.get("hit"); STOPV=C.get("rise",0.); T0=TM(0)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine="CYCLES"; cy=sc.cycles; cy.device="CPU"; cy.samples=SMP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
cy.use_denoising=True; cy.denoiser="OPENIMAGEDENOISE"; cy.max_bounces=4; cy.diffuse_bounces=1; cy.glossy_bounces=2; cy.transmission_bounces=3; cy.transparent_max_bounces=8
cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.use_persistent_data=True; sc.render.threads_mode="FIXED"; sc.render.threads=1 if os.environ.get("ONE") else 4
sc.render.resolution_x,sc.render.resolution_y=[int(v) for v in (os.environ.get("RES") or "%dx%d"%tuple(int(v*float(os.environ.get("K","1"))) for v in C["res"])).split("x")]; sc.render.fps=FPS; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=96
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.35
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=C.get('shutter',.25)
SURF={"jig":9.,"minnow":1.6,"tight":1.6,"pencil":0.}[SHOT]; FLOOR=SURF-{"jig":15.,"minnow":2.75,"tight":2.75,"pencil":6.}[SHOT]
FOG=.20; DEEP=(.0015,.022,.050) if SHOT=='jig' else (.0025,.036,.062) if SHOT=='minnow' else (.0035,.052,.100); MID=(.008,.115,.185) if SHOT=='jig' else (.014,.165,.225) if SHOT=='minnow' else (.012,.150,.225)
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
root=bpy.data.objects.new("lure",None); sc.collection.objects.link(root)
import models
KIND={"jig":"jig","minnow":"minnow","tight":"minnow","pencil":"pencil"}[SHOT]; MD=models.build(KIND,fogged); L=MD["L"]; EYE=Vector(MD["eye"]); parts=MD["parts"]; swing=MD["swing"]
for e,_ in swing: e.parent=root
for o in parts:
    o.parent=root
    if C.get('nolip') and o.name.startswith('lip'): o.hide_render=True
if os.environ.get("HIDE"):   # サムネの背景用：ルアーと糸を消す
    for o in bpy.data.objects:
        if o.type=="MESH": o.hide_render=True
# ---- 動き（計算の結果）→ 位置と向き
o=D[C["act"]].astype(np.float64); T=o[:,0]
def at(t,c): return float(np.interp(t,T,o[:,c]))
WF=np.concatenate([[0],np.cumsum(np.abs(np.diff(T))*np.hypot(o[1:,4],o[1:,5]))])   # 進んだ道のり（首振り・傾きの位相は速さに比例）
ZS=np.concatenate([[0],np.cumsum(np.diff(T)*(1-np.clip(np.hypot(o[1:,4],o[1:,5])/.35,0,1)))])   # 止まっている間の浮き沈み
def free(t):
    x,y,a,va,vn,w=[at(t,i) for i in(1,2,3,4,5,6)]; sp=math.hypot(va,vn); s=float(np.interp(t,T,WF))
    if SHOT=="jig":
        M=Matrix.Translation((x,0,y))@Matrix.Rotation(math.pi/2,4,"X").to_4x4()     # 体の上(+y)→世界の +z
        R=Matrix.Rotation(-a,4,"Y")@Matrix.Rotation(math.pi/2,4,"X")
        hz=abs(math.cos(a)); roll=hz*(math.radians(32)+math.radians(46)*math.sin(2*math.pi*.2*s/.027)) + (1-hz)*math.radians(15)*math.sin(4*t)   # 横を向くと平たい面で水を受け、ゆれる
        if C.get('jw'): roll=math.radians(24)*C['jw']*math.sin(2*math.pi*s/.19)+math.radians(20); R=Matrix.Rotation(math.radians(5)*C['jw']*math.sin(2*math.pi*s/.19+.6),4,"Z")@R      # 糸が張ったままの時は、小さくふるえる
        return Matrix.Translation((x,0,y))@R@Matrix.Rotation(roll,4,"X")
    if SHOT in("minnow","tight"):
        ph=2*math.pi*s/.105; am=min(1,sp/.6); roll=am*math.radians(17)*C.get('wob',1)*math.sin(ph)-max(-1.15,min(1.15,.16*w*1.0+1.1*vn/.35*min(1,abs(vn)/.1)))*(1 if SHOT=="minnow" else .5)
        for tj,k_ in C.get('flash',[]): d_=t-tj; roll+=math.radians(78)*k_*math.exp(-(d_/.13)**2)      # しゃくった直後の横倒し
        yaw=a*C.get('yawk',1)+am*math.radians(6.5)*C.get('wob',1)*math.sin(ph)
        for tj,k_ in C.get('chi',[]):      # 泳ぎの破綻：体が横に倒れ、進む向きがそれて、また戻る
            d_=t-tj; g_=math.exp(-(d_/.17)**2) if d_<0 else math.exp(-(d_/.30)**2); roll+=math.radians(82)*k_*g_; yaw+=math.radians(34)*k_*(math.exp(-((d_+.02)/.15)**2)-.55*math.exp(-((d_-.42)/.22)**2)); y+=.085*k_*.5*(1+math.tanh(d_/.13))*math.exp(-max(0,d_-.1)/.55)
        k=1-min(1,sp/.35); zz=STOPV*float(np.interp(t,T,ZS)); return Matrix.Translation((x,y,zz))@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(math.radians(7)*(1-k)-math.radians(C.get('nose',0))*k,4,"Y")@Matrix.Rotation(math.pi/2,4,"X")@Matrix.Rotation(roll,4,"X")
    # ダイビングペンシル：鉛直面の計算＋左右のS字（水平面の計算で出た周期：進む道のり約1.9mで1往復・±25度）
    k=min(1,max(0,va-.2)/.8)*max(0,math.cos(a)); ph=2*math.pi*s/1.25
    lat=free.lat(t); yaw=math.radians(24)*k*math.cos(ph)
    return Matrix.Translation((x,lat,y))@Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(-a,4,"Y")@Matrix.Rotation(math.pi/2,4,"X")@Matrix.Rotation(-math.radians(28)*k*math.cos(ph)+math.radians(6)*math.sin(3*t),4,"X")
if SHOT=="pencil":
    k=np.clip((o[:,4]-.2)/.8,0,1)*np.clip(np.cos(o[:,3]),0,1); lt=np.concatenate([[0],np.cumsum(np.diff(T)*np.maximum(o[1:,4],0)*np.sin(np.radians(24)*k[1:]*np.cos(2*np.pi*WF[1:]/1.25)))]); free.lat=lambda t: float(np.interp(t,T,lt))
# ---- 魚：頭の向きと速さの表を足し合わせて、食う瞬間に口がルアーへ届く道すじを作る
import fish3d
FI=None
def eul(yaw,pit,rol=0.): return Matrix.Rotation(yaw,4,"Z")@Matrix.Rotation(-pit,4,"Y")@Matrix.Rotation(math.pi/2,4,"X")@Matrix.Rotation(rol,4,"X")
if HIT:
    FI=fish3d.Fish(HIT["fish"],HIT["len"],fogged); TB=HIT["t"]; B=free(TB)@Vector(HIT.get("aim",(0,0,0)))
    tb=np.array(HIT["path"],float); S_=np.linspace(-3.5,6,3801); q_=lambda c: np.convolve(np.pad(np.interp(S_,tb[:,0],tb[:,c]),40,mode="edge"),np.ones(81)/81,"valid")
    YW,PT,SPD=np.radians(q_(1)),np.radians(q_(2)),q_(3); i0=int(np.argmin(abs(S_))); ds=S_[1]-S_[0]
    DR=np.stack([np.cos(YW)*np.cos(PT),np.sin(YW)*np.cos(PT),np.sin(PT)],1)*SPD[:,None]; PS=np.cumsum(DR,0)*ds; PS=PS-PS[i0]+np.array(B)
    PH=np.cumsum(.6+SPD*1.25/HIT["len"]*.8)*ds; TB_=np.convolve(np.gradient(YW,ds)/np.maximum(SPD,.7),np.ones(161)/161,"same")*HIT["len"]
    sfi=lambda s,A: np.array([np.interp(s,S_,A[:,i]) for i in range(A.shape[1])]) if A.ndim>1 else float(np.interp(s,S_,A))
    TIP=None
def fishM(t):
    s=t-TB; pos=sfi(s,PS); shake=math.radians(HIT.get("shake",16)*1.5)*math.sin(2*math.pi*2.6*s)*min(1,max(0,s-.12)/.2)*math.exp(-max(0,s-.3)/1.6)
    R=eul(sfi(s,YW)+shake,sfi(s,PT),math.radians(HIT.get("roll",0))*min(1,max(0,s)/.3)); sc_=FI.scale; tip=Vector((FI.sn-.012*FI.len,float(FI.d["ms"][1])*.5,0))*sc_
    return Matrix.Translation(Vector(pos))@R@Matrix.Translation(-tip),shake
def swim(t):
    if not FI: return
    s=t-TB; M,sh=fishM(t); mo=float(np.interp(s,[-.26,-.07,.012,.07,.34,.6],[0,1,1,.20,.16,HIT.get("open",.16)]))
    sp=sfi(s,SPD); FI.pose(M,sfi(s,PH),min(1.,.30+.28*sp),float(np.clip(-sfi(s,TB_)*1.0-sh*1.2,-1.1,1.1)),mo,.26*float(np.interp(s,[-.15,.0,.12,.5],[0,.6,1,.1])),.35+.6*float(np.interp(s,[-.3,0,.4],[0,1,.3])),.6+.4*(s>-.2))
def mouthM(t): return fishM(t)[0]@Matrix.Translation(Vector((FI.sn-.012*FI.len,float(FI.d["ms"][1])*.5,0))*FI.scale)
def heldM(t):
    """口にかかったあとの、ルアーの位置（魚の口を基準）"""
    M,_=fishM(t); s=t-TB; tip=Vector((FI.sn-.012*FI.len,float(FI.d["ms"][1])*.5,0))*FI.scale
    def K(h): dx,dy,dz,yw,pt,rl=h; return Matrix.Translation(tip+Vector((dx,dy,dz)))@Matrix.Rotation(math.radians(yw),4,"Y")@Matrix.Rotation(math.radians(pt),4,"Z")@Matrix.Rotation(math.radians(rl)+.12*math.sin(9*s),4,"X")
    a=K(HIT["bite"]); b=K(HIT["hold"]); u=min(1,max(0,(s-.22)/.22)); u=u*u*(3-2*u); return M@a.lerp(b,u)
def pose(t):
    if not HIT or t<TB-.03: return free(t)
    u=min(1,(t-TB+.03)/.05); H=heldM(t); F_=free(t) if t<TB+.03 else H
    return F_.lerp(H,u) if u<1 else H
root.rotation_mode="QUATERNION"
# ---- 糸（ゆるむと、たわむ）
LV=mat("line",simple((.75,.95,.85),0,.3,1,.25)); cu=bpy.data.curves.new("line","CURVE"); cu.dimensions="3D"; cu.bevel_depth=.00032 if SHOT!="pencil" else .0006; sp_=cu.splines.new("POLY"); sp_.points.add(139); lo=bpy.data.objects.new("line",cu); lo.cycles.use_motion_blur=not C.get('lnb'); sc.collection.objects.link(lo); cu.materials.append(LV)
def line(t,M):
    e=M@EYE; slack=max(0.,-at(t,8)-.02) if not(HIT and t>TB+.05) and t>C.get('taut',-1) else 0.; 
    tip={"jig":Vector((0,0,5.5)) if 'la' not in C else e+Vector((math.cos(math.radians(C['la'])),0,math.sin(math.radians(C['la']))))*6,"minnow":Vector((at(t,1)+4,0,.9)),"tight":Vector((at(t,1)+4,0,.9)),"pencil":Vector((at(t,1)+5,0,C.get("tip",.45)))}[SHOT]
    if HIT and t>TB: tip=tip.lerp(e+Vector(HIT["pull"])*4,min(1,(t-TB)/.25))
    e0=e
    if C.get('hl'): lo.visible_transmission=lo.visible_glossy=e.z>-.02      # 潜っている間は、水面の上の糸を見せない（二重に見えるため）
    if HIT and t>TB and HIT.get('via'): e=e.lerp(mouthM(t)@Vector(HIT['via']),min(1,(t-TB)/.06))      # 糸は、口の前から出る
    ln=(tip-e).length; dr=(tip-e)/ln; a1=dr.cross(Vector((0,1,0))).normalized(); a2=dr.cross(a1); k=min(1,max(0,slack)/.10); A=.030*math.sqrt(k); hd=(M.to_quaternion()@Vector((1,0,0)))
    for i in range(140):
        u=(i/139)**2.6; d=u*ln; en=(1-math.exp(-d/.05))*math.exp(-d/.75); b=4*u*(1-u)
        q=e+dr*d+a1*(A*en*math.sin(2*math.pi*d/.27+.9*t)*1.1+.30*math.sqrt(k)*b*math.sin(5*u))+a2*(A*en*math.sin(2*math.pi*d/.36+1.3-.7*t)+.30*math.sqrt(k)*b*math.sin(7*u+1))
        if k>0: q+=(hd-dr)*(.030*k*d/.03*math.exp(-d/.03))      # ゆるむと、糸は頭の向きへ出てから曲がる
        if SHOT=="pencil" and slack>.0 and i>0: h_=.012+max(0,e.z-.012)*math.exp(-(d/.30)**2); q.z=q.z+((h_-.02*math.log1p(math.exp(min(30,(h_-q.z)/.02))))-q.z)*min(1,slack/.05)*(1-math.exp(-d/.04))   # 水面にそって、なめらかに
        if e0 is not e and i<12: q=e0.lerp(e,i/12)
        sp_.points[i].co=(*q,1)
# ---- 水面（下から見上げる）・空
def surf(nt,n,l):
    for x in list(n): n.remove(x)
    out=n.new("ShaderNodeOutputMaterial"); g=n.new("ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value=1.33; g.inputs["Roughness"].default_value=0.02; g.inputs["Color"].default_value=(.62,.93,1,1)
    tc=n.new("ShaderNodeTexCoord"); nz=n.new("ShaderNodeTexNoise"); nz.noise_dimensions="4D"; nz.inputs["Scale"].default_value=5; nz.inputs["Detail"].default_value=2; l.new(tc.outputs["Object"],nz.inputs["Vector"]); nz.name="W"
    b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.32; b.inputs["Distance"].default_value=.05; l.new(nz.outputs[0],b.inputs["Height"]); l.new(b.outputs[0],g.inputs["Normal"])
    if SHOT=="pencil":
        ge=n.new("ShaderNodeNewGeometry"); ds_=n.new("ShaderNodeVectorMath"); ds_.operation="DISTANCE"; ds_.name="C"; l.new(ge.outputs["Position"],ds_.inputs[0]); mr=n.new("ShaderNodeMapRange"); mr.interpolation_type="SMOOTHSTEP"; mr.inputs[1].default_value=.07; mr.name='R'; mr.inputs[2].default_value=.34; mr.inputs[3].default_value=1.02; mr.inputs[4].default_value=1.33; l.new(ds_.outputs["Value"],mr.inputs[0]); l.new(mr.outputs[0],g.inputs["IOR"])
    tr=n.new("ShaderNodeBsdfTransparent"); lp=n.new("ShaderNodeLightPath"); mx=n.new("ShaderNodeMixShader"); l.new(lp.outputs["Is Shadow Ray"],mx.inputs[0]); l.new(g.outputs[0],mx.inputs[1]); l.new(tr.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs["Surface"])
    if C.get('far'):      # 遠くの水面は、水の色へとけこませる（板のはしを見せない）
        cdn=n.new("ShaderNodeCameraData"); m2=n.new("ShaderNodeMapRange"); m2.interpolation_type="SMOOTHSTEP"; m2.inputs[1].default_value=1.2; m2.inputs[2].default_value=4.6; l.new(cdn.outputs["View Distance"],m2.inputs[0]); t2=n.new("ShaderNodeBsdfTransparent"); mz=n.new("ShaderNodeMixShader"); l.new(m2.outputs[0],mz.inputs[0]); l.new(mx.outputs[0],mz.inputs[1]); l.new(t2.outputs[0],mz.inputs[2]); l.new(mz.outputs[0],out.inputs["Surface"])
G=180; g=np.linspace(-9,9,G); X,Y=np.meshgrid(g+1.5,g,indexing="ij"); idx=np.arange(G*G).reshape(G,G); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4)   # 法線は上（空気の側）
def wave(x,y,t):
    z=0
    for A,k,d,w,p in((.045,1.3,.3,3.6,0),(.022,2.7,-.7,5.1,1),(.012,5.1,1.2,7.0,2),(.006,9.3,.1,9.5,3)): z=z+A*np.sin(k*(x*math.cos(d)+y*math.sin(d))-w*t+p)
    return z
sm=bpy.data.meshes.new("s"); sm.from_pydata(np.stack([X.ravel(),Y.ravel(),0*X.ravel()],-1).tolist(),[],q.tolist()); sm.polygons.foreach_set("use_smooth",[True]*len(sm.polygons)); so=bpy.data.objects.new("surf",sm); sc.collection.objects.link(so); so.location.z=SURF; so.hide_render=SHOT!='pencil'; smat=mat("surf",surf); sm.materials.append(smat)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; nt=w.node_tree; n,l=nt.nodes,nt.links; bg=next(x for x in n if x.type=="BACKGROUND")
ge=n.new("ShaderNodeNewGeometry"); sx=n.new("ShaderNodeSeparateXYZ"); l.new(ge.outputs["Incoming"],sx.inputs[0]); r=n.new("ShaderNodeValToRGB"); mr=n.new("ShaderNodeMapRange"); mr.inputs[1].default_value=1; mr.inputs[2].default_value=-1; l.new(sx.outputs["Z"],mr.inputs[0]); l.new(mr.outputs[0],r.inputs[0])
e=r.color_ramp.elements; e[0].position=.2; e[0].color=(.001,.012,.028,1); e[1].position=1; e[1].color=(.75,1.45,1.9,1)
for q_,c in((.44,(.002,.03,.06)),(.62,(.010,.13,.21)),(.88,(.06,.40,.62))): x=e.new(q_); x.color=(*c,1)
l.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.15
# ---- 太陽：ゆらぐ網目の光（水面のコースティクスの代わり）
bpy.ops.object.light_add(type="SUN",rotation=(math.radians(22),math.radians(-18),0)); sun=bpy.context.object; sun.data.energy=9; sun.data.angle=.02
bpy.ops.object.light_add(type="AREA",location=(1,-2.5,.8),rotation=(math.radians(70),0,0)); fl=bpy.context.object; FE=13*C.get('key',1); fl.data.energy=FE; fl.data.size=1.5; fl.data.color=(.80,.95,1)   # カメラのななめ上から当てる光（毎コマ、カメラについて動く）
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
        h=.35*noise.noise((a_*.25,b_*.25,3)); rk=max(0,noise.noise((a_*.55,b_*.55,9))-.08); h+=(2.6 if SHOT in('jig','pencil') else 2.3)*rk*(.7+.5*abs(noise.noise((a_*2.1,b_*2.1,5))))+.10*noise.noise((a_*3.1,b_*3.1,1)); V.append((a_,b_,FLOOR+h))
idx=np.arange(N*N).reshape(N,N); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4).tolist()
def sea(nt,n,l):
    p=P(nt); tc=n.new("ShaderNodeTexCoord"); z=n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value=3; z.inputs["Detail"].default_value=2; l.new(tc.outputs["Object"],z.inputs["Vector"]); r=n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(.05,.06,.04,1); r.color_ramp.elements[1].position=.65; r.color_ramp.elements[1].color=(.36,.31,.20,1); l.new(z.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs["Base Color"]); p.inputs["Roughness"].default_value=.95; z2=n.new("ShaderNodeTexNoise"); z2.inputs["Scale"].default_value=22; z2.inputs["Detail"].default_value=5; l.new(tc.outputs["Object"],z2.inputs["Vector"]); bb=n.new("ShaderNodeBump"); bb.inputs["Distance"].default_value=.05; bb.inputs["Strength"].default_value=.8; l.new(z2.outputs[0],bb.inputs["Height"]); l.new(bb.outputs[0],p.inputs["Normal"])
    _mesh("sea",(np.array(V),q),mat("sea",sea))
# ---- 海藻（ミノーの場面。根元は岩、先ほどゆれる）
WEED=None
if SHOT in("minnow","tight"):
    rw=np.random.default_rng(5); hz=np.array(V)[:,2].reshape(N,N); WB=[]; WF_=[]; WP=[]
    for c_ in range(46):
        cx,cy_=rw.uniform(-3.2,6.5),rw.uniform(1.,6.5)
        for b_ in range(rw.integers(9,20)):
            x_,y_=cx+rw.normal(0,.12),cy_+rw.normal(0,.12); z_=np.interp(x_,gx,hz[:,int(np.clip(np.searchsorted(gy,y_),0,N-1))])-.03; ht=rw.uniform(.35,.95); wd=rw.uniform(.014,.030); az=rw.uniform(0,6.28); lean=rw.normal(0,.22,2); n0=len(WB)
            for i in range(15):
                u=i/14; w_=wd*(.35+.65*math.sin(math.pi*min(1,u*.9+.1)))*(1+.22*math.sin(17*u+az)); 
                for s_ in(-1,1): WB.append((x_+lean[0]*u*u+s_*w_*math.cos(az+1.2*u),y_+lean[1]*u*u+s_*w_*math.sin(az+1.2*u),z_+ht*u*(1-.10*u))); WP.append((u,x_,y_,az))
            WF_+=[(n0+2*i,n0+2*i+1,n0+2*i+3,n0+2*i+2) for i in range(14)]
    WB=np.array(WB); WP=np.array(WP)
    def weed(nt,n,l):
        p=P(nt); oi=n.new("ShaderNodeTexCoord"); z=n.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value=4; l.new(oi.outputs["Object"],z.inputs["Vector"]); r=n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(.045,.050,.010,1); r.color_ramp.elements[1].position=.65; r.color_ramp.elements[1].color=(.26,.21,.05,1); l.new(z.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs["Base Color"]); p.inputs["Roughness"].default_value=.45; p.inputs["Subsurface Weight"].default_value=0
    WEED=_mesh("weed",(WB,WF_),mat("weed",weed))
def sway(t):
    if WEED is None: return
    u,x_,y_,az=WP.T; k=u**1.6; c_=WB.copy(); c_[:,0]+=k*(.16*np.sin(1.5*t+.8*x_+.5*y_)+.03*np.sin(3.1*t+az)); c_[:,1]+=k*.05*np.sin(1.1*t+az); WEED.data.vertices.foreach_set("co",c_.ravel()); WEED.data.update()
# ---- 漂う粒・泡
rng=np.random.default_rng(3); ico=[]
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2 if SHOT=='pencil' else 1,radius=1); io=bpy.context.object; IV=np.array([v.co for v in io.data.vertices]); IF=np.array([p.vertices for p in io.data.polygons]); bpy.data.objects.remove(io)
def balls(name,p,r,m):
    v=(p[:,None]+IV[None]*r[:,None,None]).reshape(-1,3); f=(IF[None]+np.arange(len(p))[:,None,None]*len(IV)).reshape(-1,3); return _mesh(name,(v,f.tolist()),m)
c0=C.get("c0",{"jig":(0.2,-.4),"minnow":(1.3,0),"pencil":(1.5,-.5)}[SHOT]); k=1500
pp=np.stack([rng.uniform(-3,3,k)+c0[0],rng.uniform(-1.3,3,k),rng.uniform(-2,2,k)+c0[1]],-1); pp=pp[pp[:,2]<SURF-.05]; balls("snow",pp,rng.uniform(.0005,.0016,len(pp)),mat("snow",simple((.8,.85,.75),0,.8,0,.12)))
bm=mat("bub",lambda nt,n,l:(P(nt).inputs["Transmission Weight"].__setattr__("default_value",.85),P(nt).inputs["IOR"].__setattr__("default_value",.76),P(nt).inputs["Roughness"].__setattr__("default_value",.02),P(nt).inputs["Emission Color"].__setattr__("default_value",(.75,.95,1,1)),P(nt).inputs["Emission Strength"].__setattr__("default_value",.10)))
BB=[]
if SHOT=="pencil":   # 頭が水面を割って潜るとき、空気を抱えこむ → 体の後ろに泡の筋。大きい泡ほど速く浮く
    for i in range(1,len(T)):
        va,z=o[i,4],o[i,2]; hd=z+.075*math.sin(o[i,3])
        rate=26*max(0,va-.5)*math.exp(-max(0,-hd-.02)/.16)
        for _ in range(rng.poisson(rate*.25)):
            M=pose(T[i]); p=M@Vector((rng.uniform(-.09,.06),*(rng.normal(0,.013,2)))); r_=float(np.clip(rng.lognormal(-6.25,.5),.0005,.0042)); u=min(.32,.10+34*r_); BB.append((T[i],*p,r_,u,*(rng.normal(0,.035,2)),va*.35*math.cos(o[i,3])))
if HIT:
    for _ in range(HIT.get("bub",260)):
        s_=float(rng.exponential(.12)); t_=TB+.01+s_; M,_s=fishM(t_); gl=rng.random()<.18; x_=(FI.sn-(.20 if gl else .02)*FI.len)*FI.scale; p=M@Vector((x_,rng.normal(-.01,.012),(rng.choice([-1,1])*.055*HIT["len"]/.8 if gl else rng.normal(0,.018)))); r_=float(np.clip(rng.lognormal(-6.35,.55),.0005,.0045)); d_=rng.normal(0,.12,3); BB.append((t_,*p,r_,min(.32,.10+34*r_),*(d_[:2]),d_[2]))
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
if C.get("school",1):
    ld=lambda p:p
    src=os.environ.get("REPO","/home/user/fishingbase-japan")+"/scripts/cg/vendor/fishkit/fish/aji_lo.glb"
    try:
        import json,struct,tempfile
        by=open(src,"rb").read(); Lj=struct.unpack("<I",by[12:16])[0]; js=json.loads(by[20:20+Lj])
        for m_ in js["meshes"]:
            for pr_ in m_["primitives"]:
                for k_ in [k_ for k_ in pr_["attributes"] if k_.startswith("_")]: del pr_["attributes"][k_]
        jb=json.dumps(js,separators=(",",":")).encode(); jb+=b" "*((4-len(jb)%4)%4); rest=by[20+Lj:]
        fp=os.path.join(tempfile.gettempdir(),f"kt{os.getpid()}.glb"); open(fp,"wb").write(struct.pack("<III",0x46546C67,2,20+len(jb)+len(rest))+struct.pack("<II",len(jb),0x4E4F534A)+jb+rest)
        bpy.ops.import_scene.gltf(filepath=fp); fo=[o_ for o_ in bpy.context.selected_objects if o_.type=="MESH"][0]
        CO=np.zeros(len(fo.data.vertices)*3); fo.data.vertices.foreach_get("co",CO); CO=CO.reshape(-1,3); ex=CO.max(0)-CO.min(0); ax_=int(np.argmax(ex)); print("fish axis",ax_,ex)
        fk=.14/ex[ax_]
        for m_ in fo.data.materials:
            n_,l_=m_.node_tree.nodes,m_.node_tree.links; p_=next(x for x in n_ if x.type=="BSDF_PRINCIPLED"); al=p_.inputs["Alpha"].links[0].from_socket if p_.inputs["Alpha"].links else None
            bc=p_.inputs['Base Color'].links[0].from_socket; mu=n_.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; l_.new(bc,mu.inputs[6]); mu.inputs[7].default_value=(1.1,1.45,1.75,1); l_.new(mu.outputs[2],p_.inputs['Base Color'])
            if al: l_.remove(p_.inputs["Alpha"].links[0]); p_.inputs["Alpha"].default_value=1
            fogged(m_)
            if al: ou=next(x for x in n_ if x.type=="OUTPUT_MATERIAL"); sr=ou.inputs["Surface"].links[0].from_socket; t_=n_.new("ShaderNodeBsdfTransparent"); x_=n_.new("ShaderNodeMixShader"); l_.new(al,x_.inputs[0]); l_.new(t_.outputs[0],x_.inputs[1]); l_.new(sr,x_.inputs[2]); l_.new(x_.outputs[0],ou.inputs["Surface"])
        for i in range(C.get('school',46)):
            o_=bpy.data.objects.new("f",fo.data); sc.collection.objects.link(o_); g_=rng.normal(0,1,3); SCH.append((o_,g_*np.array((.75,.42,.26)),rng.uniform(0,6.28),rng.uniform(.85,1.15)*fk))
        fo.hide_render=True
    except Exception as ex_: print("fish Error",ex_)
def school(t):
    for o_,g_,ph,k_ in SCH:
        cx,y0,cz=C.get("sch",(0,1.9,-.1)); cx+=.35*(t-7)*C.get("schv",1); z_=C.get('schf',0)*root.location.z; cz+=z_
        o_.location=(cx+g_[0]+.04*math.sin(2*t+ph),y0+g_[1]+.05*math.sin(1.3*t+ph),cz+g_[2]+.05*math.sin(1.1*t+ph)); o_.rotation_mode="XYZ"; o_.rotation_euler=(0,.10*math.sin(1.1*t+ph),.12*math.sin(9*t+ph)); o_.scale=(k_,)*3
# ---- カメラ
cd=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",cd); sc.collection.objects.link(cam); sc.camera=cam; cd.dof.use_dof=True; cd.clip_start=.02
def smooth(t,c,w=.5):
    ts=np.linspace(t-w,t+w,31); return float(np.mean(np.interp(ts,T,o[:,c])))
def camera(t,f):
    u=f/(C["sec"]*FPS); p,e,lens=C["cam"](clips.X(t=t,f=f,u=u,s=lambda c,w=.4:smooth(t,c,w),lure=pose(t).to_translation(),lat=getattr(free,"lat",lambda t:0.),mouth=(fishM(t)[0]@Vector((FI.sn*FI.scale*.55,0,0)) if FI else None),V=Vector,tb=(t-TB if HIT else 0)))
    cd.lens=lens*C.get("zoom",1)
    rt=(p-e).cross(Vector((0,0,1))).normalized(); fl.data.energy=FE*(1+2.2*sum(math.exp(-((t-tj-.02)/.05)**2) for tj,_ in C.get('flash',[]))); fl.location=e+Vector((0,0,.55))-rt*.7-(p-e).normalized()*.3; fl.rotation_mode='QUATERNION'; fl.rotation_quaternion=(p-fl.location).to_track_quat('-Z','Y'); cam.location=e; cam.rotation_mode="QUATERNION"; cam.rotation_quaternion=(p-e).to_track_quat("-Z","Y"); cd.dof.focus_distance=(root.matrix_world.translation-e).length if False else (p-e).length; cd.dof.aperture_fstop=C.get('fstop',14)
def setall(t,f):
    M=pose(t); root.location=M.to_translation(); root.rotation_quaternion=M.to_quaternion()
    for i,(e,tl) in enumerate(swing):   # 針は水の抵抗で遅れてゆれる
        M0=pose(max(0,t-.07)) if not(HIT and t>TB-.03) else pose(max(TB+.03,t-.02)); dq=(M.to_quaternion().inverted()@M0.to_quaternion()).to_euler(); v=math.hypot(at(t,4),at(t,5)); e.rotation_mode="XYZ"
        back=-1.05*min(1,max(0,at(t,4) if not(HIT and t>TB) else .4)/1.0)*(1 if not(SHOT=="jig") else .2)
        if SHOT=='pencil' and not(HIT and t>TB): back=min(back,-1.32*max(0,math.sin(at(t,3)))-.12)      # 立っている間は、針の重さで下へたれる
        e.rotation_euler=(.9*dq.x+.10*math.sin(7*t+i),.8*dq.y,back-(0 if SHOT=="jig" else .9*dq.z)+(-.5 if (tl and SHOT!="jig") else 0))
        if SHOT=="jig": d=1 if i==0 else -1; e.rotation_euler=(max(-.35,min(.35,.5*dq.x)),d*(.04+min(.35,max(0,.8*dq.y*d))),max(-.30,min(.22,-.6*dq.z+.05*math.sin(6*t+2*i)+.05*d)))   # 体の両わきにそわせ、体にめりこませない
    line(t,M); camera(t,f); swim(t); return M
NF=round(C["sec"]*FPS); print("frames",NF)
for f in range(F0,min(F1,NF)+1,STEP):
    t=TM(f-1)
    for df in(-1,0,1):   # 動きのぶれ用に前後のコマをキーに
        setall(max(0,TM(f-1+df)),f-1+df)
        for ob in[root,cam,fl]+[e for e,_ in swing]:
            ob.keyframe_insert("location",frame=f+df); ob.keyframe_insert("rotation_quaternion" if ob.rotation_mode=="QUATERNION" else "rotation_euler",frame=f+df)
        cd.keyframe_insert("lens",frame=f+df); fl.data.keyframe_insert("energy",frame=f+df)
    setall(t,f-1); sc.frame_set(f); line(t,pose(t))
    te=(f-1)/FPS*.45+7   # 海（波・光・海藻）の時刻は、動きの時刻とは別に進める
    z=wave(X.ravel(),Y.ravel(),t if SHOT=="pencil" else te); co=np.stack([X.ravel(),Y.ravel(),z],-1); sm.vertices.foreach_set("co",co.ravel()); sm.update(); gm.node_tree.nodes["V"].inputs[1].default_value=(te*.12,te*.05,te*.45); smat.node_tree.nodes["W"].inputs["W"].default_value=te*.6
    if "C" in smat.node_tree.nodes: smat.node_tree.nodes["C"].inputs[1].default_value=pose(t).to_translation(); R_=smat.node_tree.nodes["R"]; dc=(cam.location-root.location).length; near=min(1,max(0,(dc-.62)/.25)); R_.inputs[1].default_value=.17+.55*near; R_.inputs[2].default_value=.42+1.5*near; R_.inputs[3].default_value=1.0   # 引いた絵では、ゆるやかに本物の屈折へ
    bubbles(t); school(te); sway(te); t0=time.time(); sc.render.filepath=f"{OUT}/{f:04d}.jpg"; bpy.ops.render.render(write_still=True); print("F",f,round(time.time()-t0,1),flush=True)
