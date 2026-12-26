"""the real-density skull of engine/head on the barista's X-ray twin: follows eyes, mouth and chin"""
import cv2,numpy as np,subprocess,sys,mediapipe as mp
sys.path.insert(0,'/home/claude/hd'); from r import run,fr
P='/home/claude/pl/'; W,H=1080,1920
import os
if not os.path.exists('/home/claude/hd/sk.npy'): np.save('/home/claude/hd/sk.npy',run([fr(.14,.10)],1100)[0])
I=np.load('/home/claude/hd/sk.npy')[...,:3]; K=1100/644.
SRC=np.float32([[262*K,322*K],[390*K,322*K],[326*K,552*K]])  # orbit, orbit, chin (measured on t.png)
def rd(p):
    c=cv2.VideoCapture(p); o=[]
    while True:
        k,f=c.read()
        if not k: return o
        o.append(f)
M=rd(P+'manx.mp4'); X=rd(P+'manx_x.mp4'); fm=mp.solutions.face_mesh.FaceMesh(static_image_mode=False,refine_landmarks=True,max_num_faces=1,min_detection_confidence=.3)
L=[];last=None
for f in M:
    r=fm.process(cv2.cvtColor(f[:1000],cv2.COLOR_BGR2RGB))
    if r.multi_face_landmarks:
        q=np.array([[a.x*W,a.y*1000] for a in r.multi_face_landmarks[0].landmark]); last=np.array([q[468],q[473],q[152],q[10],q[234],q[454]])
    L.append(last)
print(sum(l is None for l in L), len(L)); f0=next(l for l in L if l is not None); L=np.array([f0 if l is None else l for l in L]); print(L[0],L[100])
k=np.exp(-.5*(np.arange(-8,9)/3.5)**2);k/=k.sum(); Q=np.pad(L,((8,8),(0,0),(0,0)),'edge'); L=np.stack([[np.convolve(Q[:,i,j],k,'valid') for j in range(2)] for i in range(6)]).transpose(2,0,1)
still='--still' in sys.argv; w=None if still else subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',P+'manx_k.mp4'],stdin=-1)
sk8=np.clip(I*255*1.05,0,255).astype(np.uint8)
for i,(l,x) in enumerate(zip(L,X)):
    if still and i not in (20,120): continue
    e=np.float32([min(l[0],l[1],key=lambda p:p[0]),max(l[0],l[1],key=lambda p:p[0])]); ch=np.float32(l[2]); up=e.mean(0)-ch; tgt=np.float32([e[0]+(e[0]-e[1])*.02,e[1]+(e[1]-e[0])*.02,ch-up*.02])
    A=cv2.getAffineTransform(SRC,tgt); s=cv2.warpAffine(sk8,A,(W,H),flags=cv2.INTER_AREA)
    # quiet the photographed face under the bone
    c=(l[2]+l[3])/2; ax=(np.linalg.norm(l[4]-l[5])*.55,np.linalg.norm(l[2]-l[3])*.62); an=np.degrees(np.arctan2(e[1][1]-e[0][1],e[1][0]-e[0][0])); m=np.zeros((H//4,W//4),np.uint8); cv2.ellipse(m,(tuple((c/4).tolist()),(ax[0]/2,ax[1]/2),float(an)),255,-1); m=cv2.resize(cv2.GaussianBlur(m,(0,0),7),(W,H)); m3=cv2.merge([m]*3)
    dark=cv2.convertScaleAbs(x,alpha=.22); y=cv2.add(cv2.multiply(x,255-m3,scale=1/255),cv2.multiply(dark,m3,scale=1/255)); y=cv2.add(y,s); g=cv2.resize(cv2.GaussianBlur(cv2.resize(s,(W//4,H//4)),(0,0),7),(W,H)); y=cv2.add(y,cv2.convertScaleAbs(g,alpha=.35))
    y[...,2]=cv2.multiply(y[...,2],255-cv2.convertScaleAbs(cv2.GaussianBlur(m,(0,0),20),alpha=.35),scale=1/255); y[...,0]=cv2.multiply(y[...,0],255-cv2.convertScaleAbs(cv2.GaussianBlur(m,(0,0),20),alpha=.10),scale=1/255)
    if still: cv2.imwrite(f'/tmp/v/k{i}.png',np.hstack([M[i][:1100],y[:1100]]))
    else: w.stdin.write(y.tobytes())
if w: w.stdin.close(); w.wait()
