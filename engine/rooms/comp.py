"""xr065: every shot, frame by frame, tied to the words. /opt/rt/bin/python comp.py [shot ids] [--still t]   ->  cut/<id>.mp4"""
import sys,os,json,re,math,subprocess,random
from looks import *
FPS=60;ROOT='/home/claude/storiesxray-publish';ID='xr065-deja-vu-layout'
SC=json.load(open(f'{ROOT}/videos/{ID}/script.json'))['sentences']
def timing():
    p=f'{ROOT}/out/{ID}/timing.json';o=[]
    if os.path.exists(p):
        t=json.load(open(p))
        for s in t['sentences']:o.append((s['words'][0]['s'],s['words'][-1].get('e',s['words'][-1]['s']+.3),[(re.sub(r'[^a-z0-9éà\']','',(w.get('w') or '').lower()),w['s']) for w in s['words']]))
        o.insert(6,(o[6][0],o[6][0],[]));return o,t['total']   # sentence 6 was dropped: numbers stay as in script.json
    t=0
    for x in SC:
        w=re.sub(r'\[.*?\]','',x[0]).split();d=len(w)/2.6+.2;o.append((t,t+d,[(re.sub(r"[^a-z0-9éà']",'',q.lower()),t+d*i/len(w)) for i,q in enumerate(w)]));t+=d+x[1]
    return o,t
TM,TOTAL=timing()
def w(i,k,n=0):
    c=[s for q,s in TM[i][2] if q==k];assert c,(i,k,TM[i][2]);return c[n]
S=lambda i:TM[i][0]-.12 if i else 0.
c_=lambda i,k,n=0:w(i,k,n)-.10
CUTS=[('s01',0),('s02',S(1)),('s03',S(2)),('s04',S(3)),('s04b',c_(3,'a')),('s05',S(4)),('s06',S(5)),('s08',S(7)),('s08b',c_(7,'people')),('s09',c_(7,'one')),('s10',S(8)),('s11',c_(8,'they')),('s12',S(9)),('s13',S(10)),('s14',S(11)),('s15',c_(11,'different')),('s16',S(12)),('s17a',S(13)),('s17',c_(13,'the')),('s18',c_(13,'but')),('s19a',S(14)),('s19',c_(14,'came')),('s20',S(15)),('s21',S(16)),('s22',c_(16,'the',2)),('s23',S(17)),('s24',S(18)),('s25',S(19)-.26),('s26',c_(19,'people')),('s27',c_(19,'then')),('s28',S(20)),('s29a',S(21)),('s29',c_(21,'about')),('s30',S(22)),('s31',S(23)),('s32',S(24)),('s33',S(25)),('s34',w(25,'have')+.03),('s35',S(26)),('s36',S(27)),('s37',c_(27,'this')),('s38',S(28)),('s39',c_(28,'ask',1))]
CUTS=[(a,round(b*30)/30) for a,b in CUTS];END=dict((a,CUTS[i+1][1] if i+1<len(CUTS) else TOTAL) for i,(a,b) in enumerate(CUTS));BEG=dict(CUTS)
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a+1e-9),0),1))
sys.path.insert(0,ROOT+'/engine/flesh');import smooth
_im={};_fl={}
def img_(p):
    if p not in _im:
        if len(_im)>5:_im.pop(next(iter(_im)))
        _im[p]=cv2.imread(p)
    return _im[p]
def mid(a,b,u,key):
    if key not in _fl:
        if len(_fl)>3:_fl.pop(next(iter(_fl)))
        _fl[key]=smooth.flows(a,b)
    return smooth.between(a,b,u,_fl[key])
def pick(P,i):
    """picture at a fractional place in a list of files: real in-between, not a repeat"""
    i=min(max(i,0),len(P)-1);j=int(i+1e-6);u=i-j
    return img_(P[j]) if u<.04 or j+1>=len(P) else mid(img_(P[j]),img_(P[j+1]),u,(P[j],))
_ls={}
def files(n):
    if n not in _ls:_ls[n]=[f'fr/{n}/{q}' for q in sorted(os.listdir(f'fr/{n}'))]
    return _ls[n]
def fr(n,i):return pick(files(n),i).astype('f4')
def at(n,k):  # by absolute frame number
    P=files(n);return pick(P,k-int(os.path.basename(P[0])[:4])).astype('f4')
_v={}
class Clip:
    """a take kept small in memory: every picture packed, opened when needed"""
    def __init__(s,p,g):
        c=cv2.VideoCapture(p);s.g=g;s.l=[];s.c={}
        while True:
            k,f=c.read()
            if not k:break
            s.l.append(cv2.imencode('.png',cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),[16,1])[1] if g else cv2.imencode('.jpg',f,[1,98])[1])
    def __len__(s):return len(s.l)
    def __getitem__(s,i):
        if i not in s.c:
            if len(s.c)>7:s.c.pop(next(iter(s.c)))
            s.c[i]=cv2.imdecode(s.l[i],0 if s.g else 1)
        return s.c[i]
def rv(k,g=False):
    q=k+('_m' if g else '')
    if q not in _v:
        pass
        _v[q]=Clip(f'real/{k}_m.mkv' if g else f'real/{k}.mp4',g)
    return _v[q]
def rf(k,i):  # i counts 30ths of a second; the takes are real 60
    v=rv(k);i=min(max(i*2,0),len(v)-1);j=int(i+1e-6);u=i-j
    return v[j] if u<.06 or j+1>=len(v) else v[j+1] if u>.94 else mid(v[j],v[j+1],u,(k,j))
def mk(k,i):
    v=rv(k,True);i=min(max(i*2,0),len(v)-1);j=int(i);u=i-j;m=v[j].astype('f4')*(1-u)+v[min(j+1,len(v)-1)]*u;return cv2.resize(m,(W,H))/255
YY,XX=np.mgrid[0:H,0:W].astype('f4')
DARK=np.dstack([np.full((H,W),v,'f4') for v in(20,14,9)])*(1.25-.75*np.clip(np.hypot((XX-540)/1000,(YY-900)/1300),0,1))[...,None]
def scanline(img,y,a=1.,horiz=True):
    """the mint line of the channel"""
    d=np.abs((YY if horiz else XX)-y);return img+ramp((np.exp(-(d/2.6)**2)*1.35+np.exp(-d/26)*.42)*a)
