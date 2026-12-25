"""Real takes of xr068 and what we do to them. python3 takes.py <ids|all> [--sheet]  -> /tmp/w68/tk/<id>/%04d.jpg (1080x1920, 30 fps, real speed; in-between frames from optical flow, so no judder)
cool = awake, gold = the dream."""
import cv2,numpy as np,os,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
C='/tmp/cv/';O='/tmp/w68/tk/';FR='/tmp/w68/fr/';W,H=1080,1920
SIP,BED,SUG,GLA,BLD,WAV,WIN,SIL,PRO,DOR,BRO,GIR,HAN='old-man-sipping-coffee-fvh4gtmull woman-relaxing-on-her-bed-bigjoodxoi old-man-pouring-sugar-into-coffee-yiymth6jre old-mans-reflection-in-the-glass-as-he-makes-coffee-mfvt44prsl old-man-looking-at-a-building-hkj3xtsw4n old-man-waving-to-his-neighbor-lxuzg8fnxi woman-looking-out-a-window-mmdgwjk90e silhouette-of-a-man-by-the-balcony-s8lbji2rxr woman-looking-out-her-window-bij38mh0p7 old-man-closing-a-door-9iczkgfkmu a-man-looking-at-his-phone-in-his-home-late-at-night-d7asxhulmu girl-waking-up-and-using-phone-rpv1qpabdn old-man-making-a-cup-of-coffee-axjhbnvf2t'.split()
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,k:a*(1-k)+b*k
_ns=np.random.default_rng(3).random((64,64,64)).astype('f4'); yy,xx=np.mgrid[0:H,0:W].astype('f4'); q4=lambda a:a[::4,::4]
MINT=np.array([.42,1.,.88],'f4')
def grade(f,k):
    f=f.astype('f4')/255
    if k=='gold': g=np.clip(f*1.75,0,None); g=g/(1+.32*g); l=g.mean(2,keepdims=True); g=l+(g-l)*1.12; g=g*np.array([1.17,1.0,.74],'f4')+np.array([.014,.006,0],'f4'); v=ss(1.15,.35,np.hypot((q4(xx)-W/2)/W*1.25,(q4(yy)-H*.45)/H*1.05)); return g*cv2.resize(mix(.42,1.,v).astype('f4'),(W,H))[...,None]
    if k=='day': g=np.clip(f*1.13,0,None);g=g/(1+.10*g);return g*np.array([1.07,1.0,.90],'f4')
    if k=='warmday': g=f*1.35;g=g/(1+.35*g);return g*np.array([1.16,1.0,.78],'f4')
    if k=='cool': g=np.clip(f*1.04,0,None);l=g.mean(2,keepdims=True);g=l+(g-l)*.80;return g*np.array([.90,.985,1.09],'f4')
    if k=='bed': g=np.clip(f*2.0,0,None);g=g/(1+.55*g);l=g.mean(2,keepdims=True);g=l+(g-l)*.75;return g*np.array([.88,.985,1.12],'f4')
    if k=='night': g=np.clip(f*1.25,0,None);return g/(1+.15*g)*np.array([.95,1.,1.03],'f4')
    if k=='door': g=np.clip((f-.085)*2.6,0,None);g=g/(1+.45*g);return g*np.array([1.12,.98,.74],'f4')
    return f
