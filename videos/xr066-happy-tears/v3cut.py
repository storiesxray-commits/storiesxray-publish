"""xr066 V3, first full cut: one family, one house, and pause / rewind / play as the language of the film. python v3cut.py <work> <voice.wav> <out.mp4> [--stills t,..]"""
import sys,os,cv2,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
W0,WAV,OUT=sys.argv[1:4]; R=os.path.abspath(os.path.dirname(__file__)+'/../..'); W,H,FPS=1080,1920,30; T=json.load(open(R+'/out/xr066-happy-tears/timing.json')); DUR=T['total']; N=int(DUR*FPS)
sm=lambda a,b,t:(lambda u:float(u*u*(3-2*u)))(np.clip((t-a)/(b-a),0,1)); YY,XX=np.mgrid[0:H,0:W].astype(np.float32); rng=np.random.default_rng(5)
CL=dict(d='a-daughter-decorates-her-moms-room-with-balloons-xbh5flszqh',b='daughter-bringing-her-mom-breakfast-in-bed-3o4uulxvy6',m='mom-getting-breakfast-in-bed-from-her-daughter-hco8grntrt',s='zy-surprise',h='zz-hug',p='mother-drinking-coffee-in-bed-on-mothers-day-ben4nkgamr')
cap={k:cv2.VideoCapture(f'{W0}/fam/{v}.mp4') for k,v in CL.items()}; pos={}; mem={}
def raw(k,t):
    i=max(0,int(round(t*24)))
    if mem.get(k,(None,))[0]==i: return mem[k][1]
    if pos.get(k)!=i: cap[k].set(1,i)
    ok,f=cap[k].read(); pos[k]=i+1
    if not ok: return mem[k][1]
    if f.shape[0]!=1080: f=cv2.resize(f,(1920,1080),interpolation=cv2.INTER_AREA)
    mem[k]=(i,f); return f
X=np.arange(256)/255.
def lut(e,g=1.):
    x=np.clip(X*e,0,None); x=x/(1+np.maximum(x-.75,0)*.6); x=np.clip(x,0,1)**g; return np.uint8(np.clip(np.stack([x*.97,x*.99,x*1.02],-1)*255,0,255))[None]
def fit(f,cx,cy,z,l):
    h=1080/z; w=h*9/16; cx=min(max(cx,w/2),1920-w/2); cy=min(max(cy,h/2),1080-h/2); s=H/h; g=cv2.warpAffine(f,np.float32([[s,0,W/2-cx*s],[0,s,H/2-cy*s]]),(W,H),flags=cv2.INTER_CUBIC); q=cv2.GaussianBlur(g,(0,0),2.2); return cv2.LUT(cv2.addWeighted(g,1.45,q,-.45,0),l)
