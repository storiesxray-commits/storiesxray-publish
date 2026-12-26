// A real door seen from inside the house: lacquered wood, a glass pane with the living take behind it, a brass lock plate, lever and key. World: lock plate centred on 0,0; the door ends at x=2.0; the frame starts at 2.14
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static inline V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nrm(V a){return mul(a,1.f/sqrtf(dot(a,a)+1e-12f));} static inline V crs(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static inline float sst(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} static inline V mixv(V a,V b,float k){return add(mul(a,1-k),mul(b,k));}
static inline unsigned rn(unsigned*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return *s;} static inline float rf(unsigned*s){return (rn(s)&0xffffff)/16777216.f;}
static inline float smin(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h);} static inline float smax(float a,float b,float k){return -smin(-a,-b,k);}
static inline float bx3(float x,float y,float z,float a,float b,float c,float r){x=fabsf(x)-a+r;y=fabsf(y)-b+r;z=fabsf(z)-c+r;return sqrtf(mx(x,0)*mx(x,0)+mx(y,0)*mx(y,0)+mx(z,0)*mx(z,0))+mn(mx(x,mx(y,z)),0)-r;}
static inline float bx2(float x,float y,float a,float b,float r){x=fabsf(x)-a+r;y=fabsf(y)-b+r;return sqrtf(mx(x,0)*mx(x,0)+mx(y,0)*mx(y,0))+mn(mx(x,y),0)-r;}
static inline float hs(int x,int y){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/65535.f;}
static float vn(float x,float y){int i=floorf(x),j=floorf(y);x-=i;y-=j;x=x*x*(3-2*x);y=y*y*(3-2*y);return (hs(i,j)*(1-x)+hs(i+1,j)*x)*(1-y)+(hs(i,j+1)*(1-x)+hs(i+1,j+1)*x)*y;}
static float fb(float x,float y){return vn(x,y)*.55f+vn(x*2.1f+7,y*2.1f)*.28f+vn(x*4.3f,y*4.3f+3)*.17f;}
static float KA,KO,KDX,KDY,ZM=2.4f,LV,SHX,SHK;static int HK;static const float*VT;static int VW,VH;static float VS,VX,VY;static V GLOW;
#define PX0 -4.55f
#define PX1 .95f
#define PY0 2.75f
#define PY1 11.5f
static inline float pane2(float x,float y){return bx2(x-(PX0+PX1)*.5f,y-(PY0+PY1)*.5f,(PX1-PX0)*.5f,(PY1-PY0)*.5f,.05f);}
static float key(float x,float y,float z){   // bow in the x-y plane, shaft along y
 float q=sqrtf(x*x*.86f+(y-4.7f)*(y-4.7f))-1.75f,ring=sqrtf(q*q+z*z*1.15f)-.40f;float yy=y-mx(-5.2f,mn(y,2.7f)),sh=sqrtf(x*x+z*z+yy*yy)-.40f;float rr=sqrtf(x*x+z*z),c1=mx(rr-.66f,fabsf(y-2.55f)-.16f),c2=mx(rr-.56f,fabsf(y-1.95f)-.10f);
 return smin(smin(ring,sh,.22f),mn(c1,c2),.07f);}
static float keyw(V p){if(!HK)return 9;float X=p.x-KDX,Y=p.y+.95f-KDY,c=cosf(KA),s=sinf(KA);const float S=.36f;float bd=sqrtf(X*X+Y*Y)-1.0f;if(bd>.4f)return bd;return key((c*Y-s*X)/S,(p.z-.30f-KO)/S+2.1f,(s*Y+c*X)/S)*S;}
static float wood(V p){   // slab with the pane cut, a raised moulding round it, a sunk panel under the lock; then the frame
 float s=bx3(p.x+3.f,p.y,p.z+.35f,5.f,16.f,.35f,.05f);float pn=pane2(p.x,p.y);float d=smax(s,-pn,.05f);float mo=smax(fabsf(pn-.20f)-.20f,p.z-.16f+.10f*sst(.0f,.40f,pn),.06f);mo=mx(mo,-p.z-.3f);d=smin(d,mo,.03f);
 float lo=bx2(p.x+1.85f,p.y+9.2f,2.7f,4.9f,.05f);float gr=fabsf(lo)-.13f;d=smax(d,-mx(gr,-(p.z+.12f+.10f*sst(-.13f,.13f,lo))),.05f);return d;}
