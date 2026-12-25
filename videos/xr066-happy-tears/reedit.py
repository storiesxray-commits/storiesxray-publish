"""Second edit of xr066 (owner 25/12/2026: "que no parezca una serie de videos de banco pegados uno atras del otro").
One world: the memory opens out of the light in Mia's chest and shrinks into the drop; shout and hug share one moving frame and become the two drops;
the faces of the experiment live in the light of its table; the woman of the opening comes back at the end, now understood.
python reedit.py <work> <A,B,C,D1,D2,E,F1,F3|all> [--stills t,..]   -> <work>/seg/<id>.mp4 (60 fps, no captions, no vignette: the composition adds them)"""
import sys,os,cv2,subprocess,numpy as np
H0=os.path.dirname(os.path.abspath(__file__)); W0=sys.argv[1]; A_=sys.argv[:]; sys.argv=['x',W0]
sys.path[:0]=[H0,H0+'/../../engine/flesh']; import takes as K,smooth
W,H,FPS=1080,1920,60; YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
sm=lambda a,b,t:(lambda u:float(u*u*(3-2*u)))(np.clip((t-a)/(b-a),0,1)); eio=lambda u:float(np.clip(u,0,1)**3*(6*np.clip(u,0,1)**2-15*np.clip(u,0,1)+10))
SPAN=dict(A=(9.3,13.05),B=(23.15,27.95),C=(34.6,37.6),D1=(42.0,43.4),D2=(49.8,51.5),E=(67.1,69.5),F1=(75.0,77.65),F3=(92.7,97.72))
N={k:int(round(b*FPS))-int(round(a*FPS)) for k,(a,b) in SPAN.items()}
MD,CRY,GM,TN,CP=K.MD,K.CRY,K.GM,K.TN,'couple-meeting-up-and-hugging-mewimlp43p'
def src(c,s,n,rev=False):                                          # n frames at 60 from second s of the original, natural speed
    cap=cv2.VideoCapture(f'{W0}/{c}.mp4'); m=int(np.ceil(n*24/FPS))+2; cap.set(1,max(0,int(round(s*24)))); L=[]
    for _ in range(m):
        ok,f=cap.read(); L.append(f if ok else L[-1])
        if ok and f.shape[0]>1100 and c!=CRY: L[-1]=cv2.resize(f,(1920,1080),interpolation=cv2.INTER_AREA)
    return smooth.resample(iter(L[::-1] if rev else L),24,FPS,n)
def fit(f,cx,z,l,w=W,h=H,cy=540,sh=.5):                            # window centred on cx of the 1080p original, z = zoom, into w x h
    k=f.shape[0]/1080; hh=1080/z; ww=hh*w/h; cx=min(max(cx,ww/2),1920-ww/2); cy=min(max(cy,hh/2),1080-hh/2); s=h/hh
    g=cv2.warpAffine(f,np.float32([[s/k,0,w/2-cx*s],[0,s/k,h/2-cy*s]]),(w,h),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); q=cv2.GaussianBlur(g,(0,0),2.4); return cv2.LUT(cv2.addWeighted(g,1+sh,q,-sh,0),l)
def mixm(a,b,m): m=m[...,None] if m.ndim==2 else m; return np.uint8(np.clip(a*(1-m)+b*m,0,255))
def scr(a,col,m): return np.uint8(255-(255-a.astype(np.float32))*(1-np.clip(m[...,None]*np.float32(col),0,1)))
GOLD=(.27,.66,1.)
d2=np.sqrt(((XX-540)/540)**2+((YY-883)/1037)**2)/np.sqrt(2); vg=np.clip((d2-.58)/.42,0,1)*.38; fy=np.clip((YY-1060)/860,0,1); ft=np.where(fy<.42,fy/.42*.52,.52+(fy-.42)/.58*.08)
def last(t,foot):                                                  # a frame of the finished picture without its vignette and foot shade, so they are not applied twice
    p=f'{W0}/fin_{t:.3f}.png'
    if not os.path.exists(p): subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.3f}','-i',f'{W0}/v1.mp4','-frames:v','1',p],check=True)
    f=cv2.imread(p).astype(np.float32); a=(ft*foot)[...,None]; return np.uint8(np.clip(((f/(1-vg)[...,None])-np.float32([9,5,3])*a)/(1-a),0,255))