def bloom(f,k=.10): s=cv2.resize(np.clip(f-.55,0,None),(270,480),interpolation=cv2.INTER_AREA);return f+cv2.resize(cv2.GaussianBlur(s,(0,0),12),(W,H))*k*4
def n3(a,b,z): return cv2.remap(_ns[int(z)%64]*(1-z%1)+_ns[int(z+1)%64]*(z%1),(a%64).astype('f4'),(b%64).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def steam(f,t,x,y,px,hg,k=1.,col=(1.,.88,.70),seed=0):
    X,Y=q4(xx),q4(yy);v=(y-Y)/hg;s=(X-x)/px;o=0
    for j in range(2):
        z=t*.55+j*20+seed;cx=.55*(n3(np.full_like(v,3+j*9.),v*2.2-t*.55,z)-.5)*np.clip(v*2.2,0,1.3)*2;wd=.42+.75*np.clip(v,0,1.5);s2=(s-cx)/wd;w1=n3(s2*1.3+9,v*3.2-t*.85,z)-.5;q=n3(s2*2.6+w1*3.2+j*13,v*3.0-t*1.05+w1*1.6,z);q=np.clip((q-.42)*2.4,0,1)**1.6;o=o+q*np.exp(-(s2*1.15)**2)*np.clip(v*7,0,1)*np.clip(1-v,0,1)**1.5
    return f+(cv2.GaussianBlur(cv2.resize(o.astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC),(0,0),3)*k*.5)[...,None]*np.array(col,'f4')
def scan(f,X,k,trail=.10,tl=130,y=0): x=np.arange(W)-X;L=np.exp(-(x/2.8)**2)+.45*np.exp(-(x/16.)**2)+np.where(x>0,np.exp(-x/tl),0)*trail; return f+(L*k).astype('f4')[None,:,None]*MINT
def over(f,sid,i,blur=0,ex=1.,scale=1.,dy=0):
    p=f'{FR}{sid}/{i:04d}.png'
    if not os.path.exists(p): return f
    q=cv2.imread(p,-1).astype('f4')/255;c,a=q[...,2::-1],q[...,3:]
    c,a=cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC),cv2.resize(a,(W,H))
    if scale!=1 or dy: M=np.float32([[scale,0,W/2*(1-scale)],[0,scale,H*(1-scale)+dy]]);c,a=cv2.warpAffine(c,M,(W,H)),cv2.warpAffine(a,M,(W,H))
    if blur>.3: c,a=cv2.GaussianBlur(c,(0,0),blur),cv2.GaussianBlur(a,(0,0),blur)
    a=a[...,None]; return f*(1-a)+np.clip(c,0,1)*ex