static float jamb(V p){float a=bx3(p.x-3.05f,p.y,p.z+.12f,.91f,16.f,.42f,.07f);float b=bx3(p.x-5.7f,p.y,p.z+.30f,1.9f,16.f,.42f,.03f);float g=fabsf(p.x-3.62f)-.05f;a=smax(a,-mx(g,-(p.z-.22f)),.04f);return mn(a,b);}
static float brass(V p){
 float e=bx2(p.x,p.y,.80f,2.15f,.36f);float pl=smax(e,fabsf(p.z-.07f)-.07f,.05f);pl=smax(pl,-mx(fabsf(e+.13f)-.022f,-(p.z-.115f)),.02f);
 float hx=p.x,hy=p.y+.95f;float kh=mn(sqrtf(hx*hx+hy*hy)-.21f,bx2(hx,hy+.30f,.085f,.30f,.02f));pl=smax(pl,-kh,.03f);float col=mx(fabsf(sqrtf(hx*hx+hy*hy)-.36f)-.05f,p.z-.20f);pl=mx(smin(pl,mx(col,-p.z),.04f),-kh);
 for(int i=-1;i<2;i+=2){float sx=p.x,sy=p.y-1.86f*i;float sc=smax(sqrtf(sx*sx+sy*sy)-.12f,p.z-.185f,.04f);sc=mx(sc,-mx(fabsf(sx*.8f+sy*.6f*i)-.018f,-(p.z-.15f)));pl=mn(pl,mx(sc,-p.z));}
 float rx=p.x,ry=p.y-.92f,r=sqrtf(rx*rx+ry*ry);float ro=smax(r-.52f,fabsf(p.z-.17f)-.12f,.06f);float nk=mx(r-.19f,fabsf(p.z-.5f)-.42f);
 float c=cosf(LV),s=sinf(LV),X=c*rx+s*ry,Y=-s*rx+c*ry;float u=cl(X,-2.25f,.0f),q=p.z-.86f-.10f*sinf(u*1.4f);float th=.185f+.035f*sst(-1.2f,-2.25f,u);float le=sqrtf((X-u)*(X-u)+Y*Y*.75f+q*q*1.5f)-th;
 return mn(pl,smin(smin(ro,nk,.08f),le,.10f));}
static float map(V p,int*m){float a=wood(p),b=jamb(p),c=brass(p),d=keyw(p);float r=a;*m=0;if(b<r){r=b;*m=1;}if(c<r){r=c;*m=2;}if(d<r){r=d;*m=3;}return r;}
static V nor(V p,float e){int m;float b=map(p,&m);return nrm(v(map(v(p.x+e,p.y,p.z),&m)-b,map(v(p.x,p.y+e,p.z),&m)-b,map(v(p.x,p.y,p.z+e),&m)-b));}
static int march(V o,V d,float tm,int st,float*T,int*m){float t=.004f;for(int k=0;k<st;k++){V p=add(o,mul(d,t));if(p.z>ZM&&d.z<0){t+=(ZM-.05f-p.z)/d.z;continue;}if(p.z>ZM+.1f&&d.z>=0)return 0;if(p.z<-.62f)return 0;float e=map(p,m);if(e<.0011f*(1+t*.12f)){*T=t;return 1;}t+=e*.9f;if(t>tm)return 0;}*T=t;return 1;}
static float shade_(V p,V l,float tm){float t=.02f,sh=1;for(int k=0;k<40&&t<tm;k++){V q=add(p,mul(l,t));if(q.z>ZM)break;int m;float e=map(q,&m);if(e<.0015f)return 0;t+=mx(e,.012f);}return sh;}
static V vid(float x,float y){float u=x*VS+VX,w=-y*VS+VY;u=cl(u,0,VW-1.01f);w=cl(w,0,VH-1.01f);int i=u,j=w;u-=i;w-=j;const float*p=VT+((long)j*VW+i)*3;const float*q=p+VW*3;return v((p[0]*(1-u)+p[3]*u)*(1-w)+(q[0]*(1-u)+q[3]*u)*w,(p[1]*(1-u)+p[4]*u)*(1-w)+(q[1]*(1-u)+q[4]*u)*w,(p[2]*(1-u)+p[5]*u)*(1-w)+(q[2]*(1-u)+q[5]*u)*w);}
static V env(V d){   // the room behind us: tall soft window on the left, a warm lamp far right, dark ceiling and floor
 float up=.5f+.5f*d.y;V a=mixv(v(.030f,.024f,.020f),v(.085f,.080f,.080f),up);float az=atan2f(d.x,d.z),el=asinf(cl(d.y,-1,1));
 float w=sst(-1.62f,-1.12f,az)*(1-sst(-.78f,-.28f,az))*sst(-.70f,-.25f,el)*(1-sst(.62f,1.10f,el));float br=1-.75f*(1-sst(.018f,.034f,fabsf(az+.95f)))-.6f*(1-sst(.018f,.034f,fabsf(el-.22f)));a=add(a,mul(v(2.5f,2.35f,2.1f),w*mx(br,.1f)));
 float l=expf(-((az-.95f)*(az-.95f)*14+(el-.25f)*(el-.25f)*22));return add(a,mul(v(1.9f,1.05f,.45f),l));}
