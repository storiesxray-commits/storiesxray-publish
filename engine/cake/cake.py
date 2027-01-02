"""The cake itself, the knife, materials and the picture. See figs.py."""
import os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../facades']; os.environ.setdefault('XR_PH','/home/claude/w81/ph'); os.environ.setdefault('XR_TMP','/tmp/cake')
import numpy as np,mitsuba as mi
from street import ply,ball,render,tone,rays
import figs; from figs import ss,V3
T=mi.ScalarTransform4f
def mat(c,rough=.35,coat=.0,sheen=0.,metal=0.,spec=.5,flat=0.): return {'type':'twosided','b':{'type':'principled','base_color':{'type':'rgb','value':[float(x) for x in c]},'roughness':rough,'specular':spec,'clearcoat':coat,'clearcoat_gloss':.92,'sheen':sheen,'metallic':metal,'flatness':flat}} if not flat else {'type':'principledthin','base_color':{'type':'rgb','value':[float(x) for x in c]},'roughness':rough}
SKIN=[(.90,.69,.58),(.52,.29,.18),(.86,.62,.49),(.33,.175,.11)]; HAIR=[(.10,.045,.022),(.028,.018,.014),(.42,.22,.075),(.22,.065,.025)]
IVORY=(.90,.86,.79); ICING=(.90,.87,.83)
def put(v,at=(0,0,0),rot=0.,s=1.,pitch=0.,roll=0.):
    c,d=np.cos(rot),np.sin(rot); R=np.array([[c,-d,0],[d,c,0],[0,0,1]]); a,b=np.cos(pitch),np.sin(pitch); X=np.array([[1,0,0],[0,a,-b],[0,b,a]]); e,f=np.cos(roll),np.sin(roll); Y=np.array([[e,0,f],[0,1,0],[-f,0,e]]); return (v*s@(R@X@Y).T+np.array(at)).astype(np.float32)
import cv2
def _noise(n,sc,seed=0,oct=4):
    r=np.random.default_rng(seed); a=np.zeros((n,n),np.float32)
    for k in range(oct):
        m=int(sc*2**k); g=r.random((m,m)).astype(np.float32); g=np.pad(g,((0,1),(0,1)),'wrap'); a+=cv2.resize(g,(n,n),interpolation=cv2.INTER_CUBIC)*.5**k
    a-=a.min(); return a/a.max()
_g={}
def glaze(col,wear=1.,seed=0,rough=.035):
    """painted porcelain under a clear glaze: brush strokes, colour pooling, hairline crackle; uv = object x,z"""
    k='gl%02x%02x%02x'%tuple(int(255*min(1,x)) for x in col); p=f"{os.environ['XR_TMP']}/{k}.png"
    if k not in _g:
        N=1024; st=cv2.GaussianBlur(np.random.default_rng(seed).random((N,N)).astype(np.float32),(0,0),sigmaX=1.2,sigmaY=26); st=(st-st.mean())/st.std(); lo=_noise(N,5,seed+1); r=np.random.default_rng(7); pts=r.random((260,2))*N; yy,xx=np.mgrid[0:N,0:N]; q=np.stack([xx,yy],-1).astype(np.float32)+18*np.stack([_noise(N,14,3),_noise(N,14,4)],-1)
        from scipy.spatial import cKDTree; d,_=cKDTree(pts).query(q.reshape(-1,2),k=2); e=(d[:,1]-d[:,0]).reshape(N,N); ck=np.exp(-(e/1.1)**2)*ss(.35,.6,lo)*.34*wear
        im=np.float32(col)[None,None]*(1+.018*st+.16*(lo-.5))[...,None]*(1-ck)[...,None]; cv2.imwrite(p,np.uint8(np.clip(im,0,1)**(1/2.2)*255)[...,::-1]); _g[k]=1
    return {'type':'twosided','b':{'type':'roughplastic','distribution':'ggx','alpha':rough,'int_ior':1.52,'nonlinear':True,'diffuse_reflectance':{'type':'bitmap','filename':p,'to_uv':T().scale([1.6,1.6,1])}}}
