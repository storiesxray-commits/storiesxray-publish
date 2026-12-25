"""The cup that holds a dream (xr068). Photographic worlds: kitchen table with an empty chair, the long table of 268 pairs, the morning sill.
Uses engine/rooms/lib.py (Mitsuba 3 CPU + OIDN + CC0 scans). Light is split in two films: the room, and the glow of the cups (scaled per cup), so any cup can
light or go cold without re-rendering. Run from /tmp/w68:  /opt/rt/bin/python cups.py <shot> [--still t,t] [--w 810]"""
import sys,os,math,numpy as np,cv2
sys.path.insert(0,'/home/claude/repo/engine/rooms'); from lib import *
WARM=np.array([1.,.49,.155])
R_,H_=.043,.092
def lathe(prof,n=96):
    p=np.array(prof); a=np.linspace(0,2*np.pi,n+1); V=np.stack([np.outer(p[:,0],np.cos(a)),np.repeat(p[:,1][:,None],n+1,1),np.outer(p[:,0],np.sin(a))],-1).reshape(-1,3); m=n+1; F=[]
    i,j=np.meshgrid(np.arange(len(p)-1),np.arange(n),indexing='ij'); q=(i*m+j).ravel(); F=np.concatenate([np.stack([q,q+m,q+1],1),np.stack([q+1,q+m,q+m+1],1)]); t=np.gradient(p,axis=0); nr=np.stack([-t[:,1],t[:,0]],1); nr=-nr/np.linalg.norm(nr,axis=1,keepdims=True).clip(1e-9)
    N=np.stack([np.outer(nr[:,0],np.cos(a)),np.repeat(nr[:,1][:,None],m,1),np.outer(nr[:,0],np.sin(a))],-1).reshape(-1,3); return V,F,N
def cup_geo(n=96):
    r=lambda y:R_-.0055*np.exp(-y/.016)+.0008*(y/H_)          # gentle taper to the foot
    o=[(0.,.002),(.030,.002),(.0315,0.),(.0335,0.)]+[(r(y),y) for y in np.linspace(.002,H_-.0015,26)]; c=[(R_-.0004,H_-.0004),(R_-.0016,H_),(R_-.0028,H_-.0006)]; i=[(r(y)-.0036,y) for y in np.linspace(H_-.002,.012,20)]+[(.030,.0065),(0.,.0060)]
    V,F,N=lathe(o+c+i,n)
    # handle: an ear, thicker where it meets the body
    m,k=40,18; Vh=[];Nh=[]
    for a in np.linspace(-1.90,1.90,m):
        cx,cy=R_-.004+.0275*max(np.cos(a)*1.02+.30,-.05),.048+.0265*np.sin(a)*(1+.10*np.cos(a)); tx,ty=-np.sin(a),np.cos(a); nx,ny=np.cos(a),np.sin(a); w=.0043+.0022*(abs(a)/1.9)**4
        for b in np.linspace(0,2*np.pi,k+1): u,v=np.cos(b),np.sin(b); Vh.append((cx+nx*u*w*.80,cy+ny*u*w*.80,v*w*1.30)); Nh.append((nx*u,ny*u,v))
    Vh,Nh=np.array(Vh),np.array(Nh); q=np.array([i*(k+1)+j for i in range(m-1) for j in range(k)]); Fh=np.concatenate([np.stack([q,q+1,q+k+1],1),np.stack([q+1,q+k+2,q+k+1],1)])
    return np.concatenate([V,Vh]),np.concatenate([F,Fh+len(V)]),np.concatenate([N,Nh])
LV=.079
def coffee_geo(n=64,rad=R_-.0032): a=np.linspace(0,2*np.pi,n+1)[:-1]; V=np.concatenate([[[0,LV,0]],np.stack([rad*np.cos(a),np.full(n,LV),rad*np.sin(a)],1)]); F=[[0,1+(i+1)%n,1+i] for i in range(n)]; return V,np.array(F)
def many(geo,P,A):   # merged copies at P (x,z) turned by A
    V,F=geo[0],geo[1]; N=geo[2] if len(geo)>2 else None; Vo=[];No=[];Fo=[]
    for i,((x,z),a) in enumerate(zip(P,A)):
        c,s=np.cos(a),np.sin(a); M=np.array([[c,0,s],[0,1,0],[-s,0,c]]); Vo.append(V@M.T+[x,0,z]); Fo.append(F+i*len(V)); 
        if N is not None: No.append(N@M.T)
    return np.concatenate(Vo),np.concatenate(Fo),(np.concatenate(No) if N is not None else None)
