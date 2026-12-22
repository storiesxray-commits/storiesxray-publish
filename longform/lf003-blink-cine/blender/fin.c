#include <math.h>
static float LUT[65537]; static int ini=0;
void fin(const float*c,const float*gr,const float*vg,unsigned char*o,int n,const float*p){ /* p: exp con sat vig sh3 hi3 grain black */
 if(!ini){for(int i=0;i<=65536;i++)LUT[i]=powf(i/65536.f,1/2.2f);ini=1;}
 float E=p[0],C=p[1],S=p[2],V=p[3],G=p[10],B=p[11];
 #pragma omp parallel for num_threads(2) schedule(static,8192)
 for(int i=0;i<n;i++){float r=c[i*3]*E,g=c[i*3+1]*E,b=c[i*3+2]*E;float l=.2126f*r+.7152f*g+.0722f*b,m=fmaxf(r,fmaxf(g,b));float d=(m-1.2f)/9;d=d<0?0:d>.75f?.75f:d;float x[3]={r*(1-d)+l*d*1.25f,g*(1-d)+l*d*1.25f,b*(1-d)+l*d*1.25f};
  for(int k=0;k<3;k++){float q=x[k];q=(q*(2.51f*q+.03f))/(q*(2.43f*q+.59f)+.14f);q=q<0?0:q>1?1:q;q=q<.002f?powf(q,1/2.2f):LUT[(int)(q*65536)];q=(q-.42f)*C+.42f;x[k]=q<0?0:q>1?1:q;}
  l=.3f*x[0]+.59f*x[1]+.11f*x[2];float vv=1-V*vg[i],gg=gr[i]*G*(1-.6f*l);
  for(int k=0;k<3;k++){float q=l+(x[k]-l)*S;q*=p[4+k]*(1-l)+p[7+k]*l;q=q*vv+B+gg;q=q<0?0:q>1?1:q;o[i*3+k]=(unsigned char)(q*255+.5f);}}}
