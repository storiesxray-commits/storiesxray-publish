/* engine/ring: xr076. A steering wheel, the rings of the ear and three small stage sets, in one ray-marched world.
   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC ring.c -o ring.so -lm
   render(out RGBA float (linear, premultiplied), W,H, scene, cam[16], p[32], spp) */
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define S static inline
S V v(float x,float y,float z){V a={x,y,z};return a;}S V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}S V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}S V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);}S V had(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
S float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}S float len(V a){return sqrtf(dot(a,a));}S V nrm(V a){return mul(a,1/(len(a)+1e-9f));}S V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
S float cl(float x,float a,float b){return x<a?a:x>b?b:x;}S float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}S float mixf(float a,float b,float t){return a+(b-a)*t;}S V mix(V a,V b,float t){return add(a,mul(sub(b,a),t));}
S float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
S unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}S float hs(int a,int b,int c){return(hu(a*73856093u^b*19349663u^c*83492791u)&0xffffff)/16777216.f;}
S float n2(float x,float y,int sd){int i=floorf(x),j=floorf(y);x-=i;y-=j;x=x*x*(3-2*x);y=y*y*(3-2*y);return mixf(mixf(hs(i,j,sd),hs(i+1,j,sd),x),mixf(hs(i,j+1,sd),hs(i+1,j+1,sd),x),y);}
S V rx(V p,float a){float c=cosf(a),s=sinf(a);return v(p.x,c*p.y-s*p.z,s*p.y+c*p.z);}S V ry(V p,float a){float c=cosf(a),s=sinf(a);return v(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);}S V rz(V p,float a){float c=cosf(a),s=sinf(a);return v(c*p.x-s*p.y,s*p.x+c*p.y,p.z);}
S float box(V p,V b,float r){V q=v(fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r);return len(v(fmaxf(q.x,0),fmaxf(q.y,0),fmaxf(q.z,0)))+fminf(fmaxf(q.x,fmaxf(q.y,q.z)),0)-r;}
S float ell(V p,V r){V q=v(p.x/r.x,p.y/r.y,p.z/r.z),g=v(q.x/r.x,q.y/r.y,q.z/r.z);float k=len(q);return k*(k-1)/(len(g)+1e-9f);}
S float cyl(V p,float r,float h,float e){float a=hypotf(p.x,p.z)-r+e,b=fabsf(p.y)-h+e;return hypotf(fmaxf(a,0),fmaxf(b,0))+fminf(fmaxf(a,b),0)-e;}
S float cap(V p,V a,V b,float r){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-r;}
S float tor(V p,float R,float r){float a=hypotf(p.x,p.y)-R;return hypotf(a,p.z)-r;}         /* ring in the xy plane */
#define PI 3.14159265f
typedef struct{int sc;const float*p;}C;
typedef struct{float d;int m;V q;}Hh;                                            /* m = material, q = local point */
enum{NONE,FLOOR,LIQ,PAINT,DARK,TYRE,ROAD,GRASS,LEAF,WOOD,SKINP,RED,CREAM,SOUP,METAL,SCREEN,WHITE,GLASS,BEAM,LAMP};
S void put(Hh*h,float d,int m,V q){if(d<h->d){h->d=d;h->m=m;h->q=q;}}
static float carD(V p,Hh*h){                                                    /* nose at +x, 1.0 long, stands on y=0 */
  float bb=box(sub(p,v(0,.17f,0)),v(.56f,.2f,.27f),.02f);if(bb>.25f){if(bb<h->d){h->d=bb;h->m=PAINT;h->q=p;}return bb;}
  float b=box(sub(p,v(0,.125f,0)),v(.50f,.065f,.205f),.055f);b=smin(b,ell(sub(p,v(.10f,.135f,0)),v(.42f,.075f,.200f)),.05f);
  V c=sub(p,v(-.06f,.185f,0));float g=ell(c,v(.34f,.135f,.172f));g=fmaxf(g,-(p.y-.14f));float d=smin(b,g,.045f);
  for(int s=-1;s<2;s+=2){float w=hypotf(p.x-.31f*s,p.y-.075f)-.088f;d=fmaxf(d,-fmaxf(w,.12f-fabsf(p.z)));}
  put(h,d,PAINT,p);
  V q=v(fabsf(p.x+.0f)-.31f,p.y-.075f,fabsf(p.z)-.172f);V r=v(q.x,q.z,q.y);put(h,cyl(r,.075f,.032f,.014f),TYRE,r);return d;}
