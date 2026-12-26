// The chat as a landscape: her message is a building of light, the reply is a pit. SDF ray marcher, reflections, soft shadows, motion blur.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define S static inline
S V v(float x,float y,float z){V a={x,y,z};return a;}
S V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} S V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
S V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} S V mm(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}
S float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} S float len(V a){return sqrtf(dot(a,a));} S V nrm(V a){return mul(a,1/len(a));}
S V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
S float cl(float x,float a,float b){return x<a?a:x>b?b:x;} S float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
S float mix(float a,float b,float k){return a+(b-a)*k;}
S unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
S float h3(int x,int y,int z){return hs((unsigned)x*73856093u^(unsigned)y*19349663u^(unsigned)z*83492791u)/4294967296.f;}
static float noise(V p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float x=p.x-i,y=p.y-j,z=p.z-k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
#define H(a,b,c) h3(i+a,j+b,k+c)
 return mix(mix(mix(H(0,0,0),H(1,0,0),x),mix(H(0,1,0),H(1,1,0),x),y),mix(mix(H(0,0,1),H(1,0,1),x),mix(H(0,1,1),H(1,1,1),x),y),z);}
static float fbm(V p){return .5f*noise(p)+.25f*noise(mul(p,2.03f))+.125f*noise(mul(p,4.1f))+.0625f*noise(mul(p,8.3f));}
static unsigned char *Tm,*Ts,*Th;
static float tex(unsigned char*T,int w,int h,float u,float q){if(u<0||u>=1||q<0||q>=1)return 0;float x=u*w-.5f,y=q*h-.5f;int i=floorf(x),j=floorf(y);x-=i;y-=j;
#define A(a,b) T[(int)cl(j+b,0,h-1)*w+(int)cl(i+a,0,w-1)]
 return mix(mix(A(0,0),A(1,0),x),mix(A(0,1),A(1,1),x),y)/255.f;}
// scene state, one per thread
typedef struct{float t;V dp[3];float de[3];V sp;float sa,sb;float seen,dots,lean,step;V cam,f,r,u;float foc;float cs,sn,cb,sb2;} St;
static const V Mc={.55f,1.05f,-6.9f}; static const V Mh={7.5f,1.0f,2.75f};   // her message
static const float Hx=-.6f,Hz=2.1f,Hw=6.5f,Hd=3.2f,Px=2.3f,Pz=5.72f;         // the pit, the person
S float rb2(float x,float z,float w,float d,float r){x=fabsf(x)-w+r;z=fabsf(z)-d+r;float a=x>0?x:0,b=z>0?z:0;return sqrtf(a*a+b*b)+fminf(fmaxf(x,z),0)-r;}
S float bub(float x,float z){float d=rb2(x,z,Hw,Hd,1.7f);   // reply shape: tail bottom left
 float tx=x+Hw-.35f,tz=z-Hd+.55f;float e=fmaxf(fmaxf(-(tx+.95f)*.8f-(-tz)*.0f,tz-.55f),(tx*.62f-tz*-.0f)-.9f);e=fmaxf(e,-(tz+ .9f)-(tx+.95f)*.9f);return fminf(d,e);}