CER=lambda c=(.80,.78,.74):two({'type':'roughplastic','diffuse_reflectance':{'type':'rgb','value':list(c)},'alpha':.07,'nonlinear':True})
COF=two({'type':'roughplastic','diffuse_reflectance':{'type':'rgb','value':[.030,.013,.006]},'alpha':.025})
def cups(S,P,A,glow=None,cof=True,col=(.80,.78,.74),n=96):
    V,F,N=many(cup_geo(n),P,A); S.add(mesh(V,F,None,CER(col),N))
    if cof: V,F,_=many(coffee_geo(),P,A); S.add(mesh(V,F,None,COF,None,em=None if glow is None else tuple(WARM*glow)))
def lampshade(S,c,r=.13,h=.12,e=26.):
    a=[(r*.42,h),(r*.75,h*.80),(r*.97,h*.25),(r,0.),(r-.004,0.),(r*.95,h*.25),(r*.73,h*.78),(.0,h*.93)]; V,F,N=lathe(a,72); S.add(mesh(V+np.array(c),F,None,flat((.05,.055,.05),.45),N)); s=trimesh.creation.icosphere(3,.030); S.add(mesh(s.vertices+np.array(c)+[0,.035,0],s.faces,None,None,s.vertices/.030,em=tuple(np.array([1.,.70,.42])*e)))
def soft(c,to,w,h,em):
    c,to=np.array(c,float),np.array(to,float);n=to-c;n/=np.linalg.norm(n);u=np.cross((0,1,0) if abs(n[1])<.95 else (0,0,1),n);u/=np.linalg.norm(u);v=np.cross(n,u);return quad(c,u*w,v*h,em=tuple(em))
CH,CA='WoodenChair_01',math.pi+.12
def kitchen(kind,cup=True,extra=None):   # kind: room | glow
    S=Scene(); wood=pbr('dark_wood',1.25,rough=.40,tint=(.74,.74,.70),nor=False)
    S.add(rbox((-.62,-.035,-.40),(.62,0,.50),.006,wood)); 
    S.add(quad((0,.4,2.1),(2.6,0,0),(0,1.6,0),pbr('plastered_wall_04',.55,tint=(.50,.42,.34)))); S.add(quad((0,-.74,.6),(0,0,2.4),(2.6,0,0),pbr('dark_wood',.8,rough=.5,tint=(.6,.5,.45))))
    S.put(CH,(0.03,-.74,.80),ry=CA,sc=1.0)
    if extra: extra(S)
    if cup: cups(S,[(0,0)],[-.55],glow=None if kind=='room' else 3.)
    if kind=='room': lampshade(S,(.40,.60,.26),e=330.); S.add(soft((-2.2,.8,-.2),(0,0,.3),.5,.7,(.55,.80,1.35)));S.add(soft((-.62,.85,.30),(0,-.05,.85),.10,.10,(26.,17.,10.)));S.add(soft((.4,1.1,-1.8),(0,0,0),.9,.5,(.50,.40,.30)))
    return S.build()

