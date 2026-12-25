# 本編のカット表。env＝海, act＝動き(acts.py), sec＝長さ, tm＝(動画の秒, 動きの時刻) の折れ線, cam＝(見る点, カメラ, レンズ), hit＝魚
from types import SimpleNamespace as X
import math
FULL,HALF,THIRD=(1920,1080),(960,1080),(640,1080)
def mixv(a,b,k): k=max(0,min(1,k)); k=k*k*(3-2*k); return a+(b-a)*k
def orbit(c,V,p,a,d,h): return p+V((d*math.sin(a),-d*math.cos(a),h))
def jigcam(d,a0,a1,h=-.10,lens=36,w=.13):
    def f(c): p=c.V((c.s(1),0,c.s(2,w))); return p,orbit(c,c.V,p,a0+(a1-a0)*c.u,d,h*d/.31),lens
    return f
def fixed(p,e,lens=36): return lambda c:(c.V(p),c.V(e),lens)
def hitcam(d0,d1,a0,a1,h,lens=30,k=.45,zmax=9):
    def f(c):
        q=mixv(0,1,(c.tb+.9)/.9); o=c.mouth-c.lure; o*=min(1,.42/max(1e-6,o.length)); p=c.lure+o*(k*q); p.z=min(p.z,zmax); return p,orbit(c,c.V,p,a0+(a1-a0)*c.u,d0+(d1-d0)*q,h),lens
    return f
def mcam(off0,off1,lens=34,w=.35):
    def f(c): p=c.V((c.s(1,w)+.02,c.s(2,w),0)); return p,p+c.V(off0)+(c.V(off1)-c.V(off0))*c.u,lens
    return f
def pcam(off0,off1,lens=27,dz=0.,w=.45,top=-.05):
    def f(c): p=c.V((c.s(1,w)+.05,c.lat(c.t)*.8,min(top,c.s(2,.4)+dz))); return p,p+c.V(off0)+(c.V(off1)-c.V(off0))*c.u,lens
    return f
BURI=dict(fish="buri",len=.85,t=2.0,aim=(.03,0,0),bite=(.015,0,-.008,180,0,40),hold=(-.075,-.045,-.052,-12,38,60),pull=(-.95,-.45,.62),via=(.03,-.006,0),
  path=[(-3.5,150,6,1.9),(-1.2,158,8,2.4),(-.4,174,11,3.3),(0,184,6,2.0),(.18,205,-8,1.0),(.6,238,-24,1.5),(1.15,206,-32,1.9),(1.65,242,-12,1.7),(2.1,204,-36,1.9),(6,200,-30,1.5)],bub=320,shake=21,roll=-10)
SUZUKI=dict(fish="seabass",len=.80,t=2.1,aim=(-.03,0,0),bite=(.028,0,.004,0,0,10),hold=(.026,.008,.018,24,4,-12),pull=(1,-.1,.35),
  path=[(-3.5,38,14,1.5),(-1.2,30,14,2.0),(-.4,10,11,3.0),(0,-6,6,1.9),(.18,-26,2,.9),(.6,-58,-10,1.4),(1.15,-26,-20,1.7),(1.65,-62,-2,1.6),(2.1,-28,-22,1.7),(6,-30,-16,1.4)],bub=300,shake=24,roll=12)
HIRA=dict(fish="hiramasa",len=.95,t=2.6,aim=(-.05,0,0),bite=(.045,0,.004,0,0,10),hold=(.042,.010,.018,22,4,-12),pull=(1,-.1,.45),
  path=[(-3.5,20,34,2.0),(-1.2,14,40,2.6),(-.4,6,48,3.3),(0,0,36,1.3),(.12,-10,-8,1.0),(.40,-24,-38,1.9),(1.5,-40,-34,1.8),(6,-40,-30,1.8)],bub=1500,shake=20,roll=14)
