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
// ---------- KEYHOLE: we are inside the lock. Brass plate cut by a keyhole, the living take behind it lights and reflects in the metal, the key comes through towards the lens
static const float*VT[3];static int VW,VH;static float VS,VX,VY,VZ=-5.5f,KA,KZ,KYO;static int HKK;static V AVG;
static inline V vid(int m,float x,float y){float u=(x*VS+VX),w=(-y*VS+VY),ed=1-sst(VH-150.f,VH-8.f,w);u=cl(u,0,VW-1.01f);w=cl(w,0,VH-1.01f);int i=u,j=w;u-=i;w-=j;const float*p=VT[m]+((long)j*VW+i)*3;const float*q=p+VW*3;
 return v(((p[0]*(1-u)+p[3]*u)*(1-w)+(q[0]*(1-u)+q[3]*u)*w)*ed,((p[1]*(1-u)+p[4]*u)*(1-w)+(q[1]*(1-u)+q[4]*u)*w)*ed,((p[2]*(1-u)+p[5]*u)*(1-w)+(q[2]*(1-u)+q[5]*u)*w)*ed);}
static inline float hole2(float x,float y){float a=sqrtf(x*x+(y-1.05f)*(y-1.05f))-1.62f;float w=.60f+cl(.35f-y,0,4)*.16f;float b=mx((fabsf(x)-w)*.985f,mx(-(y+2.42f),y-1.05f));return smin(a,b,.10f);}
static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static float plate(V p){float h=hole2(p.x,p.y);float a=smax(-h,fabsf(p.z+1.1f)-1.1f,.16f);float lip=smax(-(h-.02f),mx(h-.50f,fabsf(p.z)-.20f),.07f);float gr=fabsf(h-.86f)-.035f+mx(0,-(p.y+.5f))*.05f;   /* the engraved line dies out before the captions */return mx(smin(a,lip,.05f),-mx(gr,-(p.z+.05f)));}
static float khk(V p){if(!HKK)return 9;float X=p.x,Y=p.y-KYO;float c=cosf(KA),s=sinf(KA);float lx=-(c*Y+s*X),lz=c*X-s*Y,ly=-(p.z-KZ)-5.6f;   // tip (local y=-5.6) at world z=KZ
 float bd=sqrtf(X*X+Y*Y)-2.7f;if(bd>.5f)return bd;return mx(mx(key_sdf(lx,ly,lz),ly-1.6f),mn(hole2(p.x,p.y),p.z+.30f));}   // turned, the bit is hidden inside the brass
