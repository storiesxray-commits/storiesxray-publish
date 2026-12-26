import cv2,numpy as np,os
# background street (from the take, heavily out of focus) and plates to linear-ish light (inverse of my grade is applied in post: plates are masked back in)
def mk(a):
    l=cv2.resize(a[90:700,405:560],(135,480)); r=cv2.resize(a[90:800,1238:1370],(135,480)); o=np.hstack([l,r]).astype(np.float32); w=np.clip((np.arange(270)-105)/60,0,1)[None,:,None]
    L=np.hstack([l,l[:,::-1]]).astype(np.float32); R=np.hstack([r[:,::-1],r]).astype(np.float32); return cv2.GaussianBlur((L*(1-w)+R*w).astype(np.uint8),(0,0),4)
os.makedirs("plf",exist_ok=True)
c=cv2.VideoCapture("takes/woman-leaving-the-house-5furkonqu1.mp4"); c.set(1,int(11*c.get(5))); a=c.read()[1]; print(a.shape); cv2.imwrite("take.jpg",a)
b=mk(a); x=(b[...,::-1].astype(np.float32)/255)**2.6*.72; x.astype(np.float32).tofile("bg.f32"); print(x.mean((0,1)))

cv2.imwrite("bg.jpg",b)
