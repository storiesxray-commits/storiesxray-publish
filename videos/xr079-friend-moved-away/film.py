"""xr079: one sofa, two friends, one seat for every month. python film.py world <t0> <t1> <out> [--w 1080] [--spp 10] [--fps 60] [--part i/n]   (our world, no people: runs in the cloud)
python film.py comp <world dir> <out.mp4|dir> [...]   people (real takes, never in the repo), captions.   All shots are functions of time; words come from timing.json"""
import sys,os,json,numpy as np,cv2
V=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(V+'/../..'); sys.path.insert(0,R+'/engine/sofa'); S=.74; FONT=R+'/assets/fonts/SpaceGrotesk-700.ttf'
ss=lambda a,b,t:(lambda u:float(u*u*(3-2*u)))(np.clip((t-a)/(b-a),0,1)); se=lambda a,b,t:(lambda u:float(u**3*(u*(6*u-15)+10)))(np.clip((t-a)/(b-a),0,1)); mx=lambda a,b,k:np.array(a,float)*(1-k)+np.array(b,float)*k
END=42.80; CUTS=[0,1.83,3.75,5.95,9.15,12.02,14.62,17.05,19.80,23.58,25.28,27.20,29.05,30.60,32.20,35.45,38.80]
NAMES=['away','bump','crane','months','split','family','drift','call','women','men','line','empty','play','night','study','again','coming']
def chain(F,sgn=1,n=80):
    """her seat at 0; everybody else's end at F metres; the sofa grows between them: whole seats travel with the friend, the new one swells next to her"""
    o=[(0,0,0,0,0,1.)]; k=0
    while k<n:
        y=F-k*S
        if y<S*1.0: break
        o.append((y,0,0,0,k+1,1.)); k+=1
    g=(F-k*S)-0; w=g-0                                                 # free room between her seat and the last whole one: w in 0..S
    if w>.03: o.append((S/2+w/2-.0,0,0,0,k+1,w/S)) if sgn>0 else None
    return [(sgn*a,b,c,d,int(e),f) for a,b,c,d,e,f in o]
def far(t):                                                           # metres to the friend in the long view
    if t<1.83: return S*(3.0+9.5*(t/1.83)**1.35)
    if t<5.95: return S*(13+10*ss(3.75,5.95,t))
    if t<14.62: return S*(7+.25*ss(12.,14.6,t))
    if t<17.05: return S*(7+sum(4.2*se(a,a+.42,t) for a in(14.75,15.0,15.57,16.0,16.45)))
    if t<19.80: return S*24
    if t<23.58: return S*(18-sum(3.6*se(a,a+.50,t) for a in(20.9,21.85,22.25,22.62)))
    if t<38.80: return S*(5+13*ss(35.3,38.9,t)**1.2)
    if t<42.05: return S*(18-17.0*se(39.2,41.25,t))
    return S*(1.0+2.0*((t-42.05)/.75)**1.35)                          # and it starts again: loops into frame 0
