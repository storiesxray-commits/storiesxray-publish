"""s16 and s18 of xr068: our brain of light (engine/flesh organ.c, mode 2). The front only goes quieter (dim blue, never off); the depth stays gold. /tmp/w68b: python3 brain.py [--stills]"""
import sys,subprocess,os,numpy as np,cv2
os.chdir('/tmp/w68b'); ST='--stills' in sys.argv; sys.argv=['organ.py','/tmp/w68b']; sys.path.insert(0,'/home/claude/repo/engine/flesh')
from organ import fr
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); w,h=608,1080; W,H=1080,1920
def cam16(t): k=t/4.2; a=-1.80+.40*k; d=11.6-1.0*ss(0,1,k); return a,d,.9,(0,.02,0),.50
def cam18(t): k=t/4.; a=-1.30-.30*k; d=8.4-.8*ss(0,1,k); return a,d,-1.9,(0,-.02,0),.52
def raw(n,T):
    F={'s16':cam16,'s18':cam18}[n]; L=''
    for t in T: a,d,y,aim,fov=F(t); L+=fr(2,t*.0,(np.sin(a)*d,y,-np.cos(a)*d),aim,fov,0,d,0,0)
    p=subprocess.run(['./organ',str(w),str(h),'3'],input=L.encode(),stdout=subprocess.PIPE,env={**os.environ,'FOLD':'/tmp/w68b/fold.bin'}).stdout; return np.frombuffer(p,np.uint8).reshape(-1,h,w,3)
def post(n,f,t):
    a,d,y,aim,fov={'s16':cam16,'s18':cam18}[n](t); g=(f.astype('f4')/255)**1.12; l=g.mean(2,keepdims=True); g=l+(g-l)*.86; yy,xx=np.mgrid[0:h,0:w].astype('f4'); s=h/2/np.tan(fov/2)/d   # px per unit
    X=(xx-w/2)/s; Y=(h/2-yy)/s; b=X-(.42*np.sin(-a)+.10*np.cos(a)*0)-.20*Y          # distance to the border of the front, slanted like the real groove
    fm=ss(-.10,.10,b); hot=ss(.45,1.,g.max(2))
    if n=='s16':   # vivid 1.49, front 2.34, quieter 3.57
        up=.55+.55*ss(.9,1.6,t)+.05*np.sin(t*5); q=.80*ss(3.35,4.05,t); g=g*up; e=np.exp(-(b/.030)**2)*(g.max(2)>.05)*ss(2.25,2.45,t)*(1-.35*ss(3.4,4.,t)); 
    else: up=.92; q=.86; g=g*up; e=0*fm
    m=(fm*q)[...,None]; cold=l*np.array([.20,.33,.62],'f4')*.80; g=g*(1-m)+cold*m
    if n=='s18':   # feelings .61, memories 1.72, on 3.51
        g=cv2.GaussianBlur(g,(0,0),.1+1.6*0)*(1); 
        for (x0,y0,r),t0 in(((.16,-.42,.50),.55),((-.42,-.30,.55),1.66)):
            k=ss(t0-.1,t0+.45,t)*(.78+.22*np.sin((t-3.5)*7)*(t>3.5)+.30*np.exp(-((t-3.62)/.2)**2)); G=np.exp(-(((X-x0)/r)**2+((Y-y0)/(r*.72))**2)); g=g*(1+.9*(G*k)[...,None])+(G*k*.42)[...,None]*np.array([1.,.60,.20],'f4')
    g=g+(e*.9)[...,None]*np.array([.42,1.,.88],'f4') if n=='s16' else g
    g=cv2.resize(g.astype('f4'),(W,H),interpolation=cv2.INTER_LANCZOS4); s4=cv2.resize(np.clip(g-.5,0,None),(270,480),interpolation=cv2.INTER_AREA); g=g+cv2.resize(cv2.GaussianBlur(s4,(0,0),9),(W,H))*.45; g=g/(1+.18*np.clip(g,0,None)); g=g+np.array([.012,.014,.026],'f4'); return (np.clip(g,0,1)*255+.5).astype(np.uint8)
if ST:
    o=[]
    for n,T in(('s16',(.3,2.6,4.1)),('s18',(.8,2.4))): r=raw(n,T); o+=[cv2.resize(post(n,f,t),(405,720)) for f,t in zip(r,T)]
    cv2.imwrite('b.jpg',np.hstack(o)[...,::-1])
else:
    for n,d in(('s16',4.15),('s18',4.0)):
        if os.path.exists(f'/tmp/w68/tk/{n}/done'): continue
        os.makedirs(f'/tmp/w68/tk/{n}',exist_ok=True); N=int(round((d+.1)*30))
        for i in range(0,N,6):
            T=[j/30 for j in range(i,min(N,i+6))]
            for j,(f,t) in enumerate(zip(raw(n,T),T)): cv2.imwrite(f'/tmp/w68/tk/{n}/{i+j:04d}.jpg',post(n,f,t)[...,::-1],[1,96])
        open(f'/tmp/w68/tk/{n}/done','w').write('1'); print(n,flush=True)