static V fig(float p2){return v(0,p2,0);}
static float organ(V s,float gr){                                                  /* a J-shaped stomach: dome, body, bend, exit */
  float d=ell(sub(s,v(.26f,.10f,0)),v(.44f-gr,.52f-gr,.38f-gr));d=smin(d,ell(sub(rz(s,.35f),v(.02f,-.42f,0)),v(.40f-gr,.46f-gr,.35f-gr)),.30f);d=smin(d,cap(s,v(-.18f,-.62f,0),v(-.52f,-.50f,0),.215f-gr),.26f);d=smin(d,cap(s,v(-.52f,-.50f,0),v(-.74f,-.26f,.02f),.120f-gr),.14f);return d;}
static Hh map(V p,const C*c){Hh h={1e9f,NONE,p};const float*P=c->p;
  switch(c->sc){
  case 0:{put(&h,tor(p,1.f,P[2]),LIQ,p);break;}
  case 1:{                                                                       /* the three rings: P[0..2]=ring angle, P[3..5]=liquid angle, P[6]=spread 0..1, P[7] sway */
    float k=P[6];V a=p;put(&h,tor(a,1.f,.105f),LIQ,a);
    if(k>.001f){V b=sub(p,v(0,-.0f,0));b=v(b.z,b.y,-b.x);b=sub(b,v(-.75f*k,.42f*k,0));h.q=h.q;float d=tor(b,.86f*k+.02f,.095f*k);if(d<h.d){h.d=d;h.m=LIQ+100;h.q=mul(b,1/(.86f*k+.02f));}
      V e=v(p.x,p.z,-p.y);e=sub(e,v(.55f*k,-.78f*k,.55f*k));d=tor(e,.74f*k+.02f,.09f*k);if(d<h.d){h.d=d;h.m=LIQ+200;h.q=mul(e,1/(.74f*k+.02f));}
      float s=len(sub(p,v(.62f*k,-.86f*k,-.35f*k)))-.40f*k;s=smin(s,cap(p,v(.62f*k,-.86f*k,-.35f*k),v(1.05f*k,-1.55f*k,.25f*k),.20f*k),.25f);(void)s;}
    break;}
  case 3:{                                                                       /* turntable: P0 disc angle, P1 car lean, P2 beam 0..1, P3 warm(0 eyes)/mint(1 ears), P4 car bob, P5 beam start */
    float f=p.y+.30f;put(&h,f,FLOOR,p);float bb=cyl(sub(p,v(0,-.15f,0)),2.1f,.62f,.02f);if(bb>.5f){put(&h,bb+.1f,GRASS,p);break;}
    V q=ry(p,P[0]);float r=hypotf(q.x,q.z);float base=cyl(sub(q,v(0,-.17f,0)),1.95f,.13f,.03f);int rd=fabsf(r-1.36f)<.29f;put(&h,base,q.y<-.052f?WOOD:rd?ROAD:GRASS,q);
    for(int i=0;i<9;i++){float a=i*.698f+.25f*sinf(i*5.f),R=i%3==0?.12f+.10f*i:.40f+.42f*hs(i,2,3);float sc=.75f+.5f*hs(i,7,1);V t=sub(q,v(R*cosf(a),-.04f,R*sinf(a)));{float bt=fmaxf(hypotf(t.x,t.z)-.21f,t.y-.66f);if(bt>h.d||bt>.12f){if(bt>0&&bt+.03f<h.d)put(&h,bt+.03f,LEAF,t);continue;}}put(&h,cap(t,v(0,0,0),v(0,.16f*sc,0),.018f),WOOD,t);float l=len(sub(t,v(0,.27f*sc,0)))-.125f*sc;l=smin(l,len(sub(t,v(.05f,.37f*sc,.02f)))-.085f*sc,.05f);put(&h,l+.006f*sinf(t.x*60)*sinf(t.y*60)*sinf(t.z*60),LEAF,t);}
    V k=sub(p,v(0,-.037f+P[4],1.36f));k=rx(k,P[1]);carD(k,&h);
    break;}
  case 4:{                                                                       /* cabin on a rail: P0 x of the cabin, P1 lean of people, P2 sick 0..1, P3 lamp, P4 people shown */
    put(&h,p.y,FLOOR,p);put(&h,fminf(box(sub(p,v(0,.06f,.42f)),v(4.5f,.035f,.04f),.01f),box(sub(p,v(0,.06f,-.42f)),v(4.5f,.035f,.04f),.01f)),METAL,p);
    {float x=p.x-floorf(p.x/.5f+.5f)*.5f;if(fabsf(p.x)<4.5f)put(&h,box(v(x,p.y-.02f,p.z),v(.07f,.025f,.62f),.01f),WOOD,p);}
    V q=sub(p,v(P[0],.16f,0));float o=box(sub(q,v(0,.86f,0)),v(.98f,.94f,.74f),.05f);if(o>.3f){put(&h,o+.06f,METAL,q);break;}
    float hull=fmaxf(box(sub(q,v(0,.86f,0)),v(.94f,.86f,.68f),.12f),-box(sub(q,v(0,.86f,.30f)),v(.85f,.77f,.86f),.09f));put(&h,hull,METAL,q);
    for(int r=1;r<3;r++)put(&h,box(sub(q,v(0,.09f+.15f*r,-.06f-.22f*r)),v(.84f,.15f*r,.16f),.02f),WOOD,q);
    for(int w=-1;w<2;w+=2)for(int s=-1;s<2;s+=2)put(&h,cyl(v(q.x-.62f*w,q.z-.42f*s,q.y+.02f),.10f,.04f,.015f),TYRE,v(0,0,0));
    put(&h,box(sub(q,v(0,1.56f,.40f)),v(.34f,.04f,.06f),.02f),LAMP,q);
    for(int row=0;row<3;row++){int n=row==1?5:6;float dx=.265f;float x0=-(n-1)*.5f*dx;int i=(int)cl(floorf((q.x-x0)/dx+.5f),0,n-1);for(int j=i-1;j<=i+1;j++){if(j<0||j>=n)continue;int id=row*6-(row==2)+j;if(id>=P[4])continue;V t=sub(q,v(x0+j*dx,row?.09f+.30f*row:.09f,.20f-.255f*row));float a=P[1]*(.8f+.5f*hs(id,3,9));t=rz(t,a*ss(0,.3f,t.y));
        float b=cap(t,v(0,.07f,0),v(0,.19f,0),.082f);b=smin(b,len(sub(t,v(0,.345f,0)))-.085f,.03f);if(b<h.d){h.d=b;h.m=SKINP+100*(1+id);h.q=t;}}}
    break;}
  case 5:{                                                                       /* stomach set: P0 mushroom y, P1 shown, P2 level, P3 squeeze, P4 alarm, P5 mushroom turn, P6 rings shown, P7 mint ring angle, P8 slosh, P9 liquid of ring, P10 t, P11 mushroom x */
    put(&h,p.y+1.15f,FLOOR,p);
    V s=p;float sq=1+P[3];s.x*=sq;s.z*=sq;float in=organ(s,.05f);
    float sf=P[2]+.045f*sinf(s.x*5+P[10]*4.1f)*P[8]+.03f*sinf(s.z*7+P[10]*5.3f)*P[8]+.12f*s.x*sinf(P[10]*2.6f)*P[8];put(&h,fmaxf(in,(p.y-sf)*.85f),SOUP,p);
    put(&h,cyl(sub(p,v(.1f,-1.08f,0)),.62f,.08f,.03f),WOOD,p);put(&h,cyl(sub(p,v(.1f,-.96f,0)),.05f,.12f,.01f),METAL,p);
    if(P[1]>0){V m=mul(sub(p,v(P[11],P[0],0)),1/.60f);if(len(m)<.6f){m=ry(rz(m,.25f*sinf(P[5]*1.3f)),P[5]);float st=cap(m,v(0,-.20f,0),v(.01f,.02f,0),.055f+.02f*ss(.0f,-.2f,m.y));put(&h,st*.6f,CREAM,m);float cp=ell(m,v(.235f,.19f,.235f));cp=fmaxf(cp,-(m.y+.01f+.05f*(1-ss(0,.22f,hypotf(m.x,m.z)))));cp=fmaxf(cp,-ell(sub(m,v(0,-.03f,0)),v(.20f,.08f,.20f)))-.008f;put(&h,cp*.6f,RED,m);}else put(&h,(len(m)-.4f)*.6f,CREAM,m);}
    if(P[6]>0){float k=P[6];V a=sub(p,v(-.40f,1.78f,.0f));a=ry(a,.35f);put(&h,tor(a,.34f*k,.040f*k),WHITE,a);V b=sub(p,v(.40f,1.78f,.0f));b=ry(b,-.35f);float d=tor(b,.34f*k,.046f*k);if(d<h.d){h.d=d;h.m=LIQ;h.q=mul(b,1/(.34f*k));}}
    break;}
  }return h;}
