// tearsea: a real room taken over by a sea of tears. The take is the backdrop at its true distance; the water in front of it is ours:
// wave field with exact slopes, Fresnel reflection of the room, refraction into the sunk duvet and the floor, caustics from the real curvature, paper hearts, hanging tears that are lenses.
// stdin: per frame  float P[NP], then nh*8 floats (hearts), nd*5 floats (tears), nr*4 floats (rings), then plate RGB8 1920x1080, then wood RGB8 1024x1024 once at the start.  stdout: RGB8 W x H
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <omp.h>
#define PW 1920
#define PH 1080
#define EX 900   // rows of wall above the take
#define NP 40
typedef struct{float x,y,z;}v3;
static inline v3 V(float x,float y,float z){v3 r={x,y,z};return r;} static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v3 mul(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline v3 nrm(v3 a){return mul(a,1.f/sqrtf(dot(a,a)));} static inline v3 mix(v3 a,v3 b,float t){return add(mul(a,1-t),mul(b,t));} static inline v3 had(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static float *plate; static float LUTs[256]; static unsigned char *raw,*wood,*mat; static float hsh(float x); static float woodl[256];
static v3 px(float x,float y){ x=cl(x,0,PW-1.01f);y=cl(y,-EX,PH-1.01f);int i=x,j=(int)floorf(y);float a=x-i,b=y-j;float*p=plate+3*((long)j*PW+i),*q=p+3*PW;v3 r;r.x=(p[0]*(1-a)+p[3]*a)*(1-b)+(q[0]*(1-a)+q[3]*a)*b;r.y=(p[1]*(1-a)+p[4]*a)*(1-b)+(q[1]*(1-a)+q[4]*a)*b;r.z=(p[2]*(1-a)+p[5]*a)*(1-b)+(q[2]*(1-a)+q[5]*a)*b;return r; }
static float al(float x,float y){ if(y<0)y=0; if(x<0||x>PW-1.01f||y>PH-1.01f)return 0; int i=x,j=y;float a=x-i,b=y-j;unsigned char*p=mat+j*PW+i;return ((p[0]*(1-a)+p[1]*a)*(1-b)+(p[PW]*(1-a)+p[PW+1]*a)*b)/255.f; }
static v3 wd(float u,float v){ int i=((int)floorf(u*1024))&1023,j=((int)floorf(v*1024))&1023;unsigned char*p=wood+3*(j*1024+i);return V(woodl[p[0]],woodl[p[1]],woodl[p[2]]); }
#define NW 44
static float kx[NW],kz[NW],om[NW],am[NW],ph[NW],wl[NW];
static float T,AMP; static int nh,nd,nr; static float *He,*Dr,*Ri;
static float phT[NW],a1_[NW],akx[NW],akz[NW],axx[NW],azz[NW],axz[NW];   // per frame
static float field(float x,float z,float lod,float*sx,float*sz,float*hxx,float*hzz,float*hxz){ float h=0,a=0,b=0,c=0,d=0,e=0; const float il=1.f/(lod*2.2f+1e-6f); int i0=0; while(i0<NW&&wl[i0]*il<=.6f)i0++; i0&=~7;
  #pragma omp simd reduction(+:h,a,b,c,d,e)
  for(int i=i0;i<NW;i++){ float w=wl[i]*il-.6f; w=w<0?0:w; w=w>1?1:w; float q=(kx[i]*x+kz[i]*z+phT[i])*.15915494f; q-=__builtin_floorf(q+.5f); float y=q*q;   // sin, cos of 2 pi q, |q|<=.5
    float s=q*(6.2831847f+y*(-41.341675f+y*(81.605249f+y*(-76.704860f+y*(42.052895f+y*(-14.812535f+y*3.2f)))))), k=1.f+y*(-19.739209f+y*(64.939394f+y*(-85.456681f+y*(60.242641f+y*(-26.401318f+y*(7.8063121f-y*1.45f))))));
    h+=w*a1_[i]*s;a+=w*k*akx[i];b+=w*k*akz[i];c-=w*s*axx[i];d-=w*s*azz[i];e-=w*s*axz[i]; }
  for(int i=0;i<nr;i++){ float*r=Ri+4*i,dx=x-r[0],dz=z-r[1],R=sqrtf(dx*dx+dz*dz)+1e-5f,c0=.42f*r[2],u=(R-c0)/.035f; if(r[2]<=0||fabsf(u)>3.4f)continue; float g=r[3]*expf(-u*u*.35f-r[2]*1.6f)*cl(R/.03f,0,1),k=150.f,s=sinf(k*(R-c0)),q=cosf(k*(R-c0)); float D=g*(k*q-.7f*u/.035f*s); h+=g*s;a+=D*dx/R;b+=D*dz/R;c-=g*s*k*k*.5f;d-=g*s*k*k*.5f; }
  *sx=a;*sz=b;*hxx=c;*hzz=d;*hxz=e;return h; }
static float caus(float x,float z,float D,float lod){ float a,b,c,d,e;field(x,z,lod,&a,&b,&c,&d,&e);float n=D*.25f;float J=(1+n*c)*(1+n*d)-n*n*e*e;return cl(1.f/(fabsf(J)+.30f),0,2.9f); }
static float f,cxp,yh,hcam,zl0,ybase,lightv,wx0,cool; 
static float line(float x){ // where the water meets the bed, in plate pixels
  float u=(x-960)/500; return ybase+34*sinf(u*2.9f+.9f)+17*sinf(u*6.1f+2.3f)+8*sinf(u*12.7f+.4f)+4*sinf(u*27.f+T*.5f); }
static v3 room(float X,float Y); static float YLAND; static v3 falls3(v3 b,float X,float Y,float yl,int which); static v3 falls(v3 b,float X,float Y,float yl){ return falls3(b,X,Y,yl,3); }
static float yl0(float X);
static v3 roomrefl(v3 o,v3 r){ // what a reflected ray meets: first the two of them, then the wall
  if(r.z<=1e-3f) return V(.16f,.15f,.14f); float zp=.91f*f*hcam/(ybase-yh); 
  float a=0; v3 pc=V(0,0,0); if(o.z<zp-.02f){ float t=(zp-o.z)/r.z; v3 p=add(o,mul(r,t)); float X=cxp+f*p.x/p.z,Y=yh-f*p.y/p.z; if(Y>0&&Y<ybase-6){ a=al(X,Y); if(a>0)pc=px(X,Y); } }
  if(a>.98f)return pc; float t=(3.25f-o.z)/r.z; v3 p=add(o,mul(r,t)); float X=cxp+f*p.x/p.z,Y=yh-f*p.y/p.z; Y=fminf(Y,745); v3 c=falls(room(X,Y),X,Y,745); return mix(c,pc,a); }
static float heartsdf(float x,float y){ x=fabsf(x); if(y+x>1.f){float a=x-.25f,b=y-.75f;return sqrtf(a*a+b*b)-.3535f;} float a=x*x+(y-1)*(y-1),m=fmaxf(x+y,0)*.5f,b=(x-m)*(x-m)+(y-m)*(y-m); return sqrtf(fminf(a,b))*(x-y>0?1:-1); }
static v3 water(float X,float Y,float zlim,float*alpha){ // plate-pixel ray X,Y
  v3 d=V((X-cxp)/f,-(Y-yh)/f,1); float z=fminf(hcam/(-d.y),3.25f),x=d.x*z,lod=z/f*2.2f+z*z*.0022f+.006f,sx,sz,a,b,c,hh=0; if(z>9)z=9;
  for(int i=0;i<2;i++){ hh=field(x,z,lod,&sx,&sz,&a,&b,&c); z=(hcam-hh)/(-d.y); x=d.x*z; }
  v3 n=nrm(V(-sx,1,-sz)),D=nrm(d),o=V(x,-hcam+hh,z); float cs=cl(-dot(n,D),.02f,1),F=cl(.045f+1.35f*powf(1-cs,3.5f),0,.94f); v3 r=add(D,mul(n,2*cs)); if(r.y<.01f)r.y=.01f; v3 R=roomrefl(o,nrm(r));
  // under the surface
  float eta=1/1.333f,k=1-eta*eta*(1-cs*cs); v3 t=add(mul(D,eta),mul(n,eta*cs-sqrtf(k))); 
  float ll=line(X); float zl=f*hcam/(ll-yh); float into=fmaxf(zl-z,0);          // how far in front of the bed's waterline we are (m)
  float dep=into*.55f; float L=dep/fmaxf(-t.y,.2f); 
  float Xd=X+(-sx)*fminf(dep,.16f)*560,Yd=Y+(-sz)*fminf(dep,.16f)*430; float am2=al(Xd,cl(Yd,0,1000)); float go=fmaxf(1-ss(.15f,.9f,am2),ss(.05f,.34f,into+.05f*sinf(X*.013f))); if(Y<ll-60)go=1; if(Y>1000)go=fmaxf(go,ss(1000,1030,Y)); v3 bed=V(0,0,0); if(go<.999f){ bed=px(Xd,cl(Yd,0,1024)); float ca=caus(x+dep*.3f,z,.12f+dep*1.8f,lod+.020f); bed=mul(bed,.55f+.55f*ca*lightv); }
  v3 ab=V(expf(-L*5.4f),expf(-L*1.75f),expf(-L*1.35f));
  float fl=.95f,tl=fl/fmaxf(-t.y,.2f); v3 q=add(o,mul(t,tl)); float cf=.85f; v3 wo=mul(wd(q.x*.62f+.1f,q.z*.62f),(.50f+.62f*cf)*lightv); v3 af=V(expf(-tl*2.6f),expf(-tl*1.15f),expf(-tl*.95f)); v3 sea=V(.006f,.098f,.142f); sea=mul(sea,(.40f+.62f*lightv*(.86f+.14f*cf))*(1.35f-.75f*ss(960,1980,Y)));
  v3 deep=add(had(wo,af),had(sea,V(1-af.x,1-af.y,1-af.z)));
  v3 sh=add(had(bed,ab),had(mul(sea,1.6f),V(1-ab.x,1-ab.y,1-ab.z))); v3 U=mix(sh,deep,go);
  // paper hearts, a hair above the surface
  v3 C=add(mul(U,1-F),mul(R,F));
  for(int i=0;i<nh;i++){ float*h=He+8*i,s=h[2]; float dx=x-h[0],dz=z-h[1]; if(dx*dx+dz*dz>s*s*2.2f)continue; float co=cosf(h[3]),si=sinf(h[3]),u=(dx*co+dz*si)/s,v=(-dx*si+dz*co)/s+.55f; float sd=heartsdf(u,v)*s, aa=z/f*1.1f+1e-4f; float sh2=ss(.012f,-.004f,heartsdf(u-.10f/ (1+0*s),v+.07f)*s); C=mul(C,1-.45f*sh2);
    float in=ss(aa,-aa,sd); if(in<=0){ float me=expf(-sd*sd/(.0022f*.0022f)); C=add(C,mul(V(.9f,.95f,1),me*.10f*lightv)); continue; }
    v3 nn=nrm(V(-sx*.8f-(u>0?.20f:-.20f)*h[5],1,-sz*.8f+.10f*(v-.5f))); float df=cl(dot(nn,nrm(V(-.42f,.80f,.30f))),0,1); float fold=1-.22f*expf(-u*u/.0012f); v3 re=mul(V(.66f,.012f,.038f),(.16f+1.10f*df*lightv)*fold*h[4]); v3 rr=add(D,mul(nn,-2*dot(nn,D))); if(rr.y<.02f)rr.y=.02f; re=add(re,mul(roomrefl(o,nrm(rr)),.035f)); C=mix(C,re,in); }
  *alpha=1; return C; }
static unsigned char *face; static float Bx,By,Br,Brot,Son,St,Sfall; static float latex[3]={.93f,.62f,.10f};
static float hsh(float x){ x=sinf(x*127.1f)*43758.55f; return x-floorf(x); } static float HT[4097];
static inline float ns(float x){ float i=__builtin_floorf(x),f=x-i;f=f*f*(3-2*f);int k=((int)i)&4095;return HT[k]+(HT[k+1]-HT[k])*f; } static inline float n2(float x,float y){ float i=__builtin_floorf(y),f=y-i;f=f*f*(3-2*f);return ns(x+i*17.3f)*(1-f)+ns(x+(i+1)*17.3f)*f; }
#define ND 46
static float Dp[2][ND][8];   // drops of the splash: where they are this frame
static void drops(float yl0_){ for(int k=0;k<2;k++){ float sz=k?1.75f:1,yl=k?YLAND:yl0_,sd=k?1:-1,x0=Bx+sd*.345f*Br*cosf(Brot)+.135f*Br*sinf(Brot)+sd*Br*.12f+4*sinf(yl*.010f-St*2.2f+k*2)+(sz>1?Br*.10f:0),y0=yl+(sz>1?-8:16+k*12);
  for(int i=0;i<ND;i++){ float h1=hsh(i*3.1f+k*50),h2=hsh(i*5.7f+k*31+1),h3=hsh(i*7.3f+2+k),per=.46f+.20f*h3,ph=St/per+h1*7,n=floorf(ph),a=(ph-n)*per,r1=hsh(n*1.7f+i),r2=hsh(n*2.3f+i+4),vx=(r1-.5f)*330,vy=-(120+300*r2*r2),*d=Dp[k][i]; d[0]=x0+(h2-.5f)*46+vx*a;d[1]=y0-8+vy*a+.5f*1150*a*a;d[2]=vx*.012f;d[3]=(vy+1150*a)*.012f;d[4]=1.3f+2.5f*h3*h3;d[5]=d[1]>y0+10?0:1;d[6]=d[2]*d[2]+d[3]*d[3]+1e-3f;d[7]=d[4]+.5f*sqrtf(d[6])+1; } } }
static int balloon(float X,float Y,v3*c,float*al){ // latex with the drawn face; X,Y in plate pixels
  float co=cosf(Brot),si=sinf(Brot),x=(X-Bx)/Br,y=(Y-By)/Br,u=x*co+y*si,v=-x*si+y*co; if(fabsf(u)>1.3f||v<-1.2f||v>1.75f)return 0;
  float vv=v>0?v/1.20f:v; float w=v>0?1-.20f*vv*vv*vv:1; float uu=u/w,r2=uu*uu+vv*vv; 
  // knot
  if(v>1.16f&&v<1.33f&&fabsf(u)<.035f+.42f*(v-1.17f)*(v>1.20f)){ *c=mul(V(latex[0],latex[1],latex[2]),.55f+.35f*(u<0)); *al=1; return 1; }
  if(r2>1.03f)return 0; float rr=sqrtf(r2),aa=1.2f/Br; *al=ss(1+aa,1-aa,rr); float nz=sqrtf(fmaxf(1-r2,0)); v3 n=nrm(V(uu*co-vv*si,-(uu*si+vv*co),-nz*1.0f-.0001f));
  float a=asinf(cl(uu,-1,1))/1.5708f,b=asinf(cl(vv,-1,1))/1.5708f; float tu=.5f+a*.60f,tv=.47f+b*.60f; float I[4]={0,0,0,0}; if(tu>0&&tu<.998f&&tv>0&&tv<.998f){ float q=tu*1023,p=tv*1023;int i=q,j=p;float fx=q-i,fy=p-j;for(int k=0;k<4;k++){unsigned char*z=face+4*(j*1024+i);float A=z[k]*(1-fx)+z[4+k]*fx,B=z[4096+k]*(1-fx)+z[4100+k]*fx;I[k]=A*(1-fy)+B*fy;} }
  v3 base=V(latex[0],latex[1],latex[2]); float k=I[3]/255; v3 ink=V(powf(I[2]/255,2.2f),powf(I[1]/255,2.2f),powf(I[0]/255,2.2f)); base=mix(base,had(ink,V(1,.96f,.9f)),k*.985f);
  v3 L=nrm(V(-.55f,.62f,-.56f)); float df=dot(n,L)*.5f+.5f; df=df*df; float rim=powf(1-nz,1.7f); v3 lat=V(latex[0],latex[1],latex[2]),deepc=V(latex[0]*latex[0],latex[1]*latex[1],latex[2]*latex[2]);
  v3 o=mul(base,.16f+.74f*df); float thr=ss(-.35f,1.05f,.55f*uu+.75f*vv+.15f); o=add(o,mul(had(base,mix(lat,deepc,.35f)),thr*.30f)); o=mix(o,had(o,mul(deepc,1.25f)),rim*.62f);   // light through the skin, far side glows; the skin is deeper in colour at the edge
  float bnc=cl(-n.y,0,1); o=add(o,mul(V(.10f,.22f,.27f),bnc*bnc*.55f));
  for(int q=0;q<2;q++){ float cx=q?.34f:-.40f,cy=q?.60f:-.62f,wx_=q?.050f:.082f,wy_=q?.032f:.105f; float hx=(uu-cx+(q?-.3f:.34f)*(vv-cy))/wx_,hy=(vv-cy+(q?-.35f:.42f)*(uu-cx))/wy_; float win=ss(1.25f,.80f,fabsf(hx+.18f*hy*hy))*ss(1.25f,.80f,fabsf(hy+.15f*hx*hx)); win*=1-.62f*ss(.16f,.02f,fabsf(hx+.18f*hy*hy)); win*=1-.45f*ss(.14f,.02f,fabsf(hy-.1f)); o=add(o,mul(V(1,.97f,.90f),win*(q?.12f:.70f)*lightv)); }
  { float g=expf(-(powf((uu+.40f)*3.2f,2)+powf((vv+.60f)*2.8f,2))); o=add(o,mul(V(1,.92f,.86f),g*.10f*lightv)); float fr=.03f+.60f*powf(1-nz,4.5f); o=add(o,mul(V(.34f,.28f,.25f),fr*.55f)); }
  *c=o; return 1; }
static float sedge(float y,float sd){ return (n2(y*.021f-St*3.1f+sd*9,St*1.4f)-.5f); }
static v3 room(float X,float Y){ v3 b=px(X,Y); if(Br<=0)return b; // wall shadow of the balloon, then its string and body
  float sx=(X-Bx-Br*.20f)/(Br*1.12f),sy=(Y-By-Br*.24f)/(Br*1.26f),sr=sx*sx+sy*sy; b=mul(b,1-.34f*ss(1.30f,.62f,sr));
  float sty=Y-By-Br*1.30f; if(sty>0){ float xx=Bx+Br*.05f*sinf(sty*.016f+1)+sinf(Brot)*-Br*1.25f; b=mix(b,V(.62f,.60f,.56f),ss(2.0f,.9f,fabsf(X-xx))*.85f); }
  v3 c;float a; if(balloon(X,Y,&c,&a))b=mix(b,c,a); return b; }
// two falls of water out of the drawn eyes
static v3 falls3(v3 b,float X,float Y,float yl0_,int which){ if(Br<=0||Son<=0)return b;
  for(int k=0;k<2;k++){ if(!(which>>k&1))continue; int fr=which==2; float yl=fr?YLAND:yl0_; float sd=k?1:-1,co=cosf(Brot),si=sinf(Brot); float ex=sd*.345f*Br,ey=-.135f*Br; float x0=Bx+ex*co-ey*si,y0=By+ex*si+ey*co,yend=yl+(fr?0:26+k*12); float y=Y-y0; if(y<-Br*.09f||Y>yend+30)continue; float yy=fmaxf(y,0),v=sqrtf(yy/Br+.05f); if(yy>Sfall*(yend-y0))continue;
    float cx=x0+sd*Br*.12f*(1-expf(-yy/(Br*.42f)))+4*sinf(Y*.010f-St*2.2f+k*2); if(fr)cx+=Br*.10f*powf(yy/(yend-y0),2); float hw=Br*(fr?1+.62f*powf(yy/(yend-y0),1.6f):1.f)*(.155f-.040f*cl(yy/(Br*2),0,1)+.05f*ss(yend-90,yend,Y)); hw+=hw*(.42f+.5f*cl(yy/(Br*3),0,1))*sedge(yy/(v+.55f)*1.35f,sd)+ (y<0?y*1.2f:0); if(Sfall<.98f){ float rem=(Sfall*(yend-y0)-yy)/150.f; rem=rem<0?0:rem>1?1:rem; hw*=sqrtf(rem)*(.75f+.25f*rem)*(1+.35f*sinf(Y*.05f+k*2+St*9)*(1-rem)); } if(hw<2)continue; float u=(X-cx)/hw; if(fabsf(u)>1.25f)continue; float aa=1.4f/hw,in=ss(1+aa*2,1-aa*2,fabsf(u)); if(in<=0)continue; u=cl(u,-1,1);
    float fl=yy*.020f/(.35f+v)-St*5.2f; float a1=n2(u*3.1f+k*7,fl),a2=n2(u*7.3f+k*3,fl*2.1f+4),a3=n2(u*15.f,fl*3.1f); float hgt=(a1*.6f+a2*.3f+a3*.12f); float gx=(n2((u+.08f)*3.1f+k*7,fl)-a1)*.6f*5+(n2((u+.05f)*7.3f+k*3,fl*2.1f+4)-a2)*.3f*8; float nx=u*.92f+gx*.75f; nx=cl(nx,-.98f,.98f); float nz=sqrtf(1-nx*nx);
    v3 q=(Y<By+Br*1.3f)?room(X-nx*hw*1.5f,Y+gx*14):room(X-nx*hw*1.7f,Y+gx*16); q=mix(had(q,V(.50f,.84f,1.0f)),V(.34f,.56f,.64f),.30f+.25f*cl(yy/(Br*2.2f),0,1)); float F=.04f+.96f*powf(1-nz,3.0f); v3 e=mix(mul(q,1.02f),V(.36f,.66f,.82f),cl(F*.95f,0,1)); float gl=powf(cl(-nx*.62f+nz*.70f,0,1),26.f)*(.6f+.9f*a2); e=add(e,mul(V(1,.98f,.93f),gl*1.15f*lightv)); float st2=ss(.60f,.80f,a2*.6f+a3*.5f); e=add(e,mul(V(.8f,.92f,.95f),st2*(.42f+.45f*cl(yy/(Br*2.5f),0,1))*lightv)); e=mul(e,1-.30f*ss(.55f,.95f,fabsf(u))*(1-F));
    float foam=ss(yend-70,yend-4,Y+26*(a2-.5f)); e=mix(e,V(.86f,.94f,.95f),foam*.62f*(.5f+.6f*a3)); in*=ss(yend+26,yend-8,Y+30*(a1-.5f)); float gap=ss(.30f,.18f,n2(u*5.f+k*5,fl*.55f+9))*cl(yy/(Br*1.4f)-.5f,0,1); b=mix(b,e,in*(.97f-.85f*gap)); }
  return b; }
static v3 splash(v3 b,float X,float Y,float yl,int k,float sz){ if(Br<=0||Son<=0||Sfall<.98f)return b;   // where the water lands: churned foam that spreads, and drops thrown up
  { float sd=k?1:-1,x0=Bx+sd*.345f*Br*cosf(Brot)+.135f*Br*sinf(Brot)+sd*Br*.12f+4*sinf(yl*.010f-St*2.2f+k*2),y0=yl+(sz>1?-8:16+k*12); if(sz>1)x0+=Br*.10f; X=x0+(X-x0)/sz; Y=y0+(Y-y0)/sz; float dx=X-x0,dy=Y-y0; if(fabsf(dx)>210||dy>75||dy<-190)return b;
    float R=sqrtf(dx*dx/(1.f)+dy*dy*14.f)+1e-3f,an=atan2f(dy*3.7f,dx); float q=.55f*n2(R*.050f-St*2.6f+k*9,an*2.2f+St*.35f+7)+.30f*n2(X*.075f+k*3,Y*.26f-St*3.3f)+.25f*n2(X*.19f,Y*.55f+St*4.1f); float den=expf(-powf(R/92.f,2))*1.25f+expf(-powf(R/170.f,2))*.42f; float ce=n2(X*.085f*(sz>1?1.25f:1)+k*5-dx*.012f*St,Y*.34f*(sz>1?1.2f:1)+St*1.3f),ho=1-ss(.0f,.17f,fabsf(ce-.5f)); float core=expf(-powf(R/64.f,2)); float fo=ss(.52f,.95f,q*.62f+den*.42f)*ss(210,110,R)*cl(core*1.5f+.25f+.85f*ho,0,1); float hh=n2(X*.13f+k,Y*.42f-St*4.f)-n2(X*.13f+k+.35f,Y*.42f-.5f-St*4.f); float sh=.50f+.34f*q+.55f*hh+.16f*core; b=mix(b,mul(V(.80f,.93f,.99f),cl(sh,.25f,1.05f)*(.55f+.45f*lightv)),fo*.88f);
    float hm=expf(-powf(dx/58.f,2)),top=y0-26*hm*(.65f+.7f*n2(X*.09f+k,St*6.f)); if(Y>top&&Y<y0+4&&hm>.05f){ float c=ss(top,top+9,Y)*hm; b=mix(b,V(.80f,.90f,.94f),c*.80f*(.55f+.5f*n2(X*.16f,Y*.16f-St*7.f))); }
    for(int i=0;i<ND;i++){ float*D=Dp[k][i],ux=X-D[0],uy=Y-D[1]; if(!D[5]||fabsf(ux)>D[7]||fabsf(uy)>D[7])continue; float t=cl((ux*D[2]+uy*D[3])/D[6],-.5f,.5f),d=hypotf(ux-D[2]*t,uy-D[3]*t),r=D[4]; float c=ss(r+.7f,r-.7f,d); if(c>0)b=mix(b,mix(V(.50f,.68f,.74f),V(1.05f,1.08f,1.08f),ss(r*.2f,-r*.8f,uy+ux*.5f)),c*.85f); } }
  return b; }
static v3 shade(float X,float Y){ const float YW=yh+f*hcam/3.25f; float yl=line(X); v3 b;
  float wx=(X-960)*.0019f; float zz=3.25f,sx,sz,a1,b1,c1; float hw=fabsf(Y-YW)<45?field((X-cxp)/f*zz,zz,.012f,&sx,&sz,&a1,&b1,&c1):0; float yw=YW-hw*520.f; float a=al(X,Y);
  float ca=(Y<yw+1.5f&&a<.98f)||a>.003f?caus(wx*.85f+.4f,(fmaxf(YW-Y,0))*.0019f*1.25f+3.1f,1.5f,.075f):1;
  if(a>.98f&&Y<yl-70)b=V(0,0,0); else if(Y<yw+1.5f){ b=falls3(room(X,Y),X,Y,YW,1); float up=.05f+.26f*ss(560,20,YW-Y); b=mul(b,1+up*(ca-1.f)*cool); b=had(b,mix(V(1,1,1),V(.80f,.98f,1.04f),ss(330,0,YW-Y)*.75f)); float wet=ss(yw-34-14*sinf(X*.017f),yw-6,Y); b=mul(b,1-.34f*wet); } else b=V(0,0,0);
  if(Y>yw-1.5f&&!(a>.98f&&Y<yl-70)){ float A; v3 w=water(X,Y,0,&A); float men=expf(-(Y-yw-1)*(Y-yw-1)/2.6f); w=add(w,V(.16f*men,.18f*men,.18f*men)); b=mix(b,w,ss(yw-1.5f,yw+1.5f,Y)); if(Y<YW+150)b=splash(falls3(b,X,Y,YW+58,1),X,Y,YW+58,0,1); } else b=splash(falls3(b,X,Y,YW+58,1),X,Y,YW+58,0,1);
  // the two of them and her blanket, an island
  if(a>.003f&&Y<yl+30){ float z=f*hcam/(yl-yh),x=(X-cxp)/f*z,hh=Y<yl-70?0:field(x,z,.004f,&sx,&sz,&a1,&b1,&c1); float ye=yl-hh*700.f; v3 q=px(X,fmaxf(Y,0)); float up=.03f+.15f*ss(420,20,yl-Y); q=mul(q,1+up*(ca-1.f)*cool); q=had(q,mix(V(1,1,1),V(.80f,.97f,1.05f),ss(330,20,yl-Y)*.8f)); float wet=ss(ye-150-46*sinf(X*.013f)-22*sinf(X*.043f+1)-26*n2(X*.05f,3),ye-34,Y)*ss(.45f,.75f,fminf(q.y,q.z)/(q.x+1e-3f)); q=had(q,V(1-.62f*wet,1-.50f*wet,1-.42f*wet)); q=add(q,mul(V(.5f,.6f,.62f),wet*.05f*ca)); a*=ss(ye+1.5f,ye-1.5f,Y); a=ss(.06f,.95f,a);
    b=mix(b,q,a); float men=expf(-(Y-ye-1.5f)*(Y-ye-1.5f)/4.f)*al(X,ye-3); b=add(b,mul(V(.75f,.80f,.80f),men*(.04f+.22f*cl(.5f+sz*9,0,1))*lightv)); }
  b=falls3(b,X,Y,YW+58,2); b=splash(b,X,Y,YLAND,1,1.75f);
  return b; }
static v3 pix(float X,float Y,float oX,float oY,float sc){ v3 c=shade(X,Y);
  for(int i=0;i<nd;i++){ float*d=Dr+5*i,u=(oX-d[0])/d[2],v=(oY-d[1])/(d[2]*d[3]); if(v<0)u*=1+.30f*v*v*d[4]+.0f; float r2=u*u+v*v; if(r2>1.12f)continue; float r=sqrtf(r2),aa=1.3f/d[2],in=ss(1+aa,1-aa,r); if(in<=0)continue; float nz=sqrtf(fmaxf(1-r2,0)); 
     float k=1.f-.62f*(1-nz); float LX=X-(u*d[2]*(5.2f+5.f*r2))/sc,LY=Y-(v*d[2]*(5.2f+5.f*r2))/sc; v3 q=shade(cl(LX,2,PW-3),cl(LY,2,1900)); q=mul(q,1.12f*k); float F=.03f+.97f*powf(1-nz,4.2f); v3 e=add(mul(q,1-F),mul(V(.26f,.32f,.34f),F)); 
     float gx=u+.38f,gy=v+.46f,g=expf(-(gx*gx*30+gy*gy*13)); float g2=expf(-((u-.42f)*(u-.42f)*20+(v-.52f)*(v-.52f)*28)); e=add(e,mul(V(1,.97f,.9f),(1.9f*g+.45f*g2)*lightv)); c=mix(c,e,in); }
  return c; }
int main(int ac,char**av){ int W=atoi(av[1]),H=atoi(av[2]),AA=atoi(av[3]); raw=malloc(PW*(PH+EX)*3);mat=malloc(PW*PH+PW);plate=(float*)malloc((long)PW*(PH+EX)*3*4)+(long)PW*EX*3;wood=malloc(1024*1024*3); unsigned char*O=malloc(W*H*3); for(int i=0;i<256;i++){LUTs[i]=powf(i/255.f,2.2f);woodl[i]=LUTs[i];}
  if(fread(wood,1,1024*1024*3,stdin)<1)return 1; face=malloc(1024*1024*4+8192); if(fread(face,1,1024*1024*4,stdin)<1)return 1; srand(7); 
  for(int i=0;i<NW;i++){ float u=(i+.5f)/NW; wl[i]=.05f*powf(24.f,u); float th=-1.57f+2.6f*((rand()%1000)/1000.f-.5f)*1.25f+(i%5==0?2.4f:0),k=6.2832f/wl[i]; kx[i]=k*cosf(th);kz[i]=k*sinf(th); om[i]=sqrtf(9.81f*k+7.4e-5f*k*k*k)*.62f; am[i]=.0062f*wl[i]*(.55f+.9f*(rand()%1000)/1000.f)*(wl[i]<.12f?.42f:1); ph[i]=6.2832f*(rand()%1000)/1000.f; }
  for(int i=0;i<4096;i++)HT[i]=(rand()%100000)/100000.f; HT[4096]=HT[0];
  float P[NP]; He=malloc(4096*4);Dr=malloc(4096*4);Ri=malloc(4096*4);
  while(fread(P,4,NP,stdin)==NP){ // 0 t 1 amp 2 yh 3 h 4 ybase 5 light 6 scale 7 cx 8 oy 9 roll 10 nh 11 nd 12 nr 13 wallcaustics 14 exposure
    T=P[0];AMP=P[1];yh=P[2];hcam=P[3];ybase=P[4];lightv=P[5];f=1720;cxp=960;nh=P[10];nd=P[11];nr=P[12];cool=P[13]; Bx=P[15];By=P[16];Br=P[17];Brot=P[18];Son=P[19];St=P[20];Sfall=P[21]; YLAND=P[25]>0?P[25]:ybase+190; if(P[22]>0){latex[0]=P[22];latex[1]=P[23];latex[2]=P[24];}
    if(nh)fread(He,4,8*nh,stdin); if(nd)fread(Dr,4,5*nd,stdin); if(nr)fread(Ri,4,4*nr,stdin); if(fread(raw,1,PW*(PH+EX)*3,stdin)<1)break; if(fread(mat,1,PW*PH,stdin)<1)break; for(long i=0;i<(long)PW*(PH+EX)*3;i++)plate[i-(long)PW*EX*3]=LUTs[raw[i]];
    for(int i=0;i<NW;i++){ float A=am[i]*AMP; phT[i]=fmodf(ph[i]-om[i]*T,6.2831853f);a1_[i]=A;akx[i]=A*kx[i];akz[i]=A*kz[i];axx[i]=A*kx[i]*kx[i];azz[i]=A*kz[i]*kz[i];axz[i]=A*kx[i]*kz[i]; } drops(yh+f*hcam/3.25f+58);
    float s=P[6],cr=cosf(P[9]),sr=sinf(P[9]),ex=P[14]; 
    #pragma omp parallel for schedule(dynamic,8)
    for(int j=0;j<H;j++)for(int i=0;i<W;i++){ v3 c=V(0,0,0); for(int a=0;a<AA;a++)for(int b=0;b<AA;b++){ float oX=(i+(a+.5f)/AA)*1080.f/W,oY=(j+(b+.5f)/AA)*1920.f/H,dx=oX-540,dy=oY-900,rx=dx*cr-dy*sr,ry=dx*sr+dy*cr; v3 q=pix(P[7]+rx/s,(ry+900-P[8])/s,oX,oY,s); q.x=q.x/(1+.10f*q.x);q.y=q.y/(1+.10f*q.y);q.z=q.z/(1+.10f*q.z); c=add(c,q);} c=mul(c,ex/(AA*AA)); float u[3]={c.x,c.y,c.z}; for(int k=0;k<3;k++){ float y=u[k]; y=y<.62f?y:.62f+.38f*(1-expf(-(y-.62f)/.38f)); O[3*(j*W+i)+k]=(unsigned char)(255*powf(cl(y,0,1),1/2.2f)+.5f); } }
    fwrite(O,1,W*H*3,stdout); fflush(stdout); }
  return 0; }
