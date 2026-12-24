// ツレドキ C++ の場面（scripts/cg/cpp）：海中の光の筋・水面のゆらぎ・ベイトボール・捕食魚・青いかすみ
// 依存なし（標準ライブラリだけ）。PPM を標準出力に出し、ffmpeg で mp4 にする。
// 使い方は scripts/cg/cpp/README.md（render.sh が組み立てから mp4 まで行う）
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <thread>
#include <cstring>
struct V{float x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline float len(V a){return std::sqrt(dot(a,a));}
static inline V nrm(V a){float l=len(a);return l>1e-6f?a*(1.f/l):V{0,0,1};}
static inline float clamp01(float v){return v<0?0:v>1?1:v;}
static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static float hash(float x,float y){float h=std::sin(x*127.1f+y*311.7f)*43758.5453f;return h-std::floor(h);}
static float vnoise(float x,float y){float ix=std::floor(x),iy=std::floor(y),fx=x-ix,fy=y-iy;
  float a=hash(ix,iy),b=hash(ix+1,iy),c=hash(ix,iy+1),d=hash(ix+1,iy+1);
  fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);return mix(mix(a,b,fx),mix(c,d,fx),fy);}
static float fbm(float x,float y){float s=0,a=.5f;for(int i=0;i<4;i++){s+=a*vnoise(x,y);x*=2.03f;y*=2.03f;a*=.5f;}return s;}
// 水面の光の網（コースティクス）：2つのノイズの差の細い線
static float caustic(float x,float y,float t){float a=fbm(x*1.3f+t*.35f,y*1.3f-t*.2f),b=fbm(x*1.3f-t*.25f+5,y*1.3f+t*.3f+3);
  float d=std::fabs(a-b);return std::pow(clamp01(1-d*7),3.f);}

struct Fish{V p,v;};
struct Mesh{std::vector<float> vtx;std::vector<unsigned> idx;int nv=0,nt=0;int tw=0,th=0;std::vector<unsigned char> tex;float minx=1e9,maxx=-1e9;};
static Mesh loadMesh(const char*base){Mesh m;char p[512];snprintf(p,512,"%s.mesh",base);FILE*f=fopen(p,"rb");if(!f){fprintf(stderr,"no %s\n",p);exit(1);}
  unsigned a,b;fread(&a,4,1,f);fread(&b,4,1,f);m.nv=a;m.nt=b;m.vtx.resize(a*8);m.idx.resize(b*3);fread(m.vtx.data(),4,a*8,f);fread(m.idx.data(),4,b*3,f);fclose(f);
  for(int i=0;i<m.nv;i++){m.minx=std::min(m.minx,m.vtx[i*8]);m.maxx=std::max(m.maxx,m.vtx[i*8]);}
  snprintf(p,512,"%s.ppm",base);f=fopen(p,"rb");int mx;fscanf(f,"P6 %d %d %d",&m.tw,&m.th,&mx);fgetc(f);m.tex.resize(m.tw*m.th*3);fread(m.tex.data(),1,m.tex.size(),f);fclose(f);return m;}