def scr(a,col,m): return np.uint8(np.clip(255-(255-a.astype(np.float32))*(1-np.clip(m[...,None]*np.float32(col),0,1)),0,255))
MINT=(.86,.91,.53); GOLD=(.27,.66,1.); BLUE=(1.,.6,.32); RED=(38,24,214)
def poly(P,w,upto=1.):
    m=np.zeros((H//2,W//2),np.uint8); n=max(2,int(len(P)*upto)); cv2.polylines(m,[np.int32(np.float32(P[:n])*8)],False,255,w,cv2.LINE_AA,4); a=cv2.GaussianBlur(m,(0,0),1).astype(np.float32)/255; b=cv2.GaussianBlur(m,(0,0),9).astype(np.float32)/255; return cv2.resize(np.clip(a+b*1.3,0,1.3),(W,H))
def bez(p0,p1,p2,p3,n=80): u=np.linspace(0,1,n)[:,None]; p0,p1,p2,p3=[np.float32(p) for p in(p0,p1,p2,p3)]; return (1-u)**3*p0+3*(1-u)**2*u*p1+3*(1-u)*u*u*p2+u**3*p3
def icon(img,kind,cx,cy,s,a):                                    # play, pause and rewind, soft white glass
    if a<=0: return img
    m=np.zeros((H,W),np.uint8)
    if kind=='pause': [cv2.rectangle(m,(int(cx+d*s-s*.2),int(cy-s*.62)),(int(cx+d*s+s*.2),int(cy+s*.62)),255,-1) for d in(-.38,.38)]
    if kind=='play': cv2.fillPoly(m,[np.int32([[cx-s*.42,cy-s*.62],[cx+s*.66,cy],[cx-s*.42,cy+s*.62]])],255,cv2.LINE_AA)
    if kind=='rew': [cv2.fillPoly(m,[np.int32([[cx+d+s*.42,cy-s*.5],[cx+d-s*.42,cy],[cx+d+s*.42,cy+s*.5]])],255,cv2.LINE_AA) for d in(-s*.45,s*.45)]
    q=cv2.GaussianBlur(m,(0,0),1.3).astype(np.float32)/255; sh=cv2.GaussianBlur(m,(0,0),22).astype(np.float32)/255; g=img*(1-.45*a*sh[...,None]); return np.uint8(np.clip(g*(1-q[...,None]*a*.95)+np.float32([250,255,252])*q[...,None]*a*.95,0,255))
def cold(g,k):                                                    # paused: the colour drains, except what is red
    if k<=0: return g
    f=g.astype(np.float32); y=f.mean(2,keepdims=True); red=np.clip((f[...,2]-np.maximum(f[...,0],f[...,1])*1.45)/45,0,1)[...,None]; c=y*np.float32([1.10,1.04,.90]); return np.uint8(np.clip(f*(1-k*(1-red)*.82)+c*k*(1-red)*.82,0,255))
def heart(s,ang):
    u=np.linspace(0,2*np.pi,60); x=16*np.sin(u)**3; y=-(13*np.cos(u)-5*np.cos(2*u)-2*np.cos(3*u)-np.cos(4*u)); c,q=np.cos(ang),np.sin(ang); return np.stack([(x*c-y*q),(x*q+y*c)],1)*s/17
def hearts(img,P,S_,A_,blur=0):                                   # cut-paper hearts, like the ones on her poster, each with its shadow
    sh=np.zeros((H,W),np.uint8); top=np.zeros((H,W),np.uint8)
    for (x,y,z),s,a in zip(P,S_,A_): h=heart(s*(1+z*.35),a); cv2.fillPoly(sh,[np.int32((h+[x+6+z*46,y+9+z*70])*16)],255,cv2.LINE_AA,4)
    img=np.uint8(img*(1-.42*cv2.GaussianBlur(sh,(0,0),6).astype(np.float32)[...,None]/255))
    for i,((x,y,z),s,a) in enumerate(zip(P,S_,A_)):
        h=heart(s*(1+z*.35),a); k=.86+.14*np.sin(i*2.1); cv2.fillPoly(img,[np.int32((h+[x,y])*16)],tuple(float(v*k) for v in RED),cv2.LINE_AA,4); cv2.polylines(img,[np.int32((h*.86+[x-1.5,y-2])*16)],True,(96,84,240),1,cv2.LINE_AA,4)
    return img
# ---- the two photos (our own anonymous silhouettes), as instant pictures on her bed
def plate(t,P): f=cv2.VideoCapture(f'{W0}/v1.mp4'); f.set(cv2.CAP_PROP_POS_MSEC,t*1000); g=f.read()[1]; A=cv2.getPerspectiveTransform(np.float32(P),np.float32([[0,0],[600,0],[600,600],[0,600]])); return cv2.warpPerspective(g,A,(600,600),flags=cv2.INTER_CUBIC)
def quad(t,y0,y1):
    f=cv2.VideoCapture(f'{W0}/v1.mp4'); f.set(cv2.CAP_PROP_POS_MSEC,t*1000); g=f.read()[1]; m=np.uint8((g.min(2)>120)*255); m[:y0]=0; m[y1:]=0; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9))); c=max(cv2.findContours(m,0,2)[0],key=cv2.contourArea); h=cv2.convexHull(c).reshape(-1,2); a,b=h.sum(1),h[:,0]-h[:,1]; return [h[a.argmin()],h[b.argmax()],h[a.argmax()],h[b.argmin()]]
