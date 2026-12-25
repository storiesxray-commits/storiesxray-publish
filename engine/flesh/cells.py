"""Shots made with blood.c: python3 cells.py <work> <shot>|all [--stills t,t] [--w 720] [--spp 6]  -> <work>/<shot>.mp4 (30 fps). t = seconds inside the shot."""
import sys,os,subprocess,numpy as np
from scipy.spatial import cKDTree
W0=sys.argv[1]; arg=lambda k,d:(sys.argv[sys.argv.index(k)+1] if k in sys.argv else d); FPS=30
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); io=lambda a,b,x:(lambda q:q*q*q*(q*(q*6-15)+10))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,k:np.array(a,float)*(1-k)+np.array(b,float)*k
rng=np.random.default_rng(11)
CLOSE=None   # (field of view factor, how much the aim goes to the first glowing cell): a close-up of the same instant
PASS=None; KEEP=None   # set by run(): the cells that are never in the way during the whole shot
def key(t,K):   # smooth path through (t,value) keys (Catmull-Rom on time, no stops at the keys)
    T=np.array([k[0] for k in K],float); Y=np.array([np.atleast_1d(k[1]) for k in K],float)
    if t<=T[0]: return Y[0]
    if t>=T[-1]: return Y[-1]
    i=np.searchsorted(T,t)-1; h=T[i+1]-T[i]; u=(t-T[i])/h; m=lambda j:(Y[min(j+1,len(T)-1)]-Y[max(j-1,0)])/(T[min(j+1,len(T)-1)]-T[max(j-1,0)]) if 0<j<len(T)-1 else np.zeros(Y.shape[1])
    return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*Y[i+1]+(u**3-u*u)*h*m(i+1)
def pack(N,box,per,sep,inside,it=45):
    P=rng.random((N,3))*(np.array(box[1])-box[0])+box[0]; P=P[inside(P)]
    for _ in range(it):
        pr=cKDTree(P).query_pairs(sep,output_type='ndarray')
        if len(pr)==0: break
        d=P[pr[:,0]]-P[pr[:,1]]; l=np.linalg.norm(d,axis=1)+1e-6; m=(d/l[:,None])*((sep-l)*.25)[:,None]; np.add.at(P,pr[:,0],m); np.add.at(P,pr[:,1],-m); P=per(P)
    n=len(P); A=rng.standard_normal((n,3)); A/=np.linalg.norm(A,axis=1)[:,None]; Q=np.cross(A,rng.standard_normal((n,3))); Q/=np.linalg.norm(Q,axis=1)[:,None]; return P,A,Q,rng.uniform(-.9,.9,n)
LZ=84.
def cyl(P): q=np.hypot(P[:,0],P[:,1]); P[:,:2]*=np.minimum(1,8.0/np.maximum(q,1e-3))[:,None]; return P
_V=None
def vessel(t,speed,zc,dens=1.):
    """red cells of the whole vessel drifting along +z, wrapped around the camera"""
    global _V
    if _V is None: _V=pack(2100,((-8.2,-8.2,0),(8.2,8.2,LZ)),cyl,1.80,lambda P:np.hypot(P[:,0],P[:,1])<8.1)
    P,A,Q,w=_V; n=int(len(P)*dens); P=P[:n].copy(); r=np.hypot(P[:,0],P[:,1])/9; v=speed*(1.12-.40*r*r); P[:,2]=(P[:,2]+v*t-(zc-10))%LZ+(zc-10); c,s=np.cos(w[:n]*t),np.sin(w[:n]*t); X=A[:n]*c[:,None]+Q[:n]*s[:,None]; V=np.zeros_like(P); V[:,2]=v/FPS*.5; return P,X,np.ones(n),V
def lift(red,fl): P=red[0]; low=P[:,1]<fl+.5; P[low,1]=fl+4.2+np.abs(P[low,0])*.3; return red
def push(P,c,R,ax=None):   # the crowd flows round a body instead of crossing it
    d=P-np.array(c); r=np.linalg.norm(d,axis=1)+1e-6; return np.array(c)+d*((r**3+R**3)**(1/3)/r)[:,None]
