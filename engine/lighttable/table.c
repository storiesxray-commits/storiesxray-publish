/* xr066 world A, "The light table": glass marbles (one = one person) between two backlit photos on black satin glass.
   gcc -O3 -march=native -ffast-math -fopenmp table.c -o table -lm
   table W H photos.rgb(1024x2048, roar then sad, sRGB) < frames > rgb24
   frame (binary float32): [t, cam3, aim3, vfov, aperture, focus, camvel3, roar, sad, keyx, spp, N] then N x [x y z r, vx vy vz, qw qx qy qz, tint] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef struct{float x,y,z;}V;typedef unsigned char u8;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static inline V mixv(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}static inline float fr(float x){return x-floorf(x);}
static inline unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}static inline float hs(int a,int b,int c){return(hu(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
static float n2(float x,float y){int i=floorf(x),j=floorf(y);x-=i;y-=j;x=x*x*(3-2*x);y=y*y*(3-2*y);float a=hs(i,j,7),b=hs(i+1,j,7),c=hs(i,j+1,7),d=hs(i+1,j+1,7);return a+(b-a)*x+(c-a)*y+(a-b-c+d)*x*y;}
#define MX 96
#define PH 12.f          /* half side of a plate */
#define FW .42f          /* steel frame */
#define PC 18.f          /* |z| of the plate centres */
typedef struct{float x[MX],y[MX],z[MX],r[MX];}Sp;                     /* structure of arrays, one per shutter sample */
static int N;static float M[MX][12];static float*TX;static float LV[2],KX,T,SB=1,KG=1;static __thread int INM=0;static V BUB[MX][3];static float BR[MX][3];
static V tex(int k,float u,float w){float x=cl(u,0,1)*1022.f,y=cl(1-w,0,1)*1022.f;int i=x,j=y;x-=i;y-=j;float*p=TX+((k*1024+j)*1024+i)*3;V o;float*q=(float*)&o;for(int c=0;c<3;c++)q[c]=(p[c]*(1-x)+p[3+c]*x)*(1-y)+(p[3072+c]*(1-x)+p[3075+c]*x)*y;return o;}
static V env(V o,V d){ /* one big soft key on the left, one weak strip on the right, graphite-blue gradient */
  V c=mul(v(.0050f,.0076f,.0105f),.35f+.9f*cl(d.y,0,1));
  V kc=v(KX,60,30),n=nrm(mul(kc,-1)),a=nrm(crs(v(0,1,0),n)),b=crs(n,a);float q=dot(d,n);if(q<-1e-3f){float t=dot(sub(kc,o),n)/q;if(t>0){V p=sub(add(o,mul(d,t)),kc);float x=fabsf(dot(p,a)),y=fabsf(dot(p,b));float k=ss(33,24,x)*ss(14,9,y);c=add(c,mul(v(.62f,.72f,.80f),k*(INM?.95f:KG)));}}
  {float u2=ss(.62f,.96f,d.y)*ss(.55f,.25f,fabsf(d.x-.18f));c=add(c,mul(v(.105f,.125f,.140f),u2*(INM?1.f:.10f)));}float s=ss(.10f,.02f,fabsf(d.x*.62f-d.z*.30f-.52f))*ss(.10f,.35f,d.y)*ss(.95f,.7f,d.y);return add(c,mul(v(.20f,.17f,.13f),s*.55f));}