static float glassD(V p,const C*c){const float*P=c->p;                            /* clear shells, drawn over the opaque picture */
  if(c->sc==5){V s=p;float sq=1+P[3];s.x*=sq;s.z*=sq;float in=organ(s,0);float tu=cap(p,v(-.02f,.25f,0),v(-.12f,1.30f,0),.155f);float d=smin(in,tu,.16f);d=fmaxf(d,p.y-1.22f);return d;}
  return 1e9f;}
S V N(V p,const C*c,float e){V n=v(0,0,0);static const float s[4][3]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}};for(int i=0;i<4;i++){V d=v(s[i][0],s[i][1],s[i][2]);n=add(n,mul(d,map(add(p,mul(d,e)),c).d));}return nrm(n);}
S V Ng(V p,const C*c){V n=v(0,0,0);static const float s[4][3]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}};for(int i=0;i<4;i++){V d=v(s[i][0],s[i][1],s[i][2]);n=add(n,mul(d,glassD(add(p,mul(d,.002f)),c)));}return nrm(n);}
S V env(V d,V key,V fill){                                                      /* a dark studio with one big soft window, a strip and a low glow */
  V c=mul(fill,.10f+.16f*ss(-.4f,1,d.y));V a=nrm(v(-.55f,.75f,.45f));V u=nrm(cross(a,v(0,1,0))),w=cross(u,a);float z=dot(d,a);if(z>0){float x=dot(d,u)/z,y=dot(d,w)/z;float s=ss(.62f,.42f,fabsf(x))*ss(.42f,.26f,fabsf(y));s*=.55f+.45f*ss(.015f,.03f,fabsf(x));c=add(c,mul(key,3.4f*s));}
  float st=ss(.10f,.02f,fabsf(d.x-.80f))*ss(-.35f,.0f,d.y)*ss(.9f,.5f,d.y);return add(c,mul(fill,2.0f*st));}
