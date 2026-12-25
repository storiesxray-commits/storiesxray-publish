"""Marbles, cameras and frames of the light table (xr066). python paths.py <work> <shot,..|all> [--stills t,..] [--w 1080]
One marble = one person of the study: 73 were told 'keep going' (68 chose the roar), 74 were told 'stop, be still' (67 chose the sad face)."""
import sys,os,subprocess,numpy as np
from scipy.optimize import linear_sum_assignment as LSA
from scipy.interpolate import PchipInterpolator as PI
FPS=int(os.environ.get('LTFPS',30)); W0=sys.argv[1]; rng=np.random.default_rng(66)
sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1)); so=lambda a,b,t:(lambda u:1-(1-u)**3)(np.clip((t-a)/(b-a),0,1))
SPAN=dict(s15=(31.35,34.6),s18=(37.6,39.3),s19=(39.3,42.0),s20=(43.4,47.0),s21=(47.0,49.8),s22=(51.5,54.4),s23=(54.4,55.9),s24=(59.8,62.65),s25=(62.65,67.1),s26=(65.07,67.1))
P=2.2
def grid(n):                                                       # 5 rows x 15 columns in the gap between the photos
    g=np.array([((c-7)*P*1.02,(r-2)*P*1.02) for r in range(5) for c in range(15)],float); k=[0,14,74,60][:75-n]; g=np.delete(g,k,0); return g+rng.uniform(-.045,.045,g.shape)
def ring(sign,far,extra):                                          # one closed square of glass round a photo plus a second row on one side
    h=13.55; c=sign*18; n=12; e=np.linspace(-h,h,n+1)[:-1]; s=[(x,c-h) for x in e]+[(h,c+x) for x in e]+[(-x,c+h) for x in e]+[(-h,c-x) for x in e]
    z2=c-far*(h+P*1.0); x2=(np.arange(extra)-(extra-1)/2)*2.262*(1 if extra<=13 else 1)
    if extra>13: x2=np.concatenate([(np.arange(13)-6)*2.258,[]]); r2=[(x,z2) for x in x2]; m=extra-13; r2+=[((np.arange(m)-(m-1)/2)[i]*2.258+1.13*(m%2==0)*0,z2-far*P*.9) for i in range(m)]
    else: r2=[(x,z2) for x in x2]
    return np.array(s+r2,float)
def apart(Q,mv,it=30,r=2.02):                                      # marbles never overlap
    for _ in range(it):
        d=Q[:,None]-Q[None]; L=np.hypot(d[...,0],d[...,1])+np.eye(len(Q))*9; o=np.maximum(r-L,0); 
        if o.max()<1e-3: break
        Q=Q+(d/L[...,None]*(o*.5)[...,None]).sum(1)*mv
    return Q