def push(img,k,cx=540,cy=820):
    return cv2.warpAffine(img,np.float32([[k,0,cx*(1-k)],[0,k,cy*(1-k)]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
# ---- X-ray passes, made when needed
_x={}
def X():
    import xr;return xr
def skel(*a):
    if a not in _x:
        if len(_x)>8:_x.clear()
        _x[a]=X().skel(*a)
    return _x[a]
def xpass(a,cam,k=1.,spp=3,**kw):
    m=X();c=sum(m.xray(skel(*a),cam,W,H,1,seed=j,layers=12,**kw) for j in range(spp))*(k/spp);g=cv2.resize(cv2.GaussianBlur(cv2.resize(np.minimum(c,1.5),(270,480),interpolation=cv2.INTER_AREA),(0,0),5),(W,H));return c*.95+g*.55
soft=lambda v:.98*(1-np.exp(-v*1.05))
def pj(cam,P):
    from lib import proj
    x,y,z=proj(cam,np.asarray(P,float).reshape(-1,3),W,H);return np.stack([x,y],1),z
def poly(P,v,closed=True,r=3):
    """anti-aliased light line, density layer"""
    c=np.zeros((H,W),np.uint8);cv2.polylines(c,[np.round(np.asarray(P)*16).astype(np.int32)],closed,255,r,cv2.LINE_AA,4);c=c.astype('f4')/255;return (c+cv2.GaussianBlur(c,(0,0),10)*1.6)*v
def rect_units(cam,y=.02,grow=1.):
    from rooms import UN
    o=[]
    for x,z,a in UN:hx,hz=(.42,.93) if abs(x)>1 else (.93,.42);o.append(pj(cam,[(x-hx,y,z-hz),(x+hx,y,z-hz),(x+hx,y,z+hz),(x-hx,y,z+hz)])[0])
    return o
def partial(P,u):
    P=np.vstack([P,P[:1]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=np.linspace(0,L[-1]*u,60);return np.stack([np.interp(n,L,P[:,0]),np.interp(n,L,P[:,1])],1)
def plan(sz,lay=None):
    """little floor plan: five places in a room (density)"""
    a=np.zeros((int(sz*1.9),sz),np.uint8);h,w_=a.shape;R_=lambda x0,y0,x1,y1,t:cv2.rectangle(a,(int(x0*w_),int(y0*h)),(int(x1*w_),int(y1*h)),255,t,cv2.LINE_AA);R_(.05,.03,.95,.97,max(2,sz//50))
    for q in(lay or [(.10,.58,.28,.80),(.10,.28,.28,.50),(.72,.58,.90,.80),(.72,.28,.90,.50),(.30,.07,.70,.16)]):R_(*q,max(2,sz//34))
    return a.astype('f4')/255
def paste(v,p,x,y,k=1.):
    h,w_=p.shape;x,y=int(x-w_/2),int(y-h/2);x0,y0,x1,y1=max(x,0),max(y,0),min(x+w_,W),min(y+h,H)
    if x1>x0 and y1>y0:v[y0:y1,x0:x1]+=p[y0-y:y1-y,x0-x:x1-x]*k
    return v
def twin(k,i,lag,A,amt,behind=True):
    """his X-ray, `lag` frames ahead of him, placed by the 2x3 matrix A"""
    f=rf(k,i).astype('f4');m=mk(k,i);A=np.float32(A);g=cv2.warpAffine(ghost(rf(k,i+lag),mk(k,i+lag)),A,(W,H));mg=cv2.warpAffine(mk(k,i+lag),A,(W,H));o=(1-m)[...,None] if behind else 1
    return f*(1-.42*amt*mg[...,None]*o)+g*amt*.92*o
def twin2(k,i,lag,A,amt,behind=True,f=None,dim=.42,rep=True):
    """like twin, with the double's body carried past the edge of the take"""
    f=rf(k,i).astype('f4') if f is None else f;m=mk(k,i);A=np.float32(A);j=i+lag;w_=lambda x:cv2.warpAffine(x,A,(W,H),borderMode=cv2.BORDER_REPLICATE if rep else cv2.BORDER_CONSTANT);g=w_(ghost(rf(k,j),mk(k,j)));mg=w_(mk(k,j));o=(1-m)[...,None] if behind else 1
    return f*(1-dim*amt*mg[...,None]*o)+g*amt*.92*o
def shoulder(bg,k,i,dx=0,dy=430,s=1.12,dark=.42,blur=6,a=1.,tint=(1,1,1)):
    """he stands between us and the place, out of focus: the place is what he sees"""
    A=np.float32([[s,0,540*(1-s)+dx],[0,s,dy]]);w_=lambda x,b:cv2.warpAffine(x,A,(W,H),borderMode=b);p=w_(rf(k,i),cv2.BORDER_REPLICATE).astype('f4');m=mk(k,i);m[:6]=0;m=w_(m,cv2.BORDER_REPLICATE)
    q=lambda x:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(540,960),interpolation=cv2.INTER_AREA),(0,0),blur/2),(W,H));m=q(m);m=np.clip((m-.30)/.62,0,1)[...,None]*a;p=q(p*1.)
    return bg*(1-m)+p*dark*np.array(tint,'f4')*m
_q={}
def box(k,i):
    if k not in _q:
        q=np.load(f'real/{k}_q.npy');n=np.arange(len(q));q=np.stack([np.interp(n,n[~np.isnan(q[:,j])],q[~np.isnan(q[:,j]),j]) for j in range(5)],1);g=np.exp(-.5*(np.arange(-12,13)/5.)**2);g/=g.sum();_q[k]=np.stack([np.convolve(np.pad(q[:,j],12,'edge'),g,'valid') for j in range(5)],1)
    v=_q[k];i=min(max(i*2,0),len(v)-1);j=int(i);return v[j]*(1-i+j)+v[min(j+1,len(v)-1)]*(i-j)
def plate(f,q,pic,a=1.,dark=.10):
    """what he sees, on the glass of the headset. pic: HxWx3, any size, stretched to the glass"""
    cx,cy,w_,h,an=q;w_,h=w_*.985,h*.97;P=cv2.boxPoints(((cx,cy),(w_,h),an));P=P[np.argsort(P[:,1])];t_=P[:2][np.argsort(P[:2,0])];b_=P[2:][np.argsort(P[2:,0])];d=np.float32([t_[0],t_[1],b_[1],b_[0]]);ph,pw=pic.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[pw,0],[pw,ph],[0,ph]]),d);im=cv2.warpPerspective(pic.astype('f4'),M,(W,H),flags=cv2.INTER_LINEAR);u=np.zeros((400,740),np.uint8);r=98
    cv2.rectangle(u,(r,0),(739-r,399),255,-1);cv2.rectangle(u,(0,r),(739,399-r),255,-1);[cv2.circle(u,(x,y),r,255,-1) for x in(r,739-r) for y in(r,399-r)]
    e=cv2.distanceTransform(cv2.copyMakeBorder(u,1,1,1,1,cv2.BORDER_CONSTANT),cv2.DIST_L2,3)[1:-1,1:-1];M2=cv2.getPerspectiveTransform(np.float32([[0,0],[740,0],[740,400],[0,400]]),d);m=np.clip(cv2.warpPerspective(np.clip(e/5,0,1).astype('f4'),M2,(W,H)),0,1)[...,None]*a;vg=cv2.warpPerspective(np.clip(.45+e/110,0,1).astype('f4'),M2,(W,H))[...,None]
    o=f*(1-m)+(f*dark+im*vg)*m;gl=cv2.resize(cv2.GaussianBlur(cv2.resize(im*m,(270,480),interpolation=cv2.INTER_AREA),(0,0),20),(W,H));return o+gl*.22*(1-m)
def glass(img,y0=520,h=590):return img[y0:y0+h]
def into(f,q,k):
    """the camera goes into the glass"""
    if k<=0:return f
    s=1+k*k*1.35;return cv2.warpAffine(f,np.float32([[s,0,540-(q[0]+(540-q[0])*(1-k))*s+(1-k)*0],[0,s,960*k+q[1]*(1-k)-q[1]*s]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
def scaleat(s,dx,cx=540,cy=1920):return [[s,0,cx*(1-s)+dx],[0,s,cy*(1-s)]]
# ---- the shots. t seconds inside the shot, D its length, e(abs time) -> time inside the shot
def s01(t,D,e):return push(twin2('s01',14+t*30,14,scaleat(.95,300),1),1+.03*t/D)
def s02(t,D,e):
    """the double breaks up on "haven't": he was never here"""
    h=e(w(1,"haven't"));u=ss(h-.05,h+.40,t);f=rf('s02',t*30).astype('f4')
    if u>=1:return f
    o=twin2('s02',t*30,10,scaleat(.97,-330),1,True,f);d=(np.sin(YY*.11+np.sin(YY*.031)*4)*.5+.5);k=np.clip((d+.35-u*1.6)*3,0,1)*(1-u);return f*(1-k[...,None])+o*k[...,None]
def s03(t,D,e):
    """on KNOW the place answers: its own lines light up around him"""
    n=e(w(2,'know'));i=t*30+max(0,(1.30-n)*30);f=rf('s03',i);k=ss(n-.05,n+.22,t)*(1-ss(n+1.0,n+1.7,t));f_=f.astype('f4')
    if k>0:o=(1-mk('s03',i))[...,None]*k;f_=f_*(1-.24*o)+lines(f,2.2,.06)*clear(f)[...,None]*o
    return push(f_,1.02+.02*t/D)
def clear(f):
    """no light on the scribbles of the walls"""
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);return 1-np.clip(cv2.GaussianBlur(cv2.dilate((g<72).astype('f4'),np.ones((31,31))),(0,0),9)*1.6,0,1)
def s04(t,D,e):return shoulder(rf('s04',t*30).astype('f4'),'s32',t*27,-300-420*(1-ss(-.1,.5,t)),900,1.12,.95,6)
def s04b(t,D,e):
    """closer, from his other side: the old furniture arrives with the mint line"""
    f=rf('s04',(BEG['s04b']-BEG['s04']+t)*30).astype('f4');q=e(w(3,'feels'));import old;L=-40+2000*ss(q-.32,q+.16,t);S_=lambda x:shoulder(push(x,1.20+.02*t/D,20,1050),'s32',52+t*27,330,1010,1.12,.95,6)
    if L<=0:return S_(f)
    m=(YY<L).astype('f4')[...,None];return S_(scanline(f*(1-.46*m)+ramp(old.layer(max(t,q+.5)))*m,L,1-ss(1900,1940,L)))
def A5(t,D,e):n=e(w(4,'next'));return scaleat(.97,40+185*ss(.2,max(n,1.2),t))
def s05(t,D,e):
    """his double raises its head first; at the end only the double is left"""
    i=t*30*.82;a=ss(-.15,.35,t);o=twin2('s05',i,12*ss(.1,.9,t),A5(t,D,e),a);k=ss(D-.42,D-.03,t)
    return o if k<=0 else o*(1-k)+six(i,A5(t,D,e),1.)*k
def six(i,A,g,z=None,room=None):
    """Sam in the dark, lit by the lines; his double beside him (g)"""
    f=rf('s05',i).astype('f4');m=mk('s05',i);m=np.clip((cv2.GaussianBlur(cv2.erode(m,np.ones((5,5))),(0,0),2.2)-.12)/.8,0,1);lum=f.mean(-1,keepdims=True);p=(f*.55+lum*.45)*np.array([.98,.80,.62],'f4')*.62;d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,3);p=p+MINT*(np.exp(-d/16.)*m)[...,None]*.42
    bg=DARK*1. if room is None else room;mm=m
    if z is not None:rm=(np.clip(XX/150,0,1)*np.clip((1079-XX)/150,0,1));rm=1-(1-rm)*min((1-z[0][0])/.12,1);w_=lambda x:cv2.warpAffine(x,np.float32(z),(W,H));p,mm=w_(p),w_(m*rm)
    if g>0:
        B=np.vstack([np.float32(A),[0,0,1]]);B=(np.vstack([np.float32(z),[0,0,1]])@B)[:2] if z is not None else np.float32(A);j=i+12;r2=rm if z is not None else 1.;q=lambda x:cv2.warpAffine(x,B.astype('f4'),(W,H),borderMode=cv2.BORDER_REPLICATE if z is None else cv2.BORDER_CONSTANT);G,mg=q(ghost(rf('s05',j),mk('s05',j))*(r2[...,None] if z is not None else 1)),q(mk('s05',j)*r2);bg=bg*(1-.7*(mg*g)[...,None])+G*.92*g
    return bg*(1-mm[...,None])+p*mm[...,None]
def s06(t,D,e):
    """Sam stands in the dark; a room is built around him, floor, walls, five couches; when it is complete his double steps out again. The place closes into the headset"""
    b=e(w(5,'found'));cam=(tuple(np.array((0,1.30,-3.6))+np.array((0,.15,2.2))*ss(0,D,t)),(0,.80,5),62)
    v=soft(xpass(('E','grid'),cam,1.1,clip=lambda p:(p.y<.03+3.0*ss(b-.5,b+.7,t))&((p.x*p.x+(p.z-3)*(p.z-3))<(1+13*(.25+.75*ss(0,1.0,t)))**2),fade=.05)+(xpass(('B','units'),cam,1.05,clip=lambda p:p.y<(t-b+.15-p.z*.13)*3.2) if t>b-.2 else 0))
    d5=END['s05']-BEG['s05'];i=(d5+t)*30*.82;A=A5(d5,d5,lambda T:T-BEG['s05']);z=1-.20*ss(0,1.6,t);Z=[[z,0,540*(1-z)-70*ss(0,1.6,t)],[0,z,1920*(1-z)]];f_=e(w(5,'feeling'));g=(1-ss(.1,.8,t))+ss(f_-.25,f_+.15,t)
    img=six(i,A,min(g,1),Z,DARK+ramp(v));k=ss(D-.60,D-.10,t)
    if k>0:
        cx,cy=540+150*k,960-635*k;rw,rh=1080-280*k,1920-1350*k;z2=1-.42*k;f2=cv2.warpAffine(img,np.float32([[z2,0,cx-540*z2],[0,z2,cy-(960-120*k)*z2]]),(W,H),borderMode=cv2.BORDER_REPLICATE);m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(rrect(cx,cy,rw,rh,8+92*k,4*k)*16)],255,cv2.LINE_AA,4);m=m.astype('f4')[...,None]/255;h=lift(rf('s08',27).astype('f4'))*ss(.25,.9,k);img=f2*m*(1-.35*ss(.8,1,k))+h*(1-m)+h*m*.35*ss(.8,1,k)
    return img
def rrect(cx,cy,w_,h,r,an):
    P=[]
    for sx,sy,a0 in((1,-1,-90),(1,1,0),(-1,1,90),(-1,-1,180)):
        for a in np.linspace(a0,a0+90,10):a=math.radians(a);P.append((sx*(w_/2-r)+r*math.cos(a),sy*(h/2-r)+r*math.sin(a)))
    c_,s_=math.cos(math.radians(an)),math.sin(math.radians(an));return np.array([(cx+x*c_-y*s_,cy+x*s_+y*c_) for x,y in P])
def s07(t,D,e):return rf('s07',t*30+4).astype('f4')
def lens(f,k,col):
    """light on the face of the headset (pale grey plate)"""
    g=cv2.cvtColor(np.clip(f,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV);m=((g[...,1]<70)&(g[...,2]>58)&(YY<1150)).astype(np.uint8);n,lb,st,_=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((15,15))));
    if n<2:return f
    m=(lb==1+np.argmax(st[1:,4])).astype('f4');s=cv2.GaussianBlur(m,(0,0),5)[...,None];gl=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(270,480)),(0,0),22),(W,H))[...,None]
    c=caus(XX/210,YY/210,0)[...,None] if False else 1;return f*(1-.35*k*s)+np.array(col,'f4')*(s*.62*c+gl*.30)*k