def frame(t,cam,aim,fov,lens,foc,fog,warm,red,glow=(),guard=(),mode=0,gap=0,gy=0,gz=0,near=1.6,clear=(),amb=6.5):
    if CLOSE: fov*=CLOSE[0]; aim=np.array(aim)*(1-CLOSE[1])+np.array(glow[0][:3])*CLOSE[1]
    P,X,R,V=red; c=np.array(cam,float); w_=(np.array(aim)-c)/np.linalg.norm(np.array(aim)-c); k=(np.linalg.norm(P-c,axis=1)>near)&(((P-c)@w_>near*.6)|((P-c)@w_<-1.5))
    for g,wd in clear:   # keep the line of sight to what matters open
        d=np.array(g)-c; L=np.linalg.norm(d); d/=L; q=P-c; z=q@d; off=np.linalg.norm(q-z[:,None]*d,axis=1); k&=~((z>0)&(z<L-.6)&(off<wd*z/L+.75))
    if PASS is not None: PASS.append(k); return ''
    if KEEP is not None: k=KEEP
    P,X,R,V=P[k],X[k],R[k],V[k]; f=lambda a:' '.join(f'{x:.4f}' for x in a)
    o=[f([t,*cam,*aim,fov,lens,foc,fog,warm,len(P),len(glow),mode,gap,gy,gz,len(guard),amb])]+[f([*a,*b,r,*v]) for a,b,r,v in zip(P,X,R,V)]+[f(g) for g in glow]
    for u in guard: o.append(f([u['mat'],len(u['l']),u.get('ruf',1),*u.get('np',u['l'][0][:3]),u.get('nr',.8)])); o+= [f(x) for x in u['l']]
    return '\n'.join(o)+'\n'
def G(p,r,gain=1.,y=0,spin=0,vel=(0,0,0),col=0,st=1,ax=(0,0,1)): return [*p,r,gain,y,spin,*vel,col,st,*ax]
def guard(c,h,R,t,reach=None,k=0,flat=.0,seed=0):
    """body + a leading ruffle; h = crawling direction, reach = (target, 0..1)"""
    c=np.array(c,float); h=np.array(h,float)/np.linalg.norm(h); s=np.cross(h,(0,1,0)); w=lambda a,b:np.sin(t*a+b+seed)
    L=[[*(c),R],[*(c-h*R*(.75+.10*w(1.7,0))+s*.12*w(1.3,1)),R*.66],[*(c+h*R*(.72+.12*w(2.1,2))+s*R*.38*w(1.1,.4)*.6),R*.60],[*(c+h*R*.35+s*R*(.62+.08*w(1.9,3))),R*.52],[*(c+h*R*.30-s*R*(.62+.08*w(1.6,5))),R*.52]]
    if reach is not None:
        for q,r in reach: L.append([*q,r])
    return dict(mat=0,l=([L[0],L[1]]+L[3:] if len(L)>8 else L)[:8],ruf=1.,np=c-h*R*.18,nr=R*.62)
# ---------------------------------------------------------------- shots
def s03(t):   # a few of his cells: one of them comes into focus and a red cell nudges it
    v=2.6; z=.9*t; cam=(.9-.25*t*.3,.5+.05*np.sin(t),z-3.2); a=np.array([key(t,[(0,(-1.0,-.5,11.5)),(1.9,(-.55,-.1,7.6)),(3.0,(-.15,.05,6.9)),(3.9,(.05,.12,6.9))])])[0]; g0=np.array([*a[:2],a[2]+z-2.0]); g1=np.array([3.1,2.7,14.+z*1.6]); g2=np.array([-3.4,3.0,19.+z*1.7])
    red=vessel(t,v,z,.80); P=red[0]
    for g,r in((g0,2.0),(g1,2.0),(g2,2.0)): P=push(P,g,r)
    nud=np.array([g0[0]+3.2-1.15*ss(1.6,3.0,t)+.35*ss(3.0,3.8,t),g0[1]-1.0-.25*ss(3.0,3.8,t),g0[2]-.7]); red=(np.vstack([P,nud]),np.vstack([red[1],(np.cos(t*1.1),.55,np.sin(t*1.1))]),np.append(red[2],1.),np.vstack([red[3],(0,0,.02)]))
    st=1+.10*np.exp(-((t-3.05)/.28)**2)*np.cos((t-3.05)*7); foc=float(key(t,[(0,12.),(1.7,9.),(2.7,np.linalg.norm(g0-cam)),(3.9,np.linalg.norm(g0-cam))])[0]); fo=np.linalg.norm(g0-cam)
    aim=mix((0,.3,z+9),g0,.75*ss(.4,2.8,t)); return frame(t,cam,aim,.86-.16*io(.8,3.6,t),.13,mix(11,fo,ss(1.7,2.7,t)),.030,.35,red,[G(g0,1.35,1.0,0,.5*t,col=0,st=st,ax=(1,-.3,0)),G(g1,1.25,.9,0,t),G(g2,1.25,.9,0,t+2)],clear=[(g0,1.5)],near=4.6)