def build():
    R={}
    def store(name,t,Q): R[name]=(t,Q)
    # group 1: s20 arrive, listen, launch; s21 choose
    g1=grid(73); T=np.arange(int(43.0*FPS),int(50.4*FPS)+1)/FPS; n=73; side=np.where(g1[:,0]+rng.uniform(-3,3,n)<0,-1,1); o=np.argsort(np.abs(g1[:,0])); st=np.zeros(n); st[o]=np.linspace(42.55,43.75,n); du=rng.uniform(1.05,1.35,n)
    # who goes where: 68 round the roar, 5 loose by the sad one
    slot=ring(1,1,68-48); loose=np.array([(-9.3,-4.55),(-5.0,-4.2),(1.0,-4.7),(6.1,-4.3),(10.4,-4.55)]); allS=np.vstack([slot,loose]); C=np.hypot(g1[:,None,0]-allS[None,:,0],g1[:,None,1]-allS[None,:,1]); C[:,68:]+=np.where(g1[:,1]>-1,40,0)[:,None]; i,j=LSA(C**1.4); goal=allS[j]; is5=j>=68; assert (~is5).sum()==68 and is5.sum()==5
    d=np.hypot(*(goal-g1).T); launch=45.17+rng.uniform(0,.10,n)+(g1[:,1].max()-g1[:,1])*.045; launch[is5]=46.2+np.arange(5)*.28; arr=np.zeros(n); q=np.argsort(np.where(is5,1e9,goal[:,1]*1.0+np.abs(goal[:,0])*.3)); arr[q]=np.linspace(47.15,49.22,n); arr[is5]=[47.9,48.2,48.45,48.75,49.0]
    Q=np.zeros((len(T),n,2)); mid=np.zeros((n,2)); ctr=np.array([0,18.])
    for k,t in enumerate(T):
        a=so(st,st+du,t)[:,None]; x0=np.stack([side*31,g1[:,1]],1); p=x0*(1-a)+g1*a; p[:,1]-=.42*sm(44.55,45.1,t)*(~is5)
        if t>45.17:
            u=np.clip((t-launch)/(arr-launch),0,1); s=np.where(u<1,(1-(1-u)**2.1)*.75+.25*u*u*(3-2*u),1)
            s0=p.copy(); 
            # path bends round the photo instead of crossing it
            vv=goal-ctr; out=np.where(np.abs(goal[:,0])>12.5,np.sign(goal[:,0])*17.5,goal[:,0]); way=np.stack([out,np.minimum(goal[:,1],4.4)],1); farS=(goal[:,1]>6)&~is5; way2=np.stack([np.sign(goal[:,0]+1e-3)*17.0,np.clip(goal[:,1],4,34)],1)
            for m in range(n):
                pts=[s0[m]]+([ (np.sign(goal[m,0]+1e-3)*16.6,3.6),(np.sign(goal[m,0]+1e-3)*16.9,min(goal[m,1],31.5)) ] if farS[m] else [])+([(np.sign(goal[m,0]+1e-3)*15.5,34.2)] if farS[m] and goal[m,1]>31 and abs(goal[m,0])<13 else [])+[goal[m]]
                pts=np.array(pts,float); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]); 
                if L[-1]<1e-6: p[m]=goal[m]; continue
                keep=np.concatenate([[True],np.diff(L)>1e-6]); p[m]=PI(L[keep],pts[keep])(s[m]*L[-1]) if keep.sum()>1 else goal[m]
        mv=np.ones((n,1))
        if t>45.17: mv=np.where(np.clip((t-launch)/(arr-launch),0,1)>=1,.05,1.)[:,None]
        Q[k]=apart(p,mv) if 43<t else p
    store('g1',T,Q)
    # group 2: rush, brake, listen; then 67 close round the bowed head
    n=74; g2=grid(74); T=np.arange(int(51.2*FPS),int(67.6*FPS)+1)/FPS; rows=np.round(g2[:,1]/(P*1.02)).astype(int); dr=np.where((rows+2)%2==0,1,-1); Q=np.zeros((len(T),n,2)); stop=53.95+np.array([-.22,.10,-.10,.14,-.02])[(rows+2)%5]; v0=17.
    slot=ring(-1,-1,67-48); loose=np.stack([np.linspace(-10.6,10.6,7),np.array([4.4,4.1,4.55,4.2,4.5,4.1,4.45])],1); allS=np.vstack([slot,loose]); C=np.hypot(g2[:,None,0]-allS[None,:,0],g2[:,None,1]-allS[None,:,1]); C[:,67:]+=np.where(g2[:,1]<1,40,0)[:,None]; i,j=LSA(C**1.4); goal=allS[j]; up=j>=67; assert (~up).sum()==67 and up.sum()==7
    launch=62.35+rng.uniform(0,.25,n)+(g2[:,1]-g2[:,1].min())*.05; launch[up]=63.2+np.arange(7)*.12; arr=np.zeros(n); q=np.argsort(np.where(up,1e9,-goal[:,1]+np.abs(goal[:,0])*.3)); arr[q]=np.linspace(64.3,66.3,n); arr[up]=np.linspace(65.0,65.9,7)
    b0=52.95
    for k,t in enumerate(T):
        if t<62: # constant speed, then linear braking that ends exactly on the seat
            tb=stop-b0; rem=np.where(t<b0,v0*(b0-t)+v0*tb/2,v0*np.clip(stop-t,0,None)**2/(2*tb)); p=np.stack([g2[:,0]-dr*rem,g2[:,1]],1); Q[k]=p; continue
        p=g2.copy(); u=np.clip((t-launch)/(arr-launch),0,1); s=u*u*(3-2*u)*.6+.4*(1-(1-u)**2)
        for m in range(n):
            far=(goal[m,1]<-6)&(not up[m]); sg=np.sign(goal[m,0]+1e-3); pts=[g2[m]]+([(sg*16.6,-3.6),(sg*16.9,max(goal[m,1],-31.5))] if far else [])+([(sg*15.5,-34.2)] if far and goal[m,1]<-31 and abs(goal[m,0])<13 else [])+[goal[m]]
            pts=np.array(pts,float); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]); keep=np.concatenate([[True],np.diff(L)>1e-6]); p[m]=PI(L[keep],pts[keep])(s[m]*L[-1]) if keep.sum()>1 else goal[m]
        mv=np.where(u>=1,.05,1.)[:,None]; Q[k]=apart(p,mv)
    store('g2',T,Q)
    # one big marble as a lens over the two photos
    T=np.arange(int(37.3*FPS),int(42.4*FPS)+1)/FPS; q=np.zeros((len(T),1,2)); A,B=np.array([15.,24.2]),np.array([-15.,20.2])
    for k,t in enumerate(T):
        if t<39.3: u=(t-37.6)/1.7; q[k,0]=A+(B-A)*u
        else: u=np.clip((t-39.3)/1.75,0,1); q[k,0]=np.array([14.,-8.5])+(np.array([-6.8,-14.2])-np.array([14.,-8.5]))*(1-(1-u)**2)
    store('m0',T,q); return R
