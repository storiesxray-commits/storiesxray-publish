// Wax + key renderer (xr067). Height map of the wax (from wax.py) + SDF key, soft raking light, light diffusing inside the wax.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o wax.so wax.c -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline V nrm(V a){return mul(a,1.f/sqrtf(dot(a,a)+1e-12f));} static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static inline float sst(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline unsigned rn(unsigned*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return *s;} static inline float rf(unsigned*s){return (rn(s)&0xffffff)/16777216.f;}
static int HW,HH;static const float*Hm;static const float*Irr;static float EX,EY;   // height map covers [-EX,EX]x[-EY,EY]
static inline float smp(const float*m,int c,int k,float x,float y){float u=(x+EX)/(2*EX)*(HW-1),w=(y+EY)/(2*EY)*(HH-1);u=cl(u,0,HW-1.01f);w=cl(w,0,HH-1.01f);int i=u,j=w;u-=i;w-=j;const float*p=m+((long)j*HW+i)*c+k;
 return (p[0]*(1-u)+p[c]*u)*(1-w)+(p[(long)HW*c]*(1-u)+p[(long)HW*c+c]*u)*w;}
static inline float hh(float x,float y){return smp(Hm,1,0,x,y);}
// ---------- key: lies along y, thickness along z, local coordinates
static inline float box(float x,float y,float z,float a,float b,float c,float r){x=fabsf(x)-a+r;y=fabsf(y)-b+r;z=fabsf(z)-c+r;float o=sqrtf(mx(x,0)*mx(x,0)+mx(y,0)*mx(y,0)+mx(z,0)*mx(z,0));return o+mn(mx(x,mx(y,z)),0)-r;}
static inline float smin(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h);}
float key_sdf(float x,float y,float z){
 float q=sqrtf(x*x*.86f+(y-4.7f)*(y-4.7f))-1.75f,ring=sqrtf(q*q+z*z*1.15f)-.40f;
 float yy=y-mx(-5.2f,mn(y,2.7f)),shaft=sqrtf(x*x+z*z+yy*yy)-.40f;
 float c1=fabsf(y-2.55f)-.16f,c2=fabsf(y-1.95f)-.10f,rr=sqrtf(x*x+z*z);float col=mx(rr-.66f,c1),col2=mx(rr-.56f,c2);
 float bit=box(x-1.35f,y+3.75f,z,1.15f,1.12f,.27f,.05f);
 float n1=box(x-2.35f,y+3.35f,z,.62f,.15f,1,.02f),n2=box(x-2.55f,y+4.15f,z,.55f,.17f,1,.02f),n3=box(x-1.25f,y+4.90f,z,.20f,.42f,1,.02f),n4=box(x-1.55f,y+2.62f,z,.17f,.36f,1,.02f);
 bit=mx(bit,-mn(mn(n1,n2),mn(n3,n4)));
 float d=smin(ring,shaft,.22f);d=smin(d,mn(col,col2),.07f);return smin(d,bit,.06f);}
void key_under(float*o,int w,int h,float ex,float ey){   // how far the underside of the key reaches below its axis (0 = not touching)
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){float x=-ex+2*ex*i/(w-1),y=-ey+2*ey*j/(h-1),z=-1.2f,d=0;int hit=0;for(int k=0;k<60;k++){d=key_sdf(x,y,z);if(d<.002f){hit=1;break;}z+=d*.9f;if(z>.1f)break;}o[(long)j*w+i]=hit?-z:0;}}
static V KP;static float KR[9];static int HK;
static inline float keyw(V p){V q=sub(p,KP);return key_sdf(KR[0]*q.x+KR[3]*q.y+KR[6]*q.z,KR[1]*q.x+KR[4]*q.y+KR[7]*q.z,KR[2]*q.x+KR[5]*q.y+KR[8]*q.z);}
static V LP;static float LR,LI;static V LC;   // light: warm disc
static float shadow(V p,V l,float tm,float t0){float t=t0;for(int k=0;k<70&&t<tm;k++){V q=add(p,mul(l,t));if(q.z>1.2f&&!HK)return 1;float d=(q.z-hh(q.x,q.y))*.55f;if(HK){float e=keyw(q);if(e<d)d=e;}else if(q.z>1.2f)return 1;if(d<.0025f)return 0;t+=mx(d,.012f);}return 1;}
static V env(V d){   // dark room, one tall warm window (the keyhole light), one faint cool strip
 V l=nrm(LP);float c=dot(d,l);float w=sst(.86f,.965f,c);V a=mul(LC,w*5.5f);float s=sst(.80f,.97f,dot(d,nrm(v(-.75f,-.25f,.6f))));a=add(a,mul(v(.34f,.46f,.56f),s*.55f));
 float up=.5f+.5f*d.z;return add(a,mul(v(.050f,.044f,.040f),up));}