S float rbox(V p,V b,float r){V q=v(fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r);V m=v(fmaxf(q.x,0),fmaxf(q.y,0),fmaxf(q.z,0));return len(m)+fminf(fmaxf(q.x,fmaxf(q.y,q.z)),0)-r;}
S float cap(V p,V a,V b,float r1,float r2){V pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);return len(sub(pa,mul(ba,h)))-mix(r1,r2,h);}
S float smin(float a,float b,float k){float h=fmaxf(k-fabsf(a-b),0)/k;return fminf(a,b)-h*h*k*.25f;}
static float person1(V q,const St*s);
static float person(V p,const St*s){return person1(mul(sub(p,v(Px+s->sa,0,Pz+s->sa*.25f)),1/.84f),s)*.84f;}
static float person1(V q,const St*s){float bd=len(sub(q,v(0,1.05f,0)))-1.5f;if(bd>1)return bd;
 float L=s->lean,st=s->step;q.z-=st*.55f;   // leans over the edge, then steps back
 V hip=v(0,1.0f,0),ch=v(0,1.55f,-L*.22f),hd=v(.0f,1.93f,-L*.40f);
 float d=cap(q,hip,ch,.20f,.215f);d=smin(d,cap(q,v(-.19f,1.62f,-L*.24f),v(.19f,1.62f,-L*.24f),.10f,.10f),.12f);
 d=smin(d,cap(q,v(0,.62f,.03f),v(0,1.15f,0),.27f,.2f),.12f);               // coat
 d=smin(d,cap(q,ch,hd,.08f,.07f),.05f);d=smin(d,len(sub(q,hd))-.155f,.03f);d=fminf(d,len(sub(q,add(hd,v(0,.03f,.03f))))-.17f);
 d=fminf(d,cap(q,v(-.11f,.75f,0),v(-.13f,.07f,-.05f-st*.0f),.10f,.065f));d=fminf(d,cap(q,v(.11f,.75f,0),v(.14f,.07f,.12f+st*.25f),.10f,.065f));
 d=fminf(d,cap(q,v(-.13f,.05f,-.05f),v(-.13f,.05f,-.2f),.06f,.05f));d=fminf(d,cap(q,v(.14f,.05f,.12f+st*.25f),v(.14f,.05f,-.03f+st*.25f),.06f,.05f));
 float a=.12f+.5f*st;V e1=v(-.32f-a*.5f,1.27f,.0f-L*.15f),e2=v(.32f+a*.5f,1.27f,0-L*.15f);
 d=smin(d,cap(q,v(-.22f,1.6f,-L*.24f),e1,.075f,.062f),.05f);d=smin(d,cap(q,e1,v(-.33f-a,1.02f+a*.45f,-.1f-L*.2f),.06f,.05f),.03f);
 d=smin(d,cap(q,v(.22f,1.6f,-L*.24f),e2,.075f,.062f),.05f);d=smin(d,cap(q,e2,v(.33f+a,1.02f+a*.45f,-.1f-L*.2f),.06f,.05f),.03f);return d;}
S V toslab(V p,const St*s){V q=sub(p,s->sp);float y=q.y*s->cs+q.z*s->sn,z=-q.y*s->sn+q.z*s->cs;float x=q.x*s->cb+y*s->sb2;y=-q.x*s->sb2+y*s->cb;return v(x,y,z);}
static float slab(V p,const St*s){V q=toslab(p,s);float bd=len(q)-7.6f;if(bd>1.5f)return bd;float h=bub(q.x,q.z)+.34f;float w=fabsf(q.y)-.42f+.12f;float a=fmaxf(h+.12f,0),b=fmaxf(w,0);float d=fminf(fmaxf(h+.12f,w),0)+sqrtf(a*a+b*b)-.12f;return d;}
S float dotsd(V p,const St*s,int*k){float m=1e9;for(int i=0;i<3;i++){float d=len(sub(p,s->dp[i]))-.86f;if(d<m){m=d;*k=i;}}return m;}
S float ground(V p){float h=bub(p.x-Hx,p.z-Hz);if(p.y<.3f&&h<1.5f){float y=-p.y;if(y>.55f){float r=fbm(v(p.x*.9f,p.y*.55f,p.z*.9f));h+=.55f*(r-.45f)*ss(.55f,1.6f,y);
   float b=y/3.1f+.35f*r;b=b-floorf(b);h-=.22f*ss(.0f,.12f,b)*ss(.5f,.3f,b)*ss(.6f,1.4f,y);}else h-=.05f*ss(.12f,.2f,y);}
 float a=p.y,b=-h;float r=.09f;float k=fmaxf(r-fabsf(a-b),0)/r;return fmaxf(a,b)+k*k*r*.25f;}
// ids: 1 ground/pit 2 message 3 person 4 slab 5 dots
static float map(V p,const St*s,int*id){float g=ground(p)*.82f,d=g;*id=1;float a=rbox(sub(p,Mc),Mh,1.15f);if(a<d){d=a;*id=2;}
 a=person(p,s);if(a<d){d=a;*id=3;}int k;a=dotsd(p,s,&k);if(a<d){d=a;*id=5;}return d;}
