/* engine/head: a living head seen by X-rays. Real line integrals through a modelled skull, eye, tear gland and nerves (no outlines drawn on top).
   gcc -O3 -march=native -ffast-math -fopenmp head.c -o head -lm        head W H < frames > float32 BGR+alpha(skull shade) , see xeye.py
   frame: float32[32]: t, cam(3), aim(3), up(3), fov, bone, skin, eyek, gland, gold, blue, meet, tears, near, seed ... */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef struct{float x,y,z;}V;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline float len(V a){return sqrtf(dot(a,a));}static inline V nrm(V a){return mul(a,1/(len(a)+1e-12f));}static inline V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*h*k*(1/6.f);}static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static inline unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}static inline float hs(int a,int b,int c){return(hu(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
static float n3(V p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float x=p.x-i,y=p.y-j,z=p.z-k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);float r=0;for(int a=0;a<8;a++)r+=hs(i+(a&1),j+((a>>1)&1),k+(a>>2))*((a&1)?x:1-x)*((a&2)?y:1-y)*((a&4)?z:1-z);return r;}
static float fbm(V p){return .5f*n3(p)+.27f*n3(mul(p,2.1f))+.15f*n3(mul(p,4.3f))+.08f*n3(mul(p,8.7f));}
static float ell(V p,V c,V r){p=sub(p,c);V q=v(p.x/r.x,p.y/r.y,p.z/r.z),g=v(q.x/r.x,q.y/r.y,q.z/r.z);float k=len(q);return k*(k-1)/(len(g)+1e-9f);}
static float cap(V p,V a,V b,float r0,float r1){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-(r0+(r1-r0)*h);}
static float path(V p,const V*P,const float*R,int n,float k){float d=9;for(int i=0;i+1<n;i++)d=smin(d,cap(p,P[i],P[i+1],R[i],R[i+1]),k);return d;}
/* units: 1 = about 9.5 cm. x to her left, y up, z out of the face. Both sides are one (|x|) */
static const V EYE={.325f,.0f,.50f};static const float ER=.125f;
static V GL={.445f,.135f,.485f};
static float skull(V p){                                           /* solid bone, before hollowing */
  V q=v(fabsf(p.x),p.y,p.z);
  float o=ell(p,v(0,.42f,-.30f),v(.755f,.72f,.94f));o=smin(o,ell(p,v(0,.30f,.22f),v(.60f,.44f,.46f)),.18f);
  float in=ell(p,v(0,.415f,-.31f),v(.695f,.682f,.880f));in=smin(in,ell(p,v(0,.36f,.16f),v(.52f,.34f,.43f)),.16f);
  float cr=smax(o,-in,.03f);
  static const V BR[]={{.02f,.10f,.665f},{.16f,.175f,.690f},{.34f,.215f,.650f},{.50f,.13f,.520f},{.535f,-.02f,.450f}};static const float br[]={.045f,.052f,.050f,.050f,.046f};float d=smin(cr,path(q,BR,br,5,.05f),.07f);
  static const V ZY[]={{.535f,-.02f,.450f},{.50f,-.17f,.505f},{.36f,-.225f,.590f},{.20f,-.17f,.640f},{.125f,-.02f,.655f},{.10f,.10f,.665f}};static const float zy[]={.050f,.070f,.060f,.040f,.034f,.036f};d=smin(d,path(q,ZY,zy,6,.05f),.05f);
  static const V AR[]={{.50f,-.17f,.505f},{.635f,-.185f,.27f},{.70f,-.165f,.02f},{.69f,-.12f,-.16f}};static const float ar[]={.062f,.036f,.030f,.050f};d=smin(d,path(q,AR,ar,4,.03f),.05f);
  static const V NB[]={{.0f,.09f,.675f},{.030f,-.02f,.745f},{.036f,-.12f,.800f}};static const float nb[]={.045f,.034f,.018f};d=smin(d,path(q,NB,nb,3,.02f),.04f);
  float mx=ell(p,v(0,-.40f,.42f),v(.285f,.150f,.262f));mx=smin(mx,ell(q,v(.215f,-.24f,.50f),v(.135f,.190f,.160f)),.09f);mx=smax(mx,-ell(p,v(0,-.47f,.33f),v(.19f,.11f,.27f)),.03f);mx=smax(mx,-ell(q,v(.215f,-.215f,.44f),v(.082f,.105f,.115f)),.02f);d=smin(d,mx,.07f);
  d=smax(d,-ell(q,v(.325f,-.005f,.62f),v(.195f,.170f,.30f)),.03f);d=smax(d,-cap(q,v(.32f,0,.45f),v(.12f,.03f,-.05f),.165f,.03f),.03f);     /* the orbit, a cone that ends in the optic canal */
  float na=ell(q,v(.055f,-.255f,.72f),v(.075f,.135f,.22f));na=smin(na,ell(p,v(0,-.16f,.74f),v(.050f,.075f,.16f)),.05f);d=smax(d,-na,.02f);d=smin(d,fmaxf(fabsf(p.x)-.007f,ell(p,v(0,-.24f,.50f),v(.1f,.14f,.18f))),.01f);
  static const V PT[]={{.16f,-.10f,-.12f},{.36f,-.07f,-.24f},{.56f,-.06f,-.36f}};static const float pt[]={.050f,.075f,.085f};d=smin(d,path(q,PT,pt,3,.03f),.05f);static const V SW[]={{.04f,.10f,.02f},{.24f,.13f,.10f},{.46f,.22f,.16f}};static const float sw[]={.030f,.024f,.016f};d=smin(d,path(q,SW,sw,3,.03f),.03f);float cv=ell(p,v(0,-.13f,-.10f),v(.13f,.07f,.22f));d=smin(d,cv,.05f);d=smin(d,ell(q,v(.56f,-.20f,-.30f),v(.10f,.17f,.13f)),.05f);                                                             /* base, mastoid */
  return d;}
static float jaw(V p,float open){float c=cosf(open),s=sinf(open);V o=v(0,-.18f,-.12f);p=sub(p,o);p=add(v(p.x,c*p.y+s*p.z,-s*p.y+c*p.z),o);V q=v(fabsf(p.x),p.y,p.z);
  static const V J[]={{.600f,-.17f,-.13f},{.590f,-.42f,-.10f},{.555f,-.70f,-.02f},{.42f,-.86f,.27f},{.20f,-.935f,.50f},{.0f,-.945f,.565f}};static const float j[]={.055f,.060f,.066f,.078f,.095f,.105f};float d=path(q,J,j,6,.05f);
  static const V K[]={{.57f,-.58f,-.02f},{.40f,-.70f,.29f},{.19f,-.765f,.49f},{.0f,-.775f,.545f}};static const float k[]={.03f,.048f,.052f,.052f};d=smin(d,path(q,K,k,4,.04f),.09f);static const V C[]={{.59f,-.42f,-.08f},{.56f,-.20f,.09f}};static const float cc[]={.05f,.022f};return smin(d,path(q,C,cc,2,.02f),.05f);}
static float teeth(V p,float open){float d=9;for(int row=0;row<2;row++){V r=p;if(row){float c=cosf(open),s=sinf(open);V o=v(0,-.18f,-.12f);r=sub(r,o);r=add(v(r.x,c*r.y+s*r.z,-s*r.y+c*r.z),o);}
    float ax=fabsf(r.x),acc=.036f;static const float w[]={.074f,.058f,.064f,.060f,.060f,.084f,.082f};float a=0;for(int i=0;i<7;i++){float m=a+w[i]*.5f;a+=w[i];float th=m/.285f;float X=.285f*sinf(th*.92f)*(row?.94f:1.f),Z=.355f+.285f*cosf(th*.92f)*(row?.96f:1.f)-(i>4?(i-4)*.045f:0);float hh=(i==2?.078f:i<2?.072f:.058f);float yc=row?-.640f:-.530f;
      V q=sub(v(ax,r.y,r.z),v(X,yc,Z));float c=cosf(th*.92f),s=sinf(th*.92f);q=v(q.x*c-q.z*s,q.y,q.x*s+q.z*c);float cwn=ell(q,v(0,0,0),v(w[i]*.50f,hh,(i>4?.050f:.034f)));float rt=cap(q,v(0,row?-.03f:.03f,0),v(0,row?-.20f:.20f,-.02f),.020f,.007f);d=fminf(d,smin(cwn,rt,.02f));}(void)acc;}return d;}
/* ---- grids: bone + soft, coarse for the head, fine round her left eye */
#define GN 288
#define FN 320
static float *GB,*GS,*FB,*FM,*FG,*FD;static V G0={-1.05f,-1.35f,-1.35f},F0;static float GH=2.62f/GN,FH=.62f/FN;static float OPEN=.10f;
static V AC[420];static float AR_[420];static int NA=0;static V DU[9][4];
static V lac(float a,float b){return v(EYE.x+(ER+.045f)*cosf(b)*cosf(a),EYE.y+(ER+.045f)*sinf(a),EYE.z+(ER+.045f)*sinf(b)*cosf(a));}
static void build(void){char*ca=getenv("HEADCACHE");F0=v(EYE.x-.31f+.03f,EYE.y-.31f+.03f,EYE.z-.38f);GB=malloc(4L*GN*GN*GN);GS=malloc(4L*GN*GN*GN);FB=malloc(4L*FN*FN*FN);FM=malloc(4L*FN*FN*FN);FG=malloc(4L*FN*FN*FN);FD=malloc(4L*FN*FN*FN);
  unsigned s=7;for(int i=0;i<4000&&NA<330;i++){float a=.62f+.62f*(hs(i,1,3)-.5f)*1.5f,b=.45f+.62f*(hs(i,2,5)-.5f)*2.f,r=(hs(i,3,7)-.5f)*.050f;float ea=(a-.62f)/.44f,eb=(b-.45f)/.60f;if(ea*ea+eb*eb+(r/.027f)*(r/.027f)>1)continue;V c=lac(a,b);c=add(c,mul(nrm(sub(c,EYE)),r+.012f));float R=.0085f+.0045f*hs(i,9,2);int ok=1;for(int j=0;j<NA;j++)if(len(sub(c,AC[j]))<(R+AR_[j])*.80f){ok=0;break;}if(ok){AC[NA]=c;AR_[NA++]=R;}}(void)s;
  fprintf(stderr,"acini %d\n",NA);FILE*fc_=ca?fopen(ca,"rb"):0;
  for(int d=0;d<9;d++){float b=-.05f+1.0f*d/8.f;DU[d][0]=lac(.62f,.45f+(b-.45f)*.55f);DU[d][1]=lac(.44f,b);DU[d][2]=lac(.30f,b*1.02f);DU[d][3]=v(EYE.x+(ER+.012f)*cosf(b)*cosf(.24f),EYE.y+(ER+.012f)*sinf(.24f),EYE.z+(ER+.012f)*sinf(b)*cosf(.24f));}
  long g3=(long)GN*GN*GN,f3=(long)FN*FN*FN;if(fc_){size_t z=0;z+=fread(GB,4,g3,fc_);z+=fread(GS,4,g3,fc_);z+=fread(FB,4,f3,fc_);z+=fread(FM,4,f3,fc_);z+=fread(FG,4,f3,fc_);z+=fread(FD,4,f3,fc_);fclose(fc_);if(z==(size_t)(2*g3+4*f3))return;}
  #pragma omp parallel for schedule(dynamic,2)
  for(int k=0;k<GN;k++)for(int j=0;j<GN;j++)for(int i=0;i<GN;i++){V p=add(G0,mul(v(i+.5f,j+.5f,k+.5f),GH));long n=((long)k*GN+j)*GN+i;float d=skull(p),e=jaw(p,OPEN),t=teeth(p,OPEN);float w=GH*.9f;float b=fminf(d,e);float tr=.55f+.75f*fbm(mul(p,17));float core=ss(-.05f,-.012f,b);  /* compact outside, spongy inside */
      float fc=ss(-.02f,.30f,p.z)*ss(.34f,.12f,p.y);float den=ss(w,-w,b)*(.30f*tr+.80f*core)*(.62f+.95f*fc+.25f*ss(.05f,-.3f,p.y));den=fmaxf(den,ss(w,-w,t)*2.2f);
      for(int c=0;c<5;c++){V o=v(0,-.42f-c*.215f,-.42f-.035f*c);float bd=ell(p,o,v(.155f,.082f,.135f));float pr=ell(v(fabsf(p.x),p.y,p.z),v(.17f,o.y,o.z-.10f),v(.10f,.050f,.075f));float sp=ell(p,v(0,o.y-.03f,o.z-.27f),v(.035f,.05f,.13f));bd=smin(smin(bd,pr,.04f),sp,.05f);den=fmaxf(den,ss(w,-w,bd)*.55f*tr);}
      GB[n]=den;
      V q=v(fabsf(p.x),p.y,p.z);   /* the brain: two hemispheres, folded, and the cerebellum */
      V wq=add(p,mul(v(n3(mul(p,5.f))-.5f,n3(mul(add(p,v(9,0,0)),5.f))-.5f,n3(mul(add(p,v(0,9,0)),5.f))-.5f),.16f));float g1=sinf(wq.x*31+3.f*sinf(wq.y*11)+2.f*sinf(wq.z*9)),g2=sinf(wq.y*27+3.f*sinf(wq.z*10)+2*sinf(wq.x*12)),g3_=sinf(wq.z*29+3*sinf(wq.x*9)+2*sinf(wq.y*10));float gy=fabsf(g1+g2+g3_)*.42f;gy=1-ss(0,.55f,gy);
      float hm=ell(q,v(.315f,.46f,-.30f),v(.310f,.545f,.800f));hm=smin(hm,ell(q,v(.40f,.18f,-.05f),v(.19f,.20f,.42f)),.08f);hm=smax(hm,-(q.x-.022f),.02f);hm=smax(hm,ell(p,v(0,.42f,-.31f),v(.665f,.640f,.840f)),.03f);hm+=gy*.030f;float cb=ell(q,v(.22f,-.02f,-.86f),v(.24f,.16f,.22f))+.010f*sinf(p.y*130+6*q.x);cb=smax(cb,ell(p,v(0,.42f,-.31f),v(.665f,.660f,.840f)),.03f);float bd_=fminf(hm,cb);
      GS[n]=ss(GH*1.2f,-GH*1.2f,fabsf(bd_+.014f)-.014f)*(.55f+.6f*(1-gy))+.10f*ss(0,-.03f,bd_);}
  #pragma omp parallel for schedule(dynamic,2)
  for(int k=0;k<FN;k++)for(int j=0;j<FN;j++)for(int i=0;i<FN;i++){V p=add(F0,mul(v(i+.5f,j+.5f,k+.5f),FH));long n=((long)k*FN+j)*FN+i;float w=FH*1.1f;
      float b=skull(p);float tr=.55f+.75f*fbm(mul(p,17))+.55f*(n3(mul(p,60))-.5f);float fc=ss(-.02f,.30f,p.z)*ss(.34f,.12f,p.y);FB[n]=ss(w*2.4f,-w*2.4f,b)*(.30f*tr+.80f*ss(-.05f,-.012f,b))*(.62f+.95f*fc+.25f*ss(.05f,-.3f,p.y));
      /* the eye: three coats, cornea, lens, iris, optic nerve, muscles */
      V q=sub(p,EYE);float r=len(q);float co=len(sub(p,add(EYE,v(-.004f,0,.052f))))-.090f;float g=smin(r-ER,co,.02f);float sh=fabsf(g+.004f)-.0045f;float m=ss(w,-w,sh)*.85f;float cor=ss(w,-w,g)*.06f;float le=ell(p,add(EYE,v(0,0,.072f)),v(.052f,.052f,.026f));m+=ss(w*1.5f,-w*1.5f,le)*(.55f+.25f*sinf(le*900))*1.0f+cor;
      float ir=hypotf(q.x,q.y);float iz=fabsf(q.z-.098f+.10f*ir*ir)-.0035f;if(ir<.066f&&ir>.026f){float an=atan2f(q.y,q.x);m+=ss(w,-w,iz)*(.9f+.8f*sinf(an*64+3*sinf(an*9)))*ss(.024f,.030f,ir)*ss(.068f,.062f,ir);}
      float re=fabsf(r-ER+.013f)-.0022f;if(q.z<.045f){float a1=atan2f(q.y,q.x),a2=q.z/ER;float ve=n3(v(a1*5+2*n3(v(a1*3,a2*5,1)),a2*9,3));m+=ss(w,-w,re)*ss(.055f,.012f,fabsf(ve-.5f))*1.5f;}
      static const V ON[]={{.300f,-.004f,.385f},{.265f,.004f,.28f},{.20f,.018f,.13f},{.12f,.03f,-.02f}};static const float on[]={.026f,.024f,.024f,.026f};float o=path(p,ON,on,4,.01f);float fb=.6f+.6f*n3(v(p.x*120,p.y*120,p.z*9));m+=ss(w,-w,o)*fb*.75f;
      for(int a=0;a<4;a++){float A=a*1.5708f+.06f;V e0=add(EYE,v(cosf(A)*(ER-.002f),sinf(A)*(ER-.002f),.030f)),e1=add(EYE,v(cosf(A)*(ER+.012f)-.012f,sinf(A)*(ER+.012f),-.06f)),e2=add(v(.215f,.015f,.15f),v(cosf(A)*.030f,sinf(A)*.030f,0));float u=cl((e0.z-p.z)/(e0.z-e2.z),0,1);V c=u<.3f?add(e0,mul(sub(e1,e0),u/.3f)):add(e1,mul(sub(e2,e1),(u-.3f)/.7f));V t=v(-sinf(A),cosf(A),0),nn=v(cosf(A),sinf(A),0);V dd=sub(p,c);float wd=.030f*(1-.55f*u)+.004f,th=.006f+.012f*sinf(3.1416f*u);float x=dot(dd,t)/wd,y=dot(dd,nn)/th;float e=(sqrtf(x*x+y*y)-1)*th;if(p.z<e0.z&&p.z>e2.z-.02f)m+=ss(w,-w,e)*(.35f+.55f*n3(v(dot(dd,t)*260,dot(dd,nn)*260,p.z*12)))*.8f;}
      FM[n]=m;
      float gd=9,gi=9;for(int a=0;a<NA;a++){V dd=sub(p,AC[a]);float l=len(dd);if(l<.05f){float e=l-AR_[a];gd=fminf(gd,e);gi=fminf(gi,l);}}
      float body=gd<9?ss(w,-w,fabsf(gd+.0016f)-.0016f)*1.25f+ss(w,-w,gd)*.35f:0;for(int d=0;d<9;d++)for(int z=0;z<3;z++){float e=cap(p,DU[d][z],DU[d][z+1],.0032f-.0004f*z,.0032f-.0004f*z);if(e<.01f)body=fmaxf(body,ss(w,-w,e)*1.1f);}
      FG[n]=body;FD[n]=gd<9?expf(-fmaxf(gd,0)*fmaxf(gd,0)/(.012f*.012f)):0;}
  if(ca){FILE*o=fopen(ca,"wb");fwrite(GB,4,g3,o);fwrite(GS,4,g3,o);fwrite(FB,4,f3,o);fwrite(FM,4,f3,o);fwrite(FG,4,f3,o);fwrite(FD,4,f3,o);fclose(o);}}
static inline float tri(const float*G,int N,V o,float h,V p){float x=(p.x-o.x)/h-.5f,y=(p.y-o.y)/h-.5f,z=(p.z-o.z)/h-.5f;if(x<0||y<0||z<0||x>=N-1||y>=N-1||z>=N-1)return 0;int i=x,j=y,k=z;x-=i;y-=j;z-=k;const float*q=G+((long)k*N+j)*N+i;long a=N,b=(long)N*N;return((q[0]*(1-x)+q[1]*x)*(1-y)+(q[a]*(1-x)+q[a+1]*x)*y)*(1-z)+((q[b]*(1-x)+q[b+1]*x)*(1-y)+(q[b+a]*(1-x)+q[b+a+1]*x)*y)*z;}
#define NP 64
static V W1[2][NP],W2[2][NP];
static V bz(V a,V b,V c,V d,float u){float w=1-u;return add(add(mul(a,w*w*w),mul(b,3*w*w*u)),add(mul(c,3*w*u*u),mul(d,u*u*u)));}
static void wires(void){for(int s=0;s<2;s++){float S=s?-1:1;V g=v(GL.x*S,GL.y,GL.z);for(int i=0;i<NP;i++){float u=i/(NP-1.f);W1[s][i]=bz(v(.10f*S,.50f,-.16f),v(.12f*S,.95f,.22f),v(.50f*S,.70f,.52f),g,u);W2[s][i]=bz(v(.10f*S,.44f,-.22f),v(.34f*S,.30f,-.62f),v(.80f*S,.46f,-.02f),g,u);for(int a=0;a<2;a++){V*q=a?&W2[s][i]:&W1[s][i];float e=u*(1-u)*4;q->x+=.012f*sinf(u*21+a*2)*e;q->y+=.010f*sinf(u*17+1+a)*e;q->z+=.012f*sinf(u*19+a*4)*e;}}}}
/* light of a thin glowing fibre along a ray: closest approach to each segment */
static float SX[4][NP],SY[4][NP],SR[4][NP];
static void fibre(int L,int X,int Y,V o,V d,const V*P,float upto,float t,float ph,float*core,float*halo,float*pulse){float mx=upto*(NP-1);float bc=0,bh=0,bp=0;for(int i=0;i<NP-1&&i<mx;i++){if(fabsf(X-SX[L][i])>SR[L][i]||fabsf(Y-SY[L][i])>SR[L][i])continue;V a=P[i],b=P[i+1],m=mul(add(a,b),.5f);float s=dot(sub(m,o),d);if(s<.01f)continue;V ab=sub(b,a),ao=sub(a,o);float A=dot(ab,ab),B=dot(ab,d),C=dot(ab,ao),D=dot(d,ao);float u=cl((B*D-C)/(A-B*B+1e-9f),0,1);V q=add(a,mul(ab,u));float s2=dot(sub(q,o),d);float r=len(sub(q,add(o,mul(d,s2))));float e=expf(-r*r/(.0042f*.0042f)),h=1/(1+r*r/(.020f*.020f));h*=h;float U=(i+u)/(NP-1);float f=fmodf(U*3.f-t*1.1f+ph+40,1);float pu=expf(-f*f*60)+expf(-(1-f)*(1-f)*260);if(e>bc)bc=e;if(h*1.f>bh)bh=h;if((e+h*.8f)*pu>bp)bp=(e+h*.8f)*pu;}*core=bc;*halo=bh;*pulse=bp;}
int main(int c,char**a){int W=atoi(a[1]),H=atoi(a[2]);float f[32];build();wires();float*O=malloc(16L*W*H);
  while(fread(f,4,32,stdin)==32){float t=f[0];V cam=v(f[1],f[2],f[3]),fw=nrm(sub(v(f[4],f[5],f[6]),cam)),ri=nrm(cross(fw,v(f[7],f[8],f[9]))),up=cross(ri,fw);float fv=tanf(f[10]*.5f);float kb=f[11],ks=f[12],ke=f[13],kg=f[14],go=f[15],bl=f[16],me=f[17],te=f[18];
  for(int L=0;L<4;L++)for(int i=0;i<NP-1;i++){V a=L<2?W1[L][i]:W2[L-2][i],b=L<2?W1[L][i+1]:W2[L-2][i+1];V m=sub(mul(add(a,b),.5f),cam);float z=dot(m,fw);if(z<.03f){SR[L][i]=-1;continue;}float k=H*.5f/fv/z;SX[L][i]=W*.5f+dot(m,ri)*k-f[19]*H*.5f;SY[L][i]=H*.5f-dot(m,up)*k-f[20]*H*.5f;SR[L][i]=(len(sub(b,a))*.5f+.075f)*k;}
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float u=((x+.5f-W*.5f)/(H*.5f)+f[19])*fv,w=-((y+.5f-H*.5f)/(H*.5f)+f[20])*fv;V d=nrm(add(fw,add(mul(ri,u),mul(up,w))));
    float t0=0,t1=9;{float lo[3]={G0.x,G0.y,G0.z},o3[3]={cam.x,cam.y,cam.z},d3[3]={d.x,d.y,d.z};for(int i=0;i<3;i++){float A=(lo[i]-o3[i])/(d3[i]+1e-9f),B=(lo[i]+GN*GH-o3[i])/(d3[i]+1e-9f);t0=fmaxf(t0,fminf(A,B));t1=fminf(t1,fmaxf(A,B));}}
    float ib=0,is=0,es=0,ps=0,im=0,ig=0,il=0,eb=0,eg=0,em=0,pb=0,pg=0,pm=0,mb=0;float jit=hs(x,y,3);
    for(float s=t0+jit*.008f;s<t1;){V p=add(cam,mul(d,s));V q=v(fabsf(p.x),p.y,p.z);V r=sub(q,F0);float L=FN*FH;int in=r.x>.004f&&r.y>.004f&&r.z>.004f&&r.x<L-.004f&&r.y<L-.004f&&r.z<L-.004f;float st=in?.0042f:.0085f;st=fmaxf(st*fminf(1,.25f+s*.9f),.0011f);float fade=ss(.03f,.14f,s);
      float b=in?tri(FB,FN,F0,FH,q):tri(GB,GN,G0,GH,p);float hz=1.15f-.42f*ss(.6f,-.7f,p.z)*0-.0f;ib+=b*st*fade*hz*(.55f+.75f*ss(-.6f,.5f,p.z));float df=fabsf(b-pb);eb+=df*fade*(.35f+1.0f*ss(-.4f,.5f,p.z));pb=b;{float g=tri(GS,GN,G0,GH,p);is+=g*st;es+=fabsf(g-ps);ps=g;}
      if(in){float m=tri(FM,FN,F0,FH,q),g=tri(FG,FN,F0,FH,q);im+=m*st*fade;em+=fabsf(m-pm)*fade;pm=m;ig+=g*st*fade;eg+=fabsf(g-pg)*fade;pg=g;il+=tri(FD,FN,F0,FH,q)*st;}else{pm=pg=0;}
      s+=st;}
    float B=1-expf(-ib*2.5f);float E=1-expf(-eb*.20f);float S=is;float edge=0;(void)edge;
    float M=1-expf(-im*13.f),EM=1-expf(-em*.10f),G=1-expf(-ig*16.f),EG=1-expf(-eg*.10f),LG=1-expf(-il*7.f);
    float R3[3]={0,0,0};float mint[3]={.80f,.95f,.62f},ice[3]={1.f,.97f,.86f},gold[3]={.22f,.62f,1.f},blue[3]={1.f,.52f,.20f},wh[3]={.80f,.94f,1.f};
    float br=1.f+.10f*sinf(t*3.4f);
    for(int i=0;i<3;i++){float vv=kb*(mint[i]*(.04f*B+.50f*B*B+.70f*B*B*B*B)+ice[i]*(.40f*E*E*E))+ks*(mint[i]*.10f*(1-expf(-S*2.2f))+ice[i]*.15f*powf(1-expf(-es*.085f),2.2f));vv+=ke*(ice[i]*(.32f*M+.40f*M*M)+mint[i]*.42f*EM*EM);vv+=kg*(wh[i]*(.16f*G+.22f*G*G)+gold[i]*.34f*EG*EG)+kg*me*br*(gold[i]*(.30f*LG+.50f*G*G)+wh[i]*(.10f*LG*LG+.62f*EG*EG*EG));R3[i]=vv;}
    for(int s=0;s<2;s++){float C,Hh,P;if(go>0){fibre(s,x,y,cam,d,W1[s],go,t,0,&C,&Hh,&P);for(int i=0;i<3;i++)R3[i]+=gold[i]*(1.0f*C+.16f*Hh+1.2f*P)+wh[i]*(.55f*C+.9f*P*P);}if(bl>0){fibre(2+s,x,y,cam,d,W2[s],bl,t,.4f,&C,&Hh,&P);for(int i=0;i<3;i++)R3[i]+=blue[i]*(1.1f*C+.20f*Hh+1.2f*P)+wh[i]*(.40f*C+.7f*P*P);}}
    if(te>0)for(int s=0;s<2;s++)for(int k=0;k<9;k++)for(int m=0;m<2;m++){float ph=fmodf(t*.42f+hs(k,m,5)+m*.5f,1);float S1=s?-1:1;V q;float R;float grow=ss(0,.42f,ph);V e=DU[k][3];float b0=atan2f(e.z-EYE.z,e.x-EYE.x);if(ph<.42f){q=e;R=.0115f*grow;}else{float z=(ph-.42f)/.58f;float an=.24f-1.05f*z*z;q=v(EYE.x+(ER+.010f)*cosf(b0+.25f*z)*cosf(an),EYE.y+(ER+.010f)*sinf(an),EYE.z+(ER+.010f)*sinf(b0+.25f*z)*cosf(an));R=.0115f*(1-.35f*z);}q.x*=S1;
        V oc=sub(cam,q);float bb=dot(oc,d),cc=dot(oc,oc)-R*R,h=bb*bb-cc;if(-bb<.02f)continue;float dist=sqrtf(fmaxf(dot(oc,oc)-bb*bb,0));if(h>0){float nr=fminf(sqrtf(h)/R,1);float fr=powf(1-nr,1.6f);V n=nrm(sub(add(cam,mul(d,-bb-sqrtf(h))),q));float sp=powf(fmaxf(dot(n,nrm(v(-.45f,.62f,.65f))),0),60);float ca=powf(fmaxf(dot(n,nrm(v(.35f,-.75f,.3f))),0),3)*.35f;float al=te*ss(0,.1f,ph)*ss(1,.86f,ph);for(int i=0;i<3;i++)R3[i]=R3[i]*(1-.35f*al)+al*(ice[i]*(.62f*fr+ca)+1.5f*sp+.10f*wh[i]);}float gl=expf(-dist*dist/(R*R*5))*.10f*te;for(int i=0;i<3;i++)R3[i]+=wh[i]*gl;}
    float*o=O+4L*((long)y*W+x);o[0]=R3[0];o[1]=R3[1];o[2]=R3[2];o[3]=1-expf(-S*1.2f);}
  fwrite(O,16,(long)W*H,stdout);fflush(stdout);}
  return 0;}
