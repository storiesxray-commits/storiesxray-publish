"""A still, clean bedroom behind them: every pixel of the wall comes from the frame nearest to F8 where nobody covers it. Only above the bed; from the headboard down the take itself."""
import cv2,numpy as np
can=cv2.imread('can.jpg').astype(np.float32); EXT=900; Z=8
def fr(i): return cv2.imread(f'sA/{i:04d}.jpg').astype(np.float32)
def mt(i): return cv2.imread(f'sM/{i:04d}.png',0).astype(np.float32)/255
acc=np.zeros((1080,1920,3),np.float32); wsum=np.zeros((1080,1920),np.float32)
m8=mt(Z); free=1-cv2.GaussianBlur(cv2.dilate(np.float32(m8>.04),np.ones((27,27))),(0,0),5); acc=can[EXT:]*free[...,None]; wsum=free.copy()
for i in list(range(20,216,12)):
    m=mt(i); v=1-cv2.GaussianBlur(cv2.dilate(np.float32(m>.04),np.ones((27,27))),(0,0),5); v[:80]=0; w=np.clip(1-wsum,0,1)*v; acc+=fr(i)[EXT:]*w[...,None]; wsum+=w
hole=np.uint8(wsum<.5); b=acc/np.maximum(wsum,1e-3)[...,None]; sm=cv2.resize(np.uint8(np.clip(b,0,255)),(480,270),interpolation=cv2.INTER_AREA); hs=cv2.dilate(cv2.resize(hole,(480,270),interpolation=cv2.INTER_NEAREST),np.ones((3,3))); sm=cv2.resize(cv2.inpaint(sm,hs,5,cv2.INPAINT_TELEA),(1920,1080),interpolation=cv2.INTER_CUBIC); h=cv2.GaussianBlur(hole.astype(np.float32),(0,0),3)[...,None]; b=b*(1-h)+sm*h
cv2.imwrite('bg.jpg',np.uint8(np.clip(b,0,255)),[1,97]); print('never seen',hole[:560].mean())
k=np.clip((600-np.arange(1080))/90.,0,1)[:,None,None]
for i in range(216):
    f=fr(i); m=mt(i)[...,None]; top=f[EXT:]; f[EXT:]=(b*(1-m)+top*m)*k+top*(1-k); f[:EXT]=can[:EXT]; cv2.imwrite(f'sA/{i:04d}.jpg',np.uint8(np.clip(f,0,255)),[1,97])
