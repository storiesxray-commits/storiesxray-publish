"""/opt/fv/bin/python matte.py <clip> <start> <dur> <x,y,w,h> <out.npz> [flip] : a person cut out of a take (soft matte), 30 fps, height 512; rgb + alpha"""
import sys,subprocess,numpy as np,cv2,mediapipe as mp
src,a,d,cr,out=sys.argv[1:6]; x,y,w,h=map(int,cr.split(',')); fl='flip' in sys.argv; H=512; W=int(H*w/h)//2*2
f=subprocess.run(['ffmpeg','-v','error','-ss',a,'-t',d,'-i',src,'-vf',('hflip,' if fl else '')+'fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout; f=np.frombuffer(f,np.uint8).reshape(-1,1080,1920,3)
s=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0); R=[];M=[];p=None
for im in f:
    m=s.process(im).segmentation_mask; m=cv2.resize(m,(1920,1080)) if m.shape!=(1080,1920) else m; g=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY).astype('f4')/255
    m=cv2.ximgproc.guidedFilter(g,m.astype('f4'),24,1e-4) if hasattr(cv2,'ximgproc') else cv2.GaussianBlur(m,(0,0),3); m=np.clip((m-.35)/.45,0,1); p=m if p is None else p*.45+m*.55
    c=lambda q:cv2.resize(q[max(y,0):y+h,x:x+w],(W,H),interpolation=cv2.INTER_AREA); R.append(c(im)); M.append((c(p)*255).astype(np.uint8))
np.savez(out,rgb=np.array(R),a=np.array(M)); print(out,len(R),W,H)
