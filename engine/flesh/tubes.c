/* Eight glass tubes of blood in one row on a dark bench, one low lamp. Refraction and reflections traced analytically.
   gcc -O3 -march=native -ffast-math -fopenmp tubes.c -o tubes -lm ; tubes W H SPP < frames > rgb24 ; frame: t cam3 aim3 fov lens focus slosh glow0..glow7 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <omp.h>
typedef struct{float x,y,z;}V;typedef unsigned char u8;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-12f));}static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static inline V mixv(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}static inline float fr(float x){return x-floorf(x);}
static inline unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}static inline float hs(int a,int b,int c){return(hu(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
static float n3(V p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float x=p.x-i,y=p.y-j,z=p.z-k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);float r=0;for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++)r+=hs(i+a,j+b,k+c)*(a?x:1-x)*(b?y:1-y)*(c?z:1-z);return r;}
#define R 0.50f
#define RI 0.445f
#define TOP 4.6f
#define FILL 2.75f
#define SP .86f
static float T,SL,GW[8];/* two staggered rows of four: every tube can be counted in a vertical frame */ static inline float tx(int i){return (i-3.5f)*SP;}static inline float tz(int i){return i&1?1.55f:0.f;}
static const V LP={-6.5f,6.2f,3.6f};   /* the lamp, behind and to the left: light comes through the glass */
static V roomc(V d){float z=ss(-.2f,.7f,d.y);V c=mixv(v(.010f,.013f,.016f),v(.020f,.030f,.038f),z);/* window-like soft boxes that glass likes to reflect */
  float a=ss(.10f,.16f,d.x+.72f)*ss(.44f,.38f,d.x+.72f)*ss(-.10f,.05f,d.y)*ss(.86f,.70f,d.y);c=add(c,mul(v(1.f,.80f,.56f),1.9f*a));float b=ss(.62f,.68f,d.x)*ss(.86f,.80f,d.x)*ss(-.05f,.1f,d.y)*ss(.9f,.7f,d.y);c=add(c,mul(v(.42f,.62f,.78f),.65f*b));return c;}
/* round-bottomed cylinder: y from R (sphere centre) to top */
static int tube(V o,V d,float r,float top,int cap,float*t,V*n){float a=d.x*d.x+d.z*d.z,b=o.x*d.x+o.z*d.z,c=o.x*o.x+o.z*o.z-r*r;float best=1e9;V bn=v(0,1,0);float D=b*b-a*c;if(D>0){D=sqrtf(D);for(int s=-1;s<2;s+=2){float q=(-b+s*D)/a;if(q>1e-3f&&q<best){float y=o.y+d.y*q;if(y>=R&&y<=top){best=q;bn=v((o.x+d.x*q)/r,0,(o.z+d.z*q)/r);}}}}
  V oc=v(o.x,o.y-R,o.z);float bb=dot(oc,d),cc=dot(oc,oc)-r*r;D=bb*bb-cc;if(D>0){D=sqrtf(D);for(int s=-1;s<2;s+=2){float q=-bb+s*D;if(q>1e-3f&&q<best){float y=o.y+d.y*q;if(y<R){best=q;bn=mul(add(oc,mul(d,q)),1/r);}}}}
  if(cap&&fabsf(d.y)>1e-5f){float q=(top-o.y)/d.y;if(q>1e-3f&&q<best){float x=o.x+d.x*q,z=o.z+d.z*q;if(x*x+z*z<r*r){best=q;bn=v(0,1,0);}}}*t=best;*n=bn;return best<1e8;}
static V refr(V d,V n,float e,int*ok){float c=-dot(d,n);float k=1-e*e*(1-c*c);*ok=k>0;return nrm(add(mul(d,e),mul(n,e*c-sqrtf(fmaxf(k,0)))));}
static V bench(V p,V d);static V world(V o,V d,int dep);
static V blood(V p,V n,V d,int i,float y){ /* dense liquid: dark red, lit from behind at the edges, a bright meniscus; inner light when it answers */ float nv=cl(-dot(n,d),0,1);V L=nrm(sub(LP,add(p,v(tx(i),0,tz(i)))));float bk=powf(cl(dot(L,d)*.5f+.5f,0,1),2);float ed=powf(1-nv,1.6f);V c=mul(v(.26f,.008f,.008f),.16f+.5f*cl(dot(n,L),0,1));c=add(c,mul(v(1.25f,.085f,.030f),ed*bk*.95f));float w=n3(v(p.x*3+i*7,p.y*2.f-T*.15f,p.z*3+T*.1f));c=mul(c,.75f+.5f*w);
  float g=GW[i];if(g>0){float cy=(p.y-1.35f)/1.05f;float s1=n3(v(p.x*2.6f+i*3,p.y*1.7f-T*.35f,p.z*2.6f)),s2=n3(v(p.x*5.5f+i*5,p.y*4.f-T*.6f+s1*2,p.z*5.5f));float in=expf(-cy*cy*1.2f)*(.10f+.90f*nv*nv)*(.25f+1.35f*s1*s1+.55f*s2*s2);c=add(c,mul(v(.13f,.95f,.78f),g*in*.95f));}
  float me=ss(.09f,.0f,FILL-y);c=add(c,mul(v(.95f,.10f,.05f),me*.55f*(.3f+bk)));return c;}
