# サムネA改：大きく口を開けたブリ（f6/P.png）の手直し → fish5/P.png
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter
m=Image.open("f6/P.png"); m=m.crop(m.getbbox()); a=np.asarray(m).copy(); H,W=a.shape[:2]; rgb=a[...,:3].astype(np.float32); al=a[...,3].astype(np.float32)
y,x=np.mgrid[0:H,0:W].astype(np.float32)
def blur(v,s): return cv2.GaussianBlur(v.astype(np.float32),(0,0),s)
def poly(P,s=1.2):
    L=Image.new("L",(W*2,H*2)); ImageDraw.Draw(L).polygon([(p[0]*2,p[1]*2) for p in P],fill=255); return blur(np.asarray(L.resize((W,H),Image.LANCZOS))/255.,s)
def spl(P,n=40):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
    return [tuple(p) for p in o]+[tuple(P[-1])]
def line(P,w,s=1.):
    L=Image.new("L",(W*2,H*2)); ImageDraw.Draw(L).line([(p[0]*2,p[1]*2) for p in P],fill=255,width=int(w*2),joint="curve"); return blur(np.asarray(L.resize((W,H),Image.LANCZOS))/255.,s)
def mix(c,k): 
    global rgb; k=np.clip(k,0,1)[...,None]; rgb=rgb*(1-k)+np.asarray(c,np.float32)*k
def inp(z,r=9):
    global rgb; rgb=cv2.inpaint(np.clip(rgb,0,255).astype(np.uint8),z.astype(np.uint8)*255,r,cv2.INPAINT_TELEA).astype(np.float32)
