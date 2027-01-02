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
def relief(o,e,A_=None,step=.003,key='B',fillet=False):                 # the sculpture itself comes through the solid stone; no swelling: it smeared the folds
    A_=A_ if A_ is not None else T().translate([0,0,Z.ST]); on=e>-.53; f=on and fillet; Z.block(o,key,0,float(e-.045) if f else -.5,.45 if f else 0.,(1.,1.),step=step,A_=A_)
    if on: Z.figure(o,key+'her','her_cut',A_.translate([0,float(-(Z.BD/2-.02)-e),0]),b=Z.marble('skin'))
SEQ=[8,9,11,10,1,6,12,0,4,5,2,3,7]; FT={8:15.60,9:15.72,1:17.06,11:17.12,10:17.16}; [FT.setdefault(i,18.60+.035*k) for k,i in enumerate([0,6,12,4,5,2,3,7])]; _r=np.random.default_rng(6); VEL={i:((.35+.5*_r.random()+(.25 if i<4 else 0),-.55*_r.random()-.15,.05),(_r.normal()*3,_r.normal()*4,_r.normal()*3)) for i in range(NP)}
FQ={i:3.92+.075*k for k,i in enumerate(SEQ)}                            # on the word MISTAKE she breaks in one go
MK=lambda v:Z.memo(('b','mark',round(v,3)),lambda:Z.mi.load_dict({'type':'twosided','b':{'type':'diffuse','reflectance':{'type':'rgb','value':float(v)}}}))
def other(o,t,state,rot=0.,mark=False):
    """state 'fall' on the film clock, 'broken' = after the fall, 'heal' = the pieces come back; rot turns everything about the stand"""
    RT=T().translate([float(O[0]),float(O[1]),0]).rotate([0,0,1],rot).translate([-float(O[0]),-float(O[1]),0])
    Z.figure(o,'ob','other_body',RT.translate([float(x) for x in O]),b=MK(.02) if mark else None); s=(.50,.55,1.); Z.stand(o,'s2',RT.translate([float(O[0]),float(O[1]),float(O[2])-Z.ST]).scale(list(s)))
    for i in range(NP):
        L=fall(i,FT[i],*VEL[i]); end=L[-1]
        if state=='quick': p,a=L[min(int((t-FQ[i])*240),len(L)-1)] if t>=FQ[i] else (PC[i]+O+np.array([.003*bump(3.95,.12,t)*np.sin(t*70),0,0]),np.zeros(3))
        elif state=='fall':
            if t<FT[i]: g=ss(15.50,15.62,t)*.008+ss(16.98,17.10,t)*.006+ss(17.85,17.95,t)*.004+ss(18.45,18.6,t)*.008; d=PC[i]-PC.mean(0); p=PC[i]+O+d/np.linalg.norm(d)*g+np.array([(.004*ss(18.35,18.6,t)+.0025*(bump(15.58,.10,t)+bump(17.05,.10,t)+bump(17.92,.08,t)))*np.sin(t*70),0,0]); a=np.zeros(3)
            else: p,a=L[min(int((t-FT[i])*240),len(L)-1)]
        elif state=='broken': p,a=end
        else:
            k=SEQ[::-1].index(i); t0=41.95+.185*k; u=se(t0,t0+1.0,t); q=PC[i]+O; d=PC[i]-PC.mean(0); q=q+d/np.linalg.norm(d)*(.0045*(1-ss(45.35,45.75,t))+.0030); lf=ss(40.5,41.4,t)*(1-u); p=mx(end[0],q,u)+np.array([.012*np.sin(t*9+i)*lf,0,(.10+.05*(i%3))*lf])+np.array([.10*np.sin(np.pi*u),-.38*np.sin(np.pi*u),.22*np.sin(np.pi*u)]); a=end[1]*(1-u)
        an=float(np.linalg.norm(a)); A=RT.translate([float(x) for x in p]); A=A.rotate([float(x) for x in a/an],float(np.degrees(an))) if an>1e-4 else A
        Z.figure(o,f'p{i}',f'piece{i:02d}',A.translate([float(-x) for x in PC[i]]),b=MK(.35+.05*i) if mark else Z.marble('old'))
