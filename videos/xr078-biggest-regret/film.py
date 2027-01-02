"""xr078: the person you never became is still inside the stone.
python film.py still <t,t,..> <out.png> [--w 270] [--spp 8] | world <dir> [--w 1080] [--spp 8] [--part i/n] [--only a,b] | comp <world dir> <out dir>
Everything is a function of time; cuts follow timing.json (voice)."""
import sys,os,json,numpy as np,cv2
V=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(V+'/../..'); sys.path.insert(0,R+'/engine/marble')
import studio as Z
T=Z.T; cl=lambda x:float(np.clip(x,0,1)); ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(cl((t-a)/(b-a))); se=lambda a,b,t:(lambda u:u**3*(u*(6*u-15)+10))(cl((t-a)/(b-a))); mx=lambda a,b,k:np.array(a,float)*(1-k)+np.array(b,float)*k
bump=lambda c,w,t:float(np.exp(-((t-c)/w)**2))
END=58.70; NAMES=['open','mistake','why','hall','down','you','ask','count','nohurt','fix','sorry','years','end']; CUTS=[0,2.40,5.30,8.62,14.12,19.95,24.15,29.62,35.00,39.48,46.05,50.90,54.80]
SUN=dict(pos=(-9.2,-3.45,4.6),to=(0,-.65,1.5)); O=np.array([1.52,-.72,.46])      # where the other statue stands
CH=(.04,-.80,0.)                                                     # the chisel: x, y, angle
def room(k=1.,sky=3.,c=(1.,.93,.82),sun=SUN,env=.05):
    o={}; Z.room(o); Z.dress(o); Z.stand(o,'st',T().scale([1,1.27,1])); k>1e-3 and Z.sun(o,k,c=c,**sun); Z.panel(o,'sky',(-15,-1.5,6),(0,-1,1.5),14,14,(.55,.74,1.),sky); Z.chisel(o,'ch',T().translate([CH[0],CH[1],Z.ST+.012]).rotate([0,0,1],float(np.degrees(CH[2]))).scale(1.35)); return o
# ---------------------------------------------------------------- the other statue and its pieces
PC=np.load(Z.A+'/pieces.npy'); NP=len(PC); _sim={}
def fall(i,t0,v0,w):                                                   # one piece as a ball with the size of the piece, 240 steps a second
    key=(i,t0)
    if key not in _sim:
        r=.030+.018*(i<3); p=PC[i]+O; v=np.array(v0,float); a=np.zeros(3); w=np.array(w,float); L=[(p.copy(),a.copy())]
        for s in range(int(7*240)):
            v[2]-=9.81/240; p=p+v/240; a=a+w/240; on=abs(p[0]-O[0])<.43 and abs(p[1]-O[1])<.46; g=(O[2] if on and p[2]>O[2]-.06 else 0.)+r
            if p[2]<g:
                p[2]=g; h=abs(v[2]); v[2]=.26*h if h>.35 else 0.; v[:2]*=.72 if h>.35 else .965; w=w*(.6 if h>.35 else .94)
                if on and h<.9: v[:2]+=np.array([.16,-.10])*.02
            L.append((p.copy(),a.copy()))
        _sim[key]=L
    return _sim[key]