static float mapS(V p,const St*s,int sk,int fl){float d=fl?p.y+.6f:ground(p)*.82f;d=fmaxf(d,fl?.05f:-9);if(fl)d=1e9f;d=fminf(d,person(p,s));if(sk)d=fminf(d,rbox(sub(p,Mc),Mh,1.15f));return d;}
static V grad(V p,const St*s,int id){float e=.004f*(1+.03f*len(sub(p,s->cam)));V k[4]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}},n={0,0,0};int q;
 for(int i=0;i<4;i++){V o=add(p,mul(k[i],e));float d=id==1?ground(o):id==2?rbox(sub(o,Mc),Mh,1.15f):id==3?person(o,s):id==4?slab(o,s):dotsd(o,s,&q);n=add(n,mul(k[i],d));}return nrm(n);}
static float shad(V o,V l,float mx,float k,const St*s,int sk){float r=1,t=.06f;int fl=o.y>-.05f;for(int i=0;i<34&&t<mx;i++){float h=mapS(add(o,mul(l,t)),s,sk,fl);if(h<.0015f)return 0;r=fminf(r,k*h/t);t+=cl(h,.05f,2.2f);}return ss(0,1,r);}
static const V MINT={.20f,.93f,.80f};
static V glow(V o,V d,float T,const St*s){int p_in=o.y<3; // light hanging in the air
 V c={0,0,0};V L[4]={{-4,2.6f,-5.2f},{.6f,2.6f,-5.0f},{5,2.6f,-5.2f}};for(int i=0;i<3;i++){V q=sub(o,L[i]);float b=dot(d,q),cc=dot(q,q)-b*b+.8f,h=1/sqrtf(cc);c=add(c,mul(MINT,.011f*h*(atanf((T+b)*h)-atanf(b*h))));}
 for(int i=0;i<3;i++){V q=sub(o,s->dp[i]);float b=dot(d,q),cc=dot(q,q)-b*b+.9f,h=1/sqrtf(cc);c=add(c,mul(v(1.f,.86f,.62f),(p_in?.007f:.014f)*s->de[i]*h*(atanf((T+b)*h)-atanf(b*h))));}return c;}
static V sky(V d){float y=fmaxf(d.y,0);return mul(v(.012f,.02f,.03f),1-.6f*y);}
static V shade(V o,V d,const St*s,int dep,float rn);
static int march(V o,V d,const St*s,float mx,float*T,int*id){float t=.02f;if(o.y>3.1f&&d.y<0)t=(3.0f-o.y)/d.y;for(int i=0;i<150&&t<mx;i++){V p=add(o,mul(d,t));float h=map(p,s,id);if(h<.0007f*t+.0006f){*T=t;return 1;}t+=h;}*T=mx;return 0;}
static V light(V p,V n,V alb,float rough,V d,const St*s){V c={0,0,0};
 for(int i=0;i<2;i++){V Lp=v(cl(p.x+(i?1.6f:-1.6f),-5.6f,6.6f),i?1.9f:1.0f,-4.15f);V l=sub(Lp,p);float D=len(l);l=mul(l,1/D);float nl=dot(n,l);if(nl<=0)continue;float sh=shad(add(p,mul(n,.02f)),l,D-.3f,7,s,0);if(sh<=0)continue;V hv=nrm(sub(l,d));float sp=powf(fmaxf(dot(n,hv),0),mix(90,10,rough))*mix(1.4f,.15f,rough);
  float at=6.5f/(D*D+2.6f);if(p.y>-.06f&&n.y>.8f)sp=0;c=add(c,mul(mm(MINT,add(mul(alb,nl),v(sp,sp,sp))),at*sh));}
 for(int i=0;i<3;i++){V l=sub(s->dp[i],p);float D=len(l);l=mul(l,1/D);float nl=dot(n,l);if(nl<=0||s->de[i]<.01f)continue;float at=17.f*s->de[i]/(D*D+1.5f);if(at<.004f)continue;float sh=shad(add(p,mul(n,.02f)),l,D-1.f,7,s,0);V hv=nrm(sub(l,d));float sp=powf(fmaxf(dot(n,hv),0),mix(90,10,rough))*mix(1.2f,.12f,rough);c=add(c,mul(mm(v(1.f,.90f,.72f),add(mul(alb,nl),v(sp,sp,sp))),at*sh));}
 {V l=nrm(v(-.45f,.85f,.38f));float nl=dot(n,l);if(nl>0){float sh=shad(add(p,mul(n,.02f)),l,26,9,s,1);V hv=nrm(sub(l,d));float sp=powf(fmaxf(dot(n,hv),0),mix(70,8,rough))*mix(.8f,.1f,rough);c=add(c,mul(mm(v(.50f,.66f,1.f),add(mul(alb,nl),v(sp,sp,sp))),.62f*sh*((p.y>-.06f&&n.y>.8f)?.55f:1.f)));}}
 return c;}