static inline float mapk(V p,int*w){float a=plate(p),b=khk(p);if(w)*w=b<a;return mn(a,b);}
static V nk(V p){float e=.004f,b=mapk(p,0);return nrm(v(mapk(add(p,v(e,0,0)),0)-b,mapk(add(p,v(0,e,0)),0)-b,mapk(add(p,v(0,0,e)),0)-b));}
static float*ALP;void setalpha(float*a){ALP=a;}   // how much of each pixel looks straight out through the hole
static int trk(V o,V d,float tm,int st,float*T,int*w){float t=.01f;for(int k=0;k<st;k++){V p=add(o,mul(d,t));if(p.z<(HKK?-16.f:VZ))return 0;float e=mapk(p,w);if(e<.0018f){*T=t;return 1;}t+=e*.92f;if(t>tm)return 0;}*T=t;return 0;}
static V away(V o,V d,int m){if(d.z<-.02f){float t=(VZ-o.z)/d.z;return vid(m,o.x+d.x*t,o.y+d.y*t);}float u=.5f+.5f*d.y;float b=sst(.72f,.95f,dot(d,nrm(v(-.55f,.62f,.55f)))),c=sst(.80f,.97f,dot(d,nrm(v(.75f,-.1f,.62f))));return add(mul(v(.022f,.022f,.025f),.4f+u),add(mul(v(.36f,.27f,.17f),b),mul(v(.07f,.13f,.14f),c)));}   // out through the hole, or back into the dark lock
static V brass(V p,V n,V d,unsigned*s,int isk,int depth){
 float sc=nz(p.x*7,p.y*7+p.z*3),br=nz(p.x*1.1f+p.z*.7f,p.y*1.3f);float sm=isk?.10f:.13f+.08f*(br*.5f+.5f);V f0=isk?v(.90f,.68f,.40f):v(.86f,.58f,.26f);f0=mul(f0,.72f+.28f*br);f0=mul(f0,1-.10f*fabsf(sc));
 V r=sub(d,mul(n,2*dot(d,n)));r=nrm(add(r,mul(v(rf(s)-.5f,rf(s)-.5f,rf(s)-.5f),sm*2)));if(dot(r,n)<0)r=sub(r,mul(n,2*dot(r,n)));
 V E;float T;int w;V q=add(p,mul(n,.012f));if(trk(q,r,14,46,&T,&w)){V h=add(q,mul(r,T));float dep=cl(-h.z/2.2f,0,1);float in=hole2(h.x,h.y);float lit=dep*expf(-mx(in,0)*2.2f);E=mul(had(AVG,v(.80f,.55f,.27f)),lit*.62f+.010f);}else{E=away(q,r,1);if(isk)E=add(E,add(mul(v(1.5f,1.02f,.52f),sst(.35f,.98f,dot(r,nrm(v(-.55f,.55f,.62f))))),mul(v(.20f,.15f,.09f),.5f+.5f*r.x)));}
 // diffuse spill from the bright picture on rough metal, stronger deep in the hole and on the lip
 V td=sub(v(0,.2f,VZ),p);float D=dot(td,td);td=mul(td,1/sqrtf(D));float nl=mx(dot(n,td),0);V dif=mul(had(AVG,f0),nl*2.6f*expf(-mx(hole2(p.x,p.y),0)*1.1f)*.55f);
 float c=mx(-dot(d,n),0),fr=(1-c);fr=fr*fr*fr*fr*fr;V F=add(f0,mul(sub(v(1,1,1),f0),fr*.8f));return add(had(E,F),dif);}
void hole(float*o,int W,int H,const float*v0,const float*v1,const float*v2,int vw,int vh,float vs,float vx,float vy,const float*avg,const float*cam,const float*tgt,float fov,float ap,float foc,int spp,int hk,float ka,float kz,float ky,unsigned seed){
 VT[0]=v0;VT[1]=v1;VT[2]=v2;VW=vw;VH=vh;VS=vs;VX=vx;VY=vy;AVG=v(avg[0],avg[1],avg[2]);HKK=hk;KA=ka;KZ=kz;KYO=ky;V C=v(cam[0],cam[1],cam[2]),F=nrm(sub(v(tgt[0],tgt[1],tgt[2]),C)),R=nrm(crs(F,v(0,1,.0001f))),U=crs(R,F);float k=tanf(fov*.5f);
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){unsigned s=(j*15485863u^i*32452843u^seed*49979687u)|1u;rn(&s);rn(&s);rn(&s);V A=v(0,0,0);
  for(int q=0;q<spp;q++){float px=((i+rf(&s))/W*2-1)*k*W/H,py=(1-(j+rf(&s))/H*2)*k;V d=nrm(add(F,add(mul(R,px),mul(U,py))));V P=add(C,mul(d,foc/dot(d,F)));float r=ap*sqrtf(rf(&s)),t=6.2832f*rf(&s);V O=add(C,add(mul(R,r*cosf(t)),mul(U,r*sinf(t))));V dd=nrm(sub(P,O));float T;int w;V c;
   if(trk(O,dd,30,120,&T,&w)){V p=add(O,mul(dd,T)),n=nk(p);c=brass(p,n,dd,&s,w,0);}
   else{float t2=(VZ-C.z)/d.z;if(ALP)ALP[(long)j*W+i]+=1.f/spp;c=vid(0,C.x+d.x*t2,C.y+d.y*t2);}   // her: always sharp, from the lens centre
   float m=mx(c.x,mx(c.y,c.z));if(m>6)c=mul(c,6/m);A=add(A,c);}
  float*q=o+((long)j*W+i)*3;q[0]=A.x/spp;q[1]=A.y/spp;q[2]=A.z/spp;}}
