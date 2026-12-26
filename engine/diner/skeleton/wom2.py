import cv2,numpy as np,subprocess,sys,mediapipe as mp
H_='/home/claude/r/videos/xr075-no-cashier/hyperframes/'; still='--still' in sys.argv; W,H=1080,1920; S=.86
bg=cv2.convertScaleAbs(cv2.imread('/home/claude/pl/empty.jpg')[:,::-1],alpha=.80)
x=np.linspace(0,1,256); s=np.clip(.96*(1-np.exp(-1.55*x))/(1-np.exp(-1.55))*.80,0,1); lut=np.stack([np.clip(s*c*255*(.9+.1*x),0,255) for c in (.97,1.0,.985)],-1).astype(np.uint8)[None]
c=cv2.VideoCapture('/home/claude/pl/woman.mp4'); seg=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0); pm=None; P=[]
wr=lambda n: subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-g','30','-pix_fmt','yuv420p',H_+n+'.mp4'],stdin=-1)
A,B=(None,None) if still else (wr('w13'),wr('w14')); T0=75.2; ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); fade=cv2.merge([np.repeat((np.clip((np.arange(H)-40)/260.,0,1)*255).astype(np.uint8)[:,None],W,1)]*3)
DN=cv2.merge([np.repeat((np.clip((1175-np.arange(H))/190.,0,1)*255).astype(np.uint8)[:,None],W,1)]*3); bg=cv2.multiply(bg,DN,scale=1/255)
def comp(f):
    global pm
    q=cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA); m=seg.process(cv2.cvtColor(q,cv2.COLOR_BGR2RGB)).segmentation_mask; pm=m if pm is None else .5*m+.5*pm
    m8=(np.clip((pm-.55)/.35,0,1)*255).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats((m8>90).astype(np.uint8)); k=1+int(np.argmax(st[1:,4])); m8[cv2.dilate((lb==k).astype(np.uint8),np.ones((9,9)))==0]=0
    gq=cv2.GaussianBlur(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),(0,0),2).astype(np.float32); lum=np.clip((gq-34)/26,0,1); xr=np.clip((np.arange(540)-300)/60.,0,1)[None]; yr=np.clip((440-np.arange(960))/20.,0,1)[:,None]; m8=(m8*np.maximum(np.maximum(lum,xr),yr)).astype(np.uint8)
    m8=cv2.erode(m8,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); a=cv2.GaussianBlur(cv2.resize(m8,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),2.4); g=cv2.LUT(f,lut); gy=cv2.merge([cv2.cvtColor(g,cv2.COLOR_BGR2GRAY)]*3); g=cv2.addWeighted(g,.84,gy,.16,0)
    w,h=int(W*S),int(H*S); g=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); G=np.zeros((H,W,3),np.uint8); M=np.zeros((H,W),np.uint8); G[:h,W-w:]=g; M[:h,W-w:]=a; return cv2.multiply(G,DN,scale=1/255),cv2.merge([M]*3)
def put(G,M,b): return cv2.add(cv2.multiply(G,M,scale=1/255),cv2.multiply(b,255-M,scale=1/255))
i=0; first=None
while True:
    k,f=c.read()
    if not k: break
    G,M=comp(f)
    if i<120:
        t=T0+i/60; r=ss(76.1,76.8,t); b=cv2.convertScaleAbs(bg,alpha=float(r)); y=put(G,M,b); fd=cv2.addWeighted(fade,1-float(r),np.full_like(fade,255),float(r),0); y=cv2.multiply(y,fd,scale=1/255)
        if A:
            if i==0: [A.stdin.write(y.tobytes()) for _ in range(round((T0-72.74)*60))]
            if i<104: A.stdin.write(y.tobytes())
        if still and i in (30,102): cv2.imwrite(f'/tmp/v/x{i}.png',cv2.resize(y,(486,864)))
    if i>=103:
        y=put(G,M,bg)
        if B: B.stdin.write(y.tobytes())
        if still and i in (104,300): cv2.imwrite(f'/tmp/v/x{i}.png',cv2.resize(y,(486,864)))
    i+=1
print(i)
for w in (A,B):
    if w: w.stdin.close(); w.wait()
