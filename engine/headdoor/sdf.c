// triangles -> signed distance grid (pseudo-normal sign from nearest triangle, band limited), then blur is left to sampling
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef struct{float x,y,z;}V;
static V S(V a,V b){return(V){a.x-b.x,a.y-b.y,a.z-b.z};}static V A(V a,V b){return(V){a.x+b.x,a.y+b.y,a.z+b.z};}static V M(V a,float s){return(V){a.x*s,a.y*s,a.z*s};}static float D(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static V X(V a,V b){return(V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static V cp(V p,V a,V b,V c){V ab=S(b,a),ac=S(c,a),ap=S(p,a);float d1=D(ab,ap),d2=D(ac,ap);if(d1<=0&&d2<=0)return a;V bp=S(p,b);float d3=D(ab,bp),d4=D(ac,bp);if(d3>=0&&d4<=d3)return b;float vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return A(a,M(ab,d1/(d1-d3)));V q=S(p,c);float d5=D(ab,q),d6=D(ac,q);if(d6>=0&&d5<=d6)return c;float vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return A(a,M(ac,d2/(d2-d6)));float va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0)return A(b,M(S(c,b),(d4-d3)/((d4-d3)+(d5-d6))));float dn=1/(va+vb+vc);return A(a,A(M(ab,vb*dn),M(ac,vc*dn)));}
int main(){const float h=.0085f,ox=-1.6f,oy=4.9f,oz=-.9f;const int nx=377,ny=352,nz=300,R=22;FILE*f=fopen("tri.f32","rb");fseek(f,0,2);long n=ftell(f)/36;rewind(f);V*T=malloc(n*36);fread(T,36,n,f);
 long N=(long)nx*ny*nz;float*d=malloc(N*4),*bst=malloc(N*4);for(long i=0;i<N;i++){d[i]=9;bst[i]=0;}
 for(long t=0;t<n;t++){V a=T[3*t],b=T[3*t+1],c=T[3*t+2];V nn=X(S(b,a),S(c,a));float l=sqrtf(D(nn,nn));if(l<1e-12)continue;nn=M(nn,1/l);
#define LO(m,o,N_) (int)fmaxf(0,floorf((fminf(a.m,fminf(b.m,c.m))-o)/h)-R)
#define HI(m,o,N_) (int)fminf(N_-1,ceilf((fmaxf(a.m,fmaxf(b.m,c.m))-o)/h)+R)
  for(int k=LO(z,oz,nz);k<=HI(z,oz,nz);k++)for(int j=LO(y,oy,ny);j<=HI(y,oy,ny);j++)for(int i=LO(x,ox,nx);i<=HI(x,ox,nx);i++){V p={ox+i*h,oy+j*h,oz+k*h};V q=cp(p,a,b,c),r=S(p,q);float e=sqrtf(D(r,r)),s=D(r,nn);long I=((long)k*ny+j)*nx+i;float ad=fabsf(d[I]),w=fabsf(s)/(e+1e-9f);if(e<ad-1e-5f||(e<ad+1e-5f&&w>bst[I])){d[I]=s<0?-e:e;bst[I]=w;}}}
 // outside / inside for the far cells: flood along x from the border
 unsigned char*o=calloc(N,1);long*st=malloc(N*8),sp=0;
#define PU(I) if(!o[I]&&d[I]>.004f){o[I]=1;st[sp++]=I;}
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){PU((long)j*nx+i)PU(((long)(nz-1)*ny+j)*nx+i)}
 while(sp){long I=st[--sp];int i=I%nx,j=(I/nx)%ny,k=I/nx/ny;if(i>0)PU(I-1)if(i<nx-1)PU(I+1)if(j>0)PU(I-nx)if(j<ny-1)PU(I+nx)if(k>0)PU(I-(long)nx*ny)if(k<nz-1)PU(I+(long)nx*ny)}
 for(long I=0;I<N;I++){if(d[I]>8.9f)d[I]=o[I]?h*R:-h*R;else if(!o[I]&&d[I]>.004f)d[I]=-fabsf(d[I]);}   // cavities (mouth, sockets) are solid wood
 f=fopen("head.sdf","wb");fwrite(d,4,N,f);fclose(f);return 0;}
