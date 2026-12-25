# s08: the mint line climbs over her and shows a real-density skull and brain (engine/head) that follow her head; the glow changes state twice
import cv2,numpy as np,subprocess,os,sys
w=h=1000;D=7.;S0=1.40/ (720/ w)           # render size
def fr(az):
    c=np.array([-np.sin(az),.06,np.cos(az)])*D+np.array([0,.1,-.2]);o=[]
    for kb,ks in((.95,.0),(.0,3.2)):
        f=np.zeros(32,np.float32);f[:13]=[0,*c,0,.1,-.2,0,1,0,2*np.arctan(1.45/D),kb,ks];o.append(f.tobytes())
    return b''.join(o)
if not os.path.exists('xh.npz'):
    AZ=[1.80,1.90];p=subprocess.Popen(['./head',str(w),str(h)],stdin=-1,stdout=-1,env={**os.environ,'HEADCACHE':'hc.bin'});o=p.communicate(b''.join(map(fr,AZ)))[0]
    I=np.frombuffer(o,np.float32).reshape(2,2,h,w,4)[...,:3].copy();np.savez('xh.npz',I=I)
I=np.load('xh.npz')['I'];bone,brain=I[0]
k=w/720;yy,xx=np.mgrid[0:h,0:w].astype(np.float32)/k
def blob(L): return sum(a*np.exp(-(((xx-x)/rx)**2+((yy-y)/ry)**2)) for x,y,rx,ry,a in L)
P=[blob([(190,300,52,44,1.),(300,350,60,28,.7),(400,215,44,40,.45)]),blob([(450,235,62,58,1.),(300,190,50,34,.75),(215,370,40,24,.4)]),blob([(330,250,58,50,1.),(480,320,44,30,.7),(170,250,36,40,.55)])]
sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
cap=cv2.VideoCapture('clips/s08.mp4');F=[]
while True:
    ok,f=cap.read()
    if not ok:break
    F.append(f)
F=F[:246]
# follow the face and hair only
m=np.zeros((1920,1080),np.uint8);cv2.ellipse(m,(640,800),(330,400),0,0,360,255,-1);M=np.eye(3);T=[M];g0=cv2.cvtColor(F[0],6)
for f in F[1:]:
    g=cv2.cvtColor(f,6);mm=cv2.warpAffine(m,M[:2].astype(np.float32),(1080,1920));p=cv2.goodFeaturesToTrack(g0,300,.006,12,mask=mm);q,s,_=cv2.calcOpticalFlowPyrLK(g0,g,p,None,winSize=(31,31));A,_=cv2.estimateAffinePartial2D(p[s==1],q[s==1],ransacReprojThreshold=1.5);M=np.vstack([A,[0,0,1]])@M;T.append(M);g0=g
T=np.array(T)
for a in range(2):
    for b in range(3):T[:,a,b]=cv2.GaussianBlur(T[:,a,b].reshape(-1,1),(1,31),0,borderType=cv2.BORDER_REPLICATE).ravel()
sc=1.36/k;B0=np.array([[sc,0,897-600*k*sc],[0,sc,806-325*k*sc],[0,0,1]])
only=[int(x) for x in sys.argv[1:]]
q=None if only else subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -preset veryfast -crf 11 -g 15 -bf 0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 clips/s08x.mp4'.split(),stdin=-1)
Y=np.arange(1920,dtype=np.float32)[:,None,None];X=np.arange(1080,dtype=np.float32)[None,:,None]
for i,f in enumerate(F):
    if only and i not in only: continue
    t=23.3+i/60;ly=1960-2010*sm(23.35,24.72,t);a,b,c=1-sm(25.82,26.0,t),sm(25.82,26.0,t)*(1-sm(26.72,26.9,t)),sm(26.72,26.9,t)
    on=sm(24.45,24.85,t)*(.92+.08*np.sin(t*5));st=(a*P[0]+b*P[1]+c*P[2])[...,None]*on
    v=bone*.72+brain*(.75+st*3.6)+brain**1.5*st*np.float32([1.2,2.4,3.6])*1.1        # quiet brain in mint, active parts warm
    v=cv2.warpAffine(v,(T[i]@B0)[:2].astype(np.float32),(1080,1920),flags=cv2.INTER_LINEAR)
    gl=cv2.resize(cv2.GaussianBlur(cv2.resize(np.maximum(v-.35,0),(270,480)),(0,0),7),(1080,1920));v=1-np.exp(-(v+gl*.6)*1.5)
    r=f.astype(np.float32)/255;grey=r.mean(2,keepdims=True)*np.float32([.62,.56,.42]);under=(grey*.55+r*.10)
    x=1-(1-under)*(1-np.clip(v,0,1)**.85);k_=np.clip((Y-ly)/3+.5,0,1);o=r*(1-k_)+x*k_
    d=np.abs(Y-ly);o+=np.exp(-(d/2.6)**2)*np.float32([.86,.95,.60])+np.exp(-d/26)*np.float32([.30,.34,.20])*.6
    o=np.uint8(np.clip(o,0,1)*255)
    if only: cv2.imwrite(f'st/x_{i:03d}.jpg',o)
    else: q.stdin.write(o.tobytes())
if q:q.stdin.close();q.wait()