def polaroid(p): c=np.full((760,660,3),(236,243,246),np.uint8); c[30:630,30:630]=p; return cv2.GaussianBlur(c,(0,0),.6)
PH=[polaroid(plate(49.3,quad(49.3,560,1190))),polaroid(plate(64.3,quad(64.3,560,1250)))]
def lay(img,c,cx,cy,w,ang,lift,lit=1.):
    h=w*760/660; q=np.float32([[-w/2,-h/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]]); q[:,1]*=.93; q[:2,0]*=.955; a=np.radians(ang); r=q@np.float32([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])*(1+lift*.35)+[cx,cy-lift*260]; A=cv2.getPerspectiveTransform(np.float32([[0,0],[660,0],[660,760],[0,760]]),np.float32(r)); g=cv2.warpPerspective(c,A,(W,H),flags=cv2.INTER_AREA); m=cv2.warpPerspective(np.full((760,660),255,np.uint8),A,(W,H)); s=cv2.warpAffine(m,np.float32([[1,0,14+lift*60],[0,1,20+lift*240]]),(W,H)); s=cv2.GaussianBlur(s,(0,0),10+lift*30).astype(np.float32)[...,None]/255; m=m.astype(np.float32)[...,None]/255; return np.uint8(np.clip(img*(1-.5*s*(1-m))*(1-m)+g*lit*np.float32([.93,.96,1.])*m,0,255))
n1,n2=73,74; g1=np.stack([rng.uniform(90,990,n2),rng.uniform(1180,1560,n2)],1)
def ring(cx,cy,n,rx,ry,k=0):
    o=[];i=0;lap=0
    while len(o)<n:
        per=2*((rx+lap*44)*2+(ry+lap*44)*2)/46; per=int(per/1); per=max(8,int(((rx+lap*44)*4+(ry+lap*44)*4)/50))
        for j in range(per):
            if len(o)>=n: break
            u=j/per*4; a,b=rx+lap*44,ry+lap*44; o.append([(-a+2*a*u,-b),(a,-b+2*b*(u-1)),(a-2*a*(u-2),b),(-a,b-2*b*(u-3))][int(u)])
        lap+=1
    return np.float32(o)+[cx,cy]+rng.uniform(-4,4,(n,2))
PX=[(296,800),(784,800)]; hs=rng.uniform(17,24,n2); ha=rng.uniform(-.5,.5,n2); order=rng.permutation(n2)
def dest(n,big,k): a=ring(*PX[big],k,216,244); b=ring(*PX[1-big],n-k,216,244)[::1]; b=np.float32([[PX[1-big][0]+(i-(n-k-1)/2)*54,PX[1-big][1]+318] for i in range(n-k)]); return np.vstack([a,b])
D1,D2=dest(n1,0,68),dest(n2,1,67); bedf=None
def table(t):                                                     # the experiment, on her bed, voted with the hearts of the poster
    global bedf
    if bedf is None: bedf=np.median([raw('b',x) for x in(6.0,6.3,6.6,6.9)],0).astype(np.uint8)
    u=(t-27.2)/28; g=fit(bedf,930+25*u,700,1.62+.10*u,lut(1.22)); z=1+.05*u
    fz=t if t<50.35 else 50.35 if t<52.2 else t                   # 'stop, and be still': the hearts stop in the air
    for i,(t0,an) in enumerate(((28.6,-4),(29.3,3))):
        l=1-sm(t0,t0+.55,t)
        if t>t0: lit=1+.10*(sm(33.4,33.7,t)-sm(34.8,35.1,t) if i==0 else sm(35.4,35.7,t)-sm(37,37.4,t))-.30*((sm(43.7,44.4,t)-sm(45.6,45.9,t)) if i==1 else sm(52.3,53,t)); g=lay(g,PH[i],*PX[i],404,an,l*1.2,lit)
    first=t<45.9; n=n1 if first else n2; t0,go,D=(37.7,43.62,D1) if first else (46.2,52.2,D2); P=[]
    for j in range(n):
        w=order[j%len(order)]/n2; a=np.float32(g1[j]); fall=sm(t0+w*1.1,t0+.75+w*1.1,fz)
        if t<t0+w*1.1: continue
        x,y=a; zz=(1-fall)*2.4
        if first and 41.45<t<go: y-=16*abs(np.sin((t-41.45)*9+j))*(1-sm(42.4,43.4,t)); x+=6*np.sin((t-41.4)*11+j)*(1-sm(42.4,43.4,t))  # GO: they cannot keep still
        if not first and t>49.2: k=sm(49.2+w*.5,50.35+w*.4,fz); zz+=.85*k*(1-sm(go+w*.5,go+.9+w*.5,t)); y-=130*k*(1-sm(go+w*.5,go+.9+w*.5,t))*w   # they rise and hang
        v=sm(go+w*.6,go+.75+w*.6,t); q=D[j]; x,y=x+(q[0]-x)*v,y+(q[1]-y)*v; zz+=np.sin(np.pi*v)*.9; P.append((x,y,zz))
    if P: g=hearts(g,P,hs[:len(P)],ha[:len(P)]+.0)
    g=icon(g,'play',PX[0][0],PX[0][1]+20,96,sm(41.45,41.7,t)*(1-sm(45.6,45.9,t))*.9); g=icon(g,'pause',PX[1][0],PX[1][1]+20,96,sm(49.3,49.55,t)*.9)
    return cold(g,.55*(sm(49.9,50.35,t)-sm(52.1,52.6,t)))
