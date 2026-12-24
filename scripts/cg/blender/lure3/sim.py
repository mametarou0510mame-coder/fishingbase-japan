# ルアーの運動の計算（剛体＋水の抵抗・付加質量・浮力・糸の張り。糸は引く向きにしか力を出さない）
# plane="v" 鉛直面（重力・浮力・水面あり） / "h" 水平面。p＝体の頭の向き。戻り値は 1/240 秒ごとの配列
import numpy as np
RHO=1025.; G=9.81
def body(L,W,T,m,vol,c,**k):
    """W＝流れを受ける面の幅, T＝もう一方, c＝重心から見た形の中心（＋なら重心は尾より）"""
    d=dict(L=L,W=W,T=T,m=m,vol=vol,c=c,cd=1.6,cda=0.25,kl=0.6,down=0.,asym=0.,lipA=0.,I=None); d.update(k)
    d["I"]=d["I"] or m*(L*L/12*0.8)
    return d
def run(b,ctl,sec,x0,p0,plane="v",k=90.,dmp=2.5,dt=2.5e-4,v0=(0,0)):
    L,W,T,m,c=b["L"],b["W"],b["T"],b["m"],b["c"]
    mn=RHO*np.pi/4*W*W*L*0.85; ma=0.08*mn; Ia=mn*L*L/12*0.8
    s=np.linspace(-L/2,L/2,17)[:-1]+L/32+c; ds=L/16
    shp=np.sqrt(np.clip(1-(2*(s-c)/L)**4,0.05,1))         # 端が細い
    se=c+L/2; fr=np.pi/4*W*T
    q=np.array([x0[0],x0[1],p0]); v=np.array([v0[0],v0[1],0.])  # v は世界座標
    out=[]; n=int(sec/dt); every=round(1/240/dt)
    va_=vn_=0.
    ca,sa=np.cos(p0),np.sin(p0); va_=v0[0]*ca+v0[1]*sa; vn_=-v0[0]*sa+v0[1]*ca; w=0.
    for i in range(n):
        t=i*dt; ca,sa=np.cos(q[2]),np.sin(q[2]); e=np.array([ca,sa]); nn=np.array([-sa,ca])
        # 水面（鉛直面）：沈んでいる割合
        if plane=="v":
            zz=q[1]+s*sa; wet=np.clip(0.5-zz/(W*0.9),0,1)
        else: wet=np.ones_like(s)
        wm=wet.mean()
        vs=vn_+w*s
        f=-0.5*RHO*b["cd"]*W*shp*wet*np.abs(vs)*vs*ds
        Fn=f.sum(); M=(f*s).sum()
        Fa=-0.5*RHO*b["cda"]*fr*abs(va_)*va_*wm - 0.5*RHO*0.02*W*2*L*abs(va_)*va_*wm
        # 細長い体の揚力（尾で水がはがれる）
        tail=c-0.42*L*np.sign(va_ if va_ else 1); vt=vn_+w*tail
        fl=-b["kl"]*RHO*np.pi/4*W*W*abs(va_)*vt*wm; Fn+=fl; M+=fl*tail
        M+=(ma-mn)*va_*vn_*wm
        # 頭の形・リップの力（頭を下げる向き）
        wh=wet[-2:].mean()
        fd=-0.5*RHO*b["down"]*W*T*max(va_,0)**2*wh; Fn+=fd; M+=fd*(se-0.08*L)
        Fn+=b["asym"]*0.5*RHO*W*L*abs(va_)*va_*wm
        if plane=="v":
            Bf=RHO*b["vol"]*G*wet*shp/shp.sum()
            Fz=Bf.sum()-m*G; Fa+=Fz*sa; Fn+=Fz*ca; M+=(Bf*s).sum()*ca
        # 糸
        (R,l0)=ctl(t); eye=q[:2]+e*se; d=np.array(R)-eye; dd=np.hypot(*d); u=d/dd
        ve=va_*e+(vn_+w*se)*nn; ext=dd-l0; Tn=0.
        if ext>0:
            Tn=max(0.,k*ext-dmp*(ve@u)); Tn=min(Tn,60.)
            Fa+=Tn*(u@e); Fn+=Tn*(u@nn); M+=Tn*(u@nn)*se
        aa=(Fa+(m+mn*wm)*w*vn_)/(m+ma*wm); an=(Fn-(m+ma*wm)*w*va_)/(m+mn*wm); al=M/(b["I"]+Ia*wm)
        va_+=aa*dt; vn_+=an*dt; w+=al*dt
        q=q+dt*np.array([va_*e[0]+vn_*nn[0],va_*e[1]+vn_*nn[1],w])
        if i%every==0: out.append([t,*q,va_,vn_,w,Tn,ext])
    return np.array(out)
def ease(u): u=np.clip(u,0,1); return u*u*(3-2*u)