def s08(t,D,e):return lift(rf('s08',27+t*30).astype('f4'))
def lift(f,k=1.35,g=.80):return 255*np.power(np.clip(f/255.,0,1),g)*min(k,1.12)
PLACES=lambda:[glass(at('C1',60),420),glass(at('C2E',20),520),glass(rf('s04',20).astype('f4'),900),glass(rf('s33',20).astype('f4'),720)]
def s08b(t,D,e):
    """he turns, and one place after another passes over the glass; the last one is the aquarium and we go in"""
    i=t*30;f=lift(rf('s08b',i).astype('f4'));q=box('s08b',i);a0=e(w(7,'around'))-.25;st=(D-.62-a0)/4;k=(t-a0)/max(st,.1);P=PLACES();j=int(np.clip(k,0,4));A=glass(at('A_K1',0),520);sh=lambda p,x:np.roll(p,int(x),1);im=(P+[A])[j].astype('f4');nx=min(max((k-j)*st/.10,0),1)
    if j>0 and nx<1 and k<4.99:im=im*nx+(P+[A])[j-1]*(1-nx)
    z=1.12-.06*max(k-j,0) if j<4 else 1;h_,w0=im.shape[:2];im=cv2.warpAffine(im,np.float32([[z,0,w0/2*(1-z)],[0,z,h_/2*(1-z)]]),(w0,h_));o=plate(f,q,im,ss(a0-.12,a0+.05,t));return into(o,q,ss(D-.50,D,t))
def s17a(t,D,e):
    """he looks for it: on the glass the aquarium blurs and goes out"""
    i=t*30;f=lift(rf('s17a',i).astype('f4'));q=box('s17a',i);im=glass(at('A_K1',60),520);b=1+14*ss(.1,D,t);im=cv2.GaussianBlur(im,(0,0),b);fl=1-.80*ss(.25,D-.15,t);return plate(f,q,im*fl,1.)