static V shade(V o,V d,const St*s,int dep,float rn){float T;int id;V bg=sky(d);float mx=dep?70:120;if(!march(o,d,s,mx,&T,&id)){if(d.y<0){float q=o.y>0?-o.y/d.y:0;if(o.y<=0||bub(o.x+d.x*q-Hx,o.z+d.z*q-Hz)<0)bg=v(0,0,0);}return add(bg,glow(o,d,fminf(T,70),s));}
 V p=add(o,mul(d,T)),n=grad(p,s,id),c={0,0,0};
 if(id==1){int top=p.y>-.06f&&n.y>.8f;V alb;float rough;
  if(top){float g=fbm(mul(p,.35f));alb=mul(v(.030f,.040f,.055f),.75f+.6f*g);rough=.25f;
   // fine panel lines of the screen, at real scale
   float gx=fabsf(p.x/1.6f-floorf(p.x/1.6f+.5f))*1.6f,gz=fabsf(p.z/1.6f-floorf(p.z/1.6f+.5f))*1.6f;float ln=ss(.035f,.0f,fminf(gx,gz));alb=mul(alb,1-.55f*ln);
   n=nrm(add(n,v((noise(mul(p,3.1f))-.5f)*.018f,0,(noise(add(mul(p,3.1f),v(9,1,4)))-.5f)*.018f)));}
  else{float y=-p.y;float f=fbm(v(p.x*1.6f,p.y*2.2f,p.z*1.6f));alb=mul(v(.060f,.066f,.070f),.25f+1.5f*f);if(y<.55f)alb=v(.16f,.30f,.30f);rough=.75f;n=nrm(add(n,mul(v(fbm(mul(p,3))-.47f,fbm(add(mul(p,3),v(5,2,1)))-.47f,fbm(add(mul(p,3),v(1,7,3)))-.47f),.9f*ss(.4f,1.f,y))));}
  c=light(p,n,alb,rough,d,s);
  if(!top){float y=-p.y;float ao=expf(-y*.10f);c=mul(c,ao);c=add(c,mul(mm(MINT,alb),1.6f*expf(-y*.30f)));float rim=ss(.55f,.12f,y)*ss(-.02f,.06f,y);c=add(c,mul(MINT,.50f*rim));}
  if(top){float h=bub(p.x-Hx,p.z-Hz);c=add(c,mul(MINT,.62f*ss(.13f,.03f,h)*ss(-.05f,.02f,h)+.05f*expf(-fmaxf(h,0)*1.1f)));
   float tt=tex(Ts,1024,320,(p.x-3.5f)/4.8f,(p.z+3.95f)/1.5f)*s->seen;c=add(c,mul(v(1,1,1),1.5f*tt));
   tt=tex(Th,1024,320,(p.x+7.4f)/8.4f,(p.z+15.6f)/2.625f);c=add(c,mul(v(.95f,.97f,1.f),.6f*tt));
   if(dep==0){float fr=.05f+.75f*powf(1-fmaxf(-dot(d,n),0),4.f);V r=sub(d,mul(n,2*dot(d,n)));r=nrm(add(r,mul(v(h3(p.x*977,p.z*991,rn*1e6)-.5f,0,h3(p.z*983,p.x*971,rn*1e6+7)-.5f),.035f)));c=add(c,mul(shade(add(p,mul(n,.03f)),r,s,1,rn),fr));}}
 }else if(id==2){V q=sub(p,Mc);float u=(q.x+Mh.x)/(2*Mh.x),w=(q.z+Mh.z)/(2*Mh.z);float face=n.y>.6f;float edge=1-fmaxf(-dot(n,d),0);float dep2=cl((q.y+Mh.y)/(2*Mh.y),0,1);
  V in=mul(MINT,mix(.30f,.60f,dep2)*(.86f+.28f*fbm(mul(p,.6f))));c=add(in,mul(v(.7f,1,.95f),.30f*edge*edge*edge));if(face){float x=q.x/(2*Mh.x)*1.06f+.5f,y2=(q.z-.40f)/(2*Mh.z)*(.86f)+.5f;float tt=tex(Tm,2048,640,x,y2);c=v(mix(c.x,.002f,tt),mix(c.y,.014f,tt),mix(c.z,.016f,tt));}
  (void)u;(void)w;
 }else if(id==3){float hd=p.y/.84f;V alb=hd>1.78f?v(.10f,.075f,.06f):hd<.62f?v(.05f,.06f,.09f):v(.55f,.17f,.05f);c=light(p,n,alb,.8f,d,s);c=add(c,mul(alb,.10f));float rim=powf(1-fmaxf(-dot(n,d),0),3);c=add(c,mul(MINT,.55f*rim*fmaxf(0,.4f-n.z*.6f)));
 }else if(id==4){V alb=mul(v(.19f,.23f,.30f),.8f+.4f*fbm(mul(toslab(p,s),1.3f)));c=light(p,n,alb,.35f,d,s);c=add(c,mul(alb,.05f));float e=powf(1-fmaxf(-dot(n,d),0),3);c=add(c,mul(v(.4f,.6f,.7f),.35f*e));V q=toslab(p,s);if(q.y>.2f)for(int i=0;i<3;i++){float D=len(v(q.x-(i-1)*2.35f,0,q.z));c=add(c,mul(v(.8f,.9f,1),s->dots*.38f*expf(-fmaxf(D-.6f,0)*1.5f)));}
 }else{int k;dotsd(p,s,&k);float ph=.55f+.45f*sinf(s->t*11.f-k*1.25f);float e=fmaxf(-dot(n,d),0);float q=.18f+.82f*powf(e,1.4f);float w=fbm(mul(sub(p,s->dp[k]),2.6f));c=mul(v(1.f,.90f-.16f*(1-e),.72f-.34f*(1-e)),(.03f+s->de[k]*2.5f)*q*(.80f+.42f*w));c=add(c,mul(MINT,.10f*powf(1-e,3)*fmaxf(0,-n.z)));}
 float fg=expf(-T*.0045f);c=mul(c,fg);if(o.y>0&&p.y>-.1f){float q=ss(24,95,T);c=add(mul(c,1-q),mul(sky(v(0,0,0)),q));}return add(c,glow(o,d,fminf(T,70),s));}
