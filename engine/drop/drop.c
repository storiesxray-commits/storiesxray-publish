/* xr066 world B, "The drop": one heavy drop hanging from a dark wet edge, a living picture inside it. gcc -O3 -march=native -ffast-math -fopenmp drop.c -o drop -lm
   drop W H SPP < frames > rgb24.  frame: float32 [t camz camy sag wob gold blue inner bgk 0 0 0] + inner picture 540x960x3 u8 + background 135x240x3 u8 (blurred) */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <omp.h>
typedef struct{float x,y,z;}V;typedef unsigned char u8;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}static inline V mixv(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}static inline float fr(float x){return x-floorf(x);}
static inline unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}static inline float hs(int a,int b,int c){return(hu(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
static float n3(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);x-=i;y-=j;z-=k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);float r=0;for(int a=0;a<8;a++)r+=hs(i+(a&1),j+((a>>1)&1),k+(a>>2))*((a&1)?x:1-x)*((a&2)?y:1-y)*((a&4)?z:1-z);return r;}
static __thread float sag,wob,GO,BL,RS,CY,XO,YO;static float T,INN,BGK,TWO,G_[2],S_[2],F_[2],WB;static float BLG;static __thread u8*IP;static u8*IN2;static u8*IN_,*BG;static float LUT[256];
#define IW 540
#define IH 960
static V samp(u8*I,int w,int h,float u,float s){float x=cl(u,0,1)*(w-1.01f),y=cl(s,0,1)*(h-1.01f);int i=x,j=y;x-=i;y-=j;V o;float*q=(float*)&o;for(int c=0;c<3;c++){u8*p=I+(j*w+i)*3+c;q[c]=(LUT[p[0]]*(1-x)+LUT[p[3]]*x)*(1-y)+(LUT[p[w*3]]*(1-x)+LUT[p[w*3+3]]*x)*y;}return o;}
static inline float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*h*k*(1/6.f);}
/* axially symmetric body: sphere + neck, melted into the wet edge */
static float twigw(float x){return 4.35f+.055f*x+.10f*sinf(x*.42f+.6f);}
static inline float twigy(float x){return twigw(x+XO)-YO;}
static float twig(V p){float X=p.x+XO;float lo=twigy(p.x)-.80f-p.y;if(lo>1.0f)return lo;float y=p.y-twigy(p.x),z=p.z;float an=atan2f(y,z);float r=.62f+.035f*sinf(X*2.1f)+.05f*expf(-(X+2.9f)*(X+2.9f)*2.2f)+.05f*expf(-(X-3.6f)*(X-3.6f)*3.f);r+=.018f*sinf(an*9+X*.8f)+.012f*sinf(X*7+an*3);return (sqrtf(y*y+z*z)-r)*.8f;}
/* pendant drop: round below, one smooth profile above that thins into a neck and opens again where it wets the twig */
static float body(V p){float ys=(p.y-CY)/(1+wob),rr=sqrtf(p.x*p.x+p.z*p.z)*(1+wob*.5f);if(ys<=0)return (sqrtf(rr*rr+ys*ys)-RS)*.70f;float top=4.05f-CY;float h=ys/top;if(h>1.f)return sag>1?sqrtf(rr*rr+(p.y-4.05f)*(p.y-4.05f))*.8f:fmaxf(rr-.30f,p.y-4.35f);float nk=sag<=1?.60f+(.24f-.60f)*sag:.24f-(sag-1)*3.f;float k=powf(h,1.92f);float sh=powf(1-k,1.75f+.9f*sag);float R=nk+(RS-nk)*sh;R=R+(.30f-R)*ss(.90f,1.f,h)*(sag<=1);return (rr-R)*.70f;}
static float map(V p){return sag>1?fminf(body(p),twig(p)):smin(body(p),twig(p),.85f);}
static V grad(V p){const float e=.0025f;float d=map(p);return nrm(v(map(v(p.x+e,p.y,p.z))-d,map(v(p.x,p.y+e,p.z))-d,map(v(p.x,p.y,p.z+e))-d));}
static V bgc(V o,V d){ /* the same scene far behind, out of focus */ float z=d.z>.05f?d.z:.05f;float x=d.x/z,y=d.y/z;(void)o;V c=mul(samp(BG,135,240,.5f+x*.95f,.5f-y*.55f),BGK);return mul(c,.55f+.45f*ss(-.55f,-.12f,y));}
static V env(V d){ /* a tall soft window at the upper left, a warm low strip at the right */ V c=v(.006f,.007f,.009f);float az=atan2f(d.x,-d.z),el=d.y;float w=ss(.34f,.22f,fabsf(az+.95f))*ss(-.10f,.12f,el)*ss(.88f,.70f,el);w*=.82f+.18f*ss(.012f,.03f,fabsf(az+.95f));c=add(c,mul(v(.80f,.92f,1.0f),w*1.15f));float s=ss(.16f,.08f,fabsf(az-1.25f))*ss(-.62f,-.42f,el)*ss(.30f,.10f,el);c=add(c,mul(v(1.f,.70f,.42f),s*.55f));return add(c,mul(v(.05f,.06f,.07f),ss(.3f,1,el)));}
static float goldd(V p){ /* light that rises like warm water */ float f=-3.6f+GO*7.4f+(n3(p.x*.7f+T*.25f,p.y*.6f-T*.5f,p.z*.7f)-.5f)*1.5f;float a=ss(f+.5f,f-.5f,p.y);float c=n3(p.x*1.1f+3,p.y*.9f-T*.42f,p.z*1.1f+T*.15f);return a*(.35f+1.1f*c*c)*ss(4.0f,2.0f,p.y);}
static V BP[27];static int BN=0;static void setk(int k,float dx){sag=S_[k];wob=k?0:WB;GO=G_[k];XO=dx;YO=twigw(dx)-twigw(0)+0;IP=k?IN2:IN_;CY=-1.75f*fminf(sag,1)+.10f;RS=2.50f-.10f*fminf(sag,1);YO+=F_[k];}
static void bprep(void){BN=0;if(BL<=0)return;for(int i=0;i<=26;i++){float s=i/26.f;if(s>BL)break;float a=s*5.2f+T*.5f;BP[BN++]=v(1.05f+.34f*cosf(a)-.35f*s,-2.55f+CY+1.9f+1.75f*s,-.75f+.30f*sinf(a));}}
static inline float blued(V p){if(!BN)return 0;float best=81;for(int i=0;i<BN;i++){float x=p.x-BP[i].x,y=p.y-BP[i].y,z=p.z-BP[i].z;float d=x*x+y*y+z*z;best=fminf(best,d);}return expf(-best*170)+.16f*expf(-best*18);}
static V shade_(V o,V d,unsigned h);static V shade(V o,V d,unsigned h){if(TWO>0){float t0=-o.z/d.z,x=o.x+d.x*t0;int k=x>0;float dx=k?TWO:-TWO;setk(k,dx);o.x-=dx;o.y-=YO;}else{setk(0,0);}return shade_(o,d,h);}
static V shade_(V o,V d,unsigned h){/* rays that pass far from the drop and the twig go straight to the background */float t0=-o.z/d.z,xa=fabsf(o.x+d.x*t0),yn=o.y+d.y*t0;float near=fabsf(o.x*d.z-o.z*d.x)/sqrtf(d.x*d.x+d.z*d.z);int tw=fabsf(yn-twigy(o.x+d.x*t0))<1.15f+fabsf(d.y)*1.2f;if(!tw&&(near>RS+.35f||yn<CY-RS*1.35f||yn>5.f))return bgc(o,d);(void)xa;float t=fmaxf(-o.z-3.6f,0),m=0;int hit=0;for(int i=0;i<90;i++){V p=add(o,mul(d,t));m=map(p);if(m<.0018f){hit=1;break;}t+=m*.92f;if(t>60)break;}if(!hit)return bgc(o,d);
  V p=add(o,mul(d,t)),n=grad(p);float td=twig(p),wetk=ss(.20f,.03f,td);
  float co=cl(-dot(d,n),0,1),F=.02f+.98f*powf(1-co,5);V r=add(d,mul(n,2*co));V R=env(r);
  float bk=n3(p.x*1.6f,p.y*9,p.z*9)*.6f+n3(p.x*6,p.y*22,p.z*22)*.4f;V bn=nrm(add(n,v(0,(bk-.5f)*.7f,(n3(p.x*9,p.y*14,p.z*14)-.5f)*.7f)));V rr2=add(d,mul(bn,2*cl(-dot(d,bn),0,1)));float up=ss(-.3f,1,bn.y);V rock=add(mul(v(.050f,.034f,.022f),(.25f+.9f*up)*(.35f+1.1f*bk)),mul(env(rr2),.05f+.6f*F));if(wetk>.995f)return rock;
  /* go in */ float e=1/1.33f,k=1-e*e*(1-co*co);V a=nrm(add(mul(d,e),mul(n,e*co-sqrtf(k))));V q=sub(p,mul(n,.02f));float s=.05f,L=0;V glow=v(0,0,0);
  for(int i=0;i<48;i++){V z=add(q,mul(a,s));float dd=-map(z);if(dd<.004f){L=s;break;}s+=fmaxf(dd*.9f,.02f);L=s;if(s>12)break;}
  V ex=add(q,mul(a,L));V nn=mul(grad(ex),-1);float c2=cl(-dot(a,nn),0,1);float k2=1-1.33f*1.33f*(1-c2*c2);V out;int tir=k2<=0;if(!tir)out=nrm(add(mul(a,1.33f),mul(nn,1.33f*c2-sqrtf(k2))));else out=add(a,mul(nn,2*c2));
  V B=tir?mul(env(out),.55f):bgc(ex,out);B=mul(B,.80f);
  /* the living picture stands upright on the plane z=0 */ float ti=(0-q.z)/(a.z>1e-3f?a.z:1e-3f);if(ti>0&&ti<L+.6f){V z=add(q,mul(a,ti));float hh=RS*2.36f;float u=.5f+z.x/(hh*.5625f),w=.5f-(z.y-CY-.05f)/hh;float rr=sqrtf(z.x*z.x+(z.y-CY)*(z.y-CY))/RS;float A=INN*ss(1.06f,.80f,z.y>CY?fabsf(z.x)/(RS*1.0f):rr)*ss(1.9f,1.05f,(z.y-CY)/RS)*ss(-.05f,.05f,w)*ss(-.02f,.08f,u)*ss(1.02f,.92f,u);if(A>0)B=mixv(B,mul(samp(IP,IW,IH,u,w),1.18f),A);}
  float j=hs(h,3,1);for(int i=0;i<12;i++){float x=L*(i+j)/12;V z=add(q,mul(a,x));float g=goldd(z)*GO;glow=add(glow,mul(v(1.f,.515f,.122f),g*.0072f*L));float b=blued(z);glow=add(glow,mul(v(.10f,.30f,1.f),b*.62f*L/12*4.5f));}
  /* light swallows a little of the picture where it is thick */ float gl=cl(glow.x*1.6f,0,.75f);V Bg=v(B.x*1.18f,B.y*.90f,B.z*.52f);V I=add(mul(mixv(B,Bg,gl),1-gl*.12f),glow);
  float rim=powf(1-c2,2.2f)*.30f;I=add(I,mul(v(1.f,.86f,.70f),rim*ss(CY+.4f,CY-RS,p.y)*.65f));V c=add(mul(I,1-F),mul(R,F*1.5f+.012f));
  c=add(c,mul(env(nrm(add(r,mul(n,.25f)))),.045f));return mixv(c,rock,wetk);}
