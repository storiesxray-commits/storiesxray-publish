/* xr074 "One Toast": two wine glasses joined by a tube, on a table in front of a living plate. Own ray tracer, no GPU.
   gcc -O3 -march=native -ffast-math -fopenmp glasses.c -o glasses -lm
   glasses W H SPP wood.rgb(1024x1024) tex.bin < frames > rgb24
   tex.bin: int n, then n*(int w,int h, w*h*4 u8 RGBA).  Frame: 40 floats header, glasses 12f, cards 14f, coins 8f, rings 6f, then plate PW*PH*3 u8. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef unsigned char u8;typedef struct{float x,y,z;}V;
#define I static inline
I V v(float x,float y,float z){V a={x,y,z};return a;}I V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}I V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
I V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}I V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}I float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
I V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}I V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}I V mixv(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
I float cl(float x,float a,float b){return x<a?a:x>b?b:x;}I float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}I float fr(float x){return x-floorf(x);}
I unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}I float hs(int a,int b,int c){return(hu(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
#define PW 832
#define PH 1080
#define HT 2.0f
#define YS .90f
typedef struct{float x,y,z,s,lev,tx,tz,glow,rose,edge,bub,a;}G;typedef struct{V c,u,w;float tex,mode,op,pad,r0;}C;typedef struct{V c,a;float r,h;}K;typedef struct{V c;float R,r,l;}R;
static G g[8];static C cd[24];static K ko[96];static R rg[12];static int nG,nC,nK,nR;static float Hd[40],T;static u8*PL,*WD;static float LUT[256];static int nT;static int tw[64],th[64];static u8*tx[64];
static float RT[1025],RD[1025];static float TX0,TX1,TY0,TY1,tubeOn,tubeFlow,tubeRev,strm,SR;static float TG[160][120];static float TS[160][120];static float tbx0,tbx1,tby0,tby1;
static float prof(float y){ /* outer radius of the glass by height */
  static const float P[][2]={{0,.37f},{.018f,.368f},{.034f,.30f},{.055f,.16f},{.085f,.07f},{.13f,.043f},{.3f,.034f},{.6f,.034f},{.80f,.046f},{.86f,.075f},{.90f,.135f},{.95f,.225f},{1.03f,.325f},{1.13f,.400f},{1.25f,.440f},{1.36f,.450f},{1.5f,.438f},{1.7f,.398f},{1.9f,.345f},{2.0f,.318f},{2.1f,.29f}};
  int n=sizeof P/8;if(y<=0)return P[0][1];for(int i=0;i<n-1;i++)if(y<P[i+1][0]){float h=P[i+1][0]-P[i][0],t=(y-P[i][0])/h;float m0=i?(P[i+1][1]-P[i-1][1])/(P[i+1][0]-P[i-1][0]):0,m1=i<n-2?(P[i+2][1]-P[i][1])/(P[i+2][0]-P[i][0]):0;
    float t2=t*t,t3=t2*t;return P[i][1]*(2*t3-3*t2+1)+m0*h*(t3-2*t2+t)+P[i+1][1]*(-2*t3+3*t2)+m1*h*(t3-t2);}return .29f;}
I float Rr(float y){float q=cl(y/HT,0,1)*1023.99f;int i=q;q-=i;return RT[i]*(1-q)+RT[i+1]*q;}I float Rd(float y){int i=cl(y/HT,0,1)*1023;return RD[i];}
I V pix(u8*p){return v(LUT[p[0]],LUT[p[1]],LUT[p[2]]);}
static V bil(u8*I_,int w,int h,int ch,float x,float y){x=cl(x,0,w-1.01f);y=cl(y,0,h-1.01f);int i=x,j=y;x-=i;y-=j;u8*p=I_+(j*w+i)*ch,*q=p+w*ch;return mixv(mixv(pix(p),pix(p+ch),x),mixv(pix(q),pix(q+ch),x),y);}
/* the living plate stands on a plane behind the table */
static float BZ=-4.2f,BW=5.2f,BY=-.32f,BX=0,BB=1;static V bgat(V o,V d){float t=(BZ-o.z)/(d.z<-1e-3f?d.z:-1e-3f);if(d.z>-.05f)return v(.30f,.29f,.28f);float x=o.x+d.x*t,y=o.y+d.y*t;float u=.5f+(x-BX)/BW,w=1-(y-BY)/(BW*PH/PW);return mul(bil(PL,PW,PH,3,u*PW,w*PH),BB);}
static V env(V d){V c=mixv(v(.34f,.33f,.32f),v(.20f,.21f,.23f),ss(.1f,.9f,d.y));if(d.y<0)c=mixv(c,v(.20f,.13f,.075f),ss(0,-.25f,d.y));
  float az=atan2f(d.x,d.z);/* camera side is +z */ float w=ss(.36f,.30f,fabsf(az+.95f))*ss(.06f,.14f,d.y)*ss(.86f,.78f,d.y);float bar=ss(.012f,.03f,fabsf(az+.95f))*ss(.010f,.026f,fabsf(d.y-.46f));c=add(c,mul(v(2.9f,3.5f,4.4f),w*bar));
  float w2=ss(.20f,.14f,fabsf(az-1.9f))*ss(-.02f,.08f,d.y)*ss(.75f,.6f,d.y);c=add(c,mul(v(2.6f,1.9f,1.2f),w2));float w3=ss(.13f,.05f,hypotf(az-.35f,d.y-.72f));return add(c,mul(v(3.2f,2.6f,1.9f),w3));}