def s29a(t,D,e):
    a=ss(.1,.7,t);return push(twin('s29a',t*30,12,scaleat(.96,-290),a),1.02+.03*t/D)
def s19a(t,D,e):
    """two plans on the glass, the same; the outlines of the couches he just saw become them"""
    i=t*30;f=lift(rf('s19a',i).astype('f4'));q=box('s19a',i);v=np.zeros((400,740),'f4');p=plan(170);a=ss(.10,.45,t);b=ss(.40,.80,t);l_=e(w(14,'layout'));x=175-70*0;paste(v,p,250,200,a);paste(v,p,490,200,b);v*=1+.6*math.sin(min(max(t-l_,0)*4,math.pi));o=plate(f,q,ramp(v+cv2.GaussianBlur(v,(0,0),6)*.8)+np.array([26,22,14],'f4'),1.,.35);g=1-ss(0,.40,t)
    return o+ramp(k4x(229)*.7)*g if g>0 else o
def s09(t,D,e):return at('A_K1',min((t*30),114))
def s10(t,D,e):
    """on the glass: the aquarium, one place after another, and a waiting room comes on; we go in"""
    i=t*30+2;f=lift(rf('s10',i).astype('f4'));q=box('s10',i);P=[glass(at('A_K1',110),520)]+PLACES()[:3]+[glass(at('B_K1',0),560)];T=np.array([0,.13,.22,.31,.40]);j=int(np.searchsorted(T,t+1e-6)-1);j=min(max(j,0),4);im=P[j].astype('f4');n=min((t-T[j])/.05,1) if j else 1
    if n<1:im=im*n+cv2.resize(P[j-1],(im.shape[1],im.shape[0])).astype('f4')*(1-n)
    return into(plate(f,q,im,1.),q,ss(.62*D,D,t))
def s11(t,D,e):return at('B_K1',min((t*30),131))
def s12(t,D,e):
    i=t*30;a,b=fr('A_K2',i),fr('B_K2',i);return np.vstack([a,b])
KT=lambda t:min((t*30),83)/101.
def s13(t,D,e):
    """one line goes down through both rooms at once and leaves only their bones"""
    from shots import K2
    x0=e(w(10,'strip'));x1=e(w(10,'down'))+.25;i=min((END['s12']-BEG['s12']+t)*30,77);L=-20+1960*ss(x0,x1,t)**1.05;b=np.vstack([fr('A_K2',i),fr('B_K2',i)])
    if L<0:return b
    u=K2(i/77.);x=lambda k:soft(sum(X().xray(skel(*k),u,W,960,1,seed=j,layers=12,clip=lambda p:p.y<2.85) for j in range(3))/3*1.15);v=np.vstack([x(('A','all')),x(('B','all'))]);v=v+cv2.GaussianBlur(v,(0,0),9)*.35;m=(YY<L)[...,None];o=np.where(m,DARK+ramp(v),b);o[956:964]=o[956:964]*.2;return scanline(o,L,1-ss(1900,1935,L))
def X2(u):
    from shots import mix,ez
    q=ez(min(max(u,0),1));return (mix((-.1,1.75,.0),(.0,8.2,-1.9),q),mix((0,.7,5.6),(0,.2,4.9),q),74-14*q)
def s14(t,D,e):
    from shots import K3
    d13=END['s13']-BEG['s13'];cam=X2(ss(0,D*.92,t)) if True else 0;c0=K3(KT(d13));k=ss(0,.9,t);cam=(tuple(np.array(c0[0])*(1-k)+np.array(cam[0])*k),tuple(np.array(c0[1])*(1-k)+np.array(cam[1])*k),c0[2]*(1-k)+cam[2]*k)
    c=ss(e(w(11,'couch'))-.45,e(w(11,'couch'))-.05,t);v=soft(xpass(('B','room'),cam,.55,clip=lambda p:p.y<2.85)+xpass(('B','units'),cam,.9+1.0*c));t0=.05;t1=e(w(11,'tank'))+.45;wh=np.zeros((H,W),'f4')
    for j,i in enumerate((0,2,1,3,4)):
        a=t0+(t1-t0-.42)*j/4;q=min(max((t-a)/.42,0),1)
        if t<a:continue
        dy=2.6*(1-q)**2.2;cc=((cam[0][0],cam[0][1]-dy,cam[0][2]),(cam[1][0],cam[1][1]-dy,cam[1][2]),cam[2]);wh+=X().xray(skel('T',i),cc,W,H,2,layers=9)*ss(0,.35,q)*(1+1.2*math.exp(-max(t-a-.42,0)*7)*(q>=1))
    wh=(wh+cv2.GaussianBlur(wh,(0,0),9)*.6)*(1-.80*c);return DARK+ramp(v)+np.array([255,250,240],'f4')*np.clip(1-np.exp(-wh*.8),0,.92)[...,None]
def s15(t,D,e):
    from shots import TOP
    N=95;i=min((t*30),N);cam=TOP(i/N);a,b=at('A_TOP',i),at('B_TOP',i);sm=e(w(11,'same'));L=-30+1990*ss(.25,1.15,t);img=np.where((YY<L)[...,None],b,a)
    L2=-30+1990*ss(sm+.55,sm+1.25,t);img=np.where((YY<L2)[...,None],a,img)
    for q in(L,L2):
        if 0<q<1930:img=scanline(img,q)
    u=ss(sm-.05,sm+.5,t)
    if u>0:
        v=sum(poly(partial(P,u),1.,False,5) for P in rect_units(cam));img=img*(1-.25*u)+ramp(v*1.2)
    return img
def s16(t,D,e):
    from shots import mix
    u=t/D;cam=(mix((-.5,1.35,-1.2),(.15,1.35,-.2),.5*u+.5*ss(0,1,u)),mix((.2,.75,8),(0,.8,9),u),66);k=1-ss(e(w(12,'same'))-.12,e(w(12,'same'))+.25,t);v=soft(xpass(('B','units'),cam,1.05*(1-.85*k),clip=lambda p:p.z>.9)+xpass(('E',),cam,.8,clip=lambda p:p.z>.9));wh=sum(X().xray(skel('T',j),cam,W,H,2,layers=9) for j in range(5))*k if k>.01 else 0;bg=DARK+ramp(v)+(np.array([255,250,240],'f4')*np.clip(1-np.exp(-(wh+cv2.GaussianBlur(wh,(0,0),9)*.6)*.8),0,.92)[...,None] if k>.01 else 0)
    i=10+t*24;f=rf('s01',i).astype('f4');m=mk('s01',i);m=np.clip((cv2.GaussianBlur(cv2.erode(m,np.ones((5,5))),(0,0),2.2)-.12)/.8,0,1)[...,None];lum=f.mean(-1,keepdims=True);g=(f*.55+lum*.45)*np.array([.98,.80,.62],'f4')*.62;d=cv2.distanceTransform((m[...,0]>.5).astype(np.uint8),cv2.DIST_L2,3);rim=(np.exp(-d/16.)*(m[...,0]))[...,None];g=g+MINT*rim*.42;return bg*(1-m)+g*m
def k4x(i):
    from shots import K4
    return xpass(('B','units'),K4(i/233.),.8)*.5+xpass(('E',),K4(i/233.),.9)*.7+sum(poly(P,.5,True,3) for P in rect_units(K4(i/233.),.02))
def s17(t,D,e):
    i=min(((BEG['s17']-BEG['s17a']+t)*30),98);a=ss(D-.9,D-.1,t);f=at('A_K4',i);return f*(1-.9*a)+DARK*.8*a+(ramp(k4x(i)*.8)*a if a>0 else 0)
def s18(t,D,e):
    """the waiting room rises over the lines that stayed; on 'déjà vu' the line comes back and the old layout is under it"""
    i=min(((END['s17']-BEG['s17a']+t)*30),229);dv=e(w(13,'déjà'));b=at('B_K4',max(i,96));L1=1960-2010*ss(.25,1.05,t);L2=-40+2000*ss(dv-.12,dv+.42,t);back=ss(dv+.85,D+.1,t)
    v=ramp(k4x(i)*.8) if L1>-30 or L2>-30 else 0;up=(YY>L1).astype('f4')[...,None];o=(DARK*.8+v)*(1-up)+b*up
    if L2>-30:m=(YY<L2).astype('f4')[...,None]*(1-.75*back);o=o*(1-.62*m)+v*1.25*m
    for q in(L1,L2):
        if -20<q<1935:o=scanline(o,q)
    return o