def tear(cx,cy,r,top,z=1.,ox=540.,oy=960.):                        # drop silhouette: ball + shoulder that thins into the neck, after a camera zoom z about (ox,oy)
    cx,cy=ox+(cx-ox)*z,oy+(cy-oy)*z; r*=z; top=oy+(top-oy)*z; dy=YY-cy; k=np.clip(-dy/max(1,(cy-top)),0,1); R=np.where(dy>0,np.sqrt(np.maximum(r*r-dy*dy,0)),r*(.17+.83*np.maximum(1-k**1.92,0)**1.85)); d=R-np.abs(XX-cx); d=np.where((YY>cy+r)|(YY<top),-50,d); return d/max(z,1.)
def into(pic,still,u,cx,cy,r,top,s1):                              # the camera backs out of the picture until it hangs in the drop
    e=eio(u); z=3.6**(1-e); M=np.float32([[z,0,cx-cx*z],[0,z,cy-cy*z]]); bg=cv2.warpAffine(still,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    s=1+(s1-1)*e; dx=540+(cx-540)*e; dyy=960+(cy-40-960)*e; p=cv2.warpAffine(pic,np.float32([[s,0,dx-540*s],[0,s,dyy-960*s]]),(W,H),flags=cv2.INTER_AREA if s<.8 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    d=tear(cx,cy,r,top,z,cx,cy); rim=np.exp(-(np.clip(d,0,None)/26)**2)*min(1,u*3); p=np.uint8(p*(1-.72*rim[...,None])); p=scr(p,(.95,.95,.9),np.exp(-((d-10)/4.5)**2)*.30*(XX<cx)*min(1,u*3)*(np.abs(YY-cy)<r*z*.8))
    a=np.clip(d/2.5,0,1)*(1-sm(.80,1.,u)); return mixm(bg,p,a.astype(np.float32))
def A():                                                            # "People were asked to remember a happy moment that made them cry."
    n=N['A']; a,b=SPAN['A']; old=last(9.28,.8); st=cv2.imread(f'{W0}/dr_s08_01.jpg'); l=K.lut(.98,.18)
    for i,f in enumerate(src(CP,17.8-(b-a),n)):
        t=a+i/FPS; g=fit(f,1095+79*sm(10.2,12.4,t),1.05-.05*sm(a,12.3,t),l)
        if t<a+.75:                                                 # an iris of gold light opens where her joy was
            u=sm(a-.06,a+.72,t); R=60+1750*u**1.5; d=np.hypot(XX-(390+150*u),YY-(1165-205*u)); m=np.clip((R-d)/(30+90*u),0,1).astype(np.float32); o=cv2.warpAffine(old,np.float32([[1+.22*u,0,-390*.22*u],[0,1+.22*u,-1165*.22*u]]),(W,H)); g=mixm(o,g,m); g=scr(g,GOLD,np.exp(-((d-R)/(55+90*u))**2)*(.95-.55*u))
        g=scr(g,GOLD,np.float32(.16*(1-sm(10.2,12.,t))*np.clip(np.hypot((XX-540)/540,(YY-960)/960)-.5,0,1)))   # memory: light at the borders
        yield t,(into(g,st,(t-12.25)/.8,532,1005,335,412,.66) if t>12.25 else g)
HX=np.float64([1282,1199,1139,1067,1133,1300,1449,1318]); HX=np.convolve(np.pad(HX,1,'edge'),[.15,.7,.15],'valid')+45   # where her head is, so the narrow half never loses it
def B():                                                            # "Some people yell. Some people cry." "But it's the same joy?"
    n=N['B']; a,b=SPAN['B']; old=last(23.13,.8); st=cv2.imread(f'{W0}/dr_s14_01.jpg'); l1=K.lut(1.12,0); l2=K.lut(1.25,0)
    for i,(f,h) in enumerate(zip(src(GM,9.05,n),src(MD,7.0-(b-24.35)-(24.35-a),n))):
        t=a+i/FPS; s=eio((t-24.27)/.62); wl=int(round(1080-540*s)); cxl=float(np.interp(9.05+t-a,[8.5,9.25,10,10.75,11.5,12.25,13,13.75],HX))
        o=np.zeros((H,W,3),np.uint8); L=fit(f,cxl,1.02+.05*sm(a,b,t),l1,max(wl,540)); o[:,:L.shape[1]]=L
        if s>0: R_=fit(h,float(np.interp(t,[24.3,25.6,27,28],[1040,985,945,960])),1.10+.05*sm(24.3,b,t),l2,540); x0=wl; o[:,x0:]=R_[:,:W-x0]
        gl=.42*sm(25.9,26.7,t)*(.88+.12*np.sin((t-26)*2*np.pi*1.1))  # the same light, in both, on "the same joy"
        if gl>0:
            m=(np.exp(-(((XX-270)/210)**2+((YY-1130)/330)**2))+np.exp(-(((XX-810)/210)**2+((YY-1190)/330)**2)))*gl; o=scr(o,GOLD,m)
        if s>.01: o=scr(o,(.85,.93,.6),np.exp(-((XX-wl)/3.)**2)*.9*(1-sm(27.0,27.2,t))+np.exp(-((XX-wl)/26.)**2)*.25*(1-sm(27.0,27.2,t)))
        if t>27.0:
            u=(t-27.0)/.95; e=eio(u); z=3.2**(1-e); bg=cv2.warpAffine(st,np.float32([[z,0,540-540*z],[0,z,950-950*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT); al=1-sm(.82,1.,u)
            for x0,(cx,cy,r,top) in ((0,(274,1010,232,640)),(540,(802,975,232,596))):
                p=o[:,x0:x0+540]; s1=1-.10*e; px,py=x0+270+(cx-x0-270)*e,960+(cy-960-30)*e
                q=cv2.warpAffine(p,np.float32([[s1,0,px-270*s1],[0,s1,py-960*s1]]),(W,H),borderMode=cv2.BORDER_REFLECT); d=tear(px,cy,r*(1+2.6*(1-e)),top-900*(1-e)); side=np.clip(((540-XX) if x0==0 else (XX-540))+1+900*sm(.25,.5,u),0,1)
                rim=np.exp(-(np.clip(d,0,None)/22)**2)*min(1,u*2.5); q=np.uint8(q*(1-.7*rim[...,None])); bg=mixm(bg,q,(np.clip(d/2.5,0,1)*side*al).astype(np.float32))
            o=bg
        if t<a+.42:                                                 # the light in her chest splits: the frame opens from her face
            u=sm(a-.04,a+.40,t); d=np.abs(XX-540)-900*u**1.6; m=np.clip(-d/40,0,1).astype(np.float32); o=mixm(old,o,m); o=scr(o,GOLD,np.exp(-(d/46)**2)*(.9-.6*u))
        yield t,o
def slide(old,new,u,up=True):                                       # one camera move over the same table, with real motion blur
    e=eio(u); S=np.zeros((H,W,3),np.float32); k=9
    for j in range(k):
        q=eio(u+(j/(k-1)-.5)*.055); y=int(round(q*H)); fr=np.vstack([old,new])[y:y+H] if up else np.vstack([new,old])[H-y:2*H-y]; S+=fr
    return np.uint8(S/k)
def silver(g,k):                                                    # the light of the table: cold white, from below
    y=cv2.cvtColor(g,cv2.COLOR_BGR2GRAY).astype(np.float32)[...,None]*np.float32([1.03,1.0,.95]); return np.uint8(np.clip(g*(1-k)+y*k,0,255))
from scipy.interpolate import PchipInterpolator as PI_
PC=PI_([34.5,35.3,35.8,36.1,36.4,36.7,37.0,37.3,37.7],[1010,1005,950,840,765,715,745,790,820])   # the camera stays on her
def C():                                                            # "of tennis players, right after real wins."
    n=N['C']; a,b=SPAN['C']; old=last(34.583,0); nx=last(37.617,0); l=K.lut(1.0,.1)
    for i,f in enumerate(src(TN,6.9,n)):
        t=a+i/FPS; g=fit(f,float(PC(t)),1.18+.06*sm(a,b,t),l,cy=470); g=silver(g,.80-.45*sm(35.6,36.8,t)+.45*sm(37.0,37.5,t))
        if t<a+.40: g=slide(old,g,(t-a+.03)/.43)
        if t>b-.36: g=slide(g,nx,(t-b+.36)/.36)
        yield t,g
def D(k,c,s,cx0,cx1,z,ex,cy):                                       # the two groups: faces lit by the table they look at
    n=N[k]; a,b=SPAN[k]; l=K.lut(ex,0); lit=np.clip((YY-250)/1300,0,1)*.55+.55
    for i,f in enumerate(src(c,s,n)):
        t=a+i/FPS; g=silver(fit(f,cx0+(cx1-cx0)*sm(a,b,t),z+.07*sm(a,b,t),l,cy=cy),.86).astype(np.float32)
        on=.04+.96*sm(a,a+.26,t)*(1-.95*sm(b-.14,b,t)); rise=np.clip((YY-(1920-3000*sm(a,a+.34,t)))/700,0,1)
        g=255*np.power(g/255,1.12)*(lit*on*rise)[...,None]*np.float32([1.05,1.02,.97]); yield t,np.uint8(np.clip(g,0,255))
def E():                                                            # "So the yell says, keep going." he points, the camera goes where he points
    n=N['E']; a,b=SPAN['E']; nx=cv2.imread(f'{W0}/dr_s27_01.jpg'); l=K.lut(1.12,0)
    for i,f in enumerate(src(GM,11.75,n)):
        t=a+i/FPS; g=fit(f,770-65*sm(67.5,68.7,t),1.0+.03*sm(a,b,t),l)
        if t>b-.40:
            u=(t-b+.40)/.40; S=np.zeros((H,W,3),np.float32); pan=np.hstack([nx,g])
            for j in range(13): x=int(round((1-eio(u+(j/12-.5)*.075))*W)); S+=pan[:,x:x+W]
            g=np.uint8(S/13)
        yield t,g
def F1():                                                           # "every time my family comes home.": she comes back into the arms
    n=N['F1']; l=K.lut(1.22,0)
    for i,f in enumerate(src(MD,11.55,n,True)):
        t=75.0+i/FPS; u=i/(n-1); cx=float(np.interp(u,[0,.22,.45,.62,1],[1475,1430,1300,1205,1160])); L=1; yield t,fit(f,cx,1.02+.05*u,l)
def F3():                                                           # "But if someone cries on their best day, you may not need to ask what's wrong."
    n=N['F3']; a,b=SPAN['F3']; c=95.2; lc=K.lut(1.95,.2); l=K.lut(1.25,0); st=cv2.imread(f'{W0}/dr_s36_01.jpg'); n1=int(round((c+.30-a)*FPS)); n2=n-int(round((c-.10-a)*FPS))
    I1=src(CRY,14.6,n1); I2=src(MD,9.1,n2); j=0
    for i in range(n):
        t=a+i/FPS; g=None
        if i<n1:
            f=K.clean(next(I1)); g=K.warm(fit(f,775-20*sm(a,c,t),1.0+.06*sm(a,c,t),lc,sh=.35)); g=scr(g,GOLD,np.exp(-(((XX-560)/520)**2+((YY-1900)/430)**2))*.55*sm(a+.5,c-.3,t))
        if i>=n-n2:
            h=fit(next(I2),1165-10*sm(c,b,t),1.12-.10*sm(c,97.2,t),l); h=scr(h,GOLD,np.exp(-(((XX-560)/420)**2+((YY-1250)/420)**2))*.30*sm(95.6,96.6,t)); q=sm(c-.10,c+.29,t)
            d=np.clip((q*2600-(1920-YY)-90*np.sin(XX/210.))/420,0,1).astype(np.float32); g=h if g is None else scr(mixm(g,h,d),GOLD,4*d*(1-d)*.45)   # the gold rises and carries one into the other
        yield t,(into(g,st,(t-96.92)/.8,540,1005,352,404,.70) if t>96.92 else g)
ALL=dict(A=A,B=B,C=C,D1=lambda:D('D1','close-up-of-a-man-free-stock-video-footage-or-coverr-0vuzhg9k3c',4.0,880,900,1.0,1.15,540),D2=lambda:D('D2','girl-studying-in-the-cafe-nk0z12z0vq',7.0,1104,1114,1.25,1.2,500),E=E,F1=F1,F3=F3)
if __name__=='__main__':
    st=[float(x) for x in A_[A_.index('--stills')+1].split(',')] if '--stills' in A_ else None; os.makedirs(f'{W0}/seg',exist_ok=True)
    for k in (ALL if A_[2]=='all' else A_[2].split(',')):
        w=None if st else subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -c:v libx264 -crf 11 -preset veryfast -g 15 -pix_fmt yuv420p -vf scale=out_color_matrix=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {W0}/seg/{k}.mp4'.split(),stdin=subprocess.PIPE); c=0
        for t,g in ALL[k]():
            if st:
                if any(abs(t-x)<.5/FPS for x in st): cv2.imwrite(f'{W0}/seg/{k}_{t:07.3f}.jpg',g)
            else: w.stdin.write(g.tobytes())
            c+=1
        if w: w.stdin.close(); w.wait()
        print(k,c,N[k],flush=True)