static inline int hit(const Sp*S,V o,V d,float*tb){float T0[MX];for(int i=0;i<N;i++){float x=S->x[i]-o.x,y=S->y[i]-o.y,z=S->z[i]-o.z;float b=x*d.x+y*d.y+z*d.z,h=b*b-(x*x+y*y+z*z)+S->r[i]*S->r[i];float t=b-sqrtf(h>0?h:0);T0[i]=(h>0&&t>1e-3f)?t:1e9f;}float t=*tb;int id=-1;for(int i=0;i<N;i++)if(T0[i]<t){t=T0[i];id=i;}*tb=t;return id;}
static V plane(const Sp*S,V p,V d,int dep,unsigned h);
static V trace(const Sp*S,V o,V d,int dep,unsigned h);
static V beyond(const Sp*S,V o,V d,int dep,unsigned h){ /* what a ray sees when it leaves a marble */ if(dep>0)return trace(S,o,d,dep,h);if(d.y<-1e-4f)return plane(S,add(o,mul(d,-o.y/d.y)),d,0,h);return env(o,d);}
static V marble_(const Sp*S,int i,V o,V d,float t,int dep,unsigned h);static V marble(const Sp*S,int i,V o,V d,float t,int dep,unsigned h){int k=INM;INM=1;V c=marble_(S,i,o,d,t,dep,h);INM=k;return c;}static V marble_(const Sp*S,int i,V o,V d,float t,int dep,unsigned h){V c=v(S->x[i],S->y[i],S->z[i]);float r=S->r[i];V p=add(o,mul(d,t)),n=mul(sub(p,c),1/r);float co=-dot(d,n);const float e=1/1.52f;float F=.0426f+.9574f*powf(1-cl(co,0,1),5);
  V rd=add(d,mul(n,2*co));V R=rd.y<-1e-3f?plane(S,add(p,mul(rd,-p.y/rd.y)),rd,0,h):env(p,rd);
  float k=1-e*e*(1-co*co);V a=nrm(add(mul(d,e),mul(n,e*co-sqrtf(k))));float L=-2*dot(a,sub(p,c));V q=add(p,mul(a,L)),m=mul(sub(c,q),1/r);co=-dot(a,m);float k2=1-1.52f*1.52f*(1-co*co);V out=k2>0?nrm(add(mul(a,1.52f),mul(m,1.52f*co-sqrtf(k2)))):add(a,mul(m,2*co));
  V B=beyond(S,add(q,mul(out,2e-3f)),out,dep-1,h);V tint=M[i][11]>.5f?v(.72f,1.f,.95f):v(.965f,.985f,.98f);B=had(B,tint);
  for(int g=0;g<3;g++){V b=add(c,mul(BUB[i][g],r));V w=sub(b,p);float s=dot(w,a);V nn=sub(add(p,mul(a,s)),b);float dd=sqrtf(dot(nn,nn)),R0=BR[i][g]*r;if(s>0&&dd<R0){float u=dd/R0;V bn=nrm(sub(mul(nn,1/R0),mul(a,sqrtf(1-u*u))));V br=sub(a,mul(bn,2*dot(a,bn)));V g2=br.y<0?plane(S,add(b,mul(br,-b.y/fminf(br.y,-.02f))),br,0,h):env(b,br);B=mixv(B,mul(g2,1.25f),.35f+.6f*u*u);}}
  return add(mul(B,1-F),mul(R,F));}