void setmap(const float*hm,int w,int h){Hm=hm;HW=w;HH=h;}
// ---------- TUNNEL: the keyway becomes a railway tunnel; a white glove points at the signal; red lamps on the ribs are the mistakes
static float TZ,HNX,HNY,HNZ,SIGZ;static V SIGC;static const float*LON;static int NL;
static inline float cap(V p,V a,V b,float r){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);V q=sub(pa,mul(ba,h));return sqrtf(dot(q,q))-r;}
static float glove(V p,int*m){V q=sub(p,v(HNX,HNY,TZ+HNZ));{float y=q.y,z=q.z;q.y=y*.9903f+z*.139f;q.z=z*.9903f-y*.139f;}   /* aims up at the signal */float bd=sqrtf(dot(q,q))-2.2f;if(bd>.6f){*m=2;return bd;}
 // right hand seen from behind: palm, index straight ahead on the LEFT edge, three fingers folded, thumb open to the left
 float d=box(q.x-.03f,q.y+.02f,q.z-.06f,.235f,.135f,.27f,.12f);
 d=smin(d,cap(q,v(-.15f,.03f,-.18f),v(-.17f,.07f,-.52f),.080f),.07f);d=smin(d,cap(q,v(-.17f,.07f,-.52f),v(-.185f,.085f,-.74f),.069f),.05f);d=smin(d,cap(q,v(-.185f,.085f,-.74f),v(-.20f,.09f,-.97f),.060f),.045f);
 for(int i=0;i<3;i++){float x=.0f+.125f*i,y=.04f-.025f*i;d=smin(d,cap(q,v(x,y,-.18f),v(x,y-.05f,-.40f),.076f),.06f);d=smin(d,cap(q,v(x,y-.05f,-.40f),v(x,y-.20f,-.36f),.070f),.05f);}
 d=smin(d,cap(q,v(-.15f,-.05f,.14f),v(-.34f,.01f,-.10f),.080f),.06f);d=smin(d,cap(q,v(-.34f,.01f,-.10f),v(-.38f,.07f,-.34f),.060f),.05f);
 d=smin(d,cap(q,v(.03f,-.04f,.28f),v(.04f,-.07f,.62f),.155f),.09f);d+=.006f*sinf(q.z*52)*sst(.36f,.44f,q.z);if(d<.05f){float bk=sst(.02f,.09f,q.y)*(1-sst(.16f,.26f,fabsf(q.z-.05f)));for(int i=0;i<3;i++){float e=q.x-(-.05f+.105f*i)-.03f*q.z;d-=.0075f*bk*expf(-e*e/(.010f*.010f));}
  d+=.0075f*sinf(q.z*31+sinf(q.x*13)*1.6f+q.y*9)*(1-sst(.05f,.22f,fabsf(q.z-.26f)))+.0045f*sinf(q.z*24+q.x*7)*sst(-.2f,-.45f,q.z)*(1-sst(-.8f,-.95f,q.z));}   /* stitched back, creases at wrist and knuckles */   // knitted cuff
 float s=cap(q,v(.04f,-.08f,.80f),v(.12f,-.26f,2.4f),.245f);s=fabsf(s+.03f)-.03f;s=mx(s,-(q.z-.66f));*m=s<d?3:2;return mn(d,s);}