def rolled(T,Q,r):                                                 # rolling without slipping: orientation integrated from the path
    n=Q.shape[1]; q=np.zeros((len(T),n,4)); a=rng.normal(size=(n,4)); q[0]=a/np.linalg.norm(a,axis=1)[:,None]
    for k in range(1,len(T)):
        d=Q[k]-Q[k-1]; L=np.hypot(d[:,0],d[:,1]); th=L/r; ax=np.stack([d[:,1],0*L,-d[:,0]],1)/(L[:,None]+1e-9); s,c=np.sin(th/2)[:,None],np.cos(th/2); v=ax*s; w2,v2=q[k-1][:,0],q[k-1][:,1:]
        q[k][:,0]=c*w2-(v*v2).sum(1); q[k][:,1:]=c[:,None]*v2+w2[:,None]*v+np.cross(v,v2)
    return q
class K:
    def __init__(s,*k): s.T=[a[0] for a in k]; s.c=PI(s.T,np.array([[*a[1],*a[2],a[3],a[4],a[5]] for a in k]))
    def __call__(s,t): return s.c(np.clip(t,s.T[0],s.T[-1]))
#        t   camera          target         vfov aperture focus
C=dict(s15=K((31.35,(-17,13,-41),(1,0,-14),50,.20,34),(32.4,(-10,34,-44),(0,0,-6),50,.12,56),(33.7,(-1,80,-37),(0,0,4),50,.0,84),(34.6,(0,84,-34),(0,0,5),50,.0,86)),
 s24=K((59.8,(-36,6.2,.4),(4,0,0),44,.25,20),(62.65,(-31,7.4,.2),(4,0,0),44,.25,16)),
 s18=K((37.6,(-7,21,-7),(-2.5,0,17),46,.22,28),(39.3,(-2.5,20,-3.5),(-1.5,0,18.5),46,.22,28)),
 s19=K((39.3,(-3,21,-43),(-1,0,-18.5),46,.22,28),(41.0,(-.5,20,-41.5),(-1.5,0,-18),46,.22,27.5),(42.0,(.5,19.4,-40.8),(-1.8,0,-17.8),46,.22,27)),
 s20=K((43.4,(0,38,-46),(0,0,3),52,.10,60),(47.0,(0,46,-44),(0,0,6.5),52,.10,64)),
 s21=K((47.0,(0,74,-24),(0,0,13),50,.0,80),(49.8,(0,68,-14),(0,0,15.5),50,.0,76)),
 s22=K((51.5,(-21,10.5,-15),(0,0,1),46,.28,24),(53.8,(-16.5,11,-15.5),(0,0,1.5),46,.28,23),(54.6,(-16,11,-15.5),(0,0,1.6),46,.28,23),(55.9,(-15.8,11.05,-15.5),(0,0,1.6),46,.28,23)),
 s23=K((54.4,(0,60,-44),(0,0,.5),50,.0,72),(55.9,(0,56,-41),(0,0,.5),50,.0,68)),   # which photo now? both in view, the 74 wait between them
 s25=K((62.65,(0,74,-56),(0,0,-17),50,.0,82),(67.1,(0,64,-50),(0,0,-19),50,.0,74)),
 s26=K((65.07,(9,27,-47.5),(2,0,-25.4),50,.0,33),(67.1,(6,26,-46.5),(0,0,-24.9),50,.0,32)))   # cut-in: they settle under the bowed head