stg=None
def sting(t):
    global stg
    if stg is None: subprocess.run(['ffmpeg','-v','error','-y','-c:v','libvpx-vp9','-i',R+'/engine/sting3/sting_C.webm','-vf','fps=60,format=bgra',f'{W0}/fam/st_%03d.png']); stg=sorted(x for x in os.listdir(f'{W0}/fam') if x.startswith('st_'))
    u=(t-23.95)/3.25; g=fit(raw('b',6+u*2),960,560,1.15+.1*u,lut(1.2)); k=sm(23.95,24.4,t)*(1-sm(26.8,27.2,t)); q=cv2.GaussianBlur(cv2.resize(g,(270,480)),(0,0),5); g=cv2.addWeighted(g,1-k*.9,cv2.resize(q,(W,H)),k*.9*.72,0); im=cv2.imread(f'{W0}/fam/'+stg[min(len(stg)-1,max(0,int(u*len(stg))))],-1); a=im[...,3:].astype(np.float32)/255; return np.uint8(g*(1-a)+im[...,:3]*a)
def xray(t):                                                      # inside: one small gland above each eye, two wires, the same drop
    f=raw('m',1.0); k=sm(12.95,14.6,t); z=1.12+1.22*k+.012*max(0,t-14.6); cx,cy=820+68*k,430-190*k; g=fit(f,cx,cy,z,lut(1.25)); h=1080/z; cy=min(max(cy,h/2),1080-h/2); s=H/h; pt=lambda x,y:(W/2+(x-cx)*s,H/2+(y-cy)*s)
    d=sm(13.3,14.6,t); y=cv2.cvtColor(g,cv2.COLOR_BGR2GRAY).astype(np.float32); e=np.abs(cv2.Laplacian(cv2.GaussianBlur(y,(0,0),3),cv2.CV_32F,ksize=5)); xr=np.clip(255*(y/255)**.8*.62,0,255)[...,None]*np.float32([.80,.76,.34])+np.clip(e*1.6,0,80)[...,None]*np.float32(MINT); g=np.uint8(np.clip(g*(1-d*.93)+xr*d*.93,0,255))
    if d>0:
        for sx,(ex,ey) in ((-1,(836,217)),(1,(941,219))):
            c=pt(ex,ey); r=24*s; al=[(c[0]+np.cos(a)*r*1.05,c[1]+np.sin(a)*r*(.50 if np.sin(a)<0 else .40)*(1-.35*abs(np.cos(a))**3)) for a in np.linspace(np.pi,3*np.pi,120)]; g=scr(g,MINT,poly(al,3,max(.03,sm(13.6,14.9,t)))*.75*d); g=scr(g,MINT,poly([(c[0]+np.cos(a)*r*.36,c[1]+np.sin(a)*r*.36) for a in np.linspace(0,6.29,50)],2)*.5*sm(14.3,14.9,t))
            q=pt(ex+sx*27,ey-33); on=sm(16.1,16.7,t); pul=.75+.25*np.sin((t-16)*5); G_=np.exp(-((((XX-q[0])*np.cos(.5*sx)+(YY-q[1])*np.sin(.5*sx))/(11.5*s))**2+((-(XX-q[0])*np.sin(.5*sx)+(YY-q[1])*np.cos(.5*sx))/(6.*s))**2)**1.6); g=scr(g,(.75,.9,1.),G_*(.35*sm(14.,14.9,t)+.75*on*pul))
            for col,x0,t0 in((GOLD,q[0]+sx*30-70,14.0),(BLUE,q[0]+sx*30+70,15.0)):
                b=bez((x0,-60),(x0,q[1]*.45),(q[0]+(x0-q[0])*.9,q[1]*.6),q); u=sm(t0,t0+.95,t)
                if u>0: g=scr(g,col,poly(b,5,u)*.95); v=((t*.9)%1); p=b[int(v*79)]; g=scr(g,col,np.exp(-(((XX-p[0])**2+(YY-p[1])**2)/(13.**2)))*(u>.99))
            for j in range(3):                                    # drops slide over the X-ray eye
                v=(t-16.7-j*.75)/1.3
                if 0<v<1: b=bez(q,(q[0]-sx*4*s,q[1]+14*s),(c[0]-sx*2*s,c[1]-10*s),(c[0]-sx*10*s,c[1]+30*s)); p=b[int(v*79)]; g=scr(g,(1.,.95,.8),np.exp(-(((XX-p[0])/15)**2+((YY-p[1])/21)**2)**1.4)*np.sin(np.pi*v)**.5)
    return g
