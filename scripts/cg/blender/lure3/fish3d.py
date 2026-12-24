# Fish Kit の魚を Blender で泳がせる（three.js の頂点計算 SWIM_BODY の要る所だけを numpy に写した）
# f=Fish("buri",体長m,wrap) → f.pose(行列, phase, amp, bend, mouth(0〜1), gill, pect, dorsal)
import bpy, os, math, numpy as np
from mathutils import Matrix
HERE=os.path.dirname(os.path.abspath(__file__))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Fish:
    GAPE={"buri":.52,"hiramasa":.50,"seabass":.42}
    def __init__(s,k,L,wrap=lambda m:m):
        d=np.load(f"{HERE}/fishdata/{k}.npz"); s.k=k; s.d={q:d[q] for q in d.files}; d=s.d; s.len=float(d["len"]); s.sn=float(d["snout"]); s.scale=L/s.len
        P,N,uv,fin,piv,jaw=[d[q].astype(np.float64) for q in("P","N","uv","fin","piv","jaw")]; F=d["I"].astype(int); part=np.floor(fin[:,0]+.5)
        F,P,N,uv,fin,piv,jaw=s.cut(F,P,N,uv,fin,piv,jaw); part=np.floor(fin[:,0]+.5)
        F2=d["I2"].astype(int); us=np.unique(np.concatenate([F.ravel(),F2.ravel()])); mp=np.full(len(P),-1); mp[us]=np.arange(len(us)); F,F2=mp[F],mp[F2]; P,N,uv,fin,piv,jaw=[v[us] for v in(P,N,uv,fin,piv,jaw)]; part=part[us]
        s.P,s.N,s.fin,s.jaw,s.part=P,N,fin,jaw,part; s.piv=np.stack([piv[:,0],piv[:,2],-piv[:,1]],1)
        FA=np.concatenate([F,F2]); s.back=None
        me=bpy.data.meshes.new(k); me.from_pydata(P.tolist(),[],FA.tolist()); s.me=me; s.ob=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(s.ob)
        me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); li=np.zeros(len(me.loops),int); me.loops.foreach_get("vertex_index",li)
        a=me.uv_layers.new(name="atlas"); a.data.foreach_set("uv",np.stack([uv[li,0],1-uv[li,1]],1).ravel())
        hm,hb=d["hm"],d["hb"]; q=P[:,:2].copy(); mu=d["mu"]; ms=d["ms"]; j=part==8; dd=P[j,:2]-ms[:2]; c,sn=math.cos(mu[3]),math.sin(mu[3]); q[j]=ms[:2]+np.stack([dd[:,0]*c-dd[:,1]*sn,dd[:,0]*sn+dd[:,1]*c],1)
        hu=(np.stack([hm[0]-q[:,0]*hm[2],hm[1]-q[:,1]*hm[2]],1)-hb[:2])/hb[2:]; b=me.uv_layers.new(name="head"); b.data.foreach_set("uv",np.stack([hu[li,0],1-hu[li,1]],1).ravel())
        nz=np.abs(N[:,2])/np.maximum(np.linalg.norm(N,axis=1),1e-6); gx=float(d["g2"][0])
        hw=np.zeros(len(P)); b0=part==0
        if k!="seabass": hw[b0]=(ss(.18,.50,nz)*ss(s.sn-.255*s.len,s.sn-.215*s.len,P[:,0]))[b0]      # 顔の横は顔の写真、上と下は体の絵
        hw[part==6]=1; hw[part==8]=ss(.10,.40,nz)[part==8]; cw=(part==7)*1.
        for nm,v in(("hw",hw),("cw",cw),("eye",(part==6)*1.),("mx",(s.sn-P[:,0])/s.len),("finp",(((part>=1)&(part<=5))|(part==7))*1.),("rim",((part>6.5)&(fin[:,2]>.5))*1.)):
            at=me.attributes.new(nm,"FLOAT","POINT"); at.data.foreach_set("value",v.astype(np.float32))
        s.cn=me.attributes.new('custom_normal','FLOAT_VECTOR','POINT'); s.wrap=wrap; me.materials.append(s.mat())
    def cut(s,F,P,N,uv,fin,piv,jaw):
        """口の所：こまかく割って、開いた口にかかる皮（photo では閉じている部分）を取りのぞく"""
        d=s.d; ms,lip,poly,mu2,me_=d["ms"],d["lip"],d["poly"],d["mu2"],d["me"]; part=np.floor(fin[:,0]+.5)
        V=np.concatenate([P,N,uv,fin,piv,jaw],1); 
        for lv in range(3):
            c=P[F].mean(1); jj=(V[:,14][F]>1e-4).any(1); near=(part[F[:,0]]==0)&(jj|(c[:,0]>ms[2]-.012))&(jj|(c[:,1]<max(lip[:,1].max(),poly[:,1].max())+.012)&(c[:,1]>min(lip[:,1].min(),poly[:,1].min())-.012))
            el=np.linalg.norm(P[F]-P[np.roll(F,1,1)],axis=2).max(1); near&=el>.0014*s.len/.6
            if not near.any(): break
            T=F[near]; n0=len(V); E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); U,iv=np.unique(E,axis=0,return_inverse=True); V=np.concatenate([V,(V[U[:,0]]+V[U[:,1]])/2]); m=len(T); iv=iv.ravel()+n0; ab,bc,ca=iv[:m],iv[m:2*m],iv[2*m:]
            F=np.concatenate([F[~near],np.stack([T[:,0],ab,ca],1),np.stack([ab,T[:,1],bc],1),np.stack([ca,bc,T[:,2]],1),np.stack([ab,bc,ca],1)]); P=V[:,:3]; part=np.floor(V[:,8]+.5)
        c=P[F].mean(1); x,y=c[:,0],c[:,1]; b0=part[F[:,0]]==0
        def ly(l,x): return np.interp(x,l[:,0],l[:,1])
        def inp(x,y):
            r=np.zeros(len(x),bool)
            for i in range(len(poly)):
                a,b=poly[i],poly[i-1]; m=(a[1]>y)!=(b[1]>y); 
                with np.errstate(divide="ignore",invalid="ignore"): r^=m&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
            return r
        z=b0&(x>ms[2])&(x<ms[3]); ab=y>ly(lip,x)-.003; le=ly(me_,x); up=inp(x,y); k=z&ab&((up&(mu2[2]>.5))|((x>me_[0,0])&(x<lip[7,0]+.002)&(y<le)))
        if mu2[2]<.5:
            pf=poly[:,0].max(); pb=poly[:,0].min(); pk=lip[np.argmax(lip[:,1])]; un=np.zeros(len(x),bool)
            for i in range(len(poly)):
                a,b=poly[i],poly[i-1]; m=(a[0]>x)!=(b[0]>x)
                with np.errstate(divide="ignore",invalid="ignore"): yc=a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
                un|=m&(yc>y)&(yc<y+d["g2"][3]*1.5)
            k|=z&(y>ly(lip,x))&~up&((x>pf)|((x>pk[0])&un))
        k|=(part[F[:,0]]==6)&(V[:,10][F].mean(1)>.40); F=F[~k]; return F,V[:,:3],V[:,3:6],V[:,6:8],V[:,8:11],V[:,11:14],V[:,14:16]
    def mat(s):
        m=bpy.data.materials.new(s.k); m.use_nodes=True; nt=m.node_tree; n,l=nt.nodes,nt.links; p=next(x for x in n if x.type=="BSDF_PRINCIPLED"); out=next(x for x in n if x.type=="OUTPUT_MATERIAL")
        def im(f,uvn): t=n.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(f"{HERE}/fishdata/{f}.png",check_existing=True); t.extension="EXTEND"; u=n.new("ShaderNodeUVMap"); u.uv_map=uvn; l.new(u.outputs[0],t.inputs[0]); return t
        def at(nm): a=n.new("ShaderNodeAttribute"); a.attribute_name=nm; return a.outputs["Fac"]
        def mul(a,b): x=n.new("ShaderNodeMath"); x.operation="MULTIPLY"; l.new(a,x.inputs[0]); (l.new(b,x.inputs[1]) if not isinstance(b,float) else x.inputs[1].__setattr__("default_value",b)); return x.outputs[0]
        def mix(f,a,b):
            x=n.new("ShaderNodeMix"); x.data_type="RGBA"; l.new(f,x.inputs[0]) if not isinstance(f,float) else x.inputs[0].__setattr__("default_value",f)
            for i,v in((6,a),(7,b)): (x.inputs[i].__setattr__("default_value",(*v,1)) if isinstance(v,tuple) else l.new(v,x.inputs[i]))
            return x.outputs[2]
        A=im(s.k,"atlas"); H=im(s.k+"_head","head"); C=im(s.k+"_cover","head")
        c=mix(mul(at("hw"),H.outputs[1]),A.outputs[0],H.outputs[0]); c=mix(mul(at("cw"),C.outputs[1]),c,C.outputs[0])
        g=n.new("ShaderNodeNewGeometry"); r=n.new("ShaderNodeValToRGB"); l.new(at("mx"),r.inputs[0]); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(.30,.13,.11,1); e[1].position=.16; e[1].color=(.012,.003,.004,1); x=e.new(.07); x.color=(.20,.055,.05,1)
        nf=n.new("ShaderNodeMath"); nf.operation="SUBTRACT"; nf.inputs[0].default_value=1; fe=n.new("ShaderNodeMath"); fe.operation="MAXIMUM"; l.new(at("finp"),fe.inputs[0]); l.new(at("eye"),fe.inputs[1]); l.new(fe.outputs[0],nf.inputs[1]); c=mix(mul(g.outputs["Backfacing"],nf.outputs[0]),c,r.outputs[0]); l.new(c,p.inputs["Base Color"])
        rr=n.new("ShaderNodeMapRange"); rr.inputs[3].default_value=.33; rr.inputs[4].default_value=.04; l.new(at("eye"),rr.inputs[0]); l.new(rr.outputs[0],p.inputs["Roughness"]); p.inputs["Specular IOR Level"].default_value=.55; p.inputs["Metallic"].default_value=.18
        cw=n.new("ShaderNodeMath"); cw.operation="MAXIMUM"; cw.inputs[1].default_value=.25; l.new(at("eye"),cw.inputs[0]); l.new(cw.outputs[0],p.inputs["Coat Weight"]); p.inputs["Coat Roughness"].default_value=.08
        bw=n.new("ShaderNodeRGBToBW"); l.new(c,bw.inputs[0]); bp=n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.22; bp.inputs["Distance"].default_value=.0009; l.new(bw.outputs[0],bp.inputs["Height"]); l.new(bp.outputs[0],p.inputs["Normal"])
        l.new(p.outputs[0],out.inputs["Surface"]); m=s.wrap(m); src=out.inputs["Surface"].links[0].from_socket   # かすみを足したあとで、ひれのすき間を透明に
        t=n.new("ShaderNodeBsdfTransparent"); mx=n.new("ShaderNodeMixShader"); fa=n.new("ShaderNodeMath"); fa.operation="MAXIMUM"; l.new(nf.outputs[0],fa.inputs[0]); l.new(A.outputs[1],fa.inputs[1]); l.new(fa.outputs[0],mx.inputs[0]); l.new(t.outputs[0],mx.inputs[1]); l.new(src,mx.inputs[2]); l.new(mx.outputs[0],out.inputs["Surface"])
        return m
    def pose(s,M,phase=0.,amp=.6,bend=0.,mouth=0.,gill=.0,pect=.35,dorsal=.6,tailbend=0.):
        d=s.d; P=s.P.copy(); N=s.N.copy(); part=s.part; fin=s.fin; piv=s.piv; hp=(piv**2).sum(1)>1e-10; L=s.len
        def rz(i,a,c0): 
            c,sn=np.cos(a),np.sin(a); q=P[i]-c0; P[i]=c0+np.stack([q[:,0]*c-q[:,1]*sn,q[:,0]*sn+q[:,1]*c,q[:,2]],1); m=N[i]; N[i]=np.stack([m[:,0]*c-m[:,1]*sn,m[:,0]*sn+m[:,1]*c,m[:,2]],1)
        i=(part==4); 
        if i.any():   # 胸びれ
            sd=np.sign(piv[i,2]); a=sd*fin[i,1]*pect; ax=np.array([.2,1,0])/math.hypot(.2,1); c,sn=np.cos(a)[:,None],np.sin(a)[:,None]
            for V,o in((P,piv[i]),(N,0)): q=V[i]-o; V[i]=o+q*c+np.cross(np.broadcast_to(ax,q.shape),q)*sn+ax*(q@ax)[:,None]*(1-c)
        i=((part==1)|(part==2))&hp
        if i.any(): rz(i,fin[i,2]*(1-dorsal),piv[i])
        i=(part==3)&hp
        if i.any(): rz(i,fin[i,2]*.22*(1-min(1,amp*1.5)),piv[i])
        i=(part==6)&hp; b=d["bulge"]; P[i]=piv[i]+(P[i]-piv[i])*b[0]; P[i,2]+=np.sign(piv[i,2])*b[1]
        i=part==7; sd=np.sign(P[i,2]); P[i,2]+=sd*fin[i,1]*math.sin(gill); P[i,0]+=fin[i,1]*(1-math.cos(gill))
        g=float(d["close"]); jw=np.where(part==8,1.,np.where(part==0,s.jaw[:,0],0)); ja=(g-mouth*(g+s.GAPE[s.k]))*jw; i=jw>0; rz(i,ja[i],np.array([*d["ms"][:2],0.]))
        i=part==9
        if i.any():
            mu,m2=d["mu"],d["mu2"]; uo=min(1,mouth*(g+s.GAPE[s.k])/m2[1]); P[i,0]+=.94*m2[3]*uo*uo; P[i,1]-=.34*m2[3]*uo*uo; rz(i,np.full(i.sum(),m2[0]*uo*uo-mu[2]),np.array([mu[0],mu[1],0.]))
        e=d["env"]; lam=float(d["lam"]); am=amp*float(d["samp"])
        def h(x): return L*am*(e[0]+e[1]*x+e[2]*x*x)*np.sin(2*math.pi*(x/lam-phase))
        fs=(s.sn-P[:,0])/L; fd=-(h(fs+.002)-h(fs-.002))/.004/L; bx=(fs-.35)*L; P[:,2]+=h(fs)+.5*bend/L*bx*bx; fd-=bend/L*bx; tx=np.maximum(0,fs-.55)*L; P[:,2]+=.5*tailbend/L*tx*tx; fd-=tailbend/L*tx
        N=np.stack([N[:,0]-fd*N[:,2],N[:,1],N[:,2]],1); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
        s.me.vertices.foreach_set("co",(P*s.scale).ravel()); s.cn.data.foreach_set('vector',N.ravel().astype(np.float32)); s.me.update(); s.ob.matrix_world=M
        g_=float(d["ms"][0]); mj=mouth*(g+s.GAPE[s.k]); return dict(joint=np.array([*d["ms"][:2],0])*s.scale, tip=np.array([s.sn,d["ms"][1]*.3,0])*s.scale)
if __name__=="__main__":
    import sys
    from mathutils import Vector
    k,out=sys.argv[1:3]; mo=float(sys.argv[3]); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; f=Fish(k,.8); f.pose(Matrix.Rotation(math.pi/2,4,"X"),.15,.5,float(sys.argv[4]) if len(sys.argv)>4 else -.8,mo,.03*mo)
    sc.render.engine="CYCLES"; sc.cycles.samples=32; sc.cycles.use_denoising=True; sc.render.resolution_x=1200; sc.render.resolution_y=800
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.25,.5,.6,1); sc.view_settings.view_transform="AgX"
    bpy.ops.object.light_add(type="SUN",rotation=(math.radians(35),math.radians(15),0)); bpy.context.object.data.energy=4
    cd=bpy.data.cameras.new("c"); c=bpy.data.objects.new("c",cd); sc.collection.objects.link(c); sc.camera=c; cd.lens=35; cd.clip_start=.01; c.location=(.58,-.42,.0); c.rotation_mode="QUATERNION"; c.rotation_quaternion=(Vector((.24,0,0))-c.location).to_track_quat("-Z","Y"); sc.render.filepath=out; bpy.ops.render.render(write_still=True)