static void state(St*s,float t){memset(s,0,sizeof *s);s->t=t;float T0=1.60f;
 for(int i=0;i<3;i++){float Ti=T0+i*.085f,q=fmaxf(t-Ti,0);s->dp[i]=v(Hx+(i-1)*2.75f+.25f*q*(i-1),1.75f+.24f*fmaxf(0,sinf(t*9.f-i*1.05f))*ss(T0,T0-.2f,t)-37.f*q*q,Hz+.1f);
  float ph=.62f+.38f*sinf(t*9.f-i*1.05f);float fl=t>Ti-.12f&&t<Ti?((int)(t*60)%3?.22f:1.1f):1;s->de[i]=t<Ti?ph*fl:.85f*expf(-q*.9f);}
 s->seen=t<.2334f?.0f:t<.3001f?1.9f:1+.9f*expf(-(t-.30f)*7);s->lean=.9f-ss(T0,T0+.22f,t)*1.2f;s->step=ss(T0+.02f,T0+.3f,t);s->sa=2.6f*ss(T0+.10f,T0+.55f,t);
 float k=ss(-.35f,1.55f,t);k=k-ss(-.35f,1.55f,0);k/=1-ss(-.35f,1.55f,0);float an=k*1.5707963f;   // a crane: starts low behind her, already moving, and rises until the pit reads as a message
 V c=v(mix(4.4f,.55f,k),mix(7.5f,18.6f,sinf(an*.98f)/sinf(1.5394f)),mix(13.9f,13.0f,k));V ta=v(mix(.95f,.0f,k),mix(-.9f,-.5f,k),mix(-1.3f,.55f,k));
 float d=cl((t-1.55f)/1.17f,0,1);float mv=ss(0,.80f,d);c=add(mul(c,1-mv),mul(v(Hx+.15f,c.y,Hz+.5f),mv));c.y-=26.f*powf(d,2.2f);
 float lk=ss(.0f,.6f,d);ta=add(mul(ta,1-lk),mul(v(Hx,c.y-22,Hz-.8f),lk));
 s->cam=c;s->f=nrm(sub(ta,c));V up=v(sinf(mix(-.05f,.09f,k)-.36f*d),1-lk*.999f,-.35f-lk);s->r=nrm(cross(s->f,up));s->u=cross(s->r,s->f);s->foc=1.0f/tanf(mix(mix(37.5f,27.5f,ss(0,1.35f,t)),41.f,ss(.1f,1,d))*M_PI/180);}