static const float Lx=-.52f,Ly=.80f,Lz=.30f;
I float fres(float co,float n){float f0=(n-1)/(n+1);f0*=f0;co=cl(co,0,1);float m=1-co;float m2=m*m;return f0+(1-f0)*m2*m2*m;}
I int refr(V d,V n,float e,V*o){float co=-dot(d,n);float k=1-e*e*(1-co*co);if(k<0)return 0;*o=nrm(add(mul(d,e),mul(n,e*co-sqrtf(k))));return 1;}I V refl(V d,V n){return sub(d,mul(n,2*dot(d,n)));}
/* ---- opaque things ---- */
typedef struct{float t;int k,i;V n;float u,w;}Hit;
static float ringd(R*r,V p){float x=p.x-r->c.x,y=p.y-r->c.y,z=p.z-r->c.z;float q=sqrtf(x*x+y*y)-r->R;float a=fabsf(q)-r->r*.62f,b=fabsf(z)-r->r*1.5f;float A=fmaxf(a,0),B=fmaxf(b,0);return sqrtf(A*A+B*B)+fminf(fmaxf(a,b),0)-r->r*.38f;}
static float tubed(V p,float*s){float X=(p.x-tbx0)/(tbx1-tbx0)*159,Y=(p.y-tby0)/(tby1-tby0)*119;X=cl(X,0,158.99f);Y=cl(Y,0,118.99f);int i=X,j=Y;X-=i;Y-=j;float d=(TG[i][j]*(1-X)+TG[i+1][j]*X)*(1-Y)+(TG[i][j+1]*(1-X)+TG[i+1][j+1]*X)*Y;if(s)*s=strm>0?(TS[i][j]*(1-X)+TS[i+1][j]*X)*(1-Y)+(TS[i][j+1]*(1-X)+TS[i+1][j+1]*X)*Y:TS[i][j];return sqrtf(d*d+p.z*p.z);}
static int box(V o,V d,V a,V b,float*t0,float*t1){float n=0,f=1e9f;float*O=(float*)&o,*D=(float*)&d,*A=(float*)&a,*B=(float*)&b;for(int i=0;i<3;i++){float iv=1/(fabsf(D[i])<1e-7f?1e-7f:D[i]);float x=(A[i]-O[i])*iv,y=(B[i]-O[i])*iv;if(x>y){float q=x;x=y;y=q;}n=fmaxf(n,x);f=fminf(f,y);}*t0=n;*t1=f;return f>n;}
static Hit opq(V o,V d,int sh){Hit h={1e9f,0,0,{0,1,0},0,0};if(!sh&&d.y<-1e-4f){float t=-o.y/d.y;if(t>1e-4f){V p=add(o,mul(d,t));if(p.z>BZ+.05f){h.t=t;h.k=1;}}}
  for(int i=0;i<nC;i++){C*c=cd+i;if(c->mode>.5f)continue;V n=nrm(crs(c->u,c->w));float dn=dot(d,n);if(fabsf(dn)<1e-5f)continue;float t=dot(sub(c->c,o),n)/dn;if(t<1e-3f||t>h.t)continue;V p=sub(add(o,mul(d,t)),c->c);float a=dot(p,c->u)/dot(c->u,c->u),b=dot(p,c->w)/dot(c->w,c->w);if(fabsf(a)<1&&fabsf(b)<1){int k_=c->tex,xx=(.5f+.5f*(dn<0?a:-a))*tw[k_],yy=(.5f-.5f*b)*th[k_];if(tx[k_][((yy<th[k_]?yy:th[k_]-1)*tw[k_]+(xx<tw[k_]?xx:tw[k_]-1))*4+3]<128)continue;h.t=t;h.k=2;h.i=i;h.n=dn<0?n:mul(n,-1);h.u=dn<0?a:-a;h.w=b;if(dn>0)h.k=5;}}
  for(int i=0;i<nK;i++){K*c=ko+i;V q=sub(o,c->c);float R2=c->r*c->r+c->h*c->h;float b=dot(q,d),cc=dot(q,q)-R2;if(b*b-cc<0)continue;float da=dot(d,c->a),qa=dot(q,c->a);/* caps */
    float s=da>0?-1:1;if(fabsf(da)>1e-5f){float t=(s*c->h-qa)/da;if(t>1e-3f&&t<h.t){V p=add(q,mul(d,t));V r=sub(p,mul(c->a,dot(p,c->a)));float rr=dot(r,r);if(rr<c->r*c->r){h.t=t;h.k=3;h.i=i;h.n=mul(c->a,s);h.u=sqrtf(rr)/c->r;h.w=0;}}}
    V dp=sub(d,mul(c->a,da)),qp=sub(q,mul(c->a,qa));float A=dot(dp,dp),B=dot(dp,qp),CC=dot(qp,qp)-c->r*c->r,D=B*B-A*CC;if(D>0&&A>1e-8f){float t=(-B-sqrtf(D))/A;if(t>1e-3f&&t<h.t&&fabsf(qa+da*t)<c->h){h.t=t;h.k=3;h.i=i;h.n=mul(add(qp,mul(dp,t)),1/c->r);h.u=1.5f;V e=fabsf(c->a.y)>.9f?v(1,0,0):v(0,1,0);V e1=nrm(crs(c->a,e)),e2=crs(c->a,e1);h.w=atan2f(dot(h.n,e1),dot(h.n,e2));}}}
  for(int i=0;i<nR;i++){R*r=rg+i;float M=r->R+r->r*1.2f,Z=r->r*2.1f,a,b;if(!box(o,d,sub(r->c,v(M,M,Z)),add(r->c,v(M,M,Z)),&a,&b))continue;float t=fmaxf(a,1e-3f);for(int k=0;k<70&&t<b&&t<h.t;k++){V p=add(o,mul(d,t));float s=ringd(r,p);if(s<.0015f){const float e=.003f;h.t=t;h.k=4;h.i=i;h.n=nrm(v(ringd(r,v(p.x+e,p.y,p.z))-s,ringd(r,v(p.x,p.y+e,p.z))-s,ringd(r,v(p.x,p.y,p.z+e))-s));break;}t+=s*.95f+.0008f;}}
  return h;}