static float occ(V p){float k=(p.x-SHX)*.9f+(p.y)*.12f;return 1-SHK*(1-sst(-1.3f,1.3f,fabsf(k)-2.1f));}   // the soft shadow of whoever comes to look
void render(float*o,int W,int H,const float*cam,const float*tgt,float fov,float ap,float foc,int spp,const float*vt,int vw,int vh,float vs,float vx,float vy,const float*glow,int hk,float ka,float ko,float kdx,float kdy,float lv,float shx,float shk,unsigned seed){
 VT=vt;VW=vw;VH=vh;VS=vs;VX=vx;VY=vy;HK=hk;KA=ka;KO=ko;KDX=kdx;KDY=kdy;ZM=2.4f+(hk?ko:0);LV=lv;SHX=shx;SHK=shk;GLOW=v(glow[0],glow[1],glow[2]);V C=v(cam[0],cam[1],cam[2]),F=nrm(sub(v(tgt[0],tgt[1],tgt[2]),C)),R=nrm(crs(F,v(0,1,0))),U=crs(R,F);float k=tanf(fov*.5f);
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){unsigned s=(j*15485863u^i*32452843u^seed*49979687u)|1u;rn(&s);rn(&s);rn(&s);V A=v(0,0,0);
  for(int q=0;q<spp;q++){float a=((i+rf(&s))/W*2-1)*k*W/H,b=(1-(j+rf(&s))/H*2)*k;V d=nrm(add(F,add(mul(R,a),mul(U,b))));V P=add(C,mul(d,foc/dot(d,F)));float r=ap*sqrtf(rf(&s)),t=6.2832f*rf(&s);V O=add(C,add(mul(R,r*cosf(t)),mul(U,r*sinf(t))));V dd=nrm(sub(P,O));float T=0;int m=0;V c;
   if(!march(O,dd,60,130,&T,&m)){   // through the glass: the take, plus what the glass reflects
     float tz=(-.45f-O.z)/dd.z;V p=add(O,mul(dd,tz));V r2=v(dd.x,dd.y,-dd.z);float fr=.04f+.96f*powf(1-fabsf(dd.z),5);c=add(mul(vid(p.x,p.y),.96f),mul(env(r2),fr*.55f));if(pane2(p.x,p.y)>.6f)c=v(.004f,.004f,.004f);}
   else{V p=add(O,mul(dd,T));V n=nor(p,.0035f+.0004f*T);float ao=1;{int u;for(int g=1;g<5;g++){float h=.10f*g;ao-=mx(h-map(add(p,mul(n,h)),&u),0)*(1.25f/g);}}ao=cl(ao,.10f,1);
    V al,f0;float gl,spk;
    if(m<2){float x=p.x+(m?31:0),y=p.y;float w=fb(x*.55f+3,y*.07f)*2-1;float g=fb((x+w*.8f)*5.5f,y*.32f);float fi=fb(x*46.f+w*9,y*1.3f);float po=vn(x*120.f,y*6.f);float k1=cl(.15f+.75f*g+.28f*(fi-.5f),0,1);al=mixv(v(.060f,.021f,.0085f),v(.245f,.098f,.036f),k1);al=mul(al,1-.45f*sst(.80f,.93f,po)*sst(.4f,.7f,fi));
      {float kx=p.x,ky=p.y+.95f;if(m==0&&fabsf(kx)<.42f&&ky>-.72f&&ky<.42f&&p.z<.12f)al=mul(al,.05f+.10f*sst(-.10f,-.42f,ky));}      // inside the keyhole it is dark
      n=nrm(add(n,v((fi-.5f)*.055f+(po-.5f)*.03f,0,0)));f0=v(.045f,.045f,.045f);gl=70;spk=.10f;}
    else{float w=fb(p.x*2.2f,p.y*2.2f+p.z);float sc=vn(p.x*55+p.y*9,p.y*70)*.5f+vn(p.x*9,p.y*150)*.5f;al=v(.020f,.012f,.005f);f0=m==2?mixv(v(.62f,.38f,.14f),v(.96f,.68f,.30f),sst(.25f,.7f,w)):mixv(v(.55f,.40f,.24f),v(.92f,.74f,.48f),sst(.25f,.7f,w));f0=mul(f0,1-.16f*sc);n=nrm(add(n,mul(v(sc-.5f,vn(p.x*61,p.y*47)-.5f,0),.035f)));if(m==2)n=nrm(add(n,v((fb(p.x*2.6f+7,p.y*2.6f+p.z*2)-.5f)*.22f,(fb(p.x*2.6f+31,p.y*2.6f)-.5f)*.22f,0)));gl=90;spk=m==2?.15f:.10f;}
    float gr=occ(p);V LP=add(v(-7.5f,8.0f,9.5f),v((rf(&s)-.5f)*4.2f,(rf(&s)-.5f)*5.f,(rf(&s)-.5f)*1.5f));V l=sub(LP,p);float D2=dot(l,l);l=mul(l,1/sqrtf(D2));float nl=mx(dot(n,l),0);float sh=nl>0?shade_(add(p,mul(n,.006f)),l,9):0;V LC=mul(v(1.f,.90f,.76f),430.f/D2*sh*gr);
    V hv=nrm(sub(l,dd));float sp=powf(mx(dot(n,hv),0),gl)*(gl+8)*.04f;c=had(LC,add(mul(al,nl),mul(f0,sp*nl*(m<2?1.f:.35f))));
    c=add(c,had(al,mul(v(.42f,.40f,.40f),ao*(.55f+.45f*gr))));
    {V gp=v(-1.8f,5.8f,-.2f);V gd=sub(gp,p);float g2=dot(gd,gd);gd=mul(gd,1/sqrtf(g2));c=add(c,had(GLOW,mul(add(al,mul(f0,.10f)),mx(dot(n,gd)+.25f,0)*7.f/(g2+2.f)*ao)));}   // daylight that comes in through the pane
    V rd=sub(dd,mul(n,2*dot(dd,n)));rd=nrm(add(rd,mul(v(rf(&s)-.5f,rf(&s)-.5f,rf(&s)-.5f),spk*2)));if(rd.z<.02f)rd.z=fabsf(rd.z)+.02f;float fr=1-mx(-dot(dd,n),0);fr=fr*fr*fr*fr*fr;V Fr=add(f0,mul(sub(v(1,1,1),f0),fr*(m<2?.35f:.8f)));
    V E;float T2;int m2;if(m>=2&&(rd.z<.12f||p.z<.9f)&&march(add(p,add(mul(n,.05f),mul(rd,.10f))),rd,6,34,&T2,&m2)){V h=add(p,mul(rd,T2));E=m2<2?mul(v(.16f,.065f,.026f),.55f*gr+.2f):mul(v(.50f,.32f,.13f),.5f*gr+.15f);if(m2==2&&pane2(h.x,h.y)<0)E=GLOW;}else E=mul(env(rd),(.35f+.65f*ao)*(.45f+.55f*gr));if(m==2)E=mul(E,.18f+1.35f*sst(.22f,.78f,fb(p.x*.9f+3,p.y*2.1f+p.z*.7f)));
    c=add(c,had(E,Fr));}
   float mm=mx(c.x,mx(c.y,c.z));if(mm>7)c=mul(c,7/mm);A=add(A,c);}
  float*q=o+((long)j*W+i)*3;q[0]=A.x/spp;q[1]=A.y/spp;q[2]=A.z/spp;}}
