"""Fifty-nine brains of light, one per woman (s28: all come into view; s30: exactly 37 turn mint). Uses the 216 turntable frames b_001..216.png.
python3 lanterns.py <work> s28|s30 [--stills t,..]"""
import sys,os,subprocess,numpy as np,cv2
W0=sys.argv[1]; W,H=1080,1920; FPS=30; ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); io=lambda a,b,x:(lambda q:q*q*q*(q*(q*6-15)+10))(np.clip((x-a)/(b-a),0,1))
def load():
    A=[]
    for i in range(1,217):
        f=cv2.imread(f'{W0}/b_{i:03d}.png',-1).astype(np.float32)/255; a=f[...,3:]; A.append(np.concatenate([f[...,:3]*np.maximum(a,f[...,:3].max(2,keepdims=True)*.9),a],2))
    return A
BR=None
def mint(f):   # same brain, lit by his cells: light goes mint, shape stays
    l=f[...,:3].max(2); g=np.clip(l,0,1); return np.concatenate([np.stack([g**1.35*.86+g*.05,g**1.05*.98,g**2.0*.62],-1),f[...,3:]],2)
rng=np.random.default_rng(12); N=59
# final layout on screen: relaxed so nobody is hidden and nobody leaves the frame
K=1540; Z=rng.permutation(np.linspace(8.6,14.0,N)); Z[0]=9.2; SZ=K/Z      # px of a 480 sprite
G_=[(x,y) for r,y in enumerate(np.linspace(530,1640,10)) for x in np.linspace(120,960,6)+(0 if r%2 else 0)]; P=np.array(G_[:59],float)+rng.normal(0,16,(59,2)); c0=np.argmin(np.hypot(P[:,0]-540,P[:,1]-1080)); P[[0,c0]]=P[[c0,0]]
for it in range(4000):   # each one takes room according to its size; nobody hidden, nobody out of frame
    d=P[:,None]-P[None]; l=np.linalg.norm(d*np.array([1,1.10]),axis=2)+1e-6; r=(SZ[:,None]+SZ[None])*.5*.98; m=np.where((l<r)&(l>1e-3),(r-l)/l*.035,0); P+=(d*m[...,None]).sum(1); P[:,0]=np.clip(P[:,0],SZ*.40+20,W-SZ*.40-20); P[:,1]=np.clip(P[:,1],505,1700); P[0]+=(np.array([540,1080])-P[0])*.1
C0=P[0].copy()
OFF=(P-C0)*Z[:,None]                                   # to world units (screen centre 540,980)
order=np.argsort(-Z); PH=rng.uniform(0,6.28,N); SP=rng.uniform(.7,1.2,N)*rng.choice([-1,1],N); SP[0]=.9
LIT=np.zeros(N,bool); LIT[rng.permutation(np.arange(N))[:37]]=True; WHEN=np.full(N,9.); k=np.where(LIT)[0]; WHEN[rng.permutation(k)]=.95+np.linspace(0,1.0,37)**.9
def frame(T,cam,litT=None,foc=9.2,show=None):
    global BR
    if BR is None: BR=load()
    yy=np.linspace(0,1,H)[:,None]; f=np.zeros((H,W,3),np.float32); f+=np.float32([.050,.026,.020])*(1-yy)[...,None]*.7+np.float32([.022,.012,.016]); glow=np.zeros((H//8,W//8,3),np.float32)
    for i in order:
        z=Z[i]-cam
        if z<.9: continue
        x=C0[0]+OFF[i,0]/z+6*np.sin(T*.8+PH[i])*9.2/z; y=C0[1]+OFF[i,1]/z+8*np.sin(T*.62*abs(SP[i])+PH[i]*2)*9.2/z; s=K/z/480
        if not(-300<x<W+300 and -300<y<H+300) : continue
        q=(PH[i]/6.283*216+SP[i]*T*9.)%216; a=int(q); u=q-a; sp=BR[a]*(1-u)+BR[(a+1)%216]*u; L=0 if litT is None else float(ss(WHEN[i],WHEN[i]+.38,litT)) if LIT[i] else 0.
        if L>0: sp=sp*(1-L)+mint(sp)*L*(1+.18*np.exp(-((litT-WHEN[i]-.38)/.18)**2))
        w=int(480*s)+8; M=np.float32([[s,0,w/2-240*s+(x-int(x))],[0,s,w/2-240*s+(y-int(y))]]); im=cv2.warpAffine(sp,M,(w,w),flags=cv2.INTER_AREA if s<.7 else cv2.INTER_CUBIC); bl=abs(z/(foc-cam)-1)*w*.016
        if bl>.6: im=cv2.GaussianBlur(im,(0,0),float(bl))
        ap=1. if show is None else float(show[i]); dim=ap*(.62+.38*np.exp(-(max(z-(9.2-cam),0)/5.5)))*(1-.35*L*0) ; x0,y0=int(x)-w//2,int(y)-w//2; X0,Y0,X1,Y1=max(x0,0),max(y0,0),min(x0+w,W),min(y0+w,H)
        if X1<=X0 or Y1<=Y0: continue
        c=im[Y0-y0:Y1-y0,X0-x0:X1-x0]; f[Y0:Y1,X0:X1]=f[Y0:Y1,X0:X1]*(1-np.clip(c[...,3:],0,1)*ap)+c[...,:3]*dim; cv2.circle(glow,(int(x/8),int(y/8)),max(1,int(w*.30/8)),tuple(float(v)*dim*(.5+.5*min(1,9.2/z)) for v in((np.array([.10,.34,.85])*(1-L)+np.array([.62,.85,.22])*L))),-1)
    g=cv2.resize(cv2.GaussianBlur(glow,(0,0),7)*.32+cv2.GaussianBlur(glow,(0,0),20)*.30,(W,H)); f=f+g*(1-.55*np.clip(f,0,1)); f=f/(1+.16*np.maximum(f-1,0)); f+= (np.random.default_rng(int(T*30)).random((H,W,1),np.float32)-.5)*.012; return (np.clip(f,0,1)*255).astype(np.uint8)
def s28(t):
    cam=7.35*(1-io(-.35,2.45,t)); show=np.array([1.]+[float(ss(.25+.030*j,.75+.030*j,t)) for j in np.random.default_rng(3).permutation(N-1)]); return frame(t,cam,show=show)
def s30(t): return frame(t+5.3,.22*io(0,3.3,t),t)
SH=dict(s28=(s28,3.3),s30=(s30,3.35))
if __name__=='__main__':
    n=sys.argv[2]; F,d=SH[n]
    if '--stills' in sys.argv: cv2.imwrite(f'{W0}/{n}.jpg',np.hstack([cv2.resize(F(float(t)),(360,640),interpolation=cv2.INTER_AREA) for t in sys.argv[sys.argv.index('--stills')+1].split(',')])); print(LIT.sum()); sys.exit()
    q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','12','-g','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/{n}.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
    for i in range(int(round(d*FPS))): q.stdin.write(F(i/FPS).tobytes())
    q.stdin.close(); q.wait(); print(n,'ok',LIT.sum())