// irradiance on the wax in its own space, blurred outside (light diffusing in the wax)
void irr(const float*hm,int w,int h,float ex,float ey,const float*lp,float lr,const float*lc,int hk,const float*kp,const float*kr,int ns,float*o){
 HW=w;HH=h;Hm=hm;EX=ex;EY=ey;LP=v(lp[0],lp[1],lp[2]);LR=lr;LC=v(lc[0],lc[1],lc[2]);HK=hk;KP=v(kp[0],kp[1],kp[2]);memcpy(KR,kr,36);
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){unsigned s=(j*7919u+i*104729u)|1u;rn(&s);rn(&s);float x=-ex+2*ex*i/(w-1),y=-ey+2*ey*j/(h-1),e=.03f;
  V n=nrm(v(hh(x-e,y)-hh(x+e,y),hh(x,y-e)-hh(x,y+e),2*e));V p=v(x,y,hm[(long)j*w+i]+.012f);float a=0,ao=0;
  for(int k=0;k<ns;k++){float r=LR*sqrtf((k+rf(&s))/ns),t=6.2832f*rf(&s);V q=add(LP,v(r*cosf(t),r*sinf(t)*.6f,r*sinf(t)*.8f));V l=sub(q,p);float D=sqrtf(dot(l,l));l=mul(l,1/D);float c=(dot(n,l)+.18f)/1.18f;if(c>0&&shadow(p,l,D,.02f)>0)a+=c*240.f/(D*D);
   float u=rf(&s),f=6.2832f*rf(&s),z=sqrtf(1-u);V d=v(sqrtf(u)*cosf(f),sqrtf(u)*sinf(f),z);ao+=shadow(p,d,2.6f,.03f);}
  a/=ns;ao/=ns;float*q=o+((long)j*w+i)*3;q[0]=a*LC.x+ao*.10f;q[1]=a*LC.y+ao*.088f;q[2]=a*LC.z+ao*.082f;}}
