# カット（clips/*.mp4）・声（voice/）・字・竿の小窓・音を1本につなぐ
#   python3 compose.py カットの置き場 声の置き場 出力.mp4 [倍率] [--audio だけ|--still 秒,秒…]
import sys, os, json, math, subprocess, wave, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
REPO=os.environ.get("REPO","/home/user/fishingbase-japan"); sys.path.insert(1,REPO+"/scripts/cg"); sys.path.insert(1,REPO+"/scripts/video")
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import acts, clips, edit
CD,VD,OUT=sys.argv[1:4]; SC=float(sys.argv[4]) if len(sys.argv)>4 and sys.argv[4][0]!="-" else 1.; FPS=24
W,H=int(1920*SC)//2*2,int(1080*SC)//2*2; px=lambda v:int(round(v*SC))
FONT=os.environ.get("FONT",HERE+"/NSB.otf")
from functools import lru_cache
@lru_cache(None)
def font(s): return ImageFont.truetype(FONT,max(6,px(s)))
OR,BL,GR,WH=(255,150,40),(110,215,255),(90,235,130),(255,255,255); COL=dict(o=OR,b=BL,g=GR,w=WH)
def cue(S,s):
    """"1+0.5" ＝ 2行目の頭＋0.5秒、"1e" ＝ 2行目の終わり、"1%.4" ＝ 2行目の4割の所、"end" """
    if s=="end": return 1e9
    import re; m=re.match(r"(\d)(e|%([\d.]+))?([+-][\d.]+)?$",s); a,b,_=S["cues"][int(m.group(1))]; a-=S["start"]; b-=S["start"]
    return (b if m.group(2)=="e" else a+(b-a)*float(m.group(3)) if m.group(3) else a)+float(m.group(4) or 0)
# ---- 声の時刻
TL=json.load(open(VD+"/timeline.json")); SCN=[]; t=0.
for s,e in zip(TL["scenes"],edit.SCENES):
    assert s["type"]==e["type"],(s["type"],e["type"]); c=t+e.get("lead",.35); cues=[]
    for i,l in enumerate(s["lines"]):
        c+=e.get("gaps",{}).get(i,0); cues.append((c,c+l["dur"],dict(l,wav=VD+"/"+os.path.basename(l["wav"])))); c+=l["dur"]+.30
    end=max(c-.30+e.get("tail",.55),t+e.get("sec",0)); SCN.append(dict(e=e,start=t,end=end,cues=cues,scene=s)); t=end
for S in SCN:
    for g in S['e']['segs']+[S['e']]:
        for k in("at","shake","noteat","noteto"):
            if isinstance(g.get(k),str): g[k]=cue(S,g[k])