C={}
C["h1"]=dict(env="jig",act="j_side",sec=6.0,tm=[(0,.50),(1.3,1.0),(3.6,1.62),(5.3,1.945),(6.0,1.95)],hit=BURI,cam=hitcam(.32,.56,-.45,-.10,-.07,32,.36))
C["tri_j"]=dict(env="jig",act="j_tri",sec=10.,res=THIRD,tm=[(0,.2),(1.9,.45),(3.7,1.0),(6.5,1.55),(10,2.9)],cam=jigcam(.40,-.40,-.15,w=.24))
C["tri_m"]=dict(env="minnow",act="m_tri",sec=10.,res=THIRD,tm=[(0,.1),(3.5,.45),(5.2,.80),(6.8,1.3),(10,2.7)],cam=mcam((.16,-.35,.06),(.10,-.36,.06),36,.13))
C["tri_p"]=dict(env="pencil",act="p_tri",sec=10.,res=THIRD,tm=[(0,0),(5.7,.6),(7.6,1.3),(10,2.4)],cam=pcam((.19,-.42,-.21),(.08,-.43,-.23),34,.0,.10,-.08))
C["j_taut"]=dict(env="jig",act="j_taut",sec=5.0,tm=[(0,.9),(5,2.9)],cam=jigcam(.28,-.95,.25))
C["j_pitch"]=dict(env="jig",act="j_pitch",sec=11.5,tm=[(0,.32),(3.6,1.52),(7.2,2.72),(11.5,4.15)],cam=jigcam(.66,-.40,.12,w=.21),sch=(0,2.0,.3))
C["j_fast"]=dict(env="jig",act="j_fast",sec=6.0,tm=[(0,.6),(6.0,2.7)],cam=jigcam(.36,.45,-.15,-.05,34),la=18,jw=1,c0=(3.5,1.6),sch=(3.6,1.9,1.4),schf=0,shutter=.12)
C["j_side"]=dict(env="jig",act="j_side",sec=6.8,tm=[(0,.45),(1.4,.95),(4.2,1.70),(6.8,2.7)],cam=jigcam(.33,-.5,-.05,w=.085))
C["j_free"]=dict(env="jig",act="j_free",sec=6.0,res=HALF,tm=[(0,1.6),(6.0,4.0)],cam=jigcam(.33,-.1,.1,.0),c0=(-.9,-2.),schf=.92,lnb=0,shutter=.05,la=42,sch=(-.6,1.9,0.))
C["j_tens"]=dict(C["j_free"],act="j_tens",la=42,jw=.45,c0=(1.2,-1.6),sch=(1.2,1.9,0.))
C["j_freeF"]=dict(C["j_free"],res=FULL,sec=5.6,tm=[(0,.5),(5.6,2.8)],cam=jigcam(.30,-.45,.1,.06,34))
C["j_tensF"]=dict(C["j_tens"],res=FULL,shutter=.10,sec=8.2,tm=[(0,.4),(8.2,4.4)],cam=jigcam(.36,.25,-.15,.0,33))
C["j_hit"]=dict(env="jig",act="j_side",sec=7.6,tm=[(0,1.10),(2.2,1.60),(2.95,1.80),(3.3,2.01),(3.75,2.16),(7.6,4.1)],hit=BURI,cam=hitcam(.42,.84,-.30,.55,-.12,30,.42))
C["m_swim"]=dict(env="minnow",act="m_swim",sec=8.,tm=[(0,1.6),(8.,5.4)],cam=mcam((.26,-.32,.03),(.16,-.32,.02)),c0=(2.4,0),sch=(2.3,1.9,0.))
C["m_chi"]=dict(env="minnow",act="m_chi",sec=8.6,tm=[(0,1.05),(1.7,1.50),(3.0,2.10),(4.3,2.75),(5.3,3.10),(5.75,3.32),(8.6,4.7)],chi=[(1.75,1),(3.25,-1)],hit=dict(SUZUKI,t=3.30),cam=hitcam(.40,.80,.55,-.30,.17,32,.42),c0=(2.4,0),sch=(2.3,1.9,0.),lnb=1,shutter=.16)
C["m_lip"]=dict(env="minnow",act="m_swim",sec=5.2,tm=[(0,2.),(5.2,3.7)],cam=mcam((.25,-.13,-.02),(.21,-.17,-.05),40),c0=(2.4,0),sch=(2.3,1.9,0.))
C["m_lipA"]=dict(env="minnow",act="m_swim",sec=3.9,res=HALF,tm=[(0,2.),(3.9,3.6)],cam=mcam((.20,-.115,-.01),(.18,-.13,-.02),36),c0=(2.4,0),sch=(2.3,1.9,0.))
C["m_lipB"]=dict(C["m_lipA"],wob=.12,nolip=True)
C["m_q"]=dict(env="minnow",act="m_coast",sec=3.9,tm=[(0,.7),(3.9,2.1)],cam=mcam((.24,-.26,.02),(.17,-.19,.01)))
C["m_dart"]=dict(env="minnow",act="m_dart",sec=7.1,tm=[(0,3.74),(.3,3.87),(1.3,4.45),(1.7,5.18),(2.9,5.72),(3.2,6.62),(4.7,7.02),(5.1,8.02),(7.1,8.75)],flash=[(3.98,-1),(5.36,1),(6.78,-1),(8.19,1)],cam=mcam((.06,-.37,.05),(.02,-.36,.03)),key=2.2,yawk=.62,lnb=1,shutter=.14,c0=(1.6,0),sch=(1.6,2.,0.))
for k,r,ns in(("F",.055,4),("S",-.075,6),("N",0,0)): C["m_st"+k]=dict(env="minnow",act="m_coast",sec=8.1,res=THIRD,tm=[(0,.55),(1.2,1.05),(8.1,3.7)],rise=r,nose=ns*(1 if k!="S" else -1),cam=(lambda c:(c.V((c.s(1,.5),0,0)),c.V((c.s(1,.5)+.10,-.44,.03)),36)))
C["m_hit"]=dict(env="minnow",act="m_hit",sec=7.6,tm=[(0,1.15),(2.2,1.70),(2.95,1.90),(3.3,2.11),(3.75,2.26),(7.6,4.2)],hit=SUZUKI,cam=hitcam(.42,.82,.45,-.35,.0,30,.42))
C["p_skid"]=dict(env="pencil",act="p_skid",sec=7.5,tm=[(0,.45),(3.0,1.45),(5.4,2.05),(7.5,2.8)],cam=pcam((.34,-.52,-.26),(.10,-.55,-.24),27),tip=1.3,taut=2.15,c0=(2.4,-.5))
C["p_dive"]=dict(env="pencil",act="p_long",sec=9.7,tm=[(0,.2),(3.1,1.12),(9.7,2.36)],cam=pcam((.30,-.44,-.30),(.12,-.50,-.30),27))
C["p_bub"]=dict(env="pencil",act="p_long",sec=7.0,tm=[(0,1.92),(2.7,2.5),(4.4,2.88),(7,3.7)],cam=pcam((-.26,-.40,-.32),(-.04,-.48,-.32),27),hl=1)
C["p_bad"]=dict(env="pencil",act="p_skid",sec=12.1,res=HALF,tm=[(0,.35),(4.6,1.5),(6.9,2.15),(12.1,3.3)],cam=pcam((.22,-.52,-.24),(.10,-.56,-.24),32),tip=1.3,taut=2.15,c0=(2.4,-.5))
C["p_good"]=dict(env="pencil",act="p_dive",sec=12.1,res=HALF,tm=[(0,.0),(9.2,1.10),(11.2,1.68),(12.1,1.95)],cam=pcam((.22,-.52,-.26),(.10,-.54,-.30),32,w=.12))
C["p_hit"]=dict(env="pencil",act="p_hit",sec=11.,tm=[(0,.95),(1.2,1.35),(4.2,2.08),(5.2,2.40),(5.55,2.61),(6.1,2.78),(11,5.0)],hit=HIRA,far=1,cam=hitcam(.55,.95,.35,-.35,-.30,28,.42,-.10),sch=(1.8,1.7,-.75))
C["n_line"]=dict(env="jig",act="j_taut",sec=9.5,tm=[(0,.3),(9.5,3.7)],cam=lambda c:(c.V((.085,0,c.s(2)-.015+.012*c.u)),c.V((.20-.08*c.u,-.22,c.s(2)-.10)),30),fstop=5.6)
for v in C.values():
    v.setdefault("res",FULL)
    if v["env"]=="pencil": v.setdefault("sch",(1.6,1.7,-.75))
CLIPS=C