F_='/home/claude/repo/engine/hyperframes/fonts/'
def font(n,s):
    for d,_,fs in os.walk('/home/claude/repo/assets/fonts'):
        for q in fs:
            if q.lower().startswith(n): return ImageFont.truetype(os.path.join(d,q),s)
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
def paper(w,h,seed=1): r=np.random.default_rng(seed);n=cv2.GaussianBlur(r.standard_normal((h,w)).astype('f4'),(0,0),1.1);n2=cv2.GaussianBlur(r.standard_normal((h,w)).astype('f4'),(0,0),3,sigmaY=.7);b=.90+.05*n/n.std()*.35+.02*n2/n2.std();return np.repeat(b[...,None],3,2)*np.array([1.,.965,.89],'f4')
def cal():
    w,h=520,640;p=paper(w,h);I=Image.new('L',(w,h),0);d=ImageDraw.Draw(I);f=font('anton',150);d.text((w/2,150),'MARCH',255,font=f,anchor='mm');g=font('spacegrotesk-700',34)
    for i,c in enumerate('SMTWTFS'): d.text((62+i*66,275),c,170,font=g,anchor='mm')
    for n in range(31): d.text((62+(n%7)*66,335+(n//7)*58),str(n+1),235,font=g,anchor='mm')
    p[:26]*=np.array([.45,.16,.13],'f4');return p,np.asarray(I).astype('f4')/255
CAL=None
def calendar(f,quad,ink,t,light=1.):
    """the paper on the wall, lit like the wall; its ink can lift off"""
    global CAL
    CAL=CAL or cal();p,I=CAL;h,w=I.shape;M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(quad))
    a=cv2.warpPerspective(np.ones((h,w),'f4'),M,(W,H),flags=cv2.INTER_AREA);sh=cv2.GaussianBlur(np.roll(np.roll(a,14,0),10,1),(0,0),12);f=f*(1-.45*sh*(1-a))[...,None]
    y=np.linspace(0,1,h)[:,None];n=cv2.resize(_ns[5][:20,:20],(w,h),interpolation=cv2.INTER_CUBIC);k=np.clip(1-ink,0,1);gone=ss(-.12,.12,k*1.5-.2-(1-y)*.55-n*.55) if k>0 else np.zeros((h,w),'f4');L=I*(1-gone);pg=p*(1-L[...,None]*.93)
    lit=cv2.warpPerspective(pg.astype('f4'),M,(W,H),flags=cv2.INTER_AREA)*light*np.array([1.02,.90,.66],'f4');f=f*(1-a[...,None])+lit*a[...,None]
    if 0<k<1:   # the ink leaves as dark smoke
        e=(I*np.clip(1-abs(gone-.45)*2.4,0,1)).astype('f4');o=0
        for j in range(7): dy=-(j*18+k*60);dx=16*np.sin(j*.9+t*3);M2=np.float32([[1,0,dx],[0,1,dy]]);o=o+cv2.GaussianBlur(cv2.warpAffine(cv2.warpPerspective(e,M,(W,H)),M2,(W,H)),(0,0),3+j*2.2)*(.62-.07*j)
        f=f*(1-np.clip(o,0,.85)[...,None])
    return f
def edges(f): g=cv2.GaussianBlur(cv2.cvtColor(np.clip(f,0,1).astype('f4'),cv2.COLOR_RGB2GRAY),(0,0),2.2);gx,gy=cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1);m=np.hypot(gx,gy);return np.clip(m/(np.percentile(m,97)+1e-6)-.18,0,1.3)
# ---- each: (clip, in, seconds on screen, crop x at start, at end, crop y, crop h, grade, fx)
def f02(f,t,i,d):   # inside the coffee: one ring crosses on 'talked' (.12)
    r=np.hypot(xx-W/2,(yy-H*.52)*1.0);R=(t-.08)*1500;a=np.exp(-((r-R)/85)**2)*26*np.clip(1-t*.95,0,1);u=a*np.sin((r-R)/30);f=cv2.remap(f.astype('f4'),(xx+(xx-W/2)/(r+1)*u).astype('f4'),(yy+(yy-H*.52)/(r+1)*u).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);f=f*(1+(a/26*.22)[...,None]);e=ss(1.0,1.16,np.hypot((xx-W/2)/(W*.70),(yy-H/2)/(H*.575)));return f*(1-e[...,None]*.92)+e[...,None]*np.array([.035,.017,.008],'f4')
def plain(f,x,y): m=np.exp(-(np.maximum(abs(xx-x)/112,abs(yy-y)/98))**8)[...,None]; return f*(1-m)+cv2.GaussianBlur(f.astype('f4'),(0,0),15)*m   # the real mug is printed: only its lettering goes soft
def f04(f,t,i,d): k=ss(.75,1.25,t);x,y=915-8*t,1385;f=plain(f,x,y+75);f=f+(np.exp(-(((xx-x)/95)**2+((yy-y)/70)**2))*k*.55)[...,None]*np.array([1.,.62,.25],'f4');return steam(f,t,x,y-20,46,700,.35+.75*k)
def f08(f,t,i,d):
    f=steam(steam(f,t,120,H+60,210,1500,.35,seed=3),t,W-90,H+60,200,1400,.30,seed=12);e=ss(.985,1.05,np.hypot((xx-W/2)/(W*.80),(yy-H*.36)/(H*.585)));r=np.exp(-((np.hypot((xx-W/2)/(W*.80),(yy-H*.36)/(H*.585))-.995)/.013)**2)*(yy>H*.5);return f*(1-e[...,None])+e[...,None]*np.array([.42,.25,.11],'f4')*(1.25-.55*e[...,None])+r[...,None]*np.array([.95,.66,.34],'f4')*.8
def f12(f,t,i,d): return over(f,'s12',i)
def f36(f,t,i,d): return over(f+(np.exp(-(((xx-740)/420)**2+((yy-1250)/300)**2))*.10*ss(1.7,2.2,t))[...,None]*np.array([1.,.6,.25],'f4'),'s36',i)
def quadc(x,y,s): return [(x,y),(x+s*300,y+3),(x+s*300,y+s*372),(x-2,y+s*369)]
def f15(f,t,i,d): return steam(calendar(plain(f,850,1440),quadc(690,560,1.),1-ss(.55,2.05,t),t,.62),t,850,1365,44,620,.5)
def f17(f,t,i,d,x0=0):   # the checker: words 'checks' 1.41, 'things' 2.03, 'make' 2.36, 'sense' 2.71
    pan=PX['s17'];o=(pan(t)-pan(0))/608*W; cx=690+(pan(3.0)-pan(t))*W/608; f=calendar(plain(f,cx+160,1440),quadc(cx,560,1.),0,t,.62)
    k=ss(0,1,np.clip(t/2.55,0,1))*.55+.45*np.clip(t/2.55,0,1); X=mix(W+60,cx-36,k) if t<2.55 else cx-36-14*ss(2.55,3.,t); life=1-ss(2.55,3.05,t); age=np.clip((xx-X)/W,0,2); near=np.where((xx>X)&(xx<X+330),np.exp(-(xx-X)/150),0)*life; f=f*(1-near[...,None]*.42)+(edges(f)*near*1.25)[...,None]*MINT
    return steam(scan(f,X,1.05*life,.12),t,cx+160,1365,44,620,.4)
def f23(f,t,i,d):   # focus: his eyes -> the cold cup on 'love' (1.60) -> back on 'enough' (1.92)
    k=ss(1.30,1.62,t)*(1-ss(2.0,2.4,t));b=k*9
    if b>.3:f=cv2.GaussianBlur(f,(0,0),b)
    return over(f,'s25',min(i,80),blur=13*(1-k),ex=.62,scale=1.0,dy=120)
def f25(f,t,i,d): k=ss(.8,1.45,t);g=np.exp(-(((xx-600)/620)**2+((yy-560)/760)**2));f=f*(1-.10*k)*(1+(k*g*.85)[...,None]*np.array([1.25,.72,.30],'f4'));return over(cv2.GaussianBlur(f,(0,0),1.6+2.2*k),'s25',min(i,80),ex=1.)
def f37(f,t,i,d):   # 'comfort' 1.19: our light crosses the bed and reaches her shoulder
    X=mix(-500,560,ss(.35,1.75,t));k=ss(.35,1.3,t);g=np.exp(-(np.clip(xx-X,0,None)/300)**2)*np.exp(-((yy-1120)/470)**2);return f*(1+(g*k*1.25)[...,None]*np.array([1.35,.70,.18],'f4'))+(g*k*.055)[...,None]*np.array([1.,.55,.2],'f4')
TK=dict(s02=(SIP,11.75,1.45,560,600,0,1080,'gold',f02),s03=(BED,.4,2.15,800,835,0,1012,'bed',None),s04=(SUG,.5,2.45,575,590,0,1080,'gold',f04),s05=(GLA,2.4,1.8,836,850,0,1080,'gold',None),s06=(BLD,2.4,3.45,370,650,0,1080,'day',None),s08=(WAV,3.9,2.6,800,880,0,1080,'warmday',f08),s09=(WIN,7.4,2.3,890,905,0,1080,'cool',None),s12=(SIL,1,1.7,556,572,0,1080,'cool',f12),
 s14=(PRO,15.9,2.3,600,615,0,1080,'cool',None),s15=(SUG,7.5,2.85,640,640,0,1080,'gold',f15),s17=(SUG,10.5,3.5,900,640,0,1080,'gold',f17),s19=(SIP,17,2.85,640,665,0,1080,'gold',None),s21=(DOR,8.25,2.7,760,800,0,1080,'door',None),s22=(BRO,.5,2.45,800,815,0,1080,'night',None),s23=(BRO,7.,2.6,905,915,20,860,'night',f23),s25=(BRO,11,2.05,805,815,0,1080,'night',f25),
 s28=(GIR,4.55,2.35,800,520,10,800,'wake',None),s30=(WIN,1.35,2.45,690,900,0,1080,'cool',None),s34=(WIN,14.2,2.1,300,110,0,1080,'cool',None),s36=(SIL,7.5,2.45,556,572,0,1080,'cool',f36),s37=(BED,3.4,2.4,790,815,0,1012,'bed',f37),s38=(HAN,14.3,1.35,765,752,0,690,'gold',None))
PX={k:(lambda v:lambda t:mix(v[3],v[4],ss(0,1,np.clip(t/v[2],0,1)) if k!='s17' else ss(.0,2.7,t)))(v) for k,v in TK.items()}
PX['s17']=lambda t:mix(900,640,ss(.1,2.5,t))
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def between(A,B,k):
    if k<.04: return A
    if k>.96: return B
    g=lambda q:cv2.cvtColor(cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY);a,b=g(A),g(B);h,w=A.shape[:2]
    up=lambda q:cv2.resize(cv2.GaussianBlur(q,(0,0),1.5),(w,h))*2;ab,ba=up(DIS.calc(a,b,None)),up(DIS.calc(b,a,None));y,x=np.mgrid[0:h,0:w].astype('f4')
    p=cv2.remap(A,x-ab[...,0]*k,y-ab[...,1]*k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);q=cv2.remap(B,x-ba[...,0]*(1-k),y-ba[...,1]*(1-k),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);return cv2.addWeighted(p,1-k,q,k,0)
RATE=dict(s34=.83,s08=.9)
def run(n,only=None):
    clip,a,d,x0,x1,y,h,g,fx=TK[n];fps=24;N=int(round((d+.1)*30));w=h*9/16;cap=cv2.VideoCapture(C+clip+'.mp4');src=cap.get(cv2.CAP_PROP_FPS);j0=int(a*src);cap.set(cv2.CAP_PROP_POS_FRAMES,j0);buf=[cap.read()[1],cap.read()[1]];cur=0;os.makedirs(O+n,exist_ok=True);out=[]
    for i in range(N):
        t=i/30;fr=t*src*RATE.get(n,1.)
        while cur<int(fr):
            ok,q=cap.read();buf=[buf[1],q if ok else buf[1]];cur+=1
        if only is not None and i not in only: continue
        im=between(buf[0],buf[1],fr-cur)
        z=1-.035*t/d if n not in('s15','s17') else 1.;hh=h*z;ww=w*z;x=PX[n](t)+(w-ww)/2;yv=y+(h-hh)/2
        M=np.float32([[W/ww,0,-x*W/ww],[0,H/hh,-yv*H/hh]]);f=cv2.warpAffine(im[...,::-1],M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT);b=cv2.GaussianBlur(f,(0,0),2.2);f=cv2.addWeighted(f,1.45,b,-.45,0)
        k='gold' if g in('gold2',) else g;f=grade(f if g!='gold2' else (f*.60).astype(np.uint8),k) if g!='wake' else grade(f,'')*np.array([1.05,.98,.88],'f4');f=bloom(f)
        if fx:f=fx(f,t,i,d)
        f=(np.clip(f,0,1)*255+.5).astype(np.uint8)[...,::-1]
        if only is not None: out.append(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA))
        else: cv2.imwrite(f'{O}{n}/{i:04d}.jpg',f,[1,96])
    if only is None: print(n,N,flush=True)
    return out
