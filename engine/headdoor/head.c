// xr067 opening: a carved wooden head in her hat. The face is a door. Inside there is a hallway, and at its end the front door she cannot remember locking.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define S static inline
S V v(float x,float y,float z){V a={x,y,z};return a;}
S V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} S V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
S V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} S V mm(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
S float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} S float len(V a){return sqrtf(dot(a,a));} S V nrm(V a){return mul(a,1/(len(a)+1e-12f));}
S V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
S float cl(float x,float a,float b){return x<a?a:x>b?b:x;} S float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
S float mix(float a,float b,float k){return a+(b-a)*k;} S V mixv(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
S unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
S float h3(int x,int y,int z){return hs((unsigned)x*73856093u^(unsigned)y*19349663u^(unsigned)z*83492791u)/4294967296.f;}
static float noise(V p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float x=p.x-i,y=p.y-j,z=p.z-k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
#define H(a,b,c) h3(i+a,j+b,k+c)
 return mix(mix(mix(H(0,0,0),H(1,0,0),x),mix(H(0,1,0),H(1,1,0),x),y),mix(mix(H(0,0,1),H(1,0,1),x),mix(H(0,1,1),H(1,1,1),x),y),z);}
static float fbm(V p){return .5f*noise(p)+.25f*noise(mul(p,2.03f))+.125f*noise(mul(p,4.1f))+.0625f*noise(mul(p,8.3f));}
S float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;} S float smax(float a,float b,float k){return -smin(-a,-b,k);}
S float bx2(float x,float y,float a,float b,float r){x=fabsf(x)-a+r;y=fabsf(y)-b+r;float p=fmaxf(x,0),q=fmaxf(y,0);return sqrtf(p*p+q*q)+fminf(fmaxf(x,y),0)-r;}
S float bx3(V p,V b,float r){V q=v(fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r);return len(v(fmaxf(q.x,0),fmaxf(q.y,0),fmaxf(q.z,0)))+fminf(fmaxf(q.x,fmaxf(q.y,q.z)),0)-r;}
S float cap(V p,V a,V b,float r){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-r;}
// ---- the head, from a grid
#define NX 377
#define NY 352
#define NZ 300
#define GH .0085f
static float *G; 
static float head(V p){float x=(p.x+1.6f)/GH,y=(p.y-4.9f)/GH,z=(p.z+.9f)/GH;float cx=cl(x,1,NX-2.01f),cy=cl(y,1,NY-2.01f),cz=cl(z,1,NZ-2.01f);float ex=sqrtf((x-cx)*(x-cx)+(y-cy)*(y-cy)*(y>cy)+(z-cz)*(z-cz))*GH;
 int i=cx,j=cy,k=cz;x=cx-i;y=cy-j;z=cz-k;const float*g=G+((long)k*NY+j)*NX+i;const float*e=g+(long)NY*NX;
 float a=mix(mix(mix(g[0],g[1],x),mix(g[NX],g[NX+1],x),y),mix(mix(e[0],e[1],x),mix(e[NX],e[NX+1],x),y),z);return ex>.001f?fmaxf(ex,a):a;}
// ---- layout (units: the head is about 2 tall)
static const float DW=.47f,DY0=5.985f,DY1=7.23f,ZC=.80f,BC=6.70f;   // the face door: half width, bottom, top, depth of its back
static const float HL=11.5f,CW=.62f,CHH=1.1022f;               // the hallway: length, half width, half height
static float *PL;static int PW_,PH_;
static float *PH;static const int FW=300,FH=418;static float PON[2][12];static int PHO=0;
typedef struct{float t,ang,c,s;V cam,f,r,u;float foc,bob;}St;
S float dl(float x,float y){return bx2(x,y-(DY0+DY1)*.5f,DW,(DY1-DY0)*.5f,.20f);}
S float hat(V p){V q=sub(p,v(0,7.33f,.50f));float c=.9925f,s=-.122f;q=v(q.x,q.y*c-q.z*s,q.y*s+q.z*c);float cz=.9962f,sz=.087f;q=v(q.x*cz-q.y*sz,q.x*sz+q.y*cz,q.z);q.z*=.90f;
 float bd=len(sub(q,v(0,.3f,0)))-1.75f;if(bd>.5f)return bd;float r=sqrtf(q.x*q.x+q.z*q.z),y=q.y;
 float cr=bx2(r,y-.20f,.86f-.10f*ss(0,.85f,y),.62f,.42f);float dent=.055f*expf(-(q.x*q.x)*22)*ss(.4f,.8f,y);cr+=dent;cr=smax(cr,-(y+.10f),.03f);
 float u=cl(r,.74f,1.36f),k=(u-.74f)/.62f;float by=-.10f-.06f*k+.30f*k*k*k+.05f*sinf(atan2f(q.z,q.x)*2+.6f)*k;float br=sqrtf((r-u)*(r-u)+(y-by)*(y-by)*.86f)-.028f-.012f*ss(.9f,1,k);   // brim, curling up
 float d=smin(cr,br,.09f);d=fmaxf(d,-(bx2(r,y+.35f,.775f,.62f,.3f)));return d*.86f;}