def person(o,key,kind,at=(0,0,0),rot=0.,s=1.,skin=0,hair=0,dress=(.75,.07,.06),pitch=0.,roll=0.,pose=None,mood=None,h=.011,base=0.):
    J=figs.joints(**(pose or {})); G=figs.figure(kind,J,h); G.update(figs.face(J,**(mood or {})))
    Z=glaze; B=dict(skin=Z(SKIN[skin]),cloth=Z(IVORY if kind=='bride' else dress),legs=Z(SKIN[skin]),hair=Z(HAIR[hair]),shirt=Z((.84,.82,.77)),shoes=Z((.02,.018,.018) if kind=='groom' else np.float32(dress)*.55),bow=Z((.02,.018,.02)),white=Z((.86,.84,.80)),crack=mat((.10,.05,.04),.9),pupil=Z((.03,.018,.012)),ink=Z(np.float32(HAIR[hair])*.45),mouth=Z((.50,.09,.08)),cheek=Z(np.float32(SKIN[skin])*[1.02,.80,.78]))
    if base: q,Q=lathe([(0,base),(.018,base*1.01),(.03,base*.97),(.036,0)],60); G['base']=(q-V3(0,0,.03),Q); B['base']=Z((.80,.77,.70))
    for k,(v,f) in G.items(): o[key+k]={'type':'ply','filename':ply(key+k,put(v,at,rot,s,pitch,roll),f,np.stack([v[:,0]+v[:,1]*.5,v[:,2]],1),True),'bsdf':B[k]}
    return J
def lathe(prof,n=220,a0=0.,a1=2*np.pi):
    z,r=np.array(prof,float).T; t=np.linspace(a0,a1,n); X=np.stack([np.outer(r,np.cos(t)),np.outer(r,np.sin(t)),np.outer(z,np.ones(n))],-1).reshape(-1,3); m=len(z); i=np.arange(m*n).reshape(m,n); a,b,c,d=[q.ravel() for q in(i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1])]; return X.astype(np.float32),np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)])
def bead(n=14):                                                       # one piped shell
    g,F=ball(n); v=g.copy(); t=(v[:,0]+1)/2; w=.55+.45*np.sin(np.pi*np.clip(t*.85+.25,0,1)); an=np.arctan2(v[:,2],v[:,1]); k=1+.10*np.cos(7*an); v[:,1]*=w*k; v[:,2]*=w*k; v[:,0]*=1.35; return v,F
