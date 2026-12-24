import cv2,numpy as np,subprocess,glob,mediapipe as mp
W,H=1080,1920; cap=cv2.VideoCapture('c/s13c.mp4'); F=[]
while True:
    ok,f=cap.read()
    if not ok: break
    F.append(f)
seg=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0); best=None
for i,f in enumerate(F):
    b=cv2.resize(np.clip(f.astype(np.float32)*2.6,0,255).astype(np.uint8),(270,480)); m=seg.process(cv2.cvtColor(b,cv2.COLOR_BGR2RGB)).segmentation_mask.copy(); ar=(m[:330]>.5).sum()
    if best is None or ar>best[0]: best=(ar,i,m)
ar,k0,m=best; m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC); m=(cv2.GaussianBlur(m,(0,0),5)>.5).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((91,91),np.uint8)); cs,_=cv2.findContours(m[:1150],cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=cv2.contourArea); hd=np.zeros((H,W),np.uint8); cv2.drawContours(hd,[c],-1,1,-1)
print('best',k0,ar,cv2.boundingRect(c)); g=lambda f: cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(0,0),2).astype(np.float32); ref=g(F[k0]); Ms=[]
sh=np.zeros((H,W),np.uint8); cv2.fillPoly(sh,[np.int32([[-20,1920],[-20,1560],[120,1440],[330,1370],[500,1330],[640,1350],[760,1370],[860,1440],[1100,1500],[1100,1920]])],1); cv2.fillPoly(sh,[np.int32([[235,1090],[778,1090],[748,1190],[738,1290],[742,1390],[830,1440],[120,1460],[205,1390],[232,1290]])],1); base=np.maximum(hd,sh).astype(np.float32)
for f in F:
    A=np.float32([[1,0,0],[0,1,0]])
    try: _,A=cv2.findTransformECC(ref[250:1450:2,300:1080:2],g(f)[250:1450:2,300:1080:2],A,cv2.MOTION_EUCLIDEAN,(3,60,1e-4)); A[:,2]=A[:,2]*2+np.array([300,250])-A[:,:2]@np.array([300,250])
    except cv2.error: A=Ms[-1][1] if Ms else A
    Ms.append((None,A))
As=np.array([a for _,a in Ms]); As=np.array([As[max(0,i-3):i+4].mean(0) for i in range(len(As))]); print(As[0][:,2],As[-1][:,2]); Ms=[cv2.warpAffine(base,a.astype(np.float32),(W,H),borderMode=cv2.BORDER_REPLICATE) for a in As]
R=sorted(glob.glob('/home/claude/storiesxray-publish/out/o63/s12/*.jpg')); T=cv2.imread('../ot/s12/t_19.6.jpg')
w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','11','-pix_fmt','yuv420p','c/s13.mp4'],stdin=subprocess.PIPE); Y,X=np.mgrid[0:H,0:W].astype(np.float32)
q=np.float32([[-60,300],[1130,250],[1130,1130],[-60,1090]])      # a big monitor in front of her
for i in range(min(58,len(F))):
    t=i/30; f=F[i].astype(np.float32)/255; m=cv2.GaussianBlur(Ms[i],(0,0),2.6)[...,None]
    im=cv2.imread(R[min(len(R)-1,len(R)-1)]) if R else T; im=cv2.resize(im,(1080,1920))[560:1360]; z=1.02+.06*t; im=cv2.warpAffine(im,cv2.getRotationMatrix2D((540,420),0,z),(1080,800),borderMode=cv2.BORDER_REFLECT)
    P=cv2.getPerspectiveTransform(np.float32([[0,0],[1080,0],[1080,800],[0,800]]),q+np.float32([[-8*t,4*t]])); s=cv2.warpPerspective(im,P,(W,H)).astype(np.float32)/255; a=cv2.GaussianBlur(cv2.warpPerspective(np.ones((800,1080),np.float32),P,(W,H)),(0,0),2.2)[...,None]; s=cv2.GaussianBlur(s,(0,0),3.4)*.62
    halo=cv2.resize(cv2.GaussianBlur(cv2.resize(s*a,(W//10,H//10)),(0,0),14),(W,H)); bg=np.array([.022,.018,.014])+s*a*1.0+halo*.55
    ed=cv2.GaussianBlur(1-m[...,0],(0,0),20)[...,None]*m; rim=np.clip(ed*2.2-.05,0,1)**2.0; per=f*.75+rim*np.array([.12,.36,.78])*.75*np.clip(1.25-np.abs(Y-690)[...,None]/900,0,1)*(.35+f*2.2)
    o=bg*(1-m)+per*m; o=cv2.warpAffine(np.clip(o,0,1).astype(np.float32),cv2.getRotationMatrix2D((540,760),0,1+.07*t/1.9),(W,H),flags=cv2.INTER_CUBIC); w.stdin.write((np.clip(o,0,1)*255).astype(np.uint8).tobytes())
w.stdin.close(); w.wait()