def plates(s,t):
    if s=='s15': return .10+.90*sm(33.35,33.9,t),.16+.84*sm(33.75,34.25,t)
    if s=='s22': return .85,.85
    return 1.,1.
def frame(R,s,t,spp):
    c=C[s](t); d=(C[s](t+.5/FPS)-C[s](t-.5/FPS))[:3]*FPS; a,b=plates(s,t); key=-40+30*sm(31.3,34.8,t) if s=='s15' else -44.+2*np.sin(t*.5)
    g={'s18':'m0','s19':'m0','s20':'g1','s21':'g1','s22':'g2','s23':'g2','s24':'g2','s25':'g2','s26':'g2'}.get(s); M=np.zeros((0,12),np.float32)
    if g:
        T,Q,q,rad=R[g]; k=int(round((t-T[0])*FPS)); k=min(max(k,1),len(T)-2); v=(Q[k+1]-Q[k-1])*FPS/2; n=Q.shape[1]
        if g=='m0' and abs(t-39.3)<.05: v=v*0
        M=np.concatenate([Q[k][:,:1],np.full((n,1),rad),Q[k][:,1:],np.full((n,1),rad),v[:,:1],np.zeros((n,1)),v[:,1:],q[k],(np.arange(n)%8==3).astype(float)[:,None]],1).astype(np.float32)
        if s=='s24':                                                # the crowd starts to roll towards us, very slowly, before anyone has chosen
            u=max(t-60.2,0); dx=-.55*u*u; M[:,0]+=dx; M[:,4]=-1.1*u; a=-dx/2; M[:,7]=q[k][:,0]*np.cos(a)-q[k][:,3]*np.sin(a); M[:,8]=q[k][:,1]*np.cos(a)-q[k][:,2]*np.sin(a); M[:,9]=q[k][:,2]*np.cos(a)+q[k][:,1]*np.sin(a); M[:,10]=q[k][:,3]*np.cos(a)+q[k][:,0]*np.sin(a)
        vis=np.abs(M[:,0])<34; M=M[vis]
    return np.array([t,*c[:6],c[6],c[7],c[8],*d,a,b,key,spp,len(M)],np.float32).tobytes()+M.tobytes()
if __name__=='__main__':
    which=sys.argv[2]; st=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None; w=int(sys.argv[sys.argv.index('--w')+1]) if '--w' in sys.argv else 1080; h=w*16//9
    R={k:(T,Q,rolled(T,Q,1.75 if k=='m0' else 1.),1.75 if k=='m0' else 1.) for k,(T,Q) in build().items()}
    for g in('g1','g2'):
        T,Q=R[g][:2]; m=min((np.hypot(*(q[:,None]-q[None]).transpose(2,0,1))+np.eye(q.shape[0])*9).min() for q in [z[np.abs(z[:,0])<24] for z in Q[::3]] if len(q)>1); print(g,'closest pair',round(float(m),2))
    e=R['g1'][1][-1]; print('round the roar',int((e[:,1]>-1).sum()),'left',int((e[:,1]<=-1).sum())); e=R['g2'][1][-1]; print('round the sad face',int((e[:,1]<0).sum()),'up',int((e[:,1]>0).sum()))
    SPP=dict(s24=8,s15=5,s18=12,s19=12,s20=6,s21=5,s22=14,s23=5,s25=5,s26=9)
    for s in (SPAN if which=='all' else which.split(',')):
        a,b=SPAN[s]; TT=[t for t in st if a<=t<b] if st else np.arange(int(round(a*FPS)),int(round(b*FPS))+1)/FPS
        if len(TT)==0: continue
        p=subprocess.Popen([f'{W0}/table',str(w),str(h),f'{W0}/photos.rgb'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        out=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-']+([f'{W0}/lt_{s}_%02d.jpg'] if st else ['-c:v','libx264','-preset','veryfast','-crf','11','-g','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/{s}.mp4'])
        q=subprocess.Popen(out,stdin=p.stdout)
        for t in TT: p.stdin.write(frame(R,s,t,SPP[s]))
        p.stdin.close(); q.wait(); p.wait(); print(s,len(TT),p.returncode,flush=True)