S float band(V p){V q=sub(p,v(0,7.33f,.50f));float c=.9925f,s=-.122f;q=v(q.x,q.y*c-q.z*s,q.y*s+q.z*c);float cz=.9962f,sz=.087f;q=v(q.x*cz-q.y*sz,q.x*sz+q.y*cz,q.z);return q.y;}
S float curl(V p){V k=mul(p,30.f);float m=9;int i=floorf(k.x),j=floorf(k.y),l=floorf(k.z);for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){int x=i+a,y=j+b,z=l+c;V q=v(x+h3(x,y,z)-k.x,y+h3(y,z,x)-k.y,z+h3(z,x,y)-k.z);float e=dot(q,q);if(e<m)m=e;}return 1-cl(m,0,1);}
S float coat(V p){if(p.y>5.85f)return p.y-5.65f;V q=v(p.x/1.62f,(p.y-3.75f)/1.72f,(p.z-.05f)/.95f);float e=(len(q)-1)*.95f;float ax=fabsf(p.x);float d=smin(e,cap(v(ax,p.y,p.z),v(.0f,5.36f,.18f),v(1.10f,4.92f,.12f),.34f)*.95f,.30f);
 float a=atan2f(p.x,p.z-.25f),r=sqrtf(p.x*p.x+(p.z-.25f)*(p.z-.25f));float cy=5.62f-.10f*cosf(a)+.02f*sinf(a*5);float rr=.62f+.14f*(cy-p.y);float co=fmaxf(fabsf(r-rr)-.06f,fabsf(p.y-cy+.14f)-.20f)-.03f;d=smin(d,co*.8f,.07f);   // the collar stands up round her neck
 if(d>.18f)return (d-.12f)*.8f;return (d-.05f*noise(mul(p,2.6f))-.030f*curl(p)-.012f*noise(mul(p,14.f)))*.62f;}
S V todoor(V p,const St*s){float hx=-DW,hz=ZC+.12f;float x=p.x-hx,z=p.z-hz;return v(s->c*x-s->s*z+hx,p.y,s->s*x+s->c*z+hz);}   // back into the closed position
static float KOFF=0;
S float brassH(V q){   // a brass knob and its keyhole plate, on her cheek
 V o=sub(q,v(.350f,6.33f,1.215f));float n=.70f,c=.714f;V w=v(c*o.x-n*o.z,o.y,n*o.x+c*o.z-KOFF);
 float bd=len(w)-.36f;if(bd>.2f)return bd;float e=bx2(w.x,w.y+.045f,.070f,.190f,.065f);float hh=head(q);float d=smax(e,fabsf(hh)-.020f,.010f);d=smax(d,-fmaxf(fabsf(e+.016f)-.0025f,.015f-hh),.004f);
 float kh=fminf(sqrtf(w.x*w.x+(w.y+.135f)*(w.y+.135f))-.019f,bx2(w.x,w.y+.168f,.008f,.030f,.002f));d=smax(d,-kh,.006f);float ro=fmaxf(sqrtf(w.x*w.x+(w.y-.045f)*(w.y-.045f))-.050f,fabsf(w.z-.03f)-.016f);d=smin(d,ro,.012f);
 d=smin(d,cap(w,v(0,.045f,0),v(0,.045f,.09f),.020f),.02f);V k=sub(w,v(0,.045f,.125f));k.z*=1.35f;d=smin(d,(len(k)-.074f)*.8f,.02f);return d;}
