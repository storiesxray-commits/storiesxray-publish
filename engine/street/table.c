/* World B of xr064: 100 phones on an oak table, one phone = one percent. gcc -O3 -march=native -ffast-math -fopenmp table.c -o table -lm
   table W H SPP atlas.ppm(n tiles of 384x832 side by side) < frames > rgb24
   frame: t cam3 aim3 fov lens focus sh3 | then 100 x: a b mix bright line */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <omp.h>
typedef struct{float x,y,z;}V;typedef unsigned char u8;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)));}static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static inline V mixv(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}static inline float fr(float x){return x-floorf(x);}
static inline unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}static inline float hs(int a,int b,int c){return(hu(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
static float n2(float x,float y){int i=floorf(x),j=floorf(y);x-=i;y-=j;x=x*x*(3-2*x);y=y*y*(3-2*y);float a=hs(i,j,7),b=hs(i+1,j,7),c=hs(i,j+1,7),d=hs(i+1,j+1,7);return a+(b-a)*x+(c-a)*y+(a-b-c+d)*x*y;}static float fbm(float x,float y,int o){float a=.5f,s=0;for(int i=0;i<o;i++){s+=a*n2(x,y);x=x*2.03f+3.1f;y=y*2.03f+1.7f;a*=.5f;}return s;}
#define PX .112f
#define PZ .192f
#define HX .0365f
#define HZ .0770f
#define TK .0085f
#define RC .0105f
#define TX0 (-.66f)
#define TX1 .66f
#define TZ0 (-.13f)
#define TZ1 2.03f
typedef struct{int a,b;float m,br,ln;V c;}Ph;static Ph Q[100];static u8*AT;static int NT;static V avg[16];static float T;
static V tile(int k,float u,float w){float x=cl(u,0,1)*382.f,y=cl(1-w,0,1)*830.f;int i=x,j=y;x-=i;y-=j;float o[3];for(int c=0;c<3;c++){u8*p=AT+(j*NT*384+k*384+i)*3+c;float q=(p[0]*(1-x)+p[3]*x)*(1-y)+(p[NT*1152]*(1-x)+p[NT*1152+3]*x)*y;q/=255;o[c]=q*q;}return v(o[0],o[1],o[2]);}
static void ctr(int i,float*x,float*z,float*r){int c=i%10,q=i/10;*x=(c-4.5f)*PX+(hs(i,1,5)-.5f)*.012f;*z=.09f+q*PZ+(hs(i,2,5)-.5f)*.016f;*r=(hs(i,3,5)-.5f)*.10f;}
static float rr(float x,float z){float a=fabsf(x)-HX+RC,b=fabsf(z)-HZ+RC;float p=fmaxf(a,0),q=fmaxf(b,0);return sqrtf(p*p+q*q)+fminf(fmaxf(a,b),0)-RC;}
static float CX[100],CZ[100],CR[100],CC[100],CS[100];
static V env(V d){float s=ss(.75f,.98f,d.y);V c=mul(v(.030f,.038f,.055f),.16f+.84f*cl(d.y*1.4f,0,1));float w=ss(.10f,.0f,fabsf(d.x*.8f+d.z*.2f-.28f))*ss(.35f,.6f,d.y);return add(c,add(mul(v(.10f,.12f,.16f),w),mul(v(.02f,.02f,.03f),s)));}
static V wood(V p){float pl=floorf(p.x/.22f+3);float gx=p.x*1.f+pl*7,gz=p.z;float g=fbm(gx*70+fbm(gx*6,gz*1.6f,3)*9,gz*3.5f+pl*3,4),r=fr(gx*9+fbm(gx*4,gz*1.1f+pl,3)*5);float f=n2(gx*420,gz*16);V c=mixv(v(.115f,.058f,.030f),v(.30f,.170f,.088f),cl(.25f+.6f*g+.25f*r*(1-r)*4-.2f*f,0,1));float j=fabsf(fr(p.x/.22f+3)-.0f);j=fminf(j,1-j)*.22f;return mul(c,(.75f+.35f*hs(pl,2,3))*(.35f+.65f*ss(.0005f,.0022f,j)));}
static V trace(V o,V d,int dep);
static V shadePhone(V p,V d,int i,int top,V n,int dep){Ph*q=&Q[i];V c;if(top){float x=p.x-CX[i],z=p.z-CZ[i];float a=x*CC[i]+z*CS[i],b=-x*CS[i]+z*CC[i];float s=rr(a,b);V e=v(0,0,0);if(s<-.0028f){float u=(a+HX-.0028f)/(2*HX-.0056f),w=(b+HZ-.0028f)/(2*HZ-.0056f);e=mixv(tile(q->a,u,w),tile(q->b,u,w),q->m);if(q->ln>=0){float yy=fabsf(w-.17f),L=.10f+.80f*q->ln;float on=(u>.10f&&u<L&&yy<.0075f)?1:0,tr=(u>.10f&&u<.90f&&yy<.0075f)?.10f:0;float kn=(u-L)*(u-L)*.225f+(w-.17f)*(w-.17f);on=fmaxf(on,ss(.00036f,.00022f,kn));e=mixv(e,v(1,1,1),fmaxf(on,tr));}e=mul(e,q->br*1.25f);}
    float ed=ss(-.0014f,-.0002f,s);n=nrm(v((a>0?1:-1)*ed*.6f*CC[i],1,(b>0?1:-1)*ed*.35f));V r=sub(d,mul(n,2*dot(d,n)));r.y=fabsf(r.y);float F=.045f+.955f*powf(1-cl(-dot(d,n),0,1),5);V rf=dep>0?trace(add(p,v(0,.0004f,0)),r,0):env(r);c=add(v(.0035f,.004f,.005f),e);c=add(mul(c,1-F),mul(rf,F));if(s>-.0011f)c=add(c,mul(env(r),.8f));return c;}
  /* metal side */ V E=v(.02f,.024f,.034f);for(int g=-1;g<=1;g++)for(int h=-1;h<=1;h++){int cc=i%10+g,qq=i/10+h;if(cc<0||cc>9||qq<0||qq>9||(!g&&!h))continue;int k=qq*10+cc;V l=v(CX[k]-p.x,TK-p.y+.004f,CZ[k]-p.z);float d2=dot(l,l);E=add(E,mul(Q[k].c,.0016f*Q[k].br*cl(dot(n,mul(l,1/sqrtf(d2)))+.2f,0,1)/d2));}V r=sub(d,mul(n,2*dot(d,n)));return add(mul(E,.35f),mul(env(r),.5f));}
static int phones(V o,V d,float*tb,int*id,int*top,V*n){ /* inside the slab 0..TK */ float t0,t1;if(d.y<-1e-6f){t0=(TK-o.y)/d.y;t1=-o.y/d.y;}else if(d.y>1e-6f){t0=-o.y/d.y;t1=(TK-o.y)/d.y;}else return 0;if(t0<0)t0=0;if(t1<=t0||t0>*tb)return 0;t1=fminf(t1,t0+4);float t=t0;int first=1;float L=sqrtf(d.x*d.x+d.z*d.z);for(int s=0;s<70;s++){V p=add(o,mul(d,t));int c=(int)floorf(p.x/PX+5),q=(int)floorf((p.z-.09f)/PZ+.5f);float best=1e9;int bi=-1;float ux=p.x/PX+5-c-.5f,uz=(p.z-.09f)/PZ-q;for(int g=(ux<0?-1:0);g<=(ux<0?0:1);g++)for(int h=(uz<0?-1:0);h<=(uz<0?0:1);h++){int cc=c+g,qq=q+h;if(cc<0||cc>9||qq<0||qq>9)continue;int k=qq*10+cc;float x=p.x-CX[k],z=p.z-CZ[k];float a=x*CC[k]+z*CS[k],b=-x*CS[k]+z*CC[k];float e=rr(a,b);if(e<best){best=e;bi=k;}}
    if(bi<0)best=.05f;else best=fminf(best,.05f);if(best<.00012f){*tb=t;*id=bi;*top=first&&d.y<0&&o.y>TK;if(!*top){float e=.0003f;float x=p.x-CX[bi],z=p.z-CZ[bi];float a=x*CC[bi]+z*CS[bi],b=-x*CS[bi]+z*CC[bi];float s0=rr(a,b),gx=(rr(a+e,b)-s0),gz=(rr(a,b+e)-s0);V m=nrm(v(gx*CC[bi]-gz*CS[bi],1e-6f,gx*CS[bi]+gz*CC[bi]));float hy=p.y/TK*2-1;m.y=hy*fabsf(hy)*.9f;*n=nrm(m);}return 1;}
    t+=fmaxf(best,.0001f)/fmaxf(L,1e-4f)*.98f;first=0;if(t>t1)return 0;}return 0;}
static V trace(V o,V d,int dep){float t=1e9;int id=0,top=0;V n=v(0,1,0);if(phones(o,d,&t,&id,&top,&n))return shadePhone(add(o,mul(d,t)),d,id,top,n,dep);
  if(d.y>-1e-6f)return env(d);t=-o.y/d.y;V p=add(o,mul(d,t));if(p.x<TX0||p.x>TX1||p.z<TZ0||p.z>TZ1){float a=fmaxf(fmaxf(TX0-p.x,p.x-TX1),fmaxf(TZ0-p.z,p.z-TZ1));return mul(v(.010f,.012f,.017f),.4f+.6f*expf(-a*2));}
  V al=wood(p);V E=v(.050f,.058f,.080f);float ao=1;int c0=(int)floorf(p.x/PX+5),q0=(int)floorf((p.z-.09f)/PZ+.5f);for(int g=-3;g<=3;g++)for(int h=-2;h<=2;h++){int cc=c0+g,qq=q0+h;if(cc<0||cc>9||qq<0||qq>9)continue;int k=qq*10+cc;float x=p.x-CX[k],z=p.z-CZ[k];float a=x*CC[k]+z*CS[k],b=-x*CS[k]+z*CC[k];float s=fmaxf(rr(a,b),0);if(s<.022f)ao*=1-.55f*expf(-s*260);float d2=x*x+z*z*.6f+.0022f;E=add(E,mul(Q[k].c,Q[k].br*.00125f/d2*ss(0,.012f,s)));}
  V c=had(al,mul(E,ao));if(dep>0){V nn=nrm(v((n2(p.x*260,p.z*30)-.5f)*.05f,1,(n2(p.x*90,p.z*60)-.5f)*.035f));V r=sub(d,mul(nn,2*dot(d,nn)));r.y=fabsf(r.y)+.001f;float F=.035f+.75f*powf(1-cl(-d.y,0,1),5);c=add(c,mul(trace(add(p,v(0,.0002f,0)),r,0),F));}
  float ed=fminf(fminf(p.x-TX0,TX1-p.x),fminf(p.z-TZ0,TZ1-p.z));return mul(c,.3f+.7f*ss(0,.012f,ed));}
static float tm(float x){return cl((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f),0,1);}
int main(int ac,char**av){int W=atoi(av[1]),H=atoi(av[2]),S=atoi(av[3]);FILE*f=fopen(av[4],"rb");int w,h;if(!f||fscanf(f,"P6 %d %d 255",&w,&h)!=2)return 1;fgetc(f);AT=malloc(w*h*3);if(fread(AT,3,w*h,f)!=(size_t)w*h)return 1;NT=w/384;for(int k=0;k<NT;k++){V s=v(0,0,0);for(int j=0;j<h;j+=8)for(int i=0;i<384;i+=8){u8*p=AT+(j*w+k*384+i)*3;s=add(s,v(p[0]*p[0]/65025.f,p[1]*p[1]/65025.f,p[2]*p[2]/65025.f));}avg[k]=mul(s,1.f/(48*104));}
  u8*img=malloc(W*H*3);float*A=malloc(W*H*12);float P[13];for(int i=0;i<100;i++){ctr(i,&CX[i],&CZ[i],&CR[i]);CC[i]=cosf(CR[i]);CS[i]=sinf(CR[i]);}
  while(1){for(int i=0;i<13;i++)if(scanf("%f",P+i)!=1)return 0;for(int i=0;i<100;i++){if(scanf("%d %d %f %f %f",&Q[i].a,&Q[i].b,&Q[i].m,&Q[i].br,&Q[i].ln)!=5)return 1;Q[i].c=mul(mixv(avg[Q[i].a],avg[Q[i].b],Q[i].m),1.25f);}
    T=P[0];V cam=v(P[1],P[2],P[3]),aim=v(P[4],P[5],P[6]),sh=v(P[10],P[11],P[12]);V w3=nrm(sub(aim,cam)),u=nrm(crs(v(0,1,0),w3)),up=crs(w3,u);float fo=1/tanf(P[7]*.5f);
#pragma omp parallel for schedule(dynamic,8)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){V a=v(0,0,0);unsigned h0=hu(i*1973u+j*9277u);for(int s=0;s<S;s++){float r1=fr(s*.7548777f+(h0&1023)/1024.f),r2=fr(s*.5698403f+((h0>>10)&1023)/1024.f),r3=(s+.5f)/S-.5f;float lr=sqrtf((s+fr((h0>>7)/1000.f))/S),la=6.2831853f*(s*.381966f+((h0>>5)&255)/256.f);float X=(2*(i+r1)-W)/H,Y=(H-2*(j+r2))/H;V d=add(add(mul(u,X),mul(up,Y)),mul(w3,fo));V fp=mul(d,P[9]/fo);V le=add(mul(u,cosf(la)*lr*P[8]),mul(up,sinf(la)*lr*P[8]));V c=trace(add(add(cam,le),mul(sh,r3)),nrm(sub(fp,le)),1);a=add(a,v(fminf(c.x,5),fminf(c.y,5),fminf(c.z,5)));}float*q=A+(j*W+i)*3;q[0]=a.x/S;q[1]=a.y/S;q[2]=a.z/S;}
    int bw=W/8,bh=H/8;static float*b1=0,*b2=0;if(!b1){b1=malloc(bw*bh*12);b2=malloc(bw*bh*12);}for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=0;y<8;y+=2)for(int x=0;x<8;x+=2)s+=fmaxf(A[((j*8+y)*W+i*8+x)*3+c]-.25f,0);b1[(j*bw+i)*3+c]=s/16;}
    for(int it=0;it<3;it++){int R=(3+it*4)*W/1080+1;for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int x=-R;x<=R;x++)s+=b1[(j*bw+(int)cl(i+x,0,bw-1))*3+c];b2[(j*bw+i)*3+c]=s/(2*R+1);}for(int j=0;j<bh;j++)for(int i=0;i<bw;i++)for(int c=0;c<3;c++){float s=0;for(int y=-R;y<=R;y++)s+=b2[((int)cl(j+y,0,bh-1)*bw+i)*3+c];b1[(j*bw+i)*3+c]=s/(2*R+1);}}
#pragma omp parallel for
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){float fx=cl((i+.5f)/8-.5f,0,bw-1.01f),fy=cl((j+.5f)/8-.5f,0,bh-1.01f);int ix=fx,iy=fy;fx-=ix;fy-=iy;for(int c=0;c<3;c++){float*q=b1+(iy*bw+ix)*3+c;float bl=(q[0]*(1-fx)+q[3]*fx)*(1-fy)+(q[bw*3]*(1-fx)+q[bw*3+3]*fx)*fy;float y=powf(tm((A[(j*W+i)*3+c]+bl*.45f)*1.3f),1/2.2f)*255+hs(i,j,c+(int)(T*60))-.5f;img[(j*W+i)*3+c]=cl(y+.5f,0,255);}}
    fwrite(img,3,W*H,stdout);fflush(stdout);}}