static float EK=1,OFF=0,GAP=0;static int WHT=0;   /* OFF: where the liquid hangs (slosh); GAP: arc between the mark on the glass and the drop of dye */
static V liquid(V q,V n,V d,float ga,float fa,float r,V key,V fill,float gain,float fillk,float*al){       /* q in ring units, r = tube radius: glass with streaked liquid; ga = glass marks, fa = liquid */
  float u=atan2f(q.y,q.x),rr=hypotf(q.x,q.y)-1,w=atan2f(q.z,rr);float fac=fabsf(dot(n,d));
  float uf=u-fa;float a=uf/(2*PI);a-=floorf(a);float x=a*46,y=w/PI*2.2f+1.5f*n2(a*9,3,4);
  float s=n2(x*.8f,y*2.2f+7,1)*.6f+n2(x*2.1f,y*5.f,2)*.4f;s=ss(.38f,.80f,s);
  float dh=remainderf(u-fa,2*PI);float wob=.10f*(n2(w*1.6f+3,fa*2,11)-.5f)+.07f*(n2(w*4.f,u*9,12)-.5f);float dye=ss(.21f,.05f,fabsf(dh+wob))*(.55f+.45f*s)+.35f*ss(.42f,.1f,fabsf(dh+2*wob))*s;dye=cl(dye,0,1);
  float depth=powf(fac,.7f);V deep=v(.004f,.075f,.070f),mint=v(.06f,.95f,.66f),hot=v(.80f,1.25f,1.05f);
  V c=add(mul(deep,.6f+.8f*depth),mul(mint,(.05f+.34f*s)*depth*gain));c=add(c,mul(hot,.34f*s*s*s*depth*gain));c=mix(c,mul(v(2.1f,.34f,.10f),.35f+.75f*depth),dye);
  for(int L=0;L<2;L++){float cu=a*(L?64:38),cv=(w/PI+1)*(L?2.5f:1.5f);int i=floorf(cu),j=floorf(cv);float h=hs(i,j,30+L);if(h>.55f){float bx=cu-i-.5f+.3f*(hs(i,j,5)-.5f),by=(cv-j-.5f)*(L?.62f:.75f)+.2f*(hs(i,j,6)-.5f);float R=.10f+.17f*hs(i,j,8);float e=hypotf(bx,by)/R;if(e<1)c=add(c,mul(hot,(.10f+.75f*powf(e,5)+1.4f*ss(.42f,.12f,hypotf(bx/R+.32f,by/R-.32f)))*depth*.75f));}}
  if(fillk<1){float e=ss(fillk*PI-.02f,fillk*PI+.05f,fabsf(remainderf(u-1.1f-OFF,2*PI)));V em=v(.012f,.020f,.024f);c=mix(c,em,e);float ed=expf(-powf((fabsf(remainderf(u-1.1f-OFF,2*PI))-fillk*PI)*22,2));c=add(c,mul(hot,ed*.9f));}
  if(GAP>0){float g=remainderf(ga-fa,2*PI),x0=remainderf(u-fa,2*PI);float in_=(g>0?ss(.16f,.24f,x0)*ss(g-.07f,g-.13f,x0):0)*ss(.62f,.40f,fabsf(w/PI-.0f));c=add(c,mul(v(2.4f,.9f,.25f),GAP*in_*(.35f+.65f*ss(.35f,.5f,fabsf(x0*4.f-floorf(x0*4.f)-.5f)))));}
  {float du=remainderf(u-ga,2*PI);float m=ss(.075f,.066f,fabsf(du));V nk=mul(v(1.02f,1.04f,1.05f),.12f+.75f*powf(fmaxf(dot(n,nrm(v(-.5f,.7f,.6f))),0),1.2f));c=mix(c,nk,m);}
  if(WHT){float du=remainderf(u-ga,2*PI);c=mul(v(.80f,.82f,.85f),.35f+.75f*powf(fmaxf(dot(n,nrm(v(-.4f,.7f,.6f))),0),1.1f));c=mix(c,v(.03f,.035f,.04f),ss(.085f,.075f,fabsf(du)));}
  float fr=.045f+.955f*powf(1-fac,4.5f);V rf=sub(d,mul(n,2*dot(d,n)));c=add(c,mul(env(rf,key,fill),(fr*.9f+.05f)*EK));c=add(c,mul(v(.35f,1.0f,.85f),powf(1-fac,3)*.30f*gain*EK));*al=1;return c;}