# ---------------------------------------------------------------- a hundred of them
SP=2.35; NARROW=[0]; HB=[(i%10,i//10) for i in range(76)]; HS=[(i%10,i//10) for i in range(76,100)]; XY=lambda a,b:((a-4.5)*1.85,b*3.3) if NARROW[0] else ((a-4.5)*SP,b*SP)
WORDS={(5,0):'NEVER\nASKED',(6,0):'NEVER\nTRIED',(5,1):'NEVER\nLEFT',(6,1):'NEVER\nSANG',(5,2):'NEVER\nWENT',(6,2):'NEVER\nTRIED',(4,0):'NEVER\nSAID IT',(7,0):'NEVER\nBEGAN'}
def chips(o,t,t0=58.02):                                               # the first blow: a few chips leave the stone in front of her
    if t<t0: return
    r_=np.random.default_rng(9); u=t-t0
    for i in range(16):
        v=np.array([r_.normal()*.55,-.9-.8*r_.random(),.5+1.1*r_.random()]); p=np.array([.10+.05*r_.normal(),-.70,1.62+.05*r_.normal()])+v*u+np.array([0,0,-4.905*u*u]); sc=.16+.20*r_.random()**2; Z.figure(o,f'c{i}',f'piece{8+i%5:02d}',T().translate([float(x) for x in p]).rotate([float(r_.normal()),1.,.3],float(u*500*r_.normal()+i*40)).scale(sc*1.5).translate([float(-x) for x in PC[8+i%5]]),b=Z.marble('skin'))
def many(o,out,tight,who,step=.016,skip=(),fine=0,words=0):
    o['fl']=Z.memo(('hallfloor',),lambda:Z.shape('hf',*Z.quad([(-70,-40,0),(70,-40,0),(70,110,0),(-70,110,0)],[(-70,-40),(70,-40),(70,110),(-70,110)]),Z.tx('concrete_floor_worn_001',.42,.75,.02),smooth=False))
    for a,b in HB:
        if (a,b) in skip: continue
        x,y=XY(a,b); Z.block(o,f'h{a}_{b}',0,out,tight,who,step=.005 if fine and b==0 and a in(3,4,5) else .007 if words and (a,b) in WORDS else step,text=WORDS.get((a,b)) if words else None,A_=T().translate([x,y,Z.ST]),cached=True); Z.stand(o,f'hs{a}_{b}',T().translate([x,y,0]))
    for a,b in HS:
        if (a,b) in skip: continue
        x,y=XY(a,b); Z.figure(o,f'o{a}_{b}','other_body',T().translate([x,y,Z.ST])); Z.stand(o,f'os{a}_{b}',T().translate([x,y,0]).scale([.5,.55,1]))
def shot(t):
    n=NAMES[max(k for k,c in enumerate(CUTS) if t>=c-1e-6)]; d=dict(name=n,fov=32.,lens=0.,focus=3.,ex=1.,env=.05)
    if n in('open','end','mistake'):                                   # 0 to 5.3 is one take. She is inside; the line goes up and the stone closes over her on REGRET. The end opens it again
        o=room(.92); a0=((-.22,-4.05,1.58),(-.02,0,1.37)); a1=((-.10,-3.55,1.60),(0,0,1.40))
        if n=='end': z=se(54.8,58.6,t); a=(mx((-.02,-3.25,1.64),a0[0],z),mx((.02,0,1.45),a0[1],z)); d.update(scan=mx(2.36,.55,se(55.0,57.35,t)),xray=1.); Z.block(o,'B',0,-.5,0.,step=.004); d.update(o=o,cam=a,fov=36.)
        else:
            k=se(2.05,3.85,t); z=ss(0,2.3,t); a=(mx(mx(a0[0],a1[0],z),(1.02,-5.9,1.62),k),mx(mx(a0[1],a1[1],z),(.92,0,1.20),k)); bk=ss(.95,2.55,t); other(o,t,'quick',-30.)
            relief(o,float(mx(-.24,.140,bk)) if bk>1e-4 else -.56,step=.004); d.update(o=o,cam=a,fov=float(mx(36.,45.,k)))
            if t<2.27: d.update(xray=1.,scan=mx(.50,2.36,cl(t/2.08)**1.25),below=0)
    elif n=='why':
        sh=.004*np.sin(t*75)*(bump(6.6,.15,t)+bump(7.05,.15,t)+bump(7.6,.18,t)); o=room(); o['ch']=dict(o['ch'],to_world=T().translate([CH[0]+abs(sh),CH[1],Z.ST+.012+2*abs(sh)]).rotate([0,0,1],float(np.degrees(CH[2])+sh*900)).scale(1.35)); e=.128-.022*ss(5.3,6.4,t)+.018*bump(6.62,.16,t)+.024*bump(7.05,.16,t)+.085*ss(7.2,8.1,t); relief(o,float(e+.012),step=.003,A_=T().translate([sh*.6,0,Z.ST+abs(sh)*.5]))
        k=ss(5.3,8.7,t); d.update(o=o,cam=(mx((.62,-4.0,1.40),(.20,-2.75,1.66),k),mx((.05,0,1.34),(.05,0,1.62),k)),fov=42.)
    elif n in('hall','ask','count'):
        NARROW[0]=int(n!='hall'); o={}; L=[]; W=np.array([1.,.86,.66]); C=np.array([.72,.86,1.]); W,C=(np.array([1.,.94,.85]),np.array([.97,.97,1.])) if n=='hall' else (W,C); q=(-.5,0.,(1.,0.))
        if n=='hall':
            for a,b in HB+HS: x,y=XY(a,b); on=max(.10,ss(0,.28,t-(8.42+.20*b+.05*abs(a-5.5)))); two=ss(12.55,12.95,t); w=0; S=(a,b)in HS; near=0; c=W*on*(0 if a in(4,5,6,7) and b>4 else 1)*(1-two)*.9+two*W*.02; L.append((x,y,1.12,c))
            k=se(8.75,12.95,t)*.99+.01*ss(12.8,14.1,t); cam=(mx((2.35,-7.0,1.72),(2.10,11.0,1.72),k),mx((2.35,4.5,1.42),(2.10,16.1,1.34),k)); fov=mx(56,58,k); L+=[(1.42,16.1,1.0,C*1.25*max(two,.5*ss(0,.3,t-10.))),(3.10,16.1,.95,W*1.35*max(two,.5*ss(0,.3,t-10.)))]
            A=T().translate([1.42,16.1,Z.ST]); relief(o,float(mx(-.56,.14,se(12.2,13.25,t))),key='K',A_=A,step=.005); Z.stand(o,'Ks',T().translate([1.42,16.1,0])); M=T().translate([3.10,16.1,Z.ST]).rotate([0,0,1],-35); Z.figure(o,'Ko','other_body',M); Z.stand(o,'Kt',T().translate([3.10,16.1,0]).scale([.5,.55,1]))
        elif n=='ask':
            L=[(x,y,1.15,C*.10) for x,y in(XY(a,b) for a,b in HB+HS)]; f=ss(26.0,26.15,t); L.append((XY(4,0)[0],0,1.15,W*1.3*(1-f)))
            TR=[(26.05,(2,1)),(26.80,(7,3)),(27.40,(1,5)),(27.90,(8,6)),(28.32,(4,2)),(28.66,(3,8)),(28.94,(6,4)),(29.16,(0,3)),(29.33,(9,1)),(29.47,(5,5))]
            for m_,(a_,(a,b)) in enumerate(TR): e_=TR[m_+1][0] if m_<9 else 29.56; x,y=XY(a,b); L.append((x,y,.92,W*1.5*ss(a_,a_+.07,t)*(1-ss(e_-.02,e_+.10,t))))
            k=se(24.3,27.6,t); cam=(mx((XY(4,0)[0]-.9,-5.2,1.6),(0,-7.,37.5),k),mx((XY(4,0)[0],0,1.3),(0,16.9,0),k)); fov=mx(42,50,k)
        else:
            for a,b in HB: x,y=XY(a,b); on=ss(0,.16,t-(29.80+.0095*(b*10+a))); L.append((x,y,.95,C*.10*(1-on)+(W*.95+C*.15)*on))
            for a,b in HS: x,y=XY(a,b); L.append((x,y,1.15,C*.10+W*.34*ss(29.9,30.6,t)))
            e=mx(-.56,.14,se(32.1,33.4,t)); k=se(31.5,34.3,t); cam=(mx((0,-7.,37.5),(-.72,-5.3,2.15),k),mx((0,16.9,0),(-.90,0,1.32),k)); fov=mx(50,47,k)
        if n=='count' and t>32.1:
            for a,b in HB: x,y=XY(a,b); Z.figure(o,f'hh{a}_{b}','her_cut',T().translate([x,y-(Z.BD/2-.02)-float(e),Z.ST]),b=Z.marble('skin'))
        many(o,*q,step=.010 if n=='count' and t>32.8 else .016,words=n=='hall',fine=n=='count' and t>33.3,skip=[(a,b) for a in(4,5,6,7) for b in(5,6,7)] if n=='hall' else ()); Z.pools(o,'pool',L,k=1.9); d.update(o=o,cam=cam,fov=float(fov),env=-1.)
    elif n=='down':
        o=room(.9); Z.spot(o,'rim',(4.4,-3.2,2.9),(1.75,-.8,1.5),(1.,.86,.70),26.,24,14); other(o,t,'fall'); k=ss(14.1,18.5,t); h=se(18.5,19.5,t); d.update(o=o,cam=(mx(mx((1.45,-3.7,1.60),(1.60,-2.95,1.68),k),(1.60,-4.7,1.25),h),mx(mx((1.56,-.7,1.48),(1.62,-.7,1.56),k),(1.78,-.75,1.10),h)),fov=42.,shake=.006*bump(19.02,.12,t))
    elif n=='you':
        o=room(.85); Z.block(o,'B',0,-.5,0.,step=.005); k=ss(19.9,24.2,t); d.update(o=o,cam=(mx((-.55,-5.2,1.55),(-.25,-4.5,1.58),k),(0.,0,1.33)),fov=36.,scan=(2.42-2.05*ss(20.75,22.7,t)),xray=1.)
    elif n=='nohurt':
        sh=.0035*np.sin(t*80)*(bump(36.15,.1,t)+bump(36.60,.1,t)+.6*bump(37.9,.15,t)); o=room(1.); w=se(36.55,37.95,t); relief(o,float(mx(-.56,.15,w)) if t>36.56 else -.56); k=se(34.9,38.3,t); d.update(o=o,cam=(mx((-1.05,-5.1,1.75),(.30,-2.35,1.68),k)+np.array([0,0,sh]),mx((.02,-.3,1.30),(.07,-.5,1.72),k)),fov=36.)
    elif n=='fix':
        o=room(.60,2.2); Z.spot(o,'rim',(4.2,-3.6,2.7),(1.7,-.8,1.35),(1.,.86,.70),20.,24,14); other(o,t,'heal',-28.); g=ss(41.9,42.6,t); q=PC.mean(0)+np.array([-.03,.02,.05]); ca,sa=np.cos(np.radians(-28)),np.sin(np.radians(-28)); c=O+np.array([q[0]*ca-q[1]*sa,q[0]*sa+q[1]*ca,q[2]]); g>.01 and Z.orb(o,'mint',c,.035,Z.MINT,(110+170*ss(44.6,45.4,t))*g); k=se(41.9,45.4,t); a=se(39.5,41.4,t); d.update(o=o,cam=(mx(mx((1.9,-3.3,.62),(1.45,-4.1,1.30),a),(1.60,-3.05,1.62),k),mx(mx((1.95,-.95,.22),(1.66,-.75,1.05),a),(1.66,-.75,1.47),k)),fov=42.)
    elif n=='sorry':
        o=room(.0,.50); P=[(46.05,.80,-1.08,1.62),(47.0,.45,-1.02,2.05),(47.8,-.42,-.98,1.80),(48.5,-.34,-1.0,1.10),(49.2,.30,-1.0,1.02),(50.0,.56,-1.0,1.38),(51.,.58,-.98,1.42)]; q=np.array(P); from scipy.interpolate import CubicSpline; p=CubicSpline(q[:,0],q[:,1:])(t); off=ss(50.42,50.72,t); off<.97 and Z.orb(o,'mint',p,.017*(1-off)**.5,Z.MINT*.8+.2,520); Z.spot(o,'l2',(-3.6,-3.4,3.6),(0,-.5,1.4),(.75,.85,1.),9,26,17); Z.block(o,'B',0,-.5,0.,step=.005)
        k=ss(46.05,50.9,t); d.update(o=o,cam=(mx((.55,-4.6,1.50),(.05,-3.3,1.66),k),mx((.18,0,1.45),(.05,0,1.62),k)),fov=40.,radial=(p,(.52*ss(46.9,47.6,t)+.75*ss(48.8,49.7,t))*(1-off)),xray=1.,ex=1.35)
    elif n=='years':
        u=(t-50.9)/3.9; days=1.55*u+.20; f=days%1; el=np.sin(np.pi*f); w=np.array([1.,mx(.62,.95,el),mx(.34,.86,el)]); pos=(-9.2,mx(-6.2,-1.3,f),2.6+3.2*el); o=room(1.0*el**.7+.0,3.6+.6*el,c=w,sun=dict(pos=pos,to=(0,-.72,.8))); Z.block(o,'B',0,-.5,0.,step=.004); w_=.95*ss(.10,1.,u); Z.stand(o,'st',T().scale([1,1.27,1]),b=Z.dusty(w_)); Z.chisel(o,'ch',T().translate([CH[0],CH[1],Z.ST+.0175]).scale(1.35),w=round(float(.9*ss(.15,1.,u)),2)); d.update(o=o,cam=(mx((.50,-1.95,1.16),(.36,-1.72,1.06),u),mx((.20,-.66,.62),(.20,-.68,.56),u)),fov=38.,lens=.004,focus=1.25)
    if n=='fix': d['seam']=ss(43.2,45.3,t)*(1-.25*ss(45.7,46.05,t))
    return d
def xlook(c,o,cam,fov,W,H,spp,seed):                                   # what the mint line shows: her, inside the block
    q={}; Z.figure(q,'her','her_cut',T().translate([0,0,Z.ST]),b=Z.marble('skin')); _,a=Z.render(q,cam,fov,W,H,8,env=('artist_workshop',.35,0.),seed=seed,guides=True,depth=2); N=a[...,7:10]; L=np.linalg.norm(N,axis=2); m=np.clip(L/.93,0,1)[...,None]; N=N/np.maximum(L,1e-3)[...,None]; N=cv2.GaussianBlur(N,(0,0),max(.5,W/1080*.9)); L=np.linalg.norm(N,axis=2)+1e-4
    f=np.array(cam[1],float)-np.array(cam[0],float); f/=np.linalg.norm(f); fr=1-np.abs((N@f)/L); rim=(fr**1.7)[...,None]; lit=np.clip((N@np.array([-.72,-.42,.55]))/L,0,1)[...,None]**1.5
    return np.float32(c*.16*(1-m*.6)+m*(rim*np.float32([.50,1.0,.90])*.80+lit*np.float32([.80,.88,.86])*.42+np.float32([.02,.05,.05])))
def seam(t,cam,fov,W,H):                                               # where the pieces meet: the repair shines
    q={}; other(q,t,'heal',-28.,mark=True); q.pop('s2'); _,a=Z.render(q,cam,fov,W,H,8,env=('artist_workshop',.3,0.),guides=True,depth=2); g=a[...,4:7].mean(2); z=a[...,3]; k=max(1,round(W/1080)); K=np.ones((2*k+1,2*k+1),np.uint8); dz=cv2.dilate(z,K)-cv2.erode(z,K); e=((cv2.dilate(g,K)-cv2.erode(g,K))>.035)&(dz<.05)&(z>0); e=cv2.medianBlur(e.astype(np.uint8),3); e=cv2.GaussianBlur(e.astype(np.float32),(0,0),W/1080*1.1); return e*1.0+cv2.GaussianBlur(e,(0,0),W/1080*7)*.9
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
        OD=sys.argv[2]; W=opt('--w',1080); F=60; pi,pn=map(int,opt('--part','0/1').split('/')); os.makedirs(OD,exist_ok=True); q=[x for x in opt('--only','').split(',') if x]; rg=[tuple(map(float,x.split('-'))) for x in opt('--range','').split(',') if x]; nm=lambda i:NAMES[max(k for k,c in enumerate(CUTS) if i/F>=c-1e-6)]; L=[i for i in range(0,round(END*F),opt('--every',1)) if (not q or nm(i) in q) and (not rg or any(a<=i/F<b for a,b in rg))][pi::pn]
        for i in L:
            p=f'{OD}/{i:05d}.jpg'
            if not os.path.exists(p): a=time.time(); cv2.imwrite(p,frame(i/F,W,W*16//9,opt('--spp',8),seed=i%5),[1,96]); print(i,round(time.time()-a,1),flush=True)
    elif sys.argv[1]=='comp':                                          # world frames -> one file per clip, with the dust of the bank take floating in the light of the studio (take never in the repo)
        import subprocess; WD,OD=sys.argv[2:4]; TK=opt('--take','/home/claude/w78/take/dust.mp4'); os.makedirs(OD,exist_ok=True); DUST=dict(open=.55,mistake=.55,why=.5,down=.55,you=.3,nohurt=.5,fix=.45,sorry=.25,years=.95,end=.55)
        for n,a,b in zip(NAMES,CUTS,CUTS[1:]+[END]):
            i0,i1=round(a*60),round(b*60); q=f'{WD}/list_{n}.txt'; open(q,'w').write(''.join(f"file '{os.path.abspath(WD)}/{min(i,round(END*60)-1):05d}.jpg'\nduration {1/60:.8f}\n" for i in range(i0,i1+2))); k=DUST.get(n,0)
            A='[0:v]scale=1080:1920:flags=lanczos,fps=60,format=gbrp[w]'; f=A+';[w]null[o]' if not k else A+f";[1:v]crop=ih*9/16:ih:(iw-ih*9/16)*{.2+.6*((len(n)*7)%5)/4:.2f}:0,scale=1080:1920:flags=lanczos,minterpolate=fps=60:mi_mode=blend,format=gray,gblur=sigma=1.1,format=gbrp,lutrgb=r='clip((val-10)*{k*2.2},0,255)':g='clip((val-10)*{k*2.07:.3f},0,255)':b='clip((val-10)*{k*1.85:.3f},0,255)'[d];[w][d]blend=all_mode=screen:shortest=1[o]"
            subprocess.run(['ffmpeg','-y','-v','error','-r','60','-f','concat','-safe','0','-i',q,'-stream_loop','-1','-ss','0' if n in('open','end') else f'{a%7:.2f}','-i',TK,'-filter_complex',f,'-map','[o]','-pix_fmt','yuv420p','-frames:v',str(i1-i0+1),'-c:v','libx264','-preset','medium','-crf','13','-g','30',f'{OD}/{n}.mp4'],check=True); print(n,flush=True)