static V plane(const Sp*S,V p,V d,int dep,unsigned h){int k=p.z>0?0:1;float X=fabsf(p.x),Z=fabsf(fabsf(p.z)-PC),m=fmaxf(X,Z);V c;
  if(m<PH){float u=p.x/(2*PH)+.5f,w=(p.z-(k?-PC:PC))/(2*PH)+.5f;c=mul(tex(k,u,w),LV[k]);float ed=ss(PH,PH-.5f,m);c=mul(c,.55f+.45f*ed);}
  else if(m<PH+FW){float s=(m-PH)/FW;float br=X>Z?n2(p.z*3,p.x*90):n2(p.x*3,p.z*90);V n=nrm(v(X>Z?(p.x>0?1:-1)*(s-.5f)*1.1f:0,1,X>Z?0:(p.z>0?1:-1)*((fabsf(p.z)>PC?1:-1)*(s-.5f)*1.1f)));V r=sub(d,mul(n,2*dot(d,n)));r.y=fabsf(r.y);c=add(mul(env(p,r),.55f*(.75f+.5f*br)),mul(v(.045f,.050f,.052f),(1-s)*LV[k]*(.7f+.6f*br)));c=add(c,v(.0035f,.004f,.0045f));}
  else{ /* satin black glass: tiny diffuse glow near the plates, scratches, dust */
    float g=0;for(int q=0;q<2;q++){float zc=q?-PC:PC,dx=fmaxf(fabsf(p.x)-PH,0),dz=fmaxf(fabsf(p.z-zc)-PH,0);g+=LV[q]*expf(-sqrtf(dx*dx+dz*dz)*.30f);}
    c=add(v(.0022f,.0030f,.0040f),mul(v(.0125f,.0128f,.0122f),g));float ds=n2(p.x*19,p.z*19);if(hs((int)floorf(p.x*26),(int)floorf(p.z*26),3)>.9965f)c=add(c,mul(v(.05f,.055f,.06f),g*ds));}
  /* contact shadows and caustics of the marbles */
  if(m>=PH){float ao=1;V cs=v(0,0,0);for(int i=0;i<N;i++){float dx=p.x-S->x[i],dz=p.z-S->z[i],r=S->r[i],d2=(dx*dx+dz*dz)/(r*r);if(d2>9||S->y[i]>r*1.6f)continue;ao*=1-.72f*expf(-d2*2.6f);
      float zc=S->z[i]>0?PC:-PC,ex=0,ez=(S->z[i]>zc?1.f:-1.f);if(fabsf(S->z[i])<PH-6+.5f)ez=S->z[i]>0?-1:1;if(fabsf(S->x[i])>PH){ex=S->x[i]>0?1:-1;ez*=.25f;}float cx=dx/r-ex*.62f,cz=dz/r-ez*.62f;float q=expf(-(cx*cx+cz*cz)*4.2f);int kk=S->z[i]>0?0:1;float ex2=fmaxf(fabsf(S->x[i])-PH,0),ez2=fmaxf(fabsf(S->z[i]-zc)-PH,0),fa=expf(-sqrtf(ex2*ex2+ez2*ez2)*.17f);cs=add(cs,mul(v(.98f,1.0f,.97f),(.50f*q+.085f*expf(-d2*1.5f))*fa*LV[kk]));}
    c=add(mul(c,ao),cs);}
  if(dep>0){float a1=hs(h,1,5)*6.2831f,rr=.030f*sqrtf(hs(h,2,9));float sc=(n2(p.x*2.2f+p.z*41,p.z*1.7f)-.5f)*.012f;V n=nrm(v(cosf(a1)*rr*(m<PH?.15f:1)+sc,1,sinf(a1)*rr*(m<PH?.15f:1)));V r=sub(d,mul(n,2*dot(d,n)));r.y=fabsf(r.y)+1e-4f;float F=.042f+.958f*powf(1-cl(-d.y,0,1),5);F*=m<PH?1:.95f;V o2=add(p,v(0,2e-3f,0));float tb=1e9f;int id=hit(S,o2,r,&tb);V R=id>=0?marble(S,id,o2,r,tb,0,h):env(o2,r);c=add(mul(c,1-F),mul(R,F));}
  return c;}