def shot(t):
    i=max(k for k,c in enumerate(CUTS) if t>=c-1e-6); n=NAMES[i]; u=t-CUTS[i]; d=dict(name=n,seats=[],arms=[],fov=58,sun=102.,people=[],centre=(0,0),env='spruit_sunrise',light=1.,far=60.,nums=0,chairs=0,caps=0)
    if n in('away','family','drift','women','again','coming','crane'):
        F=far(t); d.update(seats=chain(F),arms=[-.47,F+.47],F=F)
        cam=((.10,-2.15,1.50),(-.44,3.,.80))
        if n=='away': cam=(mx((.06,-2.02,1.46),(.12,-2.30,1.56),ss(0,1.8,t)),mx((-.46,3.,.78),(-.40,3.,.84),ss(0,1.8,t)))
        if n=='crane': k=se(3.6,6.1,t); cam=(mx((.5,-3.0,1.9),(1.5,-6.4,5.4),k),mx((-.3,4.,.7),(-.1,9.,.0),k)); d['far']=45.; d['haze']=(1.35,1.10,.74,float(mx(60,14,k)),float(mx(90,22,k)))
        if n=='family': cam=(mx((.05,-3.15,1.72),(.02,-2.95,1.68),ss(12,14.6,t)),(-.78,1.9,.66)); d['chairs']=1
        if n=='drift': cam=(mx((.12,-2.3,1.56),(.10,-2.0,1.50),ss(14.6,17,t)),mx((-.44,3.,.84),(-.30,3.,.92),ss(14.6,17,t))); d['fov']=mx(56,44,ss(14.6,17,t))
        if n=='women': cam=(mx((.16,-2.45,1.58),(.10,-2.2,1.52),ss(19.8,23.5,t)),(-.44,3.,.84))
        if n=='again': cam=(mx((-1.15,-2.5,1.15),(-1.35,-2.9,1.3),ss(35.4,38.8,t)),(-.10,3.,.78))
        if n=='coming': cam=(mx((.14,-2.5,1.58),(.06,-2.02,1.46),ss(38.8,42.3,t)),mx((-.44,3.,.84),(-.46,3.,.78),ss(38.8,42.3,t)))
        d['cam']=cam; d['people']=[] if n=='crane' and 0 else ['far','near']
    elif n=='months':
        v=S*(-.5+1.0*min(u,1.0)+16.1*se(.55,2.70,u))+.30; d.update(seats=[(-k*S,0,0,0,k,1.) for k in range(-3,26)],nums=18,cam=((-1.95,-v+.55,1.02),(.25,-v-.42,.66)),fov=54); d['centre']=(-1.,-6.5)
    elif n=='split':
        d.update(star=6,grow=se(-.3,2.75,u),cam=(mx((-2.6,-3.9,3.5),(-4.2,-6.6,6.6),se(0,2.9,u)),(0,.55,.2)),fov=52,caps=1,far=40.,haze=(.62,.55,.36,13.,20.))
    elif n=='call':
        d.update(seats=chain(far(t)),arms=[far(t)+.47],cam=(mx((-.02,-1.35,1.30),(-.10,-1.18,1.27),ss(17,19.8,t)),(-.60,2.6,.98)),fov=50,F=far(t),people=['far','near2'],pulse=(17.9,19.6))
    elif n in('men','line','empty'):
        d.update(seats=[(-q*S,0,0,0,q,1.) for q in range(0,9)],arms=[.47,-8*S-.47],fov=44,people=['him'],cam=(mx((-2.05,-.95,1.28),(-1.95,-.90,1.27),ss(23.5,25.3,t)),(.25,-.05,1.16)))
        if n!='men': k=se(25.0,27.1,t); d.update(fov=48,people=['himfar','herfar'],centre=(-8.,-2.),cam=(mx((-9.0,-1.9,1.55),(-15.2,-2.96,1.75),k),mx((.2,-1.9,1.25),(.2,-2.96,1.55),k)))
        if n=='empty': k=ss(26.9,29.3,t); d.update(fov=42,centre=(-1.9,4.),cam=(mx((-2.15,4.45,1.42),(-1.95,3.95,1.40),k),mx((.34,-3.,1.62),(.38,-3.,1.58),k)))
    elif n in('play','night'):
        G=S*(12*(1-se(29.0,30.05,t))) if n=='play' else 0
        q=[(0,0,0,0,0,1.),(-.70-G,0,0,0,1,1.),(-.70-G-S,0,0,0,2,1.)]; y=-.70-G+S
        while y<-.30: q.append((y,0,0,0,int(abs(y)/S)%3,1.)) ; y+=S
        d.update(seats=q,arms=[.47,-.70-G-S-.47],cam=(mx((-2.72,-1.12,1.36),(-2.55,-1.02,1.35),ss(29,30.6,t)),(.30,-.13,1.27)),fov=45,people=['himb','herb'],G=G)
        if n=='night': d.update(env='vignaioli_night',sun=0.,light=1.,cam=(mx((-2.52,-1.20,1.34),(-2.42,-1.15,1.34),ss(30.6,32.2,t)),(.25,-.22,1.50)),people=['hime','here'])
    elif n=='study':
        d.update(grid=5,cam=(mx((-9.6,-8.,6.4),(-10.6,-8.8,7.4),ss(32.2,35.4,t)),(-.1,.2,-.2)),fov=46,far=40.,haze=(.62,.55,.36,17.,18.))
    return d