static float tm(float x){return cl((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f),0,1);}
int main(int ac,char**av){int W=atoi(av[1]),H=atoi(av[2]),S=atoi(av[3]);for(int i=0;i<256;i++)LUT[i]=powf(i/255.f,2.2f);IN_=malloc(IW*IH*3);IN2=malloc(IW*IH*3);BG=malloc(135*240*3);u8*img=malloc(W*H*3);float*A=malloc(W*H*12);float P[12];int bw=W/8,bh=H/8;float*b1=malloc(bw*bh*12),*b2=malloc(bw*bh*12);
  while(fread(P,4,12,stdin)==12){if(fread(IN_,1,IW*IH*3,stdin)!=IW*IH*3)return 1;if(fread(BG,1,135*240*3,stdin)!=135*240*3)return 1;T=P[0];TWO=P[9];if(TWO>0){float q[3];if(fread(q,4,3,stdin)!=3)return 1;S_[1]=q[0];G_[1]=q[1];F_[1]=q[2];if(fread(IN2,1,IW*IH*3,stdin)!=IW*IH*3)return 1;}S_[0]=P[3];WB=P[4];G_[0]=P[5];F_[0]=P[10];INN=P[7];BGK=P[8];BLG=P[6];setk(0,0);BL=BLG;bprep();V cam=v(0,P[2],P[1]);float fo=1/tanf(13*3.14159265f/180);
#pragma omp parallel for schedule(dynamic,6)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){V a=v(0,0,0);unsigned h0=hu(i*1973u+j*9277u+(unsigned)(T*300)*26699u);for(int s=0;s<S;s++){float r1=fr(s*.7548777f+(h0&1023)/1024.f),r2=fr(s*.5698403f+((h0>>10)&1023)/1024.f);V d=nrm(v((2*(i+r1)-W)/H,(H-2*(j+r2))/H,fo));V c=shade(cam,d,h0+s*7919u);a=add(a,v(fminf(c.x,3),fminf(c.y,3),fminf(c.z,3)));}float*q=A+(j*W+i)*3;q[0]=a.x/S;q[1]=a.y/S;q[2]=a.z/S;}
#pragma omp parallel for
    for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=0;y<8;y+=2)for(int x=0;x<8;x+=2)s+=fmaxf(A[((j*8+y)*W+i*8+x)*3+c]-.35f,0);b1[(j*bw+i)*3+c]=s/16;}
    for(int it=0;it<3;it++){int R=(3+it*4)*W/1080+1;for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int x=-R;x<=R;x++)s+=b1[(j*bw+(int)cl(i+x,0,bw-1))*3+c];b2[(j*bw+i)*3+c]=s/(2*R+1);}for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=-R;y<=R;y++)s+=b2[((int)cl(j+y,0,bh-1)*bw+i)*3+c];b1[(j*bw+i)*3+c]=s/(2*R+1);}}
#pragma omp parallel for
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){float fx=cl((i+.5f)/8-.5f,0,bw-1.01f),fy=cl((j+.5f)/8-.5f,0,bh-1.01f);int ix=fx,iy=fy;fx-=ix;fy-=iy;for(int c=0;c<3;c++){float*q=b1+(iy*bw+ix)*3+c;float bl=(q[0]*(1-fx)+q[3]*fx)*(1-fy)+(q[bw*3]*(1-fx)+q[bw*3+3]*fx)*fy;float y=powf(tm((A[(j*W+i)*3+c]+bl*.35f)*1.30f),1/2.2f)*255+(hs(i,j,(int)(T*60))-.5f)*3.f;img[(j*W+i)*3+c]=cl(y+.5f,0,255);}}
    fwrite(img,3,W*H,stdout);fflush(stdout);}return 0;}
