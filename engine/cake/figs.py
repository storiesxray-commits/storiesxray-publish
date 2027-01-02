"""CAKE (xr081): porcelain cake toppers that act, on a wedding cake the size of a building. Bodies are signed distance fields meshed with marching cubes, so joints blend like cast sugar.
Units: a figure is about 1.0 high, faces -Y, up +Z."""
import numpy as np
from skimage.measure import marching_cubes
HEAD=1.20
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
V3=lambda *a:np.array(a,np.float32)
def cap(P,a,b,ra,rb=None):                                            # a tapered capsule
    rb=ra if rb is None else rb; a,b=V3(*a),V3(*b); d=b-a; h=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-h[...,None]*d,axis=-1)-(ra+(rb-ra)*h)
def ell(P,c,r): r=V3(*r); q=(P-V3(*c))/r; k=np.linalg.norm(q,axis=-1); return (k-1)*r.min()
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def lathe(P,prof,c=(0,0),flut=0,n=18,ph=0):                            # prof: z,r knots, smooth
    x,y=P[...,0]-c[0],P[...,1]-c[1]; z=P[...,2]; zz,rr=np.array(prof).T; r=np.interp(z,zz,rr)
    if flut: r=r*(1+flut*ss(.5,0.,z)*np.cos(n*np.arctan2(y,x)+ph+3*z))
    return np.maximum((np.hypot(x,y)-r)*.75,np.maximum(zz[0]-z,z-zz[-1]))
def mesh(f,lo,hi,h=.011):
    lo,hi=V3(*lo),V3(*hi); n=np.ceil((hi-lo)/h).astype(int)+1; ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32); D=f(P)
    if D.min()>0 or D.max()<0: return None
    v,F,_,_=marching_cubes(D,0,spacing=(h,)*3); return v.astype(np.float32)+lo,F[:,::-1]
def joints(curl=(.25,.25),lean=0.,turn=0.,nod=0.,tilt=0.,hl=(-.20,-.02,.44),hr=(.20,-.02,.44),hip=0.,sh=.118):
    """hands are targets in body space; elbows by two-bone IK, bent outwards and back"""
    nk=V3(lean*.16,-.0,.775); hd=V3(lean*.20+tilt*.05,-.012-.03*nod,.885-.006*abs(nod)); J=dict(neck=nk,head=hd,turn=turn,nod=nod,tilt=tilt,hip=hip,curll=curl[0],curlr=curl[1])
    for s,k,t in((-1,'l',hl),(1,'r',hr)):
        a=V3(s*sh+lean*.15,0,.715); t=V3(*t); d=t-a; L=np.linalg.norm(d); l1,l2=.155,.150; L2=min(L,l1+l2-.002); d/=L; t=a+d*L2; x=(l1*l1-l2*l2+L2*L2)/(2*L2); y=np.sqrt(max(l1*l1-x*x,0)); p=V3(s*.9,.55,-.35); p=p-(p@d)*d; p/=np.linalg.norm(p); J['s'+k],J['e'+k],J['h'+k]=a,a+d*x+p*y,t
    return J
def hand(P,J,s):
    """a small moulded hand: palm, thumb, four fingers that can curl (J['curl'+s], 0 open .. 1 holding)"""
    h,e=J['h'+s],J['e'+s]; d=(h-e)/np.linalg.norm(h-e); sd=-1 if s=='l' else 1; up=V3(0,-.35,1); up=up-(up@d)*d; up/=np.linalg.norm(up); n=np.cross(d,up)*(-sd); c=J.get('curl'+s,.25)
    D=smin(cap(P,h-d*.006,h+d*.026,.021,.025),cap(P,h+up*.014,h+up*.044+d*(.030-.012*c)+n*.016*c,.0115,.0085),.010)
    for i,u in enumerate((-.021,-.007,.007,.021)):
        k=1-.16*abs(i-1.4); p0=h+d*.038+up*u; p1=p0+(d*(1-.45*c)+n*.75*c)*.030*k+up*u*.15*(1-c); p2=p1+(d*(1-1.5*c)+n*1.0*c)*.026*k+up*u*.15*(1-c); D=smin(D,np.minimum(cap(P,p0,p1,.0098,.0090),cap(P,p1,p2,.0090,.0074)),.005)
    return D