static V trace(const Sp*S,V o,V d,int dep,unsigned h){float tb=1e9f;int id=hit(S,o,d,&tb);if(d.y<-1e-5f){float t=-o.y/d.y;if(t<tb)return plane(S,add(o,mul(d,t)),d,dep,h);}if(id>=0)return marble(S,id,o,d,tb,dep,h);return env(o,d);}
static float tm(float x){return cl((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f),0,1);}
int main(int ac,char**av){int W=atoi(av[1]),H=atoi(av[2]);FILE*f=fopen(av[3],"rb");u8*tb=malloc(1024*2048*3);if(!f||fread(tb,3,1024*2048,f)!=1024*2048)return 1;TX=malloc(1024*2049*12);for(int i=0;i<1024*2048*3;i++)TX[i]=powf(tb[i]/255.f,2.2f);memcpy(TX+1024*2048*3,TX+1024*2047*3,1024*12);
  u8*img=malloc(W*H*3);float*A=malloc(W*H*12);int bw=W/8,bh=H/8;float*b1=malloc(bw*bh*12),*b2=malloc(bw*bh*12);float P[18];Sp*SS=aligned_alloc(64,sizeof(Sp)*16+64);
  while(fread(P,4,18,stdin)==18){T=P[0];int S=P[16];N=P[17];if(fread(M,48,N,stdin)!=(size_t)N)return 1;LV[0]=P[13];LV[1]=P[14];KX=P[15];KG=KX<-41?.18f:.85f;V cam=v(P[1],P[2],P[3]),aim=v(P[4],P[5],P[6]),cv=v(P[10],P[11],P[12]);
    for(int i=0;i<N;i++)for(int g=0;g<3;g++){V b=nrm(v(hs(i,g,1)-.5f,hs(i,g,2)-.5f,hs(i,g,3)-.5f));b=mul(b,.25f+.5f*hs(i,g,4));float w=M[i][7];V q=v(M[i][8],M[i][9],M[i][10]);V t=mul(crs(q,b),2);BUB[i][g]=add(add(b,mul(t,w)),crs(q,t));BR[i][g]=.035f+.045f*hs(i,g,6);}
    for(int s=0;s<16;s++){float q=((s+.5f)/16-.5f)*.5f/30;for(int i=0;i<MX;i++){int a=i<N;SS[s].x[i]=a?M[i][0]+M[i][4]*q:0;SS[s].y[i]=a?M[i][1]+M[i][5]*q:-99;SS[s].z[i]=a?M[i][2]+M[i][6]*q:0;SS[s].r[i]=a?M[i][3]:.01f;}}
    V w3=nrm(sub(aim,cam)),u=nrm(crs(v(0,1,0),w3)),up=crs(w3,u);float fo=1/tanf(P[7]*.5f*3.14159265f/180);
#pragma omp parallel for schedule(dynamic,6)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){V a=v(0,0,0);unsigned h0=hu(i*1973u+j*9277u+(unsigned)(T*300)*26699u);for(int s=0;s<S;s++){float r1=fr(s*.7548777f+(h0&1023)/1024.f),r2=fr(s*.5698403f+((h0>>10)&1023)/1024.f);int ts=((s*16)/S+(h0>>20)%(16/ (S<16?S:16)+0))&15;float q=((ts+.5f)/16-.5f)*.5f/30;float lr=sqrtf((s+fr((h0>>7)/1000.f))/S),la=6.2831853f*(s*.381966f+((h0>>5)&255)/256.f);float X=(2*(i+r1)-W)/H,Y=(H-2*(j+r2))/H;V d=add(add(mul(u,X),mul(up,Y)),mul(w3,fo));V fp=mul(d,P[9]/fo);V le=add(mul(u,cosf(la)*lr*P[8]),mul(up,sinf(la)*lr*P[8]));V c=trace(&SS[ts],add(add(cam,le),mul(cv,q)),nrm(sub(fp,le)),1,h0+s*7919u);a=add(a,v(fminf(c.x,3),fminf(c.y,3),fminf(c.z,3)));}float*q=A+(j*W+i)*3;q[0]=a.x/S;q[1]=a.y/S;q[2]=a.z/S;}
#pragma omp parallel for
    for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=0;y<8;y+=2)for(int x=0;x<8;x+=2)s+=fmaxf(A[((j*8+y)*W+i*8+x)*3+c]-.18f,0);b1[(j*bw+i)*3+c]=s/16;}
    for(int it=0;it<3;it++){int R=(3+it*4)*W/1080+1;
#pragma omp parallel for
      for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int x=-R;x<=R;x++)s+=b1[(j*bw+(int)cl(i+x,0,bw-1))*3+c];b2[(j*bw+i)*3+c]=s/(2*R+1);}
#pragma omp parallel for
      for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=-R;y<=R;y++)s+=b2[((int)cl(j+y,0,bh-1)*bw+i)*3+c];b1[(j*bw+i)*3+c]=s/(2*R+1);}}
#pragma omp parallel for
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){float fx=cl((i+.5f)/8-.5f,0,bw-1.01f),fy=cl((j+.5f)/8-.5f,0,bh-1.01f);int ix=fx,iy=fy;fx-=ix;fy-=iy;for(int c=0;c<3;c++){float*q=b1+(iy*bw+ix)*3+c;float bl=(q[0]*(1-fx)+q[3]*fx)*(1-fy)+(q[bw*3]*(1-fx)+q[bw*3+3]*fx)*fy;float y=powf(tm((A[(j*W+i)*3+c]+bl*.30f)*1.25f),1/2.2f)*255+(hs(i,j,(int)(T*60))-.5f)*3.0f;img[(j*W+i)*3+c]=cl(y+.5f,0,255);}}
    fwrite(img,3,W*H,stdout);fflush(stdout);}return 0;}