def tier(o,key,R,z0,z1,cx=0.,cy=0.,col=ICING,beads=True,size=.055,a0=0.,a1=2*np.pi,cut=False,lace=True):
    """one tier from z0 to z1; with a0,a1 it is a slice with sponge and cream on the cut faces"""
    e=.07; q=np.linspace(0,np.pi/2,8); prof=[(z,R) for z in np.linspace(z0,z1-e,70)]+[(z1-e+e*np.sin(a),R-e+e*np.cos(a)) for a in q[1:]]+[(z1+.0005,x) for x in np.linspace(R-e,0,70)[1:]]; nt=int(max(60,(a1-a0)*R*70)); v,F=lathe(prof,nt,a0=a0,a1=a1); m=len(prof); N1=_noise(512,6,11,5); N2=_noise(512,40,12,3); th=np.tile(np.linspace(a0,a1,nt),m); sA=np.repeat(np.cumsum(np.r_[0,np.hypot(np.diff([p[0] for p in prof]),np.diff([p[1] for p in prof]))]),nt); iu=(th*R*70).astype(int)%512; iz=(sA*150).astype(int)%512; iz2=(sA*700).astype(int)%512; d=.022*(N1[iz,iu]-.5)+.011*(N1[iz2,(iu//5)%512]-.5)+.004*(N2[iz,iu]-.5); side=np.repeat([p[0]<z1-.01 for p in prof],nt); rr=np.hypot(v[:,0],v[:,1])+1e-6; v[:,0]+=np.where(side,d*v[:,0]/rr,0); v[:,1]+=np.where(side,d*v[:,1]/rr,0); v[:,2]+=np.where(side,0,d*.7); o[key+'b']={'type':'ply','filename':ply(key+'b',v+V3(cx,cy,0),F,None,True),'bsdf':mat(col,.42,.12,spec=.45)}
    V=[];Fa=[];n=0; bv,bF=bead()
    def ring(r,z,s,k=1.):
        nonlocal n
        m=int((a1-a0)*r/(s*2.05)); 
        for i in range(m):
            t=a0+(i+.5)*(a1-a0)/m; c,d=-np.sin(t),np.cos(t); q=bv*s*(1+.16*np.sin(i*12.9)*np.cos(i*4.1))*[1,1,1+.10*np.sin(i*7.7)]; q=np.stack([q[:,0]*c+q[:,1]*np.cos(t),q[:,0]*d+q[:,1]*np.sin(t),q[:,2]],1)+[r*np.cos(t)+cx,r*np.sin(t)+cy,z]; V.append(q);Fa.append(bF+n);n+=len(q)
    if beads: ring(R+.004,z0+size*.8,size); ring(R-size*1.2,z1+size*.45,size*.82)
    if lace:                                                          # sugar pearls in swags
        g,G=ball(7); m=max(3,int((a1-a0)*R/.62)); 
        for i in range(m):
            for u in np.linspace(0,1,15)[:-1]:
                t=a0+(i+u)*(a1-a0)/m; z=z1-.16-.17*(1-(2*u-1)**2); s=.0165 if u else .034; V.append(g*s+V3(cx+(R+.006)*np.cos(t),cy+(R+.006)*np.sin(t),z)); Fa.append(G+n); n+=len(g)
    if V: o[key+'p']={'type':'ply','filename':ply(key+'p',np.concatenate(V),np.concatenate(Fa),None,True),'bsdf':mat((.93,.90,.86),.28,.4)}
    if cut:
        for j,t in enumerate((a0,a1)):
            d=V3(np.cos(t),np.sin(t),0); nn=V3(d[1],-d[0],0)*(1 if j==0 else -1); nr,nz=int((R-.02)*110),int((z1-z0-.02)*110); uu,zz=np.meshgrid(np.linspace(0,R+.004,nr),np.linspace(z0,z1+.003,nz),indexing='ij'); f=(zz-z0)/(z1-z0); w=.012*np.sin(uu*5+j)+.008*np.sin(uu*13+1); cr=np.zeros_like(f)
            for c0 in(.235,.50,.765): cr=np.maximum(cr,1-ss(.022,.036,np.abs(f+w-c0)))
            cr=np.maximum(cr,np.maximum(ss(R-.10,R-.07,uu+.012*np.sin(zz*9)),ss(.945,.965,f+w*.5))); P1=_noise(1024,70,21+j,4)[(uu*190).astype(int)%1024,((zz+9)*190).astype(int)%1024]; P2=_noise(1024,24,31+j,4)[(uu*190).astype(int)%1024,((zz+9)*190).astype(int)%1024]; hole=ss(.52,.30,P1); h=.006+(1-cr)*(.016*(P2-.5)-.050*hole)+cr*(.010+.006*(P2-.5)); rim=np.maximum(ss(R-.09,R-.03,uu),ss(z1-.09,z1-.03,zz)); h=h*(1-rim)-.010*rim; V=uu[...,None]*d+V3(cx,cy,0)+zz[...,None]*V3(0,0,1)+h[...,None]*nn
            col_=np.float32([.84,.60,.31])*(1+.45*(P2-.5)-.38*hole)[...,None]*(1-cr[...,None])+np.float32([.90,.86,.78])*cr[...,None]; edge=np.exp(-np.abs(np.abs(f+w-.5)-0)*0)*0; p=f"{os.environ['XR_TMP']}/{key}sp{j}.png"; cv2.imwrite(p,np.uint8(np.clip(col_,0,1)**(1/2.2)*255)[...,::-1]); i=np.arange(nr*nz).reshape(nr,nz); A,B_,C_,D_=[q.ravel() for q in(i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:])]; U=np.stack(np.meshgrid((np.arange(nz)+.5)/nz,1-(np.arange(nr)+.5)/nr)[::1],-1); uvv=np.stack([np.tile((np.arange(nz)+.5)/nz,(nr,1)),1-np.tile(((np.arange(nr)+.5)/nr)[:,None],(1,nz))],-1)
            o[f'{key}c{j}']={'type':'ply','filename':ply(f'{key}c{j}',V.reshape(-1,3),np.concatenate([np.stack([A,B_,C_],1),np.stack([A,C_,D_],1)]),uvv.reshape(-1,2),True),'bsdf':{'type':'twosided','b':{'type':'principled','base_color':{'type':'bitmap','filename':p},'roughness':.8,'specular':.25}}}
def rose(o,key,at,s,col,seed=0):
    r=np.random.default_rng(seed); V=[];Fa=[];n=0
    for i in range(16):
        k=i/16; rad=.15+.85*k; w=.55+.55*k; a=i*2.4+r.uniform(-.2,.2); u,v=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,7),indexing='ij'); th=a+u*w; op=rad*(.55+.45*v**1.5)+.10*(u**2)*v; z=.95*(1-.55*k)*np.sin(v*1.5)*(1-.18*u**2)-.12*k*v**4; P=np.stack([op*np.cos(th),op*np.sin(th),z],-1).reshape(-1,3)*s+V3(*at); ix=np.arange(63).reshape(9,7); p,q,c,d=[x.ravel() for x in(ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:])]; V.append(P);Fa.append(np.concatenate([np.stack([p,q,c],1),np.stack([p,c,d],1)])+n);n+=63
    o[key]={'type':'ply','filename':ply(key,np.concatenate(V),np.concatenate(Fa),None,True),'bsdf':mat(col,.5,.1,.3)}