I float jit(unsigned h,int k){return (hu(h+k*7919u)&0xffff)/65536.f;}

/* light on a point: how much of the window reaches it past coins, cards and glasses; gold light that a full glass throws on the table */
static float lit(V p,unsigned h,V*ca){V L=nrm(v(Lx+(jit(h,1)-.5f)*.34f,Ly+(jit(h,2)-.5f)*.22f,Lz+(jit(h,3)-.5f)*.34f));float s=1;Hit q=opq(add(p,mul(L,.004f)),L,1);if(q.k&&q.t<6)s=.30f;
  V L0=nrm(v(Lx,Ly,Lz));for(int i=0;i<nG;i++){G*a=g+i;if(a->a<.02f)continue;for(int k=0;k<2;k++){float hy=(k?.16f:1.38f)*a->s;V c=v(a->x,a->y+hy,a->z);V w=sub(c,p);float t=dot(w,L0);if(t<0)continue;V e=sub(w,mul(L0,t));float r=sqrtf(dot(e,e))/a->s;if(!k){s*=1-.36f*a->a*ss(.50f,.34f,r);float b=ss(0,.35f,a->lev);if(ca){float c1=expf(-r*r/.020f)*1.5f+expf(-r*r/.09f)*.45f;*ca=add(*ca,mul(mixv(v(1.25f,.86f,.30f),v(1.2f,.45f,.40f),a->rose),c1*b*a->a*(.75f+a->glow*.9f)));}}else s*=1-.30f*a->a*ss(.42f,.05f,r);}}
  if(tubeOn>0&&p.y<.05f){float y=.42f,k=y/L0.y;float x=p.x+L0.x*k,z=p.z+L0.z*k;if(x>tbx0&&x<tbx1)s*=1-.22f*tubeOn*ss(.16f,.02f,fabsf(z));}return s;}
static V tablec(V p,V d,unsigned h){V w=bil(WD,1024,1024,3,fr(p.x*.21f+.37f)*1022,fr(p.z*.21f+.61f)*1022);w=v(w.x*1.02f,w.y*.90f,w.z*.80f);V ca=v(0,0,0);float s=lit(p,h,&ca);float ao=1;for(int i=0;i<nG;i++){G*a=g+i;float x=(p.x-a->x)/a->s,z=(p.z-a->z)/a->s;float r=sqrtf(x*x+z*z);ao*=1-.42f*a->a*ss(.52f,.33f,r);}
  float far=ss(-1.0f,-4.0f,p.z);float li=(.30f+.95f*s*(.75f+.35f*ss(3.5f,-3,p.x)))*(1-.58f*ss(1.2f,5.2f,p.z));V c=mul(w,li*ao*(1-.45f*far));c=add(c,mul(had(ca,w),1.5f));V r=v(d.x,-d.y,d.z);float F=.035f+.45f*powf(1-cl(r.y,0,1),5);V b=bgat(p,r);c=add(mul(c,1-F),mul(b,F*.9f));return c;}