def figure(kind,J,h=.011):
    """parts of one figure -> {name:(V,F)}: skin, cloth, hair, shirt..., eyes and mouth are added by face()"""
    o={}; nk,hd=J['neck'],J['head']; tor=lambda P:smin(ell(P,(nk[0]*.6,0,.665),(.108,.072,.115)),ell(P,(nk[0]*.3,0,.545),(.082,.062,.10)),.06)
    arm=lambda P,s,r:np.minimum(cap(P,J['s'+s],J['e'+s],r*1.25,r),cap(P,J['e'+s],J['h'+s],r,r*.72)); box=((-.55,-.48,-.01),(.55,.48,1.12))
    def head(P): return smin(smin(ell(P,hd,(.083,.087,.100)),ell(P,hd+V3(0,-.018,-.050),(.056,.060,.055)),.03),cap(P,nk-V3(0,0,.05),hd-V3(0,-.01,.05),.036,.033),.028)
    J['sdf']=head
    def hands(P): return np.minimum(*[hand(P,J,s) for s in 'lr'])
    sleeve=.033
    if kind in('bride','woman'):
        o['skin']=mesh(lambda P:np.minimum(smin(smin(smin(head(P),ell(P,(nk[0]*.8,-.0,.700),(.108,.055,.050)),.03),arm(P,'l',.029),.034),arm(P,'r',.029),.034),hands(P)),*box,h)
        prof=[(0,.335),(.03,.338),(.18,.285),(.34,.190),(.46,.105),(.54,.078),(.62,.090),(.69,.104),(.715,.100)] if kind=='bride' else [(.20,.215),(.22,.217),(.34,.165),(.46,.103),(.54,.076),(.62,.088),(.69,.103),(.72,.098)]
        def dress(P):
            Q=P.copy(); Q[...,0]-=J['hip']*ss(.0,.5,P[...,2])*ss(.9,.5,P[...,2])+nk[0]*ss(.45,.75,P[...,2]); Q[...,1]*=1+.30*ss(.35,.6,P[...,2]); return lathe(Q,prof,flut=.045,n=13 if kind=='bride' else 11)
        o['cloth']=mesh(dress,*box,h)
        if kind=='woman': o['legs']=mesh(lambda P:np.minimum(*[smin(cap(P,(s*.045,0,.03),(s*.05,0,.25),.030,.040),ell(P,(s*.045,-.03,.022),(.032,.060,.024)),.03) for s in(-1,1)]),*box,h)
        if kind=='woman': o['shoes']=mesh(lambda P:np.minimum(*[np.maximum(smin(ell(P,(s*.045,-.034,.022),(.037,.068,.030)),ell(P,(s*.045,.018,.030),(.034,.034,.034)),.02),P[...,2]-.040-.25*np.maximum(P[...,1],0)) for s in(-1,1)]),*box,h)
        def hair(P):                                                  # combed back in strands; the bride wears a bun, the other a long bob
            q=P-hd; an=np.arctan2(q[...,0],q[...,2]+.02); st=.0032*np.sin(30*an+26*q[...,1])+.0016*np.sin(61*an+9*q[...,1]); d=ell(P,hd+V3(0,.018,.018),(.097,.096,.100))
            if kind=='bride': b=P-hd-V3(0,.088,.062); ab=np.arctan2(b[...,0],b[...,2]); d=smin(d,np.linalg.norm(b/V3(.056,.050,.052),axis=-1)*.050-.050+.0035*np.sin(7*ab+70*np.linalg.norm(b[...,::2],axis=-1)),.018)
            else:
                for g in(-1,1): d=smin(d,cap(P,hd+V3(g*.066,.030,-.01),hd+V3(g*.080,.018,-.125),.046,.032),.03)
                d=smin(d,cap(P,hd+V3(0,.060,0),hd+V3(0,.050,-.115),.060,.050),.03)
            part=V3(.030,0,0); u=q[...,0]-.030; line=.052+.018*np.cos(u*16)-.10*np.maximum(np.abs(u)-.045,0); side=.072 if kind=='bride' else .062
            inside=np.maximum(np.maximum(-(line-q[...,2]),np.abs(q[...,0])-side-(.0 if kind=='bride' else -.10*np.minimum(q[...,2],0))),q[...,1]+.012)   # the opening for the face
            return np.maximum(d+st,-inside)
        o['hair']=mesh(hair,hd-V3(.22,.22,.24),hd+.25,h*.55)
    else:
        sl=lambda P:np.maximum(np.minimum(arm(P,'l',sleeve),arm(P,'r',sleeve)),-np.minimum(ell(P,J['hl'],(.036,.036,.036)),ell(P,J['hr'],(.036,.036,.036))))
        o['skin']=mesh(lambda P:np.minimum(head(P),hands(P)),*box,h)
        legs=lambda P:np.minimum(*[cap(P,(s*.058,0,.05),(s*.052+J['hip'],0,.46),.043,.060) for s in(-1,1)])
        jac=lambda P:smin(smin(tor(P),ell(P,(J['hip'],0,.46),(.108,.078,.085)),.05),sl(P),.02)
        vee=lambda P:np.maximum(np.abs(P[...,0]-nk[0]*.8)-.48*np.maximum(P[...,2]-.60,0),P[...,1]+.02)
        o['cloth']=mesh(lambda P:np.minimum(np.maximum(jac(P),-vee(P)),legs(P)),*box,h); o['shirt']=mesh(lambda P:np.maximum(smin(ell(P,(nk[0]*.6,0,.665),(.101,.066,.110)),cap(P,nk-V3(0,0,.05),nk+V3(0,0,-.005),.046),.02),P[...,1]-.02),*box,h)
        o['shoes']=mesh(lambda P:np.minimum(*[ell(P,(s*.06,-.032,.022),(.036,.078,.030)) for s in(-1,1)]),*box,h)
        b=V3(nk[0]*.93,-.064,.728); o['bow']=mesh(lambda P:np.minimum(np.minimum(cap(P,b,b+V3(-.040,0,0),.007,.019),cap(P,b,b+V3(.040,0,0),.007,.019)),ell(P,b,(.011,.011,.011))),b-.08,b+.08,.005)
        def hair(P):
            q=P-hd; u=q[...,0]+.035; an=np.arctan2(q[...,0]+.03,q[...,2]+.02); d=smin(ell(P,hd+V3(0,.016,.020),(.094,.096,.099)),ell(P,hd+V3(.018,-.040,.088),(.062,.050,.030)),.03)+.0028*np.sin(34*an+30*q[...,1]); line=.050+.012*np.cos(u*18)
            return np.maximum(np.maximum(d,-np.maximum(np.maximum(-(line-q[...,2]),np.abs(q[...,0])-.074),q[...,1]+.010)),-(q[...,2]+.055)+.0*d)
        o['hair']=mesh(hair,hd-.25,hd+.25,h*.55)
    c,s=np.cos(J['turn']),np.sin(J['turn'])                              # head turns as one piece
    def rot(v):
        w=ss(hd[2]-.13,hd[2]-.06,v[:,2])*(np.hypot(v[:,0]-hd[0],v[:,1]-hd[1])<.19); a=J['turn']*w; n=J['nod']*.5*w; piv=V3(0,0,-.075); q=(v-hd-piv)*(1+(HEAD-1)*w)[:,None]+piv; x,y,z=q.T; x,y=x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a); t=J['tilt']*.4*w; x,z=x*np.cos(t)+z*np.sin(t),-x*np.sin(t)+z*np.cos(t); f=V3(np.sin(J['turn']),-np.cos(J['turn'])); u=x*f[0]+y*f[1]; u2=u*np.cos(n)+z*np.sin(n); z2=-u*np.sin(n)+z*np.cos(n); return np.stack([x+(u2-u)*f[0],y+(u2-u)*f[1],z2],1).astype(np.float32)+hd
    J['rot']=rot
    for k in('skin','hair'): o[k]=(rot(o[k][0]),o[k][1])
    return {k:v for k,v in o.items() if v is not None}