def s03b(u):   # "Actual cells.": hard cut close to it
    global CLOSE; CLOSE=(.74,1.); o=s03(2.54+u); CLOSE=None; return o
def s06b(u):   # "A few": inside the gap with it, long and thin
    global CLOSE; CLOSE=(.52,.9); o=s06(2.11+u); CLOSE=None; return o
def s08(t):   # one catches on the wall while everything else goes by
    red=vessel(t,9.,0,.72); cat=ss(.15,.75,t); y=mix(-5.6,-7.45,cat); z=9.+5.0*(t-.0)*(1-cat)+3.6*cat*.55+.9*(1-np.exp(-max(t-.5,0)*3)); g=np.array([.5,float(y),float(z)]); flat=1-.36*ss(.45,.95,t)+.05*np.exp(-((t-.8)/.12)**2)
    G2=[G((-2.6+i*2.1,-1.2+1.4*np.sin(i*2.),-6+i*7.+12.*t),1.2,.85,0,t+i,vel=(0,0,.2)) for i in range(4)]; P=push(red[0],g,2.4)
    for q in G2: P=push(P,q[:3],1.8)
    cam=(-.6+.15*t,-4.6,3.2+.9*t); return frame(t,cam,mix((0,-5.6,12),g,.85),.80,.10,np.linalg.norm(g-cam),.030,.35,(P,*red[1:]),[G(g,1.35,1.05,0,.3*t+1,st=flat,ax=(0,1,0))]+G2,clear=[(g,2.2)])
def wallred(t,sp=2.4):
    global _W
    try: _W
    except NameError: _W=[pack(900,((x0,-14,-3.),(x1,14,26)),lambda P,x0=x0,x1=x1:np.stack([np.clip(P[:,0],x0,x1),P[:,1],P[:,2]],1),1.72,lambda P:P[:,0]>-99) for x0,x1 in((-9.,-2.35),(2.35,9.))]
    o=[]
    for (P,A,Q,w),sg in zip(_W,(1,-1)):
        P=P.copy(); P[:,1]=(P[:,1]+sg*sp*t+14)%28-14; P[:,0]+=.30*np.sin(P[:,1]*.42+.8)*np.exp(-(np.abs(P[:,0])-2.3)); c,s=np.cos(w*t),np.sin(w*t); V=np.zeros_like(P); V[:,1]=sg*sp/FPS*.5; o.append((P,A*c[:,None]+Q*s[:,None],np.full(len(P),.92),V))
    return tuple(np.concatenate([a,b]) for a,b in zip(*o))
def s05(t):   # two currents, one thin living wall (starts on "keeps two bloodstreams apart")
    k=io(0,2.6,t); cam=mix((-3.6,1.2,-8.5),(.25,.15,-13.6),k); aim=mix((-1.2,.3,2.),(0,0,1.),k); return frame(t,cam,aim,.80,.16,np.linalg.norm(np.array(cam)-(0,0,0)),.026,.55,wallred(t),mode=1,near=2.2)
def squeeze(u):   # position along x and stretch of a cell going through the gap, u 0..1
    x=key(u,[(0,(-3.4,)),(.22,(-1.75,)),(.52,(-.35,)),(.74,(1.15,)),(.88,(2.35,)),(1.,(2.9,))])[0]; return x,1+.95*np.exp(-((x-.10)/1.05)**2)
def cross(t,col,sg,t0,t1):
    red=wallred(t); u=np.clip((t-t0)/(t1-t0),0,1); x,st=squeeze(u); after=max(t-t1,0); y=.2-2.4*(after**2*.9/(1+after*.6)) if sg>0 else .2+2.4*(after**2*.9/(1+after*.6)); g=np.array([sg*x,y+(1-ss(0,.25,u))*(-1.6 if sg>0 else 1.6),.15-.25*np.exp(-(x/1.2)**2)])
    gap=.12+.80*ss(t0-.35,t0+.35*(t1-t0),t)*(1-.55*ss(t1-.05,t1+.9,t)); P=push(red[0],g,1.35); return red,P,g,st,gap
