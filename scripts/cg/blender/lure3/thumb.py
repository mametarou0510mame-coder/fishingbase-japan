from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
import numpy as np, math
W,H=1280,720; F=lambda s:ImageFont.truetype("NSB.otf",s)
def cut(p): im=Image.open(p).convert("RGBA"); return im.crop(im.split()[3].point(lambda v:255 if v>8 else 0).getbbox())
def fit(im,w,rot=0,flip=False):
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im=im.resize((int(w),int(im.height*w/im.width)),Image.LANCZOS); return im.rotate(rot,expand=True,resample=Image.BICUBIC) if rot else im
def grade(im,tint=(1.,1.03,1.06),con=1.1,sat=1.1):
    a=im.split()[3]; r=ImageEnhance.Color(ImageEnhance.Contrast(im.convert("RGB")).enhance(con)).enhance(sat); r=Image.merge("RGB",[c.point(lambda v,k=k:min(255,int(v*k))) for c,k in zip(r.split(),tint)]); r.putalpha(a); return r
def put(b,im,x,y,shadow=0): b.alpha_composite(im,(max(0,int(x)),max(0,int(y))),(max(0,-int(x)),max(0,-int(y))))
def curve(b,P,w,col=(255,255,240,255)):
    L=Image.new("RGBA",(W*2,H*2)); d=ImageDraw.Draw(L); q=[]
    for t in np.linspace(0,1,80): 
        a=[np.array(p,float) for p in P]
        while len(a)>1: a=[a[i]*(1-t)+a[i+1]*t for i in range(len(a)-1)]
        q.append(tuple(a[0]*2))
    d.line(q,fill=col,width=w*2,joint="curve"); b.alpha_composite(L.resize((W,H),Image.LANCZOS))