S float facedoor(V p,const St*s,int*m){V q=todoor(p,s);float bd=bx3(sub(q,v(-.02f,6.62f,1.2f)),v(.62f,.72f,.62f),.05f);*m=2;if(bd>.12f)return bd;float h=fminf(head(q),bx3(sub(q,v(0,6.68f,.96f)),v(.44f,.50f,.24f),.08f));float d=smax(h,dl(q.x,q.y)+.008f,.016f);d=smax(d,ZC-q.z,.014f);
 {float pn=bx2(q.x,q.y-6.92f,.27f,.17f,.03f),pm=bx2(q.x,q.y-6.43f,.27f,.20f,.03f);float g=fminf(fabsf(pn),fabsf(pm))-.018f;d=smax(d,-fmaxf(g,q.z-ZC-.022f),.008f);}   // two panels on the back
 float b=brassH(q);{V w=sub(q,v(.30f,6.38f,ZC-.02f));float pl=smax(bx2(w.x,w.y,.05f,.15f,.02f),fabsf(w.z)-.018f,.008f);pl=fminf(pl,cap(w,v(0,.05f,0),v(0,.05f,-.08f),.018f));pl=fminf(pl,cap(w,v(0,.05f,-.08f),v(-.2f,.05f,-.08f),.02f));float x=cl(w.y,-10,10);(void)x;b=fminf(b,pl);
  float lp=bx3(sub(q,v(DW-.012f,6.36f,ZC+.15f)),v(.008f,.12f,.05f),.004f);b=fminf(b,lp);b=fminf(b,bx3(sub(q,v(DW-.012f+.05f,6.36f,ZC+.15f)),v(.05f,.035f,.022f),.006f));}
 if(b<d){*m=3;return b;}return d;}
// materials: 1 head wood, 2 face door wood, 3 brass, 4 hat, 5 coat, 6 hallway, 7 glow lamp, 8 end wall
S float bust(V p){float d=smax(head(p),5.40f-p.y,.04f);float o=dl(p.x,p.y);d=smax(d,-fmaxf(o,ZC-.02f-p.z),.020f);   // the rebate the face leaves
 d=smax(d,-fmaxf(bx2(p.x,p.y-(DY0+DY1)*.5f,DW-.045f,(DY1-DY0)*.5f-.045f,.17f),-(p.z-.2f)),.012f);return d;}
static float hall(V p,int*m){ // inside: x,y centred
 float z=ZC-p.z;V q=v(p.x,p.y-BC,z);float w=CW-fabsf(q.x),d;
 float yb=q.y+CHH; // floor at 0
 float wa=w;{float t=z/1.15f;float fz=(t-floorf(t)-.5f)*1.15f;   // wainscot panels, a door in every bay
  float dr=bx2(fz,yb-.80f,.36f,.80f,.01f);float tr=fabsf(dr-.035f)-.035f;wa=smin(wa,fmaxf(tr,w-.030f),.008f);if(dr<0)wa=w+.035f;
  float p1=bx2(fz,yb-1.15f,.24f,.30f,.015f),p2=bx2(fz,yb-.42f,.24f,.28f,.015f);wa=smax(wa,-fmaxf(fminf(fabsf(p1),fabsf(p2))-.014f,w-.0f+(-.048f)*0-(-.03f)),.006f);
  float sk=fmaxf(yb-.12f,w-.03f);if(dr>.07f)wa=fminf(wa,sk);wa=fminf(wa,fmaxf(fabsf(yb-1.86f)-.035f,w-.05f));}
 *m=6;d=wa;d=fminf(d,yb);d=fminf(d,CHH-q.y);
 {float t=z/1.15f;float fz=(t-floorf(t)-.5f)*1.15f;float sx=q.x>0?1:-1;V b=v(CW-fabsf(q.x),yb-.80f,fz-.27f*1.f);float k=len(sub(b,v(.05f,0,0)))-.035f;k=fminf(k,cap(b,v(-.04f,0,0),v(.05f,0,0),.012f));(void)sx;if(k<d){d=k;*m=3;}
  float t2=z/2.3f+.25f;float lz=(t2-floorf(t2)-.5f)*2.3f;V l=v(q.x,CHH-q.y,lz);float g=len(sub(l,v(0,.20f,0)))-.075f;if(g<d){d=g;*m=7;}float st=cap(l,v(0,0,0),v(0,.13f,0),.012f);if(st<d){d=st;*m=3;}}
 if(PHO){int b=(int)floorf(z/1.15f),sd=q.x>0;if(b>=0&&b<10){float k=PON[sd][b];if(k>.02f){float fz=(z/1.15f-b-.5f)*1.15f;V b3=v(w-.02f,yb-.86f,fz+.02f*(sd?1:-1));float g=bx3(b3,v(.022f,.43f*k,.31f*k),.01f);if(g<d){d=g;*m=9;}}}}
 float e=HL-z;if(e<d){d=e;*m=8;}return d*.9f;}
