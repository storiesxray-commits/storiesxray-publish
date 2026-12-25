"""xr066 V3: the experiment, on her bed, voted by the paper hearts of her daughter's poster (68 of 73 and 67 of 74, the real counts). Stage: engine/bed.
python xbed.py <work> <out dir> [--stills t,..] [--h 1280] [--spp 8]   27.2-55.4 s"""
import sys,os,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
W0,OD=sys.argv[1:3]; opt=lambda k,d:type(d)(sys.argv[sys.argv.index(k)+1]) if k in sys.argv else d; h=opt('--h',1280); w=h*9//16; spp=opt('--spp',8); H0=os.path.dirname(os.path.abspath(__file__)); N=1792; SZ=8.; rng=np.random.default_rng(12)
sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1)); sg=lambda a,b,t:(lambda u:u**3*(6*u*u-15*u+10))(np.clip((t-a)/(b-a),0,1))
PX=[(-.49,.30),(.49,.30)]; PW=.80
def noise(n,s): g=rng.normal(0,1,(n+3,n+3)).astype(np.float32); return cv2.resize(g,(N,N),interpolation=cv2.INTER_CUBIC)*s
def cloth():
    y,x=np.mgrid[0:N,0:N].astype(np.float32); x=x/N*SZ-4; y=y/N*SZ-3; q=noise(5,.10)+noise(11,.035); z=np.zeros_like(x)
    for cx,cy,a,l,wd,am in ((-1.5,1.9,.5,2.2,.16,.13),(-.9,2.3,.35,2.6,.11,.10),(1.3,2.0,-.6,2.4,.15,.13),(.2,2.7,.1,3.,.18,.15),(-1.7,-.8,1.1,1.7,.12,.09),(1.8,-.6,-1.2,1.9,.14,.10),(.6,-1.5,.2,2.2,.12,.07),(-.7,-1.25,-.3,1.8,.09,.05),(1.65,.9,1.45,1.6,.09,.06),(-1.72,.6,1.7,1.5,.09,.06)):
        c,s=np.cos(a),np.sin(a); u=(x-cx)*c+(y-cy)*s+.10*np.sin(((x-cx)*-s+(y-cy)*c)*3+cx); v=-(x-cx)*s+(y-cy)*c+.22*np.sin(u*1.7+cy); z+=am*np.exp(-(v/wd)**2)*np.exp(-(u/l)**4)*(1+.4*np.sin(u*2.3))
    flat=1-np.exp(-(np.maximum(np.abs(x)-1.15,0)/.35)**2-(np.maximum(np.abs(y-.1)-1.15,0)/.38)**2); z=(z+q)*(.10+.90*flat); m=np.zeros((N,N),np.uint8); P=Image.fromarray(m); d=ImageDraw.Draw(P); f=ImageFont.truetype(H0+'/../../assets/fonts/SpaceGrotesk-700.ttf',int(.40/SZ*N))
    for s,(cx,_) in zip(('93%','91%'),PX):
        L=d.textlength(s,font=f); d.text(((cx+4)/SZ*N-L/2,0),s,font=f,fill=255)
    a=np.array(P); a=a[:int(.62/SZ*N)][::-1]; st=np.zeros((N,N),np.float32); y0=int((.90+3)/SZ*N); st[y0:y0+len(a)]=a/255.; st=cv2.GaussianBlur(st,(0,0),1.1); z=z+cv2.GaussianBlur(st,(0,0),1.6)*.0; return np.stack([z,st],-1).astype(np.float32)
CL=cloth()
def hz(x,y):
    i=np.clip((np.asarray(x)+4)/SZ*N,0,N-1).astype(int); j=np.clip((np.asarray(y)+3)/SZ*N,0,N-1).astype(int); return CL[j,i,0]