static float fres(float c,float f0){float m=1-c;return f0+(1-f0)*m*m*m*m*m;}
static float nz(float x,float y){return sinf(x*3.1f+sinf(y*2.3f)*1.7f)*sinf(y*2.7f+sinf(x*1.9f)*1.3f);}
void render(float*o,int W,int H,const float*cam,const float*tgt,float fov,float ap,float foc,int spp,const float*irrm,const float*wc,float gloss,unsigned seed){
 Irr=irrm;V C=v(cam[0],cam[1],cam[2]),F=nrm(sub(v(tgt[0],tgt[1],tgt[2]),C)),R=nrm(crs(F,v(0,1,0.0001f))),U=crs(R,F);float k=tanf(fov*.5f);
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){unsigned s=(j*15485863u^i*32452843u^seed*49979687u)|1u;rn(&s);rn(&s);rn(&s);V A=v(0,0,0);
  for(int q=0;q<spp;q++){float px=((i+rf(&s))/W*2-1)*k*W/H,py=(1-(j+rf(&s))/H*2)*k;V d=nrm(add(F,add(mul(R,px),mul(U,py))));V P=add(C,mul(d,foc/dot(d,F)));float r=ap*sqrtf(rf(&s)),t=6.2832f*rf(&s);V O=add(C,add(mul(R,r*cosf(t)),mul(U,r*sinf(t))));d=nrm(sub(P,O));
   float T=0;int hit=0;if(!HK&&d.z<0)T=mx(0,(1.0f-O.z)/d.z);
   for(int m=0;m<150;m++){V p=add(O,mul(d,T));float dw=(p.z-hh(p.x,p.y))*.6f;if(p.z>1.f)dw=mx(dw,(p.z-1.f)*.98f);float dk=HK?keyw(p):9;float D=mn(dw,dk);if(D<.0016f*(1+T*.05f)){hit=dk<dw?2:1;break;}T+=D;if(T>80)break;}
   V c=v(0,0,0);V p=add(O,mul(d,T));
   if(hit==1){float e=.022f;V n=nrm(v(hh(p.x-e,p.y)-hh(p.x+e,p.y),hh(p.x,p.y-e)-hh(p.x,p.y+e),2*e));
     V ir=v(smp(irrm,3,0,p.x,p.y),smp(irrm,3,1,p.x,p.y),smp(irrm,3,2,p.x,p.y));float mt=1+.05f*nz(p.x*.6f,p.y*.6f)+.03f*nz(p.x*2.1f,p.y*1.8f);c=mul(had(ir,v(wc[0],wc[1],wc[2])),mt);
     V l=nrm(sub(add(LP,mul(v(rf(&s)-.5f,rf(&s)-.5f,rf(&s)-.5f),LR*1.6f)),p)),hv=nrm(sub(l,d));float nh=mx(dot(n,hv),0),nl=mx(dot(n,l),0);
     float g=gloss,sp=(powf(nh,40*g)*.35f+powf(nh,260*g)*.8f)*nl;if(sp>.002f)sp*=shadow(add(p,mul(n,.015f)),l,14,.03f);c=add(c,mul(LC,sp*1.5f*(.6f+g*.4f)));
     V rd=sub(d,mul(n,2*dot(d,n)));rd=nrm(add(rd,mul(v(rf(&s)-.5f,rf(&s)-.5f,rf(&s)-.5f),.28f/g)));if(rd.z<.02f)rd.z=.02f;float fr=fres(mx(-dot(d,n),0),.035f);float vis=1;if(HK){V qq=add(p,mul(rd,.6f));vis=keyw(qq)<.12f?.15f:1;}c=add(c,mul(env(rd),fr*vis));}
   else if(hit==2){float e=.004f,b=keyw(p);V n=nrm(v(keyw(add(p,v(e,0,0)))-b,keyw(add(p,v(0,e,0)))-b,keyw(add(p,v(0,0,e)))-b));
     float gr=.045f;n=nrm(add(n,mul(v(nz(p.x*4,p.y*4),nz(p.y*5,p.x*3+p.z*6),nz(p.x*3,p.z*7)),gr*.5f)));V rd=sub(d,mul(n,2*dot(d,n)));rd=nrm(add(rd,mul(v(rf(&s)-.5f,rf(&s)-.5f,rf(&s)-.5f),.26f)));
     V f0=v(.80f,.56f,.27f);float w=.5f+.5f*nz(p.x*1.3f+p.z,p.y*.9f);f0=mul(f0,.55f+.45f*w);V E;float hz=rd.z<-.02f?1:0;if(hz){float t=(p.z-.0f)/(-rd.z);V g=add(p,mul(rd,mn(t,12)));if(fabsf(g.x)<EX&&fabsf(g.y)<EY)E=had(v(smp(irrm,3,0,g.x,g.y),smp(irrm,3,1,g.x,g.y),smp(irrm,3,2,g.x,g.y)),v(wc[0],wc[1],wc[2]));else E=v(.01f,.008f,.006f);}else{float sh=shadow(add(p,mul(n,.02f)),rd,8,.04f);E=mul(env(rd),.12f+.88f*sh);}
     c=had(E,f0);V l=nrm(sub(LP,p));float nl=mx(dot(n,l),0);c=add(c,mul(had(LC,f0),nl*.35f*shadow(add(p,mul(n,.02f)),l,14,.04f)));}
   float m=mx(c.x,mx(c.y,c.z));if(m>9)c=mul(c,9/m);A=add(A,c);}
  float*q=o+((long)j*W+i)*3;q[0]=A.x/spp;q[1]=A.y/spp;q[2]=A.z/spp;}}
