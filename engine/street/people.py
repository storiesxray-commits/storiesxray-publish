"""Real shots of xr064 (Mixkit), graded to one evening, plus the X-ray brain (s18) and the call (s20). python people.py <work> <shot,..|all> [--stills t,..]"""
import sys,os,subprocess,cv2,numpy as np
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if 'storiesxray' in os.path.abspath(__file__) else '/home/claude/storiesxray-publish'
sys.path.insert(0,R+'/tools'); import screen as SC
from PIL import Image,ImageDraw,ImageFont
W0=sys.argv[1]; which=sys.argv[2]; st=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None
W,H=1080,1920; sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1)); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
SP=dict(R03=(3.65,6.70),R06=(11.45,13.20),R11=(25.20,27.95),R15=(39.30,41.90),R18=(48.25,50.30),R20=(53.80,55.50),R21=(55.50,56.95))
IN=dict(R03=('39788',9.2),R06=('31218',8.6),R11=('39788',5.6),R15=('31218',4.6),R18=('39788',3.4),R20=('42636',2.2),R21=('39791',3.4))
class Src:
    def __init__(s,n): s.c=cv2.VideoCapture(f'{W0}/{n}.mp4'); s.f=s.c.get(5); s.i=-1; s.im=None
    def at(s,t):
        k=int(t*s.f+.02)
        if s.im is None or k<s.i or k>s.i+40: s.c.set(1,max(0,k)); s.i=k-1
        while s.i<k:
            ok,im=s.c.read(); s.i+=1
            if ok: s.im=im
        return s.im
def crop(im,cx,cy,w): s=W/w; cy=max(cy,H/2/s+2); M=np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]]); return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def grade(f,gain,sat,con=1.12,ex=1.,vc=(540,860),vr=(820,1250),vmin=.25):
    x=(f.astype(np.float32)/255)**2.2*ex; l=x@np.float32([.07,.72,.21]); x=l[...,None]*(1-sat)+x*sat; x=x*np.float32(gain)
    v=np.exp(-(((xx-vc[0])/vr[0])**2+((yy-vc[1])/vr[1])**2)**1.5)[...,None]*(1-vmin)+vmin; x=x*v; x=np.clip(x,0,1.2); x=x**con*1.08; return np.clip(np.clip(x,0,1)**(1/2.2)*255,0,255).astype(np.uint8)