g=lambda cx,cy,rx,ry,r=0:np.exp(-(((x-cx)*np.cos(r)+(y-cy)*np.sin(r))/rx)**2-((-(x-cx)*np.sin(r)+(y-cy)*np.cos(r))/ry)**2)
def el(cx,cy,rx,ry,s=1.): return blur((((x-cx)/rx)**2+((y-cy)/ry)**2<1).astype(np.float32),s)
al[(x<66)&(y>440)&(y<498)&(x<40+(498-y)*.42)]=0
hsv=cv2.cvtColor(rgb.astype(np.uint8),cv2.COLOR_RGB2HSV)
# 目：欠けを埋めて、丸い目を描き直す（黒い縁・金の虹彩・前を見る黒い瞳・光）
z=(x>256)&(x<332)&(y>415)&(y<470)&(hsv[...,1]<70)&(hsv[...,2]>85); inp(cv2.dilate(z.astype(np.uint8),np.ones((9,9)))>0,7)
mix([66,82,56],g(296,440,42,22)*.85)
# 本物のブリの目：大きな黒い瞳（前がわずかにとがる）、瞳のふちの細い金色の輪、外へ行くほど暗い銀褐色の虹彩、うるんだ角膜の映りこみ
E=(306,504); RX,RY=44.,51.; rg=np.random.default_rng(11); N=lambda s:(lambda q:q/q.std())(blur(rg.normal(0,1,(H,W)),s))
n1,n2,n3=N(1.1),N(3.),N(8.); ex,ey=(x-E[0])/RX,(y-E[1])/RY; rr=np.sqrt(ex*ex+ey*ey); an=np.arctan2(ey,ex)
mix([26,30,20],np.clip(1-(rr-1)/.22,0,1)**1.6*(rr>.9)*.72)                       # まぶたのきわの影（線ではなく、ぼけた影）
ir=np.clip((1.0-rr)/.055,0,1); ir=ir*ir*(3-2*ir)
px,py=E[0]-5,E[1]+1.5; qx,qy=(x-px)/(RX*.59),(y-py)/(RY*.59); pt=1+.13*np.exp(-((np.abs(np.arctan2(qy,qx))-np.pi)/.42)**2); pr=np.sqrt(qx*qx+qy*qy)/pt*(1+.012*n3)   # 前（左）がとがる瞳
c=np.array([118,96,50],np.float32)*(1.10-.62*np.clip((rr-.55)/.45,0,1)**1.3)[...,None]
fib=np.sin(an*61+2.2*n2+7*rr)*.5+np.sin(an*113+3*n1)*.3; c*=(1+.07*fib+.09*n2+.06*n1)[...,None]
sil=np.clip(.5+.5*n3+.6*(ey-.1),0,1)*np.clip((rr-.62)/.2,0,1); c=c*(1-.30*sil[...,None])+np.array([150,150,132])*.30*sil[...,None]     # 下側は銀色がまじる
c*=(.58+.62*np.clip((ey+.75)/1.35,0,1))[...,None]                                 # 上はまぶたの影で暗い
rgb=rgb*(1-ir[...,None])+c*ir[...,None]
mix([206,176,96],np.exp(-((pr-1.075)/.042)**2)*np.clip(.40+.20*n3+.10*n2+.34*np.clip(ey+.1,-1,1),0,.8)*ir)          # 細い金の輪
pk=np.clip((1.05-pr)/.09,0,1); mix([7,9,12],pk*ir); mix([24,34,42],np.exp(-((qx-.15)/.7)**2-((qy-.55)/.45)**2)*.55*pk)   # 瞳（奥にわずかな青み）
k2=np.exp(-((rr-1.0)/.10)**2)*.45; mix([22,26,18],k2)
# 角膜：上から来る光のぼけた映りこみと、水面の小さなきらめき
arc=np.exp(-((rr-.78)/.13)**2)*np.clip(-ey-.30,0,1)*1.5*(1+.25*n2); mix([176,206,214],np.clip(arc,0,1)*.50*ir)
w_=np.exp(-(((ex+.30)*.95+(ey+.40)*.35)/.17)**4-(((ey+.40)-.35*(ex+.30))/.10)**4); mix([226,240,244],blur(w_,1.3)*.80*ir); mix([200,224,230],blur(np.exp(-((ex-.06)/.05)**2-((ey+.45)/.05)**2),.8)*.5*ir); mix([150,176,180],np.exp(-((rr-.90)/.05)**2)*np.clip(ey-.35,0,1)*.55*ir)
mix([66,82,58],0*x)
k_=g(292,424,58,20)*.85*(1-ir); mix(np.array([66,84,62],np.float32)*(1+.10*blur(np.random.default_rng(5).normal(0,1,(H,W)),2.2)*6)[...,None],k_)
# 額と背：ぼけた所へ細かい模様
hp=rgb-blur(rgb,8); src=hp[600:690,430:540]; src=np.concatenate([src,src[:,::-1]],1); src=np.concatenate([src,src[::-1]],0); t=np.tile(src,(H//src.shape[0]+1,W//src.shape[1]+1,1))[:H,:W]
w=np.clip(g(180,335,190,62,-.86)*1.3+g(312,262,40,18,.3)*.9,0,1); base=blur(rgb,3); mix(base*.4+np.array([56,84,80],np.float32)*.6,w*.62); rgb+=t*w[...,None]*.7
# 口
up=spl([(2,614),(18,612),(36,619),(120,617),(240,612),(312,602)]); lo=spl([(312,602),(286,632),(252,668),(212,700),(170,738),(118,790),(72,834),(48,844),(24,842)]); far=spl([(24,842),(17,818),(20,785),(34,740),(40,700),(40,655),(48,619)])
inside=poly(up[80:]+lo+far)
u=np.clip((x-20)/290,0,1); v=np.clip((y-612)/230,0,1); deep=np.clip(np.exp(-((x-205)/84)**2-((y-640)/52)**2)*1.3,0,1)
c=np.array([138,78,74],np.float32)*(1-u[...,None]*.5)*(.5+.6*v[...,None]); c=c*(1-.94*deep)[...,None]+np.array([9,5,7])*deep[...,None]
n=blur(np.random.default_rng(3).normal(0,1,(H,W)),3); n/=n.std(); c*=(1+.05*n)[...,None]; rgb=rgb*(1-inside[...,None])+c*inside[...,None]; al=np.maximum(al,inside*255)
for i in range(4):
    k=i*20; arc=spl([(118+k,618),(102+k,655),(112+k,694-i*9),(136+k,722-i*17)]); mix([22,8,10],line([(p[0]+6,p[1]) for p in arc],4,2)*inside*.6); mix([190,104,94],line(arc,4.5-i*.7,1.6)*inside*(.5-.1*i))
tg=poly(spl([(38,818),(48,770),(74,730),(112,712),(134,728),(118,770),(80,812),(44,826)]),3); mix([196,118,108],tg*inside*.3); mix([240,188,178],line(spl([(56,784),(80,744),(112,726)]),5,5)*tg*.16); mix([60,22,22],line(spl([(46,828),(84,814),(124,770),(142,730)]),6,4)*inside*.7)
mix([30,12,14],line([(p[0],p[1]+7) for p in up[90:]],8,4)*inside*.85); mix([172,180,178],line(up[6:],5,1.2)*(al>20)*.85)
mix([146,148,148],line(far[6:-4],8,1.5)*(al>20)); mix([110,80,78],line([(p[0]+7,p[1]) for p in far[6:-4]],5,2)*inside*.7)
mix([152,158,160],line(lo[8:],9,1.5)*(al>20)*.95); mix([84,44,42],line([(p[0]-4,p[1]-6) for p in lo[10:-20]],5,2)*inside*.7)
# 細かい歯
def teeth(P,dy,h,step,k):
    L=Image.new("L",(W*3,H*3)); d=ImageDraw.Draw(L); acc=0
    for p,q in zip(P[:-1],P[1:]):
        acc+=np.hypot(q[0]-p[0],q[1]-p[1])
        if acc>=step: acc=0; d.polygon([((p[0]-2.4)*3,(p[1]+dy)*3),((p[0]+2.4)*3,(p[1]+dy)*3),((p[0]-1)*3,(p[1]+dy+h)*3)],fill=255)
    mix([240,238,226],np.asarray(L.resize((W,H),Image.LANCZOS))/255.*k*(al>20))

z=(x<75)&(y>846)&(y<885)&(al>0); inp(z&(rgb.max(2)<60),5); mix([86,96,96],np.exp(-((x-44)/34)**4-((y-866)/20)**4)*.8*(al>0)); mix([150,158,158],g(40,857,20,5)*.6*(al>0))
# 光：上から青白く、下は暗く締める
top=np.clip((520-y)/360,0,1); rgb*=(1+.18*top-.22*np.clip((y-600)/260,0,1)*(x>300))[...,None]; rgb=128+(rgb-128)*1.12
# 上あごの先：灰色のもやを肌の色にして、角を丸く
mix(np.array([92,104,84],np.float32)*(1+.5*blur(np.random.default_rng(7).normal(0,1,(H,W)),2.5))[...,None],np.clip(1-(x-(2+(614-y)*.25))/62,0,1)*(y>380)*(y<622)*.55*(al>0))
al*=1-((x<34)&(y>585)&(((x-34)/33)**2+((y-585)/34)**2>1)&(y<640)&(x<34)).astype(np.float32); al=np.where((x<44)&(y>560)&(y<640),blur(al,1.3),al)
mix([150,158,152],line(spl([(3,592),(12,608),(34,617)]),4,1.2)*(al>60)*.8)
# 額の丸いふくらみを減らして、とがった顔に（輪郭を内側へ寄せる）
P0,P1=np.array([2.,612.]),np.array([500.,168.]); Lc=np.hypot(*(P1-P0)); cx,cy=(P1-P0)/Lc; nx,ny=cy,-cx
u=(x-P0[0])*cx+(y-P0[1])*cy; d=(x-P0[0])*nx+(y-P0[1])*ny; wu=np.sin(np.pi*np.clip(u/Lc,0,1))**1.2; k=np.clip((d+80)/135,0,1.6); dd=48*wu*k**1.6
mx,my=(x+nx*dd).astype(np.float32),(y+ny*dd).astype(np.float32); im=np.dstack([np.clip(rgb,0,255)*al[...,None]/255,al]).astype(np.float32); im=cv2.remap(im,mx,my,cv2.INTER_CUBIC,borderValue=0); al=np.clip(im[...,3],0,255); rgb=im[...,:3]/np.maximum(al[...,None]/255,1e-3)
Image.fromarray(np.dstack([np.clip(rgb,0,255),np.clip(al,0,255)]).astype(np.uint8)).save("fish5/P.png")
b=Image.new("RGBA",(W,H),(11,90,120,255)); b.alpha_composite(Image.open("fish5/P.png")); b.convert("RGB").save("f.jpg",quality=92)