static V coinc(Hit*h,V p,V d,unsigned hh){K*c=ko+h->i;V n=h->n;float gr=0;if(h->u<1.2f){float r=h->u;V q=nrm(add(sub(p,c->c),v(1e-4f,0,0)));V rad=nrm(sub(q,mul(c->a,dot(q,c->a))));float e=ss(.80f,.84f,r)*ss(.92f,.88f,r)-ss(.90f,.94f,r)*ss(1.f,.97f,r);n=nrm(add(n,mul(rad,e*.55f)));
     V e1=nrm(crs(c->a,fabsf(c->a.z)>.9f?v(1,0,0):v(0,0,1)));V e2=crs(c->a,e1);if(c->r>.5f){V f=dot(c->a,d)<0?c->a:mul(c->a,-1);e1=nrm(crs(v(0,1,0),f));e2=crs(f,e1);}float X=dot(sub(p,c->c),e1)/c->r,Y=dot(sub(p,c->c),e2)/c->r;float ar=atan2f(Y,X),q0=hypotf(X,Y);float E=ss(.07f,.03f,fabsf(q0-.45f))*ss(.62f,.72f,fabsf(ar));float ba=fmaxf(ss(.055f,.025f,fabsf(Y-.10f)),ss(.055f,.025f,fabsf(Y+.10f)))*ss(.16f,.12f,X)*ss(-.62f,-.56f,X);gr=fmaxf(E,ba);}
  else n=nrm(add(n,mul(crs(c->a,n),.5f*sinf(h->w*42))));
  V r=refl(d,n);V e=env(r);float s=lit(p,hh,0);V al=v(.98f,.66f,.24f);V o=had(e,al);o=mul(o,.72f+.38f*s);o=add(o,mul(al,.42f*s*fmaxf(0,dot(n,nrm(v(Lx,Ly,Lz))))));return mul(o,1-gr*.55f);}
static V opaque(Hit*h,V o,V d,unsigned hh){V p=add(o,mul(d,h->t));if(h->k==0)return bgat(o,d);if(h->k==1){V c=tablec(p,d,hh);float f=ss(BZ+.9f,BZ+.05f,p.z);return mixv(c,bgat(o,d),f);}
  if(h->k==2||h->k==5){C*c=cd+h->i;float s=lit(add(p,mul(h->n,.01f)),hh,0);float li=.36f+.70f*s*(.45f+.55f*cl(dot(h->n,nrm(v(Lx,Ly,.75f))),0,1));if(h->k==5)return mul(v(.80f,.78f,.74f),li*.7f);int k=c->tex;V q=bil(tx[k],tw[k],th[k],4,(.5f+.5f*h->u)*tw[k],(.5f-.5f*h->w)*th[k]);if(c->pad>0)return mul(q,c->pad);return mul(q,li);}
  if(h->k==3)return coinc(h,p,d,hh);
  R*r=rg+h->i;float s=lit(add(p,mul(h->n,.01f)),hh,0);V c=mul(v(.80f,.81f,.82f),.26f+.75f*s*cl(.35f+.65f*dot(h->n,nrm(v(Lx,Ly,.8f))),0,1));V rf=refl(d,h->n);c=add(c,mul(env(rf),.05f+.5f*fres(-dot(d,h->n),1.5f)));
  float x=p.x-r->c.x,y=p.y-r->c.y,q=sqrtf(x*x+y*y);float in=ss(r->R-r->r*.72f,r->R-r->r*.98f,q)*ss(r->r*1.2f,.0f,fabsf(p.z-r->c.z-r->r*.5f));c=add(c,mul(v(.25f,.95f,.86f),in*r->l));float ln=ss(.012f,.004f,fabsf(q-r->R))*ss(0,.3f,h->n.z);return add(c,mul(v(.22f,.85f,.78f),ln*r->l*1.2f));}