def s19(t,D,e):
    from shots import W1
    import props;i=min((t*30),155);img=at('W1',i);cam=W1(i/155.);TW,TH,TD,TY=props.TW,props.TH,props.TD,props.TY;ks=[q for q,_ in TM[14][2]]
    a27=e(w(14,'27'));a17=e(TM[14][2][-1][1])
    for (x,z),lv,t0 in zip(props.TKS,(.27,.17),(a27+.10,a17-.10)):
        q=max(t-t0,0);y=TY+TH*lv*(1-math.exp(-q*3.4)*(math.cos(q*5.2)))*(q>0);y=min(y,TY+TH*lv*1.05)
        if q<=0:continue
        sl=.012*math.exp(-q*1.8)*math.sin(q*9);c,_=pj(cam,[(x-TW,y-sl,-TD),(x+TW,y+sl,-TD),(x+TW,y+sl,TD),(x-TW,y-sl,TD),(x-TW,TY,-TD),(x+TW,TY,-TD)])
        m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(c[[0,1,5,4]]*16)],255,cv2.LINE_AA,4);m=m.astype('f4')[...,None]/255;s=np.zeros((H,W),np.uint8);cv2.fillPoly(s,[np.int32(c[[0,1,2,3]]*16)],255,cv2.LINE_AA,4);s=s.astype('f4')[...,None]/255
        ca=(np.abs(np.sin(XX/46+np.sin(YY/39+t*1.7)+t*1.3)+np.sin(YY/52-t*1.1+np.sin(XX/61)))<.16).astype('f4');ca=cv2.GaussianBlur(ca,(0,0),5)[...,None]
        img=img*(1-m)+(img*np.array([.98,.70,.16],'f4')*(.62+.5*ca)+np.array([34,18,2],'f4'))*m;img=img*(1-s*.75)+np.array([250,232,170],'f4')*s*.62;img+=ramp(poly(c[[0,1]],.55,False,3))
    tk=np.zeros((H,W),np.uint8)
    for (x,z),sg in zip(props.TKS,(1,-1)):   # same scale on both tanks, on the edge that faces the other one
        for k in range(21):
            y=TY+TH*k/20;ln=.075 if k%5==0 else .035;a_,_=pj(cam,[(x+sg*(TW-.012),y,-TD-.003),(x+sg*(TW-.012-ln),y,-TD-.003)]);cv2.line(tk,tuple(np.int32(a_[0]*16)),tuple(np.int32(a_[1]*16)),255,4,cv2.LINE_AA,4)
    img=img*(1-tk.astype('f4')[...,None]/255*.8)
    q_=e(w(14,'with',1))-.12;z_=1+.32*(1-ss(q_-.22,q_+.50,t));cx_,cy_=50,330
    if z_>1.0005:img=push(img,z_,cx_,cy_)   # first tank close, then both
    v=np.zeros((H,W),'f4');LB=[(.12,.70,.55,.80),(.68,.45,.88,.70),(.15,.30,.33,.55),(.42,.10,.62,.30),(.70,.12,.90,.24)];g_=ss(.02,.55,t);q0=box('s19a',(BEG['s19']-BEG['s19a'])*30);sc=q0[2]/740
    for k,(x,z) in enumerate(props.TKS):
        o=1. if k==0 else ss(a17-1.0,a17-.6,t)
        for j,dx in enumerate((-.125,.125)):
            p,_=pj(cam,[(x+dx,.62,-.42)]);p=p[0]*z_+np.array([cx_,cy_])*(1-z_);sz=118*z_
            if k==0:p0=np.array([q0[0]+(250-370+240*j)*sc,q0[1]]);p=p0*(1-g_)+p*g_;sz=170*sc*(1-g_)+sz*g_
            p=np.array([p[0],min(p[1],1690)])
            if o>0:paste(v,plan(int(round(sz/2))*2,None if k==0 or j==0 else LB),p[0],p[1],o*.95)
    return img+ramp(v+cv2.GaussianBlur(v,(0,0),8)*.7)
def s20(t,D,e):
    i=(t*30*min(1,72/(D*30)));f=rf('s20',i).astype('f4');m=mk('s20',i);b=e(w(15,'part'));ys,xs=np.where(cv2.resize(m,(270,480))>.6);top=np.percentile(ys,1)*4;y1=top+430;cols=np.where((cv2.resize(m,(270,480))>.6)[int(top/4):int(top/4)+60].any(0))[0];cx=(cols.min()+cols.max())*2 if len(cols) else 540
    L=W+40-(W+80)*ss(b-.25,b+.45,t);L2=W+99;on=(XX>L).astype('f4');hd=on*np.clip((y1-YY)/90,0,1)*1.;g=ghost(rf('s20',i),m)
    img=f*(1-.80*(hd*m)[...,None])+g*(hd*m)[...,None]*.85
    p=np.zeros((H,W),'f4');paste(p,plan(150),cx,top+215);p*=on*m;img=img+ramp((p+cv2.GaussianBlur(p,(0,0),7))*1.2)
    for q in(L,L2):
        if -20<q<W+20:img=scanline(img,q,.9*1.,False)
    return img
def fog(t,s=1.):
    v=0
    for a,b,c in((1/310,1/270,.35),(1/170,1/190,-.5),(1/95,1/88,.7)):v=v+np.sin(XX*a*s*2+np.sin(YY*b*2+t*c)*1.6+t*c)*np.cos(YY*b*s*2-t*c*.8+np.sin(XX*a*1.7))*(300*a+.2)
    return np.clip(v*.5+.5,0,1)
def s21(t,D,e):
    """inside his head: the shape of the room. The picture of the aquarium tries to stay on it and slips off"""
    a=math.radians(-24+40*ss(0,D,t)*.5+20*t/D);r=6.4;cam=((math.sin(a)*r,3.5,5.0-math.cos(a)*r),(0,.45,5.0),56);v=soft(xpass(('B','units'),cam,1.35)+xpass(('E',),cam,.9));n=e(w(16,'not'));img=DARK+ramp(v);k=ss(n-.55,n-.1,t)
    if k>0:
        s_=np.clip(cv2.GaussianBlur(cv2.resize(v,(270,480)),(0,0),5)*2.6,0,1);s_=cv2.resize(s_,(W,H));u=max(t-n,0);dy=1500*max(u-.10,0)**2*2.2
        P=cv2.warpAffine(cv2.resize(at('A_K1',100)[430:1330],(W,1100)),np.float32([[1,0,0],[0,1,420+dy]]),(W,H));m=(s_*k*(YY>420+dy)*(YY<1520+dy))[...,None];img=img*(1-.7*m)+P*1.25*m
    z=ss(0,.85,t)
    if z<1:
        i=72/2.4*2.4;s=1+2.6*z*z;h=cv2.resize(mk('s20',72),(W,H));ed=cv2.morphologyEx(cv2.GaussianBlur(h,(0,0),2),cv2.MORPH_GRADIENT,np.ones((5,5)));ys,xs=np.where(h>.6);cx,cy=float(np.median(xs[ys<ys.min()+300])),float(ys.min()+215);M=np.float32([[s,0,540*z+cx*(1-z)-cx*s],[0,s,820*z+cy*(1-z)-cy*s]]);hm=cv2.warpAffine(h,M,(W,H));ed=cv2.warpAffine(ed,M,(W,H));hm=hm[...,None]
        img=img*(hm*(.35+.65*z)+(1-hm)*z)+DARK*(1-z)*.6+ramp((ed+cv2.GaussianBlur(ed,(0,0),12)*.7)*(1-z)*1.4)
    return img