def world(t,W,H,spp):
    import sofa as Z; d=shot(t); n=d['name']
    if n=='bump': return None
    seats=[];ex={}; T=Z.T
    def put(k,y,dz,yaw,lean,v,w=1.,base=None): ex[f'q{k}']={'type':'instance','to_world':(base or T())@T().translate([0,y,dz]).rotate([0,0,1],yaw).scale([1,max(w,.03),1]),'g':{'type':'ref','id':f'mod{v%3}'}}
    for k,q in enumerate(d['seats']): put(k,*q)
    if d['nums']:
        for k in range(18): ex[f'n{k}']=Z.decal(str(k+1),k%3,FONT,size=.44)(-k*S)
    if d.get('star'):
        for a in range(6):
            B=T().rotate([0,0,1],a*60+14); L=.95+d['grow']*(3.2+1.1*((a*37)%5)/4); y=L+S*.0; k=0
            while y>.62: put(f'{a}_{k}',y,0,0,0,(a+k)%3,1.,B); y-=S; k+=1
            ex[f'ar{a}']={'type':'instance','to_world':B@T().translate([0,L+.47,0]),'g':{'type':'ref','id':'arm'}}; ex.update({f'c{a}{k}':v for k,v in cap(Z,B@T().translate([-.10,L,.50]).rotate([0,0,1],20*a)).items()})
    if d.get('grid'):
        for a in range(5):
            for b in range(5):
                B=T().translate([(a-2)*1.75,(b-2)*1.95,0]).rotate([0,0,1],[-18,9,-4,14,-9][(a*2+b)%5]); k=a*5+b; put(k,0,0,0,0,k%3,1.,B); ex[f'aa{k}']={'type':'instance','to_world':B@T().translate([0,.47,0]),'g':{'type':'ref','id':'arm'}}; ex[f'ab{k}']={'type':'instance','to_world':B@T().translate([0,-.47,0]),'g':{'type':'ref','id':'arm'}}
    if d['chairs']:
        for (nm,x,y,yaw,t0) in (('ArmChair_01',-1.28,.35,-75,12.35),('Rockingchair_01',-1.42,1.45,-110,12.95),('painted_wooden_chair_01',-1.20,-.62,-40,13.55)):
            k=se(t0-.35,t0+.55,t); hop=abs(np.sin(np.pi*3*min(1,max(0,(t-t0+.35)/.9))))*.07*(1-k**6); ex.update(Z.gltf(nm,(x-2.4*(1-k),y+.5*(1-k)),yaw+14*np.sin(9*(t-t0))*(1-k),dz=hop))
    P=d['people']
    if 'near' in P or 'near2' in P: ex.update({k:v for k,v in Z.proxy(0,x=.02,i=0,big=.80).items() if k[-1]!='b'})
    if 'far' in P: ex.update(Z.proxy(d['F'],i=1,big=.82))
    tor=lambda y,i:{k:v for k,v in Z.proxy(y,x=.05,i=i,big=.80).items() if k[-1]=='a'}
    if set(P)&{'him','himb','himfar','hime'}: ex.update(tor(0,0))
    if 'herfar' in P: ex.update(tor(-8*S,1))
    if 'herb' in P: ex.update(tor(-.70-d['G'],1))
    if 'here' in P: ex.update(tor(-.70,1))
    env=d['env']; return Z.shot(d['cam'],[],d['arms'],fov=float(d['fov']),W=W,H=H,spp=spp,sun_to=d['sun'],env=env+'_4k.hdr',bg_env=(env+'_8k.hdr' if env[0]=='s' and W>700 else env+'_4k.hdr'),extra=ex,light=d['light'],centre=d['centre'],far=d['far'],haze=d.get('haze'))+(d,)
