import numpy as np,subprocess,os,cv2
w=h=900;D=7.
def fr(az):
    c=np.array([-np.sin(az),.06,np.cos(az)])*D+np.array([0,.1,-.2]);o=[]
    for kb,ks in((.95,.0),(.0,3.2)):
        f=np.zeros(32,np.float32);f[:13]=[0,*c,0,.1,-.2,0,1,0,2*np.arctan(1.45/D),kb,ks];o.append(f.tobytes())
    return b''.join(o)
AZ=[.0,.45,-.45,.75,1.85,-1.85];p=subprocess.Popen(['./head',str(w),str(h)],stdin=-1,stdout=-1,env={**os.environ,'HEADCACHE':'hc.bin'});o=p.communicate(b''.join(map(fr,AZ)))[0]
I=np.frombuffer(o,np.float32).reshape(len(AZ),2,h,w,4)[...,:3].copy();np.savez('xh.npz',I=I);print(I.max(axis=(1,2,3)))
R=[]
for b,s in I: v=b*.72+s*.9; R.append((255*(1-np.exp(-v*1.5))).clip(0,255).astype(np.uint8))
cv2.imwrite('xh.jpg',cv2.resize(np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]),(1350,900)))