def s22(t,D,e):
    """his head holds the aquarium, out of focus; on 'without' the picture goes and the glow of the feeling stays"""
    i=t*30*min(1,100/(D*30));f=rf('s07',i);m=mk('s07',i);G=ghost(f,m);a=1-ss(e(w(16,'without'))-.2,e(w(16,'without'))+.45,t);sm=cv2.resize(m,(270,480))>.6;ys,xs=np.where(sm);top=np.percentile(ys,.5)*4;hx=np.where(sm[int(top/4)+8:int(top/4)+70].any(0))[0];cx=(hx.min()+hx.max())*2;cy=top+230
    if 'hx' not in _v:_v['hx']=[]
    _v['hx'].append((cx,cy));cx,cy=np.mean(_v['hx'][-10:],0)
    if 'mem' not in _v:_v['mem']=cv2.GaussianBlur(cv2.resize(at('A_K1',110)[330:1270],(720,640)),(0,0),7)*1.35
    img=f.astype('f4')*.30*(1-m[...,None]*.6)+G*.75;P=cv2.warpAffine(_v['mem'],np.float32([[1,0,cx-360],[0,1,cy-300]]),(W,H));hd=cv2.GaussianBlur(cv2.resize(cv2.erode(cv2.resize(m,(540,960)),np.ones((13,13))),(W,H)),(0,0),7)*np.clip((cy+215-YY)/70,0,1);k=(hd*a)[...,None]
    img=img*(1-k*.92)+P*k*1.0;glow=np.exp(-(((XX-cx)/250)**2+((YY-cy)/280)**2))*hd;return img+ramp(glow*(.25+.45*(1-a)*(.75+.25*math.sin(t*5))))
def depthring(k):return np.hypot((XX-540)/1.05,(YY-770))*k
def ahead(f,L):
    """above the mint line, what he has not reached yet is already its own lines"""
    if L<=0:return f.astype('f4')
    m=(YY<L).astype('f4')[...,None];l=lines(f,1.35);l[1890:]=0;o=f.astype('f4')*(1-.72*m)+l*m;return scanline(o,L,1-ss(1880,1935,L))
def s23(t,D,e):
    """his double is already several steps up"""
    i=t*30;n=e(w(17,'knew'));k=ss(n-.02,n+.30,t);d=ss(n-.7,n,t);f=clean(rf('s23',i)).astype('f4')*(1.12-.50*d);return twin2('s23',i,12,[[.70,0,-100],[0,.70,-12]],k,True,f,.10,False)
def clean(f):
    """no brand on the shoe"""
    h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);m=(((h[...,0]<7)|(h[...,0]>172))&(h[...,1]>165)&(h[...,2]>60)).astype('f4');m=cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))),(0,0),4)[...,None];g=f.mean(-1,keepdims=True)*.55*np.array([.9,1,1.1]);return (f*(1-m)+g*m).astype(np.uint8)
def s24(t,D,e):
    """under the name of the channel the line goes down and leaves the place in bones; his double turns the corner first"""
    i=t*30;f=clean(rf('s24',i));L=-40+2000*ss(e(w(18,'where'))-.10,e(w(18,'where'))+.42,t);m=(YY<L).astype('f4')[...,None];g=f.astype('f4')*.62
    if L>-30:g=g*(1-.55*m)+lines(f,1.3)*clear(f)[...,None]*m
    o=twin2('s24',i,17.8,[[.70+.05*t/D,0,-100],[0,.70+.05*t/D,-12]],1-ss(1.98,2.24,t),True,g,.10,False);return scanline(o,L,1-ss(1880,1935,L)) if L>-30 else o
def s25(t,D,e):
    """what they tested: left or right? on the glass; then we go into the tour"""
    i=t*30;f=lift(rf('s25',i).astype('f4'));q=box('s25',i);v=np.zeros((400,740),'f4');T0=.18
    for j,sg in enumerate((-1,1)):
        a=ss(T0+.24*j,T0+.24*j+.16,t);x=370+sg*175;ar=np.array([(-95,0),(95,0),(30,-68),(95,0),(30,68)],float)*[sg,1]+[x,200];c0=np.zeros((400,740),np.uint8);cv2.polylines(c0,[np.int32(ar*16)],False,255,24,cv2.LINE_AA,4);v+=c0/255.*a
    k=ss(D-.55,D-.18,t);pic=ramp(v+cv2.GaussianBlur(v,(0,0),9)*.7)+np.array([26,22,14],'f4');c1=glass(at('C1',C1_(0,1)),420);c1=cv2.resize(c1,(740,400));o=plate(f,q,pic*(1-k)+c1*k,1.,.3);return into(o,q,ss(D-.5,D,t))
_c1=[]
def C1_(t,D):
    """the tour at an even turning speed, starting when the corridor opens"""
    if not _c1:
        import shots;a=14;n=np.arange(a,125.01,.5);d=[]
        for j in n:
            p,q,_=shots.R['C1'][1](j/125.);d.append(np.array(q,float)-np.array(p,float))
        d=np.array(d);y=np.unwrap(np.arctan2(d[:,0],d[:,2]));s=np.r_[0,np.cumsum(.011+np.abs(np.diff(y)))];_c1.append((s/s[-1],n))
    return float(np.interp(min(max(t/D,0),1),*_c1[0]))
