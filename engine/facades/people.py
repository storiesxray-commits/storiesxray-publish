"""Cuts a real person out of a bank take: python people.py <clip> <t0> <dur> <out dir> <human.onnx>  -> out/f/%04d.jpg (60 fps) and out/a/%04d.png"""
import sys,os,subprocess,glob,numpy as np,cv2,onnxruntime as ort
c,t0,d,o,m=sys.argv[1:6]; os.makedirs(o+'/f',exist_ok=True); os.makedirs(o+'/a',exist_ok=True)
subprocess.run(['ffmpeg','-y','-v','error','-ss',t0,'-t',d,'-i',c,'-vf','minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:vsbmc=1','-q:v','2',o+'/f/%04d.jpg'],check=True)
S=ort.InferenceSession(m,providers=['CPUExecutionProvider']); n=S.get_inputs()[0].name; prev=None
for p in sorted(glob.glob(o+'/f/*.jpg')):
    f=cv2.imread(p); h,w=f.shape[:2]; x=cv2.resize(f,(320,320),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255; x=(x-[.485,.456,.406])/[.229,.224,.225]; a=S.run(None,{n:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; a=(a-a.min())/(a.max()-a.min()+1e-6)
    a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC); g=f.astype(np.float32)/255; a=np.clip(a,0,1); q=a.copy()
    for r,e in((24,1e-3),(6,2e-4)):                                   # guided by the picture: hair and wool keep their edge
        b=lambda z:cv2.boxFilter(z,-1,(2*r+1,2*r+1)); I=g[...,1] if 0 else g.mean(2); mi,mq=b(I),b(q); A=(b(I*q)-mi*mq)/(b(I*I)-mi*mi+e); B=mq-A*mi; q=np.clip(b(A)*I+b(B),0,1)
    a=np.clip((q-.25)/.55,0,1); a=a if prev is None else .7*a+.3*prev; prev=a; cv2.imwrite(p.replace('/f/','/a/').replace('.jpg','.png'),np.uint8(a*255))
print(len(glob.glob(o+'/a/*.png')))