def page(only=None):   # s20: the blank paper, very close; on 'nothing' (1.36) MARCH almost surfaces, and sinks
    n='s20';d=2.4;N=int((d+.1)*30);os.makedirs(O+n,exist_ok=True);out=[];w,h=1500,2500;r=np.random.default_rng(8)
    a=lambda s,sy:(lambda q:q/q.std())(cv2.GaussianBlur(r.standard_normal((h,w)).astype('f4'),(0,0),s,sigmaY=sy));hh=a(1.2,1.2)*.5+a(3,1.1)*.45+a(1.1,4)*.45+a(16,16)*1.3+a(60,60)*1.6
    for _ in range(420):   # fibres
        x,y=r.uniform(0,w),r.uniform(0,h);an=r.uniform(0,6.3);p=[(x,y)]
        for _k in range(9): an+=r.normal(0,.35);p.append((p[-1][0]+np.cos(an)*9,p[-1][1]+np.sin(an)*9))
        q=np.zeros((1,),'f4');cv2.polylines(hh,[np.int32(np.array(p)*8)],False,float(r.uniform(1.6,3.2)),1,cv2.LINE_AA,3)
    hh=cv2.GaussianBlur(hh.astype('f4'),(0,0),.9);I=Image.new('L',(w,h),0);dr=ImageDraw.Draw(I);dr.text((w/2,h*.50),'MARCH',255,font=font('anton',430),anchor='mm');T=cv2.GaussianBlur(np.asarray(I).astype('f4')/255,(0,0),2.4);gx,gy=cv2.Sobel(hh,cv2.CV_32F,1,0),cv2.Sobel(hh,cv2.CV_32F,0,1);g2=cv2.resize(_ns[9][:24,:16],(w,h),interpolation=cv2.INTER_CUBIC)
    for i in range(N):
        t=i/30
        if only is not None and i not in only: continue
        la=.55+.10*t;lx,ly=np.cos(la),np.sin(la);sh=np.clip(.64+.036*(gx*lx+gy*ly),0,1.5);ink=(ss(1.0,1.55,t)*(1-ss(1.75,2.3,t))*.40)*np.clip(g2*1.5+.2,0,1);p=sh*(1-T*ink);z=1.10-.05*t;M=np.float32([[W/(w/1.12)*z,0,W/2-w/2*W/(w/1.12)*z-20+16*t],[0,W/(w/1.12)*z,H/2-h/2*W/(w/1.12)*z]]);f=cv2.warpAffine(p.astype('f4'),M,(W,H),flags=cv2.INTER_AREA)[...,None]*np.array([1.18,.98,.68],'f4')
        X,Y=q4(xx),q4(yy);o=np.clip((n3(X/260+t*.25,Y/420+t*.7,3+t*.4)+n3(X/120+9,Y/260+t*1.1,20+t*.5)*.5-.62)*1.7,0,1);f=f*(1-.42*cv2.resize(cv2.GaussianBlur(o.astype('f4'),(0,0),9),(W,H)))[...,None]*(1.12-.55*ss(.35,1.25,np.hypot((xx-W*.30)/W,(yy-H*.32)/H*1.3)))[...,None]
        f=(np.clip(f,0,1)*255+.5).astype(np.uint8)[...,::-1]
        if only is not None: out.append(cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA))
        else: cv2.imwrite(f'{O}{n}/{i:04d}.jpg',f,[1,96])
    print(n);return out
if __name__=='__main__':
    if sys.argv[1]=='s20':
        o=page({5,45,70} if '--sheet' in sys.argv else None)
        if o: cv2.imwrite('/tmp/w68/T.jpg',np.hstack(o))
        sys.exit()
    L=list(TK) if sys.argv[1]=='all' else sys.argv[1].split(',')
    if '--sheet' in sys.argv:
        R=[]
        for n in L:
            N=int(TK[n][2]*30);o=run(n,{0,N//2,N-2});[cv2.putText(q,n,(6,470),0,.6,(0,255,255),2) for q in o[:1]];R.append(np.hstack(o))
        c=3;R+= [R[0]*0]*(-len(R)%c);cv2.imwrite('/tmp/w68/T.jpg',np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,88])
    else: [run(n) for n in L]