static V glass(int i,V o,V d,float t,V n,int dep){V p=add(o,mul(d,t));float c0=fabsf(dot(n,d)),F=.04f+.96f*powf(1-c0,5);V rd=sub(d,mul(n,2*dot(d,n)));V rl=dep?roomc(rd):world(add(add(p,mul(n,.004f)),v(tx(i),0,tz(i))),rd,dep+1);int ok;V d1=refr(d,n,1/1.5f,&ok);V in;float ti;V ni;
  /* inner wall: blood below the fill line, air above */ V q=p;int hit=tube(q,d1,RI,TOP,0,&ti,&ni);
  if(hit){V pi=add(q,mul(d1,ti));float lvl=FILL+SL*pi.x*(i==7)+.012f*sinf(pi.x*9+T*3)*fabsf(SL)*(i==7);if(pi.y<lvl)in=blood(pi,ni,d1,i,pi.y+(FILL-lvl));
    else{V d2=refr(d1,ni,1.5f,&ok);if(!ok)d2=sub(d1,mul(ni,2*dot(d1,ni)));/* across the air: far wall or the surface of the blood */float ts=d2.y<0?(lvl-pi.y)/d2.y:1e9;V ps=add(pi,mul(d2,ts));if(ts<1e8&&ps.x*ps.x+ps.z*ps.z<RI*RI){V rr=v(d2.x,-d2.y,d2.z);in=add(v(.12f,.006f,.005f),mul(roomc(rr),.18f+.5f*powf(1-fabsf(d2.y),4)));if(GW[i]>0)in=add(in,mul(v(.05f,.40f,.33f),GW[i]*.5f));}
      else{V po=add(pi,mul(d2,.9f));V wo=v(po.x+tx(i),po.y,po.z+tz(i));in=mul(dep?roomc(d2):world(add(wo,mul(d2,.12f)),d2,dep+1),.86f);in=add(in,v(.004f,.006f,.007f));}}}
  else{V po=add(add(p,mul(d1,.35f)),v(tx(i),0,tz(i)));in=mul(dep?roomc(d1):world(add(po,mul(d1,.75f)),nrm(add(d1,mul(d,.5f))),dep+1),.80f);}
  return add(mul(in,1-F),mul(rl,F*1.15f));}
static V bench(V p,V d){V L=sub(LP,p);float r2=dot(L,L);L=mul(L,1/sqrtf(r2));float sh=1;V tint=v(1,1,1);for(int i=0;i<8;i++){V o=v(p.x-tx(i),p.y+.002f,p.z-tz(i));float t;V n;if(tube(o,L,R,TOP,0,&t,&n)){V q=add(o,mul(L,t));float edge=fabsf(dot(n,L));if(q.y<FILL){sh*=.10f+.20f*(1-edge);tint=v(1.f,.22f,.12f);}else sh*=.60f+.8f*powf(edge,6);}}
  float g=n3(v(p.x*1.4f,p.z*9,1))*.6f+n3(v(p.x*5,p.z*40,2))*.4f;V al=mixv(v(.050f,.036f,.028f),v(.115f,.078f,.052f),g);float lamp=52.f/(r2+4)*cl(L.y,0,1);V c=mul(had(al,had(v(1.f,.78f,.52f),tint)),lamp*sh*1.35f);c=add(c,mul(al,.10f));for(int i=0;i<8;i++)if(GW[i]>0){float dx=p.x-tx(i),dz=p.z-tz(i);c=add(c,mul(had(al,v(.18f,.95f,.80f)),GW[i]*1.5f/(dx*dx+dz*dz+.5f)));}(void)d;return c;}