def s06(t):   # the gap breathes open (0.95), one squeezes long, springs round on "across" (3.4)
    red,P,g,st,gap=cross(t,0,1,.95,3.35); more=[np.array([-3.3-1.2*i+.5*ss(1.,4.,t)+(.0),-2.1-1.9*i+.8*np.sin(t*.8+i)*.3+.5*t*.5,.6+.5*i]) for i in range(2)]
    for q in more: P=push(P,q,1.35)
    k=io(0,3.6,t); cam=mix((-.7,.45,-14.6),(.75,.15,-10.6),k); aim=mix((-.5,.0,0),(.75,.0,0),k); spring=1+.10*np.exp(-max(t-3.25,0)*3.2)*np.sin(max(t-3.25,0)*13); return frame(t,cam,aim,.80,.10,np.linalg.norm(cam-g),.026,.55,(P,*red[1:]),[G(g,1.02,1.0,0,.4*t,st=st*spring,ax=(1,.05,0))]+[G(q,1.0,.75,0,t+i) for i,q in enumerate(more)],mode=1,gap=gap,gy=.2,gz=.10,near=1.9,clear=[(g,1.3),((0,.2,0),1.2)])
def s33(t):   # the other way: an amber one, past a mint one
    red,P,g,st,gap=cross(t+.75,1,-1,.55,2.3); m=np.array([-3.3+.2*t,-4.6+1.1*t,.5]); P=push(P,m,1.35); cam=mix((1.1,.3,-12.4),(-.7,.25,-11.),io(-.2,2.2,t)); return frame(t+.75,cam,(-.35,.1,0),.80,.10,np.linalg.norm(cam-g),.026,.55,(P,*red[1:]),[G(g,1.02,1.05,0,.4*t,col=1,st=st,ax=(1,-.05,0)),G(m,1.0,.8,0,t)],mode=1,gap=gap,gy=.2,gz=.10,near=1.9,clear=[(g,1.3),((0,.2,0),1.2)])
def s16(t,close=None):   # a guard cell crawls the wall, swallows a germ (2.66 = "attacks"), turns to the mint one
    fl=-6.1; red=lift(vessel(t,3.2,0,.62),fl); gm=np.array([1.55-.10*ss(2.2,3.0,t),fl+.35,9.2]); x=key(t,[(0,(-3.6,)),(1.3,(-1.9,)),(2.3,(-.75,)),(3.0,(.55,)),(3.6,(.95,)),(4.3,(1.35,))])[0]; c=np.array([x,fl+.25+.10*np.sin(t*2.1),9.2]); h=np.array([1,0,.0]) if t<9 else 0
    a=ss(1.75,2.75,t); th=2.75*a; R=1.38; rad=1.12; arms=[]
    for sg in(1,-1):
        an=np.pi-sg*th*.98; e=gm+rad*np.array([np.cos(an),np.sin(an),0])*(1-.35*ss(2.8,3.5,t)); arms.append(((c+h*R*.6)*(1-a)+e*a,.60))
    gr=ss(2.9,4.2,t); germ=dict(mat=1,l=[[*(gm+q*(1-.35*gr)),r*(1-.62*gr)] for q,r in((np.array([-.32,0,0]),.44),(np.array([0,.10,0]),.47),(np.array([.36,.02,.05]),.42))],ruf=1.,nr=.1)
    mint=np.array([5.2-.9*ss(2.5,4.3,t),fl+.35,10.6]); P=red[0]
    for q,r in((c,2.7),(gm,1.9),(mint,2.0)): P=push(P,q,r)
    cam=mix((-1.2,fl+3.6,-4.6),(1.5,fl+3.0,-3.4),io(0,4.2,t)); aim=mix((-.7,fl+.9,9.2),(2.3,fl+.8,9.4),io(.6,4.1,t)); g=guard(c,h,R,t,arms)
    if close: cam,aim=close(t,c,gm)
    return frame(t,cam,aim,.80 if not close else .62,.07,np.linalg.norm(cam-(c+gm)/2),.030,.35,(P,*red[1:]),[G(mint,1.3,1.0*(.35+.65*ss(2.2,3.6,t)),0,.3*t,st=.9,ax=(0,1,0))],[g,germ],clear=[(c,2.6),(gm,2.0),(mint,1.6)],near=6. if not close else 3.2)
def s16b(u):   # "attacks", seen from inside the fight: the arms shut on the germ
    return s16(1.80+.80*u,lambda t,c,gm:((gm[0]+1.9-.55*io(0,2.2,u),gm[1]+1.5+.25*io(0,2.2,u),gm[2]-8.6+.8*io(0,2.2,u)),(gm[0]-.35+.10*u,gm[1]+.15,gm[2])))
