import numpy as np,subprocess,os,cv2,sys
D=7.
def fr(az,el=.06,op=0,seed=3):
    c=np.array([-np.sin(az),el,np.cos(az)])*D+np.array([0,.0,0]); f=np.zeros(32,np.float32); f[:13]=[0,*c,0,0,0,0,1,0,2*np.arctan(1.7/D),.95,0]; return f.tobytes()
def run(L,w=700):
    p=subprocess.Popen(['./head',str(w),str(w)],stdin=-1,stdout=-1,env={**os.environ,'HEADCACHE':'hc.bin'}); o=p.communicate(b''.join(L))[0]; return np.frombuffer(o,np.float32).reshape(len(L),w,w,4)
if __name__=='__main__':
    I=run([fr(a,e) for a,e in ((0,.06),(.35,.06),(-.35,.06),(-.35,.25))]); cv2.imwrite('t.png',np.clip(np.hstack(I[...,:3])*255,0,255).astype(np.uint8)); print(I.max(),I.mean((0,1,2)))
