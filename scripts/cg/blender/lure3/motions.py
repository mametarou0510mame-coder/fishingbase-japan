# 試作3カットの動き（sim.py の計算結果を 1/240 秒で保存）
from sim import *
def jig():
    b=body(.097,.020,.0128,.150,.0000136,.004,cd=1.9,asym=.08)
    def f(t):
        z=0.
        for i in range(2): u=t-.25-1.25*i; z+=.7*ease(u/.4)-.58*ease((u-.42)/.3)
        z-=1.8*max(0,t-.25-1.25-.4-.35); return (0.,3.+z),3.
    return run(b,f,5.,(.02,-.08),1.52,k=60,dmp=4)
def pencil():
    b=body(.160,.0286,.0262,.055,.0000700,.032,cd=1.2,cda=.30,kl=.8,down=.10)
    def c(t):
        x=0.
        for i in range(2): x+=1.6*ease((t-.6-i*2.7)/.8)
        return (6+x-.3,.35),5.9
    return run(b,c,6.,(0,-.03),1.4,k=60,dmp=2)
def minnow(slack=True):
    b=body(.125,.0195,.0162,.027,.0000250,.006,cd=1.8,cda=.6,kl=.95)
    if slack: c=lambda t:((8+sum(.28*ease((t-.5-i*.7)/.15) for i in range(6)),0.),7.94)
    else: c=lambda t:(8+.28/.7*max(0,t-.5)+.02+.10*sum(ease((t-.5-j*.7)/.15)-ease((t-.65-j*.7)/.5) for j in range(6)),0) and ((8+.28/.7*max(0,t-.5)+.02+.10*sum(ease((t-.5-j*.7)/.15)-ease((t-.65-j*.7)/.5) for j in range(6)),0),7.94)
    return run(b,c,5.,(0,0),.08,"h",k=60,dmp=1.5)
if __name__=="__main__":
    np.savez("m.npz",jig=jig(),pencil=pencil(),ms=minnow(),mt=minnow(False))
    d=np.load("m.npz")
    for k in d: o=d[k]; print(k,o.shape,"x",o[:,1].min().round(2),o[:,1].max().round(2),"z",o[:,2].min().round(2),o[:,2].max().round(2)); print([ (round(r[0],1),round(r[1],2),round(r[2],2),int(np.degrees(r[3]))) for r in o[::72]])
