/* v3 over any footage (owner 24/12/2026: "que este sobre el fondo real que ya venimos"): 5th argument "alpha" = RGBA straight, no studio, no floor. */
/* Channel sting v3 (owner 24/12/2026: "que se entienda mejor, se lea mejor y tenga mejor calidad"). STORIES over X-RAY, the X is the logo X:
   left half polished steel, right half X-ray. Ray-marched extruded signed distance fields, studio light, glossy floor.
   gcc -O3 -march=native -ffast-math -fopenmp sting3.c -o sting3 -lm ;  sting3 W H SPP fields.bin < frames > rgb24 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef struct{float x,y,z;}V;typedef unsigned char u8;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-12f));}static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static inline V mixv(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}static inline float fr(float x){return x-floorf(x);}
static inline unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}static inline float hs(int a,int b,int c){return(hu(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
/* items: 0,1 bars (capsules)  2 '-'  3 R  4 A  5 Y  6 STORIES. each: pos(3) rotY rotZ scale alpha(emission/visibility) */
#define NI 7
typedef struct{float p[3],ry,rz,sc,vis;}It;static It I0[NI],I1[NI];
typedef struct{int w,h;float x0,y0,px;float hw,hh,dep;float*d;}Fl;static Fl F[NI];
static float T,SCAN,DOT,XR,LGT;static int ALPHA;static _Thread_local float TRN;
#define BR .62f      /* bar radius */
#define BL 1.98f     /* half length of the straight part */
static float s2d(const Fl*f,float x,float y,float*dm){float u=(x-f->x0)/f->px,w=(f->y0-y)/f->px;float ox=0;if(u<0){ox=-u;u=0;}if(u>f->w-1.01f){ox=u-(f->w-1.01f);u=f->w-1.01f;}if(w<0){ox+=-w;w=0;}if(w>f->h-1.01f){ox+=w-(f->h-1.01f);w=f->h-1.01f;}int i=u,j=w;u-=i;w-=j;float*q=f->d+j*f->w+i;(void)dm;return (q[0]*(1-u)+q[1]*u)*(1-w)+(q[f->w]*(1-u)+q[f->w+1]*u)*w+ox*f->px;}
typedef struct{float p[3],cy,sy,cz,sz,sc,vis;}S;
static inline V toL(const S*s,V p){p=v(p.x-s->p[0],p.y-s->p[1],p.z-s->p[2]);p=v(p.x*s->cy-p.z*s->sy,p.y,p.x*s->sy+p.z*s->cy);p=v(p.x*s->cz+p.y*s->sz,-p.x*s->sz+p.y*s->cz,p.z);return mul(p,1/s->sc);}
static inline V toLd(const S*s,V p){p=v(p.x*s->cy-p.z*s->sy,p.y,p.x*s->sy+p.z*s->cy);return v(p.x*s->cz+p.y*s->sz,-p.x*s->sz+p.y*s->cz,p.z);}
static inline V toW(const S*s,V p){p=v(p.x*s->cz-p.y*s->sz,p.x*s->sz+p.y*s->cz,p.z);return v(p.x*s->cy+p.z*s->sy,p.y,-p.x*s->sy+p.z*s->cy);}
static float sd(int k,V p){if(k<2){float x=fabsf(p.x)-BL;x=x>0?x:0;float d=sqrtf(x*x+p.y*p.y)-BR;/* flattened capsule: disc profile with a soft shoulder */float h=.40f,r=.26f;float a=d+r,b=fabsf(p.z)-h+r;float q=sqrtf((a>0?a*a:0)+(b>0?b*b:0));return q+fminf(fmaxf(a,b),0)-r;}
  const Fl*f=&F[k];float d=s2d(f,p.x,p.y,0);float r=k==6?.035f:.085f;float a=d+r,b=fabsf(p.z)-f->dep+r;return sqrtf((a>0?a*a:0)+(b>0?b*b:0))+fminf(fmaxf(a,b),0)-r;}