B=dict(np.load(f'{W0}/brain.npz')) if os.path.exists(f'{W0}/brain.npz') else None
TR={}
def track():                                              # head motion of s18: similarity from optical flow on the face
    s=Src('39788'); T=np.arange(0,2.2,1/30)+3.4; g0=None; M=np.eye(3); out=[]
    for t in T:
        g=cv2.cvtColor(cv2.resize(s.at(t),(1280,720),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
        if g0 is not None:
            m=np.zeros_like(g); m[110:470,800:1160]=255; p=cv2.goodFeaturesToTrack(g0,220,.01,7,mask=m); q,ok,_=cv2.calcOpticalFlowPyrLK(g0,g,p,None,winSize=(25,25)); k=ok.ravel()>0; A,_=cv2.estimateAffinePartial2D(p[k],q[k],ransacReprojThreshold=1.0); M=np.vstack([A,[0,0,1]])@M
        g0=g; out.append(M.copy())
    P=np.array(out)[:,:2]; k=np.exp(-.5*(np.arange(-4,5)/1.6)**2); k/=k.sum(); Q=np.pad(P,((4,4),(0,0),(0,0)),'edge'); return np.stack([(Q[i:i+9]*k[:,None,None]).sum(0) for i in range(len(P))])
def vid(n,t0): s=Src(n); return lambda t: s.at(t-t0)
def ui(t):
    im=Image.new('RGB',(900,1950),(10,14,22)); d=ImageDraw.Draw(im); F=lambda s,w=700: ImageFont.truetype(f'{R}/assets/fonts/SpaceGrotesk-{w}.ttf',s)
    p=(t-53.95)%.95/.95; q=(1-p)**2
    for r,a in((250+150*p,.55*q),(215+80*p,.35*q)): d.ellipse((450-r,720-r,450+r,720+r),fill=tuple(int(c*a+b*(1-a)) for c,b in zip((255,168,72),(10,14,22))))
    d.ellipse((240,510,660,930),fill=(255,176,84)); t_=np.linspace(0,2*np.pi,80); d.polygon([(450+8.2*16*np.sin(a)**3,712-8.2*(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))) for a in t_],fill=(255,248,236))
    d.text((450,1130),'Mom',font=F(270),fill=(250,252,255),anchor='mm'); d.text((450,1335),'calling'+'.'*(1+int((t-53.8)/.35)%3),font=F(84,500),fill=(170,184,206),anchor='mm') if 0 else d.text((262,1335),'calling'+'.'*(1+int((t-53.8)/.35)%3),font=F(92,500),fill=(170,184,206),anchor='lm')
    d.ellipse((350,1560,550,1760),fill=(226,58,62)); d.rounded_rectangle((398,1640,502,1682),20,fill=(255,255,255)); return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
S={}; bg=None
def blue(f): b,g,r=[c.astype(np.float32) for c in cv2.split(f)]; return np.clip((b-np.maximum(r,g)-28)/60,0,1)
QS={}
def frame(k,t):
    global bg
    n,t0=IN[k]; s=S.setdefault(n,Src(n)); a,b=SP[k]; u=(t-a)/(b-a); f=s.at(t0+t-a)
    if k=='R03': return grade(crop(f,1966+660-10*u,1130,1090-48*u),(.74,.92,1.04),.80,1.18,1.0,(480,820),(760,1150),.10)
    if k=='R11' and t>=26.60: return grade(crop(f,2730+14*u,830,640-22*(t-26.6)/1.35),(.86,.88,.96),.68,1.22,.84,(540,960),(760,1200),.12)   # closer, on 'feel': only her eyes
    if k=='R11': return grade(crop(f,1966+640,1110,1010-50*u),(.86,.88,.96),.68,1.24,.80,(500,800),(700,1050),.07)
    if k=='R21': return grade(crop(f,540,955,1050-40*u),(.74,.93,1.06),.84,1.12,1.06,(520,820),(900,1350),.22)
    if k=='R06': return grade(crop(f,1300+608+10*u,1080,1190-50*u),(.98,.90,.90),.72,1.18,.92,(540,900),(860,1300),.20)
    if k=='R15': return grade(crop(f,1300+600,1080+30*u,1205-70*u),(1.10,.92,.84),.62,1.18,.88,(540,820),(840,1250),.18)
    if k=='R18':
        if not TR: TR['m']=track()
        i=min(len(TR['m'])-1,int(round((t-a)*30))); M3=TR['m'][i]*np.float32([[1,1,3],[1,1,3]]); push=sm(49.55,50.30,t); cx,cy,w=2700+520*sm(48.55,49.6,t),1000,1190-30*u
        bc=M3[:,:2]@np.array([3330,800])+M3[:,2]; cx=cx+(bc[0]-30-cx)*push**1.0; cy=cy+(bc[1]-cy)*push; w=w*np.exp(np.log(110/1190)*push**1.6); c=crop(f,cx,cy,w); real=grade(c,(.76,.93,1.02),.78,1.2,.92,(540,850),(800,1250),.10)
        # her X-ray twin: hair strands and contours of the real take in mint on graphite
        g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32); hp=np.abs(g-cv2.GaussianBlur(g,(0,0),4)); e=cv2.GaussianBlur(np.hypot(cv2.Sobel(g,5,1,0,ksize=3),cv2.Sobel(g,5,0,1,ksize=3)),(0,0),1.2); v=np.clip(e/95,0,1)*.62+np.clip(hp/26,0,1)*.22+g/255*.10
        x=v[...,None]*np.float32([200,214,120])+np.float32([20,17,12])
        # brain glued to the head
        z=W/w; cy=max(cy,H/2/z+2); th=np.deg2rad(33); L=960/900.; A=np.float32([[np.cos(th)*L,-np.sin(th)*L],[np.sin(th)*L,np.cos(th)*L]]); o=np.array([3330,800])-A@np.array([470,400]); A2=M3[:,:2]@A; o2=M3[:,:2]@o+M3[:,2]; N=np.float32(np.hstack([A2*z,((o2-[cx,cy])*z+[W/2,H/2])[:,None]]))
        ce=cv2.warpAffine(B['m'],N,(W,H)); bv=cv2.warpAffine(B['v'],N,(W,H),flags=cv2.INTER_LINEAR); ba=cv2.warpAffine(B['a'],N,(W,H)); ba=np.maximum(ce,ba*(1-push)); stm=ce[...,None]
        if bg is None: cp=cv2.VideoCapture(f'{W0}/A19.mp4'); bg=cp.read()[1]
        q=.50+.50*push; stv=cv2.warpAffine(bg,np.float32([[q,0,(1-q)*540],[0,q,(1-q)*900]]),(W,H),borderMode=cv2.BORDER_REFLECT).astype(np.float32); on=sm(49.05,49.6,t); fold=bv[...,None]*np.float32([222,236,142])
        inside=fold*(.95-.50*on*stm)*(1-push**.7)+stm*(stv*(on*1.25)*(1-push)+stv*push); glow=cv2.resize(cv2.GaussianBlur(cv2.resize(ba,(270,480)),(0,0),14),(W,H)); x=x*(1-.45*glow[...,None])+glow[...,None]*np.float32([46,50,26])*(1-push); x=x*(1-ba[...,None])+inside*ba[...,None]
        k_=sm(49.86,50.10,t); x=x*(1-k_)+stv*k_
        line=-60+(W+160)*sm(48.62,49.30,t); m=np.clip((line-xx)/3+.5,0,1)[...,None]; out=real*(1-m)+x*m; d=(xx-line)[...,None]; out=out+np.exp(-(d/5)**2)*np.float32([219,232,134])*1.1+np.exp(-np.abs(d)/38)*np.float32([110,116,60])*.5; return np.clip(out,0,255).astype(np.uint8)
    if k=='R20':
        w=1800; z=W/w; y0=H-2160*z; e=1-(lambda q:1-(1-q)**3)(np.clip((t-53.78)/.62,0,1)); M=np.float32([[z,0,W/2-1520*z+60*e],[0,z,y0+10+1330*e]])
        fs=cv2.GaussianBlur(f,(0,0),.8); c=cv2.warpAffine(fs,M,(W,H),flags=cv2.INTER_AREA,borderValue=(0,0,0)); inb=cv2.warpAffine(np.ones(f.shape[:2],np.uint8)*255,M,(W,H)).astype(np.float32)/255
        b_,g_,r_=[q.astype(np.float32) for q in cv2.split(c)]; gk=np.clip((g_-np.maximum(r_,b_)-14)/48,0,1); al=(1-gk)*inb; bk=blue(c); c2=SC.despill(c)
        if k not in QS:                                    # corners of the blue screen on the source frames, smoothed
            ss=Src(n); L=[]
            for i in range(int((b-a)*30)+2): fr=ss.at(t0+i/30); sml=cv2.resize(fr,(1920,1080),interpolation=cv2.INTER_AREA); L.append(SC.corners(blue(sml))*2)
            QS[k]=SC.smooth(np.array(L),1.2)
        q=QS[k][min(len(QS[k])-1,int(round((t-a)*30)))]@M[:,:2].T+M[:,2]
        x=(c2.astype(np.float32)/255)**2.2; l=x@np.float32([.07,.72,.21]); x=(l[...,None]*.25+x*.75)*np.float32([.62,.60,.70])*.62; rim=np.clip(cv2.GaussianBlur(al,(0,0),14)-.0,0,1); rm=al*np.clip(1-cv2.GaussianBlur(al,(0,0),16),0,1)*2; x=x+rm[...,None]*np.float32([.10,.20,.34])*(l[...,None]*1.5+.2); hand=np.clip(x,0,1)**(1/2.2)*255
        if bg is None or not isinstance(bg,cv2.VideoCapture): bg=cv2.VideoCapture(f'{W0}/A19.mp4')
        bg.set(1,int(round((t-50.3)*30))); ok,bf=bg.read(); d=16*sm(53.8,54.25,t)+.01; bf=cv2.resize(cv2.GaussianBlur(cv2.resize(bf,(540,960),interpolation=cv2.INTER_AREA),(0,0),d/2),(W,H)).astype(np.float32); out=hand*al[...,None]+bf*(1-al[...,None])
        return SC.put(np.clip(out,0,255).astype(np.uint8),np.float32(q),ui(t),bk*inb,glow=.30,gain=1.0)
if __name__=='__main__':
    for k in (SP if which=='all' else which.split(',')):
        a,b=SP[k]; T=[t for t in st if a<=t<b] if st else np.arange(int(round(a*30)),int(np.ceil(b*30))+1)/30
        if st:
            for t in T: cv2.imwrite(f'{W0}/pp_{k}_{t:05.2f}.jpg',frame(k,t))
            continue
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','11','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/{k}.mp4'],stdin=subprocess.PIPE)
        for t in T: p.stdin.write(frame(k,max(t,a)).tobytes())
        p.stdin.close(); p.wait(); print(k,len(T),flush=True)