S float shadow(V o,V l,const C*c,float mx){float r=1,t=.03f;for(int i=0;i<26&&t<mx;i++){float h=map(add(o,mul(l,t)),c).d;if(h<.0012f)return 0;r=fminf(r,9*h/t);t+=cl(h,.025f,.35f);}return ss(0,1,r);}
S float aoo(V p,V n,const C*c){float a=0,w=1;for(int i=1;i<5;i++){float h=.05f*i;a+=(h-map(add(p,mul(n,h)),c).d)*w;w*=.62f;}return cl(1-2.6f*a,0,1);}
static V trace(V o,V d,const C*c,float*alpha){const float*P=c->p;float t=0;int hit=0;Hh h={0};float tmax=c->sc==0?14:16;
  if(c->sc<=1){float b=dot(o,d),R=c->sc?2.6f:1.3f,q=b*b-dot(o,o)+R*R;if(q<0){*alpha=0;return v(0,0,0);}t=fmaxf(0,-b-sqrtf(q));tmax=-b+sqrtf(q);}
  for(int i=0;i<150&&t<tmax;i++){h=map(add(o,mul(d,t)),c);if(h.d<.0009f*(1+t*.4f)){hit=1;break;}t+=h.d*.88f;}
  V key=v(1.f,.90f,.76f),fill=v(.30f,.62f,.70f);float mt=0;V bg=v(.010f,.022f,.026f);
  if(c->sc==3){mt=P[3];key=mix(v(1.05f,1.0f,.95f),v(.55f,1.05f,.90f),mt*.75f);fill=mix(v(.55f,.60f,.66f),v(.15f,.60f,.55f),mt);bg=mix(v(.075f,.080f,.085f),v(.006f,.030f,.030f),mt);}
  if(c->sc==5){float a=P[4];key=mix(key,v(1.25f,.38f,.25f),a*.7f);fill=mix(fill,v(.60f,.16f,.14f),a*.7f);bg=mix(bg,v(.05f,.008f,.006f),a*.7f);}
  V col=bg;*alpha=0;
  if(!hit){if(c->sc<=1)return v(0,0,0);*alpha=1;col=add(bg,mul(fill,.03f*ss(-.2f,.5f,d.y)));t=16;}
  else{*alpha=1;V p=add(o,mul(d,t));V n=N(p,c,.0014f);int m=h.m%100,id=h.m/100;V L=nrm(v(-.55f,.95f,.55f));
    if(m==LIQ){float ga=P[0],fa=P[1],gain=P[3],fk=P[4];if(c->sc==1){ga=P[id];fa=P[3+id];gain=P[8];fk=1;}if(c->sc==5){ga=P[7];fa=P[9];gain=.9f;fk=1;}float a;col=liquid(h.q,n,d,ga,fa,.1f,key,fill,gain,fk,&a);}
    else{V al=v(.5f,.5f,.5f);float gl=.04f,ro=.5f;V em=v(0,0,0);V q=h.q;
      switch(m){
      case FLOOR:{al=mix(v(.050f,.066f,.070f),v(.17f,.175f,.18f),c->sc==3?(1-mt):0);gl=.03f;break;}
      case PAINT:{al=v(.66f,.68f,.70f);gl=.07f;float wy=q.y;V c0=sub(q,v(-.06f,.185f,0));int win=wy>.198f&&wy<.292f&&(fabsf(n.y)<.80f)&&fabsf(c0.x+.02f)>.012f;if(win){al=v(.012f,.016f,.02f);gl=.10f;}if(q.x<-.455f&&fabsf(wy-.155f)<.018f&&fabsf(q.z)>.06f){em=v(2.2f,.08f,.05f);}if(q.x>.44f&&fabsf(wy-.140f)<.015f&&fabsf(q.z)>.09f)em=v(1.8f,1.75f,1.5f);break;}
      case TYRE:{float r=hypotf(q.x,q.z);al=r<.047f?v(.55f,.56f,.58f):v(.02f,.02f,.022f);if(r<.047f&&c->sc==3){float an=atan2f(q.z,q.x)+P[0]*14;if(sinf(an*5)>.1f)al=v(.05f,.05f,.055f);}break;}
      case ROAD:{float r=hypotf(q.x,q.z),a=atan2f(q.z,q.x);al=mul(v(.050f,.053f,.058f),.8f+.5f*n2(q.x*60,q.z*60,3));if(fabsf(r-1.36f)<.012f&&sinf(a*22)>0)al=v(.75f,.74f,.68f);if(fabsf(fabsf(r-1.36f)-.262f)<.009f)al=v(.62f,.62f,.60f);
        if(P[2]>0){float aw=atan2f(p.x,p.z);float s0=.36f,s1=.36f+1.55f*P[2];if(aw>s0&&aw<s1){float w=ss(.20f,.15f,fabsf(r-1.36f));float ch=fmodf((aw-(fabsf(r-1.36f))*.9f)*7-P[5]*3+6000,1);float k=ss(.0f,.12f,ch)*ss(.62f,.45f,ch);em=mul(v(.10f,1.35f,.95f),w*(.30f+1.5f*k)*ss(s1,s1-.25f,aw)*fminf(1,P[2]*4));}}break;}
      case GRASS:{al=mix(mul(v(.34f,.35f,.36f),1),mul(v(.060f,.16f,.105f),1),mt);al=mul(al,.75f+.5f*n2(q.x*40,q.z*40,5));break;}
      case LEAF:al=mix(v(.42f,.44f,.45f),v(.045f,.20f,.11f),mt);break;
      case WOOD:{float g=n2(q.x*6+q.z*2,q.y*70+q.z*18,8);al=mix(v(.16f,.085f,.045f),v(.33f,.19f,.105f),g);if(c->sc==3)al=mix(v(.30f,.31f,.32f),mul(al,.8f),mt);gl=.05f;break;}
      case METAL:{al=v(.34f,.38f,.40f);gl=.18f;if(c->sc==4&&q.y>.03f&&fabsf(q.x)<1.0f&&fabsf(q.z)<.8f){al=v(.42f,.47f,.49f);gl=.05f;}break;}
      case LAMP:{float k=P[3];al=v(.2f,.2f,.2f);em=mix(v(.05f,.06f,.06f),v(.25f,2.2f,1.55f),k);break;}
      case SKINP:{float k=cl(P[2]*1.5f-.5f*hs(id,4,4),0,1)*(.55f+.45f*hs(id,8,2));al=mix(v(.82f,.62f,.46f),v(.24f,.60f,.16f),k);gl=.05f;break;}
      case RED:{al=v(.62f,.035f,.025f);gl=.06f;for(int i=0;i<14;i++){float a=i*2.4f,z=1-(i+.5f)/14*.92f;V s=v(sqrtf(1-z*z)*cosf(a),z,sqrtf(1-z*z)*sinf(a));V u=nrm(v(q.x/.235f,q.y/.19f,q.z/.235f));if(len(sub(u,s))<.13f+.09f*hs(i,1,1)&&q.y>.0f)al=v(.88f,.84f,.76f);}break;}
      case CREAM:al=v(.74f,.66f,.54f);if(c->sc==1){al=v(.30f,.55f,.52f);}break;
      case SOUP:{al=mix(v(.10f,.42f,.30f),v(.30f,.44f,.05f),P[4]);em=mul(al,.20f);gl=.08f;break;}
      case WHITE:al=v(.92f,.93f,.95f);em=v(.25f,.26f,.28f);break;
      }
      float dif=fmaxf(dot(n,L),0);float sh=dif>0?shadow(add(p,mul(n,.006f)),L,c,5):0;float ao=aoo(p,n,c);V a=mul(key,2.5f*dif*sh);a=add(a,mul(fill,(.42f+.38f*n.y)*ao));a=add(a,mul(key,.10f*ao));float rim=powf(1-fmaxf(-dot(n,d),0),3)*fmaxf(dot(n,nrm(v(.7f,.3f,-.7f))),0);a=add(a,mul(fill,1.6f*rim*ao));
      if(c->sc==4&&(m==SKINP||m==WOOD)&&fabsf(p.x-P[0])<.95f&&p.y>.2f)a=add(a,mul(v(1.0f,.93f,.82f),(.34f+.30f*n.y+.24f*n.z)*(.3f+.7f*ao)));
      if(m==FLOOR){float r=hypotf(p.x,p.z);a=mul(a,.10f+.90f*expf(-r*r*(c->sc==4?.10f:.16f)));}
      col=add(had(al,a),em);float fr=gl+(1-gl)*powf(1-cl(-dot(n,d),0,1),5)*.6f;if(m!=FLOOR&&m!=GRASS&&m!=LEAF&&m!=ROAD&&m!=SKINP){V rf=sub(d,mul(n,2*dot(d,n)));col=add(col,mul(env(rf,key,fill),fr*ao));}
      if(m==SKINP){V rf=sub(d,mul(n,2*dot(d,n)));col=add(col,mul(env(rf,key,fill),fr*ao*.6f));}
      float fg=ss(7.5f,14,t);col=mix(col,bg,fg);(void)ro;}}
  if(c->sc==5){float g=0;int ok=0;for(int i=0;i<90&&g<fminf(t,12);i++){float e=glassD(add(o,mul(d,g)),c);if(e<.001f){ok=1;break;}g+=e*.85f;}
    if(ok&&g<t+.02f){V p=add(o,mul(d,g));V n=Ng(p,c);float f=fmaxf(-dot(n,d),0);float fr=.04f+.96f*powf(1-f,3.4f);V rf=sub(d,mul(n,2*dot(d,n)));col=add(mul(col,1-.55f*fr),add(mul(env(rf,key,fill),fr*.40f+.012f),mul(mix(v(.25f,.95f,.80f),v(1.f,.35f,.2f),P[4]*.7f),.26f*powf(1-f,2.4f))));
      }}
  return col;}
