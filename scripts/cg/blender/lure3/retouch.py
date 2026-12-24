# ブリの顔の手直し（目の上の欠け・額のぼけ・下あごの先の黒・口の中の奥行き）
import cv2, numpy as np
from PIL import Image
m=Image.open("fish5/c.png"); m=m.crop(m.getbbox()); a=np.asarray(m).copy(); H,W=a.shape[:2]; k=W*.62/790; rgb=a[...,:3].astype(np.float32); al=a[...,3]
Y,X=np.mgrid[0:H,0:W]; x,y=X/k,Y/k
def ell(cx,cy,rx,ry,f=.35): d=np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2); return np.clip((1+f-d)/f/1.0,0,1)
def fill(mask,r=9): return cv2.inpaint(np.clip(rgb,0,255).astype(np.uint8),(mask*255).astype(np.uint8),int(r),cv2.INPAINT_TELEA).astype(np.float32)
hsv=cv2.cvtColor(rgb.astype(np.uint8),cv2.COLOR_RGB2HSV)
# 目の上の灰色の欠け
z=(x>222)&(x<318)&(y>203)&(y<262)&(hsv[...,1]<62)&(hsv[...,2]>105)&(np.hypot(x-267,y-262)>33); z=cv2.dilate(z.astype(np.uint8),np.ones((13,13)))>0; rgb=fill(z)
# 下あごの先の黒い線
z=(x<16)&(y>365)&(y<400)&(rgb.max(2)<70)&(al>0); z=cv2.dilate(z.astype(np.uint8),np.ones((9,9)))>0; rgb=fill(z)
# 額：ぼけた所に、となりの肌の細かい模様をのせる
hp=rgb-cv2.GaussianBlur(rgb,(0,0),9); src=hp[int(128*k):int(176*k),int(400*k):int(520*k)]; src=np.concatenate([src,src[:,::-1]],1); src=np.concatenate([src,src[::-1]],0); t=np.tile(src,(H//src.shape[0]+1,W//src.shape[1]+1,1))[:H,:W]
w=ell(285,160,62,34,.6)*.75+ell(205,185,70,24,.7)*.35; rgb+=t*np.clip(w,0,.8)[...,None]
# 口の中：奥ほど暗く、手前に赤み
dk=(rgb.max(2)<75)&(x<275)&(y>285)&(y<370)&(al>0); s=cv2.GaussianBlur(dk.astype(np.float32),(0,0),2)[...,None]; dep=np.clip((x-60)/190,0,1)[...,None]; mouth=np.array([96,44,40])*(1-dep)+np.array([20,8,10])*dep; mouth=mouth*(1+.10*np.sin(x*.55+y*.2))[...,None]; rgb=rgb*(1-s)+mouth*s
Image.fromarray(np.dstack([np.clip(rgb,0,255).astype(np.uint8),al])).save("fish5/B.png")
v=Image.open("fish5/B.png"); b=Image.new("RGBA",v.size,(11,90,120,255)); b.alpha_composite(v); b.crop((0,0,int(W*.55),int(H*.9))).convert("RGB").resize((1200,int(1200*H*.9/(W*.55)))).save("f.jpg")
