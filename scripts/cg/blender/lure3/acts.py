# 本編の全カットの動き（sim.py の計算）。python3 acts.py → acts.npz（1/240 秒ごと。列は motions.py と同じ）
from sim import *
JB=lambda **k: body(.097,.020,.0128,.150,.0000136,.004,**{**dict(cd=1.9,asym=.08),**k})
PB=lambda **k: body(.160,.0286,.0262,.055,.0000700,.032,**{**dict(cd=1.2,cda=.30,kl=.8,down=.10),**k})
MB=lambda **k: body(.125,.0195,.0162,.027,.0000250,.006,**{**dict(cd=1.8,cda=.6,kl=.95),**k})
D0=-30.      # 水面から十分深い所で計算し、あとで高さだけ戻す
def up(o): o=o.copy(); o[:,2]-=D0; return o
def jig(z,sec,p0=1.52): return up(run(JB(),lambda t:((0.,D0+3.05+z(t)),3.),sec,(.02,D0-.05),p0,k=60,dmp=4))
def cast(ang,ln,sec,p0):      # 岸から投げた時：糸は斜め（水平から ang 度）、先は25m むこう
    a=np.radians(ang); R0=(25*np.cos(a),25*np.sin(a)+D0); return up(run(JB(),lambda t:(R0,24.95+ln(t)),sec,(0,D0),p0,k=60,dmp=4))
def j_taut():  return jig(lambda t:.16*t+.07*ease((t%1.3)/.35)-.07*ease((t%1.3-.5)/.6),4.)
def j_weak():  return jig(lambda t:.17*ease((t-.4)/.40)-.17*ease((t-.95)/.45),3.4)
def j_strong():return jig(lambda t:.42*ease((t-.4)/.34)-.42*ease((t-.80)/.45),3.4)
def j_side():  return jig(lambda t:.6*ease((t-.4)/.35)-2.4*max(0,t-.9),5.,p0=1.6)
def j_pitch(): return jig(lambda t:sum(.6*ease((t-.4-i*1.2)/.24)-.28*ease((t-.69-i*1.2)/.6) for i in range(4)),5.6)
def j_fast():  return cast(18,lambda t:-2.6*t,5.,.4)
def j_free():  return cast(42,lambda t:1.6*t,7.,.7)
def j_tens():  return cast(42,lambda t:.0*t,7.,.7)
def j_hit():   return j_side()
def j_tri():   return jig(lambda t:.60*ease((t-.5)/.40)-1.9*max(0,t-1.0),6.)
def mino(x,sec,b=None): return run(b or MB(),lambda t:((8+x(t),0.),7.94),sec,(0,0),.03,"h",k=60,dmp=1.5)
def flat(o): o=o.copy(); o[:,2]=0; o[:,3]=0; o[:,5]=0; o[:,6]=0; o[:,4]=np.gradient(o[:,1],o[:,0]); return o   # まっすぐ泳ぐ（曲がりの偏りを取る）
def m_swim():  return flat(mino(lambda t:.06+.60*t,8.,MB(cda=.8,kl=.5)))
CHI=[(1.75,1),(3.25,-1)]
def m_chi():   return flat(mino(lambda t:.06+.75*t,8.,MB(cda=.8,kl=.5)))
def m_dart():  return mino(lambda t:sum(.28*ease((t-.3-i*.7)/.15) for i in range(13)),9.5)
def m_tri():   return mino(lambda t:.28*ease((t-.5)/.15),6.)
def m_hit():   return mino(lambda t:.28*ease((t-.4)/.15)+.28*ease((t-1.1)/.15),6.)
def m_coast(): return flat(mino(lambda t:.06+.55*min(t,1.),6.5,MB(cda=.8,kl=.5)))
def pen(x,l,sec,z=.35,p0=1.45,**k): return run(PB(**k),lambda t:((6+x(t),z),l),sec,(0,-.03),p0,k=60,dmp=2)
def p_skid():  return pen(lambda t:.6*t+2.2*ease((t-1.5)/.75),6.03,4.5,z=1.3,p0=.12,down=0.)
def p_dive():  return pen(lambda t:-.3+sum(1.6*ease((t-1.1-i*3.0)/.8) for i in range(2)),5.9,7.)
def p_long():  return pen(lambda t:-.3+3.0*ease((t-1.1)/1.3),5.9,6.,z=.0,down=.2)
def p_tri():   return pen(lambda t:-.3+1.6*ease((t-.5)/.8),5.9,6.)
def p_hit():   return pen(lambda t:-.3+1.6*ease((t-.4)/.8),5.9,8.)
ALL=["j_taut","j_weak","j_strong","j_side","j_pitch","j_fast","j_free","j_tens","j_hit","j_tri","m_swim","m_chi","m_dart","m_tri","m_hit","m_coast","p_skid","p_dive","p_long","p_tri","p_hit"]
def one(n): return globals()[n]()
if __name__=="__main__":
    from multiprocessing import Pool
    with Pool(4) as p: r=dict(zip(ALL,p.map(one,ALL)))
    np.savez_compressed("acts.npz",**{k:v.astype(np.float32) for k,v in r.items()})
    import sys
    if len(sys.argv)>1:
        for k,o in r.items(): print(k,[ (round(float(q[0]),1),round(float(q[1]),2),round(float(q[2]),2),int(np.degrees(q[3])),round(float(q[7]),1)) for q in o[::60 if len(sys.argv)<3 else int(sys.argv[2])]])
