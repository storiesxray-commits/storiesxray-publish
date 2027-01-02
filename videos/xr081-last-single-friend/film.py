"""xr081: everything happens on one wedding cake. shot(t) -> scene and camera at second t (clock of out/<id>/timing.json).
python3 film.py still <t,t,..> out.jpg [--w 360] | python3 film.py world <dir> --w 720 --spp 16 --fps 30 --part i/n --range 0:7.4"""
import os,sys,time; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../../engine/cake')
from cake import *
D=np.radians; X0=-.02; RED=(.62,.035,.03)
def key(t,*K):                                                        # (time,value) smooth keys; values may be vectors
    ts=[k[0] for k in K]
    if t<=ts[0]: return np.asarray(K[0][1],float)
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b: return np.asarray(u,float)+(np.asarray(v,float)-np.asarray(u,float))*ss(a,b,t)
    return np.asarray(K[-1][1],float)
def spring(t,t0,amp,f=3.1,z=3.2): return 0. if t<t0 else amp*np.sin(2*np.pi*f*(t-t0))*np.exp(-z*(t-t0))
_stat={}
def static(name,build):
    """parts that never change shape: built once, moved with to_world"""
    if name not in _stat: o={}; build(o); _stat[name]=o
    return _stat[name]
def place(o,part,pos=(0,0,0),rot=0.,piv=(0,0)):
    M=T().translate([float(pos[0]+piv[0]),float(pos[1]+piv[1]),float(pos[2])]).rotate([0,0,1],float(np.degrees(rot))).translate([-float(piv[0]),-float(piv[1]),0.])
    for k,v in part.items(): o[k]={**v,'to_world':M}
OTHERS=[(1.05,3.3,-96,(1,3),(1,1),(.018,.022,.04)),(3.05,2.5,-84,(0,2),(0,2),(.10,.10,.11)),(.20,4.3,-98,(3,3),(1,1),(.02,.02,.02)),(2.55,4.4,-88,(0,0),(3,0),(.05,.035,.03)),(4.45,3.5,-78,(2,1),(2,1),(.03,.05,.09)),(1.3,6.0,-92,(3,0),(1,2),(.02,.02,.03))]
def pair(o,k,z,rot,sk,hr,suit,h,lean=0.):
    z=V3(*z); d=V3(np.cos(rot),np.sin(rot),0); J=person(o,k+'f','bride',z,rot,hair=hr[0],skin=sk[0],pose=dict(hr=(.19,-.10,.50),hl=(-.15,-.13,.47),turn=.35),mood=dict(smile=1,brow=-.1),h=h); veil(o,k+'v',J,z,rot); person(o,k+'g','groom',z+d*.34+V3(0,.10,0),rot,hair=hr[1],skin=sk[1],dress=suit,pose=dict(hl=(-.17,-.10,.50),hr=(.15,-.08,.44),turn=-.30),mood=dict(smile=1),h=h)
def crumbs(o,t,t0=.52,n=190):
    """sponge thrown by the blade: born along the cut, falls, stays where it lands"""
    r=np.random.default_rng(5); g,G=ball(8); V=[[],[]]; F=[[],[]]; N=[0,0]
    for i in range(n):
        b=t0+r.uniform(0,.50); y=r.uniform(-1.12,-.1); side=1 if r.random()>.5 else -1; v=V3(side*r.uniform(.10,.75),r.normal(-.05,.16),r.uniform(.5,1.9)); s=.006+.018*r.random()**2.2; k=r.normal(size=(5,3))*2.2; ph=r.uniform(0,6,5); q=r.uniform(.6,1.3,3); w=i%4==0
        if t<b: continue
        u=t-b; fl=v[2]/5.5; u=min(u,fl+np.sqrt(fl*fl+2*.02/11)); p=V3(X0+side*.02,y,.02)+v*u+V3(0,0,-5.5*u*u); p[2]=max(p[2],s*.45)
        if p[1]>1.3 or p[1]<-1.14 and p[2]<=s*.5: continue
        a=min(u,9)*6*side; m=g*(1+.30*np.sin(g@k.T+ph).sum(1)/2.2)[:,None]*s*q; c_,s_=np.cos(a),np.sin(a); m=np.stack([m[:,0]*c_+m[:,2]*s_,m[:,1],-m[:,0]*s_+m[:,2]*c_],1); j=int(w); V[j].append(m+p); F[j].append(G+N[j]); N[j]+=len(g)
        if u>=.0 and side>0 and t>1.3: V[j][-1]=V[j][-1]+slide(t)[0].astype(np.float32)*ss(1.3,1.31,t)
    for j,col in enumerate(((.80,.56,.29),(.92,.88,.80))):
        if V[j]: o[f'cr{j}']={'type':'ply','filename':ply(f'cr{j}',np.concatenate(V[j]).astype(np.float32),np.concatenate(F[j]),None,True),'bsdf':mat(col,.9,spec=.1)}