static int box(int k,V o,V d,float*t0,float*t1){float hx,hy,hz;if(k<2){hx=BL+BR+.02f;hy=BR+.02f;hz=.42f;}else{hx=F[k].hw;hy=F[k].hh;hz=F[k].dep+.02f;}float a0=(-hx-o.x)/(d.x+1e-9f),a1=(hx-o.x)/(d.x+1e-9f),b0=(-hy-o.y)/(d.y+1e-9f),b1=(hy-o.y)/(d.y+1e-9f),c0=(-hz-o.z)/(d.z+1e-9f),c1=(hz-o.z)/(d.z+1e-9f);*t0=fmaxf(fmaxf(fminf(a0,a1),fminf(b0,b1)),fminf(c0,c1));*t1=fminf(fminf(fmaxf(a0,a1),fmaxf(b0,b1)),fmaxf(c0,c1));if(*t0<0)*t0=0;return *t1>*t0;}
static const V MINT={.24f,.80f,.70f};
static V env(V d){ /* studio: big soft overhead, side strips, dark floor */ V c=mixv(v(.030f,.050f,.062f),v(.12f,.17f,.20f),ss(-.4f,.9f,d.y));float up=ss(.30f,.62f,d.y)*ss(1.02f,.80f,d.y)*ss(.85f,.35f,fabsf(d.x));c=add(c,mul(v(1.f,.98f,.95f),2.6f*up));
  float l=ss(-.98f,-.86f,d.x)*ss(-.42f,-.60f,d.x)*ss(.80f,.35f,fabsf(d.y-.05f));c=add(c,mul(v(1.f,.96f,.90f),2.2f*l));float r=ss(.60f,.74f,d.x)*ss(.99f,.90f,d.x)*ss(.80f,.3f,fabsf(d.y));c=add(c,mul(MINT,1.7f*r));float fz=ss(.25f,.95f,-d.z)*.10f;return mul(add(c,v(fz,fz*1.05f,fz*1.1f)),LGT);}
static V back(V d){if(ALPHA)return v(0,0,0); /* deep teal room with a soft pool of light behind the name */ float r2=d.x*d.x*1.4f+(d.y+.01f)*(d.y+.01f)*1.1f;V c=mul(v(.040f,.150f,.155f),expf(-r2*9)*.95f);c=add(c,mul(v(.016f,.050f,.056f),expf(-r2*2.2f)));c=add(c,v(.004f,.009f,.012f));float a=atan2f(d.x,d.y+.55f);float sh=.5f+.5f*sinf(a*23+T*.35f)*sinf(a*9-T*.22f+1);c=add(c,mul(v(.020f,.055f,.055f),sh*sh*expf(-r2*5)*ss(-.35f,.25f,d.y)));return mul(c,LGT*.40f);}
static int hit(const S*s,V o,V d,float*tb,int skip){int id=-1;for(int k=0;k<NI;k++){if(s[k].vis<=0||k==skip)continue;V lo=toL(&s[k],o),ld=mul(toLd(&s[k],d),1/s[k].sc);float t0,t1;if(!box(k,lo,ld,&t0,&t1)||t0>*tb)continue;float t=t0;float L=sqrtf(dot(ld,ld));for(int i=0;i<64&&t<t1&&t<*tb;i++){float e=sd(k,add(lo,mul(ld,t)));if(e<.0012f){*tb=t;id=k;break;}t+=e*.92f/L;}}return id;}
static V nor(int k,V p){float e=.006f,d0=sd(k,p);return nrm(v(sd(k,v(p.x+e,p.y,p.z))-d0,sd(k,v(p.x,p.y+e,p.z))-d0,sd(k,v(p.x,p.y,p.z+e))-d0));}
/* what an X-ray sees: walls bright where the ray grazes them, the bone down the middle, joints */
static V xray(int k,const S*s,V o,V d,float t0,float*tr){V lo=toL(&s[k],o),ld=mul(toLd(&s[k],d),1/s[k].sc);float a,b;box(k,lo,ld,&a,&b);float t=t0;float wall=0,bone=0,joint=0,len=0;int n=30;float dt=(b-t)/n;for(int i=0;i<n;i++){V p=add(lo,mul(ld,t+(i+.5f)*dt));float e=sd(k,p);if(e>.02f)continue;len+=dt;if(k<2){float x=fmaxf(fabsf(p.x)-BL,0);float e2=BR-sqrtf(x*x+p.y*p.y);wall+=(expf(-e2*26)+.30f*ss(.035f,.0f,fabsf(e2-.13f)))*dt;float r=sqrtf(p.y*p.y+p.z*p.z*.6f);bone+=ss(.17f+.05f*cosf(p.x*4.6f),.07f,r)*(fabsf(p.x)<BL?1:0)*dt;float jx=sqrtf(x*x+(fabsf(p.x)<BL?(BL-fabsf(p.x))*(BL-fabsf(p.x)):0)+p.y*p.y);joint+=(ss(.05f,.0f,fabsf(jx-.30f)))*dt;}else{float q=-s2d(&F[k],p.x,p.y,0);wall+=(expf(-fmaxf(q,0)*26)+.30f*ss(.03f,.0f,fabsf(q-.12f)))*dt;float m=k==2?.40f:.46f;bone+=ss(m*.62f,m*.80f,q)*(.8f+.2f*sinf(p.y*9+p.x*5))*dt;}}
  *tr=expf(-len*(ALPHA?2.6f:1.3f));V c=mul(v(.008f,.085f,.080f),len*(ALPHA?1.5f:1.0f));c=add(c,mul(v(.20f,1.10f,.92f),wall*2.1f));c=add(c,mul(v(.62f,1.15f,1.05f),bone*1.25f));return add(c,mul(v(.6f,1.1f,1.f),joint*2.0f));}
