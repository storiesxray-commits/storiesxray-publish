/* The Street of Years (xr064): towers of 365 windows (15 x 24 + 5 on top), one lit window = one day. Analytic ray tracer, no libraries.
   gcc -O3 -march=native -ffast-math -fopenmp street.c -o street -lm
   street W H SPP < params(text, one frame per line) > rgb24 frames
   line: t cam.xyz aim.xyz fov lens focus shutter_dx.xyz mode xray cut dawn pulse texfile|-  texk texrow texcol texgain far
   rows run along z, facade plane x=0 (right, building at x>0) and x=-WID (left). tower k spans z in [k*PZ, k*PZ+TWD]. k<=0 = years at home */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef struct{float x,y,z;}V; typedef unsigned char u8;
static inline V v(float x,float y,float z){V a={x,y,z};return a;} static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)));} static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static inline V mixv(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} static inline float fr(float x){return x-floorf(x);}
static inline unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;} static inline float hs(int a,int b,int c){return (hu(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
static inline float n2(float x,float y){int i=floorf(x),j=floorf(y);x-=i;y-=j;x=x*x*(3-2*x);y=y*y*(3-2*y);float a=hs(i,j,7),b=hs(i+1,j,7),c=hs(i,j+1,7),d=hs(i+1,j+1,7);return a+(b-a)*x+(c-a)*y+(a-b-c+d)*x*y;}
static float fbm(float x,float y,int o){float a=.5,s=0;for(int i=0;i<o;i++){s+=a*n2(x,y);float t=x*1.6f+y*1.2f;y=y*1.6f-x*1.2f+3.1f;x=t;a*=.5f;}return s;}
#define NC 15
#define NF 24
#define CW 2.2f
#define FH 3.1f
#define TWD (NC*CW)
#define PZ 43.f
#define TH (NF*FH+4.2f)
#define DEP 17.f
#define WID 74.f
#define BASE 4.2f
static struct{float t;V c,a;float fov,lens,foc;V sh;int mode;float xr,cut,dawn,pulse;char tex[256];int tk,tr,tc;float tg;int far;}P;
static u8*TX[4];static int TW0=0,TH0=0;
static int rank365(int k,int i){ /* order of the windows of a dark tower: the 10 lowest are lit, well spread */
  int c=0;unsigned h=hu(k*7919+i*104729+11);for(int j=0;j<365;j++){unsigned g=hu(k*7919+j*104729+11);if(g<h||(g==h&&j<i))c++;}return c;}
static u8*LIT;static int K0=-12,K1=64; static u8*FILL;
static float lit(int k,int side,int r,int c){int i=r*NC+c;if(r>=NF){if(c<5||c>9)return 0;i=360+c-5;} if(i>364)return 0;
  if(P.mode==3){ if(side)return 0; return k==P.tk?(i<P.cut?1:0):0; }               /* the 300 days gathered in one tower */
  if(P.mode==5){if(k<P.far-1)return hs(k*2+side,i,3)<.93f?1:0;if(!side&&r==P.tr&&c==P.tc-1)return P.pulse;if(!side&&r==P.tr&&c==P.tc)return 1;return hs(k*2+side,i,31)<.05f;}
  if(k<=0)return hs(k*2+side,i,3)<.985f; 
  if(P.mode==2&&k==1&&!side){float y=r+hs(i,c,5)*1.3f-.6f; float on=1-ss(P.cut-.5f,P.cut+.5f,y); if(on>0.02f)return on;}   /* lights go out from the top */
  if(k<K1)return LIT[(k*2+side)*366+i]; return 0;}
static V tex(float u,float vv,float foot){ if(!TX[0])return v(0,0,0);int l=foot<1.5f?0:foot<3?1:foot<6?2:3;int w=TW0>>l,h=TH0>>l;float x=cl(u,0,1)*(w-1.01f),y=cl(vv,0,1)*(h-1.01f);int i=x,j=y;x-=i;y-=j;float o[3];for(int k=0;k<3;k++){u8*p=TX[l]+(j*w+i)*3+k;o[k]=(p[0]*(1-x)+p[3]*x)*(1-y)+(p[w*3]*(1-x)+p[w*3+3]*x)*y;o[k]/=255;o[k]=o[k]*o[k];}return v(o[0],o[1],o[2]);}
static V sky(V d){float e=cl(d.y,-.05f,1);V n=mixv(v(.030f,.040f,.068f),v(.004f,.007f,.016f),ss(0,.6f,e));float w=cl(-d.z*.8f+.25f,0,1);n=add(n,mul(v(.10f,.052f,.022f),w*expf(-e*5)));
  float q=1/(e+.18f);float f=fbm(d.x*q*1.4f+3,d.z*q*1.4f,4);n=add(n,mul(v(.012f,.015f,.024f),ss(.42f,.75f,f)*ss(0,.2f,e)));
  if(P.mode==5&&P.dawn<1){V h=v(.150f,.082f,.034f);n=mixv(n,h,(1-P.dawn)*ss(.55f,.02f,e));}
  if(P.dawn>0){V g=mixv(v(.95f,.50f,.27f),mixv(v(.36f,.42f,.55f),v(.07f,.12f,.24f),ss(.12f,.8f,e)),ss(-.02f,.22f,e));float s=ss(.32f,.7f,f)*ss(.02f,.2f,e);g=mixv(g,v(.62f,.42f,.38f),s*.45f);n=mixv(n,mul(g,.55f),P.dawn);}return n;}
static V fogc(V p){V c=v(.017f,.022f,.036f);c=add(c,mul(v(.085f,.046f,.020f),1/(1+expf((p.z-10)/38))));if(P.mode==5)c=v(.150f,.082f,.034f);if(P.dawn>0)c=mixv(c,v(.30f,.24f,.23f),P.dawn);return c;}
/* a lived-in room seen through its window. o: entry point (d=0), rd: local direction (d,y,z) */
static V room(V o,V rd,int k,int r,int c,int side,float px){int id=(k*2+side)*400+r*NC+c;float h1=hs(id,1,1),h2=hs(id,2,1),h3=hs(id,3,1),h4=hs(id,4,1),h5=hs(id,5,1);
  float D=3.0f+h1*1.2f,hw=CW,hh=2.75f;float ta=1e9;int f=0;float t; if(rd.x>1e-5f){t=(D-o.x)/rd.x;if(t<ta){ta=t;f=0;}} if(rd.z>1e-6f)t=(hw-o.z)/rd.z;else t=(0-o.z)/(rd.z-1e-9f);if(t>0&&t<ta){ta=t;f=1;} if(rd.y>1e-6f){t=(hh-o.y)/rd.y;if(t<ta){ta=t;f=2;}}else{t=(0-o.y)/(rd.y-1e-9f);if(t<ta){ta=t;f=3;}}
  V p=add(o,mul(rd,ta));V wall=mixv(v(.72f,.56f,.40f),h2<.33f?v(.60f,.62f,.52f):h2<.6f?v(.78f,.70f,.60f):v(.70f,.42f,.30f),.7f);V al=wall,n=v(-1,0,0);if(f==1)n=v(0,0,rd.z>0?-1:1);if(f==2){n=v(0,-1,0);al=v(.8f,.76f,.7f);}if(f==3){n=v(0,1,0);al=mul(v(.42f,.26f,.15f),.7f+.5f*n2(p.x*2,p.z*14));}
  if(f==0){float pz=.55f+h3*.7f,py=1.55f+h4*.2f,w=.22f+.25f*h5,h=.2f+.16f*h1;float ax=fabsf(p.z-pz)-w,ay=fabsf(p.y-py)-h;if(ax<0&&ay<0){al=(ax>-.03f||ay>-.03f)?v(.08f,.06f,.05f):mixv(v(.25f,.32f,.36f),v(.6f,.42f,.25f),n2(p.z*6+id,p.y*7));}else if(h3>.62f&&p.y<2.05f&&p.z>1.3f){al=fr(p.y*2.9f)<.1f?v(.22f,.14f,.09f):mul(v(.5f+.4f*hs((int)(p.z*17),(int)(p.y*2.9f),id),.32f,.25f),.35f+.5f*hs((int)(p.z*17),id,4));}}
  /* furniture: a sofa / table block, a standing figure in a few rooms */
  float bz0=.15f+h4*.5f,bz1=bz0+1.1f+h5*.4f,by=.5f+h2*.42f,bx0=D-1.25f-h3*.6f,bx1=bx0+.8f;{float a0=(bx0-o.x)/rd.x,a1=(bx1-o.x)/rd.x,b0=(bz0-o.z)/(rd.z+1e-7f),b1=(bz1-o.z)/(rd.z+1e-7f),c0=(0-o.y)/(rd.y+1e-7f),c1=(by-o.y)/(rd.y+1e-7f);float tn=fmaxf(a0,fmaxf(fminf(b0,b1),fminf(c0,c1))),tf=fminf(a1,fminf(fmaxf(b0,b1),fmaxf(c0,c1)));if(tn<tf&&tn>0&&tn<ta){ta=tn;p=add(o,mul(rd,ta));n=tn==a0?v(-1,0,0):p.y>by-.01f?v(0,1,0):v(0,0,rd.z>0?-1:1);al=h1<.5f?v(.30f,.36f,.40f):h1<.75f?v(.46f,.24f,.16f):v(.36f,.33f,.25f);al=mul(al,.8f+.4f*n2(p.y*30,p.z*30));}}
  V L=v(D*(.45f+.3f*h5),h3<.5f?2.2f:1.35f,.35f+h2*1.5f);float warm=.62f+.42f*hs(id,8,1);V lc=mixv(v(1.f,.50f,.19f),v(1.f,.72f,.44f),h4);V l=sub(L,p);float d2=dot(l,l)+.10f;float nl=fabsf(dot(n,l))/sqrtf(d2)*.8f+.2f;V col=mul(had(al,lc),warm*(1.05f*nl/d2*1.35f+.42f));
  V q=sub(L,o);float tc=dot(q,rd)/dot(rd,rd);if(tc>0&&tc<ta+.2f){V m=sub(add(o,mul(rd,tc)),L);float m2=dot(m,m);col=add(col,mul(lc,warm*(2.6f*ss(.030f,.012f,m2)+.10f/(m2*14+.10f))));}
  if(id%23==4&&f!=2){} return mul(col,.80f);}
static V facade(V p,V rd,int k,int side,int*emis,int depth,float foot);
static int hitrow(V o,V d,float*T,int*K,int*F){ /* towers of one row, building x>0 */ float best=*T;int ok=0;float tx=d.x>1e-6f?-o.x/d.x:-1; int s=d.z>=0?1:-1;float zs=o.z;if(o.x<0){if(tx<0)return 0;zs=o.z+d.z*tx;}
  int k=(int)floorf(zs/PZ);if(s<0)k++;else k--;for(int i=0;i<(fabsf(d.z)<1e-5f?3:28);i++,k+=s){if(k<K0||k>=P.far)continue;float z0=k*PZ,z1=z0+TWD;float a0=(0-o.x)/(d.x+1e-9f),a1=(DEP-o.x)/(d.x+1e-9f),b0=(z0-o.z)/(d.z+1e-9f),b1=(z1-o.z)/(d.z+1e-9f),c0=(0-o.y)/(d.y+1e-9f),c1=(TH-o.y)/(d.y+1e-9f);float ax=fminf(a0,a1),bx=fminf(b0,b1),cx=fminf(c0,c1);float tn=fmaxf(ax,fmaxf(bx,cx)),tf=fminf(fmaxf(a0,a1),fminf(fmaxf(b0,b1),fmaxf(c0,c1)));
    /* attic with the last 5 windows */ float e0=(z0+5*CW-o.z)/(d.z+1e-9f),e1=(z0+10*CW-o.z)/(d.z+1e-9f),f1=(TH+FH+.6f-o.y)/(d.y+1e-9f);float t2=fmaxf(ax,fmaxf(fminf(e0,e1),fminf(c0,f1))),t3=fminf(fmaxf(a0,a1),fminf(fmaxf(e0,e1),fmaxf(c0,f1)));
    int f=tn==ax?0:tn==bx?1:2;if(t2<t3&&t2>1e-3f&&(t2<tn||tn>=tf||tn<1e-3f)){tn=t2;tf=t3;f=t2==ax?0:t2==fminf(e0,e1)?1:2;} if(tn<tf&&tn>1e-3f&&tn<best){best=tn;*K=k;*F=f;ok=1;break;} if(s*(k*PZ-zs)>1400)break;} *T=best;return ok;}
static V mirr(V a,int pos){return v(pos?-WID-a.x:-a.x,a.y,a.z);}
#define LP 21.5f
static V lamps(V o,V d,float T,float pix){ /* cool street lamps in two rows (warm light is only for windows) */ V c=v(0,0,0);if(P.mode==3)return c;for(int s=0;s<2;s++){float xl=s?-WID+7.4f:-7.4f;float t=(xl-o.x)/(d.x+1e-9f);if(t<=.5f||t>=T)continue;V p=add(o,mul(d,t));float k=roundf((p.z-9)/LP);if(k*LP+9>P.far*PZ-8)continue;float dz=p.z-k*LP-9,dy=p.y-8.2f;float sc=fabsf(d.x);float ra=.30f+t*pix*.6f;float r2=dz*dz*sc*sc+dy*dy;float fg=expf(-t/420);float g=(ra*ra>r2?7.f*.09f/(ra*ra):0)+.10f/(r2*3+.25f)*.55f;c=add(c,mul(v(.62f,.78f,1.f),(P.mode==4?.45f:.8f)*g*fg*(1-.75f*P.dawn)));}return c;}
static float post(V o,V d,float T,float pix){float a=0;if(P.mode==3)return 0;for(int s=0;s<2;s++){float xl=s?-WID+7.4f:-7.4f;float t=(xl-o.x)/(d.x+1e-9f);if(t<=.5f||t>=T)continue;V p=add(o,mul(d,t));float k=roundf((p.z-9)/LP);if(p.y>8.2f||k*LP+9>P.far*PZ-8)continue;float w=.075f+t*pix*.3f;if(fabsf(p.z-k*LP-9)*fabsf(d.x)<w)a=fmaxf(a,.075f/w*expf(-t/420));}return a;}
static float pool(float x,float z){float a=0;for(int s=0;s<2;s++){float dx=x-(s?-WID+7.4f:-7.4f),dz=z-9-roundf((z-9)/LP)*LP;a+=1/(1+(dx*dx+dz*dz)/22.f);}return P.mode==3?0:a*(1-.8f*P.dawn);}
static V trace(V o,V d,int depth,float pix){float T=1e9;int k=0,f=0,side=-1,k2,f2;float t=1e9;if(hitrow(o,d,&t,&k2,&f2)){T=t;k=k2;f=f2;side=0;}
  V om=mirr(o,1),dm=mirr(d,0);t=T;if(P.mode!=3&&hitrow(om,dm,&t,&k2,&f2)){T=t;k=k2;f=f2;side=1;}
  float zend=P.far*PZ-6;float tg=d.y<-1e-5f?-o.y/d.y:1e9;int ground=tg<T;if(ground)T=tg;if(T>=1e8){return add(sky(d),lamps(o,d,1e8f,pix));}
  V p=add(o,mul(d,T));V c;
  if(ground){if(p.z>zend){ /* sea */ float w=.02f+.04f/(1+T*.01f);V n=nrm(v((fbm(p.x*.5f+P.t*.5f,p.z*.35f-P.t*.4f,4)-.47f)*w*7,1,(fbm(p.x*.5f+40,p.z*.4f+P.t*.45f,4)-.47f)*w*9));V r=sub(d,mul(n,2*dot(d,n)));r.y=fabsf(r.y);float F=.03f+.97f*powf(1-cl(-dot(d,n),0,1),5);c=add(mul(depth?trace(add(p,v(0,.02f,0)),r,depth-1,pix):sky(r),F),mul(v(.012f,.030f,.040f),1+2*P.dawn));}
    else{ float x=p.x,z=p.z;float g=fbm(x*3.1f,z*3.1f,4);float wet=ss(.34f,.56f,fbm(x*.16f+7,z*.11f,4)+.05f);float walk=ss(-7.2f,-7.0f,x)+ss(-WID+7.2f,-WID+7.0f,x);V al=mul(v(.030f,.032f,.036f),.6f+.9f*g);if(walk>.5f){float j=fminf(fr(x/1.2f),fr(z/1.2f));al=mul(v(.075f,.074f,.074f),(j<.02f?.45f:1)*(.65f+.6f*g));wet*=.7f;}
      float mk=fabsf(x+WID*.5f);if(mk<.13f&&fr(z/9)<.45f)al=mixv(al,v(.34f,.34f,.32f),.7f*ss(.3f,.5f,g));
      float am=P.mode==5?1-P.dawn:1/(1+expf((z-6)/20));V E=add(v(.05f,.065f,.10f),mul(v(1.f,.55f,.25f),.62f*am));if(P.dawn>0)E=add(E,mul(v(.5f,.42f,.42f),P.dawn));E=add(E,mul(v(.62f,.78f,1.f),.95f*pool(x,z)));c=had(al,E);
      if(depth){float ro=.006f+.045f*(1-wet);int hsd=(int)(x*997)^(int)(z*991);V n=nrm(v((n2(x*9,z*9)-.5f)*ro*1.6f+(hs(hsd,1,2)-.5f)*ro*.8f,1,(n2(x*9+50,z*9)-.5f)*ro*2.6f+(hs(hsd,3,2)-.5f)*ro*2.6f));V r=sub(d,mul(n,2*dot(d,n)));r.y=fabsf(r.y)+1e-4f;float F=(.03f+.97f*powf(1-cl(-d.y,0,1),5));F=(.10f+F)*(.35f+.65f*wet);c=add(c,mul(trace(add(p,v(0,.01f,0)),r,depth-1,pix*1.7f),F));}}}
  else{V q=side?mirr(p,1):p,e=side?mirr(d,0):d;if(f==0){int em=0;c=facade(q,e,k,side,&em,depth,T*pix);}
    else if(f==1){float g=fbm(q.x*.6f,q.y*.6f,4);float am=k<=0?1.f:0.f;V E=add(v(.05f,.062f,.095f),mul(v(1.f,.52f,.22f),.16f*am*expf(-q.y/40)+(k==1&&e.z>0?.10f:0)));if(P.dawn>0)E=add(E,mul(v(.4f,.34f,.36f),P.dawn));c=had(mul(v(.26f,.25f,.24f),.6f+.6f*g),E);float j=fr(q.y/FH);if(j<.03f)c=mul(c,.6f);}
    else c=mul(v(.10f,.12f,.16f),.10f+.4f*P.dawn);}
  float fg=1-expf(-T/(P.dawn>0&&P.mode!=5?1100.f:P.mode==5&&P.dawn>0?165+935*P.dawn:P.mode==5?165.f:520.f));V fp=add(o,mul(d,fminf(T,420)*.6f));{c=mixv(c,fogc(fp),fg);float po=post(o,d,T,pix);c=mul(c,1-po*.8f);return add(c,lamps(o,d,T,pix));}}
static V facade(V p,V rd,int k,int side,int*em,int depth,float foot){float z=p.z-k*PZ,y=p.y-BASE;int c=(int)floorf(z/CW),r=(int)floorf(y/FH);float u=z-c*CW,w=y-r*FH;float tone=.85f+.3f*hs(k,side,9);float g=fbm(p.z*.9f+k*13,p.y*.55f,5),g2=n2(p.z*22,p.y*22);
  float stain=ss(.45f,.8f,fbm(p.z*2.2f+k,p.y*.12f,4));V al=mul(v(.30f,.285f,.27f),tone*(.62f+.55f*g)*(.9f+.2f*g2)*(1-.38f*stain));
  {float by=p.y/.078f,bx=p.z/.25f+.5f*((int)floorf(by)&1);float jy=fminf(fr(by),1-fr(by))*.078f,jx=fminf(fr(bx),1-fr(bx))*.25f;float m=ss(.007f,.0035f,fminf(jx,jy)),bk=hs((int)floorf(bx),(int)floorf(by),21);float near=ss(.045f,.008f,foot);V br=mul(mixv(v(.30f,.165f,.115f),v(.36f,.24f,.17f),bk),(.62f+.6f*bk)*(.7f+.5f*g)*(.72f+.30f*n2(p.z*90,p.y*90)+.26f*n2(p.z*310,p.y*310))*(.80f+.34f*ss(.08f,.95f,fr(by)))*(1-.35f*ss(.68f,.86f,n2(p.z*150+9,p.y*150))));br=mixv(br,mul(v(.33f,.31f,.29f),.55f+.5f*n2(p.z*60,p.y*60)),m);V av=mul(v(.285f,.200f,.155f),tone*(.62f+.5f*g)*(1-.3f*stain));if(!(w<.20f))al=mixv(av,mul(br,1-.3f*stain),near);}
  float bright=k<=0?1.f:0.f;if(P.mode==5)bright=1-.7f*P.dawn;if(P.mode==2&&k==1&&!side)bright=cl(P.cut/24,0,1);V E=add(v(.055f,.070f,.108f),mul(v(1.f,.50f,.21f),.085f*bright));if(k>=1&&k<4)E=add(E,mul(v(1.f,.52f,.24f),.05f/(k*k)));if(P.dawn>0)E=add(E,mul(v(.42f,.36f,.38f),P.dawn));
  if(P.mode!=3)E=add(E,mul(v(.62f,.78f,1.f),.16f*(.4f+pool(-7.4f,p.z)*.8f)*expf(-fabsf(p.y-6)/7.f)));
  int xr=!side&&P.mode==4&&k==1&&p.y<P.xr;
  if(xr){ /* X-ray: storeys, partitions, stairs and pipes in several depths */ V o=v(0,0,0);float I=0;for(int L=0;L<4;L++){float dd=L*4.2f;float s=dd/fmaxf(rd.x,.05f);float zz=z+rd.z*s,yy=y+rd.y*s;if(zz<0||zz>TWD||yy<-BASE||yy>NF*FH)continue;float aw=.018f+foot*.8f;float a=fabsf(fr(zz/CW+.5f)-.5f)*CW,b=fabsf(fr(yy/FH+.5f)-.5f)*FH;float ln=fmaxf(ss(aw*2.4f,aw*.6f,a)*.55f,ss(aw*3,aw*.7f,b));float uu=fr(zz/CW),vv=fr(yy/FH);if((int)(zz/CW)==7&&L==1){float st=fabsf(vv-floorf(uu*8)/8.f)*FH;ln=fmaxf(ln,ss(aw*3,aw,st)*.9f);}if(L==2&&((int)(zz/CW)%4==1))ln=fmaxf(ln,ss(aw*3,aw,fabsf(uu-.22f)*CW)*.8f+ss(aw*3,aw,fabsf(uu-.32f)*CW)*.5f);I+=ln*(.62f/(1+L*.9f));}
    float ed=expf(-(P.xr-p.y)*1.3f);o=add(v(.006f,.013f,.016f),mul(v(.30f,.86f,.76f),I*.55f+ed*1.1f));if(c>=0&&c<NC&&r>=0&&r<=NF&&lit(k,side,r,c)>0){float a=ss(0,.10f,fminf(u,CW-u))*ss(0,.10f,fminf(w,FH-w));V rm=room(v(.05f,cl(w-.05f,0,2.7f),u),rd,k,r,c,side,foot);o=mixv(o,add(mul(rm,1.25f),v(.10f,.05f,.018f)),a);}return o;}
  if(!side&&P.mode==4&&k==1&&p.y<P.xr+.25f)return v(.55f,1.5f,1.35f);
  float wz0=.42f,wz1=CW-.42f,wy0=.72f,wy1=.72f+1.70f;int win=c>=0&&c<NC&&r>=0&&(r<NF||(r==NF&&c>=5&&c<=9))&&u>wz0&&u<wz1&&w>wy0&&w<wy1;
  if(y<0){ /* street level: closed shops and doors */ float s=fr(z/6.6f)*6.6f;int in=s>.6f&&s<6.f&&p.y<3.2f;V col=had(mul(al,.8f),E);if(in&&depth){V r2=v(-rd.x,rd.y,rd.z);col=add(mul(v(.010f,.012f,.015f),1),mul(trace(side?mirr(add(p,v(-.02f,0,0)),1):add(p,v(-.02f,0,0)),side?mirr(r2,0):r2,0,foot),.10f));}return col;}
  if(!win){ /* concrete: panel joints, floor ledge with its shadow, sill */ float lj=ss(.010f+foot,.004f,fabsf(u-.02f));float led=w<.20f?1:0;float shd=(w>2.62f)?.45f+.55f*ss(3.1f,2.62f,w)*0+.0f:1;al=mul(al,(1-.45f*lj));V n=v(-1,0,0);float k2=led?1.45f:1;if(w>=.20f&&w<.26f)k2=.5f;if(w>2.78f)k2=.62f;int sill=u>wz0-.09f&&u<wz1+.09f&&w>wy0-.105f&&w<=wy0;float sl=0;if(sill){float q=(wy0-w)/.105f;al=mul(v(.40f,.375f,.34f),(.75f+.35f*n2(p.z*60,p.y*60))*(.85f+.25f*n2(p.z*300,p.y*300)));k2=1.25f-.55f*q;sl=ss(.55f,0,q)*.9f+.10f;}else if(u>wz0-.09f&&u<wz1+.09f&&w<=wy0-.105f&&w>wy0-.20f)k2=.45f+.55f*(wy0-.105f-w)/.095f;else if(w>wy1&&w<wy1+.22f&&u>wz0-.13f&&u<wz1+.13f){float q=fr(p.z/.078f),e=fminf(q,1-q)*.078f;al=mul(mixv(v(.27f,.15f,.105f),v(.36f,.23f,.165f),hs((int)floorf(p.z/.078f),k,5)),(.7f+.35f*n2(p.z*90,p.y*90)+.2f*n2(p.z*300,p.y*300))*(e<.004f?.75f:1));}(void)n;(void)shd;V col=mul(had(al,E),k2);
    if(c>=0&&c<NC&&r>=0&&r<=NF){float l=lit(k,side,r,c);if(l>0){float dx=fmaxf(fabsf(u-CW*.5f)-.68f,0),dy=fmaxf(fabsf(w-1.57f)-.85f,0);float q=dx*dx+dy*dy;col=add(col,mul(had(al,v(1.f,.52f,.22f)),l*(.30f*expf(-q*7)+sl*1.1f)));}}return col;}
  /* recessed window: reveal, then the glass 0.22 m behind */ float dp=.22f,s=dp/fmaxf(rd.x,1e-3f);float u2=u+rd.z*s,w2=w+rd.y*s;float L=lit(k,side,r,c);V lampc=v(1.f,.55f,.24f);
  if(u2<wz0||u2>wz1||w2<wy0||w2>wy1){V col=mul(had(mul(al,1.15f),E),w2>wy1?.35f:.8f);return add(col,mul(had(al,lampc),L*(w2<wy0?1.1f:.55f)));}
  float fw=.055f;int fram=u2<wz0+fw||u2>wz1-fw||w2<wy0+fw||w2>wy1-fw;int isT=TX[0]&&!side&&k==P.tk&&r==P.tr&&c==P.tc;if(!isT&&fabsf(u2-CW*.5f)<.028f)fram=1;
  if(fram){float a=fminf(fminf(u2-wz0,wz1-u2),fminf(w2-wy0,wy1-w2));float mid=a>fw&&fabsf(u2-CW*.5f)<.028f;float bev=mid?1-fabsf(u2-CW*.5f)/.028f:a/fw;float gr=.8f+.3f*n2(u2*(a==u2-wz0||a==wz1-u2?160:9),w2*(a==u2-wz0||a==wz1-u2?9:160));V wd=mul(v(.115f,.085f,.066f),gr*(.55f+.75f*ss(.05f,.35f,bev)-.35f*ss(.35f,.5f,bev)+.30f*ss(.5f,.62f,bev)));V col=mul(had(wd,E),1.6f);return add(col,mul(had(wd,lampc),L*(.10f+1.5f*ss(.78f,1.f,bev))));}
  V col=v(0,0,0);
  if(isT){float s2=.16f/fmaxf(rd.x,.05f);float a=(u2+rd.z*s2-wz0-fw)/(wz1-wz0-2*fw),b=(w2+rd.y*s2-wy0-fw)/(wy1-wy0-2*fw);a=.5f+(a-.5f)*.94f;b=.5f+(b-.5f)*.94f;V q=tex(side?a:1-a,1-b,foot*TW0/(1.25f));col=mul(q,P.tg);}
  else if(L>0){int id=(k*2+side)*400+r*NC+c;float h=hs(id,11,1),h2=hs(id,12,1);float cu=(u2-wz0)/(wz1-wz0);float wl=h<.55f?.10f+.22f*h2:.04f,wr=h<.55f?.10f+.20f*hs(id,13,1):.05f;float bl=h>.80f?wy1-(.3f+.9f*h2):wy1;V rm=room(v(.05f,w2-.05f>0?w2-.05f:0,u2),v(rd.x,rd.y,rd.z),k,r,c,side,foot);
    if(cu<wl||cu>1-wr||w2>bl){float fo=w2>bl&&cu>=wl&&cu<=1-wr?.75f+.25f*ss(.1f,.3f,fr(w2*14)):.72f+.28f*sinf(u2*(46+20*h2)+sinf(w2*1.5f+h*9)*.8f);V cc=mixv(v(.90f,.60f,.36f),v(.82f,.42f,.24f),h2);rm=add(mul(had(cc,lampc),fo*.62f),mul(rm,.12f));}
    col=mul(rm,L*(P.mode==4&&k>1?1.9f:P.mode==5&&k<P.far-1?2.4f:1)); if(P.mode==1&&!side&&k==0){float ph=P.pulse*22-(r-4)*3.0f-c*.55f;col=mul(col,1+.75f*expf(-ph*ph*.5f));}
    if(id%29==3){col=mul(col,.82f+.18f*n2(P.t*3,id));} }
  if(L<1){col=add(col,mul(v(.006f,.008f,.012f),1-L));}
  /* glass mirrors the other side of the avenue */ if(depth){V r2=v(-rd.x,rd.y,rd.z);r2.z+=(hs(k*31+side,r,c)-.5f)*.05f;r2.y+=(hs(k*31+side,c,r+90)-.5f)*.03f;V pp=add(p,v(-.02f,0,0));V m=trace(side?mirr(pp,1):pp,side?mirr(r2,0):r2,0,foot*1.5f);if(isT)m=v(fminf(m.x,.12f),fminf(m.y,.12f),fminf(m.z,.12f));float F=.05f+.95f*powf(1-cl(rd.x,0,1),5);col=add(mul(col,1-F),mul(m,F*(isT?1.0f:1.9f)));}
  return col;}
static float tm(float x){x*=1.f;return cl((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f),0,1);}
int main(int ac,char**av){int W=atoi(av[1]),H=atoi(av[2]),S=atoi(av[3]);LIT=calloc((K1+2)*2*366+800,1);for(int k=1;k<K1;k++)for(int s=0;s<2;s++)for(int i=0;i<365;i++)LIT[(k*2+s)*366+i]=rank365(k*2+s,i)<10;
  if(ac>4){int kk,rr,cc;for(int a=4;a<ac;a++)if(sscanf(av[a],"%d,%d,%d",&kk,&rr,&cc)==3){u8*q=LIT+(kk*2)*366;if(!q[rr*NC+cc]){for(int i=364;i>=0;i--)if(q[i]){q[i]=0;break;}q[rr*NC+cc]=1;}}}
  u8*img=malloc(W*H*3);float*acc=malloc(sizeof(float)*W*H*3);char ln[1024];char last[256]="";while(fgets(ln,1024,stdin)){float x[30];char tf[256];int off=0;
    if(sscanf(ln,"%f %f %f %f %f %f %f %f %f %f %f %f %f %d %f %f %f %f %255s %d %d %d %f %d",&P.t,&P.c.x,&P.c.y,&P.c.z,&P.a.x,&P.a.y,&P.a.z,&P.fov,&P.lens,&P.foc,&P.sh.x,&P.sh.y,&P.sh.z,&P.mode,&P.xr,&P.cut,&P.dawn,&P.pulse,tf,&P.tk,&P.tr,&P.tc,&P.tg,&P.far)<24){fprintf(stderr,"bad line %s",ln);return 1;}
    if(strcmp(tf,"-")==0)TX[0]=0;else if(strcmp(tf,last)){FILE*f=fopen(tf,"rb");if(!f){fprintf(stderr,"no tex %s\n",tf);return 1;}int w,h;if(fscanf(f,"P6 %d %d 255",&w,&h)!=2)return 1;fgetc(f);TW0=w;TH0=h;static u8*buf[4];for(int l=0;l<4;l++)buf[l]=realloc(buf[l],(w>>l)*(h>>l)*3+64);if(fread(buf[0],3,w*h,f)!=(size_t)w*h)return 1;fclose(f);for(int l=1;l<4;l++){int a=w>>l,b=h>>l,q=w>>(l-1);for(int j=0;j<b;j++)for(int i=0;i<a;i++)for(int c=0;c<3;c++){u8*s=buf[l-1]+(j*2*q+i*2)*3+c;buf[l][(j*a+i)*3+c]=(s[0]+s[3]+s[q*3]+s[q*3+3])>>2;}}for(int l=0;l<4;l++)TX[l]=buf[l];strcpy(last,tf);}
    V w=nrm(sub(P.a,P.c)),u=nrm(crs(v(0,1,0),w)),up=crs(w,u);float fo=1/tanf(P.fov*.5f);float pix=2/(fo*H);
#pragma omp parallel for schedule(dynamic,8)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){V a=v(0,0,0);unsigned h0=hu(i*1973u+j*9277u);for(int s=0;s<S;s++){float r1=fr(s*.7548777f+(h0&1023)/1024.f),r2=fr(s*.5698403f+((h0>>10)&1023)/1024.f),r3=(s+fr((h0>>20)/997.f))/S-.5f;float lr=sqrtf(fr(s*.6180340f+.5f)),la=6.2831853f*(s*.381966f+((h0>>5)&255)/256.f);
        float X=(2*(i+r1)-W)/H,Y=(H-2*(j+r2))/H;V d=add(add(mul(u,X),mul(up,Y)),mul(w,fo));V fp=mul(d,P.foc/fo);V le=add(mul(u,cosf(la)*lr*P.lens),mul(up,sinf(la)*lr*P.lens));V o=add(add(P.c,le),mul(P.sh,r3));V c=trace(o,nrm(sub(fp,le)),2,pix);c.x=fminf(c.x,6);c.y=fminf(c.y,6);c.z=fminf(c.z,6);a=add(a,c);}
      float*q=acc+(j*W+i)*3;q[0]=a.x/S;q[1]=a.y/S;q[2]=a.z/S;}
    {char sf[300];snprintf(sf,300,"%s/sp_%d.txt",getenv("SPR")?getenv("SPR"):"/nope",(int)lrintf(P.t*30));FILE*f=P.mode==3?fopen(sf,"r"):0;float x0,y0,z0,x1,y1,z1,g;if(f){while(fscanf(f,"%f %f %f %f %f %f %f",&x0,&y0,&z0,&x1,&y1,&z1,&g)==7)for(int s=0;s<12;s++){float q=(s+.5f)/12;V r=sub(v(x0+(x1-x0)*q,y0+(y1-y0)*q,z0+(z1-z0)*q),P.c);float dz=dot(r,w);if(dz<1)continue;float sx=(dot(r,u)/dz*fo*H+W)*.5f,sy=(H-dot(r,up)/dz*fo*H)*.5f,hw=fmaxf(.62f/dz*fo*H*.5f,.7f),hh=fmaxf(.80f/dz*fo*H*.5f,.9f);float en=g/12*fminf(1,(.62f/dz*fo*H*.5f)/hw+.35f);for(int j=(int)(sy-hh-1);j<=sy+hh+1;j++)for(int i=(int)(sx-hw-1);i<=sx+hw+1;i++){if(i<0||j<0||i>=W||j>=H)continue;float a=cl(hw+.5f-fabsf(i+.5f-sx),0,1)*cl(hh+.5f-fabsf(j+.5f-sy),0,1)*en;float*q2=acc+(j*W+i)*3;q2[0]+=a*1.5f;q2[1]+=a*.84f;q2[2]+=a*.36f;}}fclose(f);}}
    /* bloom at 1/8 */ int bw=W/8,bh=H/8;static float*b1=0,*b2=0;b1=realloc(b1,bw*bh*12);b2=realloc(b2,bw*bh*12);for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=0;y<8;y+=2)for(int x2=0;x2<8;x2+=2)s+=fmaxf(acc[((j*8+y)*W+i*8+x2)*3+c]-.35f,0);b1[(j*bw+i)*3+c]=s/16;}
    for(int it=0;it<3;it++){int R=3+it*3;for(int j=0;j<bh;j++)for(int c=0;c<3;c++){for(int i=0;i<bw;i++){float s=0;for(int x2=-R;x2<=R;x2++)s+=b1[(j*bw+(int)cl(i+x2,0,bw-1))*3+c];b2[(j*bw+i)*3+c]=s/(2*R+1);}}for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=-R;y<=R;y++)s+=b2[((int)cl(j+y,0,bh-1)*bw+i)*3+c];b1[(j*bw+i)*3+c]=s/(2*R+1);}}
#pragma omp parallel for
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){float fx=cl((i+.5f)/8-.5f,0,bw-1.01f),fy=cl((j+.5f)/8-.5f,0,bh-1.01f);int ix=fx,iy=fy;fx-=ix;fy-=iy;for(int c=0;c<3;c++){float*q=b1+(iy*bw+ix)*3+c;float bl=(q[0]*(1-fx)+q[3]*fx)*(1-fy)+(q[bw*3]*(1-fx)+q[bw*3+3]*fx)*fy;float y=tm((acc[(j*W+i)*3+c]+bl*.55f)*1.25f);y=powf(y,1/2.2f)*255+hs(i,j,c+(int)(P.t*60))-.5f;img[(j*W+i)*3+c]=cl(y+.5f,0,255);}}
    fwrite(img,3,W*H,stdout);fflush(stdout);}return 0;}