def thread(cam,scn,h=0.,s0=0,s1=99,k=1.):
    """the mint thread on the floor along the walk line; hidden where a wall hides it"""
    import props
    from lib import mi
    P=np.array(props.PTS,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s=np.linspace(s0,min(s1,L[-1]-2.6),700);q=np.stack([np.interp(s,L,P[:,0]),np.full(700,.015+h),np.interp(s,L,P[:,1])],1);kr=np.exp(-.5*(np.arange(-24,25)/9)**2);kr/=kr.sum();q[:,0]=np.convolve(np.pad(q[:,0],24,'edge'),kr,'valid');q[:,2]=np.convolve(np.pad(q[:,2],24,'edge'),kr,'valid')
    xy,z=pj(cam,q);o=np.array(cam[0]);d=q-o;n=np.linalg.norm(d,axis=1);vis=np.ones(700,bool)
    if scn is not None:
        hit=scn.sc.ray_intersect(mi.Ray3f(mi.Point3f(*[mi.Float(np.full(700,c,'f4')) for c in o]),mi.Vector3f(*[mi.Float((d[:,j]/n).astype('f4')) for j in range(3)])));vis=np.array(hit.t)>n*.985-.05
    v=np.zeros((H,W),'f4');c=np.zeros((H,W),np.uint8)
    for i in range(699):
        if z[i]>.15 and z[i+1]>.15 and (vis[i] or h>.05) and (vis[i+1] or h>.05):
            a,b=xy[i],xy[i+1]
            if max(abs(a).max(),abs(b).max())<6000:cv2.line(c,tuple(np.int32(a*16)),tuple(np.int32(b*16)),255,int(np.clip(26/z[i],2,26)),cv2.LINE_AA,4)
    c=c.astype('f4')/255;return (c+cv2.GaussianBlur(c,(0,0),12)*1.1)*k
def geo(n):
    if ('g',n) not in _x:
        import shots;_x.clear();_x[('g',n)]=shots.scene(n)
    return _x[('g',n)]
def s26(t,D,e):
    import shots;i=C1_(t,D);cam=shots.R['C1'][1](i/125.);v=thread(cam,geo('gal'),0,0,99);f=at('C1',i);g=f.mean(-1,keepdims=True);f=(g+(f-g)*.66)*np.array([1.10,1.0,.92],'f4');return f+ramp(v*.95)   # quieter brick, so the thread leads
def s27(t,D,e):
    """the tour from above, with its line; the line stays and the place becomes another"""
    from shots import C2H
    i=44*(.45*t/D+.55*ss(0,D,t));n=e(w(19,'new'));v=thread(C2H(i/107.),None,2.75-.45*ss(n,n+.5,t),0,99,1.);a=at('CT',i);b=at('C2H',i);L=-40+2010*ss(n-.15,n+.50,t);f=np.where((YY<L)[...,None],b*.92,a);f=f+ramp(v*1.15);return scanline(f,L,1-ss(1880,1935,L)) if L>-30 else f
def fork(k,l,r,dim=1.):
    """the stop before the last turn. l, r: light and thread on each way"""
    f=at('C2E',min(k,148))*dim;gl=np.clip((330-XX)/300,0,1)*np.clip(1-np.abs(YY-900)/760,0,1);gr=np.clip((XX-750)/300,0,1)*np.clip(1-np.abs(YY-900)/760,0,1);warm=np.array([.55,.95,1.15],'f4');f=f*(1+(gl*l+gr*r)[...,None]*warm*1.75);v=np.zeros((H,W),'f4')
    for u,sg in((l,-1),(r,1)):
        if u>.01:
            P=np.array([(540,1960),(540,1400),(540+sg*60,1366),(540+sg*700,1350)],float);v+=poly(partial(np.vstack([P,P[::-1]]),.5*u),1.,False,9)
    return f+ramp(v)
def s28(t,D,e):
    st=e(w(20,'stopped'));l,r=e(w(20,'left')),e(w(20,'right'));k=lambda a:ss(a-.12,a+.25,t);f=fork(t*30,k(l)*(1-.75*k(r)),k(r),1-.36*ss(st+.02,st+.14,t));z=1+.26*ss(l-.30,l+.12,t);x=540-540*ss(l-.30,l+.12,t)+1080*ss(r-.16,r+.26,t)   # he looks left, then right
    return push(f,z,x,900) if z>1.0005 else f
def s29a(t,D,e):
    """he is at the fork; his double already leans to one side"""
    a=ss(.05,.6,t);b=fork(148,0,.55,.64);j=6+t*20;A=np.float32([[.50,0,560+70*ss(.3,D,t)],[0,.50,560]]);w_=lambda x:cv2.warpAffine(x,A,(W,H));g=w_(ghost(rf('s30',j),mk('s30',j))*np.clip((1880-YY)/420,0,1)[...,None]);mg=w_(mk('s30',j)*np.clip((1880-YY)/420,0,1))[...,None];b=b*(1-.55*mg*a)+g*a;b=push(b,1+.05*t/D,700,900);return shoulder(b,'s32',t*30,-190,640,1.12,.85,6,1,(.95,1.0,.92))
def s30(t,D,e):
    """were they right? the way is lit, the double goes, he looks after it"""
    j=26+t*14;u=ss(.1,D,t);A=np.float32([[.50-.08*u,0,630+330*u],[0,.50-.08*u,560+40*u]]);w_=lambda x:cv2.warpAffine(x,A,(W,H));o=1-ss(.62*D,.95*D,t);g=w_(ghost(rf('s30',j),mk('s30',j))*np.clip((1880-YY)/420,0,1)[...,None]);mg=w_(mk('s30',j)*np.clip((1880-YY)/420,0,1))[...,None];b=fork(148,0,1,.64);b=b*(1-.55*mg*o)+g*o;b=push(b,1.05+.22*ss(0,D,t),860,900);return shoulder(b,'s32',66+t*24,-150,640,1.12,.85,6,1,(.95,1.0,.92))
def s29(t,D,e):
    """nine people at the same fork, seen as he was: about half of them light up and point"""
    hf=e(w(21,'half'));b=push(fork(148,0,0,.64-.22*ss(0,.4,t)),1+.05*t/D,540,900);on=[1,0,1,0,1,0,1,0,1];sd=[-1,1,1,1,1,1,-1,-1,1]
    for r,(n,s,top,x0,dx) in enumerate(((4,.30,860,165,250),(5,.40,1130,125,207))):
        for j in range(n):
            q=r*4+j;u=ss(hf-.05+.05*q,hf+.35+.05*q,t)*on[q];i=8+((q*17)%46)+t*14;fl=-1 if q%2 else 1;cx=x0+dx*j;cy=top-330*s+(q%3)*14;A=np.float32([[s*fl,0,cx-540*s*fl+sd[q]*22*u],[0,s,cy]]);ap=ss(.03*q-.05,.03*q+.25,t)
            edge=(np.clip(XX/170,0,1)*np.clip((1079-XX)/170,0,1));M0=mk('s32',i)*edge;m=cv2.warpAffine(M0,A,(W,H));g=cv2.warpAffine(ghost(rf('s32',i),M0)*edge[...,None],A,(W,H));fd=np.clip((1800-YY)/260,0,1)*ap;m=(m*fd)[...,None];b=b*(1-m*.96)+DARK*m*.55+g*fd[...,None]*(.16+.95*u)
            if u>0:ar=np.array([(-60,0),(60,0),(16,-40),(60,0),(16,40)],float)*[sd[q],1]*(.65+s)+[cx+sd[q]*22,cy+(150*s if r==0 else 1080*s)-(70 if r==0 else 0)];b=b+ramp(poly(ar,1.2,False,11))*u
    return b
def s31(t,D,e):
    land=2.2;g=e(TM[23][2][-1][1])+.25;f=at('G1',min(max(((t-g+land)*30),16),95));r_=np.maximum(f[...,2],f[...,0]);ex=np.maximum(f[...,1]-1.06*r_,0)*np.clip((YY-770)/40,0,1)*.88   # metal reflects the hedge, but it must stay a silver coin
    f=f.copy();f[...,1]-=ex*.72;f[...,0]+=ex*.24;f[...,2]+=ex*.30;w_=(np.clip(ex/10,0,1)*.62)[...,None];f=f*(1-w_)+f.mean(-1,keepdims=True)*np.array([1.16,1.14,1.12],'f4')*w_;return push(f,1.0+.045*t/D,430,1060)
def s32(t,D,e):
    c=e(w(24,"can't"));k=1-ss(c-.1,c+.75,t);lag=13*k;o=1-ss(c+.75,c+1.15,t);i=t*30
    f=rf('s32',i).astype('f4')
    if o<=0:return f
    q=1-ss(.05,.45,k);A=twin2('s32',i,lag,scaleat(1-.06*k,300*k,540,1500),o,True) if q<1 else f   # the double slides in behind him, then he lights up and lets go: no jump
    return A if q<=0 else A*(1-q)+(f*(1-.3*o*mk('s32',i)[...,None])+ghost(f.astype(np.uint8),mk('s32',i))*o*.8)*q
def s33(t,D,e):
    f=rf('s33',t*30).astype('f4');a=e(w(25,'but'));L=-40+2000*ss(a-.40,a+.55,t);
    S_=lambda x:shoulder(x,'s32',62+t*26,-260-560*(1-ss(-.1,.55,t)),760,1.12,.85,7)
    if L<=0:return S_(f)
    m=(YY<L)[...,None];return S_(scanline(np.where(m,f*.42+lines(rf('s33',t*30),1.15),f),L,float(L<1935)))
def s34(t,D,e):
    """the bedroom's lines wait below; above, places he has been in come one by one; the third falls exactly on it, and is gone before he can see which it was"""
    import many;b_,cw=e(w(25,'before')),e(w(25,"can't"));R_=many.rooms();cam=((-.25,1.9,-3.9),(-.22,1.05,5),67);x=lambda k:X().xray(R_[k],cam,W,H,2,layers=12,fade=.012,pw=1.2,base=.10)
    if 'rx' not in _v:_v['rx']={k:x(k) for k in('bed','a','b')}
    r=_v['rx'];sh=lambda v,s,dy,dx=0:cv2.warpAffine(v,np.float32([[s,0,540*(1-s)+dx],[0,s,960*(1-s)+dy]]),(W,H));u=ss(0,.55,t);M=sh(r['bed'],1-.20*u,400*u);T1=max(b_-.62,.95);v=M*(.75+.25*(1-u));dyT=-285
    for k,(a,z) in zip(('a','b'),((.30,(.30+T1)/2),((.30+T1)/2,T1))):
        o=ss(a,a+.14,t)*(1-ss(z-.06,z+.08,t));v=v+sh(r[k],.80,dyT-60*(1-ss(a,a+.25,t))+50*ss(z-.1,z+.1,t))*o*.62 if o>0 else v
    o=ss(T1,T1+.14,t);d=ss(b_-.18,b_+.28,t)**1.3;gone=ss(cw+.05,cw+.75,t);hit=math.exp(-max(t-b_-.28,0)*3.0)*(t>b_+.2)
    if o>0:
        top=sh(r['bed'],.80,dyT*(1-d)+400*d-420*gone);n=np.clip((np.sin(YY*.13+np.sin(XX*.02)*3+t*3)*.5+.5)+1.05-gone*2.1,0,1);v=v+top*o*(1.05+.9*hit)*n
    img=DARK*.7+ramp(v+cv2.GaussianBlur(np.minimum(v,1.3),(0,0),9)*.6);k=ss(D-.35,D,t);return img*(1-.55*k)
def room4(t,fade=0.):
    """the new empty room again, over his shoulder"""
    return rf('s04',6+t*24).astype('f4')*(1-.30*fade)
def s35(t,D,e):
    """the same couches are tried in this place: they do not fit, here or there"""
    f=room4(t,ss(.05,.4,t));a=e(w(26,'always'));v=0
    for x,t0,t1 in((-1.25,.10,a+.28),(1.15,a+.30,D+.2)):
        o=ss(t0,t0+.16,t)*(1-ss(t1-.10,t1+.06,t))
        if o>0:cam=((x+.10*(1-ss(t0,t0+.4,t)),1.75,1.2),(x-.05,.55,5.4),64);v=v+soft(xpass(('B','units'),cam,1.35)+xpass(('E',),cam,.8))*o
    v=v if not np.isscalar(v) else np.zeros((H,W),'f4');return shoulder(f*(1-.30*np.clip(v,0,1)[...,None])+ramp(v),'s32',t*26,-300,900,1.12,.95,6)
def s36(t,D,e):
    """a plan begins to draw itself and stops: that part is not known"""
    t0=END['s35']-BEG['s35'];f=room4(t0+t,1);u=ss(-.05,.62,t)*.52;p=plan(420);h_=p.shape[0];p=p*np.clip((u*h_-np.arange(h_,dtype='f4'))/6,0,1)[:,None];v=np.zeros((H,W),'f4');paste(v,p,450,600,1-.45*(math.sin(t*38)>.4)*(t>.62)*(t<.95));y=600-h_/2+u*h_
    if t<.66:v+=np.exp(-((YY-y)/2.4)**2)*np.clip((235-np.abs(XX-450))/20,0,1)
    return shoulder(f*(1-.25*np.exp(-(((XX-450)/330)**2+((YY-600)/520)**2)))[...,None]+ramp(v+cv2.GaussianBlur(v,(0,0),10)*.8),'s32',(t0+t)*26,-300,900,1.12,.95,6)
def s37(t,D,e):
    from shots import DOLL
    i=min(18+(t*30)*83/(D*30-14),101);cam=DOLL(i/101.);f=at('B_DOLL',i);g=geo('Bt');from lib import mi;import lib
    F_=lib.Film.__new__(lib.Film);F_.S=g;P,n=lib.Film.center(F_,cam,W,H);sky=(P[...,0]>5e3);b=e(w(27,'cause'));h=-.1+3.1*ss(b-.1,b+.9,t);v=xpass(('E','grid'),cam,.8,fade=.02);wall=(np.abs(np.abs(P[...,0])-2.15)<.13)|(P[...,2]<.06)|(P[...,2]>9.54);kill=((P[...,1]<h)&wall).astype('f4');kill=cv2.GaussianBlur(kill,(0,0),1.2)[...,None]
    img=np.where(sky[...,None],DARK,f);img=img*(1-kill*.86)+DARK*kill*.5;vis=np.where(sky,1,kill[...,0]);bx=np.zeros((H,W),'f4')
    for gx in(-14.4,-7.2,7.2,14.4,0):   # the causes nobody has tested: the same grid, dark boxes
        for gz in(0,16,32):
            if gx==0 and gz==0:continue
            C=[(gx+sx*2.15,y,gz+z) for y in(0,2.9) for sx,z in((-1,0),(1,0),(1,9.6),(-1,9.6))];xy,zz=pj(cam,C)
            for p_,q_ in((0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)):
                if zz[p_]>.6 and zz[q_]>.6 and max(np.abs(xy[p_]).max(),np.abs(xy[q_]).max())<5000:bx+=poly(np.array([xy[p_],xy[q_]]),.28,False,3)
    li=ss(.12,.75,t);ed=ramp(np.maximum(v,xpass(('B','units'),cam,.9,fade=.02))*(1-li)) if li<1 else 0;o=img*(.05+.95*li)+ed+ramp(v*vis*li+np.minimum(bx,1)*sky*ss(b-.3,b+.5,t));k=ss(D-.42,D,t);d,_=pj(cam,[(1.15,1.05,0)]);return push(o,1+4.2*k*k*k,float(d[0][0]),float(d[0][1])) if k>0 else o
def s38(t,D,e):
    """his double runs ahead again; this time he lets it go"""
    i=t*30*min(1,89/(D*30));x=e(w(28,'ask'));o=1-ss(x,x+1.0,t);f=twin2('s38',i,10,scaleat(.74+.10*(1-o),330,540,1250),o*ss(-.2,.2,t),True);k=ss(D-.35,D,t);return push(f,1+.9*k*k,540,820)
def s39(t,D,e):
    """a room he has never been in; its layout draws itself, and he is already there"""
    i=t*30;f=rf('s39',i).astype('f4');a=e(w(28,'seen'));L=-40+2000*ss(a-.25,a+1.1,t);g=ss(e(w(28,'before'))-.35,e(w(28,'before'))+.25,t)
    m=(YY<L).astype('f4')[...,None];k=min(max(6+(t-e(w(28,'before')))*20,0),46);A=np.float32([[.86,0,-60],[0,.86,430]]);mg=cv2.warpAffine(mk('s30',k),A,(W,H),borderMode=cv2.BORDER_REPLICATE)[...,None];img=f*(1-.55*m)+lines(rf('s39',i),1.15)*m*np.clip((1900-YY)/20,0,1)[...,None]*(1-mg*g)
    if g>0:
        G=cv2.warpAffine(ghost(rf('s30',k),mk('s30',k)),A,(W,H),borderMode=cv2.BORDER_REPLICATE);img=img*(1-.6*mg*g)+G*g
    return scanline(img,L) if -20<L<1940 else img
def grain(img,i):
    n=np.random.default_rng(i).normal(0,3.0,(H//2,W//2)).astype('f4');return img+cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
OURS={'s09','s11','s12','s13','s14','s15','s16','s17','s18','s19','s21','s22','s26','s27','s28','s29','s31','s34','s37','s06'}
def make(k,still=None):
    b,D=BEG[k],END[k]-BEG[k];f=globals()[k];e=lambda T:T-b
    if still is not None:return np.clip(f(still*D,D,e),0,255).astype(np.uint8)
    os.makedirs('cut',exist_ok=True);o=F_writer(f'cut/{k}.mp4');n=round(D*FPS)+(2 if k!='s39' else 0)
    for i in range(n):
        img=f(min(i,round(D*FPS)-1)/FPS,D,e);img=grain(img,i) if k in OURS else img;o.stdin.write(np.clip(img,0,255).astype(np.uint8).tobytes())
    o.stdin.close();o.wait();print(k,n,flush=True);_x.clear();_v.clear();_im.clear();_fl.clear()
def F_writer(p):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','12','-preset','medium','-g','30','-pix_fmt','yuv420p','-movflags','+faststart',p],stdin=subprocess.PIPE)
if __name__=='__main__':
    a=sys.argv[1:]
    if a and a[0]=='--sheet':
        for k in a[2:]:
            r=np.concatenate([cv2.resize(make(k,u),(360,640),interpolation=cv2.INTER_AREA) for u in(.02,.35,.62,.95)],1);cv2.putText(r,k,(8,30),0,.9,(255,255,255),2);cv2.imwrite(f'{a[1]}_{k}.jpg',r);print(k,flush=True)
    elif a and a[0]=='--list':[print(k,round(b,2),round(END[k]-b,2)) for k,b in CUTS];print(TOTAL)
    else:
        for k in(a or [c[0] for c in CUTS]):make(k)
