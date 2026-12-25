"""opening v2: the couple's photo in her room; his head is blank paper. open2.py base | comp"""
import sys;MODE=sys.argv[1]
from shots69 import *
from shots69 import _S
import world,subprocess
sys.path.insert(0,'/home/claude/repo/engine/flesh')
PW,PH_=.205,.1815;C0=(-.30,RP[1],2.80);RY,TI=.10,.13
def cam(t):u=t/2.7;return (mix((-.262,.900,2.135),(-.272,.892,2.205),u),mix((-.302,.835,2.8),(-.302,.837,2.8),u),36)
def quad(ins=0.):
    w,h,t=PW,PH_,.011;M=trimesh.transformations.concatenate_matrices(trimesh.transformations.translation_matrix(C0),trimesh.transformations.rotation_matrix(RY,[0,1,0]),trimesh.transformations.rotation_matrix(TI,[1,0,0]));V=np.array([(-w/2,t+h,0),(w/2,t+h,0),(w/2,t,0),(-w/2,t,0)]);return (M[:3,:3]@V.T).T+M[:3,3]
if MODE=='base':
    _p=world.photo;world.photo=lambda S,c,w,h,img,ry=0,tilt=.16,fr=None:_p(S,C0,PW,PH_,np.full((64,64,3),225,np.uint8),RY,TI,fr)
    os.makedirs('fr/s01b',exist_ok=True)
    for i in range(42):
        if os.path.exists(f'fr/s01b/{i+1:04d}.jpg'):continue
        t=i/15;c=F_('m1',lambda:A('moon',()))(cam(t))*1.55+F_('l1',lambda:A('lamp',()))(cam(t))*.75*(1+.05*math.sin(t*5));cv2.imwrite(f'fr/s01b/{i:04d}.jpg',(tone(bloom(c,.05),1.15)*255).astype(np.uint8)[...,::-1],[1,97])