static float mapO(V p,const St*s,int*m){float d=bust(p);*m=1;int k;float a=facedoor(p,s,&k);if(a<d){d=a;*m=k;}a=hat(p);if(a<d){d=a;*m=4;}a=coat(p);if(a<d){d=a;*m=5;}return d;}
static float mapI(V p,const St*s,int*m){float d=p.z>-HL+ZC-2?hall(p,m):9;int k;if(p.z>ZC-.7f){float a=facedoor(p,s,&k);if(a<d){d=a;*m=k;}}return d;}
S int inside(V p){return p.z<ZC-.035f&&fabsf(p.x)<CW&&fabsf(p.y-BC)<CHH;}
S float map(V p,const St*s,int in,int*m){return in?mapI(p,s,m):mapO(p,s,m);}
static V grad(V p,const St*s,int in,float e){static const V k[4]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}};V n={0,0,0};int q;for(int i=0;i<4;i++)n=add(n,mul(k[i],map(add(p,mul(k[i],e)),s,in,&q)));return nrm(n);}
// a ray that passes the opening goes on in the hallway
static int march(V o,V d,const St*s,int*in,float mx,float*T,int*m){float t=.003f;for(int i=0;i<230&&t<mx;i++){V p=add(o,mul(d,t));
  if(!*in){float o2=dl(p.x,p.y);if(p.z<ZC-.03f&&o2<-.03f&&d.z<0&&p.z>ZC-.30f)*in=1;}else if(p.z>ZC-.02f&&d.z>0)*in=0;
  float h=map(p,s,*in,m);if(!*in&&d.z<0){float zz=(ZC-.05f-p.z)/d.z;if(zz>0&&zz<h){V q=add(p,mul(d,zz));if(dl(q.x,q.y)<-.02f)h=fmaxf(zz+.002f,.0005f);}}   // never step over the mouth of the hallway
  if(h<.0006f*(1+t*.25f)){*T=t;return 1;}t+=h*(*in?.95f:.88f);if(!*in&&(p.z<-1.2f||p.y>9.6f||fabsf(p.x)>4.f)&&len(p)>9)return 0;}*T=mx;return 0;}
static float shad(V o,V l,float mx,float k,const St*s,int in){float r=1,t=.015f;int m;for(int i=0;i<44&&t<mx;i++){V p=add(o,mul(l,t));float h=map(p,s,in,&m);if(in&&m==7){t+=.05f;continue;}if(h<.0007f)return 0;r=fminf(r,k*h/t);t+=cl(h,.012f,.30f);}return ss(0,1,r);}
static float ao(V p,V n,const St*s,int in){float a=0;int m;for(int i=1;i<6;i++){float h=.028f*i*i*.6f;a+=(h-map(add(p,mul(n,h)),s,in,&m))/(1<<i);}return cl(1-3.4f*a,0,1);}
// ---- the street behind her, out of focus
static float *BG;static int BW=270,BH=480;
static V bg(V d){float x=(d.x/fmaxf(-d.z,.2f)*1.95f+.5f)*BW,y=(.5f-d.y/fmaxf(-d.z,.2f)*1.0f)*BH;x=cl(x,0,BW-1.01f);y=cl(y,0,BH-1.01f);int i=x,j=y;x-=i;y-=j;const float*p=BG+(j*BW+i)*3,*q=p+BW*3;V a=v(p[0],p[1],p[2]),b=v(p[3],p[4],p[5]),c=v(q[0],q[1],q[2]),e=v(q[3],q[4],q[5]);return mixv(mixv(a,b,x),mixv(c,e,x),y);}
static V envO(V d){V c=mul(v(.62f,.70f,.80f),.25f+.55f*fmaxf(d.y,0));float w=ss(.2f,.45f,d.x)*ss(.98f,.8f,d.x)*ss(-.25f,.0f,d.y)*ss(.85f,.6f,d.y)*(d.z>-.35f);c=add(c,mul(v(1.f,.94f,.84f),2.6f*w));w=ss(-.75f,-.95f,d.x);c=add(c,mul(v(.75f,.88f,1.f),1.3f*w));return c;}
static V woodc(V p,float*sp,V*nn){   // carved from one block: growth rings round a leaning axis, long pores
 V q=v(p.x+.30f+.10f*(p.y-6.5f),p.y*.22f,p.z-1.75f);float w=fbm(mul(v(p.x,p.y*.5f,p.z),1.7f));float r=sqrtf(q.x*q.x+q.z*q.z)*1.f+.22f*w+.05f*noise(v(p.x*5,p.y*1.5f,p.z*5));float g=r*15.f;float f=g-floorf(g);float ring=ss(0,.75f,f)*ss(1.f,.90f,f);
 float fi=fbm(v(p.x*60,p.y*4.f,p.z*60));float po=noise(v(p.x*150,p.y*9,p.z*150));float bl=fbm(mul(p,2.2f));
 V c=mixv(v(.33f,.135f,.046f),v(.190f,.070f,.023f),cl(ring*.80f+.35f*(fi-.45f)+.35f*(bl-.45f),0,1));c=mul(c,1-.45f*ss(.74f,.92f,po));*sp=1-.4f*ring;*nn=v((fi-.47f)*.05f+(ring-.5f)*.015f,0,(po-.5f)*.03f);return c;}