/* additive or soft pictures (X-ray heads) lying between o and tmax */
static V films(V o,V d,float tm,V c){for(int i=0;i<nC;i++){C*q=cd+i;if(q->mode<.5f||q->op<.004f)continue;V n=nrm(crs(q->u,q->w));float dn=dot(d,n);if(fabsf(dn)<1e-5f)continue;float t=dot(sub(q->c,o),n)/dn;if(t<1e-3f||t>tm)continue;V p=sub(add(o,mul(d,t)),q->c);float a=dot(p,q->u)/dot(q->u,q->u),b=dot(p,q->w)/dot(q->w,q->w);if(fabsf(a)>1||fabsf(b)>1)continue;int k=q->tex;float X=cl((.5f+.5f*a)*tw[k],0,tw[k]-1),Y=cl((.5f-.5f*b)*th[k],0,th[k]-1);V r=bil(tx[k],tw[k],th[k],4,X,Y);float al=tx[k][((int)Y*tw[k]+(int)X)*4+3]/255.f*q->op;if(q->mode<1.5f)c=add(c,mul(r,q->op));else c=mixv(c,r,al);}return c;}
/* ---- glass ---- */
static int cyl(G*a,V o,V d,float*t0,float*t1){float R0=.47f*a->s,x=o.x-a->x,z=o.z-a->z;float A=d.x*d.x+d.z*d.z,B=x*d.x+z*d.z,C_=x*x+z*z-R0*R0;float D=B*B-A*C_;if(D<=0)return 0;D=sqrtf(D);float n=(-B-D)/A,f=(-B+D)/A;float y0=(a->y-o.y)/d.y,y1=(a->y+HT*a->s-o.y)/d.y;if(y0>y1){float q=y0;y0=y1;y1=q;}*t0=fmaxf(n,y0);*t1=fminf(f,y1);return *t1>fmaxf(*t0,1e-4f);}
I float gf(G*a,V p){float x=(p.x-a->x)/a->s,z=(p.z-a->z)/a->s,y=(p.y-a->y)/a->s;return sqrtf(x*x+z*z)-Rr(y);}
I float lvl(G*a,V p){float x=(p.x-a->x)/a->s,z=(p.z-a->z)/a->s;float L=.93f+a->lev*.97f;return L+a->tx*x+a->tz*z+.006f*a->edge*sinf(x*17+T*9)+.005f*a->edge*sinf(z*21-T*7)-(p.y-a->y)/a->s;}
static V trace(V o,V d,unsigned hh){V thr=v(1,1,1),out=v(0,0,0);int med=0,in=-1;Hit h=opq(o,d,0);
  for(int it=0;it<18;it++){float best=h.t;int who=-1,ty=0;
    for(int i=0;i<nG;i++){G*a=g+i;if(a->a<.02f)continue;if(in>=0&&i!=in)continue;float t0,t1;if(!cyl(a,o,d,&t0,&t1))continue;t0=fmaxf(t0,.0015f*a->s);if(t0>best)continue;float st=.030f*a->s;V p=add(o,mul(d,t0));float f=gf(a,p);float lv=lvl(a,p);int inside=in==i;
      if(!inside&&f<0){best=t0;who=i;ty=3;continue;}/* came in through the open mouth */
      float t=t0,pf=f,pl=lv;for(int k=0;k<90&&t<t1;k++){float n=fminf(t+fmaxf(st,fabsf(pf)*.55f*a->s),t1);if(t>best)break;V q=add(o,mul(d,n));float F=gf(a,q),L=lvl(a,q);
        if(inside&&med!=2&&((pl>0)!=(L>0))&&(q.y-a->y)/a->s>YS&&pf<0){float A=t,B=n;for(int j=0;j<9;j++){float m=.5f*(A+B);if((lvl(a,add(o,mul(d,m)))>0)==(pl>0))A=m;else B=m;}V m=add(o,mul(d,B));if(gf(a,m)<0&&B<best){best=B;who=i;ty=2;break;}}
        if((pf<0)!=(F<0)){float A=t,B=n;for(int j=0;j<10;j++){float m=.5f*(A+B);if((gf(a,add(o,mul(d,m)))<0)==(pf<0))A=m;else B=m;}if(B<best){best=B;who=i;ty=1;}break;}
        pf=F;pl=L;t=n;}
      if(inside&&who<0&&t1<best&&t>=t1-1e-5f){best=t1;who=i;ty=4;}}
    /* tube between the bowls */
    if(tubeOn>0&&(in<0||(strm>0&&med==0))){float a,b,zz=strm>0?.14f:.09f;if(box(o,d,v(tbx0,tby0,-zz),v(tbx1,tby1,zz),&a,&b)&&a<best){float t=fmaxf(a,.002f);for(int k=0;k<60&&t<b&&t<best;k++){V p=add(o,mul(d,t));float s,q=tubed(p,&s);if(strm>0)q=(q-SR*sqrtf(cl((tubeRev-s)/.07f,.0f,1))*(1+.20f*sinf(s*38-tubeFlow*6.2832f)+.13f*sinf(s*83-tubeFlow*13.f)+.25f*powf(fabsf(2*s-1),3)))*.6f;else q-=.058f;if(q<.0012f){if(s<tubeRev){best=t;who=99;}break;}t+=q*.92f+.0004f;}}}
    /* film pictures in this stretch of air */
    if(nC)out=add(out,had(thr,films(o,d,best,v(0,0,0))));
    float seg=best>50?0:best;
    if(med==1&&in>=0){G*a=g+in;float l=seg/a->s;V ab=mixv(v(.10f,.34f,1.55f),v(.16f,1.25f,1.0f),a->rose);V k=v(expf(-ab.x*l),expf(-ab.y*l),expf(-ab.z*l));V gl=mixv(v(.86f,.60f,.17f),v(.90f,.34f,.30f),a->rose);out=add(out,mul(had(thr,gl),(1-expf(-l*.62f))*(.22f+a->glow*1.15f)));thr=had(thr,k);}
    if(med==2)thr=mul(thr,expf(-seg*.25f));
    if(who<0){V c=opaque(&h,o,d,hh);
      if(h.k==1&&it==0&&d.y<-.02f){/* the polished table holds a soft picture of the glasses */V p=add(o,mul(d,h.t));V r=nrm(v(d.x+(jit(hh,5)-.5f)*.03f,-d.y,d.z));float mn=1e9f;for(int i=0;i<nG;i++){float a,b;if(g[i].a>.02f&&cyl(g+i,p,r,&a,&b))mn=fminf(mn,a);}if(mn<4){V q=v(p.x,.003f,p.z);float F=.05f+.30f*powf(1-cl(r.y,0,1),4);float t0=mn+.0f;V z=add(q,mul(r,t0+.02f));float yy=0;for(int i=0;i<nG;i++){float x=z.x-g[i].x;if(fabsf(x)<.47f*g[i].s)yy=(z.y/g[i].s-.93f)<g[i].lev*.97f&&z.y/g[i].s>.93f?1:.0f;}c=add(mul(c,1-F*.5f),mul(yy?v(.75f,.55f,.18f):v(.5f,.5f,.52f),F*.55f));}}
      return add(out,had(thr,c));}
    V p=add(o,mul(d,best));
    if(who==99){const float e=.004f;float b=tubed(p,0);V n=nrm(v(tubed(v(p.x+e,p.y,p.z),0)-b,tubed(v(p.x,p.y+e,p.z),0)-b,p.z*.02f+1e-5f));{float dz=tubed(v(p.x,p.y,p.z+e),0)-b;n=nrm(v(tubed(v(p.x+e,p.y,p.z),0)-b,tubed(v(p.x,p.y+e,p.z),0)-b,dz));}
      if(strm>0){float s;tubed(p,&s);n=nrm(add(n,v(.22f*sinf(s*120-tubeFlow*15+p.z*50),.22f*sinf(s*97-tubeFlow*11-p.z*40),0)));float co=cl(-dot(d,n),0,1);float F=fmin(fres(co,1.33f)*1.6f,1);V rf;if(!refr(d,n,1/1.33f,&rf))rf=d;V b2=bgat(p,rf);V liq=add(mul(had(b2,v(1.05f,.80f,.30f)),.85f),mul(v(.98f,.66f,.16f),.16f+.20f*co));out=add(out,had(thr,add(mul(liq,1-F),mul(env(refl(d,n)),F*1.25f))));return out;}
      float s;tubed(p,&s);float co=cl(-dot(d,n),0,1);float F=fres(co,1.5f)*1.5f;V r=env(refl(d,n));float w=.5f+.5f*sinf((s*30-tubeFlow*6.2832f));w=w*w*w;float hd=ss(.10f,.0f,fabsf(s-tubeRev))*ss(1.02f,.96f,tubeRev);V liq=add(mul(v(.95f,.66f,.19f),.34f+.30f*co),mul(v(1.f,.86f,.45f),w*.55f*ss(.45f,.95f,co)));liq=mixv(liq,v(.25f,.95f,.86f),ss(.62f,.10f,co)*.55f+hd*.6f);out=add(out,had(thr,add(mul(liq,1-F),mul(r,F))));V q=add(p,mul(d,.13f));/* a little of what is behind */thr=mul(thr,.0f);(void)q;return out;}
    G*a=g+who;float y=(p.y-a->y)/a->s;
    if(ty==3){in=who;med=lvl(a,p)>0?1:0;o=p;h.t-=best;continue;}
    if(ty==4){in=-1;med=0;o=add(p,mul(d,.0008f));h.t-=best+.0008f;continue;}
    if(ty==2){float s=med==1?-1:1;V n=nrm(v(-a->tx*s+.0f,s,-a->tz*s));n=nrm(add(n,mul(v(cosf(p.x*31+T*8),0,sinf(p.z*29-T*7)),.05f*a->edge)));float co=cl(-dot(d,n),0,1);V q;if(med==0){float F=fres(co,1.33f);out=add(out,mul(had(thr,env(refl(d,n))),F));out=add(out,mul(had(thr,mixv(v(.8f,.62f,.25f),v(.85f,.4f,.35f),a->rose)),.05f+.3f*a->glow));if(!refr(d,n,1/1.33f,&q))q=d;med=1;thr=mul(thr,1-F);}else{if(refr(d,n,1.33f,&q))med=0;else q=refl(d,n);}
       d=q;o=add(p,mul(d,.001f));h=opq(o,d,0);continue;}
    /* a wall */ float x=(p.x-a->x)/a->s,z=(p.z-a->z)/a->s;float r=sqrtf(x*x+z*z)+1e-6f;V n=nrm(v(x/r,-Rd(y),z/r));int ent=in<0;if(!ent)n=mul(n,-1);float co=cl(-dot(d,n),0,1);
    if(y>HT-.012f){out=add(out,mul(thr,.16f));}
    if(ent){float F=fres(co,1.5f);int lq=0;if(y<YS){med=2;F*=1.1f;}else{lq=lvl(a,p)>0;med=lq?1:0;F=fminf(F*1.7f,1);}
       out=add(out,mul(had(thr,env(refl(d,n))),F*a->a));float eg=powf(1-co,3.2f);thr=mul(thr,(1-F*a->a)*(1-.45f*eg*a->a));in=who;V q=d;
       if(med==2)refr(d,n,1/1.5f,&q);else if(lq)refr(d,n,1/1.33f,&q);
       if(lq&&a->bub>0){float an=atan2f(x,z);for(int L=0;L<2;L++){float sc=L?46:30;float U=an*sc*.5f,W=(y*sc-T*(L?9:6.5f));int iu=floorf(U),iw=floorf(W);float rn=hs(iu,iw,L+who*7);if(rn<.13f*a->bub){float cx=hs(iu,iw,9)*.5f+.25f,cy=hs(iu,iw,10)*.5f+.25f;float q2=hypotf(fr(U)-cx,fr(W)-cy);float b=ss(.20f,.10f,q2)*(.5f+.5f*ss(.0f,.12f,q2));out=add(out,mul(had(thr,v(1.f,.9f,.6f)),b*.5f));}}}
       if(q.x!=d.x||q.y!=d.y){d=q;o=add(p,mul(d,.0012f));h=opq(o,d,0);}else{o=add(p,mul(d,.0012f));h.t-=best+.0012f;}}
    else{V q=d;if(med==0){float F=fminf(fres(co,1.5f)*1.5f,1);out=add(out,mul(had(thr,env(refl(d,n))),F*a->a*.8f));thr=mul(thr,(1-F*a->a)*(1-.40f*powf(1-co,3.2f)*a->a));in=-1;o=add(p,mul(d,.0012f));h.t-=best+.0012f;}
       else{float e=med==2?1.5f:1.33f;if(refr(d,n,e,&q)){float F=fres(co,e);thr=mul(thr,1-F);d=q;in=-1;med=0;o=add(p,mul(d,.0015f));h=opq(o,d,0);}else{d=refl(d,n);o=add(p,mul(d,.0015f));h=opq(o,d,0);thr=mul(thr,.96f);}}}
    if(thr.x+thr.y+thr.z<.02f)return out;}
  return add(out,had(thr,env(d)));}
