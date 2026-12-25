"""Shots made with organ.c (heart, chromosomes, brains of light, nerve fibres): python3 organ.py <work> <shot>|all [--stills t,t] [--w 720] [--spp 4] -> <work>/<shot>.mp4 (30 fps)"""
import sys,os,subprocess,numpy as np
from cells import key,ss,io,mix,arg,W0,FPS
def volume():   # labyrinth grown in 3D (iterated band-pass): walnut folds on any surface, no seams
    from scipy.ndimage import gaussian_filter as Gf
    if os.path.exists(f'{W0}/fold.bin'): return
    r=np.random.default_rng(5); x=r.standard_normal((96,)*3).astype(np.float32); s=12.5/5.2
    for _ in range(60): x=Gf(x,s,mode='wrap')-Gf(x,s*1.6,mode='wrap'); x=np.tanh(x/(x.std()+1e-9)*1.5)
    Gf(x,.8,mode='wrap').astype(np.float32).tofile(f'{W0}/fold.bin')
volume()
f=lambda a:' '.join(f'{x:.4f}' for x in a)
def fr(mode,t,cam,aim,fov,lens,foc,beat=0,a=0,b=0,c=0,cells=(),prims=()): return '\n'.join([f([mode,t,*cam,*aim,fov,lens,foc,beat,a,b,c,len(cells),len(prims)])]+[f(x) for x in cells]+[f(x) for x in prims])+'\n'
def beat(t,bpm=100,limp=0.):   # quick squeeze, slower release, with weight
    u=(t*bpm/60)%1; k=ss(0,.16,u)*(1-ss(.20,.62,u)); return (k+.28*np.exp(-((u-.70)/.07)**2)*.5)*(1-limp*(int(t*bpm/60)%2)*.55)
if __name__=='__main__': pass
rng=np.random.default_rng(4); N0=np.array([.30,.10,-.95]); N0/=np.linalg.norm(N0); E1=np.cross((0,1,0),N0); E1/=np.linalg.norm(E1); E2=np.cross(N0,E1)
FIB=E1*.80+E2*-.60   # fibre direction near the patch
def on(a,b): p=N0*1.7+E1*a+E2*b; return p
CE=[]   # mint cells: start low along a vessel, end round the border of the wound
for i in range(16):
    an=i/16*6.283+rng.uniform(-.15,.15); CE.append((an,.60+rng.uniform(-.05,.07),rng.uniform(0,.9),rng.uniform(.060,.084)))
def cells_at(u,line=0,few=0.,gain=1.,t=0):
    o=[]
    for i,(an,R,dl,r) in enumerate(CE):
        k=ss(dl*.55,dl*.55+.48,u); e=np.array([R*np.cos(an),R*np.sin(an)*.92]); s=np.array([.55+.30*np.sin(i*2.1)-.10*(i%4),-1.75-.17*i+.04*np.cos(i*5)]); m=np.array([.42*np.sign(e[0]+.01)+.2,-1.0]); p=(1-k)**2*s+2*k*(1-k)*m+k*k*e; p=p+.02*np.array([np.sin(t*2+i),np.cos(t*1.7+i)]); st=1.
        if few and i in(1,2,4,13): st=1+1.9*few; o.append([*on(*p),r*(1+.15*few),gain,0,st,*FIB,line*few])
        else: o.append([*on(*p),r,gain*(.55+.45*k),0,1+.12*np.sin(t*3+i),*FIB,0])
    return o
def s21(t):   # the heart as a landscape; cells come up and gather round the wound ("wound" = 2.6)
    k=io(0,3.1,t); cam=mix((-1.1,.9,-6.4),(.9,.45,-4.7),k); aim=mix((-.1,.1,0),(.42,.10,-1.),k); return fr(0,t,cam,aim,.74,.05,np.linalg.norm(np.array(cam)-N0*1.6),beat(t+.2),0,.12,0,cells_at(io(.9,3.15,t),t=t))
def s22(t):   # a few stretch, take the stripes, twitch late, then with the beat
    k=io(0,2.8,t); few=ss(.5,1.7,t); cam=mix((.15,.75,-4.1),(1.15,.55,-3.7),k); aim=mix((.56,.42,-1.3),(.72,.42,-1.3),k); return fr(0,t+3.1,cam,aim,.66,.045,np.linalg.norm(np.array(cam)-N0*1.62),beat(t+3.3),0,.12+.25*few,0,cells_at(1,1.,few,1.05,t))