S V pow5(V f0,float c){float f=powf(cl(1-c,0,1),5);return add(f0,mul(sub(v(1,1,1),f0),f));}
static V shade(V o,V d,const St*s,int in,int dep,unsigned*sd);
S float rf(unsigned*s){*s=hs(*s+0x9e3779b9u);return *s/4294967296.f;}
static V sheen(V alb,V n,V l,V d,float nl,float gl,V f0){V h=nrm(sub(l,d));float x=powf(fmaxf(dot(n,h),0),gl)*(gl+8)*.04f;return mul(add(alb,mul(f0,x)),nl);}
static V shade(V o,V d,const St*s,int in,int dep,unsigned*sd){float T;int m;int was=in;if(!march(o,d,s,&in,dep?14:40,&T,&m)){return in?v(0,0,0):dep?envO(d):bg(d);}(void)was;
 V p=add(o,mul(d,T));V n=grad(p,s,in,(m==1||m==2)?.0075f:.0022f+.0006f*T);float A=ao(p,n,s,in);V alb=v(.1f,.1f,.1f),f0=v(.04f,.04f,.04f),c={0,0,0};float gl=60,refl=1,ro=.05f;
 if(m==7)return mul(v(1.f,.80f,.52f),7.f);
 if(m==8){float x=(p.x+CW)/(2*CW),y=1-(p.y-BC+CHH)/(2*CHH);x=cl(x*PW_-.5f,0,PW_-1.01f);y=cl(y*PH_-.5f,0,PH_-1.01f);int i=x,j=y;x-=i;y-=j;const float*q=PL+((long)j*PW_+i)*3,*r=q+PW_*3;c=mixv(mixv(v(q[0],q[1],q[2]),v(q[3],q[4],q[5]),x),mixv(v(r[0],r[1],r[2]),v(r[3],r[4],r[5]),x),y);return c;}
 if(m==9){float z=ZC-p.z;int b=(int)floorf(z/1.15f),sde=p.x>0;float k=PON[sde][b],fz=(z/1.15f-b-.5f)*1.15f+.02f*(sde?1:-1);float yb=p.y-BC+CHH-.86f;float u=fz/(.31f*k)*(sde?1:-1)*.5f+.5f,w=.5f-yb/(.43f*k)*.5f;float ed=fminf(fminf(u,1-u)*.62f,fminf(w,1-w)*.86f);V t3=v(.62f,.60f,.56f);if(ed>.022f){float x=cl(u*FW-.5f,0,FW-1.01f),y=cl(w*FH-.5f,0,FH-1.01f);int i=x,j=y;x-=i;y-=j;const float*q=PH+((long)((b+sde*2)%4)*FH*FW+(long)j*FW+i)*3,*r=q+FW*3;t3=mixv(mixv(v(q[0],q[1],q[2]),v(q[3],q[4],q[5]),x),mixv(v(r[0],r[1],r[2]),v(r[3],r[4],r[5]),x),y);}
  float fl=1+1.6f*expf(-fmaxf(k>.99f?PON[sde][b]-1:0,0)*7.f);c=mul(t3,.50f+.40f*A);(void)fl;V r2=sub(d,mul(n,2*dot(d,n)));float g=powf(1-fmaxf(-dot(n,d),0),4);return add(c,mul(v(1.f,.85f,.62f),0.f*r2.x+.05f*g));}
 if(m==1||m==2){V q=m==2?todoor(p,s):p;float k;V nn;alb=woodc(q,&k,&nn);n=nrm(add(n,nn));gl=46;ro=.10f;f0=v(.045f,.045f,.045f);
  if(in||(m==1&&p.z<ZC+.0f&&dl(p.x,p.y)<.01f))alb=mul(alb,.7f);}
 if(m==3){float w=fbm(mul(p,9));alb=v(.03f,.018f,.007f);f0=mixv(v(.66f,.42f,.16f),v(.98f,.72f,.34f),w);gl=110;ro=.05f;}
 if(m==4){float w=fbm(mul(p,3)),f=noise(mul(p,95)),g=noise(mul(p,38));alb=mul(v(.105f,.064f,.042f),.75f+.45f*w+.28f*(f-.5f)+.2f*(g-.5f));float y=band(p);if(y>-.02f&&y<.15f&&p.x*p.x+(p.z-.5f)*(p.z-.5f)*.8f<.86f)alb=mul(v(.035f,.024f,.020f),1+.3f*sinf(y*260));n=nrm(add(n,v((f-.5f)*.22f,(g-.5f)*.22f,(noise(add(mul(p,95),v(9,3,1)))-.5f)*.22f)));f0=v(.02f,.02f,.02f);gl=8;refl=0;}
 if(m==5){float f=noise(mul(p,70)),g=noise(v(p.x*34,p.y*34,p.z*34));alb=mul(v(.060f,.042f,.033f),(.5f+.5f*f+.3f*g)*(.42f+.75f*curl(p)));n=nrm(add(n,v((f-.5f)*.35f,(g-.5f)*.35f,0)));f0=v(.012f,.012f,.012f);gl=8;refl=0;}
 if(m==6){float z=ZC-p.z,yb=p.y-BC+CHH;float w=CW-fabsf(p.x);if(yb<.004f&&n.y>.7f){float u=p.x/.16f,q=z/.95f+.5f*(((int)floorf(u+40))&1);float gx=fabsf(u-floorf(u)-.5f),gz=fabsf(q-floorf(q)-.5f);int id=(int)floorf(u+40)*31+(int)floorf(q)*7;float fi=fbm(v(p.x*40,1,z*3+id));alb=mul(mixv(v(.10f,.040f,.016f),v(.26f,.115f,.045f),fi),.75f+.5f*h3(id,2,3));if(gx>.485f||gz>.496f)alb=mul(alb,.25f);
   if(fabsf(p.x)<.30f){float f=noise(v(p.x*90,2,z*90));float e=fabsf(p.x);alb=mul(e>.245f&&e<.27f?v(.55f,.38f,.16f):v(.24f,.030f,.026f),.65f+.6f*f);refl=0;}f0=v(.05f,.05f,.05f);gl=120;ro=.03f;}
  else if(n.y<-.7f){alb=v(.55f,.46f,.36f);refl=0;}
  else{float k;V nn;V q=v(z*.9f+3,p.y+(p.x>0?9:0),1.2f);alb=mul(woodc(v(q.x*.5f,q.y,q.z),&k,&nn),.8f);n=nrm(add(n,mul(nn,.6f)));f0=v(.045f,.045f,.045f);gl=50;ro=.06f;if(yb>1.9f){alb=mul(v(.50f,.40f,.28f),.9f+.2f*fbm(mul(p,3)));refl=0;}}}
 float nv=fmaxf(-dot(n,d),0);
 if(in){ // lamps of the hallway, and the light of the door at its end
  float z=ZC-p.z;for(int i=-1;i<=1;i++){float t2=floorf(z/2.3f+.25f)+i;float lz=(t2+.25f)*2.3f;if(lz<-.2f||lz>HL)continue;V L=v((rf(sd)-.5f)*.12f,BC+CHH-.20f+(rf(sd)-.5f)*.06f,ZC-lz+(rf(sd)-.5f)*.12f);V l=sub(L,p);float D=len(l);l=mul(l,1/D);float nl=dot(n,l);if(nl<=0)continue;float sh=shad(add(p,mul(n,.006f)),l,D-.09f,14,s,1);if(sh>0)c=add(c,mul(mm(v(1.f,.74f,.44f),sheen(alb,n,l,d,nl,gl,f0)),1.55f*sh/(D*D+.10f)));}
  {float D=HL-z;V l=nrm(v(-p.x*.5f,.25f+BC-p.y,-D-.2f));float nl=fmaxf(dot(n,l)*.8f+.2f,0);c=add(c,mul(mm(v(.95f,.95f,.90f),sheen(alb,n,l,d,nl,gl*.5f,f0)),1.6f/(1+D*D*.55f)));}
  c=add(c,mul(alb,.13f*A));}
 else{ // daylight: a big soft key from the right, a cool rim from the left, sky; warm spill from the open face
  V K=nrm(v(.62f+(rf(sd)-.5f)*.22f,.62f+(rf(sd)-.5f)*.22f,.92f));float nl=dot(n,K);if(nl>0){float sh=shad(add(p,mul(n,.008f)),K,5,9,s,0);c=add(c,mul(mm(v(1.f,.93f,.82f),sheen(alb,n,K,d,nl,gl,f0)),2.15f*sh));}
  V R=nrm(v(-.92f,.30f,-.25f+(rf(sd)-.5f)*.3f));nl=dot(n,R);if(nl>0){float sh=shad(add(p,mul(n,.008f)),R,5,7,s,0);c=add(c,mul(mm(v(.92f,.94f,1.f),sheen(alb,n,R,d,nl,gl*.4f,f0)),1.15f*sh));}
  c=add(c,mul(mm(alb,mixv(v(.30f,.25f,.20f),v(.55f,.62f,.72f),.5f+.5f*n.y)),.72f*A));
  {V L=v(-.05f,6.75f,ZC+.02f);V l=sub(L,p);float D=len(l);l=mul(l,1/(D+1e-6f));float nl2=fmaxf(dot(n,l),0)*ss(-.10f,.15f,p.z-ZC+.12f);c=add(c,mul(mm(v(1.f,.66f,.32f),sheen(alb,n,l,d,nl2,gl,f0)),.95f*s->ang/(D*D+.12f)));}}
 if(refl>0){V F=pow5(f0,nv);V r=sub(d,mul(n,2*dot(d,n)));r=nrm(add(r,mul(v(rf(sd)-.5f,rf(sd)-.5f,rf(sd)-.5f),ro*2)));V e;if(dep==0&&(m==3||(m==6&&n.y>.7f)||(in&&m==6)))e=shade(add(p,mul(n,.006f)),r,s,in,1,sd);else e=in?mul(v(.40f,.26f,.13f),.45f):envO(r);{float q=(in&&m==6)?.8f:3.f;e=v(fminf(e.x,q),fminf(e.y,q),fminf(e.z,q));}c=add(c,mul(mm(e,F),(m==1||m==2)?.75f*(.3f+.7f*A):.4f+.6f*A));}
 return c;}
