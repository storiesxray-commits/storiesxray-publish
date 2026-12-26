"""xr066 V3, two more shots of our own on her bed (engine/bed), so plain bank stays under 26 %.
A 4.25-9.72 'decorated the room while she slept. Then, breakfast in bed': the bed at night, the paper hearts land one by one, then the morning comes in through the window.
B 58.75-63.35 'Maybe that's what happy tears are saying. Not: I'm sad.': back on the bed, onto the sad photo with its 91 % wreath; the hearts lift and hang (they are still hanging over the hug at 63.35).
python xnight.py <work> <out dir> [--stills t,..] [--h 1280] [--spp 8] [--seg A|B]   (needs <work>/bed, <work>/bedph.rgb)"""
import sys,os,subprocess,numpy as np,cv2
H0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H0)
W0,OD=sys.argv[1:3]; import xbed as B
opt=B.opt; h=B.h; w=B.w; spp=B.spp; sm,sg=B.sm,B.sg; rng=np.random.default_rng(66)
NA=40; JA=rng.uniform(0,1,(NA,8)); LA=np.stack([-.85+1.7*JA[:,0],-1.15+1.75*JA[:,1]],1)
TA=4.35+np.sort(JA[:,2])**1.3*2.7                                     # each heart starts its fall here: one by one, then a few together
def heartsA(t):
    o=[]
    for j in range(NA):
        a=JA[j]; sc=.095+.03*a[3]; u=np.clip((t-TA[j])/1.35,0,1); gx,gy=LA[j]; z=0; tilt=.12+.2*a[4]; td=6.28*a[5]; yaw=(a[6]-.5)*1.6
        if u<=0: o.append([gx,gy,30,0,0,0,sc,.2]); continue
        f=(1-u)**1.15; z=2.6*f; gx+=.30*f*np.sin(7*u+6*a[7]); gy+=.28*f*np.cos(6*u+5*a[7]); tilt+=1.5*f*np.sin(9*u+a[4]*6); yaw+=2.4*f*np.sin(4*u+a[5]*5)
        o.append([gx,gy,float(B.hz(gx,gy))+.016+.10*sc*abs(np.sin(tilt))+z,yaw,tilt,td,sc,.16+.22*a[7]])
    return o
OFF=[0,0,40,0,0,0,B.PW,0]
KA=[(4.25,(.30,-2.10,3.30),(.05,-.15,0),.80,.05),(7.0,(.10,-2.05,2.80),(0,-.10,0),.80,.045),(9.72,(-.05,-1.75,2.35),(-.05,-.05,0),.80,.04)]
KB=[(58.75,(.62,-1.40,1.95),(.40,.30,0),.78,.04),(61.6,(.55,-.95,1.45),(.48,.32,.05),.76,.035),(63.35,(.50,-.85,1.62),(.48,.36,.35),.76,.035)]
from scipy.interpolate import PchipInterpolator as PI
def cam(K,t): T=np.array([k[0] for k in K]); V=np.array([[*k[1],*k[2],k[3],k[4]] for k in K]); return PI(T,V)(np.clip(t,T[0],T[-1]))
HB=B.hearts(55.3); PB=[B.photo(0,55.3),B.photo(1,55.3)]
def heartsB(t):                                                   # 'Not: I'm sad': the wreath lets go and hangs in the air
    o=[]
    for j,q in enumerate(HB):
        q=list(q); a=B.J[j]; r=sg(61.55+.55*a[3],62.9+.35*a[3],t)
        q[2]+=r*(.35+1.25*a[7]); q[4]+=r*1.2*(a[4]-.2); q[3]+=r*2.0*(a[6]-.5); q[5]+=r*1.4; q[0]+=r*.25*(a[1]-.5); q[1]+=r*.28*(a[2]-.5)
        if r>.98: q[2]+=.012*np.sin(t*1.3+j)
        o.append(q)
    return o
def light(t):
    if t<30:  m=sm(6.9,8.6,t); return [-.95+.55*m,.03+.83*m,.10+.36*m,0,0]          # moonlight, then the sun comes in
    return [.223+.01*(t-58.75),.86,.46,1,1]
def frame(t):
    dt=1/60; hd=np.zeros(32,np.float32); K=KA if t<30 else KB; a,b=cam(K,t),cam(K,t+dt)
    H1,H2=(heartsA(t),heartsA(t+dt)) if t<30 else (heartsB(t),heartsB(t+dt)); P=[OFF,OFF] if t<30 else PB
    foc=np.linalg.norm(a[3:6]-a[:3]); hd[:23]=[len(H1),*a[:6],*b[:6],a[6],foc,a[7],*light(t),0,.52+.0*(t<30)]
    return hd.tobytes()+np.float32(P+H1).tobytes()+np.float32(P+H2).tobytes()
def post(g,t):
    f=g.astype(np.float32)*B.VG_
    if t<30:
        n=1-sm(6.9,8.6,t); y=f.mean(2,keepdims=True); f=f*(1-n*.75)+y*np.float32([1.35,1.0,.70])*n*.75*1.0   # night: blue and dim, the colour comes back with the sun
        f*=1.0+.7*n
    b=cv2.GaussianBlur(np.maximum(f-205,0),(0,0),14*h/1280); return np.uint8(np.clip(f+b*.9,0,255))
if __name__=='__main__':
    os.makedirs(OD,exist_ok=True); B.CL.tofile(f'{W0}/cloth.f32'); st='--stills' in sys.argv; sgm=opt('--seg','A')
    T=[float(x) for x in opt('--stills','').split(',')] if st else [i/60 for i in ((range(255,584) if sgm=='A' else range(3525,3802))) if not os.path.exists(f'{OD}/{i:05d}.jpg')]
    p=subprocess.Popen([f'{W0}/bed',str(w),str(h),str(spp),f'{W0}/cloth.f32',f'{W0}/bedph.rgb'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    for t in T:
        p.stdin.write(frame(t)); p.stdin.flush(); g=post(np.frombuffer(p.stdout.read(3*w*h),np.uint8).reshape(h,w,3),t); cv2.imwrite(f'{OD}/s_{t:06.2f}.jpg' if st else f'{OD}/{round(t*60):05d}.jpg',g,[1,95])
    p.stdin.close()