def s24(t):   # same view as s21's end; on "opposite" (2.7) the light cools and the beat limps
    k=io(0,3.7,t); x=ss(2.2,3.3,t); cam=mix((.9,.45,-4.7),(.35,.6,-5.6),k); aim=mix((.42,.10,-1.),(.2,.1,-.6),k); return fr(0,t,cam,aim,.74,.05,np.linalg.norm(np.array(cam)-N0*1.6),beat(t+.2,100-34*x)*(1-.42*x),0,.10,-.55*x,cells_at(1,gain=1-.62*x,t=t))
# ---- chromosomes: pairs of knobbly arms; the Y is short, with two tiny upper arms
def chrom(c,h,L,r,bend,sp,mat,seed,cen=.38):
    c=np.array(c,float); h=np.array(h,float); h/=np.linalg.norm(h); s=np.cross(h,(.3,.2,1.)); s/=np.linalg.norm(s); n=np.cross(h,s); o=[]
    for sg in(1,-1):
        pts=[]
        for q in np.linspace(0,1,7):
            y=(q-cen)*L; off=sp*(abs(q-cen)*1.9)**.8; pts.append(c+h*y+s*(sg*off+bend*(q-.5)**2*L)+n*(.10*L*np.sin(q*5+seed)))
        for a,b in zip(pts[:-1],pts[1:]): o.append([*a,*b,r,mat,seed])
    return o
R2=np.random.default_rng(21); CH=[]
while len(CH)<62:
    p=R2.uniform((-4.2,-6.,-.5),(4.2,6.,9.)); 
    if np.hypot(p[0]*1.1,p[1]*.8)<1.25 and p[2]<2.6: continue
    if any(np.linalg.norm(p-q[0])<1.2 for q in CH): continue
    CH.append((p,R2.standard_normal(3),R2.uniform(.9,2.1),R2.uniform(-.5,.5),R2.uniform(1,99)))
def s10b(t):   # threads packed like wet wool; on "Y" (.. s) one short thread comes forward and it alone turns mint
    on_=ss(2.30,2.80,t); pr=[]
    for i,(p,h,L,b,s) in enumerate(CH): q=p+.09*np.array([np.sin(t*.8+s),np.cos(t*.7+s*2),np.sin(t*.6+s*3)])+(p-np.array([0,0,1.2]))*.12*ss(.9,2.4,t); pr+=chrom(q,h+.10*np.array([np.sin(t*.5+s),0,np.cos(t*.5+s)]),L,.17,b,.24,0,s)
    y=mix((.55,-1.0,2.9),(.0,.10,.10),io(.6,2.75,t)); pr+=chrom(y,(.10+.18*np.sin(t*.9),1,.12*np.cos(t*.8)),1.12,.145,.16,.20+.03*np.sin(t*1.3),1,5.,cen=.22)
    k=io(0,3.4,t); cam=mix((.5,-.3,-6.4),(-.25,.15,-4.4),k); foc=np.linalg.norm(cam-y); return fr(1,t,cam,mix((.2,-.3,1.5),(0,.08,0),io(.2,2.2,t)),.80,.10,float(foc),0,.12+.88*on_,prims=pr)
# ---- brains of light
def s27(t):   # hills at night seen from below, then we understand
    k=.84*io(0,3.6,t)+.16*np.clip(t/3.6,0,1); an=mix(-.95,-.42,k); d=mix(2.75,4.9,k); return fr(2,t,(np.sin(an)*d,mix(-.55,.55,k),-np.cos(an)*d),(mix(.35,0,k),mix(.62,-.05,k),0),.70,.02+.05*(1-k),float(d-1.1),0,0)