def frame(t):
    if t<2.9: return fit(raw('s',14.55+t*.62),1165,445-10*t,1.72+.05*t,lut(1.28))
    if t<3.5: k=sm(2.9,3.05,t); return icon(cold(fit(raw('s',16.35),1165,416,1.865+.10*(t-2.9),lut(1.28)),k),'pause',540,700,120,k*(1-sm(3.38,3.5,t)))
    if t<4.25:                                                    # rewind: the whole morning runs backwards
        u=(t-3.5)/.75; g=fit(raw('s',16.35-15.8*u),1165-160*u,416+80*u,1.86-.5*u,lut(1.28)); m=np.zeros_like(g,np.float32)
        for d in range(-3,4): m+=np.roll(g,d*9,1)
        return icon(np.uint8(m/7*np.float32([1.06,1.02,.95])).clip(0,255),'rew',540,700,120,1-sm(4.1,4.25,t))
    if t<7.0: return fit(raw('d',2.6+(t-4.25)),1130-10*(t-4),500,1.12+.03*(t-4),lut(2.3,.95))
    if t<9.72: return fit(raw('b',.9+(t-7.0)*1.0),1010+150*sm(7.2,9.2,t),560,1.02,lut(1.22))
    if t<12.7: return fit(raw('m',.62+(t-9.72)*.11764),770+50*sm(10,12.5,t),430,1.12,lut(1.25))
    if t<19.55: return xray(t)
    if t<23.95: return fit(raw('p',12.7+(t-19.55)),1165+45*sm(20,23,t),500,1.0+.05*sm(20.5,23.5,t),lut(1.2))
    if t<27.2: return sting(t)
    if t<55.4: return table(t)
    if t<58.75: return fit(raw('m',14.35+(t-55.4)*.95),950,440,1.12,lut(1.25))
    if t<63.35: return fit(raw('h',2.7+(t-58.75)),960-15*(t-58.75),540,1.05+.02*(t-58.75),lut(1.3))
    if t<65.6:                                                    # Pause. Let me stay here.
        u=t-63.35; k=sm(63.35,63.55,t); g=fit(raw('h',7.3),891-10*u,540-10*u,1.142+.07*u,lut(1.3)); g=cold(g,k); P=[(120+840*((j*.618)%1),160+1500*((j*.377+.13)%1)-14*u,.6+1.6*((j*.271)%1)) for j in range(26)]; P=[p for p in P if not(230<p[0]<950 and 560<p[1]<1300)]; g=hearts(g,P,np.full(26,20)*k+.1,np.linspace(-.6,.6,26)); return icon(g,'pause',540,330,92,k*(1-sm(65.3,65.55,t)))
    u=t-65.6; P=[(120+840*((j*.618)%1)+20*np.sin(u*2+j),160+1500*((j*.377+.13)%1)-31+u*(260+22*(j%7)),.6+1.6*((j*.271)%1)) for j in range(26)]; P=[p for p in P if p[1]<2000 and not(230<p[0]<950 and 560<p[1]<1300)]; return hearts(fit(raw('h',7.3+u),868,517,1.30-.05*sm(65.6,67.6,t),lut(1.3)),P,np.full(26,20),np.linspace(-.6,.6,26))