void render(float*O,int W,int H,int sc,const float*cam,const float*p,int spp){C c={sc,p};EK=sc==0?.45f:1;OFF=sc==0?p[5]:0;GAP=sc==0?p[6]:0;WHT=sc==1&&p[9]>.5f;      /* cam: mode0 look-at {0, pos3, aim3, fov, roll, shiftx, shifty}; mode1 fitted {1, R9 (row major), t3, f, x0,y0, px per out px}->uses cam[1..16] */
  int md=cam[0]>.5f;V pos=v(cam[1],cam[2],cam[3]),fw=nrm(sub(v(cam[4],cam[5],cam[6]),pos)),ri=nrm(cross(fw,v(sinf(cam[8]),cosf(cam[8]),0))),up=cross(ri,fw);float fv=tanf(cam[7]*.5f);const float*R=cam+1;
  V to=v(0,0,0);if(md){float a=cam[10],b=cam[11],d=cam[12];to=v(-(R[0]*a+R[3]*b+R[6]*d),-(R[1]*a+R[4]*b+R[7]*d),-(R[2]*a+R[5]*b+R[8]*d));}
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float acc[4]={0,0,0,0};for(int s=0;s<spp;s++){float jx=spp>1?(s*.7548777f-floorf(s*.7548777f)):.5f,jy=spp>1?(s*.5698403f+.25f-floorf(s*.5698403f+.25f)):.5f;V d,o;
      if(!md){float u=((x+jx)-W*.5f)/(H*.5f)*fv+cam[9]*fv,w=-((y+jy)-H*.5f)/(H*.5f)*fv+cam[10]*fv;d=nrm(add(fw,add(mul(ri,u),mul(up,w))));o=pos;}
      else{float a=(cam[14]+(x+jx)*cam[16])/cam[13],b=(cam[15]+(y+jy)*cam[16])/cam[13];d=nrm(v(R[0]*a+R[3]*b+R[6],R[1]*a+R[4]*b+R[7],R[2]*a+R[5]*b+R[8]));o=to;}
      float al;V q=trace(o,d,&c,&al);acc[0]+=fminf(q.x,6);acc[1]+=fminf(q.y,6);acc[2]+=fminf(q.z,6);acc[3]+=al;}
    float*o=O+4L*((long)y*W+x);for(int i=0;i<4;i++)o[i]=acc[i]/spp;}}