SH_=0
def s28t(t): a=t; return fr(2,0,(np.sin(a)*8.,1.5,-np.cos(a)*8.),(0,-.12,0),.62,0,8,0,t>9)
def turn(i,n=216): a=i/n*6.283185; return fr(2,0,(np.sin(a)*6.2,1.3,-np.cos(a)*6.2),(0,-.12,0),.50,0,6.2,0,0)
def nerve(t):   # between nerve fibres, like roots at night
    r=np.random.default_rng(9); pr=[]
    for i in range(64):
        p=r.uniform((-6,-6,1.),(6,6,13)); h=r.standard_normal(3)*(.5,1,.4); h/=np.linalg.norm(h); L=r.uniform(5,9); w=r.uniform(.03,.11)*(1.5 if i<8 else 1); Q=lambda t:[p+h*L*(s-.5)+.45*np.array([np.sin(s*7+i+t*.3),np.cos(s*6+i*2),np.sin(s*5+i*3)]) for s in np.linspace(0,1,20)]; q=Q(t)
        if min(np.hypot(*(x[:2]-(0,.35))) if x[2]<9.5 else 9 for u in(0.,1.2,2.4) for x in Q(u))<2.15: continue   # same verdict in every frame: no fibre appears halfway
        for a,b in zip(q[:-1],q[1:]): pr.append([*a,*b,w,0,i])
        s=q[9]
        for j in range(4): e=r.standard_normal(3); e/=np.linalg.norm(e); m=s+e*1.0+.2*r.standard_normal(3); pr+= [[*s,*m,w*.7,0,i],[*m,*(m+e*.8+.5*r.standard_normal(3)),w*.42,0,i]]
        pr.append([*(s-.05),*(s+.05),w*2.3,0,i])
    return fr(3,t,(.25*np.sin(t*.5),.35,-1.+.2*t),(0,.35,8),.80,.10,8.6,0,0,0,0,[[0,.35,8.,2.0,.40,0,1,0,1,0,0]],pr)
SH=dict(s21=(s21,3.25),s22=(s22,2.95),s24=(s24,3.8),s10b=(s10b,3.75),s27=(s27,3.55),s31=(nerve,2.3),tt=(s28t,1))
def tube(t,cam,aim,fov,lens,foc,sl,gw): return f([t,*cam,*aim,fov,lens,foc,sl,*gw])+'\n'
def s09(t):   # slide along the glass while the last one settles; ends on exactly eight ("eight" = 3.0)
    k=io(-.45,3.9,t)*.82+.18*np.clip(t/3.9,0,1.2); cam=mix((-4.6,1.9,-4.4),(-.45,4.5,-15.9),k); aim=mix((-2.0,1.75,.4),(-.02,2.15,.6),k); return tube(t,cam,aim,mix(.74,.82,k),.05,np.linalg.norm(cam-np.array([-1.5+1.5*k,1.8,.3])),.42*np.exp(-t*1.1)*np.sin(t*7.5),[0]*8)
def s12(t):   # one after another, exactly six (0.55 .. 1.9); two stay dark
    k=.70*io(0,3.4,t)+.30*np.clip(t/3.4,0,1.1); o=[.62,1.5,None,.84,1.72,1.06,None,1.28]; g=[0 if a is None else ss(a,a+.42,t)*(1+.10*np.sin(t*2.6+i)) for i,a in enumerate(o)]; cam=mix((-.45,4.5,-15.6),(-.75,4.4,-14.9),k); return tube(t+4,cam,(-.02,2.15,.6),.82,.05,float(np.linalg.norm(cam-np.array([0,1.8,.7]))),0,g)
SH.update(s09=(s09,4.75),s12=(s12,3.55))
def run(n,ts=None):
    alpha=n=='turn'; w=int(arg('--w','720')) if not alpha else 480; h=w*16//9 if not alpha else 480; spp=arg('--spp','4')
    if alpha: T=list(range(216)); F=turn
    else: F,d=SH[n]; T=ts or list(np.arange(int(round(d*FPS)))/FPS)
    p=subprocess.Popen([f'{W0}/tubes' if n in('s09','s12') else f'{W0}/organ',str(w),str(h),'6' if alpha else spp]+(['a'] if alpha else []),stdin=subprocess.PIPE,stdout=subprocess.PIPE,env={**os.environ,'FOLD':f'{W0}/fold.bin'})
    out=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba' if alpha else 'rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-']+([f'{W0}/b_%03d.png'] if alpha else ['-vf',f'scale=360:-1,tile={len(T)}x1','-frames:v','1',f'{W0}/{n}.jpg'] if ts else ['-vf','scale=1080:1920:flags=lanczos:out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','12','-g','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/{n}.tmp.mp4'])
    q=subprocess.Popen(out,stdin=p.stdout)
    for t in T: p.stdin.write(F(t if alpha else float(t)).encode()); p.stdin.flush()
    p.stdin.close(); q.wait()
    if not ts and not alpha: os.replace(f'{W0}/{n}.tmp.mp4',f'{W0}/{n}.mp4')
    print(n,len(T),p.wait(),flush=True)
if __name__=='__main__':
    ts=[float(x) for x in arg('--stills','').split(',')] if '--stills' in sys.argv else None
    for n in (list(SH)+['turn'] if sys.argv[2]=='all' else sys.argv[2].split(',')):
        if ts or not os.path.exists(f'{W0}/{n}.mp4'): run(n,ts)