I float tone(float x){x=fmaxf(x,0);float k=.72f;if(x>k)x=k+(1-k)*(1-expf(-(x-k)/(1-k)));return powf(x,1/2.2f);}
int main(int ac,char**av){int W=atoi(av[1]),H=atoi(av[2]),SP=atoi(av[3]);for(int i=0;i<256;i++)LUT[i]=powf(i/255.f,2.2f);for(int i=0;i<=1024;i++){float y=HT*i/1024.f;RT[i]=prof(y);RD[i]=(prof(y+.004f)-prof(fmaxf(y-.004f,0)))/(y<.004f?.004f+y:.008f);}
  WD=malloc(1024*1024*3);FILE*f=fopen(av[4],"rb");if(!f||!fread(WD,1,1024*1024*3,f))return 1;fclose(f);f=fopen(av[5],"rb");if(f){if(!fread(&nT,4,1,f))return 1;for(int i=0;i<nT;i++){if(!fread(tw+i,4,1,f)||!fread(th+i,4,1,f))return 1;tx[i]=malloc(tw[i]*th[i]*4);if(!fread(tx[i],1,tw[i]*th[i]*4,f))return 1;}fclose(f);}
  PL=malloc(PW*PH*3);u8*img=malloc(W*H*3);float*A=malloc(W*H*12);u8*ed=malloc(W*H);
  while(fread(Hd,4,40,stdin)==40){T=Hd[0];V cam=v(Hd[1],Hd[2],Hd[3]),tg=v(Hd[4],Hd[5],Hd[6]);float fov=Hd[7];BB=Hd[8];nG=Hd[9];nC=Hd[10];nK=Hd[11];nR=Hd[12];tubeOn=Hd[13];tubeFlow=Hd[14];tubeRev=Hd[15];float x1=Hd[16],y1=Hd[17],x2=Hd[18],y2=Hd[19],sag=Hd[20];BZ=Hd[21];BW=Hd[22];BY=Hd[23];BX=Hd[24];strm=Hd[27];SR=Hd[28];float roll=Hd[25];int same=Hd[26];
    if(nG&&!fread(g,sizeof(G),nG,stdin))return 1;if(nC&&!fread(cd,sizeof(C),nC,stdin))return 1;if(nK&&!fread(ko,sizeof(K),nK,stdin))return 1;if(nR&&!fread(rg,sizeof(R),nR,stdin))return 1;if(!same&&fread(PL,1,PW*PH*3,stdin)!=PW*PH*3)return 1;
    if(tubeOn>0){V P[65];for(int i=0;i<=64;i++){float s=i/64.f;float a=1-s;P[i]=v(a*a*a*x1+3*a*a*s*(x1+.02f*(x2-x1))+3*a*s*s*(x2-.02f*(x2-x1))+s*s*s*x2,a*a*a*y1+3*a*a*s*sag+3*a*s*s*sag+s*s*s*y2,0);if(strm>0){float e=sinf(3.1416f*s);P[i].x+=e*(.030f*sinf(s*15-T*8)+.016f*sinf(s*31-T*13));P[i].y+=e*(.035f*sinf(s*13-T*6.5f+1)+.015f*sinf(s*29-T*12));}}tbx0=fminf(x1,x2)-.1f;tbx1=fmaxf(x1,x2)+.1f;tby0=1e9f;tby1=-1e9f;for(int i=0;i<=64;i++){tby0=fminf(tby0,P[i].y);tby1=fmaxf(tby1,P[i].y);}tby0-=.1f;tby1+=strm>0?.35f:.08f;if(strm>0){tbx0-=.12f;tbx1+=.12f;}int nD=0;float DR[40][3];if(strm>0)for(int m=0;m<34;m++){float u=T*(.55f+.25f*hs(m,1,3))+hs(m,2,3),c=floorf(u);u-=c;int j=c;float s=.10f+.80f*u;int k=s*64;V A_=P[k],B_=P[k+1<65?k+1:64];float tx_=B_.x-A_.x,ty_=B_.y-A_.y,l=hypotf(tx_,ty_)+1e-6f;float side=hs(m,j,5)<.5f?-1:1,of=side*(SR*1.5f+.16f*hs(m,j,6))*sinf(3.1416f*u);float r=(.010f+.026f*hs(m,j,7)*hs(m,j,8))*ss(0,.15f,u)*ss(1,.85f,u);if(s>tubeRev||r<.004f)continue;DR[nD][0]=A_.x-ty_/l*of;DR[nD][1]=A_.y+tx_/l*of;DR[nD++][2]=r;}
#pragma omp parallel for
      for(int i=0;i<160;i++)for(int j=0;j<120;j++){float x=tbx0+(tbx1-tbx0)*i/159,y=tby0+(tby1-tby0)*j/119,b=1e9f,bs=0;for(int k=0;k<64;k++){float ux=P[k+1].x-P[k].x,uy=P[k+1].y-P[k].y,q=cl(((x-P[k].x)*ux+(y-P[k].y)*uy)/(ux*ux+uy*uy),0,1);float e=hypotf(x-P[k].x-ux*q,y-P[k].y-uy*q);if(e<b){b=e;bs=(k+q)/64;}}if(strm>0)for(int m=0;m<nD;m++){float e=hypotf(x-DR[m][0],y-DR[m][1])*SR/DR[m][2];if(e<b){b=e;}}TG[i][j]=b;TS[i][j]=bs;}}
    V fw=nrm(sub(tg,cam)),rt=nrm(crs(fw,v(sinf(roll),cosf(roll),0))),up=crs(rt,fw);float k=tanf(fov*.5f*(float)M_PI/180);
#define RAY(px,py) nrm(add(fw,add(mul(rt,((px)/W-.5f)*2*k*W/H),mul(up,(.5f-(py)/H)*2*k))))
#pragma omp parallel for schedule(dynamic,8)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){unsigned h=hu(i*1973u+j*9277u);V c=trace(cam,RAY(i+.5f,j+.5f),h);float*q=A+(j*W+i)*3;q[0]=c.x;q[1]=c.y;q[2]=c.z;}
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){float m=0;float*q=A+(j*W+i)*3;for(int e=0;e<4;e++){int x=i+(e==0)-(e==1),y=j+(e==2)-(e==3);if(x<0||y<0||x>=W||y>=H)continue;float*z=A+(y*W+x)*3;for(int c=0;c<3;c++)m=fmaxf(m,fabsf(sqrtf(fminf(q[c],1.5f))-sqrtf(fminf(z[c],1.5f))));}ed[j*W+i]=m>.035f;}
#pragma omp parallel for schedule(dynamic,8)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){float*q=A+(j*W+i)*3;V c=v(fminf(q[0],3),fminf(q[1],3),fminf(q[2],3));if(ed[j*W+i]&&SP>1){for(int s=1;s<SP;s++){unsigned h=hu(i*1973u+j*9277u+s*26699u);float a=fr(s*.7548777f+.5f)-.5f,b=fr(s*.5698403f+.5f)-.5f;V e=trace(cam,RAY(i+.5f+a,j+.5f+b),h);c=add(c,v(fminf(e.x,3),fminf(e.y,3),fminf(e.z,3)));}c=mul(c,1.f/SP);}
      u8*o=img+(j*W+i)*3;o[0]=tone(c.x)*255+.5f;o[1]=tone(c.y)*255+.5f;o[2]=tone(c.z)*255+.5f;}
    fwrite(img,3,W*H,stdout);fflush(stdout);}
  return 0;}