TOTAL=t; NF=int(round(TOTAL*FPS))
# ---- カットを読む
CACHE={}
def clip(n):
    if n not in CACHE:
        while len(CACHE)>5: CACHE.pop(next(iter(CACHE)))
        w=int(clips.CLIPS[n]["res"][0]*SC)//2*2
        raw=subprocess.run(["ffmpeg","-loglevel","error","-i",f"{CD}/{n}.mp4","-vf",f"scale={w}:{H}:flags=lanczos","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE,check=True).stdout
        CACHE[n]=np.frombuffer(raw,np.uint8).reshape(-1,H,w,3)
    else: CACHE[n]=CACHE.pop(n)
    return CACHE[n]
# ---- 手元（竿と糸）：動きの計算に使った竿先の動きと、糸の張り
@lru_cache(None)
def hand(n):
    c=clips.CLIPS[n]; keep={}; o=acts.one(c["act"]); r0=acts.run
    def spy(b,ctl,sec,*a,**k): keep["c"]=ctl; return np.zeros((3,9))
    acts.run=spy
    try: acts.one(c["act"])
    except Exception: pass
    acts.run=r0; T=o[:,0]; tip=np.array([np.array(keep["c"](x)[0]) for x in T]); d=tip[:,1]-tip[0,1] if c["env"]=="jig" else tip[:,0]-tip[0,0]; d=d-np.array([keep["c"](x)[1] for x in T]); d=d-d[0]
    v=np.gradient(d,T); ang=np.zeros(len(T)); reel=np.zeros(len(T)); a=0.; r=0.; dt=T[1]-T[0]
    for i in range(len(T)):
        fast=v[i] if abs(v[i])>.75 else 0.
        if c["act"] in("j_free","j_tens","j_fast","m_chi"): fast=0
        a+=fast*dt*(1. if fast>0 else 1.)-a*dt*(1.1 if v[i]>-.75 else 0); a=max(0,min(1.1,a)); r+=max(0,(v[i] if abs(v[i])<=.75 or fast==0 else 0)+a*1.1)*dt; ang[i]=a; reel[i]=r
    ta=(o[:,8]>-.03).astype(float); k=61; ta=np.convolve(np.pad(ta,k//2,mode="edge"),np.ones(k)/k,"valid")
    if c["act"]=="j_pitch":      # 1回しゃくって、戻しながらリールを1回転。体が横を向いている間は糸がゆるんでいる
        e_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); up=[e_((T-.4-i*1.2)/.24) for i in range(4)]; dn=[e_((T-.69-i*1.2)/.75) for i in range(4)]
        ang=.75*sum(u-d for u,d in zip(up,dn)); reel=2*math.pi/9*sum(dn); lie=(np.abs(np.sin(o[:,3]))<.72).astype(float); ta=1-np.convolve(np.pad(lie,10,mode="edge"),np.ones(21)/21,"valid")
    return T,ang,reel,ta
def state(n,ct):
    c=clips.CLIPS[n]; tt=float(np.interp(ct,[q[0] for q in c["tm"]],[q[1] for q in c["tm"]])); T,a,r,ta=hand(n); hit=c.get("hit")
    if hit and tt>hit["t"]+.03: u=min(1,(tt-hit["t"])/.25); return .95*u+.06*math.sin(38*tt),float(np.interp(tt,T,r)),1.
    return float(np.interp(tt,T,a)),float(np.interp(tt,T,r)),float(np.interp(tt,T,ta))
def rod(n,ct,S=1.):
    """左下の小窓：竿・リール・糸（張る＝橙、ゆるむ＝水色）"""
    a,r,ta=state(n,ct); w,h=int(px(330)*S),int(px(250)*S); k=2; im=Image.new("RGBA",(w*k,h*k),(0,0,0,0)); d=ImageDraw.Draw(im); f=lambda x,y:(x*w*k,y*h*k); on=ta>.5; col=OR if on else BL
    d.rounded_rectangle([0,0,w*k-1,h*k-1],int(.07*w*k),fill=(4,22,38,176),outline=(*col,255),width=max(2,int(.012*w*k)))
    th=math.radians(24+48*a); bx,by=.24,.80; L_=.62; pts=[]
    for i in range(25):
        u=i/24; b=(.75*a+.16)*(1 if on else .25)*u*u*1.3; g=th-b; 
        if i: pts.append((pts[-1][0]+L_/24*math.cos(g)*1.0,pts[-1][1]-L_/24*math.sin(g)*w/h))
        else: pts.append((bx,by))
    hx,hy=bx-.15*math.cos(th),by+.15*math.sin(th)*w/h; lw=.012*w*k
    d.line([f(hx,hy),f(bx+.10*math.cos(th),by-.10*math.sin(th)*w/h)],fill=(210,170,120,255),width=int(lw*2.6))
    for i in range(24): d.line([f(*pts[i]),f(*pts[i+1])],fill=(235,240,245,255),width=max(2,int(lw*(1.9-1.4*i/24))))
    tx,ty=pts[-1]; en=(.97,.60); q=[]
    for i in range(21):
        u=i/20; sag=0 if on else .17*4*u*(1-u); q.append(f(tx+(en[0]-tx)*u,ty+(en[1]-ty)*u+sag+(0 if on else .018*math.sin(9*u+2*ct))))
    d.line(q,fill=(*col,255),width=max(2,int(lw*.75)),joint="curve")
    rx,ry=f(bx+.03,by+.075); R=.050*w*k; d.ellipse([rx-R,ry-R,rx+R,ry+R],fill=(60,74,90,255),outline=(235,240,245,255),width=int(lw*.7)); ph=r*9; d.line([(rx,ry),(rx+1.5*R*math.cos(ph),ry+1.5*R*math.sin(ph))],fill=(235,240,245,255),width=int(lw)); d.ellipse([rx+1.5*R*math.cos(ph)-R*.3,ry+1.5*R*math.sin(ph)-R*.3,rx+1.5*R*math.cos(ph)+R*.3,ry+1.5*R*math.sin(ph)+R*.3],fill=(210,170,120,255))
    ft=ImageFont.truetype(FONT,int(.112*w*k)); d.text((.07*w*k,.05*h*k),"糸："+("張る" if on else "ゆるむ"),font=ft,fill=(*col,255))
    return np.array(im.resize((w,h),Image.LANCZOS)),col
# ---- 字
@lru_cache(400)
def text(s,size,col="w",st=9,maxw=1700):
    """s：[o:橙]のように色を付けられる。\\n で段"""
    import re
    ft=font(size); rows=[]
    for ln in s.split("\n"): rows.append([(m.group(2),COL[m.group(1)]) if m.group(1) else (m.group(3),COL[col]) for m in re.finditer(r"\[([obgw]):([^\]]*)\]|([^\[]+)",ln)])
    ws=[sum(ft.getlength(a) for a,_ in r) for r in rows]; pad=px(st*2.2); lh=int(px(size)*1.24); w,h=int(max(ws))+2*pad,lh*len(rows)+2*pad
    sh=Image.new("L",(w,h),0); ds=ImageDraw.Draw(sh); im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    for pas in(0,1):
        for j,r in enumerate(rows):
            x=(w-ws[j])/2
            for a,c in r:
                if pas==0: ds.text((x,pad+j*lh),a,font=ft,fill=255,stroke_width=px(st),stroke_fill=255)
                else: d.text((x,pad+j*lh),a,font=ft,fill=(*c,255),stroke_width=px(st*.62),stroke_fill=(3,20,36,255))
                x+=ft.getlength(a)
        if pas==0: b=sh.filter(ImageFilter.GaussianBlur(px(st*.9))); im.paste((2,14,26,255),(0,0),b.point(lambda v:int(v*.62)))
    return np.array(im)
def paste(fr,im,x,y,al=1.,sc=1.):
    if sc!=1.: im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR)
    h,w=im.shape[:2]; x,y=int(round(x)),int(round(y)); x0,y0,x1,y1=max(0,x),max(0,y),min(fr.shape[1],x+w),min(fr.shape[0],y+h)
    if x1<=x0 or y1<=y0: return
    s=im[y0-y:y1-y,x0-x:x1-x]; a=s[...,3:].astype(np.uint16)*int(al*256)>>8; r=fr[y0:y1,x0:x1]; r[:]=((r.astype(np.uint16)*(255-a)+s[...,:3].astype(np.uint16)*a)//255).astype(np.uint8)
def pop(u): return 1. if u>.22 else .82+.18*(1-(1-u/.22)**3)
# ---- 光のすじ（ジグ・ミノーの海）
yy,xx=np.mgrid[0:135,0:240].astype(np.float32); xx/=240; yy/=135
def rays(t):
    ax=xx-(yy+.35)*.32*(xx-.2)-.10*yy; v=np.zeros_like(ax)
    for i,(f,p,s) in enumerate(((23,0,.11),(41,2,-.17),(67,4,.23))): v+=np.maximum(0,np.sin(ax*f+p+t*s*3))**3*(.5,.32,.2)[i]
    return cv2.resize((v*np.maximum(0,1-yy*1.25)**1.4*(.55+.45*np.sin(3*xx+t*.2))*34).astype(np.uint8),(W,H),interpolation=cv2.INTER_LINEAR)
vg=1-.26*np.clip(((np.linspace(-1,1,W)[None]**2)+(np.linspace(-1,1,H)[:,None]**2)-.75)/1.25,0,1)**1.3; VG=np.repeat((vg*255).astype(np.uint8)[...,None],3,2)
lut=np.arange(256)/255.; lut=np.clip(lut+.10*(lut-.42)*(1-np.abs(2*lut-1)),0,1)**.93; LUT=(lut*255).astype(np.uint8)
def grade(fr,t,env):
    if env!="pencil": fr=cv2.add(fr,np.stack([rays(t)//2,(rays(t)*.92).astype(np.uint8),rays(t)],-1))
    return cv2.multiply(cv2.LUT(fr,LUT),VG,scale=1/255.)
def fr_at(n,ct): c=clip(n); return c[max(0,min(len(c)-1,int(round(ct*FPS))))]
def cover(im,z=1.,cx=.5,cy=.5):
    if z<=1.001: return im
    h,w=im.shape[:2]; cw,ch=int(w/z),int(h/z); x=int((w-cw)*cx); y=int((h-ch)*cy); return cv2.resize(im[y:y+ch,x:x+cw],(w,h),interpolation=cv2.INTER_CUBIC)
gy_,gx_=np.mgrid[-200:201,-200:201].astype(np.float32)/200
GL=np.maximum(0,1-np.hypot(gx_,gy_))**2*(.9*np.exp(-np.abs(gx_)*70)+.9*np.exp(-np.abs(gy_)*70)+1.3*np.exp(-np.hypot(gx_,gy_)*13))
def glint(fr,x,y,s):   # ギラッ：反射の光
    r=px(520*s)//2*2
    if r<8: return
    g=(np.clip(cv2.resize(GL,(r,r)),0,1)*255*min(1,s*1.4)).astype(np.uint8); g=np.stack([g,g,g],-1); x,y=int(x*W-r/2),int(y*H-r/2); x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+r),min(H,y+r); fr[y0:y1,x0:x1]=cv2.add(fr[y0:y1,x0:x1],g[y0-y:y1-y,x0-x:x1-x])
THUMB=None
def poff(seg,j): o=seg.get("off",0); return o[j] if isinstance(o,list) else o
def scene_frame(i,t):
    """場面 i の、場面の中の時刻 t の絵"""
    global THUMB
    S=SCN[i]; e=S["e"]; seg=[g for g in e["segs"] if t>=g["at"]][-1]; u=t-seg["at"]; k=seg["kind"]; rods=[]
    if k=="full":
        n=seg["clip"]; ct=seg.get("off",0)+u*seg.get("speed",1.); L=clips.CLIPS[n]["sec"]-1/FPS; ct=max(0,min(L,ct)); fr=fr_at(n,ct); z=1+seg.get("zoom",0.)*min(1,u/max(.1,seg.get("zt",3.))); hit=clips.CLIPS[n].get("hit")
        if seg.get("shake") is not None and 0<=t-seg["shake"]<.6: a_=(t-seg["shake"]); z*=1.03+.15*math.exp(-a_*6); jx=math.exp(-a_*6)*.45; seg=dict(seg,cx=.5+jx*math.sin(a_*71),cy=.5+jx*math.cos(a_*53)); 
        fr=grade(cover(fr,z,seg.get("cx",.5),seg.get("cy",.5)),S["start"]+t,clips.CLIPS[n]["env"])
        if seg.get("rod",True): rs=seg.get('rs',1.); rods=[(n,ct,px(48) if rs==1 else px(70),H-px(48)-px(250) if rs==1 else px(150),rs)]
        for g0,gx,gy,gs in seg.get('glint',[]):
            if abs(t-g0)<.30: glint(fr,gx,gy,gs*(1-abs(t-g0)/.30)**1.5)
        if seg.get("rew"):   # 巻き戻し
            fr=fr.copy(); 
            for q in range(5): y=int((q*.23+u*1.7)%1*H); fr[y:y+px(7)]=cv2.add(fr[y:y+px(7)],60); d_=px(14); fr[y:y+px(40)]=np.roll(fr[y:y+px(40)],d_ if q%2 else -d_,1)
            paste(fr,text("◀◀",120,"w"),px(70),px(50),.9)
    elif k=="split":
        N=len(seg["clips"]); fr=np.zeros((H,W,3),np.uint8); w=W//N; on=[]
        for j,n in enumerate(seg["clips"]):
            ct=poff(seg,j)+u*seg.get("speed",1.); ct=max(0,min(clips.CLIPS[n]["sec"]-1/FPS,ct)); f=fr_at(n,ct); fr[:,j*w:j*w+min(w,f.shape[1])]=f[:,:w]
            if seg.get("rod",True): rods.append((n,ct,j*w+px(28),H-px(28)-px(250*.72),.72))
        fr=grade(fr,S["start"]+t,clips.CLIPS[seg["clips"][0]]["env"])
        for j in range(1,N): fr[:,j*w-px(3):j*w+px(3)]=(235,245,250)
        for j,lb in enumerate(seg.get("labels",[])):
            if lb: im=text(lb,seg.get("ls",60),"w",8); paste(fr,im,j*w+w/2-im.shape[1]/2,px(24))
        dm=seg.get("dim")
        if dm and any(a<=t<b for a,b,_ in dm):
            j0=[j for a,b,j in dm if a<=t<b][0]
            for j in range(N):
                if j!=j0: fr[:,j*w+(px(3) if j else 0):(j+1)*w-px(3)]//=2
    elif k=="hand":   # 手元の大写し
        n=seg["clip"]; ct=seg.get("off",0)+u*seg.get("speed",1.); fr=cv2.resize(cv2.GaussianBlur(cv2.resize(fr_at(n,ct),(W//6,H//6),interpolation=cv2.INTER_AREA),(0,0),4*max(.4,SC)),(W,H)); fr=(fr*.62).astype(np.uint8); im,_=rod(n,ct,2.9); paste(fr,im,W/2-im.shape[1]/2,H*.455-im.shape[0]/2)
    elif k=="card":   # 終わり：次の動画
        n=seg["clip"]; fr=grade(cover(fr_at(n,u),1+.02*u),S["start"]+t,"jig"); 
        if THUMB is None:
            th=Image.open(REPO+"/docs/strategy/thumbs/cg-ito-mieru.jpg").convert("RGB").resize((px(860),px(484)),Image.LANCZOS); b=Image.new("RGBA",(px(884),px(508)),(255,255,255,255)); b.paste(th,(px(12),px(12))); THUMB=np.array(b)
        a=min(1,u/.5); paste(fr,THUMB,W-px(70)-THUMB.shape[1]+px(60)*(1-a)**2,px(250),a)
    if seg.get("freeze") and t>=seg["freeze"] and t-seg["freeze"]<.25: fr=cv2.add(fr,np.full_like(fr,int(150*(1-(t-seg["freeze"])/.25))))
    fr=fr.copy() if not fr.flags.writeable else fr; bc=None
    for n,ct,x,y,s in rods: im,col=rod(n,ct,s); paste(fr,im,x,y); bc=col
    if k=="split" and seg.get("frame"):
        for j,n in enumerate(seg["clips"]):
            ct=max(0,min(clips.CLIPS[n]["sec"]-1/FPS,poff(seg,j)+u*seg.get("speed",1.))); col=OR if state(n,ct)[2]>.5 else BL; cv2.rectangle(fr,(j*w+px(8),px(8)),((j+1)*w-px(8),H-px(8)),col,px(10))
    for q in e.get("text",[]):
        a,b,s=q[:3]; o=dict(q[3]) if len(q)>3 else {}; a,b=[v if not isinstance(v,str) else cue(S,v) for v in(a,b)]
        if a<=t<b:
            im=text(s,o.get("size",84),o.get("col","w"),o.get("st",10)); z=pop(t-a) if o.get("pop",1) else 1; al=min(1,(b-t)/.12); lim=(W-px(420)-px(24) if k=="full" and rods and rods[0][4]==1 else W-px(60)); z*=min(1,lim/im.shape[1]); cx,cy=o.get("x",.605 if k=="full" and rods and rods[0][4]==1 else .5)*W,o.get("y",.885)*H; paste(fr,im,cx-im.shape[1]*z/2,cy-im.shape[0]*z/2,al,z)
    if e.get("note") and e.get("noteat",0)<=t<e.get("noteto",1e9): im=text(e["note"],30,"w",4); paste(fr,im,W-px(30)-im.shape[1],H-px(14)-im.shape[0],.92)
    if e.get("chap") and t<3.2: im=text(e["chap"],80,"w",10); paste(fr,im,px(40)-px(300)*max(0,1-t/.25)**2,px(24),min(1,(3.2-t)/.2))
    return fr
def audio(path):
    import sfx
    sr=24000; buf=np.zeros(int((TOTAL+.05)*sr),np.float32)
    for S in SCN:
        for c0,_,l in S["cues"]:
            with wave.open(l["wav"]) as w: d=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
            i0=int(c0*sr); buf[i0:i0+len(d)]+=d[:len(buf)-i0]
    with wave.open(path,"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(buf,-1,1)*32767).astype(np.int16).tobytes())
    import render_long; render_long.add_ambient(path)
    tl=[dict(start=S["start"],end=S["end"],cues=S["cues"],scene=dict(mood=S["e"].get("mood",S["scene"].get("mood")),sfx=[[round(cue(S,a),3) if isinstance(a,str) else a,k] for a,k in S["e"].get("sfx",[])])) for S in SCN]
    sfx.apply(path,tl,TOTAL)
def find(T):
    for i,S in enumerate(SCN):
        if T<S["end"]-1e-6: return i,T-S["start"]
    return len(SCN)-1,T-SCN[-1]["start"]
if __name__=="__main__":
    for S in SCN: print(round(S["start"],2),S["e"]["type"],round(S["end"]-S["start"],2),[(round(a-S["start"],2),round(b-S["start"],2)) for a,b,_ in S["cues"]])
    print("total",round(TOTAL,2))
    if "--still" in sys.argv:
        for T in sys.argv[sys.argv.index("--still")+1].split(","): i,t=find(float(T)); Image.fromarray(scene_frame(i,t)).save(f"{OUT}-{float(T):07.2f}.jpg",quality=92)
        sys.exit()
    audio(OUT+".wav")
    if "--audio" in sys.argv: sys.exit()
    a,b=0,NF
    if "--part" in sys.argv: j,n=[int(v) for v in sys.argv[sys.argv.index("--part")+1].split("/")]; a,b=NF*j//n,NF*(j+1)//n
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-ss",str(a/FPS),"-t",str((b-a)/FPS),"-i",OUT+".wav","-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
    for f in range(a,b): i,t=find(f/FPS); p.stdin.write(np.ascontiguousarray(scene_frame(i,t)).tobytes())
    p.stdin.close(); p.wait(); print("done",OUT)