static V shade(const S*s,V o,V d,int dep);
static V trace(const S*s,V o,V d,int dep){return shade(s,o,d,dep);}
#define FLO (-3.05f)
static V surf(const S*s,int k,V p,V d,int dep){V lp=toL(&s[k],p);V n=toW(&s[k],nor(k,lp));if(dot(n,d)>0)n=mul(n,-1);V r=sub(d,mul(n,2*dot(d,n)));float fz=powf(1-cl(-dot(d,n),0,1),5);
  float dif=.45f+.55f*cl(dot(n,nrm(v(-.35f,.75f,-.60f))),0,1);V c;if(k<2){float h=(p.y+.30f)/2.0f+n.y*.5f+lp.z*.1f;float band=.34f+.75f*ss(-.05f,.95f,h)+.42f*ss(-.16f,-.62f,h)-.16f*ss(.10f,.0f,fabsf(h+.03f));float br=.95f+.05f*sinf(lp.y*150);V e=env(r);c=add(mul(e,.55f),mul(v(.80f,.84f,.87f),band*br*.90f));}
  else if(k==6){c=add(mul(v(1.02f,1.03f,1.03f),dif*.95f),mul(env(r),.10f+.5f*fz));}
  else{ /* bright enamel, mint, always readable */ float g=ss(-1.6f,1.6f,lp.y);V a=mixv(v(.045f,.60f,.50f),v(.20f,1.06f,.90f),g);c=add(mul(a,dif*1.12f),mul(env(r),.05f+.75f*fz));}
  return c;}
static V shade(const S*s,V o,V d,int dep){float t=1e9;int k=hit(s,o,d,&t,dep?-1:6);float tf=!ALPHA&&d.y<-1e-5f?(FLO-o.y)/d.y:1e9;V bg;if(tf>0&&tf<60&&d.y<0){V p=add(o,mul(d,tf));bg=back(d);if(dep){V r=v(d.x+(hs(p.x*900,p.z*900,1)-.5f)*.008f,-d.y,d.z+(hs(p.x*700,p.z*800,2)-.5f)*.01f);V m=trace(s,v(p.x,FLO+.002f,p.z),nrm(r),0);bg=add(mul(bg,.62f),mul(m,.17f*ss(-34.f,-1.f,p.z)));}}else bg=back(d);
  if(dep)TRN=k<0?1:1-s[k].vis;if(k<0)return bg;if(tf<t)return bg;V p=add(o,mul(d,t));float x=p.x;int xr=0;if(k<2)xr=x>s[0].p[0]-(1-XR)*-6.f&&XR>0?x>s[0].p[0]+(1-XR)*2.6f:0;float bd=fabsf(x-SCAN);float band=SCAN>-90?ss(1.75f,1.55f,fabsf(x-(SCAN-1.60f))):0;
  if(k!=6&&(xr||band>.5f)){float tr,tr3=1;V c=xray(k,s,o,d,t,&tr);V be=bg;if(k<2){float t2=1e9;int k2=hit(s,o,d,&t2,k);if(k2>=0&&k2<2){float tr2;V c2=xray(k2,s,o,d,t2,&tr2);be=add(mul(bg,tr2),c2);tr3=tr2;}}if(dep)TRN=tr*tr3;c=add(c,mul(be,tr));if(SCAN>-90)c=add(c,mul(v(.7f,1.3f,1.2f),expf(-bd*bd*900)*1.6f));return c;}
  V c=surf(s,k,p,d,dep);if(k==0&&0)c=c;if(SCAN>-90)c=add(c,mul(v(.45f,1.05f,.95f),expf(-bd*3.2f)*.55f));return mixv(bg,c,s[k].vis);}
