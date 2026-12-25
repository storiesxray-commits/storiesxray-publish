"""124 and 279 globes. globes.py <shot> [--still u ...]"""
import subprocess,numpy as np,cv2,sys,time,os,math
from PIL import Image
D='/tmp/w69/'
def layout(n,seed=3):
    rng=np.random.default_rng(seed);sp=.112;P=[]
    k=int(math.sqrt(n))*3
    for i in range(-k,k):
        for j in range(-k,k):
            x=(i+.5*(j%2))*sp;z=j*sp*.866;P.append((x,z))
    P=np.array(P);r=np.hypot(P[:,0]/1.0,P[:,1]/1.35);P=P[np.argsort(r)[:n]];return P+rng.uniform(-.013,.013,P.shape)
class GL:
    def __init__(s,W,H,spp,n):
        t=np.asarray(Image.open(D+'ph/dark_wood/Diffuse.jpg').convert('RGB').resize((1024,1024)));s.W,s.H=W,H
        s.p=subprocess.Popen([D+'globes'],stdin=subprocess.PIPE,stdout=subprocess.PIPE);s.p.stdin.write(np.array([W,H,spp,n,1024,1024],'i4').tobytes()+t.tobytes())
    def __call__(s,eye,look,fov,ap,foc,ex,amb,seed,G):
        s.p.stdin.write(np.array([*eye,*look,fov,ap,foc,ex,amb,seed,0],'f4').tobytes()+np.asarray(G,'f4').tobytes());s.p.stdin.flush();b=b''
        return np.frombuffer(s.p.stdout.read(s.W*s.H*3),np.uint8).reshape(s.H,s.W,3)
if __name__=='__main__':
    n=124;P=layout(n);rng=np.random.default_rng(1);G=np.c_[P,np.ones(n),rng.uniform(0,1,n)]
    g=GL(1080,1920,8,n);t=time.time();a=g((.25,.62,1.35),(0,.0,.05),42,.006,1.35,1.5,1,1,G);print(time.time()-t)
    G2=G.copy();G2[:,2]=0;G2[rng.choice(n,8,False),2]=1;b=g((.25,.62,1.35),(0,.0,.05),42,.006,1.35,1.5,1,1,G2)
    Image.fromarray(np.hstack([a,b])).resize((1080,960)).save('g.jpg',quality=92)
