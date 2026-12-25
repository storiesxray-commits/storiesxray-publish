from rooms import *
import props
import sys,time
ez=lambda u:u*u*(3-2*u)
eo=lambda u:1-(1-min(max(u,0),1))**2.2
mix=lambda a,b,u:tuple(np.array(a,float)*(1-u)+np.array(b,float)*u)
def K1(u):
    s=math.sin(u*2*math.pi)*(1-u)*1.0;v=.5*u+.5*ez(u);return ((0,1.62,-.35+1.05*v),(-s*1.05,.80,5.6),74)
def K2(u):return (mix((-1.05,1.0,.9),(-.55,.95,1.25),u),mix((.65,.62,6),(.5,.6,6),u),50)
def K3(u):return (mix((-.75,1.35,.35),(-.1,1.75,.0),ez(u)),mix((.35,.7,6),(0,.7,5.6),u),74)
def K4(u):return (mix((.85,1.55,8.0),(-.35,1.7,8.35),u),mix((-.35,.8,2.6),(.15,.75,2.6),u),74)
def TOP(u):return ((0,16.5,4.8),(0,0,4.8001),36,math.radians(-3+6*u),(0,0,1))
def DOLL(u):return (mix((-1.6,3.9,-2.6),(-6.6,9.6,-9.6),ez(u)),mix((0,.7,4.0),(0,.4,4.8),u),50)
import PIL.Image as I
FPS=30
def dim(t0,step=.38):
    """tanks go dark one after another; every point keeps the share of light of the tanks still on"""
    def at(t):
        k=[dr.opaque(mi.Float,float(1-ez(min(max((t-t0-step*i)/.45,0),1)))) for i in(4,2,0,3,1)]
        def g(p):
            n=mi.Float(0);d=mi.Float(1e-6)
            for (x,z,a),q in zip(UN,k):
                lx,lz=(.45,.98) if abs(x)>1 else (.98,.45);e=dr.square(dr.maximum(dr.abs(p.x-x)-lx,0))+dr.square(dr.maximum(dr.abs(p.z-z)-lz,0));w=1/(e*e+.02);n+=w*q;d+=w
            return n/d
        return g
    return at
def water(t):
    t=dr.opaque(mi.Float,float(t))
    def g(p):
        w=mi.Bool(False)
        for x,z,a in UN:
            lx,lz=(.41,.92) if abs(x)>1 else (.92,.41);w|=(dr.abs(p.x-x)<lx)&(dr.abs(p.z-z)<lz)&(p.y>.4)&(p.y<1.43)
        c=caustic(p.x*3.,p.z*3.,t);return dr.select(w,mi.Color3f(.16,.62,.95)*(.85+.9*c),1)
    return g