class Pic:
    """a real take (cut out by matte.py) seen in the coffee: laid out in SCREEN space, like a reflection, never painted on the disc. fill = head height / cup width"""
    def __init__(s,npz,fill=.62,look=(1.9,1.35,.82),up=.0,t0=0.,rate=1.,gam=1.,drops=()):
        s.rate,s.gam,s.drops=rate,gam,drops
        d=np.load(npz);s.v,s.al=d['rgb'],d['a'].astype('f4')/255;s.look=np.array(look,'f4');n=len(s.v);c=[]
        for a in s.al:
            r=np.where((a>.5).sum(1)>8)[0];top=r[0] if len(r) else 0;q=a[top:top+int(a.shape[0]*.34)];w=q.sum(0);c.append(((w*np.arange(len(w))).sum()/max(w.sum(),1e-3),top,np.sqrt(max((w*(np.arange(len(w))-(w*np.arange(len(w))).sum()/max(w.sum(),1e-3))**2).sum()/max(w.sum(),1e-3),1))))
        c=np.array(c);k=np.exp(-.5*(np.arange(-12,13)/5.)**2);k/=k.sum();s.c=np.stack([np.convolve(np.pad(c[:,i],12,'edge'),k,'valid') for i in range(3)],1);s.hd=np.median(s.c[:,2])*4.1;s.fill=fill;s.up=up;s.t0=t0
    def at(s,t):
        q=min(len(s.v)-1.001,max(0,(t*s.rate+s.t0)*30));i=int(q);k=q-i;f=((s.v[i].astype('f4')*(1-k)+s.v[i+1].astype('f4')*k)/255)**(2.2*s.gam);a=(s.al[i]*(1-k)+s.al[i+1]*k)[...,None];a=np.clip(cv2.GaussianBlur(a,(0,0),3)*1.25-.18,0,1)[...,None];h,w=a.shape[:2];return f*s.look*a,s.c[i],s.hd
import subprocess
def picture(cam,W,H,pic,t,k,c=(0,0),scale=1.,off=(0,0),wob=1.):
    """extra light for Film: picture on the coffee of the cup at c, k = strength"""
    im,hc,hd=pic.at(t);h,w=im.shape[:2];zoom=hd/pic.fill;e,r,u,ww,tn=basis(cam);ctr=np.array([c[0],LV,c[1]]);x0,y0,z0=proj(cam,ctr[None],W,H);px=(R_-.0032)/float(z0[0])/tn*H/2*scale;T_=[mi.Float(np.ascontiguousarray(im[...,j]).ravel()) for j in range(3)];E,Rr,U,Wv=[mi.Vector3f(*map(float,q)) for q in(e,r,u,ww)];rad=R_-.0032
    def f(si,al,ok):
        qx,qz=si.p.x-c[0],si.p.z-c[1];rr=dr.sqrt(qx*qx+qz*qz);on=ok&(dr.abs(si.p.y-LV)<4e-4)&(rr<rad*1.001);d=si.p-mi.Point3f(E);z=dr.dot(d,Wv);sx=dr.dot(d,Rr)/z/(tn*W/H)*W/2+W/2;sy=H/2-dr.dot(d,U)/z/tn*H/2
        a=rr/rad;wv=wob*(.018*dr.sin(a*15-t*4.2)*dr.exp(-a*.8)+.012*dr.sin(qz*210+t*2.1)+.010*dr.sin(qx*170-t*1.7+qz*90))
        sp=mi.Float(0)
        for (dx_,dz_,t0_,am) in pic.drops:   # a drop falls: real rings, they bend him and carry a line of light
            q=dr.sqrt(dr.square(qx-dx_)+dr.square(qz-dz_));fr=.004+.062*(t-t0_);
            if t>t0_: en=am*math.exp(-(t-t0_)*1.15);w1=dr.exp(-dr.square((q-fr*.72)/.0085))*dr.sin((q-fr)*1150.);wv=wv+w1*en*.058;sp=sp+dr.square(dr.maximum(w1*(.62-.38*(qz-dz_)/(q+1e-4)),0))*en
        X=((sx-float(x0[0]))/px*.5+wv*.55+off[0])*zoom+float(hc[0]);Y=((sy-float(y0[0]))/px*.5+wv*.8+off[1]+pic.up)*zoom+float(hc[1])+hd*.62;x1=dr.floor(X);y1=dr.floor(Y);fx,fy=X-x1,Y-y1;o=[]
        ix=lambda q:mi.UInt32(dr.clip(q,0,w-1));iy=lambda q:mi.UInt32(dr.clip(q,0,h-1))
        for T0 in T_:
            g=lambda p,q:dr.gather(mi.Float,T0,iy(q)*w+ix(p));o.append((g(x1,y1)*(1-fx)+g(x1+1,y1)*fx)*(1-fy)+(g(x1,y1+1)*(1-fx)+g(x1+1,y1+1)*fx)*fy)
        m=1-dr.square(dr.clip((a-.80)/.20,0,1))*.75;return dr.select(on,mi.Color3f(*o)*m*k+mi.Color3f(1.,.80,.55)*sp*.20,0)
    return f