# ---- captions
F5,F7=[ImageFont.truetype(R+f'/assets/fonts/SpaceGrotesk-{w}.ttf',74) for w in(500,700)]; KEY={'crying','happy','sad','same','joy','cry','roaring','go','roar','pause','still','stay','93%','91%','gland','fine'}; CH=[]
for s in T['sentences']:
    cur=[]
    for w in s['words']:
        d=w['w']
        if d=='percent': continue
        d={'93':'93%','91':'91%','GO.':'GO.','JOY':'joy'}.get(d,d)
        if cur and (len(cur)>=6 or len(' '.join(x[0] for x in cur)+d)>27): CH.append(cur); cur=[]
        cur.append((d,w['s']))
        if d[-1] in '.?!:' : CH.append(cur); cur=[]
    if cur: CH.append(cur)
CH=[c for c in CH if c]; CH[0]=[(w,-1) for w,_ in CH[0]]; brand=lambda t:24.6<t<26.0
def caps(g,t):
    i=max([k for k,c in enumerate(CH) if c[0][1]-.05<=t],default=None)
    if i is None or brand(t) or t-CH[i][-1][1]>1.6: return g
    c=CH[i]; im=Image.new('RGBA',(W,240),(0,0,0,0)); d=ImageDraw.Draw(im); sp=20; lines=[[]]
    for w in c:
        if sum(F7.getlength(x[0])+sp for x in lines[-1])+F7.getlength(w[0])>960: lines.append([])
        lines[-1].append(w)
    for r,L in enumerate(lines):
        x=(W-sum((F7 if x[0].lower().strip('.,?!:') in KEY else F5).getlength(x[0])+sp for x in L)+sp)/2
        for w,ts in L:
            k=w.lower().strip('.,?!:') in KEY; f=F7 if k else F5; a=int(255*sm(ts-.08,ts+.08,t)) if ts>=0 else 255; d.text((x,20+r*88),w,font=f,fill=((134,232,219) if k else (255,255,255))+(a,),stroke_width=4,stroke_fill=(8,12,18,int(a*.75))); x+=f.getlength(w)+sp
    q=np.array(im); y=250 if 27.2<=t<55.4 else 1560 if 19.55<=t<23.95 else 1330; a=q[...,3:].astype(np.float32)/255; g=g.copy(); z=g[y:y+240].astype(np.float32); g[y:y+240]=np.uint8(z*(1-a)+q[...,2::-1]*a); return g
VG=(1-.30*np.clip(np.hypot((XX-540)/760,(YY-960)/1240)-.55,0,1))[...,None].astype(np.float32); GR=[rng.normal(0,3.2,(H,W,1)).astype(np.float32) for _ in range(6)]
fin=lambda t,i: caps(np.uint8(np.clip(frame(t)*VG+GR[i%6],0,255)),t)
if __name__=='__main__':
    if '--stills' in sys.argv:
        for x in sys.argv[-1].split(','): cv2.imwrite(f'{W0}/fam/v3_{float(x):06.2f}.jpg',cv2.resize(fin(float(x),0),(432,768),interpolation=cv2.INTER_AREA))
    elif '--range' in sys.argv:
        a,b=[int(x) for x in sys.argv[-1].split(',')]; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(fin(i/FPS,i).tobytes())
        p.stdin.close(); p.wait()
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-i',WAV,'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(fin(i/FPS,i).tobytes())
        p.stdin.close(); p.wait(); print('ok',N)
