"""the two studies, one globe per case. globeshots.py still|run <id..>"""
import sys,os,cv2,time;sys.path.insert(0,'/tmp/w69')
from globes import *
FPS=15;ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((np.asarray(x,float)-a)/(b-a),0,1));mx=lambda a,b,u:np.array(a,float)*(1-u)+np.array(b,float)*u
def lay(n,ra,seed):
    rng=np.random.default_rng(seed);sp=.112;P=np.array([((i+.5*(j%2))*sp,j*sp*.866) for i in range(-40,40) for j in range(-40,40)]);r=np.hypot(P[:,0],P[:,1]/ra);o=np.argsort(r)[:n];return P[o]+rng.uniform(-.012,.012,(n,2)),np.linspace(0,1,n)
rng=np.random.default_rng(11)
P1,R1=lay(124,1.7,3);P2,R2=lay(279,1.9,4);t1=rng.uniform(0,1,124);t2=rng.uniform(0,1,279)
# the 8 that stay (6 %): spread out, none hidden
def spread(P,k,lim):
    c=[int(np.argmin(np.hypot(*(P-np.array([.1,.12])).T)))]
    ok=np.where((np.abs(P[:,0])<lim[0])&(np.abs(P[:,1])<lim[1]))[0]
    while len(c)<k:c.append(int(ok[np.argmax(np.min([np.hypot(*(P[ok]-P[q]).T) for q in c],0))]))
    return np.array(c)
K1=np.zeros(124,bool);K1[spread(P1,8,(.40,.66))]=True
K2=np.zeros(279,bool);K2[rng.choice(279,134,False)]=True;assert K1.sum()==8 and K2.sum()==134
T=dict(gB=(46.6,54.6),gA=(23.1,34.4),gW=(37.6,43.2),g09=(23.42,28.0),g11=(30.48,34.0),g16=(46.6,50.05),g17=(50.0,54.6))
_o=[((i+.5*(j%2))*.112,j*.112*.866) for i in range(-34,35) for j in range(-52,14)];_o=np.array([q for q in _o if np.hypot(q[0],q[1]/1.7)>np.hypot(P1[:,0],P1[:,1]/1.7).max()+.05 and np.hypot(q[0]/3.2,(q[1]+1.7)/2.9)<1]);_o+=rng.uniform(-.012,.012,_o.shape);PW_=np.r_[P1,_o];tw=np.r_[t1,rng.uniform(0,1,len(_o))]
S0=int(np.argmin(np.hypot(*(P1-np.array([.13,.22])).T)))
def state(k,t):
    a,b=T[k];u=(t-a)/(b-a);e=u*u*(3-2*u)
    if k=='gA': # one take: out of one lamp, over the 124, up, and down to 8
        d=(P1[:,1]*-1+.86)/1.72;on=ss(0,.30,t-(23.95+1.35*d+.12*t1));on[S0]=1.;cl=ss(0,.42,t-(27.10+.35*d));d2=1-R1;off=ss(0,.42,t-(30.72+1.15*d2+.10*t1));cl[S0]=max(cl[S0],1-ss(24.2,25.2,t));B=on*(.22+.78*cl)*np.where(K1,1.,1-off);q=np.array([P1[S0,0],.064,P1[S0,1]])
        w=float(ss(23.1,25.6,t));v=float(ss(28.0,31.4,t));c1=mx(q+np.array([.01,.025,.13]),mx((.34,.44,1.42),(.20,.50,1.22),min(max((t-23.4)/4.6,0),1)),w);c2=mx((0,1.72,1.05),(0,2.02,.62),float(ss(30.0,34.4,t)));L=mx(q,(0,.03,.08),w);k_=.47+.15*v
        ey=mx(c1,c2,v);return P1,t1,B*k_/.47,ey,mx(L,(0,0,.04),v),mx(44,46,v),mx(.004,.004,v),float(np.linalg.norm(ey-L))*(1-v)+1.55*v,.9+.1*v
    if k=='gW': # everybody is lit; the survey draws its circle at one end, where the lamps were already failing
        v=float(ss(38.25,40.9,t));fl=.5+.5*np.sin(t*(7+9*tw[:124])+tw[:124]*40)*np.sin(t*(3+4*t1)+t1*9);B=np.r_[np.where(K1,.62-.34*fl*float(ss(41.0,41.8,t)),0.),np.full(len(_o),.62)];ey=mx((0,2.02,.62),(0,2.10,2.70),v)+np.array([0,.05*(t-40),.04*(t-40)]);l=mx((0,0,.04),(0,0,-.50),v);return PW_,tw,B,ey,l,mx(46,50,v),.004,float(np.linalg.norm(ey-l)),1.0
        v=float(ss(38.7,42.2,t));B=np.r_[np.where(K1,1.,0),np.full(len(_o),.62)*ss(0,1.0,t-(39.2+np.clip((.8-_o[:,1])/4.,0,1)*2.3+.35*tw[124:]))];ey=mx(mx((.10,.55,1.25),(.06,.62,1.30),u),(0,2.05,2.55),v);l=mx((0,.02,.15),(0,0,-.75),v);return PW_,tw,B,ey,l,mx(42,50,v),.004,float(np.linalg.norm(ey-l)),1.0
    if k=='g09':
        d=(P1[:,1]*-1+.86)/1.72;on=ss(0,.30,t-(23.46+1.45*d+.12*t1));cl=ss(0,.42,t-(27.10+.35*d));B=on*(.22+.78*cl);return P1,t1,B,mx((.34,.44,1.42),(.20,.50,1.22),u),mx((0,.03,.10),(0,.03,.02),u),44,.007,1.0,.9
    if k=='g11':
        d=1-R1;off=ss(0,.42,t-(30.72+1.15*d+.10*t1));B=np.where(K1,1.,1-off);return P1,t1,B,mx((0,1.72,1.05),(0,1.98,.62),u),(0,0,.04),46,.004,1.55,1.0
    d=(P2[:,1]*-1+1.35)/2.7
    if k=='g16':on=ss(0,.30,t-(46.62+1.95*d+.12*t2));return P2,t2,on,mx((.30,.30,1.62),(.10,.62,1.72),e),mx((-.02,.04,.70),(0,.02,.35),e),46,.006,1.15,1.6
    w=(P2[:,0]+.75)/1.5;off=ss(0,.45,t-(50.95+1.05*w+.10*t2));B=np.where(K2,1.,1-off);v=ss(50.0,52.2,t);return P2,t2,B,mx((.10,.62,1.72),(0,2.75,.95),v)+np.array([0,.14*u,0]),mx((0,.02,.35),(0,0,.06),v),46,.004,1.2+1.6*v,1.6+.5*float(ss(53.3,54.4,t))