int main(int c,char**a){int W=atoi(a[1]),H=W*16/9,f0=atoi(a[2]),f1=atoi(a[3]),st=atoi(a[4]),spp=atoi(a[5]);
 Tm=malloc(2048*640);Ts=malloc(1024*320);Th=malloc(1024*320);FILE*f=fopen("msg.raw","rb");fread(Tm,1,2048*640,f);fclose(f);f=fopen("seen.raw","rb");fread(Ts,1,1024*320,f);fclose(f);f=fopen("head.raw","rb");fread(Th,1,1024*320,f);fclose(f);
 float*o=malloc(W*H*12);for(int fr=f0;fr<f1;fr+=st){St ss_[16];for(int i=0;i<spp;i++)state(ss_+i,(fr+(i+.5f)/spp*.55f)/60.f);
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){V C={0,0,0};float w0=h3(x,y,fr*0+11),w1=h3(x,y,29);float mn=1e9,mxx=-1e9;int n=0;for(int i=0;i<spp;i++){if(i==4&&mxx-mn<.006f+.03f*mn)break;n++;const St*s=ss_+(i*3+(int)(w0*spp))%spp;float jx=fmodf(.5f+i*.7548777f,1),jy=fmodf(.5f+i*.5698403f,1);
   float px=((x+jx)*2/W-1)*W/(float)H,py=1-(y+jy)*2/H;V d=nrm(add(add(mul(s->r,px),mul(s->u,py)),mul(s->f,s->foc)));V k=shade(s->cam,d,s,0,h3(x,y,i));k=v(fminf(k.x,4),fminf(k.y,4),fminf(k.z,4));{float q=1/(1+fmaxf(k.x,fmaxf(k.y,k.z)));k=mul(k,q);}C=add(C,k);float Y=k.x+k.y+k.z;mn=fminf(mn,Y);mxx=fmaxf(mxx,Y);}
   C=mul(C,1.f/n);{float m=fmaxf(C.x,fmaxf(C.y,C.z));C=mul(C,1/(1-fminf(m,.8f)));};float*q=o+(y*W+x)*3;q[0]=C.x;q[1]=C.y;q[2]=C.z;}
 char n[64];sprintf(n,"h%04d.f32",fr);f=fopen(n,"wb");fwrite(o,1,W*H*12,f);fclose(f);fprintf(stderr,"%d ",fr);}return 0;}