_ns=np.random.default_rng(3).random((64,64,64)).astype('f4')
def steam(c,cam,W,H,t,at=(0,0),k=1.,col=(1.,.86,.66),hgt=.20,seed=0):
    """thin steam over a cup: two sheets of warped noise that climb and curl"""
    q=4;w,h=W//q,H//q;x0,y0,z0=[float(v[0]) for v in proj(cam,np.array([[at[0],LV,at[1]]]),W,H)];x1,y1,_=[float(v[0]) for v in proj(cam,np.array([[at[0],LV+hgt,at[1]]]),W,H)];e,r,u,ww,tn=basis(cam);px=R_/z0/tn*H/2
    yy,xx=np.mgrid[0:h,0:w].astype('f4')*q;ax=np.array([x1-x0,y1-y0]);L=np.linalg.norm(ax)+1e-6;ax/=L;v=((xx-x0)*ax[0]+(yy-y0)*ax[1])/L;s=((xx-x0)*-ax[1]+(yy-y0)*ax[0])/px
    n=lambda a,b,z:cv2.remap(np.concatenate([_ns[int(z)%64]*(1-z%1)+_ns[int(z+1)%64]*(z%1)]),(a%64).astype('f4'),(b%64).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    o=0
    for j in range(2):
        z=t*.55+j*20+seed;cx=.55*(n(np.full_like(v,3+j*9.),v*2.2-t*.55,z)-.5)*np.clip(v*2.2,0,1.3)*2;wd=.42+.75*np.clip(v,0,1.5);s2=(s-cx)/wd;w1=n(s2*1.3+9,v*3.2-t*.85,z)-.5;f=n(s2*2.6+w1*3.2+j*13,v*3.0-t*1.05+w1*1.6,z);f=np.clip((f-.42)*2.4,0,1)**1.6;o=o+f*np.exp(-(s2*1.15)**2)*np.clip(v*7,0,1)*np.clip(1-v,0,1)**1.5
    o=cv2.GaussianBlur(cv2.resize(o.astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),2.2);return c+(o*k*.30)[...,None]*np.array(col,'f4')
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); io=lambda a,b,x:(lambda q:q*q*q*(q*(q*6-15)+10))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,k:np.array(a,float)*(1-k)+np.array(b,float)*k
def save(p,im): cv2.imwrite(p,(np.clip(im,0,1)*255+.5).astype(np.uint8)[...,::-1])

def steam_many(c,cam,W,H,t,L):
    for (x,z,k,sd,hg) in L: c=steam(c,cam,W,H,t,(x,z),k,seed=sd,hgt=hg)
    return c
RNG=np.random.default_rng(268)
def pairs():
    P=[]
    for j in range(27):
        for i in range(10):
            if (i,j) in((0,26),(9,26)): continue
            P.append(((i-4.5)*.262+RNG.uniform(-.022,.022)+(.05 if j%2 else -.05),j*.185+RNG.uniform(-.015,.015)))
    return np.array(P)
PP=pairs(); PA=RNG.uniform(-.5,.5,268); DARK=np.zeros(268,bool); DARK[RNG.permutation(268)[:37]]=True   # 231 of 268 relight = 86.2 %
NEAR=int(np.argmin(np.hypot(PP[:,0]-.0,PP[:,1]-.70))); 
if DARK[NEAR]: k_=np.where(~DARK)[0][0]; DARK[NEAR]=False; DARK[k_]=True
ALONE=int(np.argmin(np.hypot(PP[:,0]-.10,PP[:,1]-3.1)))
if not DARK[ALONE]: k_=np.where(DARK)[0][0]; DARK[k_]=False; DARK[ALONE]=True
for q in np.where(DARK)[0]:   # its neighbours are lit, so the dark one is seen
    pass