static const char* opt(int argc,char**argv,const char*k,const char*d){for(int i=1;i+1<argc;i++)if(!strcmp(argv[i],k))return argv[i+1];return d;}
int main(int argc,char**argv){
  // --w 1280 --h 720 --fps 30 --sec 6 --n 2500 --small m/maiwashi --big m/tachiuo（none で出さない） --big-scale 1.1 --depth 8 --seed 7
  int W=atoi(opt(argc,argv,"--w","1280")),H=atoi(opt(argc,argv,"--h","720")),FPS=atoi(opt(argc,argv,"--fps","30"));
  float SEC=atof(opt(argc,argv,"--sec","6")),BIG=atof(opt(argc,argv,"--big-scale","1.1")),DEPTH=atof(opt(argc,argv,"--depth","8"));
  Mesh mI=loadMesh(opt(argc,argv,"--small","m/maiwashi"));
  const char*bigp=opt(argc,argv,"--big","m/tachiuo"); bool hasBig=strcmp(bigp,"none")!=0; Mesh mT; if(hasBig)mT=loadMesh(bigp);
  const int N=atoi(opt(argc,argv,"--n","2500")); std::vector<Fish> f(N); srand(atoi(opt(argc,argv,"--seed","7")));
  float deep=clamp01((DEPTH-5)/60.f); // 0=浅い 1=深い（70m前後）：光と色を落とす
  auto rnd=[]{return rand()/(float)RAND_MAX*2-1;};
  V C{0,-6,0}; // 群れの中心（水深6m）
  for(auto&q:f){V d=nrm({rnd(),rnd()*.6f,rnd()});q.p=C+d*(2.5f+2*std::fabs(rnd()));q.v={0,0,0};}
  std::vector<float> img(W*H*3),zb(W*H);
  std::vector<unsigned char> out(W*H*3);
  int frames=(int)(FPS*SEC); float dt=1.f/FPS;
  V sunDir=nrm({.1f,1,.05f});
  for(int fr=0;fr<frames;fr++){
    float t=fr*dt;
    // 捕食魚（タチウオ型の細長い銀の魚）：群れを横切る
    V P{mix(-14.f,14.f,t/SEC),-6+std::sin(t*1.3f)*.6f,std::sin(t*.7f)*1.5f};
    V Pv=nrm({1,std::cos(t*1.3f)*.08f,std::cos(t*.7f)*.15f});
    // 群れの動き：中心へ引く・中心のまわりを回る・捕食魚から逃げる・ゆらぎ（近似ボイド）
    for(int i=0;i<N;i++){auto&q=f[i];V r=q.p-C;float d=len(r);
      V tang=nrm(cross({0,1,0},r));
      V acc=r*(-(d-3.0f)/std::max(d,.1f))*4.5f + tang*2.6f;
      acc.y+=-r.y*.8f;
      V e=q.p-P;float de=len(e);if(hasBig&&de<2.6f)acc=acc+nrm(e)*(9.f*(2.6f-de));
      acc=acc+V{std::sin(i*1.7f+t*2.f),std::sin(i*.9f+t*1.6f)*.5f,std::cos(i*1.3f+t*2.3f)}*.8f;
      q.v=(q.v+acc*dt)*.96f; float sp=len(q.v); if(sp>5.5f)q.v=q.v*(5.5f/sp); q.p=q.p+q.v*dt;}
    // カメラ：下から見上げ、ゆっくり回り込む
    float ca=t*.12f; V cam{std::sin(ca)*7.5f,-9.f,std::cos(ca)*7.5f}; V tgt=V{0,-5.f,0}*.6f+P*.4f;
    V fw=nrm(tgt-cam),rt=nrm(cross(fw,{0,1,0})),up=cross(rt,fw); float fl=1.25f*H;
    auto proj=[&](V p,float&sx,float&sy,float&z)->bool{V d=p-cam;z=dot(d,fw);if(z<.2f)return false;
      sx=W*.5f+dot(d,rt)/z*fl; sy=H*.5f-dot(d,up)/z*fl; return true;};
    // 背景：水の色（深さと見上げ角）＋水面のゆらぎ＋光の筋
    float ssx,ssy,ssz; V sunP=cam+sunDir*100; bool sv=proj(sunP,ssx,ssy,ssz);
    auto rowjob=[&](int y0,int y1){for(int y=y0;y<y1;y++)for(int x=0;x<W;x++){
      V rd=nrm(fw*fl+rt*(x-W*.5f)+up*(H*.5f-y));
      float upk=clamp01(rd.y*.5f+.5f);
      float upk2=upk*upk;float dk=1-deep*.85f;float r=mix(.002f,.03f,upk2)*dk,g=mix(.02f,.20f,upk2)*dk,b=mix(.05f,.34f,upk2)*(1-deep*.6f);
      if(rd.y>0&&deep<.5f){float tt=(0-cam.y)/rd.y; V s=cam+rd*tt; // 水面との交点
        float c=caustic(s.x*.35f,s.z*.35f,t); float fade=std::exp(-tt*.03f);
        float n=fbm(s.x*.2f+t*.1f,s.z*.2f);
        float w=std::pow(rd.y,2.f);r+=(.06f*n+.10f*c)*fade*w; g+=(.18f*n+.22f*c)*fade*w; b+=(.20f*n+.22f*c)*fade*w;
        float sd=clamp01(dot(rd,sunDir)); float sun=std::pow(sd,40.f)*1.2f+std::pow(sd,6.f)*.25f;
        r+=sun*.6f;g+=sun*.9f;b+=sun*.9f;}
      if(sv){ // 光の筋：太陽方向から放射状の帯がゆらぐ
        float ang=std::atan2(y-ssy,x-ssx); float band=fbm(ang*6.f+t*.15f,t*.1f);
        float rays=std::pow(clamp01(band*2.2f-.8f),1.5f)*clamp01(1-std::hypot(x-ssx,y-ssy)/(H*2.2f));
        rays*=(1-deep);r+=rays*.08f;g+=rays*.35f;b+=rays*.40f;}
      int k=(y*W+x)*3; img[k]=r;img[k+1]=g;img[k+2]=b; zb[y*W+x]=1e9f;}};
    {std::vector<std::thread> th; int T=std::max(1u,std::thread::hardware_concurrency());
     for(int i=0;i<T;i++)th.emplace_back(rowjob,H*i/T,H*(i+1)/T); for(auto&x:th)x.join();}
    // 魚を楕円で描く（向き・銀の反射・距離のかすみ・Zバッファ）
    auto drawFish=[&](V p,V dir,float L,float Wd,float shine,float base){
      float sx,sy,z; if(!proj(p,sx,sy,z))return; float sx2,sy2,z2; if(!proj(p+dir*L,sx2,sy2,z2))return;
      float ax=sx2-sx,ay=sy2-sy,al=std::hypot(ax,ay); float hl=std::max(al*.5f,1.f); float hw=std::max(Wd/z*fl,.6f);
      if(al<1e-3f){ax=1;ay=0;al=1;} ax/=al;ay/=al; float cx=(sx+sx2)*.5f,cy=(sy+sy2)*.5f;
      int R=(int)(hl+hw+2); float fog=std::exp(-z*.07f);
      V nU=nrm(cross(dir,rt)); float flash=std::pow(clamp01(std::fabs(dot(nU,sunDir))),6.f)*shine;
      float lit=base+.35f*clamp01(dot(nrm(cross(rt,dir)),sunDir)*.5f+.5f)+flash;
      for(int yy=(int)cy-R;yy<=(int)cy+R;yy++){if(yy<0||yy>=H)continue;
        for(int xx=(int)cx-R;xx<=(int)cx+R;xx++){if(xx<0||xx>=W)continue;
          float dx=xx-cx,dy=yy-cy,u=(dx*ax+dy*ay)/hl,v=(-dx*ay+dy*ax)/hw;
          float taper=u>0?1-u*u*.6f:1-u*u*.9f; if(u*u+v*v/(taper*taper+1e-3f)>1)continue;
          int id=yy*W+xx; if(z>=zb[id])continue; zb[id]=z; int k=id*3;
          float belly=clamp01(.5f-v*.5f);
          float cr=lit*(.18f+.45f*belly),cg=lit*(.28f+.45f*belly),cb=lit*(.36f+.42f*belly);
          img[k]=mix(img[k],cr,fog);img[k+1]=mix(img[k+1],cg,fog);img[k+2]=mix(img[k+2],cb,fog);}}};
    struct SV{float x,y,z,u,v,l;};
    auto drawMesh=[&](const Mesh&m,V p,V dir,float scale,float phase,float amp,float shine,float tint){
      V fx=nrm(dir),fz=nrm(cross(fx,{0,1,0})),fy=cross(fz,fx); float span=m.maxx-m.minx;
      static thread_local std::vector<SV> sv; sv.resize(m.nv);
      for(int i=0;i<m.nv;i++){const float*q=&m.vtx[i*8]; float u=(m.maxx-q[0])/span; // 0=頭 1=尾
        float bend=std::sin(phase-u*5.f)*amp*u*u;
        V lp=fx*(q[0]*scale)+fy*(q[1]*scale)+fz*(q[2]*scale+bend*scale*span); V w=p+lp;
        V n=nrm(fx*q[3]+fy*q[4]+fz*q[5]);
        float d=clamp01(dot(n,sunDir)*.5f+.5f); V h=nrm(sunDir-nrm(w-cam)); float sp=std::pow(clamp01(dot(n,h)),24.f)*shine;
        float sx,sy,z; if(!proj(w,sx,sy,z)){sv[i].z=-1;continue;} sv[i]={sx,sy,z,q[6],q[7],.35f+.75f*d+sp};}
      for(int t=0;t<m.nt;t++){const SV&a=sv[m.idx[t*3]],&b=sv[m.idx[t*3+1]],&c=sv[m.idx[t*3+2]]; if(a.z<0||b.z<0||c.z<0)continue;
        float area=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x); if(std::fabs(area)<1e-6f)continue;
        int x0=std::max(0,(int)std::floor(std::min({a.x,b.x,c.x}))),x1=std::min(W-1,(int)std::ceil(std::max({a.x,b.x,c.x})));
        int y0=std::max(0,(int)std::floor(std::min({a.y,b.y,c.y}))),y1=std::min(H-1,(int)std::ceil(std::max({a.y,b.y,c.y})));
        if(x0>x1||y0>y1)continue; float ia=1/a.z,ib=1/b.z,ic=1/c.z;
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;
          float w0=((b.x-px)*(c.y-py)-(b.y-py)*(c.x-px))/area,w1=((c.x-px)*(a.y-py)-(c.y-py)*(a.x-px))/area,w2=1-w0-w1;
          if(w0<0||w1<0||w2<0)continue; float iz=w0*ia+w1*ib+w2*ic,z=1/iz; int id=y*W+x; if(z>=zb[id])continue; zb[id]=z;
          float uu=(w0*a.u*ia+w1*b.u*ib+w2*c.u*ic)*z,vv=(w0*a.v*ia+w1*b.v*ib+w2*c.v*ic)*z,l=w0*a.l+w1*b.l+w2*c.l;
          int tx=std::min(m.tw-1,std::max(0,(int)(uu*m.tw))),ty=std::min(m.th-1,std::max(0,(int)(vv*m.th)));
          const unsigned char*tc=&m.tex[(ty*m.tw+tx)*3]; float fog=std::exp(-z*(.075f+deep*.08f)); int k=id*3;
          float cr=std::pow(tc[0]/255.f,2.2f)*l*tint,cg=std::pow(tc[1]/255.f,2.2f)*l*tint,cb=std::pow(tc[2]/255.f,2.2f)*l*tint;
          img[k]=mix(img[k],cr,fog);img[k+1]=mix(img[k+1],cg,fog);img[k+2]=mix(img[k+2],cb,fog);}}};
    for(int i=0;i<N;i++)drawMesh(mI,f[i].p,nrm(f[i].v),1.f,t*14.f+i,.10f,.9f,1.f);
    if(hasBig)drawMesh(mT,P,Pv,BIG,t*5.f,.25f,1.4f,1.1f);
    // 浮遊物（マリンスノー）
    for(int i=0;i<500;i++){V p{hash(i,1)*30-15,-hash(i,2)*14,hash(i,3)*30-15}; p.y+=std::fmod(t*.15f+hash(i,4),1.f)*.5f;
      float sx,sy,z; if(!proj(p,sx,sy,z))continue; int xx=sx,yy=sy; if(xx<0||yy<0||xx>=W||yy>=H||z>=zb[yy*W+xx])continue;
      int k=(yy*W+xx)*3; float a=.25f*std::exp(-z*.08f); img[k]+=a*.6f;img[k+1]+=a*.8f;img[k+2]+=a*.8f;}
    // 出力（トーンマップ＋ガンマ）
    for(int i=0;i<W*H*3;i++){float v=img[i]; v=v/(1+v*.6f); out[i]=(unsigned char)(255*std::pow(clamp01(v*1.25f),1/2.2f));}
    printf("P6\n%d %d\n255\n",W,H); fwrite(out.data(),1,out.size(),stdout);
  }
}