def photos():
    def quad(t,y0,y1):
        c=cv2.VideoCapture(f'{W0}/v1.mp4'); c.set(0,t*1000); g=c.read()[1]; m=np.uint8((g.min(2)>120)*255); m[:y0]=0; m[y1:]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9))); k=max(cv2.findContours(m,0,2)[0],key=cv2.contourArea); q=cv2.convexHull(k).reshape(-1,2); a,b=q.sum(1),q[:,0]-q[:,1]; Q=np.float32([q[a.argmin()],q[b.argmax()],q[a.argmax()],q[b.argmin()]])+np.float32([[7,7],[-7,7],[-7,-7],[7,-7]]); return cv2.warpPerspective(g,cv2.getPerspectiveTransform(Q,np.float32([[0,0],[1200,0],[1200,1200],[0,1200]])),(1200,1200),flags=cv2.INTER_CUBIC)
    o=[]
    for a in ((49.3,560,1190),(64.3,560,1250)):
        p=quad(*a); y=cv2.GaussianBlur(p,(0,0),5).min(2).astype(np.float32); k=1/(1+np.exp((y-84)/5)); yy,xx=np.mgrid[0:1200,0:1200]/1200.; bg=.60-.24*np.hypot(xx-.42,yy-.4)+.05*np.exp(-((yy-.80)/.012)**2)*-1; lum=(bg*(1-k)+.035*k)[...,None]*np.float32([.90,.98,1.04]); lum+=rng.normal(0,.012,lum.shape[:2])[...,None]; lum+=np.exp(-np.hypot(xx-.98,yy-.06)*3)[...,None]*np.float32([.05,.16,.30])*.55   # warm light leak, like instant film
        c=np.full((760,660,3),(222,234,238),np.uint8).astype(np.float32); im=cv2.resize(np.clip(lum,0,1)*255,(600,600),interpolation=cv2.INTER_AREA); c[30:630,30:630]=im; c+=cv2.GaussianBlur(rng.normal(0,5,(760,660)).astype(np.float32),(0,0),1.2)[...,None]; o.append(np.uint8(np.clip(c,0,255)))
    return np.stack(o)
n1,n2=73,74; M=n2; J=rng.uniform(0,1,(M,8)); size=.074+.022*J[:,0]
def fillin(poly,n):                                               # n points spread evenly inside a shape
    q=[]; 
    while len(q)<1500:
        p=rng.uniform(poly.min(0),poly.max(0)); 
        if cv2.pointPolygonTest(np.float32(poly).reshape(-1,1,2),(float(p[0]),float(p[1])),False)>=0: q.append(p)
    q=np.array(q); c=q[:n].copy()
    for _ in range(40):
        a=((q[:,None]-c[None])**2).sum(2).argmin(1); c=np.array([q[a==i].mean(0) if (a==i).any() else c[i] for i in range(n)])
    return c