_g={}
def fr(k,t):
    P,tn,B,e,l,f,ap,foc,amb=state(k,t);n=len(P)
    if n not in _g:_g[n]=GL(1080,1920,9 if n<400 else 6,n)
    a=_g[n](e,l,f,ap,foc,1.05,amb,int(t*1000)%9973,np.c_[P,B*{'gA':.47,'gW':.60,'g09':.47,'g11':.62,'g16':.42,'g17':.50}[k],tn])[...,::-1]
    s=cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA);hi=cv2.subtract(s,np.full_like(s,165));g=cv2.addWeighted(cv2.GaussianBlur(hi,(0,0),4),.5,cv2.GaussianBlur(hi,(0,0),18),.6,0);return cv2.add(a,cv2.resize(g,(1080,1920)))
if __name__=='__main__':
    if sys.argv[1]=='at':
        o=[]
        for q in sys.argv[2:]:k,t=q.split(':');t0=time.time();o.append(cv2.resize(fr(k,float(t)),(360,640),interpolation=cv2.INTER_AREA));print(q,round(time.time()-t0,1),flush=True)
        cv2.imwrite('/tmp/w69/G.jpg',np.hstack(o))
    elif sys.argv[1]=='still':
        o=[cv2.resize(fr(k,t),(432,768),interpolation=cv2.INTER_AREA) for k,t in(('g09',24.4),('g09',27.8),('g11',33.6),('g16',48.2),('g17',50.9),('g17',54.4))];cv2.imwrite('/tmp/w69/G.jpg',np.vstack([np.hstack(o[:3]),np.hstack(o[3:])]))
    else:
        for k in sys.argv[2:]:
            a,b=T[k];os.makedirs(f'/tmp/w69/fr/{k}',exist_ok=True)
            for i in range(int(round((b-a)*FPS))+1):cv2.imwrite(f'/tmp/w69/fr/{k}/{i:04d}.jpg',fr(k,a+i/FPS),[1,96])
            print(k,flush=True)
