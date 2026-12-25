// xr069: frosted globe lights on brass bases over a dark lacquered wooden table. One globe per case. gcc -O3 -march=native -ffast-math -fopenmp globes.c -o globes -lm
// stdin (binary): header ints W H spp n texw texh ; floats cam[13] (eye3 look3 fov ap foc exposure ambient seed pad) ; n*(x z bright tint) ; tex rgb8 -> stdout rgb8
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;} static inline V ad(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V mu(V a,float k){return v(a.x*k,a.y*k,a.z*k);} static inline V su(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V no(V a){return mu(a,1/sqrtf(dt(a,a)+1e-20f));} static inline V cr(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static inline V hm(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
static unsigned rn(unsigned*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return *s;} static inline float rf(unsigned*s){return (rn(s)>>8)*(1.f/16777216);}
#define R 0.034f
#define CY 0.062f
#define BR 0.024f
#define BH 0.034f
static int n,tw,th;static float*G;static unsigned char*TX;static float amb;
#define GN 96
static int gs[GN][GN][6],gc[GN][GN];static const float CS=.10f;
static void grid(){memset(gc,0,sizeof gc);for(int i=0;i<n;i++){int a=(int)floorf((G[i*4]-R)/CS)+GN/2,b=(int)floorf((G[i*4]+R)/CS)+GN/2,c=(int)floorf((G[i*4+1]-R)/CS)+GN/2,d=(int)floorf((G[i*4+1]+R)/CS)+GN/2;for(int x=a;x<=b;x++)for(int z=c;z<=d;z++)if(x>=0&&x<GN&&z>=0&&z<GN&&gc[x][z]<6)gs[x][z][gc[x][z]++]=i;}}
static inline V warm(float t){return v(1.f,.56f+.12f*t,.20f+.22f*t);}
static float hit1(V o,V d,int i,V*N,int*part){ // globe + base
  V c=v(G[i*4],CY,G[i*4+1]);V q=su(o,c);float b=dt(q,d),C=dt(q,q)-R*R,D=b*b-C,best=1e9f;
  if(D>0){float t=-b-sqrtf(D);if(t>1e-4f&&o.y+d.y*t>BH-.002f){best=t;*N=mu(ad(q,mu(d,t)),1/R);*part=1;}}
  float a=d.x*d.x+d.z*d.z,bb=q.x*d.x+q.z*d.z;
  for(int k=0;k<3;k++){float r=k==0?BR:k==1?BR*1.13f:BR*1.10f,y0=k==0?0:k==1?0:BH-.006f,y1=k==0?BH:k==1?.007f:BH;float cc=q.x*q.x+q.z*q.z-r*r,dd=bb*bb-a*cc;if(dd>0){float t=(-bb-sqrtf(dd))/a;float y=o.y+d.y*t;if(t>1e-4f&&t<best&&y>y0&&y<y1){best=t;*N=v((q.x+d.x*t)/r,0,(q.z+d.z*t)/r);*part=2;}}
    if(d.y<0){float t=(y1-o.y)/d.y;float x=q.x+d.x*t,z=q.z+d.z*t;if(t>1e-4f&&t<best&&x*x+z*z<r*r){best=t;*N=v(0,1,0);*part=2;}}}
  return best;}
static int trace(V o,V d,float*T,V*N,int*part,int skip){ // grid walk on xz while y<top
  float top=CY+R+.001f;float t0=0,t1=1e9f;if(d.y<-1e-6f){t0=(top-o.y)/d.y;if(t0<0)t0=0;t1=-o.y/d.y;}else{if(o.y>top)return 0;t1=d.y>1e-6f?(top-o.y)/d.y:40;}
  float px=o.x+d.x*t0,pz=o.z+d.z*t0;int x=(int)floorf(px/CS),z=(int)floorf(pz/CS);int sx=d.x>0?1:-1,sz=d.z>0?1:-1;float dx=fabsf(CS/(d.x+1e-12f)),dz=fabsf(CS/(d.z+1e-12f));float mx=t0+((x+(sx>0))*CS-px)/(d.x+1e-12f),mz=t0+((z+(sz>0))*CS-pz)/(d.z+1e-12f);float t=t0;int H=0;*T=t1;
  for(int k=0;k<260&&t<=t1;k++){int a=x+GN/2,b=z+GN/2;if(a>=0&&a<GN&&b>=0&&b<GN)for(int j=0;j<gc[a][b];j++){int i=gs[a][b][j];if(i==skip)continue;V m;int p;float h=hit1(o,d,i,&m,&p);if(h<*T){*T=h;*N=m;*part=p;H=i+1;}}
    float nx=mx<mz?mx:mz;if(H&&*T<nx)break;if(mx<mz){x+=sx;t=mx;mx+=dx;}else{z+=sz;t=mz;mz+=dz;}}
  return H;}
static V light(V p,V N,int self){ // globes as soft spheres
  V s=v(0,0,0);for(int i=0;i<n;i++){float b=G[i*4+2];if(b<.002f||i==self)continue;V d=su(v(G[i*4],CY+.004f,G[i*4+1]),p);float q=dt(d,d);float QM=n>400?.42f:1.6f;if(q>QM)continue;float r=sqrtf(q),c=dt(d,N)/r;c=(c+R/r*.55f)/(1+R/r*.55f);if(c<=0)continue;float w=b*c*R*R/(q+R*R*.35f)*(q<QM*.6f?1:(QM-q)/(QM*.4f));
    // base of the lamp shades the table right under it
    if(p.y<.001f){float h=sqrtf(d.x*d.x+d.z*d.z);float k=(h-BR*.9f)/(BR*1.5f);w*=k<0?.04f:k>1?1:.04f+.96f*k*k*(3-2*k);}
    s=ad(s,mu(warm(G[i*4+3]),w));}
  return s;}
static V tex(float x,float z){x*=.62f;z*=.62f;x=x-floorf(x);z=z-floorf(z);float a=x*tw,b=z*th;int i=(int)a%tw,j=(int)b%th,k=(i+1)%tw,l=(j+1)%th;float f=a-floorf(a),g=b-floorf(b);V r;float*o=&r.x;for(int c=0;c<3;c++){
  #define P(I,J) TX[((J)*tw+(I))*3+c]
  float q=(P(i,j)*(1-f)+P(k,j)*f)*(1-g)+(P(i,l)*(1-f)+P(k,l)*f)*g;q/=255;o[c]=q*q;}return r;}
static V env(V d){float u=d.y*.5f+.5f;V c=mu(v(.030f,.050f,.075f),.25f+u);float w=fmaxf(0,1-fabsf(d.x-.45f)*3.f)*fmaxf(0,1-fabsf(d.y-.42f)*3.2f);return mu(ad(c,mu(v(.35f,.55f,.8f),w*1.1f)),amb);}
static V shadeG(V p,V N,V d,int i,int part,int depth);
static V tbl(V p,V d,int depth){V t=tex(p.x,p.z);V l=light(p,v(0,1,0),-1);V c=hm(t,ad(mu(l,.95f),mu(v(.016f,.024f,.034f),amb)));
  // contact shadow of dark lamps
  float f=.035f+.965f*powf(1-fmaxf(0,-d.y),5);if(depth<1){float rgh=.012f+.03f*t.x;unsigned s=(unsigned)(fabsf(p.x)*9e6f)^(unsigned)(fabsf(p.z)*7e6f)*2654435761u|1;rn(&s);rn(&s);V r=no(v(d.x+(rf(&s)-.5f)*rgh*2,-d.y,d.z+(rf(&s)-.5f)*rgh*2));float T;V N;int pt;V o=p;o.y=1e-4f;int h=trace(o,r,&T,&N,&pt,-1);V q=h?shadeG(ad(o,mu(r,T)),N,r,h-1,pt,depth+1):env(r);c=ad(c,mu(q,f*1.5f));}
  return c;}
static V shadeG(V p,V N,V d,int i,int part,int depth){float b=G[i*4+2];V w=warm(G[i*4+3]);float cs=fmaxf(0,-dt(N,d));V r=su(d,mu(N,2*dt(d,N)));V l=light(p,N,i);
  if(part==1){V c=hm(v(.55f,.54f,.52f),ad(l,mu(env(N),1.1f)));float core=.55f+.45f*powf(cs,1.4f);float lo=.80f+.35f*(1-(p.y-CY)/R)*.5f;c=ad(c,mu(w,b*1.25f*core*lo));c=ad(c,mu(v(1,.86f,.62f),b*.75f*powf(cs,7)));float f=.04f+.96f*powf(1-cs,5);
    V e;if(r.y<0&&depth<1){float t=-p.y/r.y;V q=ad(p,mu(r,t));e=hm(tex(q.x,q.z),light(q,v(0,1,0),-1));}else e=env(r);return ad(c,mu(e,f));}
  V br=v(.86f,.60f,.30f);V e;if(r.y<0){float t=-p.y/r.y;V q=ad(p,mu(r,t));e=mu(hm(tex(q.x,q.z),light(q,v(0,1,0),-1)),1.2f);}else{e=env(r);} V c=hm(br,ad(e,mu(l,.22f)));if(p.y<BH*1.01f&&p.y>BH-.008f)c=ad(c,mu(hm(br,w),b*.25f));return c;}
int main(){int h[6];float c[13];if(fread(h,4,6,stdin)!=6)return 1;
 int W=h[0],H=h[1],S=h[2];n=h[3];tw=h[4];th=h[5];G=malloc(16*(n+1));TX=malloc(tw*th*3);unsigned char*O=malloc(W*H*3);
 TX=TX;if(fread(TX,1,tw*th*3,stdin)<1)return 1;
 while(fread(c,4,13,stdin)==13){if(fread(G,16,n,stdin)!=n)break;grid();
 V e=v(c[0],c[1],c[2]),w=no(su(v(c[3],c[4],c[5]),e)),r=no(cr(w,v(0,1,0))),u=cr(r,w);float t=tanf(c[6]*.00872665f),ap=c[7],fo=c[8],ex=c[9];amb=c[10];unsigned sd=(unsigned)c[11];
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){unsigned s=(y*73856093u)^(x*19349663u)^(sd*83492791u)|1;for(int k=0;k<4;k++)rn(&s);V a=v(0,0,0);float ph=rf(&s);
  for(int k=0;k<S;k++){float jx=(k+rf(&s))/S,jy=fmodf(ph+k*.618034f,1);float X=(2*(x+jx)/W-1)*t*W/H,Y=(1-2*(y+jy)/H)*t;V d=ad(ad(w,mu(r,X)),mu(u,Y));V o=e;float q=sqrtf(fmodf(k*.7548f+ph*3,1)),A=6.2831853f*(k*.5698f+ph);V of=ad(mu(r,q*cosf(A)*ap),mu(u,q*sinf(A)*ap));V pf=ad(e,mu(d,fo));o=ad(e,of);d=no(su(pf,o));
   float T;V N;int pt;int i=trace(o,d,&T,&N,&pt,-1);V L;if(i)L=shadeG(ad(o,mu(d,T)),N,d,i-1,pt,0);else if(d.y<-1e-4f){V p=ad(o,mu(d,-o.y/d.y));p.y=0;L=tbl(p,d,0);float ds=-o.y/d.y;float fg=1-expf(-fmaxf(0,ds-1.5f)*.55f);L=ad(mu(L,1-fg),mu(v(.004f,.007f,.011f),fg*amb));}else L=mu(v(.004f,.007f,.011f),amb);
   L=mu(L,ex);float m=1/(1+fmaxf(L.x,fmaxf(L.y,L.z))*.22f);a=ad(a,mu(L,m));}
  a=mu(a,1.f/S);float M=1/fmaxf(.03f,1-.22f*fmaxf(a.x,fmaxf(a.y,a.z)));a=mu(a,M);float*q=&a.x;for(int k=0;k<3;k++){float z=q[k];z=(z*(2.51f*z+.03f))/(z*(2.43f*z+.59f)+.14f);z=z<0?0:z>1?1:z;O[(y*W+x)*3+k]=(unsigned char)(powf(z,1/2.2f)*255+.5f);}}
 fwrite(O,1,W*H*3,stdout);fflush(stdout);}
 return 0;}