def face(J,smile=1.,lid=0.,brow=0.,gaze=(0,0),open_=0.,crack=0.):
    """painted-on face as thin raised shapes: eyes, brows, mouth, cheeks"""
    hd=J['head']; o={}
    def surf(x,z):
        x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); y=np.full(x.shape,hd[1]-.16)
        for _ in range(30): y=y+J['sdf'](np.stack([x+hd[0],y,z+hd[2]],-1))*.9
        return y-.0008
    def disc(cx,cz,rx,rz,lift,n=26,cut=None):
        t=np.linspace(0,2*np.pi,n,endpoint=False); X,Z=cx+rx*np.cos(t),cz+rz*np.sin(t)
        if cut is not None: Z=np.minimum(Z,cut)
        x=np.r_[cx,X]; z=np.r_[min(cz,cut if cut is not None else 9),Z]; v=np.stack([x+hd[0],surf(x,z)-lift,z+hd[2]],1); i=np.arange(n); return v,np.stack([np.zeros(n,int),1+(i+1)%n,1+i],1)
    def line(x,z,w,lift):
        n=len(x); w=np.broadcast_to(w,n); v=np.concatenate([np.stack([x+hd[0],surf(x,z+w)-lift,z+w+hd[2]],1),np.stack([x+hd[0],surf(x,z-w)-lift,z-w+hd[2]],1)]); i=np.arange(n-1); return v,np.concatenate([np.stack([i,i+n+1,i+1],1),np.stack([i,i+n,i+n+1],1)])
    def cat(L):
        V=[];F=[];n=0
        for v,f in L: V.append(v);F.append(f+n);n+=len(v)
        return J['rot'](np.concatenate(V).astype(np.float32)),np.concatenate(F)
    ez=.004; r=np.random.default_rng(int(abs(hd[0])*1e4)+3); j=lambda k:r.uniform(-k,k); op=.0062*(1-lid)+.0006; x=np.linspace(-1,1,16); L=[]; W=[]; B=[]
    for s in(-1,1):
        cx,cz=s*.030+j(.0008),ez+j(.0010); W.append(line(cx+x*.0120,cz+0*x,op*(1-x*x)**.6+.0004,.0006)); g=gaze[0]*.0045; B.append(disc(cx+g,cz+gaze[1]*.0015,.0052,min(.0058,op*1.05),.0012)); L.append(line(cx+x*.0135,cz+op*(1-x*x)**.6+s*x*-.0006,.0011+.0005*(1+s*x),.0016)); L.append(line(s*.031+x*.0150,ez+.0215+.0026*(1-x*x)+brow*.0042*(s*x)+j(.0006),.0013*(1-.6*x*x)+.0002,.0010))
    o['white']=cat(W); o['pupil']=cat(B); o['ink']=cat(L+[line(x*.004,np.full(16,-.021),.0006,.0012)])
    if crack>0:                                                       # a hairline crack runs from the brow over the cheek
        K=np.array([(-.020,.046),(-.026,.032),(-.021,.020),(-.031,.004),(-.040,-.006),(-.035,-.020),(-.045,-.032),(-.039,-.046)]); k=np.linspace(0,len(K)-1,60)[:max(3,int(60*crack))]; q=lambda c:np.interp(k,np.arange(len(K)),K[:,c]); o['crack']=cat([line(q(0),q(1),.0017*(1-.55*np.linspace(0,1,len(k))),.0030)]+([line(np.linspace(-.031,-.052,12),.004+np.array([0,.001,.003,.002,.004,.006,.005,.008,.009,.011,.010,.012]),.0011,.0030)] if crack>.6 else []))
    z=-.045+smile*.0050*(x*x-.5); w=.0135; o['mouth']=cat([line(x*w,z+.0008*np.cos(x*9),.0030*(1-np.abs(x)**2.2)+.0003+open_*.006*(1-x*x),.0010)]); o['cheek']=cat([disc(s*.046,-.022,.0135,.0100,.0002) for s in(-1,1)]); return o