static float tun(V p,int*m){float h=hole2(p.x*.92f,p.y*.92f)*1.06f;float zz=p.z/2.6f;zz=(zz-floorf(zz)-.5f)*2.6f;float br=.018f*(sst(.42f,.5f,fabsf(p.z*2.2f-floorf(p.z*2.2f)-.5f))+sst(.42f,.5f,fabsf((atan2f(p.y-.8f,p.x)*4.6f+floorf(p.z*2.2f)*.5f)-floorf(atan2f(p.y-.8f,p.x)*4.6f+floorf(p.z*2.2f)*.5f)-.5f)));
 float d=-(h)+br;*m=0;float rib=smax(-(h+.20f),fabsf(zz)-.17f,.05f);if(rib<d){d=rib;*m=1;}
 float fl=p.y+2.18f;float sl=box(p.x,p.y+2.14f,(p.z*1.4f-floorf(p.z*1.4f)-.5f)/1.4f,.80f,.07f,.13f,.02f);if(fl<d){d=fl;*m=4;}if(sl<d){d=sl;*m=5;}
 float ax=fabsf(p.x)-.46f;float ra=mn(box(ax,p.y+1.96f,0,.045f,.035f,1e3f,.015f),box(ax,p.y+2.03f,0,.016f,.08f,1e3f,.004f));if(ra<d){d=ra;*m=6;}
 V s=sub(p,v(0,1.35f,SIGZ));float hd=mx(sqrtf(s.x*s.x+s.y*s.y)-.40f,fabsf(s.z+.12f)-.13f);hd=mx(hd,-mx(sqrtf(s.x*s.x+s.y*s.y)-.31f,-(s.z+.10f)));float vis=mx(fabsf(sqrtf(s.x*s.x+s.y*s.y)-.36f)-.022f,mx(fabsf(s.z-.12f)-.17f,-(s.y+.05f)));float st=mx(sqrtf(s.x*s.x+(s.z+.15f)*(s.z+.15f))-.05f,-s.y);hd=mn(mn(hd,vis),st);if(hd<d){d=hd;*m=7;}
 int g;float e=glove(p,&g);if(e<d){d=e;*m=g;}return d;}