def second(): return PP+np.stack([.098*np.cos(PA),.098*np.sin(PA)],1)
def field(kind,P1=None,P2=None,A1=None,A2=None,lamp=True):
    S=Scene();S.add(quad((0,0,2.4),(0,0,5.),(5.,0,0),pbr('dark_wood',1.0,rough=.42,tint=(.60,.60,.58),nor=False)))
    P1=PP if P1 is None else P1;P2=second() if P2 is None else P2;r=np.random.default_rng(5);A1=r.uniform(0,6.28,len(P1)) if A1 is None else A1;A2=r.uniform(0,6.28,len(P2)) if A2 is None else A2
    if len(P1): cups(S,P1,A1,n=48)
    cups(S,P2,A2,glow=None if kind=='room' else 3.2,n=48)
    if kind=='room' and lamp: S.add(soft((-3.4,3.0,4.4),(0,0,2.),1.5,1.1,(6.,7.4,10.)));S.add(soft((3.0,2.2,-.4),(0,0,1.6),.9,.8,(8.5,5.9,3.5)))
    return S.build()
def ggain(P,g,sig=.10,wall=True):
    """gain of the glow film at every point: that of the nearest glowing cup"""
    X0,Z0,n=-2.,-1.,(400,700);xs=X0+np.arange(n[0])*.01;zs=Z0+np.arange(n[1])*.01;XX,ZZ=np.meshgrid(xs,zs);d=np.stack([np.hypot(XX-x,ZZ-z) for x,z in P]);idx=d.argmin(0)
    def make(vals):
        v=np.asarray(vals,'f4');v=v[:,None] if v.ndim==1 else v;m=v[idx];m=cv2.GaussianBlur(m,(0,0),sig*10);m=m[...,None] if m.ndim==2 else m;T_=[mi.Float(np.ascontiguousarray(m[...,j]).ravel()) for j in range(m.shape[2])]
        def f(p):
            wl=1. if wall else dr.select((p.z>.13)|(p.y<-.05),0.,1.)
            ix=mi.UInt32(dr.clip((p.x-X0)*100,0,n[0]-1));iz=mi.UInt32(dr.clip((p.z-Z0)*100,0,n[1]-1));o=[dr.gather(mi.Float,q,iz*n[0]+ix) for q in T_];return o[0] if len(o)==1 else mi.Color3f(*o)*wl
        return f
    return make
def sill(kind,cupsx,rings,ledges=((0.,),),lamp=1.):
    """white painted ledges in front of a dawn window; cupsx = [(x,y,z,angle)]"""
    S=Scene();w=flat((.62,.60,.57),.45);
    for (y,) in ledges: S.add(rbox((-1.4,y-.045,-.12),(1.4,y,.16),.006,w))
    S.add(quad((0,.2,.17),(1.4,0,0),(0,.9,0),flat((.30,.36,.46),.9)) if len(ledges)>1 else quad((0,-.6,.17),(1.4,0,0),(0,.58,0),flat((.40,.42,.46),.9)))
    for y in sorted({c[1] for c in cupsx}):
        q=[c for c in cupsx if c[1]==y];V,F,N=many(cup_geo(80),[(c[0],c[2]) for c in q],[c[3] for c in q]);S.add(mesh(V+[0,y,0],F,None,CER(),N));V,F,_=many(coffee_geo(),[(c[0],c[2]) for c in q],[0]*len(q));S.add(mesh(V+[0,y,0],F,None,COF,None,em=None if kind=='room' else (3.2,3.2,3.2)))
    for x,y,z in rings:
        a=np.linspace(0,2*np.pi,65);v=np.concatenate([np.stack([r*np.cos(a)+x,np.full(65,y+h),r*np.sin(a)+z],1) for r,h in((.0290,.0003),(.0305,.0011),(.0335,.0012),(.0352,.0003))]);F=np.concatenate([[(k*65+i,k*65+i+1,k*65+65+i),(k*65+i+1,k*65+66+i,k*65+65+i)] for k in range(3) for i in range(64)]);S.add(mesh(v,F.reshape(-1,3),None,two({'type':'roughplastic','diffuse_reflectance':{'type':'rgb','value':[.10,.045,.020]},'alpha':.05})))
    return S