def slide(t):                                                         # how far her slice has gone, and its turn
    a=key(t,(.52,0.),(.95,.055)); b=ss(1.45,4.7,t)**1.15; return V3(a+1.12*b,.70*b,0).astype(float),-.16*b
def yours(t): a=key(t,(.52,0.),(.95,.055)); return V3(-a,0,0).astype(float)
def knife_z(t):                                                     # falls by its weight, is braked by the cake, is drawn out slowly
    if t<.50: return .95-.50*t-2.8*t*t
    return float(key(t,(.50,0.),(.50001,0.),(1.10,-.60),(1.55,-.60),(2.75,2.6))) if t>1.10 else float(-.60*(1-(1-(t-.50)/.60)**2.6))
def shot(t,h=.009,far=.013):
    o={}; R,Z0=2.5,-1.25; sl,sr=slide(t); yo=yours(t)
    whole=t<.54
    place(o,static('a',lambda o:tier(o,'a',R,Z0,0.,cx=X0,cy=1.35,a0=D(-142),a1=D(-90),cut=True,size=.042)),yo)
    place(o,static('s',lambda o:tier(o,'s',R,Z0,0.,cx=X0,cy=1.35,a0=D(-90),a1=D(-44),cut=True,size=.042)),sl,sr,(X0+.9,-.4))
    if whole: o.pop('ac1',None); o.pop('sc0',None)
    for i,(x,y,q,sk,hr,su) in enumerate(OTHERS):
        def B(o): tier(o,f'x{i}',1.45,Z0,-.10,cx=x,cy=y,a0=D(q-25),a1=D(q+25),cut=True,size=.045); pair(o,f'q{i}',(x+1.0*np.cos(D(q))-.16,y+1.0*np.sin(D(q)),-.10),-.1,sk,hr,su,far)
        place(o,static(f'x{i}',B),(0,0,.012*np.sin(1.3*t+i)*0))
    # the two hands hold each other until the blade is there
    grip=V3(X0,-.66,.715); let=key(t,(.02,0.),(.22,.15),(1.75,.17),(2.35,.05)); reach=1-ss(3.9,5.2,t)
    # you
    wob=np.radians(spring(t,.52,8.5,2.6,2.6)+spring(t,1.5,2.5,2.2,2.)); yp=V3(-.44,-.84,0)+yo; rot=.16
    hl=(-.15,-.06,.43); tgt=grip+V3(-let-.005,0,0); wave=ss(2.75,3.2,t)*(1-ss(5.15,5.9,t)); up=V3(-.20,-.98,.98)+V3(.045*np.sin(2*np.pi*1.5*t),0,0); drop=V3(-.26,-1.0,.44); rest=ss(5.15,5.9,t); Wd=tgt*(1-wave)*(1-rest)+up*wave+drop*rest*(1-wave)
    sad=key(t,(0,-.35),(.45,-1.0),(2.5,-1.2),(3.05,1.0),(4.15,.95),(5.4,-1.15),(9,-1.2)); brow=key(t,(0,-1.1),(.45,-2.0),(3.05,-.5),(4.15,-.7),(5.3,-2.0)); gz=key(t,(0,(.8,.1)),(3.9,(.8,.1)),(4.4,(.2,.05)),(5.3,(.2,0)),(5.9,(.3,-.7)))
    L=(Wd-yp)/1.04; cr,si=np.cos(-rot),np.sin(-rot); L=V3(L[0]*cr-L[1]*si,L[0]*si+L[1]*cr,L[2])
    person(o,'y','woman',yp,rot,s=1.04,hair=3,dress=RED,roll=wob+.05*rest,pose=dict(curl=(.35,key(t,(.0,.9),(.16,.0),(1.7,.1),(2.4,.0))),hl=hl,hr=tuple(L),turn=float(key(t,(0,.42),(2.4,.42),(3.0,.60),(3.9,.58),(4.6,.12),(6.5,-.05))),lean=float(key(t,(0,.34),(.5,.22),(2.3,.42),(3.1,.05))),tilt=.35,nod=float(.1+.55*rest)),mood=dict(smile=float(sad),brow=float(brow),gaze=tuple(gz),crack=float(ss(4.10,5.55,t)),lid=float(key(t,(5.2,.0),(5.9,.32)))),h=h)
    # the friend and her husband ride on their slice
    def ride(p): q=V3(*p).astype(float)-[X0+.9,-.4,0]; cc,sn=np.cos(sr),np.sin(sr); return V3(q[0]*cc-q[1]*sn+X0+.9+sl[0],q[0]*sn+q[1]*cc-.4+sl[1],q[2])
    fp=ride((.44,-.52,0)); fr=-.10+sr; tg=grip+V3(let+.005,0,0); fw=ss(1.9,2.5,t); wv=fp+V3(-.37,-.10,.85)+V3(.05*np.sin(2*np.pi*1.4*t+1),0,0); Wd=tg*(1-fw)+wv*fw; L=Wd-fp; cr,si=np.cos(-fr),np.sin(-fr); L=V3(L[0]*cr-L[1]*si,L[0]*si+L[1]*cr,L[2]); wf=np.radians(spring(t,.52,-7.,2.6,2.6))
    J=person(o,'pf','bride',fp,fr,hair=2,skin=2,roll=wf,pose=dict(curl=(key(t,(.0,.9),(.16,.0),(1.7,.1),(2.4,.0)),.3),hl=tuple(L),hr=(.17,-.05,.50),turn=float(key(t,(0,-.55),(4.4,-.5),(5.2,.35))),lean=float(key(t,(0,-.28),(.6,-.15),(2.2,-.1))),tilt=-.1),mood=dict(smile=float(key(t,(0,.5),(.5,-.3),(1.9,.9))),brow=float(key(t,(0,-.5),(.5,-1.6),(1.9,-.5))),gaze=(float(key(t,(0,-.8),(4.4,-.8),(5.2,.5))),0)),h=h); veil(o,'pv',J,fp,fr)
    gw=ss(2.2,2.8,t); person(o,'pg','groom',ride((.76,-.40,0)),fr-.04,hair=1,skin=1,dress=(.018,.022,.040),pose=dict(hl=(-.17,-.10,.50),hr=tuple(V3(.15,-.08,.44)*(1-gw)+V3(.25+.03*np.sin(9*t),-.08,.95)*gw),turn=float(key(t,(0,-.25),(4.6,-.3),(5.4,-.45)))),mood=dict(smile=1,brow=-.3),h=h)
    z=knife_z(t)
    if z<2.5: cake_knife(o,'K',(X0,-.98,z),(0,.16,1.),(0,1.,-.16),L=1.13,W=.30)
    crumbs(o,t)
    o.update(static('plate',lambda o:o.update(_plate()))); o.update(static('bk',lambda o:bokeh(o,'bk',110,(13,20),(-12,13),(5.2,11),.05,8)))
    for i,(x,zz) in enumerate(((-4.6,3.0),(-3.5,3.0),(-4.6,4.5),(-3.5,4.5))): lamp(o,f'w{i}',(x,-4.0,zz),(0,-.6,.5),.48,80,(1,.86,.68))
    lamp(o,'r',(5.5,6.5,4.5),(1,1,.4),1.3,30,(1,.66,.40)); lamp(o,'f',(2.0,-7.5,3.0),(.5,0,.1),1.6,3.2,(1.,.92,.82))
    u=ss(1.35,4.6,t); org=V3(-1.45,-5.7,1.42)*(1-u)+V3(-2.35,-6.7,2.75)*u; tg=V3(.10,-.45,.62)*(1-u)+V3(.80,.75,.22)*u; w=ss(3.55,6.6,t); org=org*(1-w)+V3(-1.25,-4.45,1.28)*w; tg=tg*(1-w)+V3(-.16,-.40,.66)*w; sh=spring(t,.52,.020,6.,5.); push=.07*ss(0,1.6,t); d=tg-org; org=org+d*push*(1-u)+V3(0,0,sh); return o,(org,tg),float((23.5*(1-u)+33*u)*(1-w)+25*w),float(np.linalg.norm(V3(-.1,-.7,.6)-org))