static float tm(float x){return cl((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f),0,1);}
int main(int ac,char**av){ALPHA=ac>5;int W=atoi(av[1]),H=atoi(av[2]),N=atoi(av[3]);FILE*f=fopen(av[4],"rb");if(!f)return 1;for(int k=2;k<NI;k++){int h[2];float g[6];if(fread(h,4,2,f)!=2||fread(g,4,6,f)!=6)return 1;F[k].w=h[0];F[k].h=h[1];F[k].x0=g[0];F[k].y0=g[1];F[k].px=g[2];F[k].hw=g[3];F[k].hh=g[4];F[k].dep=g[5];F[k].d=malloc(4*h[0]*h[1]);if(fread(F[k].d,4,h[0]*h[1],f)!=(size_t)h[0]*h[1])return 1;}
  float*A=malloc(W*H*12),*AL=calloc(W*H,4);u8*img=malloc(W*H*4);float*sh=malloc(W*H/16),*sh2=malloc(W*H/16);int bw=W/8,bh=H/8;float*b1=malloc(bw*bh*12),*b2=malloc(bw*bh*12);float P[14];
  while(1){for(int i=0;i<14;i++)if(scanf("%f",P+i)!=1)return 0;for(int q=0;q<2;q++)for(int k=0;k<NI;k++){It*z=(q?I1:I0)+k;if(scanf("%f %f %f %f %f %f %f",z->p,z->p+1,z->p+2,&z->ry,&z->rz,&z->sc,&z->vis)!=7)return 1;}
    T=P[0];SCAN=P[8];XR=P[9];DOT=P[10];LGT=P[11];V cam=v(P[1],P[2],P[3]),aim=v(P[4],P[5],P[6]);float fo=1/tanf(P[7]*.5f);V w=nrm(sub(aim,cam)),u=nrm(crs(v(0,1,0),w)),up=crs(w,u);S(*st)[NI]=malloc(sizeof(S)*NI*N);
    for(int s=0;s<N;s++)for(int k=0;k<NI;k++){float m=(s+.5f)/N;It*a=I0+k,*b=I1+k;S*z=&st[s][k];for(int c=0;c<3;c++)z->p[c]=a->p[c]*(1-m)+b->p[c]*m;float ry=a->ry*(1-m)+b->ry*m,rz=a->rz*(1-m)+b->rz*m;z->cy=cosf(ry);z->sy=sinf(ry);z->cz=cosf(rz);z->sz=sinf(rz);z->sc=a->sc*(1-m)+b->sc*m;z->vis=a->vis*(1-m)+b->vis*m;}
    #pragma omp parallel for schedule(dynamic,6)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){V a=v(0,0,0);float cov=0;unsigned h0=hu(i*1973u+j*9277u);for(int s=0;s<N;s++){int sm=(s+h0)%N;float r1=fr(s*.7548777f+(h0&1023)/1024.f),r2=fr(s*.5698403f+((h0>>10)&1023)/1024.f);V d=nrm(add(add(mul(u,(2*(i+r1)-W)/H),mul(up,(H-2*(j+r2))/H)),mul(w,fo)));V c=trace(st[sm],cam,d,1);
        /* red dot and open node of the logo, on the tips of the right arms */ if(DOT>0){const S*z=&st[sm][0];float ax=z->p[0]+1.40f*z->sc,ay=1.40f*z->sc;for(int q=0;q<2;q++){V e=sub(v(ax,z->p[1]+(q?-ay:ay),z->p[2]-.05f),cam);float tc=dot(e,d);V m=sub(mul(d,tc),e);float r=sqrtf(dot(m,m))/z->sc;if(q==0){TRN*=1-ss(.215f,.190f,r)*DOT;c=mixv(c,v(1.9f,.10f,.09f),ss(.215f,.190f,r)*DOT);c=add(c,mul(v(1.f,.10f,.07f),DOT*.10f/(r*r*9+.10f)*.55f));}else c=mixv(c,v(.75f,1.35f,1.25f),ss(.045f,.025f,fabsf(r-.17f))*DOT);}}
        cov+=1-TRN;a=add(a,v(fminf(c.x,4),fminf(c.y,4),fminf(c.z,4)));}float*q=A+(j*W+i)*3;q[0]=a.x/N;q[1]=a.y/N;q[2]=a.z/N;AL[j*W+i]=cov/N;}
    free(st);for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=0;y<8;y+=2)for(int x=0;x<8;x+=2)s+=fmaxf(A[((j*8+y)*W+i*8+x)*3+c]-.55f,0);b1[(j*bw+i)*3+c]=s/16;}
    for(int it=0;it<3;it++){int R=(3+it*4)*W/1080+1;for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int x=-R;x<=R;x++)s+=b1[(j*bw+(int)cl(i+x,0,bw-1))*3+c];b2[(j*bw+i)*3+c]=s/(2*R+1);}for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=-R;y<=R;y++)s+=b2[((int)cl(j+y,0,bh-1)*bw+i)*3+c];b1[(j*bw+i)*3+c]=s/(2*R+1);}}
    if(ALPHA){ /* contact-free soft shadow (1/8 res, dropped a little) so the name separates from any picture */
      for(int j=0;j<bh;j++)for(int i=0;i<bw;i++){float q=0;int jj=j*8-22*H/1920;for(int y=0;y<8;y+=2)for(int x=0;x<8;x+=2){int yy=jj+y;q+=yy<0||yy>=H?0:AL[yy*W+i*8+x];}sh[j*bw+i]=q/16;}
      for(int it=0;it<3;it++){int R=(2+2*it)*W/1080+1;for(int j=0;j<bh;j++)for(int i=0;i<bw;i++){float q=0;for(int x=-R;x<=R;x++)q+=i+x<0||i+x>=bw?0:sh[j*bw+i+x];sh2[j*bw+i]=q/(2*R+1);}for(int j=0;j<bh;j++)for(int i=0;i<bw;i++){float q=0;for(int y=-R;y<=R;y++)q+=j+y<0||j+y>=bh?0:sh2[(j+y)*bw+i];sh[j*bw+i]=q/(2*R+1);}}
      #pragma omp parallel for
      for(int j=0;j<H;j++)for(int i=0;i<W;i++){float fx=cl((i+.5f)/8-.5f,0,bw-1.01f),fy=cl((j+.5f)/8-.5f,0,bh-1.01f);int ix=fx,iy=fy;fx-=ix;fy-=iy;float*g=sh+iy*bw+ix;float S0=((g[0]*(1-fx)+g[1]*fx)*(1-fy)+(g[bw]*(1-fx)+g[bw+1]*fx)*fy)*.62f;float al=cl(AL[j*W+i],0,1),gl[3],gm=0,o[3];
        for(int c=0;c<3;c++){float*q=b1+(iy*bw+ix)*3+c;float bl=(q[0]*(1-fx)+q[3]*fx)*(1-fy)+(q[bw*3]*(1-fx)+q[bw*3+3]*fx)*fy;gl[c]=powf(tm(bl*.20f),1/2.2f)-powf(tm(.004f),1/2.2f);gl[c]=gl[c]<0?0:gl[c]*.55f;if(gl[c]>gm)gm=gl[c];o[c]=al>.004f?powf(tm(A[(j*W+i)*3+c]/fmaxf(al,.12f)),1/2.2f)*al:0;}
        float ao=1-(1-al)*(1-S0)*(1-gm);u8*p=img+(j*W+i)*4;for(int c=0;c<3;c++){float x=ao>.002f?(o[c]+gl[c]*(1-al))/ao:0;p[c]=cl(x*255+hs(i,j,c+(int)(T*60)),0,255);}p[3]=cl(ao*255*P[12]+hs(i,j,9),0,255);}
      fwrite(img,4,W*H,stdout);fflush(stdout);continue;}
    #pragma omp parallel for
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){float fx=cl((i+.5f)/8-.5f,0,bw-1.01f),fy=cl((j+.5f)/8-.5f,0,bh-1.01f);int ix=fx,iy=fy;fx-=ix;fy-=iy;for(int c=0;c<3;c++){float*q=b1+(iy*bw+ix)*3+c;float bl=(q[0]*(1-fx)+q[3]*fx)*(1-fy)+(q[bw*3]*(1-fx)+q[bw*3+3]*fx)*fy;float y=powf(tm((A[(j*W+i)*3+c]+bl*.32f)*1.0f),1/2.2f)*255+hs(i,j,c+(int)(T*60))-.5f;img[(j*W+i)*3+c]=cl(y+.5f,0,255);}}
    fwrite(img,3,W*H,stdout);fflush(stdout);}}