_cap=None
def cap(Z,B):                                                         # a graduation cap: a board, a skull cap, a button and a tassel
    global _cap
    if _cap is None:
        q,F=Z.sphere_box(20); V=q*np.array([.15,.15,.006]); V[:,2]+=.11; a=Z.ply('cb',V,F,q[:,:2]); p=q/np.linalg.norm(q,axis=1,keepdims=True); W=p*np.array([.095,.095,.10]); W[:,2]=np.maximum(W[:,2],0); b=Z.ply('cs',W+np.array([0,0,.01]),F,q[:,:2]); X=p*np.array([.010,.010,.006]); X[:,2]+=.119; c=Z.ply('cn',X,F,q[:,:2]); s=q*np.array([.07,.004,.003]); s[:,0]-=.075; s[:,2]+=.119; d=Z.ply('ct',s,F,q[:,:2]); e=q*np.array([.008,.008,.045]); e[:,0]-=.150; e[:,2]+=.072; f=Z.ply('cu',e,F,q[:,:2]); _cap=(a,b,c,d,f)
    K={'type':'twosided','bsdf':{'type':'principled','base_color':{'type':'rgb','value':[.018,.020,.030]},'roughness':.6,'sheen':.8}}; G={'type':'twosided','bsdf':{'type':'principled','base_color':{'type':'rgb','value':[.80,.50,.10]},'roughness':.5}}
    return {k:{'type':'ply','filename':p,'to_world':B@Z.T().translate([0,0,.03]).scale([1.15,1.15,1.35]),'bsdf':G if k>1 else K} for k,p in enumerate(_cap)}
# ---------------------------------------------------------------- people
PP=os.environ.get('XR_PP','/home/claude/w79/pp'); _pc={}
def plate(tag,who,tt):                                                # nearest frame of the take (24 fps); final uses the 60 fps version of the same folders
    fps=60 if os.path.exists(f'{PP}/{tag}60') else 24; D=f'{PP}/{tag}'+('60' if fps==60 else ''); n=len(os.listdir(D+'/h')); i=int(np.clip(round(tt*fps),0,n-1)); a=f'{D}/f/{i:04d}.jpg'; b=f'{D}/{who}/{i:04d}.png'
    if len(_pc)>24: _pc.clear()
    for p in(a,b):
        if p not in _pc:
            _pc[p]=cv2.imread(p,-1 if p.endswith('png') else 1)
            if p==a and tag=='b' and who=='h':                        # two white threads of her jeans lie over his leg in the take
                x=_pc[p][670:745,850:940]; h=cv2.cvtColor(x,cv2.COLOR_BGR2HSV); k=cv2.dilate(np.uint8((h[...,1]<95)&(h[...,2]>105)),np.ones((5,5),np.uint8)); _pc[p][670:745,850:940]=cv2.inpaint(x,k,4,cv2.INPAINT_TELEA)
    return _pc[a],_pc[b]
pulse=lambda t:-1+16*((t-18.0)/.85 if t<18.95 else (t-18.95)/.85)
def put_people(Z,c,m,dd,d,t):
    P=d['people']; cam=d['cam']; fov=float(d['fov']); H,W=c.shape[:2]; F=[1.35,1.12,.80]
    def one(tag,who,tt,at,ppm,anchor,**k): 
        nonlocal c; f,a=plate(tag,who,tt)
        if d['name']=='empty' and who=='h': a=a.copy(); a[930:]=0      # his feet are behind the arm of the sofa
        z=Z.project(cam,fov,W,H,at)[3]
        if z<.7: return                                                # still behind the lens
        fr=cv2.GaussianBlur(np.float32((dd<z-.30)&(m>.5)) if m is not None else dd[0 if at[1]==0 else 1].astype(np.float32)/255,(0,0),1.0); c=Z.person(c,f,a,at,ppm,anchor,cam,fov,fog=F if d['env'][0]=='s' else None,cut=1-fr,**k)
    u=t-CUTS[NAMES.index(d['name'])]
    for p in P:
        if p=='far': one('b','h',u%3.9,(-.06,d['F'],.50),640,(770,790),ex=1.9)
        if p=='near':
            tag,o={'away':('a',2.35),'crane':('a3',.2),'family':('a3',1.2),'drift':('a2',.3),'women':('a3',.2),'again':('a2',.6),'coming':('a2',.35)}[d['name']]; one(tag,'w',o+u,(-.03,0,.50),1120,(1255,915),ex=1.75)
        if p=='near2': one('a2','w',u+.2,(-.03,0,.50),1120,(1265,930),ex=1.75)
        if p=='him': one('c','h',.15+u,(-.06,0,.50),760,(960,960),ex=1.9)
        if p=='himfar': one('b','h',(t-25.2)%3.9,(-.06,0,.50),640,(770,790),ex=1.9)
        if p=='herfar': one('b','w',(t-25.2)%3.9,(-.06,-8*S,.50),660,(1180,840),ex=1.9)
        if p=='himb': one('b','h',.4+u,(-.06,0,.50),640,(770,790),ex=1.9)
        if p=='herb': one('b','w',.4+u,(-.06,-.70-d['G'],.50),690,(1180,840),ex=1.9)
        if p=='hime': one('e','h',.9+u,(-.06,0,.50),760,(980,960),ex=1.5)
        if p=='here': one('e','w',.9+u,(-.06,-.70,.50),800,(1400,980),ex=1.5)
    return c
