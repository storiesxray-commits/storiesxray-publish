/* engine/bed: striped bed linen in window light, instant photos, folded paper hearts and embroidery. Own ray tracer: lens, motion blur, soft shadows.
   gcc -O3 -march=native -ffast-math -fopenmp bed.c -o bed -lm      (header[23]: 1 = hearts only on black, 2 = their coverage)   bed W H SPP cloth.f32(N*N*2: height,stitch) photos.rgb(2*760*660*3) < frames > bgr8 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static inline V v(float x,float y,float z){V a={x,y,z};return a;}static inline V ad(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V su(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mu(V a,float s){return v(a.x*s,a.y*s,a.z*s);}static inline V mm(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);}static inline float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V nr(V a){return mu(a,1/sqrtf(dt(a,a)+1e-20f));}static inline V cr(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline unsigned hu(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}static inline float rf(unsigned*s){*s=*s*1664525u+1013904223u;return(hu(*s)&0xffffff)/16777216.f;}
#define N 1792
#define SZ 8.f
#define MH 110
#define TS 8
static float*C;static unsigned char*PT;static float O0=-4.f,O1=-3.f;
static inline float bl(int k,float x,float y){x=(x-O0)/SZ*N-.5f;y=(y-O1)/SZ*N-.5f;x=cl(x,0,N-1.01f);y=cl(y,0,N-1.01f);int i=x,j=y;x-=i;y-=j;const float*q=C+2L*((long)j*N+i)+k;return(q[0]*(1-x)+q[2]*x)*(1-y)+(q[2*N]*(1-x)+q[2*N+2]*x)*y;}
typedef struct{V p,ax,ay,az;float s,b;}X;                         /* position, axes, size, fold or curl */
static X mk(const float*a,const float*b,float u){X r;float q[8];for(int i=0;i<8;i++)q[i]=a[i]+(b[i]-a[i])*u;r.p=v(q[0],q[1],q[2]);float cy=cosf(q[3]),sy=sinf(q[3]);V x=v(cy,sy,0),y=v(-sy,cy,0),z=v(0,0,1);V k=v(cosf(q[5]),sinf(q[5]),0);float c=cosf(q[4]),s=sinf(q[4]);V*e[3]={&x,&y,&z};for(int i=0;i<3;i++){V w=*e[i];*e[i]=ad(ad(mu(w,c),mu(cr(k,w),s)),mu(k,dt(k,w)*(1-c)));}r.ax=x;r.ay=y;r.az=z;r.s=q[6];r.b=q[7];return r;}
static X HT[TS][MH],PH[TS][2];static int NHT;
static inline float hrt(float x,float y){x=fabsf(x);y+=.08f;float a=x*x+y*y-.62f*.62f;(void)a; /* heart, about 1 wide */ float px=x*1.18f,py=y*1.18f+.42f;if(py+px>1){float dx=px-.25f,dy=py-.75f;return sqrtf(dx*dx+dy*dy)-.353553f;}float d1=px*px+(py-1)*(py-1);float m=fmaxf(px+py,0)*.5f;float d2=(px-m)*(px-m)+(py-m)*(py-m);return sqrtf(fminf(d1,d2))*(px>py?1:-1);}
static int hheart(const X*h,V o,V d,float*tm,V*n,float*ed,float*ux){V oc=su(o,h->p);float R=h->s*.78f;float b=dt(oc,d),c=dt(oc,oc)-R*R;if(b*b<c)return 0;if(-b+sqrtf(b*b-c)<1e-4f)return 0;int hit=0;V lo=v(dt(oc,h->ax),dt(oc,h->ay),dt(oc,h->az)),ld=v(dt(d,h->ax),dt(d,h->ay),dt(d,h->az));float is=1/h->s;
  for(int k=0;k<2;k++){float sg=k?1:-1;float den=ld.z-sg*h->b*ld.x;if(fabsf(den)<1e-6f)continue;float t=-(lo.z-sg*h->b*lo.x)/den;if(t<1e-4f||t>=*tm)continue;float x=(lo.x+ld.x*t)*is,y=(lo.y+ld.y*t)*is;if(x*sg<0)continue;float s=hrt(x*sqrtf(1+h->b*h->b),y);if(s>0)continue;*tm=t;hit=1;if(n){V w=nr(ad(h->az,mu(h->ax,-sg*h->b)));*n=dt(w,d)>0?mu(w,-1):w;*ed=-s;*ux=x;}}return hit;}