def _plate(): v,F=lathe([(a,b*2.35) for a,b in((-1.34,3.6),(-1.30,3.64),(-1.27,3.55),(-1.265,0))]); return {'plate':{'type':'ply','filename':ply('plate',v+V3(1.2,2.6,0),F,None,True),'bsdf':mat((.50,.44,.40),.38,.2,metal=.6)}}
def frame(t,W,spp,**k):
    o,cam,fov,fo=shot(t,**k); c,_=render(o,cam,fov,W,W*16//9,spp=spp,env='ballroom',az=120,light=.15,lens=.019,focus=fo,depth=6,seed=int(t*600)); return tone(c*np.float32([1.03,.98,.96]),1.15)
if __name__=='__main__':
    a=sys.argv; g=lambda k,d:a[a.index(k)+1] if k in a else d; W=int(g('--w',360)); spp=int(g('--spp',16))
    if a[1]=='still':
        I=[]
        for t in map(float,a[2].split(',')): q=time.time(); I.append(frame(t,W,spp,h=.011,far=.016)); print(t,round(time.time()-q),flush=True)
        n=min(len(I),6); I+=[I[0]*0]*(-len(I)%n); cv2.imwrite(a[3],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
    else:
        os.makedirs(a[2],exist_ok=True); fps=int(g('--fps',30)); i,n=map(int,g('--part','0/1').split('/')); r0,r1=map(float,g('--range','0:6.72').split(':'))
        for f in range(round(r0*fps),round(r1*fps)):
            p=f'{a[2]}/{f:05d}.jpg'
            if f%n==i and not os.path.exists(p): cv2.imwrite(p,frame(f/fps,W,spp),[1,96]); print(f,flush=True)