static V lampp(int i){return v((i&1)?1.30f:-1.30f,.95f,-2.6f*(1.5f+(i>>1)));}
void tunnel(float*o,int W,int H,float cz,float roll,float hx,float hy,float hz,float sigz,const float*sigc,const float*lon,int nl,float voice,float fov,int spp,unsigned seed){
 TZ=cz;HNX=hx;HNY=hy;HNZ=hz;SIGZ=sigz;SIGC=v(sigc[0],sigc[1],sigc[2]);LON=lon;NL=nl;V C=v(.0f,.42f,cz);float k=tanf(fov*.5f),cr=cosf(roll),sr=sinf(roll);V sp=v(0,1.35f,sigz+.02f);
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){unsigned s=(j*15485863u^i*32452843u^seed*49979687u)|1u;rn(&s);rn(&s);rn(&s);V A=v(0,0,0);
  for(int q=0;q<spp;q++){float a=((i+rf(&s))/W*2-1)*k*W/H,b=(1-(j+rf(&s))/H*2)*k;V d=nrm(v(a*cr-b*sr,a*sr+b*cr,-1));float T=.05f;int m=0,hit=0;for(int n=0;n<170;n++){V p=add(C,mul(d,T));float e=tun(p,&m);if(e<.0014f*(1+T*.4f)){hit=1;break;}T+=e*.86f;if(T>46)break;}
   V c=v(0,0,0);V p=add(C,mul(d,T));
   if(hit){int u;float e=.004f+.0006f*T,z0=tun(p,&u);V n=nrm(v(tun(add(p,v(e,0,0)),&u)-z0,tun(add(p,v(0,e,0)),&u)-z0,tun(add(p,v(0,0,e)),&u)-z0));
    float ao=1;for(int g=1;g<5;g++){float t=.09f*g;ao-=mx(t-tun(add(p,mul(n,t)),&u),0)*(1.5f/g);}ao=cl(ao,.12f,1);
    V al,f0;float gl;float w=.5f+.5f*nz(p.x*2.1f+p.z,p.y*2.3f+p.z*.7f);
    if(m==2){float we=nz(p.x*95,(p.z-cz)*95)*.10f+nz(p.y*88,(p.z-cz)*70)*.08f;n=nrm(add(n,v(we,we*.6f,-we)));al=mul(v(.60f,.57f,.51f),.90f+.35f*we);f0=v(.03f,.03f,.03f);gl=14;}else if(m==3){al=v(.018f,.024f,.045f);f0=v(.04f,.04f,.05f);gl=22;}else if(m==1){al=v(.10f,.062f,.026f);f0=v(.62f,.40f,.17f);gl=46;}else if(m==6){al=v(.05f,.045f,.04f);f0=v(.72f,.64f,.54f);gl=70;}else if(m==7){al=v(.012f,.012f,.012f);f0=v(.10f,.09f,.08f);gl=30;}else if(m==5){al=mul(v(.075f,.046f,.026f),.6f+.6f*w);f0=v(.03f,.03f,.03f);gl=16;}else if(m==4){al=mul(v(.040f,.036f,.032f),.5f+.8f*w);f0=v(.04f,.04f,.04f);gl=24;}else{al=mul(v(.115f,.072f,.042f),.45f+.75f*w);f0=v(.07f,.055f,.04f);gl=26;}
    #define LT(P,COL,SH) {V l=sub(P,p);float D2=dot(l,l),D=sqrtf(D2);l=mul(l,1/D);float nl=dot(n,l);if(nl>0){float sh=1;if(SH){float t=.05f;int mm;for(int g=0;g<34&&t<D-.5f;g++){float e2=tun(add(p,mul(l,t)),&mm);if(e2<.003f){sh=0;break;}sh=mn(sh,9*e2/t);t+=mx(e2,.03f);}}V hv=nrm(sub(l,d));float s1=powf(mx(dot(n,hv),0),gl)*(gl+8)*.04f;c=add(c,mul(had(COL,add(al,mul(f0,s1))),nl*sh/(D2+.35f)));}}
    LT(add(C,v(.5f,1.0f,1.2f)),m==2?v(7.5f,5.2f,3.1f):v(15.f,10.f,5.6f),m!=2&&m!=3)
    LT(add(sp,v(0,0,.35f)),mul(SIGC,15.f),1)
    for(int g=0;g<nl;g++){V lp=lampp(g);if(fabsf(lp.z-p.z)<4.2f){V co=lon[g]>0?mul(v(.62f,.055f,.030f),lon[g]):mul(v(.05f,.30f,.24f),-lon[g]);LT(add(lp,v(lp.x>0?-.18f:.18f,0,.22f)),co,0)}}
    c=mul(c,ao);if(m==2)c=add(c,mul(al,.018f));}
   // things that shine: the signal, the lamps, and the air around them
   float fo=expf(-(hit?T:46)*.055f);c=mul(c,fo);
   for(int g=-1;g<nl;g++){V P=g<0?sp:lampp(g);V co=g<0?mul(SIGC,1.0f):(lon[g]>0?mul(v(1.f,.09f,.05f),lon[g]):mul(v(.10f,.75f,.60f),-lon[g]*.55f));float tz=(P.z-C.z)/d.z;if(tz<.1f)continue;V x=sub(add(C,mul(d,tz)),P);float r2=x.x*x.x+x.y*x.y,rr=g<0?.30f:.085f;int fr=tz<T+.35f||!hit;float r1=sqrtf(r2);
     if(fr){float in=1-sst(rr*.86f,rr,r1);c=add(c,mul(co,in*(g<0?3.4f:3.0f)));}float cl2=mn(1,T/tz);c=add(c,mul(co,(g<0?.055f:.010f)*cl2*cl2*expf(-tz*.02f)/(r2+(g<0?.10f:.03f))));}
   // the ring of the voice travels down the tunnel
   if(voice>0){float z=cz-1.2f-voice*22,tz=(z-C.z)/d.z;V x=add(C,mul(d,tz));float h=hole2(x.x*.92f,x.y*.92f)+.42f;float w=.035f+.012f*tz*.2f;if(tz<T)c=add(c,mul(v(.30f,.92f,.78f),expf(-(h*h)/(w*w))*1.1f*(1-voice)));}
   float mm=mx(c.x,mx(c.y,c.z));if(mm>6)c=mul(c,6/mm);A=add(A,c);}
  float*q=o+((long)j*W+i)*3;q[0]=A.x/spp;q[1]=A.y/spp;q[2]=A.z/spp;}}