static V world(V o,V d,int dep){float bt=1e9;int bi=-1;V bn=v(0,1,0);for(int i=0;i<8;i++){V q=v(o.x-tx(i),o.y,o.z-tz(i));float b=q.x*d.x+q.z*d.z,a=d.x*d.x+d.z*d.z,c=q.x*q.x+q.z*q.z-R*R;if(b*b-a*c<0)continue;float t;V n;if(tube(q,d,R,TOP,0,&t,&n)&&t<bt){bt=t;bi=i;bn=n;}}
  float tf=d.y<-1e-5f?-o.y/d.y:1e9;V c;float tt;if(bi>=0&&bt<tf){if(dot(bn,d)>0){/* inside or rim */V q=add(o,mul(d,bt+.01f));return dep>3?roomc(d):world(q,d,dep+1);}c=glass(bi,v(o.x-tx(bi),o.y,o.z-tz(bi)),d,bt,bn,dep);float y=o.y+d.y*bt;c=add(c,mul(v(.8f,.75f,.65f),ss(.05f,.0f,fabsf(y-TOP+.03f))*.45f));tt=bt;}
  else if(tf<60){V p=add(o,mul(d,tf));c=bench(p,d);V rd=v(d.x+(hs(p.x*700,p.z*700,1)-.5f)*.05f,-d.y,d.z+(hs(p.x*700,p.z*700,2)-.5f)*.05f);float F=.035f+.6f*powf(1-fabsf(d.y),5);if(dep<1)c=add(c,mul(world(add(p,v(0,.003f,0)),nrm(rd),dep+2),F*1.3f));c=mixv(c,v(.010f,.013f,.016f),ss(9,24,tf));tt=tf;}
  else c=roomc(d),tt=40;
  /* thin air in the lamp beam */ {V m=add(o,mul(d,fminf(tt,9)*.6f));V l=sub(LP,m);c=add(c,mul(v(.050f,.034f,.018f),fminf(tt,12)*.42f/(dot(l,l)*.10f+1)));}
  return c;}
static float tmap(float x){return cl((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f),0,1);}
int main(int ac,char**av){int W=atoi(av[1]),H=atoi(av[2]),N=atoi(av[3]);float*A=malloc(W*H*12);u8*img=malloc(W*H*3);int bw=W/8,bh=H/8;float*b1=malloc(bw*bh*12),*b2=malloc(bw*bh*12);float P[19];
  while(1){for(int i=0;i<19;i++)if(scanf("%f",P+i)!=1)return 0;T=P[0];SL=P[10];for(int i=0;i<8;i++)GW[i]=P[11+i];V cam=v(P[1],P[2],P[3]),aim=v(P[4],P[5],P[6]);float fo=1/tanf(P[7]*.5f),lens=P[8],foc=P[9];V w=nrm(sub(aim,cam)),u=nrm(crs(v(0,1,0),w)),up=crs(w,u);
    #pragma omp parallel for schedule(dynamic,8)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){V a=v(0,0,0);unsigned h0=hu(i*1973u+j*9277u);for(int s=0;s<N;s++){float r1=fr(s*.7548777f+(h0&1023)/1024.f),r2=fr(s*.5698403f+((h0>>10)&1023)/1024.f),lr=sqrtf(fr(s*.6180340f+(h0&255)/256.f)),la=6.2831853f*(s*.381966f+((h0>>5)&255)/256.f);V d=add(add(mul(u,(2*(i+r1)-W)/H),mul(up,(H-2*(j+r2))/H)),mul(w,fo));V fp=mul(d,foc/fo),le=add(mul(u,cosf(la)*lr*lens),mul(up,sinf(la)*lr*lens));V c=world(add(cam,le),nrm(sub(fp,le)),0);a=add(a,v(fminf(c.x,4),fminf(c.y,4),fminf(c.z,4)));}float*q=A+(j*W+i)*3;q[0]=a.x/N;q[1]=a.y/N;q[2]=a.z/N;}
    for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=0;y<8;y+=2)for(int x=0;x<8;x+=2)s+=fmaxf(A[((j*8+y)*W+i*8+x)*3+c]-.40f,0);b1[(j*bw+i)*3+c]=s/16;}
    for(int it=0;it<3;it++){int Q=(3+it*4)*W/1080+1;for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int x=-Q;x<=Q;x++)s+=b1[(j*bw+(int)cl(i+x,0,bw-1))*3+c];b2[(j*bw+i)*3+c]=s/(2*Q+1);}for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=-Q;y<=Q;y++)s+=b2[((int)cl(j+y,0,bh-1)*bw+i)*3+c];b1[(j*bw+i)*3+c]=s/(2*Q+1);}}
    #pragma omp parallel for
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){float fx=cl((i+.5f)/8-.5f,0,bw-1.01f),fy=cl((j+.5f)/8-.5f,0,bh-1.01f);int ix=fx,iy=fy;fx-=ix;fy-=iy;for(int c=0;c<3;c++){float*q=b1+(iy*bw+ix)*3+c;float bl=(q[0]*(1-fx)+q[3]*fx)*(1-fy)+(q[bw*3]*(1-fx)+q[bw*3+3]*fx)*fy;float y=powf(tmap((A[(j*W+i)*3+c]+bl*.45f)*1.05f),1/2.2f);y=y*(1-.22f*(1-y)*(1.2f-y));img[(j*W+i)*3+c]=cl(y*255+hs(i,j,c+(int)(T*60)),0,255);}}
    fwrite(img,3,W*H,stdout);fflush(stdout);}}