def knife(o,key,tip,L=5.,W=.62,ang=0.,tilt=0.):
    """a silver cake knife, blade in the plane that holds its direction and Z; tip = lowest front corner"""
    n=40; x=np.linspace(0,1,n); lo=np.zeros(n); hi=W*np.minimum(1,(x*6)**.55); V=[]; 
    for y,a,b in((0,lo,lo),(.045,lo+.22*W,hi),(-.045,lo+.22*W,hi)):
        V.append(np.stack([x*L,np.full(n,y),a],1)); V.append(np.stack([x*L,np.full(n,y),np.maximum(b,a)],1))
    V=np.concatenate(V); i=np.arange(n-1); q=lambda a,b:np.concatenate([np.stack([a*n+i,a*n+i+1,b*n+i+1],1),np.stack([a*n+i,b*n+i+1,b*n+i],1)]); F=np.concatenate([q(0,2),q(0,4),q(2,3),q(4,5),q(3,5)]); M=put(V,(0,0,0),0,1); c,s=np.cos(tilt),np.sin(tilt); M=np.stack([M[:,0]*c-M[:,2]*s,M[:,1],M[:,0]*s+M[:,2]*c],1); o[key]={'type':'ply','filename':ply(key,put(M,tip,ang),F),'bsdf':{'type':'twosided','b':{'type':'roughconductor','material':'Ag','alpha':.09}}}
def lamp(o,key,at,to,size,power,col=(1,.93,.82)): o[key]={'type':'rectangle','to_world':T().look_at(origin=list(map(float,at)),target=list(map(float,to)),up=[0,.01,1]).scale([size,size,1]),'emitter':{'type':'area','radiance':{'type':'rgb','value':[float(c*power) for c in col]}}}