static float QX[TS][MH+16],QY[TS][MH+16],QZ[TS][MH+16],QR[TS][MH+16];
/* which hearts can this ray touch at all: eight spheres at a time */
static inline int cand(int T,V o,V d,int*L){float m[MH+16];int n=(NHT+7)&~7;const float*x=QX[T],*y=QY[T],*z=QZ[T],*r=QR[T];for(int i=0;i<n;i++){float a=o.x-x[i],b=o.y-y[i],c=o.z-z[i];float q=a*d.x+b*d.y+c*d.z;m[i]=r[i]-(a*a+b*b+c*c-q*q);}int k=0;for(int i=0;i<NHT;i++)if(m[i]>=0)L[k++]=i;return k;}
static int hphoto(const X*h,V o,V d,float*tm,V*n,float*pu,float*pv){V oc=su(o,h->p);float R=.80f*h->s;float b=dt(oc,d),c=dt(oc,oc)-R*R;if(b*b<c)return 0;V lo=v(dt(oc,h->ax),dt(oc,h->ay),dt(oc,h->az)),ld=v(dt(d,h->ax),dt(d,h->ay),dt(d,h->az));float hw=.5f*h->s,hh=.5f*h->s*760/660;float t=-lo.z/(ld.z+(ld.z<0?-1e-7f:1e-7f));for(int i=0;i<4;i++){float x=lo.x+ld.x*t,y=lo.y+ld.y*t;float z=h->b*(x*x*.8f+y*y*.5f-.10f*h->s*h->s);t=(z-lo.z)/(ld.z+(ld.z<0?-1e-7f:1e-7f));}if(t<1e-4f||t>=*tm)return 0;float x=lo.x+ld.x*t,y=lo.y+ld.y*t;float r=.012f*h->s;float qx=fmaxf(fabsf(x)-hw+r,0),qy=fmaxf(fabsf(y)-hh+r,0);if(qx*qx+qy*qy>r*r)return 0;*tm=t;if(n){V w=nr(ad(ad(h->az,mu(h->ax,-2*h->b*x*.8f)),mu(h->ay,-2*h->b*y*.5f)));*n=dt(w,d)>0?mu(w,-1):w;*pu=(x/hw+1)*.5f;*pv=(1-y/hh)*.5f;}return 1;}
static int hcloth(V o,V d,float*tm){if(d.z>-1e-4f)return 0;float t=-(o.z-.02f)/d.z;for(int i=0;i<7;i++){V p=ad(o,mu(d,t));float h=bl(0,p.x,p.y);t+=(h-p.z)/d.z*.85f;}if(t<1e-4f||t>=*tm)return 0;*tm=t;return 1;}
static int occ(int T,V o,V d,float mx,float*through){float t=mx;for(int i=0;i<2;i++)if(hphoto(&PH[T][i],o,d,&t,0,0,0))return 1;t=mx;int L_[MH],nl=cand(T,o,d,L_);for(int q=0;q<nl;q++)if(hheart(&HT[T][L_[q]],o,d,&t,0,0,0)){*through=.12f;return 2;}return 0;}
static void tex(int i,float u,float w,float*c){float x=cl(u*660-.5f,0,658.9f),y=cl(w*760-.5f,0,758.9f);int a=x,b=y;x-=a;y-=b;const unsigned char*q=PT+(long)i*760*660*3+(b*660L+a)*3;for(int k=0;k<3;k++){float r=((q[k]*(1-x)+q[k+3]*x)*(1-y)+(q[k+1980]*(1-x)+q[k+1983]*x)*y)/255;c[k]=r*r*(.3f+.7f*r)*.0f+powf(r,2.2f);}}
int main(int c,char**a){int W=atoi(a[1]),H=atoi(a[2]),SP=atoi(a[3]);C=malloc(8L*N*N);PT=malloc(2L*760*660*3);FILE*f=fopen(a[4],"rb");if(fread(C,8,(long)N*N,f)!=(size_t)N*N)return 1;fclose(f);f=fopen(a[5],"rb");if(!fread(PT,3,2L*760*660,f))return 1;fclose(f);
  float h[32];static float P0[MH+2][8],P1[MH+2][8];float*O=malloc(12L*W*H);unsigned char*B=malloc(3L*W*H);int fr=0;
  while(fread(h,4,32,stdin)==32){NHT=(int)h[0];if(fread(P0,32,NHT+2,stdin)!=(size_t)NHT+2||fread(P1,32,NHT+2,stdin)!=(size_t)NHT+2)break;for(int t=0;t<TS;t++){float u=(t+.5f)/TS;for(int i=0;i<2;i++)PH[t][i]=mk(P0[i],P1[i],u);for(int i=0;i<NHT;i++){HT[t][i]=mk(P0[i+2],P1[i+2],u);X*q=&HT[t][i];QX[t][i]=q->p.x;QY[t][i]=q->p.y;QZ[t][i]=q->p.z;QR[t][i]=q->s*q->s*.6084f;}}
  V c0=v(h[1],h[2],h[3]),a0=v(h[4],h[5],h[6]),c1=v(h[7],h[8],h[9]),a1=v(h[10],h[11],h[12]);float fv=tanf(h[13]*.5f),foc=h[14],ap=h[15],sunx=h[16],sung=h[17],fill=h[18],st0=h[19],st1=h[20],roll=h[21],ex=h[22];V L=nr(v(-.62f,.50f,.62f));fr++;
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float R[3]={0,0,0};unsigned sd=hu(x*1973+y*9277+fr*26699)|1;
    for(int s=0;s<SP;s++){float tt=(s+rf(&sd))/SP;int T=(int)(tt*TS)%TS;V cam=ad(c0,mu(su(c1,c0),tt)),aim=ad(a0,mu(su(a1,a0),tt));V fw=nr(su(aim,cam)),ri=nr(cr(fw,v(sinf(roll),0,cosf(roll)))),up=cr(ri,fw);float px=((x+rf(&sd))-W*.5f)/(H*.5f)*fv,py=-((y+rf(&sd))-H*.5f)/(H*.5f)*fv;V d=ad(fw,ad(mu(ri,px),mu(up,py)));V F=ad(cam,mu(d,foc));float r=ap*sqrtf(rf(&sd)),q=6.2832f*rf(&sd);V o=ad(cam,ad(mu(ri,r*cosf(q)),mu(up,r*sinf(q))));d=nr(su(F,o));
      float t=1e9f;V n;int k=0;float e=0,ux=0,u=0,w=0;int id=0;if(h[23]<.5f&&hcloth(o,d,&t))k=1;for(int i=0;i<2;i++)if(h[23]<.5f&&hphoto(&PH[T][i],o,d,&t,&n,&u,&w)){k=2;id=i;}int L_[MH],nl=cand(T,o,d,L_);for(int q=0;q<nl;q++)if(hheart(&HT[T][L_[q]],o,d,&t,&n,&e,&ux)){k=3;id=L_[q];}
      float col[3];if(h[23]>1.5f){float a_=k?1/ex:0;R[0]+=a_;R[1]+=a_;R[2]+=a_;continue;}if(!k&&h[23]>.5f)continue;if(!k){float g=ss(-.25f,.5f,d.z);col[0]=.16f*(1-g)+.10f;col[1]=.12f*(1-g)+.07f;col[2]=.10f*(1-g)+.06f;for(int i=0;i<3;i++)R[i]+=col[i]*fill;continue;}
      V p=ad(o,mu(d,t));V al;float sp=.02f,gl=30,tr=0,ao=1;
      if(k==1){float E=.006f;float hx=(bl(0,p.x+E,p.y)-bl(0,p.x-E,p.y))/(2*E),hy=(bl(0,p.x,p.y+E)-bl(0,p.x,p.y-E))/(2*E);float px_=p.x+.05f*sinf(p.y*1.7f)+.03f*bl(0,p.x,p.y)*4;float S=px_/.062f;float fr_=S-floorf(S);float str=ss(.30f,.36f,fr_)*ss(.72f,.66f,fr_);float dist=t*fv/H*2/.0042f;float mic=cl(1.6f-dist*1.1f,0,1);float wx=sinf(px_*1500),wy=sinf(p.y*1500);
        n=v(-hx-mic*.22f*wx*(wy>0?1:.3f)-.16f*cosf(S*6.2832f)*(.6f+.4f*sinf(p.y*46+7*sinf(floorf(S)*2.1f))),-hy-mic*.22f*wy-.10f*cosf(p.y*46+7*sinf(floorf(S)*2.1f))*(1-str),1);n=nr(n);al=v(.74f,.745f,.76f);V bl_=v(.38f,.46f,.62f);al=ad(mu(al,1-.62f*str),mu(bl_,.62f*str));al=mu(al,1-.10f*mic*(.5f-.5f*wx*wy));
        float q0=bl(1,p.x,p.y);int side=p.x>0;float am=side?st1:st0;float lx=p.x-(side?.60f:-.60f);float wp=ss(am*1.24f-.10f,am*1.24f-.16f,(lx+.55f));q0*=wp;if(q0>.02f){float th=(p.x*.8f+p.y*.62f)*210;float a_=ss(.25f,.6f,q0);float c_=cosf(th);n=nr(ad(mu(n,1),v(-.55f*c_*.8f*a_,-.55f*c_*.62f*a_,0)));V rd=mu(v(.66f,.030f,.055f),.72f+.36f*sinf(th));al=ad(mu(al,1-a_),mu(rd,a_*(.70f+.30f*c_)));sp=.02f+.05f*a_;}
        ao=cl(1+bl(0,p.x,p.y)*2.2f-(bl(0,p.x+.12f,p.y)+bl(0,p.x-.12f,p.y)+bl(0,p.x,p.y+.12f)+bl(0,p.x,p.y-.12f))*.55f,.35f,1.1f);}
      else if(k==2){float C_[3];tex(id,u,w,C_);al=v(C_[2],C_[1],C_[0]);int im=u>.045f&&u<.955f&&w>.04f&&w<.83f;sp=im?.16f:.03f;gl=im?120:20;}
      else{float m=.90f+.20f*(hu(id*77+5)&255)/255.f;al=mu(v(.70f,.016f,.040f),m);if(e<.030f)al=ad(mu(al,.72f),v(.10f,.03f,.03f));al=mu(al,1-.14f*expf(-ux*ux*900));tr=.42f;sp=.035f;gl=18;}
      V po=ad(p,mu(n,.0025f));/* sun through a window, soft edge, bars */
      float r1=rf(&sd),r2=rf(&sd)*6.2832f;V l1=nr(cr(L,v(0,0,1))),l2=cr(L,l1);V Ld=nr(ad(L,ad(mu(l1,.055f*sqrtf(r1)*cosf(r2)),mu(l2,.055f*sqrtf(r1)*sinf(r2)))));float gx=p.x-p.z*L.x/L.z-sunx,gy=p.y-p.z*L.y/L.z;float rx=gx*.94f+gy*.34f,ry=-gx*.34f+gy*.94f;float wn=ss(-1.55f,-1.38f,rx)*ss(1.55f,1.38f,rx)*ss(-2.3f,-2.1f,ry)*ss(2.4f,2.2f,ry);wn*=1-.80f*(ss(.105f,.045f,fabsf(rx))+ss(.105f,.045f,fabsf(ry-.1f)))*.8f;wn=h[23]>.5f?1:cl(wn,0,1);
      float ndl=dt(n,Ld);float vis=0,th=0;if(wn*sung>.01f){int oc=occ(T,ndl>0?po:su(p,mu(n,.0025f)),Ld,4,&th);vis=oc==0?1:oc==2?th:0;}
      float lit=(ndl>0?ndl:0)*vis+tr*fabsf(ndl)*(ndl>0?0:1)*vis;V hv=nr(su(Ld,d));float spc=sp*powf(fmaxf(dt(n,hv),0),gl)*vis*(ndl>0)*gl*.12f;
      float z=rf(&sd),ph=rf(&sd)*6.2832f;V b1=nr(cr(n,fabsf(n.z)<.9f?v(0,0,1):v(1,0,0))),b2=cr(n,b1);float rs=sqrtf(z);V ad_=ad(ad(mu(b1,rs*cosf(ph)),mu(b2,rs*sinf(ph))),mu(n,sqrtf(1-z)));float th2=0;int oa=occ(T,po,ad_,.9f,&th2);V sky=v(.62f,.70f,.86f);float up_=cl(.62f+.55f*ad_.z+.25f*(-ad_.x),.1f,1.4f);V am=mu(sky,up_*fill*ao);if(oa==1)am=mu(v(.30f,.28f,.27f),fill*.35f);if(oa==2)am=mu(v(.42f,.05f,.06f),fill*.55f);
      if(k==2&&u>.045f&&u<.955f&&w<.83f){V rl=su(d,mu(n,2*dt(d,n)));float g=ss(.35f,.9f,rl.z)*.05f*(.4f+.6f*ss(-.2f,.6f,-rl.x));spc+=g;}
      V sun=mu(v(1.f,.74f,.46f),2.9f*wn*sung);V E=ad(am,mu(sun,lit));V bounce=mu(v(.85f,.70f,.55f),.16f*sung*fmaxf(0,.4f-n.z*.4f+.2f));E=ad(E,bounce);
      float fr2=.04f*powf(1-fabsf(dt(n,d)),3);R[2]+=al.x*E.x+sun.x*spc+fr2*fill;R[1]+=al.y*E.y+sun.y*spc+fr2*fill;R[0]+=al.z*E.z+sun.z*spc+fr2*fill;}
    float*o=O+3L*((long)y*W+x);for(int i=0;i<3;i++)o[i]=R[i]/SP*ex;}
  #pragma omp parallel for
  for(long i=0;i<3L*W*H;i++){float x=O[i];if(h[23]>1.5f){B[i]=(unsigned char)(255*cl(x,0,1)+.5f);continue;}x=x*(2.51f*x+.03f)/(x*(2.43f*x+.59f)+.14f);B[i]=(unsigned char)(255*powf(cl(x,0,1),1/2.2f)+.5f);}
  fwrite(B,3,(long)W*H,stdout);fflush(stdout);}
  return 0;}