# name: scene, camera path, seconds, size, kwargs
R={'A_K1':('A',K1,4.6,(1080,1920),dict(rng=(0,115))),'B_K1':('B',K1,4.4,(1080,1920),{}),'A_K2':('A',K2,2.6,(1080,960),{}),'B_K2':('B',K2,2.6,(1080,960),{}),
'B_K3':('B',K3,3.4,(1080,1920),dict(rng=(0,84))),'A_K4':('A',K4,7.8,(1080,1920),dict(dim=dim(1.42,.30),rng=(41,99))),'B_K4':('B',K4,7.8,(1080,1920),dict(rng=(96,230))),
'A_TOP':('At',TOP,3.2,(1080,1920),dict(dim=water)),'B_TOP':('Bt',TOP,3.2,(1080,1920),{}),'B_DOLL':('Bt',DOLL,3.4,(1080,1920),{})}
def walkpath(s0,s1,turn=1.15):
    """along the walk line of the tours: position rounded at the corners, gaze a little ahead, slower inside the turns"""
    P=np.array(props.PTS,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s=np.linspace(0,L[-1],4000);q=np.stack([np.interp(s,L,P[:,k]) for k in(0,1)],1)
    def sm(q,w):
        k=int(w/(s[1]-s[0]));g=np.exp(-.5*(np.arange(-3*k,3*k+1)/k)**2);g/=g.sum();pad=np.concatenate([q[:1]+(q[:1]-q[3*k:0:-1]),q,q[-1:]+(q[-1:]-q[-2:-3*k-2:-1])]);return np.stack([np.convolve(pad[:,i],g,'valid') for i in(0,1)],1)
    p=sm(q,.50);d=np.gradient(sm(q,.8),axis=0);a=np.unwrap(np.arctan2(d[:,0],d[:,1]));rate=np.abs(np.gradient(a,s));tc=1+turn*rate;T_=np.cumsum(tc);T_-=T_[0]
    def f(u):
        ta,tb=np.interp([s0,s1],s,T_);S_=np.interp(ta+(tb-ta)*u,T_,s);x,z=np.interp(S_,s,p[:,0]),np.interp(S_,s,p[:,1]);y=np.interp(S_+.35,s,a);return ((x,1.6,z),(x+math.sin(y),1.6-.05,z+math.cos(y)),76)
    return f
def C2H(u):e=.35*u+.65*ez(u);return (mix((1.0,17,-5.5),(5.0,8.5,2.6),e),mix((3,0,4.6),(5.7,0,7.6),e),52)
def C2E(u):v=min(u/.36,1);z=6.3+1.95*(1-(1-v)**2.4)+.07*u;return ((6,1.6,z),(6+.06*math.sin(u*2.2),1.42,14),76)
def F1(u):e=.5*u+.5*ez(u);return (mix((.62,1.42,-2.15),(.10,1.6,-1.45),e),mix((.05,1.6,0),(0,1.62,0),e),48)
def H1(u):return (mix((-.26,1.43,-1.02),(.20,1.40,-.93),u),mix((-.05,1.34,0),(.05,1.34,0),u),52)
def G1(u):return (mix((6.13,.19,11.50),(6.05,.14,11.56),u),mix((6,.075,12.0),(6,.065,12.0),u),44)
def W1(u):return (mix((.03,1.50,-3.25),(-.02,1.47,-2.98),u),mix((0,1.18,0),(0,1.17,0),u),45)
R.update({'W1':('lev',W1,5.2,(1080,1920),{}),'C1':('gal',walkpath(8.45,15.8,2.6),4.2,(1080,1920),{}),'C2H':('hed',C2H,3.6,(1080,1920),{}),'C2E':('hed',C2E,5.2,(1080,1920),dict(rng=(0,149))),'F1':('fra',F1,3.8,(1080,1920),{}),'H1':('she',H1,3.7,(1080,1920),dict(rng=(0,106))),'G1':('coi',G1,3.6,(1080,1920),dict(rng=(16,96)))})
EXP={'A':.8,'At':.8,'B':.66,'Bt':.66,'gal':.62,'hed':.62,'fra':.95,'she':.7,'coi':.66,'lev':.8}
_S={}
def scene(k):
    if k not in _S:_S.clear();_S[k]={'A':aquarium,'B':waiting,'At':lambda:aquarium(top=True),'Bt':lambda:waiting(top=True),'gal':props.gallery,'hed':props.hedge,'fra':props.frame_wall,'she':props.shelf,'coi':lambda:props.coin(2.2),'lev':props.levels}[k]()
    return _S[k]
OUT='fr'
def run(n,frames=None):
    if n=='G1':return   # rendered by g1.py
    sc,path,L,(w,h),o=R[n];N=round(L*FPS);d=f'{OUT}/{n}';os.makedirs(d,exist_ok=True)
    A0,N1=o.get('rng',(0,N));todo=[f for f in range(A0,N1) if not os.path.exists(f'{d}/{f:04d}.jpg')] if frames is None else frames
    if not todo:return
    S=scene(sc);F=Film(S,w,h);st=todo[0]
    for f in range(st,N1) if frames is None else frames:
        t=f/FPS
        if hasattr(S,'fish'):S.fish.at(t)
        if hasattr(S,'coin'):S.coin(t)
        g_=o['dim'](t) if 'dim' in o else None;rp=ripples(t) if hasattr(S,'fish') else None;ex=(lambda si,al,ok:rp(si,al,ok)*g_(si.p)) if n=='A_K4' else rp
        c=F(path(f/(N-1)),extra=ex,gain=o['dim'](t) if 'dim' in o else None)
        I.fromarray((tone(bloom(c),EXP[sc])*255).astype(np.uint8)).save(f'{d}/{f:04d}.jpg',quality=96,subsampling=0)
        print(n,f,N,round(time.time()-T0,1),flush=True)
T0=time.time()
if __name__=='__main__':
    for n in sys.argv[1:]:run(n)