S float ez(float x){x=cl(x,0,1);return x*x*x*(x*(6*x-15)+10);}
S float ez0(float x){return x*x*(3-2*x);}
static void state(St*s,float t){memset(s,0,sizeof*s);s->t=t;
 float a;{float w=11.5f,q=t+.10f;(void)w;float u=cl((t+.02f)/1.36f,0,1);a=.56f+1.50f*(.45f*ez0(u)+.55f*(1-powf(1-u,1.7f)));a-=.05f*expf(-(t-1.2f)*5)*sinf((t-1.2f)*13)*(t>1.2f);}s->ang=a;s->c=cosf(-a);s->s=sinf(-a);
 s->bob=.020f*sinf(t*7.4f)*(1-ss(1.0f,1.6f,t));float sw=.022f*sinf(t*3.7f+.4f)*(1-ss(1.0f,1.7f,t));
 float zE=ZC-HL+CHH/tanf(27.f*M_PI/180);   // from here the end wall fills the frame exactly
 float z0=4.92f-.42f*ss(-.5f,1.4f,t);float k=cl((t-1.00f)/(3.0167f-1.00f),0,1);float kk=k<1?(1-powf(1-k,2.6f))*ss(-.02f,.62f,k)+0*k:1;kk=mix(ez(k),kk,.35f);
 float z=mix(z0,zE,kk);float fv=mix(mix(24.5f,25.5f,ss(0,1,t)),27.f,ss(1.4f,3.0f,t));fv+=9.f*sinf(M_PI*cl(k,0,1))*sinf(M_PI*cl(k,0,1));
 float in=ss(.05f,.42f,k);V c=v(mix(.62f,0,in)+sw,mix(6.45f,BC,in)+s->bob,z);V ta=v(mix(.02f,0,in)+sw*.4f,mix(6.32f,BC,in)+s->bob*.5f,z-mix(5.2f,5.f,in));if(in<1)ta=mixv(v(.0f+sw*.4f,6.30f+s->bob*.5f,1.0f),v(0,BC,z-6),in);
 s->cam=c;s->f=nrm(sub(ta,c));V up=v(.05f*sinf(M_PI*k)+sw*.6f,1,0);s->r=nrm(cross(s->f,up));s->u=cross(s->r,s->f);s->foc=1/tanf(fv*M_PI/180);}