SEQ=[8,9,11,10,6,7,12,0,1,4,5,2,3]; FT={8:15.62,9:15.74,11:17.10,10:17.16,6:17.24,7:17.95}; [FT.setdefault(i,18.60+.035*k) for k,i in enumerate([12,0,1,4,5,2,3])]; _r=np.random.default_rng(6); VEL={i:((.35+.5*_r.random()+(.25 if i<4 else 0),-.55*_r.random()-.15,.05),(_r.normal()*3,_r.normal()*4,_r.normal()*3)) for i in range(NP)}
MK=lambda v:Z.memo(('b','mark',round(v,3)),lambda:Z.mi.load_dict({'type':'twosided','b':{'type':'diffuse','reflectance':{'type':'rgb','value':float(v)}}}))
def other(o,t,state,rot=0.,mark=False):
    """state 'fall' on the film clock, 'broken' = after the fall, 'heal' = the pieces come back; rot turns everything about the stand"""
    RT=T().translate([float(O[0]),float(O[1]),0]).rotate([0,0,1],rot).translate([-float(O[0]),-float(O[1]),0])
    Z.figure(o,'ob','other_body',RT.translate([float(x) for x in O]),b=MK(.02) if mark else None); s=(.50,.55,1.); Z.stand(o,'s2',RT.translate([float(O[0]),float(O[1]),float(O[2])-Z.ST]).scale(list(s)))
    for i in range(NP):
        L=fall(i,FT[i],*VEL[i]); end=L[-1]
        if state=='fall':
            if t<FT[i]: g=ss(15.50,15.62,t)*.008+ss(16.98,17.10,t)*.006+ss(17.85,17.95,t)*.004+ss(18.45,18.6,t)*.008; d=PC[i]-PC.mean(0); p=PC[i]+O+d/np.linalg.norm(d)*g+np.array([(.004*ss(18.35,18.6,t)+.0025*(bump(15.58,.10,t)+bump(17.05,.10,t)+bump(17.92,.08,t)))*np.sin(t*70),0,0]); a=np.zeros(3)
            else: p,a=L[min(int((t-FT[i])*240),len(L)-1)]
        elif state=='broken': p,a=end
        else:
            k=SEQ[::-1].index(i); t0=43.35+.09*k; u=se(t0,t0+1.0,t); q=PC[i]+O; d=PC[i]-PC.mean(0); q=q+d/np.linalg.norm(d)*(.0045*(1-ss(45.35,45.75,t))+.0030); lf=ss(40.55,41.5,t)*(1-u); p=mx(end[0],q,u)+np.array([.012*np.sin(t*9+i)*lf,0,(.10+.05*(i%3))*lf])+np.array([.10*np.sin(np.pi*u),-.38*np.sin(np.pi*u),.22*np.sin(np.pi*u)]); a=end[1]*(1-u)
        an=float(np.linalg.norm(a)); A=RT.translate([float(x) for x in p]); A=A.rotate([float(x) for x in a/an],float(np.degrees(an))) if an>1e-4 else A
        Z.figure(o,f'p{i}',f'piece{i:02d}',A.translate([float(-x) for x in PC[i]]),b=MK(.35+.05*i) if mark else Z.marble('old'))
