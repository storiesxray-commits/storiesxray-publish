"""the bare trees in front of him are the picture of a brain: light runs along the REAL branches of the take, breaks, and finds one way through. tree.py still <t,..> | run"""
import sys,cv2,math,numpy as np
sys.argv0=sys.argv[:];sys.path[:0]=['/tmp/w69','/home/claude/repo/engine/flesh']
W,H=1080,1920;A0=66.1;ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
c=cv2.VideoCapture('/tmp/w69/clips/r23_plain.mp4');N=int(c.get(7))
def man():
    c.set(1,60);f=c.read()[1];s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA);m=np.full((480,270),cv2.GC_PR_BGD,np.uint8);cv2.ellipse(m,(135,130),(62,82),0,0,360,cv2.GC_PR_FGD,-1);cv2.rectangle(m,(10,230),(260,480),cv2.GC_PR_FGD,-1);cv2.ellipse(m,(135,130),(36,55),0,0,360,cv2.GC_FGD,-1);cv2.rectangle(m,(50,290),(220,480),cv2.GC_FGD,-1);m[:40]=cv2.GC_BGD;m[:200,:45]=cv2.GC_BGD;m[:200,-45:]=cv2.GC_BGD
    cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK);k=((m==1)|(m==3)).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((5,5)));n,l,st,_=cv2.connectedComponentsWithStats(k);k=(l==1+np.argmax(st[1:,4])).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((25,25)));cv2.ellipse(k,(132,136),(74,76),0,0,360,1,-1);cv2.rectangle(k,(74,150),(196,260),1,-1);k=cv2.dilate(k,np.ones((5,5)));return cv2.resize(cv2.GaussianBlur(k*1.,(0,0),1.5).astype('f4'),(W,H))
MAN=man();yy,xx=np.mgrid[0:H,0:W].astype('f4')
r=np.random.default_rng(5);lf=lambda s,k:cv2.resize(cv2.GaussianBlur(r.normal(0,1,(k*16//9,k)).astype('f4'),(0,0),s),(W,H),interpolation=cv2.INTER_CUBIC);n1=lf(1.2,22);n1/=n1.std();n2=lf(1.0,34);n2/=n2.std()
ANG=np.arctan2(yy-560,xx-520);D=np.hypot(xx-520,(yy-560)*.8)
def fx(f,t):
    z=1+.13*float(ss(66.8,68.4,t))*(1-float(ss(69.6,71.2,t)));return cv2.warpAffine(fx0(f,t),np.float32([[z,0,540*(1-z)],[0,z,520*(1-z)]]),(W,H),flags=cv2.INTER_CUBIC) if z>1.0005 else fx0(f,t)
def fx0(f,t):
    k=ss(66.95,67.2,t)*(1-ss(71.2,72.4,t))
    if k<=0:return f
    g=cv2.cvtColor(f,6);g1=cv2.GaussianBlur(g,(0,0),1.0);b=cv2.max(cv2.morphologyEx(g1,cv2.MORPH_BLACKHAT,np.ones((13,13),np.uint8)),cv2.morphologyEx(g1,cv2.MORPH_BLACKHAT,np.ones((19,19),np.uint8)))
    b=np.clip((b.astype('f4')-17)/46,0,1)*(1-MAN)*np.clip((1130-yy)/160,0,1)
    d=D+70*n1
    w1=(t-67.0)*760;p1=np.exp(-np.clip(w1-d,0,None)/520)*np.clip((w1-d)/30,0,1)          # the first signal goes out everywhere
    dead=np.clip((n2+.45)*4,0,1)*ss(68.15,68.55,t)                                        # damaged: whole branches fall silent
    fl=1-.5*dead*(np.sin(t*41+n1*9)>.2);base=.50*ss(67.0,67.8,t)*np.clip((w1-d)/30,0,1)*(1-dead)*fl
    w2=(t-69.05)*900;way=np.exp(-((ANG+2.35+.16*np.sin(D/130.))/.27)**2);p2=way*np.clip((w2-d)/24,0,1)*(.45+.9*np.exp(-np.clip(w2-d,0,None)/420)) # and one road goes through
    a=np.clip((p1*(1-dead)+base*(1-.72*ss(68.3,69.0,t))+p2*1.7),0,1.8)*b*k
    s=cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA);gl=cv2.resize(cv2.GaussianBlur(s,(0,0),1.6)*.9+cv2.GaussianBlur(s,(0,0),6)*1.0,(W,H))
    o=f.astype('f4')*(1-.38*k*(1-MAN*.55))[...,None];return np.clip(o+(a*235)[...,None]*np.array([.52,.82,1.],'f4')+(gl*200)[...,None]*np.array([.28,.62,1.],'f4')*(1-.72*MAN)[...,None],0,255).astype(np.uint8)
if sys.argv0[1]=='still':
    o=[]
    for t in sys.argv0[2].split(','):
        t=float(t);c.set(1,int((t-A0)*60));o.append(cv2.resize(fx(c.read()[1],t),(420,747),interpolation=cv2.INTER_AREA))
    cv2.imwrite('/tmp/w69/Q.jpg',np.hstack(o))
else:
    sys.argv=['x','none'];import patch69 as P;w=P.wr('/tmp/w69/clips/r23.mp4');c.set(1,0)
    for i in range(N):w.stdin.write(fx(c.read()[1],A0+i/60).tobytes())
    w.stdin.close();w.wait();print('r23',N)