PLAY=fillin(np.array([[-.50,-.38],[.62,-.98],[-.50,-1.58]]),n1); PAUSE=np.vstack([fillin(np.array([[-.56,-.42],[-.16,-.42],[-.16,-1.56],[-.56,-1.56]]),n2//2),fillin(np.array([[.16,-.42],[.56,-.42],[.56,-1.56],[.16,-1.56]]),n2-n2//2)])
def ring(cx,cy,n):                                                # wreath round the chosen photo, two loose rows
    o=[]
    for hw,hh,k in ((.475,.535,32),(.565,.635,n-32)):
        per=4*(hw+hh)
        for j in range(k):
            s=(j+.5*(hw>.6))/k*per; a,b=2*hw,2*hh
            if s<a: p=(-hw+s,hh)
            elif s<a+b: p=(hw,hh-(s-a))
            elif s<2*a+b: p=(hw-(s-a-b),-hh)
            else: p=(-hw,-hh+(s-2*a-b))
            o.append(p)
    return np.array(o)+[cx,cy]+rng.normal(0,.010,(n,2))
def few(cx,n): return np.array([[cx+(i-(n-1)/2)*.115,-.30+.02*(-1)**i] for i in range(n)])
D1=np.vstack([ring(*PX[0],68),few(PX[1][0],5)]); D2=np.vstack([ring(*PX[1],67),few(PX[0][0],7)])
def match(a,b):                                                   # short, untangled paths
    from scipy.optimize import linear_sum_assignment as l; return b[l(((a[:,None]-b[None])**2).sum(2))[1]]
D1=match(PLAY,D1); D2=match(PAUSE,D2)
GO,HIT1,PAU,STILL,HIT2=41.45,43.55,49.25,50.95,52.15   # signs are complete exactly on the words GO and pause
def hearts(t):
    first=t<45.95; n=n1 if first else n2; t0=37.55 if first else 46.05; o=[]; S,D=(PLAY,D1) if first else (PAUSE,D2); hit=HIT1 if first else HIT2
    ft=t if first or t<STILL else (STILL+.10*(1-np.exp(-(t-STILL)/.10)) if t<HIT2 else t)                                         # stop, and be still: time itself brakes
    for j in range(n):
        a=J[j]; sc=size[j]; x0,y0=-1.25+2.5*a[1],-1.75+1.5*a[2]; dl=a[3]*1.5; u=np.clip((t-t0-dl)/1.25,0,1); gx,gy=x0,y0; z=0; tilt=.10+.18*a[4]; td=6.28*a[5]; yaw=(a[6]-.5)*1.5; 
        if u<=0: o.append([x0,y0,30,0,0,0,sc,.2]); continue
        if u<1: f=(1-u)**1.15; z=2.9*f; gx+=.34*f*np.sin(7*u+6*a[7]); gy+=.30*f*np.cos(6*u+5*a[7]); tilt+=1.5*f*np.sin(9*u+a[4]*6); yaw+=2.6*f*np.sin(4*u+a[5]*5)     # a paper heart flutters down
        sy=GO-1.20 if first else PAU-1.25; k=sg(sy+a[3]*.40,sy+.80+a[3]*.40,t)                                                              # they gather into the sign
        if k>0: gx,gy=gx+(S[j][0]-gx)*k,gy+(S[j][1]-gy)*k; z+=.26*np.sin(np.pi*k)*(.6+a[7]); yaw*=1-k; tilt=tilt*(1-k)+.05*k+.5*np.sin(np.pi*k)*(a[4]-.3)
        if first and t>GO+.45: q=sm(GO+.02,GO+.10,t)*(1-sm(HIT1-.25,HIT1,t)); b=abs(np.sin((t-GO)*8.5+S[j][0]*5)); z+=q*(.16*np.exp(-(t-GO)*2.2)+.035)*b; tilt+=.10*q*np.sin((t-GO)*8.5+j)     # GO: they cannot keep still
        if not first and t>PAU+.80:
            s1=PAU+.80; r=sm(s1+.25*a[3],STILL+.28,ft); up=(.30+1.35*a[7]); z+=up*r; tilt+=r*(1.25*(a[4]-.2)); yaw+=r*2.2*(a[6]-.5); td+=r*1.5; gx+=r*.30*(a[1]-.5); gy+=r*.32*(a[2]-.5)
            if t>STILL: z+=.010*np.sin(t*1.3+j)*r
        v=sg(hit+a[3]*.42,hit+.80+a[3]*.42,t)
        if v>0: gx,gy=gx+(D[j][0]-gx)*v,gy+(D[j][1]-gy)*v; z=z*(1-v)+(.50+.35*a[7])*np.sin(np.pi*min(1,v*1.02))*(v<1)*(1-.4*v); tilt=tilt*(1-v)+.12*v+.9*np.sin(np.pi*v)*(a[4]-.4); yaw=yaw*(1-v)+((a[6]-.5)*.7)*v
        o.append([gx,gy,float(hz(gx,gy))+.016+.10*sc*abs(np.sin(tilt))+z,yaw,tilt,td,sc,.16+.22*a[7]])
    lv=sm(45.55,46.0,t) if first else 0                                                                                               # the first vote is blown away
    if lv>0:
        for j,q in enumerate(o): e=np.clip((t-45.45-.18*J[j,3])/.5,0,1)**2; q[0]-=e*(2.6+J[j,1]); q[2]+=e*(.7+J[j,7]); q[4]+=e*5; q[3]+=e*3
    return o
def photo(i,t):
    t0=28.55+.72*i; e=np.clip((t-t0)/.62,0,1); f=(1-e)**1.25; x,y=PX[i]; an=(.075,-.055)[i]; b=np.exp(-max(0,t-t0-.62)*9)*np.sin(max(0,t-t0-.62)*30)*.035 if e>=1 else 0
    if t<t0: return [0,0,40,0,0,0,PW,0]
    pick=(sm(32.9,33.5,t)-sm(34.7,35.2,t)) if i==0 else (sm(35.3,35.8,t)-sm(37.0,37.5,t))                                               # each one lifts to be looked at
    return [x+(.5-1.*i)*f*.9,y-.55*f,.060+2.3*f+abs(b)+.16*pick,an+f*(1.5-3*i),f*1.0+b+.30*pick,.15+.0*i,PW,.035+.10*f]
K=[(27.2,(-.25,-2.9,3.1),(0,.25,0),.80,.055),(28.5,(-.10,-2.75,3.0),(0,.10,0),.80,.05),(31.9,(.12,-2.35,2.75),(0,.12,0),.80,.05),(33.6,(-.60,-.98,1.32),(-.49,.33,.12),.74,.035),(34.8,(-.42,-.93,1.28),(-.49,.33,.12),.74,.035),(36.1,(.42,-.95,1.30),(.49,.33,.12),.74,.035),(37.1,(.58,-.93,1.32),(.49,.33,.12),.74,.035),
 (38.8,(.10,-3.05,2.85),(0,-.32,0),.82,.045),(41.3,(0,-2.95,3.05),(0,-.36,0),.82,.035),(43.5,(-.10,-2.70,3.05),(0,-.36,0),.82,.03),(44.9,(-.24,-2.0,2.72),(-.17,.36,0),.80,.03),(45.9,(-.20,-1.95,2.70),(-.14,.34,0),.80,.03),
 (47.4,(.10,-3.0,2.80),(0,-.32,0),.82,.045),(49.2,(.0,-2.95,3.05),(0,-.36,0),.82,.035),(49.95,(-.02,-2.92,2.98),(0,-.36,.02),.82,.035),(50.9,(.15,-2.75,2.25),(0,-.30,.28),.82,.03),(52.1,(1.35,-2.35,1.55),(.02,-.30,.50),.82,.03),(53.6,(.20,-2.55,2.85),(.03,.22,0),.80,.03),(55.4,(.12,-2.30,2.75),(.02,.26,0),.80,.03)]
from scipy.interpolate import PchipInterpolator as PI
KT=np.array([k[0] for k in K]); KV=np.array([[*k[1],*k[2],k[3],k[4]] for k in K]); CAM=PI(KT,KV)
def frame(t):
    dt=1/60; hd=np.zeros(32,np.float32); a,b=CAM(min(t,55.4)),CAM(min(t+dt,55.4)); H1=hearts(t) if t>37.5 else []; H2=hearts(t+dt) if t>37.5 else []
    if len(H1)!=len(H2): H2=H1
    foc=np.linalg.norm(a[3:6]-a[:3]); hd[:23]=[len(H1),*a[:6],*b[:6],a[6],foc,a[7],-.62+.030*(t-27.2),.86-.42*(sm(50.5,51.05,t)-sm(52.0,52.6,t)),.46,sm(43.6,44.7,t),sm(52.25,53.35,t),0,.52]
    P=[photo(0,t),photo(1,t)]; Q=[photo(0,t+dt),photo(1,t+dt)]; return hd.tobytes()+np.float32(P+H1).tobytes()+np.float32(Q+H2).tobytes()
def cold(g,k):
    if k<=0: return g
    f=g.astype(np.float32); y=f.mean(2,keepdims=True); red=np.clip((f[...,2]-np.maximum(f[...,0],f[...,1])*1.45)/45,0,1)[...,None]; return np.uint8(np.clip(f*(1-k*(1-red)*.8)+y*np.float32([1.10,1.04,.90])*k*(1-red)*.8,0,255))
y_,x_=np.mgrid[0:h,0:w]; VG_=(1-.42*np.clip(np.hypot((x_/w-.5)*1.05,(y_/h-.52)*1.35)-.34,0,1)**1.2*1.5)[...,None].astype(np.float32)
def post(g,t):
    f=g.astype(np.float32)*VG_; b=cv2.GaussianBlur(np.maximum(f-205,0),(0,0),14*h/1280); return cold(np.uint8(np.clip(f+b*.9,0,255)),.85*(sm(50.55,51.0,t)-sm(52.0,52.5,t)))
if __name__=='__main__':
    os.makedirs(OD,exist_ok=True); CL.tofile(f'{W0}/cloth.f32'); photos().tofile(f'{W0}/bedph.rgb'); st='--stills' in sys.argv; T=[float(x) for x in opt('--stills','').split(',')] if st else [i/30 for i in range(816,1662) if not os.path.exists(f'{OD}/{i:05d}.jpg')]
    p=subprocess.Popen([f'{W0}/bed',str(w),str(h),str(spp),f'{W0}/cloth.f32',f'{W0}/bedph.rgb'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    for t in T:
        p.stdin.write(frame(t)); p.stdin.flush(); g=post(np.frombuffer(p.stdout.read(3*w*h),np.uint8).reshape(h,w,3),t); cv2.imwrite(f'{OD}/s_{t:06.2f}.jpg' if st else f'{OD}/{round(t*30):05d}.jpg',g,[1,95])
    p.stdin.close()