static void state2(St*s,float t){memset(s,0,sizeof*s);s->t=t;   // the way back: out of the hallway, out of her head, and the face shuts
 float a;{float u=cl((t-.72f)/.98f,0,1);a=2.06f*(1-u*u*(1.9f-.9f*u));if(t>1.70f)a=.050f*fabsf(sinf((t-1.70f)*15.f))*expf(-(t-1.70f)*9.f);}s->ang=a;s->c=cosf(-a);s->s=sinf(-a);
 float zE=ZC-HL+CHH/tanf(27.f*M_PI/180);float q=cl(t/1.75f,0,1);float k=1-ez(q);float z=mix(5.02f,zE,k)+.10f*ss(1.5f,2.5f,t);float fv=mix(25.2f,27.f,k)+7.f*powf(sinf(M_PI*k),2);float in=ss(.05f,.42f,k);
 float nod=.012f*expf(-fmaxf(t-1.70f,0)*7)*sinf(fmaxf(t-1.70f,0)*20);V c=v(mix(.50f,0,in),mix(6.45f,BC,in)+nod,z);V ta=mixv(v(0,6.33f+nod,1.f),v(0,BC,z-6),in);
 s->cam=c;s->f=nrm(sub(ta,c));V up=v(.04f*sinf(M_PI*k),1,0);s->r=nrm(cross(s->f,up));s->u=cross(s->r,s->f);s->foc=1/tanf(fv*M_PI/180);}