# ---------------------------------------------------------------- a hundred of them
SP=2.35; HB=[(i%10,i//10) for i in range(76)]; HS=[(i%10,i//10) for i in range(76,100)]; XY=lambda a,b:((a-4.5)*SP,b*SP)
WORDS={(5,0):'NEVER\nLEFT',(6,0):'NEVER\nTRIED',(5,1):'NEVER\nASKED',(6,1):'NEVER\nSANG',(5,2):'NEVER\nWENT',(6,2):'NEVER\nTRIED',(4,0):'NEVER\nSAID IT',(7,0):'NEVER\nBEGAN'}
def many(o,out,tight,who,step=.016,skip=(),fine=0,words=0):
    o['fl']=Z.memo(('hallfloor',),lambda:Z.shape('hf',*Z.quad([(-70,-40,0),(70,-40,0),(70,110,0),(-70,110,0)],[(-70,-40),(70,-40),(70,110),(-70,110)]),Z.tx('concrete_floor_worn_001',.42,.75,.02),smooth=False))
    for a,b in HB:
        if (a,b) in skip: continue
        x,y=XY(a,b); Z.block(o,f'h{a}_{b}',0,out,tight,who,step=.005 if fine and b==0 and a in(3,4,5) else .007 if words and (a,b) in WORDS else step,text=WORDS.get((a,b)) if words else None,A_=T().translate([x,y,Z.ST]),cached=True); Z.stand(o,f'hs{a}_{b}',T().translate([x,y,0]))
    for a,b in HS: x,y=XY(a,b); Z.figure(o,f'o{a}_{b}','other_body',T().translate([x,y,Z.ST])); Z.stand(o,f'os{a}_{b}',T().translate([x,y,0]).scale([.5,.55,1]))
def shot(t):
    n=NAMES[max(k for k,c in enumerate(CUTS) if t>=c-1e-6)]; d=dict(name=n,fov=32.,lens=0.,focus=3.,ex=1.,env=.05)
    if n in('open','end'):                                             # the same frame at both ends
        o=room()
        if n=='open': u=t/2.3; e=.120-.035*u-.215*max(0,(t-1.25)/1.1)**1.7; g=1.-.55*ss(1.3,2.2,t); z=ss(0,2.4,t)*.35; bd=.93-.62*cl(t/1.75)**1.15
        else: e=mx(-.07,.155,se(54.5,56.7,t))-.035*ss(57.3,58.7,t); g=mx(.15,1.,ss(54.9,55.9,t)); bd=.93; z=mx(1.2,0,se(54.8,58.5,t)); e-=.018*ss(58.25,58.7,t)
        o.update({}); Z.block(o,'B',0,float(e),float(g),(1.,float(bd)),step=.0022); d.update(o=o,cam=(mx((-.20,-2.62,1.78),(-.10,-2.28,1.80),z),mx((.02,0,1.715),(.03,0,1.74),z)),fov=30.)
        d['breath']=1.
    elif n=='mistake':
        a=1-ss(3.45,3.85,t); b=ss(3.62,4.05,t); o=room(.0,1.5); other(o,t,'broken',-50.); Z.spot(o,'l1',(3.3,-4.3,4.2),O+np.array([.05,0,.85]),(1.,.80,.58),74*a+1e-3,13,9); Z.spot(o,'l2',(-3.6,-3.4,3.6),(0,-.5,1.4),(1.,.95,.88),150*b+1e-3,24,17); Z.block(o,'B',0,float(mx(-.42,.125,se(3.85,4.75,t))),float(mx(.3,1,ss(4.2,4.8,t))),(1.,1.),step=.005)
        k=se(3.25,4.35,t)*.93+.07*ss(2.4,5.3,t); d.update(o=o,cam=(mx((1.55,-4.5,1.62),(.20,-4.9,1.66),k),mx((1.22,-.4,1.34),(.06,0,1.36),k)),fov=42.,env=.11)
    elif n=='why':
        p=.5*bump(6.62,.22,t)+.75*bump(7.05,.20,t)+1.*ss(7.25,7.7,t); sh=.004*np.sin(t*75)*(bump(6.6,.15,t)+bump(7.05,.15,t)+bump(7.6,.18,t)); o=room(); o['ch']=dict(o['ch'],to_world=T().translate([CH[0]+abs(sh),CH[1],Z.ST+.012+2*abs(sh)]).rotate([0,0,1],float(np.degrees(CH[2])+sh*900)).scale(1.35)); Z.block(o,'B',0,float(-.02+.165*p),.55+.45*ss(6.5,7.6,t),(1.,1.03),step=.004,A_=T().translate([sh*.6,0,Z.ST+abs(sh)*.5]))
        k=ss(5.3,8.7,t); d.update(o=o,cam=(mx((.95,-3.6,.72),(.62,-3.1,.80),k),mx((.05,0,1.28),(.04,0,1.33),k)),fov=44.)
    elif n in('hall','ask','count'):
        o={}; L=[]; W=np.array([1.,.86,.66]); C=np.array([.72,.86,1.]); q=(-.5,0.,(1.,0.))
        if n=='hall':
            for a,b in HB+HS: x,y=XY(a,b); on=max(.10,ss(0,.28,t-(8.42+.20*b+.05*abs(a-5.5)))); two=ss(12.55,12.95,t); w=0; S=(a,b)in HS; near=0; c=W*on*(0 if (a,b) in((5,5),(6,5),(5,6),(6,6)) else 1)*(1-two)*.9+two*(W*1.25 if (a,b)==(6,7) else C*1.25 if (a,b)==(5,7) else W*.02); L.append((x,y,1.12,c))
            k=se(9.1,13.0,t)*.985+.015*ss(8.6,9.6,t); x0=XY(5,7)[0]; cam=(mx((2.35,-6.6,1.95),(2.35,9.9,1.72),k),mx((2.35,4.5,1.2),(2.38,16.45,1.30),k)); fov=mx(60,58,k)
        elif n=='ask':
            L=[(x,y,1.15,C*.10) for x,y in(XY(a,b) for a,b in HB+HS)]; f=ss(26.0,26.15,t); L.append((XY(4,0)[0],0,1.15,W*1.3*(1-f)))
            TR=[(26.05,(2,1)),(26.80,(7,3)),(27.40,(1,5)),(27.90,(8,6)),(28.32,(4,2)),(28.66,(3,8)),(28.94,(6,4)),(29.16,(0,3)),(29.33,(9,1)),(29.47,(5,5))]
            for m_,(a_,(a,b)) in enumerate(TR): e_=TR[m_+1][0] if m_<9 else 29.56; x,y=XY(a,b); L.append((x,y,1.0,W*1.5*ss(a_,a_+.07,t)*(1-ss(e_-.02,e_+.10,t))))
            k=se(24.3,27.6,t); cam=(mx((XY(4,0)[0]-.9,-5.2,1.6),(-.2,-13.5,36.),k),mx((XY(4,0)[0],0,1.3),(0,10.4,0),k)); fov=mx(42,50,k)
        else:
            for a,b in HB: x,y=XY(a,b); on=ss(0,.16,t-(29.84+.0155*(b*10+a))); L.append((x,y,1.15,C*.10*(1-on)+(W*.95+C*.15)*on))
            for a,b in HS: x,y=XY(a,b); L.append((x,y,1.15,C*(.10+.10*ss(29.7,30.2,t))))
            e=mx(-.45,.13,se(32.15,33.35,t)); q=(float(np.round(e,2)),1.,(1.,1.)); k=se(31.5,34.3,t); cam=(mx((-.2,-13.5,36.),(-.95,-5.3,2.15),k),mx((0,10.4,0),(-1.10,0,1.32),k)); fov=mx(50,47,k)
        many(o,*q,step=.010 if n=='count' and t>32.8 else .016,words=n=='hall',fine=n=='count' and t>33.3,skip=((5,5),(6,5),(5,6),(6,6)) if n=='hall' else ()); Z.pools(o,'pool',L,k=1.9); d.update(o=o,cam=cam,fov=float(fov),env=-1.)
    elif n=='down':
        o=room(.9); other(o,t,'fall'); k=ss(14.1,18.5,t); h=se(18.5,19.5,t); d.update(o=o,cam=(mx(mx((1.45,-3.7,1.60),(1.60,-2.95,1.68),k),(1.60,-4.0,1.05),h),mx(mx((1.56,-.7,1.48),(1.62,-.7,1.56),k),(1.74,-.75,.88),h)),fov=42.,shake=.006*bump(19.02,.12,t))
    elif n=='you':
        o=room(.85); Z.block(o,'B',0,-.5,0.,step=.005); k=ss(19.9,24.2,t); d.update(o=o,cam=(mx((-.55,-5.2,1.55),(-.25,-4.5,1.58),k),(0.,0,1.33)),fov=36.,scan=(2.42-2.05*ss(20.75,22.7,t)),xray=1.)
    elif n=='nohurt':
        p=.50*ss(36.25,36.9,t)-.18*ss(36.95,37.35,t)+.22*bump(37.55,.13,t)+.30*bump(37.98,.13,t)+.68*ss(38.30,38.70,t); sh=.0035*np.sin(t*80)*(bump(37.55,.1,t)+bump(37.98,.1,t)+bump(38.5,.12,t)); o=room(1.); Z.block(o,'B',0,float(mx(-.13,.14,cl(p)) if p>.01 else -.5),float(mx(.55,1.,ss(36.3,36.9,t))),(1.,.95),step=.003); k=se(34.7,36.9,t); d.update(o=o,cam=(mx((-1.05,-5.1,1.75),(.42,-2.25,1.62),k)+np.array([0,0,sh]),mx((.02,-.3,1.30),(.09,-.5,1.72),k)),fov=36.)
    elif n=='fix':
        o=room(.55,2.2); other(o,t,'heal',-28.); g=ss(43.5,44.1,t); q=PC.mean(0)+np.array([-.03,.02,.05]); ca,sa=np.cos(np.radians(-28)),np.sin(np.radians(-28)); c=O+np.array([q[0]*ca-q[1]*sa,q[0]*sa+q[1]*ca,q[2]]); g>.01 and Z.orb(o,'mint',c,.035,Z.MINT,(110+170*ss(44.6,45.4,t))*g); k=se(43.2,45.9,t); a=se(39.5,41.4,t); d.update(o=o,cam=(mx(mx((1.9,-3.3,.62),(1.45,-4.1,1.30),a),(1.60,-2.85,1.72),k),mx(mx((1.95,-.95,.22),(1.66,-.75,1.05),a),(1.63,-.75,1.62),k)),fov=42.)
    elif n=='sorry':
        o=room(.0,.50); P=[(46.05,1.45,-1.05,1.75),(47.0,.45,-1.02,2.05),(47.8,-.42,-.98,1.80),(48.5,-.30,-1.0,1.12),(49.2,.30,-1.0,1.25),(50.0,.09,-1.02,1.70),(51.,.09,-.98,1.72)]; q=np.array(P); from scipy.interpolate import CubicSpline; p=CubicSpline(q[:,0],q[:,1:])(t); off=ss(50.42,50.72,t); off<.97 and Z.orb(o,'mint',p,.032*(1-off)**.5,Z.MINT,150); Z.spot(o,'l2',(-3.6,-3.4,3.6),(0,-.5,1.4),(.75,.85,1.),9,26,17); Z.block(o,'B',0,-.5,0.,step=.005)
        k=ss(46.05,50.9,t); d.update(o=o,cam=(mx((.55,-4.6,1.50),(.05,-3.3,1.66),k),mx((.18,0,1.45),(.05,0,1.62),k)),fov=40.,radial=(p,.52*ss(46.9,47.6,t)*(1-off)),xray=1.,ex=1.35)
    elif n=='years':
        u=(t-50.9)/3.9; days=4.5*(u**1.5)+.16; f=days%1; el=np.sin(np.pi*f); w=np.array([1.,mx(.62,.95,el),mx(.34,.86,el)]); pos=(-9.2,mx(-6.2,-1.3,f),2.6+3.2*el); o=room(1.25*el**.7+.0,2.0+1.6*el,c=w,sun=dict(pos=pos,to=(0,-.72,.8))); Z.block(o,'B',0,-.5,0.,step=.004); Z.dust(o,'du',.013*ss(.05,1.,u),x0=-.69,x1=.69,y0=-.955,y1=-.60,CH=CH); d.update(o=o,cam=(mx((.50,-1.95,1.16),(.36,-1.72,1.06),u),mx((.20,-.66,.62),(.20,-.68,.56),u)),fov=38.,lens=.004,focus=1.25)
    if n=='fix': d['seam']=ss(44.3,45.3,t)*(1-.25*ss(45.7,46.05,t))
    return d
def xlook(c,o,cam,fov,W,H,spp,seed):                                   # what the mint line shows: her, inside the block
    q={}; Z.figure(q,'her','her_cut',T().translate([0,0,Z.ST]),b=Z.marble('skin')); _,a=Z.render(q,cam,fov,W,H,8,env=('artist_workshop',.35,0.),seed=seed,guides=True,depth=2); N=a[...,7:10]; L=np.linalg.norm(N,axis=2); m=np.clip(L/.93,0,1)[...,None]; N=N/np.maximum(L,1e-3)[...,None]; N=cv2.GaussianBlur(N,(0,0),max(.5,W/1080*.9)); L=np.linalg.norm(N,axis=2)+1e-4
    f=np.array(cam[1],float)-np.array(cam[0],float); f/=np.linalg.norm(f); fr=1-np.abs((N@f)/L); rim=(fr**1.7)[...,None]; lit=np.clip((N@np.array([-.72,-.42,.55]))/L,0,1)[...,None]**1.5
    return np.float32(c*.16*(1-m*.6)+m*(rim*np.float32([.50,1.0,.90])*.80+lit*np.float32([.80,.88,.86])*.42+np.float32([.02,.05,.05])))
def seam(t,cam,fov,W,H):                                               # where the pieces meet: the repair shines
    q={}; other(q,t,'heal',-28.,mark=True); q.pop('s2'); _,a=Z.render(q,cam,fov,W,H,8,env=('artist_workshop',.3,0.),guides=True,depth=2); g=a[...,4:7].mean(2); z=a[...,3]; k=max(1,round(W/720)); K=np.ones((2*k+1,2*k+1),np.uint8); dz=cv2.dilate(z,K)-cv2.erode(z,K); e=((cv2.dilate(g,K)-cv2.erode(g,K))>.035)&(dz<.05)&(z>0); e=cv2.GaussianBlur(e.astype(np.float32),(0,0),W/1080*1.1); return e*1.3+cv2.GaussianBlur(e,(0,0),W/1080*9)*1.6
def frame(t,W,H,spp,seed=0):
    d=shot(t); cam=d['cam']; 
    if d.get('shake'): cam=(cam[0]+np.array([0,0,d['shake']*np.sin(t*90)]),cam[1]+np.array([0,0,d['shake']*np.sin(t*90)]))
    c=Z.render(d['o'],cam,d['fov'],W,H,spp,env=('artist_workshop',d['env'],0.),lens=d['lens'],focus=d['focus'],seed=seed)
    if d.get('xray'):
        x=xlook(c,d['o'],cam,d['fov'],W,H,spp,seed); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); pr=lambda p:Z.project(cam,d['fov'],W,H,p); a=pr((-Z.BW/2,-Z.BD/2,Z.ST)); b=pr((Z.BW/2,-Z.BD/2,Z.ST+Z.BH)); inb=ss_(a[0]-1,a[0]+1,xx)*ss_(b[0]+1,b[0]-1,xx)*ss_(b[1]-1,b[1]+1,yy)*ss_(a[1]+1,a[1]-1,yy)
        if 'scan' in d:
            yl=pr((0,-Z.BD/2,d['scan']))[1]; m=inb*ss_(yl+1.5,yl-1.5,yy); g=np.exp(-np.abs(yy-yl)/(H*.0016))*1.0+.35*np.exp(-np.abs(yy-yl)/(H*.010)); on=1. if Z.ST+.02<d['scan']<Z.ST+Z.BH else 0.; c=c*(1-m[...,None])+x*m[...,None]+(g*inb*on)[...,None]*Z.MINT.astype(np.float32)*1.1
        else:
            p,r=d['radial']; u,v,kk,_=pr(p); R_=np.hypot(xx-u,yy-v)/kk; m=inb*np.clip(1-R_/max(r,1e-3),0,1)**.55*(1. if r>.01 else 0); m=np.clip(m*1.25,0,.96)*ss_(.030,.075,R_); c=c*(1-m[...,None])+(x+c*.10)*m[...,None]
    if d.get('seam',0)>.01: c=c+(seam(t,cam,d['fov'],W,H)*d['seam'])[...,None]*Z.MINT.astype(np.float32)*.9
    g=cv2.GaussianBlur(np.maximum(c-1.1,0),(0,0),W*.022); return Z.tone(np.float32(c+.22*g),d['ex'])
ss_=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
if __name__=='__main__':
    import time; opt=lambda k,q:type(q)(sys.argv[sys.argv.index(k)+1]) if k in sys.argv else q
    if sys.argv[1]=='still':
        W=opt('--w',270); I=[]; 
        for t in map(float,sys.argv[2].split(',')): a=time.time(); c=frame(t,W,W*16//9,opt('--spp',8)); cv2.putText(c,f'{t:.2f}',(6,22),0,.6,(0,0,255),2); I.append(c); print(t,round(time.time()-a,1),flush=True)
        n=min(opt('--n',8),len(I)); I+=[np.zeros_like(I[0])]*(-len(I)%n); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]))
    elif sys.argv[1]=='world':
        OD=sys.argv[2]; W=opt('--w',1080); F=60; pi,pn=map(int,opt('--part','0/1').split('/')); os.makedirs(OD,exist_ok=True); q=[x for x in opt('--only','').split(',') if x]; nm=lambda i:NAMES[max(k for k,c in enumerate(CUTS) if i/F>=c-1e-6)]; L=[i for i in range(0,round(END*F),opt('--every',1)) if not q or nm(i) in q][pi::pn]
        for i in L:
            p=f'{OD}/{i:05d}.jpg'
            if not os.path.exists(p): a=time.time(); cv2.imwrite(p,frame(i/F,W,W*16//9,opt('--spp',8),seed=i%5),[1,96]); print(i,round(time.time()-a,1),flush=True)
    elif sys.argv[1]=='comp':                                          # world frames -> one file per clip; the hands come from the bank take (never in the repo)
        import subprocess; WD,OD=sys.argv[2:4]; TK=opt('--take','/home/claude/w78/take/1979.mp4'); os.makedirs(OD,exist_ok=True); H0,H1=41.68,43.28
        L=[(n,a,b) for n,a,b in zip(NAMES,CUTS,CUTS[1:]+[END]) if n!='fix']+[('fix',39.48,H0),('mend',H1,46.05)]
        for n,a,b in L:
            i0,i1=round(a*60),round(b*60); q=f'{WD}/list_{n}.txt'; open(q,'w').write(''.join(f"file '{os.path.abspath(WD)}/{min(i,round(END*60)-1):05d}.jpg'\nduration {1/60:.8f}\n" for i in range(i0,i1+2)))
            subprocess.run(['ffmpeg','-y','-v','error','-r','60','-f','concat','-safe','0','-i',q,'-vf','scale=1080:1920:flags=lanczos,fps=60,format=yuv420p','-frames:v',str(i1-i0+1),'-c:v','libx264','-preset','medium','-crf','13','-g','30',f'{OD}/{n}.mp4'],check=True)
        g="crop=930:1653:1790:480,scale=1080:1920:flags=lanczos,minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1,eq=saturation=.62:contrast=1.10:brightness=-.01:gamma=1.02,colorbalance=rs=.05:gs=.01:bs=-.07:rm=.05:bm=-.06,vignette=PI/4.2"
        subprocess.run(['ffmpeg','-y','-v','error','-ss','7.2','-t','2.2','-i',TK,'-vf',g+',format=yuv420p','-frames:v',str(round((H1-H0)*60)+1),'-an','-c:v','libx264','-preset','medium','-crf','13','-g','30',f'{OD}/hands.mp4'],check=True)