LOGK=np.log2(16*64+1)
enc=lambda c:np.uint16(np.clip(np.log2(np.clip(c,0,64)*16+1)/LOGK,0,1)*65535); dec=lambda q:(np.exp2(q.astype(np.float32)/65535*LOGK)-1)/16
def writer(p,pix,out,crf): import subprocess; return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt',pix,'-s',f'{WW}x{WW*16//9}','-r','60','-i','-','-c:v','libx265','-preset','fast','-x265-params','log-level=error','-crf',str(crf),'-pix_fmt',out,p],stdin=subprocess.PIPE)
if __name__=='__main__':
    opt=lambda k,q:type(q)(sys.argv[sys.argv.index(k)+1]) if k in sys.argv else q
    if sys.argv[1]=='still':                                          # quick look: world + people
        import sofa as Z; W=opt('--w',270); os.makedirs(sys.argv[3],exist_ok=True)
        for t in map(float,sys.argv[2].split(',')):
            q=world(t,W,W*16//9,opt('--spp',6))
            if q is None: continue
            c,m,dd,d=q
            try: c=put_people(Z,c,m,dd,d,t)
            except Exception as e: print(t,repr(e)[:200])
            cv2.imwrite(f'{sys.argv[3]}/{t:06.2f}.png',Z.tone(c)); print(t,d['name'],flush=True)
    elif sys.argv[1]=='world':                                        # cloud: log picture + masks (what is in front of the near friend, of the far friend)
        import sofa as Z; t0,t1,OD=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; WW=opt('--w',1080); H=WW*16//9; pi,pn=map(int,opt('--part','0/1').split('/')); os.makedirs(OD,exist_ok=True); L=[i for i in range(round(t0*60),round(t1*60)) if not CUTS[1]-1e-6<=i/60<CUTS[2]-1e-6]; L=L[len(L)*pi//pn:len(L)*(pi+1)//pn]
        if L:
            a=writer(f'{OD}/c_{L[0]:05d}.mkv','rgb48le','yuv444p10le',5); b=writer(f'{OD}/m_{L[0]:05d}.mkv','rgb24','yuv444p',8); last=None; json.dump(L,open(f'{OD}/f_{L[0]:05d}.json','w'))
            for i in L:
                c,m,dd,d=world(i/60,WW,H,opt('--spp',9)); k=np.zeros((H,WW,3),np.uint8); P=d['people']; cam=d['cam']; fov=float(d['fov']); N=[(-.03,0,.5)]; 
                if 'far' in P: N.append((-.06,d['F'],.5))
                elif 'herb' in P: N.append((-.06,-.70-d['G'],.5))
                elif 'here' in P: N.append((-.06,-.70,.5))
                for j,at in enumerate(N): z=Z.project(cam,fov,WW,H,at)[3]; k[...,j]=np.uint8(255*((dd<z-.30)&(m>.5)))
                if d['name']=='call':                                 # the line of the X-ray runs along the sofa: how far each point is, and the springs
                    o,D=Z.rays(cam,fov,WW,H); k[...,2]=np.uint8(np.clip((o[1]+D[...,1]*np.where(dd<500,dd,0)+1)/20*(m>.5)*255,0,255)); x,_=Z.inside(d['F'],cam,fov,WW,H,8,wave=pulse(i/60)); k[...,1]=np.maximum(0,np.uint8(x*255)) if 0 else k[...,1]; cv2.imwrite(f'{OD}/x_{i:05d}.jpg',np.uint8(x*255),[1,92])
                else: k[...,2]=np.uint8(m*255)
                a.stdin.write(enc(c).tobytes()); b.stdin.write(k.tobytes()); print(i,flush=True)
            for p in(a,b): p.stdin.close(); p.wait()