def s17(t):   # it feels him, relaxes on "tolerate" (1.73), rests beside
    fl=-6.1; red=lift(vessel(t+5,3.0,0,.62),fl); m=np.array([1.75,fl+.42+.05*np.sin(t*1.7),9.3]); x=key(t,[(0,(-2.6,)),(.9,(-1.35,)),(1.6,(-1.05,)),(2.4,(-1.12,)),(3.3,(-1.05,))])[0]; c=np.array([x,fl+.45+.06*np.sin(t*2),9.2]); h=np.array([1,0,0.]); R=1.62; a=ss(.25,1.15,t)*(1-.85*ss(1.7,2.7,t)); arms=[]
    for sg,ph in((1,0.),(-1,1.2)):
        
        for f,rr in((.5,.62),(1.,.44)):
            an=np.pi-sg*(.95+.28*np.sin(t*2.6+ph))*a*1.45*f; arms.append(((c+h*R*.7)*(1-a)+(m+(1.78+.05*f)*np.array([np.cos(an),np.sin(an),-.10]))*a,rr))
    P=red[0]
    for q,r in((c,3.0),(m,2.1)): P=push(P,q,r)
    cam=mix((-1.2,fl+3.2,-2.6),(.9,fl+2.4,-1.2),io(0,3.2,t)); aim=mix((.25,fl+.8,9.2),(.55,fl+.7,9.2),io(0,2.6,t)); g=guard(c,h,R,t,arms,seed=2); g['ruf']=1-.45*ss(1.6,2.5,t); return frame(t,cam,aim,.74,.06,np.linalg.norm(cam-m),.030,.35,(P,*red[1:]),[G(m,1.32,1.0+.18*ss(1.8,2.6,t),0,.3*t,st=1-.05*a,ax=(1,0,0))],[g],clear=[(c,2.8),(m,1.9)],near=5.)
def s10a(t):   # still blood: red cells part, a pale cell with its nucleus, we fall into it
    red=vessel(t+9,.5,0,.85); m=np.array([.1,.1,8.4]); P=push(red[0],m,2.2+1.2*ss(0,1.2,t)); k=io(0,1.9,t); z=mix(0,6.75,k); cam=(.5*(1-k)+.02,.35*(1-k)+.12,float(z)); return frame(t,cam,m,.80,.09*(1-.8*k),float(np.linalg.norm(m-np.array(cam))),.030,.35,(P,*red[1:]),[G(m,1.6,.9,0,.25*t)],clear=[(m,1.8)],near=1.5)
def membrane(t):   # one big glowing cell, empty inside: a real take lives in it (s18, s31)
    red=vessel(t+3,2.6,0,.75); m=np.array([0,.35,8.]); P=push(red[0],m,4.0); return frame(t,(.0,.35,0),m,.80,.10,8.,.030,.35,(P,*red[1:]),[G(m,2.0,.55,0,.2*t)],clear=[(m,2.3)])
SH=dict(s03=(s03,3.95),s03b=(s03b,1.4),s06b=(s06b,1.1),s05=(s05,2.95),s06=(s06,4.3),s08=(s08,1.6),s10a=(s10a,1.9),s16=(s16,4.3),s16b=(s16b,2.25),s17=(s17,3.25),s18=(membrane,2.95),s33=(s33,2.2))
def run(n,ts=None):
    f,d=SH[n]; w=int(arg('--w','720')); h=w*16//9; spp=arg('--spp','6'); T=ts or list(np.arange(int(round(d*FPS)))/FPS); p=subprocess.Popen([f'{W0}/blood',str(w),str(h),spp],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    global PASS,KEEP; PASS=[]; KEEP=None; [f(float(t)) for t in np.arange(0,d+.05,.1)]; KEEP=np.all(PASS,axis=0); PASS=None; print(n,'cells kept',KEEP.sum(),'of',len(KEEP),flush=True)
    out=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-']+(['-vf',f'scale=360:-1,tile={len(T)}x1','-frames:v','1',f'{W0}/{n}.jpg'] if ts else ['-vf','scale=1080:1920:flags=lanczos:out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','12','-g','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/{n}.tmp.mp4'])
    q=subprocess.Popen(out,stdin=p.stdout)
    for t in T: p.stdin.write(f(float(t)).encode()); p.stdin.flush()
    p.stdin.close(); q.wait()
    if not ts: os.replace(f'{W0}/{n}.tmp.mp4',f'{W0}/{n}.mp4')
    print(n,len(T),p.wait(),flush=True)
if __name__=='__main__':
    ts=[float(x) for x in arg('--stills','').split(',')] if '--stills' in sys.argv else None
    for n in (SH if sys.argv[2]=='all' else sys.argv[2].split(',')):
        if ts or not os.path.exists(f'{W0}/{n}.mp4'): run(n,ts)