def bokeh(o,key,n,y,x,z,size,power,seed=0,cols=((1.,.62,.28),(1.,.80,.50),(1.,.45,.40))):
    """party lights far behind: small lit balls that the lens turns into discs"""
    r=np.random.default_rng(seed); g,G=ball(8)
    for j,c in enumerate(cols):
        P=[V3(r.uniform(*x),r.uniform(*y),r.uniform(*z)) for _ in range(n//len(cols))]; o[f'{key}{j}']={'type':'ply','filename':ply(f'{key}{j}',np.concatenate([g*size*r.uniform(.6,1.3)+p for p in P]),np.concatenate([G+i*len(g) for i in range(len(P))]),None,True),'bsdf':{'type':'diffuse'},'emitter':{'type':'area','radiance':{'type':'rgb','value':[float(power*q) for q in c]}}}
def veil(o,key,J,at,rot,s=1.,sway=0.):
    hd=J['head']; u,v=np.meshgrid(np.linspace(-1,1,60),np.linspace(0,1,40),indexing='ij'); w=.05+.20*v**.8; a=u*1.25; x=hd[0]+w*np.sin(a)*(1+.1*v)+sway*v**2*.2; y=hd[1]+.05+.06*v+w*np.cos(a)*.75+.010*np.sin(u*19)*v+abs(sway)*v**2*.1; z=hd[2]+.085-.80*v+.02*np.sin(3*u)*v; V=np.stack([x,y,z],-1).reshape(-1,3); i=np.arange(2400).reshape(60,40); p,q,c,d=[t.ravel() for t in(i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:])]
    o[key]={'type':'ply','filename':ply(key,put(V,at,rot,s),np.concatenate([np.stack([p,q,c],1),np.stack([p,c,d],1)]),None,True),'bsdf':{'type':'mask','opacity':{'type':'rgb','value':.34},'b':{'type':'twosided','b':{'type':'diffuse','reflectance':{'type':'rgb','value':[.95,.94,.93]}}}}}

def cake_knife(o,key,tip,d,w,L=1.15,W=.30,hs=.62,steel=.62):
    """a real wedding cake knife: ground blade with a belly, bolster, turned silver handle, satin ribbon. tip point, d = towards the handle, w = towards the spine"""
    d=V3(*d)/np.linalg.norm(d); w=V3(*w); w=w-(w@d)*d; w/=np.linalg.norm(w); n_=np.cross(d,w); tip=V3(*tip); X=lambda a,b,c:tip+np.asarray(a)[...,None]*d+np.asarray(b)[...,None]*w+np.asarray(c)[...,None]*n_
    n=90; u=np.linspace(0,1,n)**1.4*L; spine=W*(1-.55*np.maximum(0,1-u/.34)**2.2); edge=W*.48*np.maximum(0,1-u/.26)**2.0; bev=edge+(spine-edge)*.30; t=.014*np.minimum(1,.25+u/.3)
    S=[]; F=[]; k=0
    def quad(A,B):
        nonlocal k
        i=np.arange(n-1); S.append(np.concatenate([A,B])); F.append(np.concatenate([np.stack([i,i+1,i+n+1],1),np.stack([i,i+n+1,i+n],1)])+k); k+=2*n
    for g in(-1,1): quad(X(u,edge,0*u),X(u,bev,g*t)); quad(X(u,bev,g*t),X(u,spine,g*t))
    quad(X(u,spine,-t),X(u,spine,t)); o[key]={'type':'ply','filename':ply(key,np.concatenate(S).astype(np.float32),np.concatenate(F)),'bsdf':{'type':'twosided','b':{'type':'roughconductor','material':'Ag','alpha':.05,'specular_reflectance':{'type':'rgb','value':[steel,steel*1.03,steel*1.08]}}}}
    prof=[(0,.030),(.02,.055),(.05,.060),(.07,.036),(.10,.034),(.13,.050),(.30,.062),(.46,.052),(.58,.046),(.64,.066),(.70,.062),(.74,.030),(.755,0)]; z,r=np.array(prof).T; zz=np.linspace(0,.755,120); rr=np.interp(zz,z,r); v,Fh=lathe(list(zip(zz*hs,rr*.86)),64); th=np.arctan2(v[:,1],v[:,0]); m=1+.05*np.cos(10*th)*ss(.12,.16,v[:,2]/hs)*ss(.60,.54,v[:,2]/hs); H=tip+(v[:,2:3]+L-.035)*d+(v[:,0:1]*m[:,None]*1.1)*w*1.+W*.62*w+(v[:,1:2]*m[:,None]*.8)*n_
    o[key+'h']={'type':'ply','filename':ply(key+'h',H.astype(np.float32),Fh,None,True),'bsdf':{'type':'twosided','b':{'type':'roughconductor','material':'Ag','alpha':.11}}}
    c0=tip+(L+.05)*d+W*.62*w; R=[]; RF=[]; q=0
    def band(P,N_,wd):                                                # a ribbon along P, N_ = its width direction
        nonlocal q
        m=len(P); R.append(np.concatenate([P-N_*wd/2,P+N_*wd/2])); i=np.arange(m-1); RF.append(np.concatenate([np.stack([i,i+1,i+m+1],1),np.stack([i,i+m+1,i+m],1)])+q); q+=2*m
    a=np.linspace(0,2*np.pi,40); band(c0+.066*np.cos(a)[:,None]*w+.050*np.sin(a)[:,None]*n_,d*1.,.055); cam=-n_ if n_[1]>0 else n_
    for g in(-1,1):
        s=np.linspace(0,1,40); lx=.20*np.sin(np.pi*s)**.8*g; lz=.055*np.sin(2*np.pi*s); band(c0+cam*.055+lx[:,None]*w+lz[:,None]*d+(.03*np.sin(np.pi*s))[:,None]*cam,(d*.55+cam*.8)/1.,.060)
        s=np.linspace(0,1,40); P=c0+cam*.060+(g*.10*s+.016*np.sin(9*s+g))[:,None]*w+np.stack([0*s,0*s,-.42*s**1.15],1)+(.02*np.sin(7*s+g))[:,None]*cam; band(P.astype(np.float32),w*.9+cam*.25,.055)
    o[key+'r']={'type':'ply','filename':ply(key+'r',np.concatenate(R).astype(np.float32),np.concatenate(RF),None,True),'bsdf':mat((.93,.90,.86),.28,.1,.6)}
def crumb_pile(o,key,n,f,seed=0,col=(.66,.42,.19)):
    """torn sponge: lumpy, every one different"""
    r=np.random.default_rng(seed); g,G=ball(9); V=[];F=[]
    for i in range(n):
        k=r.normal(size=(5,3))*2.2; ph=r.uniform(0,6,5); b=1+.30*np.sin(g@k.T+ph).sum(1)/2.2; s=.006+.017*r.random()**2.4; V.append(g*b[:,None]*s*r.uniform(.6,1.3,3)+f(r,s)); F.append(G+i*len(g))
    o[key]={'type':'ply','filename':ply(key,np.concatenate(V).astype(np.float32),np.concatenate(F),None,True),'bsdf':mat(col,.9,spec=.1)}