def rays(b,cx,seed=1,k=.30):
    r=np.random.default_rng(seed); L=Image.new("L",(W//2,H//2)); d=ImageDraw.Draw(L)
    for _ in range(11):
        x=cx/2+r.uniform(-40,40); a=r.uniform(-.9,.9); w=r.uniform(6,34); d.polygon([(x,-30),(x+math.tan(a)*420-w,400),(x+math.tan(a)*420+w,400)],fill=int(r.uniform(40,120)))
    L=L.filter(ImageFilter.GaussianBlur(9)).resize((W,H)); g=Image.linear_gradient("L").resize((W,H)).point(lambda v:255-v); L=ImageChops.multiply(L,g).point(lambda v:int(v*k*2)); w_=Image.new("RGBA",(W,H),(190,240,255,255)); w_.putalpha(L); b.alpha_composite(w_)
def dark(b,x1=760,s=170):
    g=Image.linear_gradient("L").rotate(-90).resize((x1,H)); g=g.point(lambda v:int(v*s/255)); L=Image.new("L",(W,H)); L.paste(g,(0,0)); o=Image.new("RGBA",(W,H),(0,18,32,255)); o.putalpha(L); b.alpha_composite(o)
def bubbles(b,cx,cy,n,sx,sy,seed=2,rm=9):
    r=np.random.default_rng(seed); S=3; L=Image.new("RGBA",(W*S//2,H*S//2)); L=Image.new("RGBA",(W,H)); 
    for _ in range(n):
        x,y=cx+r.normal(0,sx),cy+r.normal(0,sy); q=min(rm*2.2,r.lognormal(math.log(rm*.45),.6)); s=int(q*8)+8; i=Image.new("RGBA",(s,s)); d=ImageDraw.Draw(i); d.ellipse((4,4,s-5,s-5),fill=(190,235,250,70),outline=(235,252,255,230),width=max(3,s//10)); d.ellipse((s*.24,s*.2,s*.44,s*.4),fill=(255,255,255,240)); i=i.resize((max(2,int(q*2)),)*2,Image.LANCZOS); put(L,i,x,y)
    b.alpha_composite(L)
def text(b,x,y,s,size,col,st=9):
    L=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(L); d.text((x+4,y+8),s,font=F(size),fill=(0,10,20,190),stroke_width=st,stroke_fill=(0,10,20,190)); L=L.filter(ImageFilter.GaussianBlur(7)); b.alpha_composite(L); ImageDraw.Draw(b).text((x,y),s,font=F(size),fill=col,stroke_width=st,stroke_fill=(4,22,38))
def tag(b,x,y,s,size=50,bg=(224,48,46),fg=(255,255,255),pad=20):
    d=ImageDraw.Draw(b); w=d.textlength(s,font=F(size)); d.rounded_rectangle((x,y,x+w+pad*2,y+size*1.55),12,fill=bg); d.text((x+pad,y+size*.03),s,font=F(size),fill=fg); return x+w+pad*2
def brand(b): d=ImageDraw.Draw(b); d.text((1052,30),"ツレドキ",font=F(38),fill=(255,255,255),stroke_width=2,stroke_fill=(0,30,50)); d.rounded_rectangle((1210,42,1250,66),5,outline=(255,255,255),width=2); d.text((1215,44),"関西",font=F(15),fill=(255,255,255))
def bg(p,blur,con=1.1,br=.95): i=Image.open(p).convert("RGB").resize((W,H)).filter(ImageFilter.GaussianBlur(blur)); return ImageEnhance.Brightness(ImageEnhance.Contrast(ImageEnhance.Color(i).enhance(1.25)).enhance(con)).enhance(br).convert("RGBA")
YL=(255,221,48); WT=(255,255,255)
def A(t1="横を向いた",t2="この瞬間",tg="竿を止めると"):
    b=bg("bgj/0118.png",2.2,1.2,.82); rays(b,980); dark(b)
    f=grade(fit(cut("fish5/B.png"),1130,-2)); put(b,f,668,190)
    j=grade(fit(cut("cut/jig.png"),480,5)); curve(b,[(268,582),(190,628),(90,640),(40,560),(-20,500)],3); put(b,j,262,520); bubbles(b,700,600,24,50,45,4,7)
    tag(b,44,44,tg,50); text(b,40,128,t1,132,WT); text(b,40,280,t2,166,YL); brand(b); return b
def B(t1="なぜ",t2="潜らない？",tg="ダイビングペンシル"):
    b=bg("bgp/0040.png",1.5,1.15,1.25); b=b.transpose(Image.FLIP_LEFT_RIGHT); rays(b,900,5); dark(b,800,190)
    f=grade(fit(cut("fish4/H1.png"),980,-52)); put(b,f,560,215)
    p=grade(fit(cut("cut/pen.png"),470,-31)); curve(b,[(606,192),(430,-20)],3); put(b,p,596,-38); bubbles(b,960,120,50,110,30,7,8)
    tag(b,44,44,tg,46); text(b,40,140,t1,150,WT); text(b,40,310,t2,134,YL); x=tag(b,44,520,"糸を張る",54,(238,240,242),(20,40,60)); ImageDraw.Draw(b).text((x+16,528),"か",font=F(44),fill=WT,stroke_width=3,stroke_fill=(0,20,40)); tag(b,x+80,520,"ゆるめる",54,(255,221,48),(20,40,60)); brand(b); return b
def C():
    b=bg("bgj/0118.png",3,1.2,.8); rays(b,640,9)
    L=[("ジグ","cut/jig.png",(6,70,120),-28,430),("ミノー","cut/mn.png",(0,96,110),4,470),("ダイペン","cut/pen.png",(8,44,96),0,440)]
    ov=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(ov); sk=60
    for i,(n,p,c,r,w) in enumerate(L): x=i*W/3; x0=x-200*(i==0); x9=x+W/3+4+200*(i==2); d.polygon([(x0+sk,0),(x9+sk,0),(x9-sk,H),(x0-sk,H)],fill=(*c,150))
    for i in(1,2): x=i*W/3; d.line([(x+sk,0),(x-sk,H)],fill=(255,255,255,255),width=7)
    b.alpha_composite(ov)
    for i,(n,p,c,r,w) in enumerate(L):
        m=grade(fit(cut(p),w,r)); put(b,m,i*W/3+W/6-m.width/2+6,410-m.height/2); tag(b,i*W/3+(30 if i==0 else 26),612,n,58,(4,22,38))
    text(b,40,30,"同じ1回で",112,WT); text(b,40+ImageDraw.Draw(b).textlength("同じ1回で",font=F(112))+30,30,"ここまで違う",96,YL); return b
if __name__=="__main__":
    for n,f in(("A",A),("B",B),("C",C)): f().convert("RGB").save(f"thumb/{n}.png")
    S=Image.new("RGB",(1280,1490),"white")
    for i,n in enumerate("ABC"): S.paste(Image.open(f"thumb/{n}.png").resize((880,495)) if 0 else Image.open(f"thumb/{n}.png").resize((880,495)),(0,i*497)); S.paste(Image.open(f"thumb/{n}.png").resize((320,180)),(920,i*497+100))
    S.save("thumb/all.jpg",quality=90)