else:
    import smooth
    H=np.load('pose.npy');k=np.exp(-.5*(np.arange(-6,7)/2.5)**2);k/=k.sum();E_=np.stack([np.convolve(np.pad(H[:,8,q],6,'edge'),k,'valid') for q in(0,1)],1);r=np.random.default_rng(3);N=np.zeros((1080,1920),'f4')
    for q,a in((70,.5),(26,.3),(10,.2)):N+=a*cv2.resize(r.uniform(-1,1,(1080//q+2,1920//q+2)).astype('f4'),(1920,1080),interpolation=cv2.INTER_CUBIC)
    NF=np.zeros((1080,1920),'f4')
    for q,a in((14,.45),(6,.35),(3,.3)):NF+=a*cv2.resize(r.uniform(-1,1,(1080//q+2,1920//q+2)).astype('f4'),(1920,1080),interpolation=cv2.INTER_CUBIC)
    G=cv2.resize(r.uniform(0,1,(540,960)).astype('f4'),(1920,1080));yy,xx=np.mgrid[0:1080,0:1920].astype('f4');X0,X1=350,1570
    def pic(i):
        i=min(i,len(H)-1);f=cv2.imread(f'pr/f{i:03d}.jpg').astype('f4')/255;m=cv2.imread(f'pr/m{i:03d}.png',0).astype('f4')/255;ex,ey=E_[i];m=cv2.GaussianBlur(m,(0,0),3);mb=cv2.GaussianBlur(cv2.erode(m,np.ones((13,13))),(0,0),3.5);dx,dy=ex-E_[0,0],ey-E_[0,1];Nn=cv2.warpAffine(N,np.float32([[1,0,dx],[0,1,dy]]),(1920,1080),borderMode=cv2.BORDER_REFLECT)
        ln=ey+236-(xx-ex+83)*.47+Nn*16;z=m*(xx>ex-215)*(xx<ex+230);d=cv2.GaussianBlur(cv2.dilate(z,np.ones((13,13))),(0,0),5)+Nn*.16;a=np.clip((d-.5)*9,0,1)*np.clip((ln-yy)/5,0,1)
        g=f.mean(-1,keepdims=True);g=np.clip((f-.03)*2.0,0,None);g=g/(1+np.maximum(g-.75,0)*.8);l=g.mean(-1,keepdims=True);g=(l*.02+g*.98)*np.array([1.02,1.0,1.03])*(.80+.40*np.clip(mb*1.2,0,1))[...,None];ed=np.clip(1-np.abs(a-.5)*2,0,1)
        # torn out by hand: a ragged rim of bare paper, and the dark behind it
        Nf=cv2.warpAffine(NF,np.float32([[1,0,dx],[0,1,dy]]),(1920,1080),borderMode=cv2.BORDER_REFLECT)
        ln2=ey+236-(xx-ex+83)*.47+Nn*26+Nf*9;dd=np.minimum(cv2.GaussianBlur(cv2.dilate(z,np.ones((13,13))),(0,0),11)-.42+Nn*.10+Nf*.05,(ln2-yy)/70.)
        out_=np.clip(dd*26,0,1);wd_=.24+.20*Nn+.12*Nf;inn=np.clip((dd-np.maximum(wd_,.05))*30,0,1)
        fib=(.93+.10*(G-.5)+.07*Nf)[...,None]*np.array([.93,.97,1.0]);lift=np.clip(dd/np.maximum(wd_,.05),0,1)[...,None];fib=fib*(1-.16*lift**3)
        hole=np.array([.040,.034,.030])*(1+.5*cv2.GaussianBlur(np.roll(1-inn,(26,18),(0,1)),(0,0),16)[...,None])
        sh=cv2.GaussianBlur(np.roll(out_,(10,-7),(0,1)),(0,0),8)[...,None];g=g*(1-.42*sh);o=g*(1-out_[...,None])+fib*out_[...,None];o=o*(1-inn[...,None])+hole*inn[...,None]
        return np.clip(o[:,X0:X1],0,1)
    P_={};w=None
    if MODE=='comp':w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-crf','11','-preset','veryfast','-g','15','-bf','0','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','clips/s01.mp4'],stdin=subprocess.PIPE)
    src=(cv2.imread(p) for p in sorted(glob.glob('fr/s01b/*.jpg')))
    for i,b in enumerate(smooth.resample(src,15,60,158)):
        if MODE!='comp' and i not in(0,130):continue
        t=i/60;q=int(t*24)
        if q not in P_:P_.clear();P_[q]=pic(q)
        p=P_[q];hh,ww=p.shape[:2];x,y,_=proj(cam(t),quad(),1080,1920);e=ss(.35,2.75,t);zz=1.78-.78*e;cx,cy=652+(566-652)*e,800+(930-800)*e;Zm=np.float32([[zz,0,540-cx*zz],[0,zz,(840+(930-840)*e)-cy*zz],[0,0,1]]);M=Zm.astype('f8')@cv2.getPerspectiveTransform(np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]),np.float32(np.stack([x,y],1)));b=cv2.warpPerspective(b,Zm,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);I=cv2.warpPerspective(p.astype('f4'),M,(1080,1920),flags=cv2.INTER_CUBIC);A_=cv2.warpPerspective(np.pad(np.ones((hh-22,ww-22),'f4'),11),M,(1080,1920))[...,None]
        b_=b.astype('f4')/255;lt=np.minimum(cv2.GaussianBlur(b_,(0,0),14).mean(-1,keepdims=True)/.78,1.14)*np.array([.97,1.,1.02]);o=b_*(1-A_)+np.clip(I*lt*1.06,0,1)*A_;o=(np.clip(o,0,1)*255).astype(np.uint8)
        if w:w.stdin.write(o.tobytes())
        else:cv2.imwrite(f'o2_{i}.jpg',o)
    if w:w.stdin.close();w.wait()