static void state3(St*s,float t){memset(s,0,sizeof*s);s->t=t;s->ang=0;s->c=1;   // from the front door back along the hallway, and home again: every door now has the same photo
 float a=1.62f,k=t<a?ez(t/a):1-ez((t-a)/(3.f-a));float zE=ZC-HL+CHH/tanf(27.f*M_PI/180);float z=zE+6.9f*k;float fv=27.f+4.5f*k;V c=v(.10f*k*sinf(t*1.1f),BC+.10f*k,z),ta=v(0,BC-.02f*k,z-6);
 s->cam=c;s->f=nrm(sub(ta,c));s->r=nrm(cross(s->f,v(.035f*k*sinf(t*1.7f),1,0)));s->u=cross(s->r,s->f);s->foc=1/tanf(fv*M_PI/180);}
static void photos(float t){PHO=1;for(int sd=0;sd<2;sd++)for(int b=0;b<10;b++){float n=9-b+.5f*sd;float q=(t-.52f-.105f*n)/.18f;q=cl(q,0,1);PON[sd][b]=q<=0?0:1-powf(1-q,3)*(1-.0f)+.10f*sinf(q*M_PI)*q;}}
static float*rd(const char*n,long c){float*p=malloc(c*4);FILE*f=fopen(n,"rb");if(!f){fprintf(stderr,"no %s\n",n);exit(1);}long r=fread(p,4,c,f);if(r!=c){fprintf(stderr,"short %s\n",n);exit(1);}fclose(f);return p;}
int main(int c,char**a){int W=atoi(a[1]),HH=W*16/9;int spp=atoi(a[2]);const char*od=a[3];PW_=atoi(a[4]);PH_=PW_*16/9;G=rd("head.sdf",(long)NX*NY*NZ);BG=rd("bg.f32",(long)BW*BH*3);float*o=malloc((long)W*HH*12);char n[200];
 for(int ai=5;ai<c;ai++){int fr=atoi(a[ai]);sprintf(n,"plf/%04d.f32",fr);PL=rd(n,(long)PW_*PH_*3);St st[64];if(fr>=2000){if(!PH)PH=rd("photos.f32",(long)4*FW*FH*3);photos((fr-2000)/60.f);}for(int i=0;i<spp;i++){if(fr>=2000)state3(st+i,(fr-2000+((i+.5f)/spp-.5f)*.5f)/60.f);else if(fr>=1000)state2(st+i,(fr-1000+((i+.5f)/spp-.5f)*.5f)/60.f);else state(st+i,(fr+((i+.5f)/spp-.5f)*.5f)/60.f);};
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<HH;y++)for(int x=0;x<W;x++){V C={0,0,0};unsigned sd=hs(x*7919u^y*104729u^fr*15485863u);int w0=hs(x*31u+y*17u)%spp;for(int i=0;i<spp;i++){const St*s=st+(i*5+w0)%spp;float jx=fmodf(.5f+i*.7548777f,1),jy=fmodf(.5f+i*.5698403f,1);
   float px=((x+jx)*2/W-1)*W/(float)HH,py=1-(y+jy)*2/HH;V d=nrm(add(add(mul(s->r,px),mul(s->u,py)),mul(s->f,s->foc)));V k=shade(s->cam,d,s,inside(s->cam),0,&sd);float q=1/(1+.35f*fmaxf(k.x,fmaxf(k.y,k.z)));C=add(C,mul(k,q));}
   C=mul(C,1.f/spp);float m=fmaxf(C.x,fmaxf(C.y,C.z));C=mul(C,1/(1-.35f*fminf(m,2.4f)));float*q=o+((long)y*W+x)*3;q[0]=C.x;q[1]=C.y;q[2]=C.z;}
 sprintf(n,"%s/%04d.f32",od,fr);FILE*f=fopen(n,"wb");fwrite(o,1,(long)W*HH*12,f);fclose(f);free(PL);fprintf(stderr,"%d ",fr);}return 0;}
