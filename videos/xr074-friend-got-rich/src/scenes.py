import json,sys,os,subprocess,numpy as np,cv2
from gl import *
TM=json.load(open('/home/claude/storiesxray-publish/out/xr074-friend-got-rich/timing.json'));SS={s['i']:s['words'] for s in TM['sentences']};END=TM['total']
def w(s,k): return SS[s][k]['s']
def e(s): return SS[s][-1]['e']
def sm(a,b,t): u=min(1,max(0,(t-a)/(b-a)));return u*u*u*(u*(6*u-15)+10)
def lerp(a,b,k): return np.array(a,float)*(1-k)+np.array(b,float)*k
def slosh(t,t0,a,f=1.5,d=1.3): return 0 if t<t0 else a*np.sin((t-t0)*f*6.283)*np.exp(-(t-t0)*d)*min(1,(t-t0)/.12)
# ---------- cuts (seconds): every one sits just before the word it shows
C=dict(s01=0,s02=w(2,0)-.12,s03=w(2,2)-.14,s04=w(2,6)-.16,s04b=w(2,11)-.10,s05=w(3,0)-.16,s06=w(4,0)-.18,s07=w(4,9)-.12,m1=w(5,0)-.20,m2=w(5,4)-.12,m3=w(5,9)-.10,m4=w(6,0)-.14,m5=w(6,4)-.14,m6=w(6,11)-.14,m7=w(7,0)-.15,m8=w(7,6)-.12,m9=w(8,0)-.18,m10=w(8,4)-.12,s11=w(9,0)-.45,s12=w(10,0)-.15,g1=w(10,6)-.16,g2=w(10,16)-.12,g3=w(11,0)-.15,g4=w(11,6)-.12,g5=w(12,0)-.16,g6=w(12,10)-.14,s15=w(13,0)-.20,b1=w(14,0)-.18,b2=w(14,6)-.14,b3=w(14,12)-.14,p1=w(15,0)-.22,p2=w(15,10)-.12,p3=w(15,16)-.14,s18=w(16,0)-.18,s19=w(16,8)-.16,q2=w(16,14)-.12,s20=w(17,0)-.20,s20b=w(17,6)-.12)
N=list(C);A={n:(C[n],C[N[i+1]] if i+1<len(N) else END+.12) for i,n in enumerate(N)}
OURS=['s01','s04','s04b','s05','s07','m1','m2','m3','m4','m5','m6','m7','m8','m9','m10','s12','g1','g2','g3','g4','g5','g6','b1','b2','b3','p1','p2','p3','s19','q2','s20','s20b','s02','s06','s18'];REAL=['s03','s11','s15'];XR_=['s06']
# ---------- textures
X=Tex()
for k,(tx,sd) in dict(HIM=('HIM',1),YOU=('YOU',2),FRIEND=('FRIEND',3),STRANGER=('STRANGER',4),E120=('€120',5),E60=('€60',6),BILL=('BILLIONAIRE',7)).items(): X.add(k,place(tx,sd))
def clue(word,kind,seed):
    im=paper(512,300,seed);d=ImageDraw.Draw(im);d.rectangle((0,0,512,64),fill=(30,92,88) if kind=='EASY CLUE' else (150,58,44));d.text((256,31),kind,font=font(40),fill=(244,240,230),anchor='mm');f=font(118)
    while d.textlength(word,font=f)>450:f=font(f.size-4)
    d.text((256,178),word,font=f,fill=(34,40,48),anchor='mm');return np.dstack([np.array(im),np.full((300,512),255,np.uint8)])
X.add('easy',clue('WAVES','EASY CLUE',11));X.add('hard',clue('BLUE','HARD CLUE',12));X.add('back',np.dstack([np.array(paper(512,300,13))*np.array([.62,.72,.72]),np.full((300,512),255)]))
def board(top,word):
    im=paper(900,1300,21);d=ImageDraw.Draw(im);d.rectangle((26,26,873,1273),outline=(150,132,104),width=5);d.text((450,100),'SECRET WORD',font=font(56,500),fill=(96,88,76),anchor='mm');d.text((450,215),word,font=font(150),fill=(34,40,48),anchor='mm')
    if top: d.line((130,325,770,325),fill=(150,132,104),width=4);d.text((450,410),top,font=font(82),fill=(20,110,100) if 'GAME' in top else (170,52,40),anchor='mm')
    return np.dstack([np.array(im),np.full((1300,900),255,np.uint8)])
X.add('bd0',board('','OCEAN'));X.add('bd1',board('JUST A GAME','OCEAN'));X.add('bd2',board('A TEST OF YOU','OCEAN'))
_r=np.random.default_rng(8);DOTS=[]
while len(DOTS)<46:
    p=_r.uniform([50,96],[718,392])
    if all(np.hypot(*(p-q))>34 for q in DOTS): DOTS.append(p)
def screen(n,ok):
    im=Image.new('RGB',(768,440),(7,12,16));d=ImageDraw.Draw(im);d.rounded_rectangle((3,3,764,436),20,outline=(60,74,80),width=6);d.text((384,48),'HOW MANY DOTS?',font=font(50),fill=(205,226,226),anchor='mm')
    for x,y in DOTS[:n]: d.ellipse((x-11,y-11,x+11,y+11),fill=(236,240,236) if not ok else (70,84,88))
    if ok:
        d.line((300,250,366,318,486,168),fill=(134,232,219),width=30,joint='curve')
        for q in ((300,250),(486,168)): d.ellipse((q[0]-15,q[1]-15,q[0]+15,q[1]+15),fill=(134,232,219))
    return np.dstack([np.array(im),np.full((440,768),255,np.uint8)])
for i in range(0,47,2): X.add(f'dots{i}',screen(i,0))
X.add('dok',screen(46,1))
H=np.load('xh.npz')['I']
def xh(i,flip=0):
    b,s=H[i];v=b*.80+s*1.15;v=1-np.exp(-v*1.6);v=v[...,::-1]
    if flip:v=v[:,::-1]
    v=v[30:930,:];return np.dstack([(v*255).clip(0,255),np.full(v.shape[:2],255)])
X.add('hL',xh(4));X.add('hR',xh(4,1))   # two profiles that face each other
yy,xx=np.mgrid[0:256,0:256]/127.5-1;gl_=np.exp(-(xx**2+yy**2)*5.5)*np.clip(1.25-np.hypot(xx,yy)*1.25,0,1)+np.exp(-(xx**2+yy**2)*60)*.8
X.add('glow',np.dstack([(gl_[...,None]*np.array([255,176,58])).clip(0,255),np.full((256,256),255)]))
yb,xb=np.mgrid[0:1024,0:1024]/511.5-1;X.add('bore',np.dstack([np.zeros((1024,1024,3))+np.array([8,16,19]),255.*(np.hypot(xb,yb)<.998)]))
ln=np.zeros((64,1024,3));ln+=np.exp(-((np.arange(64)-31.5)/3.2)**2)[:,None,None]*np.array([134,232,219])+np.exp(-abs(np.arange(64)-31.5)/9)[:,None,None]*np.array([134,232,219])*.35;ln*=np.clip(np.minimum(np.arange(1024),1023-np.arange(1024))/40,0,1)[None,:,None]
X.add('line',np.dstack([ln.clip(0,255),np.full((64,1024),255)]))
tk=Image.new('RGB',(400,400));ImageDraw.Draw(tk).line((70,215,165,310,335,95),fill=(134,232,219),width=52,joint='curve');tk=np.array(tk.filter(ImageFilter.GaussianBlur(3))).astype(float)+.5*np.array(tk.filter(ImageFilter.GaussianBlur(22)));X.add('tick',np.dstack([tk.clip(0,255),np.full((400,400),255)]));X.add('cable',np.dstack([np.full((8,8,3),58),np.full((8,8),255)]));X.write('tex.bin');T_=X.n
# ---------- plates
def rd(p):
    c=cv2.VideoCapture(p);F=[]
    while 1:
        ok,f=c.read()
        if not ok:return F
        F.append(f)
def shirt(f,box):    # the print on the shirt goes away: only its dark strokes are refilled from the cloth around
    x0,y0,x1,y1=box;r=f[y0:y1,x0:x1];g=cv2.cvtColor(r,6).astype(np.float32);bg=cv2.morphologyEx(cv2.GaussianBlur(g,(0,0),1),cv2.MORPH_CLOSE,np.ones((31,31)));m=((bg-g)>13).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(m);k=np.zeros_like(m)
    for i in range(1,n):
        a,b,c_,d_=s[i][:4]
        if a>1 and b>1 and a+c_<x1-x0-1 and b+d_<y1-y0-1:k[l==i]=1
    f=f.copy();f[y0:y1,x0:x1]=cv2.inpaint(r,cv2.dilate(k,np.ones((9,9))),7,cv2.INPAINT_TELEA);return f
SIT=None
def sit():
    global SIT
    if SIT is None: SIT=[shirt(f,(715,650,880,800)) for f in rd('w_sit.mp4')]
    return SIT
def ping(t,n,sp): u=(t*60*sp)%(2*(n-1));return u if u<n-1 else 2*(n-1)-u
class Plate:
    def __init__(s): s.k=None
    def smile(s,t,n,a,blur=2.2):     # his smile, in the same room: same table and glasses in front, wall brought to the same colour
        k_='S'+n
        if not hasattr(s,k_):
            F=rd(n+'.mp4');q=F[a].astype(np.float32);wl=q[40:330,820:1120].reshape(-1,3).mean(0);tg=np.float32([152,147,148]);s.__dict__[k_]=[cv2.LUT(f[:,235:235+PW],np.dstack([np.clip(np.arange(256)*g,0,255).astype(np.uint8) for g in tg/wl])) for f in F[a:]]
        F=s.__dict__[k_];u=min(max(t*60*.92,0),len(F)-1.001);i=int(u);k=u-i;f=cv2.addWeighted(F[i],1-k,F[i+1],k,0)
        return np.ascontiguousarray(cv2.GaussianBlur(f,(0,0),blur)[...,::-1])
    def xray(s,t,ly):       # the take under the mint line: his own head, same footage as every other shot
        F=sit()
        if not hasattr(s,'XT'):
            bone,brain=H[1];g0=cv2.cvtColor(F[0],6);m=np.zeros_like(g0);cv2.ellipse(m,(680,265),(150,215),0,0,360,255,-1);T=[np.eye(3)]
            for f in F[1:]:
                g=cv2.cvtColor(f,6);mm=cv2.warpAffine(m,T[-1][:2].astype(np.float32),(1920,1080));p=cv2.goodFeaturesToTrack(g0,300,.006,8,mask=mm);q,st_,_=cv2.calcOpticalFlowPyrLK(g0,g,p,None,winSize=(31,31));M,_=cv2.estimateAffinePartial2D(p[st_==1],q[st_==1],ransacReprojThreshold=1.5);T.append(np.vstack([M,[0,0,1]])@T[-1]);g0=g
            T=np.array(T)
            for a in range(2):
                for b in range(3):T[:,a,b]=cv2.GaussianBlur(T[:,a,b].reshape(-1,1),(1,25),0,borderType=cv2.BORDER_REPLICATE).ravel()
            s.XT=T;s.XV=(bone*.78+brain*1.05).astype(np.float32)
        u=min(t*60*.80,len(F)-1);i=int(u);f=F[i][:,XO:XO+PW];K=np.array([[1,0,-XO],[0,1,0],[0,0,1.]])
        k,r_,px,py=XF;r_=np.deg2rad(r_);B0=np.array([[k*np.cos(r_),-k*np.sin(r_),0],[k*np.sin(r_),k*np.cos(r_),0],[0,0,1]]);c0=B0@np.array([470,500,1]);B0[0,2]=px-c0[0];B0[1,2]=py-c0[1]
        v=cv2.warpAffine(s.XV,(K@s.XT[i]@B0)[:2].astype(np.float32),(PW,PH));gl=cv2.resize(cv2.GaussianBlur(cv2.resize(np.maximum(v-.35,0),(PW//4,PH//4)),(0,0),6),(PW,PH));v=1-np.exp(-(v+gl*.5)*1.5)
        r=f.astype(np.float32)/255;grey=r.mean(2,keepdims=True)*np.float32([.70,.64,.48]);un=grey*.62+r*.12;x=1-(1-un)*(1-np.clip(v,0,1)**.85)
        Y=np.arange(PH,dtype=np.float32)[:,None,None];kk=np.clip((Y-ly)/3+.5,0,1);o=r*(1-kk)+x*kk;D=np.abs(Y-ly);o=o+np.exp(-(D/2.)**2)*np.float32([.86,.95,.60])+np.exp(-D/20)*np.float32([.30,.34,.20])*.6
        return np.ascontiguousarray(np.uint8(np.clip(o,0,1)*255)[...,::-1])
    def man(s,t,blur=2.6,sp=.55,off=250):
        F=sit();u=ping(t+.4,len(F),sp);i=int(u);k=u-i;f=cv2.addWeighted(F[i],1-k,F[min(i+1,len(F)-1)],k,0)[:,off:off+PW]
        return np.ascontiguousarray(cv2.GaussianBlur(f,(0,0),blur)[...,::-1])
    def wall(s):
        if s.k is None:
            f=cv2.imread('f128.png')[:,1090-0:1090+PW] if 1090+PW<=1920 else cv2.imread('f128.png')[:,1920-PW:];f=cv2.GaussianBlur(f,(0,0),46);s.k=np.ascontiguousarray(f[...,::-1])
        return s.k
XO=270;XF=(.535,5,683,268)
P=Plate()
# ---------- coins: thrown, water slows them, they pile up; or a bounce on wood
def coin_glass(t,t0,x0,z0,yend,lev,seed,gx):
    r=np.random.default_rng(seed);tt=t-t0
    if tt<0:return None
    y,vy,a=3.9,-1.2,0.;dt=1/120;sp=r.uniform(5,9);surf=.93+lev*.97;hit=None;n=int(tt/dt)
    ax=r.uniform(0,6.28)
    for i in range(n):
        if y>surf: vy-=13*dt;a+=sp*dt
        else:
            if hit is None:hit=i*dt
            vy+=(-.95-vy)*min(1,9*dt);a+=sp*.28*dt*(1 if y>yend+.02 else 0)
        y=max(yend,y+vy*dt)
        if y<=yend: break
    k=sm(yend+.35,yend,y) if hit is not None else 0
    tilt=lerp([np.sin(a)*np.cos(ax),np.cos(a),np.sin(a)*np.sin(ax)],[r.uniform(-.7,.7),.55,r.uniform(.35,.95)],k);tilt/=np.linalg.norm(tilt)+1e-6
    f=min(1,max(0,(3.9-y)/2.));sh=1 if y<surf else 1
    return dict(c=(gx+x0*(1-k*.25)+(r.uniform(-.05,.05)*k),y,z0),a=tuple(tilt),r=.125,h=.013),hit
def coin_stack(t,t0,x,z,i,seed):      # drops flat on its pile, two small bounces
    tt=t-t0
    if tt<0:return None
    r=np.random.default_rng(seed);y0=.024+.0465*i;h=1.5;g=15;tf=np.sqrt(2*h/g)
    if tt<tf:y=h-.5*g*tt*tt;wb=.35*(1-tt/tf)
    else:
        q=tt-tf;v=1.1;y=0;wb=0
        for _ in range(3):
            d=2*v/g
            if q<d:y=v*q-.5*g*q*q;wb=.10*v;break
            q-=d;v*=.36
    ph=r.uniform(0,6.28)+tt*7;ax=np.array([np.sin(wb)*np.cos(ph),np.cos(wb),np.sin(wb)*np.sin(ph)])
    return dict(c=(x+r.uniform(-.013,.013),y0+max(0,y),z+r.uniform(-.013,.013)),a=tuple(ax),r=.185,h=.0225)
L0=dict(cam=(0,1.9,10.),tgt=(0,.72,0),fov=34)
PL=dict(bw=5.0,by=-1.78,bz=-4.2)
def rim(gx=.74,**k): return dict(x1=-gx,x2=gx,**k)
def cam(c,g,f,t,a=.018,o=0.,ph=0.): return dict(cam=(c[0]+o*np.sin(t*.85+ph)+a*np.sin(t*.9),c[1]+a*.7*np.sin(t*1.3+1),c[2]),tgt=(g[0],g[1],g[2]),fov=f)
G=.74
def tags(l='HIM',r='YOU',z=.62): return [pcard(T_[l],-G,z),pcard(T_[r],G,z)]
# ---------- the shots
def arc(xa,la,xb,lb,t,top=2.9,r=.062,rev=1.2,sp=1.5):   # wine that leaves one glass through the air and lands in the other
    ya=.93+la*.97-.02;yb=.93+lb*.97-.02;return dict(x1=xa,y1=ya,x2=xb,y2=yb,sag=(top-.125*(ya+yb))/.75,strm=1,r=r,flow=t*sp,rev=rev)
def s01(t):
    lv=.50+.45*sm(-1.2,2.3,t);yl=.66-.56*sm(-.8,2.5,t);co=[];ed=.9
    for i in range(12):
        q=coin_glass(t,-1.75+i*.32,.13*np.sin(i*2.4),.12*np.cos(i*2.4),1.03+.036*i,lv,100+i,-G)
        if q:
            co.append(q[0])
            if q[1] is not None:
                dt=t-(-1.75+i*.32+q[1]);ed+=1.5*np.exp(-dt*5) if dt>0 else 0
    k=sm(-.4,2.6,t);c=cam(lerp((.75,1.45,8.2),(-.05,1.65,8.8),k),lerp((.0,1.10,0),(0,1.02,0),k),36,t)
    return dict(**c,plate=P.man(t,off=350),glasses=[dict(x=-G,lev=min(lv,.955),glow=.42,edge=min(ed,2.4),bub=1.),dict(x=G,lev=yl,tx=.05*np.sin(t*7),edge=1.6,glow=.2)],cards=tags(),coins=co,tube=arc(G,yl,-G,lv,t,3.30,.078,.50+.62*sm(-.25,.55,t)),bw=5.6,by=-2.50,bx=-.12,bz=-4.2)
def s02(t):      # he smiles; between us and him the wine keeps leaving
    a,b=A['s02'];k=(t-a)/(b-a);yl=.40-.10*k;c=cam(lerp((.15,1.65,8.7),(.05,1.65,8.2),k),(0,1.04,0),36,t)
    return dict(**c,plate=P.smile(t-a,'f_smile',42),glasses=[dict(x=-G,lev=.93,glow=.42,edge=1.6,bub=1.),dict(x=G,lev=yl,edge=1.4,glow=.2)],cards=tags(),coins=pile(),tube=arc(G,yl,-G,.93,t,3.12,.068),bw=5.7,by=-2.45,bx=-.25,bz=-4.2)
def s18(t):
    a,b=A['s18'];k=(t-a)/(b-a);c=cam(lerp((-.35,1.7,8.8),(.1,1.65,8.2),k),(0,.98,0),36,t)
    return dict(**c,plate=P.smile(t-a,'f_smile2',62),glasses=[dict(x=-G,lev=.88,rose=1.,glow=.45,bub=1.,tx=slosh(t,a-.1,.05)),dict(x=G,lev=.82-.58*sm(a+.5,b,t),rose=.75-.75*sm(a+.5,b,t),glow=.4,bub=1.)],cards=tags(),bw=6.7,by=-3.0,bx=-.22,bz=-4.2)
def six(gx=None,lev=.26): return [coin_glass(30,0,.13*np.sin(i*2.4),.12*np.cos(i*2.4),1.03+.036*i,lev,400+i,G if gx is None else gx)[0] for i in range(6)]
def s06(t):      # the mint line climbs behind the glass he is staring at
    a,b=A['s06'];k=sm(a-.2,b+.2,t);c=cam(lerp((.25,1.65,8.9),(.50,1.65,7.8),k),lerp((.1,1.10,0),(.22,1.08,0),k),36,t)
    return dict(**c,plate=P.xray(t-a,1120-1190*sm(a+.25,a+1.75,t)),glasses=[dict(x=G,lev=.30,edge=.4,glow=.2,bub=.6,tx=slosh(t,a,.05))],coins=six(),cards=[pcard(T_['YOU'],G,.62)],**PL)
def s04(t):
    a,b=A['s04'][0],A['s04b'][1];k=sm(a+.2,b-.4,t);lv=.46-.32*sm(w(2,7),w(2,13)+.3,t)
    c=cam(lerp((.50,1.62,7.0),(.72,1.50,5.8),k),lerp((.52,.72,0),(.74,.60,0),k),34,t)
    return dict(**c,plate=P.man(t,5),glasses=[dict(x=-G,lev=.90,glow=.42,edge=.3,bub=1.),dict(x=G,lev=lv,tx=slosh(t,a,.10),edge=.35)],cards=tags(),coins=pile(),**PL)
def pile(): 
    if not hasattr(pile,'v'): pile.v=[q[0] for q in (coin_glass(30,-1.75+i*.32,.13*np.sin(i*2.4),.12*np.cos(i*2.4),1.03+.036*i,.9,100+i,-G) for i in range(12))]
    return pile.v
def s05(t):
    a,b=A['s05'];k=(t-a)/(b-a);an=lerp([.62],[-.30],sm(a-.4,b+.2,t))[0];bk=sm(w(3,1),w(3,6),t);lr=.14+.46*bk;yl=.93+lr*.97;D=5.8
    c=cam((G+np.sin(an)*D,1.34,np.cos(an)*D),(G-.05*k,.60,0),34,t)
    return dict(**c,plate=P.man(t,6),glasses=[dict(x=-G,lev=.90,glow=.42,bub=1.),dict(x=G,lev=lr,edge=.3,glow=.25*bk,tx=slosh(t,w(3,2),.05))],cards=tags()+[dict(c=(G+.46*np.sin(an),yl,.46*np.cos(an)),u=(.62*np.cos(an),0,-.62*np.sin(an)),w=(0,.05,0),tex=T_['line'],mode=1,op=sm(a+.05,a+.35,t)*(1-sm(w(3,7),w(3,8),t)))],coins=pile(),**PL)
def s07(t):      # the hidden tube draws itself; one up, the other down
    a,b=A['s07'];rv=.20+.92*sm(a-.05,w(4,10)+.35,t);q=sm(w(4,10),w(4,10)+.55,t);see=np.sin((t-w(4,10))*2.9)*np.exp(-max(0,t-w(4,10))*.25)*q
    l=.70+.20*see;ys=.36-.20*see
    st=1-sm(a,w(4,10),t);l=l*(1-st)+.90*st;ys=ys*(1-st)+.30*st
    c=cam(lerp((0,1.55,8.0),(0,1.8,8.9),sm(a,b,t)),(0,.94,0),34,t)
    return dict(**c,plate=P.man(t),glasses=[dict(x=-G,lev=l,glow=.40,tx=slosh(t,w(4,10),.06),edge=.5,bub=1.),dict(x=G,lev=ys,tx=-slosh(t,w(4,10),.06),edge=.5,glow=.12)],cards=tags(),coins=pile()+six(),tube=rim(rev=rv,flow=-3.2*np.sin((t-w(4,10))*2.9)/2.9),**PL)
def heads(t,gL,gR,on=1.):
    T_NOW=t
    o=[]
    for sx,nm,g in((-1,'hL',gL),(1,'hR',gR)):
        cx=sx*.80;z=-.55;y=.80;h=.475
        o+=[dict(c=(cx,y,z-.02),u=(.60,0,0),w=(0,.60,0),tex=T_['bore'],mode=0,emit=1.),dict(c=(cx+(-sx)*-.03,y-.02+.012*np.sin(T_NOW*1.9+sx),z+.02),u=(h*1.12,0,0),w=(0,h*1.12,0),tex=T_[nm],mode=1,op=on),
            dict(c=(cx-sx*(-.03)+sx*-.02+(-sx)*(.02),y+.087,z+.05),u=(.195,0,0),w=(0,.195,0),tex=T_['glow'],mode=1,op=g)]
    return o
RG=lambda l:[dict(c=(-.80,.80,-.55),R=.675,r=.118,l=l),dict(c=(.80,.80,-.55),R=.675,r=.118,l=l)]
def money(t,frz=False):
    co=[];a0=w(6,4)+.12;b0=w(6,11)+.05
    for i in range(12): q=coin_stack(t,a0+i*.115,-.36,1.15,i,200+i);co+=[q] if q else []
    for i in range(6): q=coin_stack(t,b0+i*.115,.36,1.15,i,300+i);co+=[q] if q else []
    return co
def euro(t):
    o=[]
    for nm,sx,tt in(('E120',-1,w(6,6)),('E60',1,w(6,13))):
        k=sm(tt-.12,tt+.32,t)
        if k>0: le=1.45*(1-k)+.32;o.append(pcard(T_[nm],sx*.93,1.2,.34,.18,le))
    return o
S8=dict(bb=.42,**PL)
def scr(t):
    ok=t>=w(6,1)+.02;n=int(min(46,max(0,(t-w(5,8))*34))//2*2);nm='dok' if ok else f'dots{n}'
    k=sm(w(5,8)-.55,w(5,8)-.05,t);y=2.30+1.6*(1-k)
    return [dict(c=(0,y,-1.0),u=(.92,0,0),w=(0,.527,0),tex=T_[nm],emit=1.0)]+[dict(c=(q,y+.527+2.,-1.01),u=(.011,0,0),w=(0,2.,0),tex=T_['cable']) for q in(-.62,.62)] if k>0 else []
def head1(cx,y,z,h,nm,g,gs=.41,on=1.):
    sx=-1 if nm=='hL' else 1
    return [dict(c=(cx,y,z),u=(h*1.12,0,0),w=(0,h*1.12,0),tex=T_[nm],mode=1,op=on),dict(c=(cx+sx*.0+(.04 if sx<0 else -.04)*h,y+.21*h,z+.03),u=(gs*h,0,0),w=(0,gs*h,0),tex=T_['glow'],mode=1,op=g)]
def m1(t):      # we fly through the scanner into a head
    a,b=A['m1'];k=sm(a-.5,b+.25,t);z=5.4-13.2*k;Y=1.32;rg=[]
    for i in range(9):
        zi=2.6-1.55*i;rg.append(dict(c=(0,Y,zi),R=1.02,r=.15,l=.25+1.1*np.exp(-((z-1.6-zi)/1.5)**2)))
    return dict(cam=(.10*np.sin(t*2.),Y+.06*np.sin(t*1.6),z),tgt=(0,Y,z-6),fov=46-6*k,roll=.35*(1-k),plate=P.wall(),cards=[dict(c=(0,Y,-12.6),u=(1.27,0,0),w=(0,1.27,0),tex=T_['bore'],mode=0,emit=1.)]+head1(0,Y-.02,-12.5,1.02,'hR',.9*k),rings=rg,bb=.22,bz=-60,bw=60,by=-20)
def m2(t):      # two men, two scanners: they slide in and stop face to face
    a,b=A['m2'];q=sm(a-1.0,a+.60,t);X_=.80+2.6*(1-q)-.05*np.sin(min(1,max(0,(t-a-.6)/.7))*6.28)*(t>a+.6)*np.exp(-(t-a-.6)*2)
    l=.35+.75*sm(w(5,6),w(5,8),t);g=.25+.45*sm(w(5,6),w(5,8),t)
    return dict(**cam((-1.5+1.5*q,1.35,8.7),(0,.78,-.3),34,t,o=.25),plate=P.wall(),cards=[dict(c=(s_*X_,.80,-.57),u=(.60,0,0),w=(0,.60,0),tex=T_['bore'],mode=0,emit=1.) for s_ in(-1,1)]+head1(-X_,.79,-.53,.475,'hL',g)+head1(X_,.79,-.53,.475,'hR',g),rings=[dict(c=(s_*X_,.80,-.55),R=.675,r=.118,l=l) for s_ in(-1,1)],bb=.42,**PL)
def rain(t,t0,n,seed,x0,x1,z0,z1,top=4.6,r=.17,v=1.2):
    o=[]
    for i in range(n):
        q=np.random.default_rng(seed+i);tt=t-t0-q.uniform(0,.9)
        if tt<0:continue
        y=top-v*tt-3.6*tt*tt;a=q.uniform(0,6.28)+tt*q.uniform(5,9);b=q.uniform(0,6.28)
        if y>-.2:o.append(dict(c=(q.uniform(x0,x1),y,q.uniform(z0,z1)),a=(np.sin(a)*np.cos(b),np.cos(a),np.sin(a)*np.sin(b)),r=r,h=r*.11))
    return o
def m3(t):      # the game fills the picture; the dots, then the money
    a,b=A['m3'];n=int(min(46,max(0,(t-a-.05)*30))//2*2);k=sm(a-.3,b+.3,t);Y=1.95
    return dict(cam=(1.3*(1-k)-.1,Y+.25-.3*k,6.2-1.75*k),tgt=(0,Y-.10,-1),fov=38,roll=.07*(1-k),plate=P.wall(),cards=[dict(c=(0,Y,-1.0),u=(1.0,0,0),w=(0,.573,0),tex=T_[f'dots{n}'],emit=1.)]+[dict(c=(q,Y+.573+2.,-1.01),u=(.014,0,0),w=(0,2.,0),tex=T_['cable']) for q in(-.68,.68)],coins=rain(t,w(5,13)-.35,30,900,-1.2,1.2,-.6,.7,top=4.2,r=.15),bb=.36,**PL)
def m4(t):      # nose to nose, enormous: both light up
    a,b=A['m4'];on=sm(w(6,2),w(6,3)+.25,t);k=sm(a-.2,b+.2,t);Y=1.75;X_=.86-.06*k
    ti=sm(w(6,3)-.02,w(6,3)+.22,t)
    return dict(cam=(.35*np.sin(t*.9),1.75,6.7-.6*k),tgt=(0,1.60,0),fov=36,plate=P.wall(),cards=head1(-X_,Y,0,.98,'hL',.12+1.15*on,.46)+head1(X_,Y,0,.98,'hR',.12+1.15*on,.46)+([dict(c=(0,2.92,.1),u=(.40*ti,0,0),w=(0,.40*ti,0),tex=T_['tick'],mode=1,op=ti)] if ti>.01 else []),bb=.12,**PL)
def tower(t,t0,x,z,n,seed,dt=.105,r=.40,h=.052,fall=1.9):
    o=[]
    for i in range(n):
        tt=t-t0-i*dt
        if tt<0:continue
        q=np.random.default_rng(seed+i);g=17.;tf=np.sqrt(2*fall/g);y0=h+2*h*i*1.015;y=0;wb=0
        if tt<tf:y=fall-.5*g*tt*tt;wb=.28*(1-tt/tf)
        else:
            u=tt-tf;v=1.15
            for _ in range(3):
                d=2*v/g
                if u<d:y=v*u-.5*g*u*u;wb=.05*v;break
                u-=d;v*=.36
        ph=q.uniform(0,6.28)+tt*7;o.append(dict(c=(x+q.uniform(-.028,.028),y0+max(0,y),z+q.uniform(-.028,.028)),a=(np.sin(wb)*np.cos(ph),np.cos(wb),np.sin(wb)*np.sin(ph)),r=r,h=h))
    return o
T120=lambda t:tower(t,w(6,5)-.75,-.62,0,12,200,.115);T60=lambda t:tower(t,w(6,12)-.28,.72,0,6,300,.13)
def m5(t):      # low, at the foot of a tower of coins that grows past us
    a,b=A['m5'];k=sm(w(6,5)-.1,b-.1,t);c1=sm(w(6,7)-.1,w(6,7)+.35,t)
    cd=[pcard(T_['E120'],.27,.62,.42,.21,1.45*(1-c1)+.30,yaw=-.22)] if c1>0 else []
    return dict(cam=(-1.55+.75*k,.42+1.05*k,3.9+1.3*k),tgt=(-.28+.16*k,.55+.10*k,0),fov=37,plate=P.man(t,3.4,off=330),coins=T120(t),cards=cd,bb=.95,bw=5.,by=-3.1,bx=0.35,bz=-4.2)
def m6(t):      # past his tower, to the other pile, which stops growing early
    a,b=A['m6'];k=sm(a-.2,b-.2,t);c1=sm(w(6,14)-.15,w(6,14)+.3,t)
    cd=[pcard(T_['E60'],.98,.95,.38,.19,1.45*(1-c1)+.30,yaw=.10)] if c1>0 else []
    return dict(cam=(-2.5+2.8*k,1.05+.25*k,3.0+3.3*k),tgt=(.62-.24*k,.42+.10*k,0),fov=36,plate=P.man(t,3.4,off=330),coins=T120(99.)+T60(t),cards=cd,bb=.95,bw=5.,by=-3.1,bx=-0.1,bz=-4.2)
def m7(t):      # the man with sixty is our man: the line climbs over him and the reward area is still lit
    a,b=A['m7'];k=sm(a-.2,b+.3,t);c=cam(lerp((-.35,1.55,8.9),(.05,1.65,7.5),k),lerp((0,1.0,0),(.05,.98,0),k),36,t)
    return dict(**c,plate=P.xray(t-a,1120-1190*sm(a-.25,a+1.15,t)),cards=[pcard(T_['E60'],.55,.85,.40,.20,.32)],coins=[dict(c=(-.45+.01*(i%3),.026+.0525*i,.55),a=(0,1,0),r=.24,h=.026) for i in range(6)],**PL)
def m8(t):      # into the brain: the warm light goes out
    a,b=A['m8'];k=sm(a-.4,w(7,10)+.3,t);d=.55*sm(w(7,7),w(7,10)+.1,t)+.45*sm(w(7,10)-.05,w(7,11)+.35,t);Y=4.2;gx,gy=-.09,Y+.47
    pul=1+.08*np.sin(t*9)*(1-d);cd=head1(0,Y,0,2.25,'hR',(1.15-1.10*d)*pul,.42*(1-.62*d))
    for i in range(16):      # sparks that fall and die
        q=np.random.default_rng(700+i);tt=t-w(7,10)-q.uniform(-.1,.7)
        if 0<tt<1.5: r_=.055*(1-tt/1.5)+.01;cd.append(dict(c=(gx+q.uniform(-.22,.22)+.1*np.sin(tt*3+i),gy-.25*tt-.75*tt*tt,.25+q.uniform(-.1,.2)),u=(r_,0,0),w=(0,r_,0),tex=T_['glow'],mode=1,op=1.3*(1-tt/1.5)))
    return dict(cam=(.55-.62*k,Y+.1+.22*k,6.2-2.7*k),tgt=(-.02-.05*k,Y-.02+.34*k,0),fov=36,plate=P.wall(),cards=cd,bb=.07*(1-.4*d),**PL)
def m9(t):      # one coin, huge, turning in the air
    a,b=A['m9'];an=.55+(t-a)*2.6;Y=1.62
    return dict(cam=(0,1.70,4.7-.5*sm(a,b,t)),tgt=(0,1.42,0),fov=35,plate=P.man(t,4.,off=300),coins=[dict(c=(0,Y+.05*np.sin(t*2.2),0),a=(np.sin(an),.16,np.cos(an)),r=.74,h=.075)],bb=.9,**PL)
def m10(t):     # our two glasses again: six coins feel fine until the other glass comes into view
    a,b=A['m10'];k=sm(w(8,5)-.15,w(8,9)+.35,t);d=sm(w(8,10),w(8,14)+.1,t)
    ar=sm(w(8,9)-.1,w(8,9)+.45,t)*(1-sm(b-.35,b,t));pl=lambda n,gx,lv,sd:[coin_glass(30,0,.13*np.sin(i*2.4),.12*np.cos(i*2.4),1.03+.036*i,lv,sd+i,gx)[0] for i in range(n)]
    return dict(cam=(1.0-1.0*k,1.75+.1*k,6.0+3.4*k),tgt=(.74-.74*k,.60+.30*k,0),fov=34,plate=P.man(t,2.8,off=330),glasses=[dict(x=-G,lev=.93,glow=.45,edge=.4,bub=1.),dict(x=G,lev=.66-.40*d,glow=.34*(1-d),tx=slosh(t,a,.09)+slosh(t,w(8,10),.07),edge=.4+1.2*ar,bub=1.)],cards=tags(),coins=pl(12,-G,.93,100)+pl(6,G,.26,400),tube=arc(G,.66-.40*d,-G,.93,t,2.9,.068*(.25+.75*(1-sm(b-.45,b,t))),1.1*sm(w(8,9)-.1,w(8,9)+.75,t)) if t>w(8,9)-.1 else None,bb=1.,**PL)
def table(t,mode):
    """friend on the left, stranger on the right; the word stands behind them"""
    c=[]
    fl=sm(w(11,3)-.25,w(11,3)+.25,t);f2=sm(w(12,5)-.3,w(12,5)+.3,t);nm='bd0' if fl<.5 else('bd1' if f2<.5 else 'bd2');an=(fl if f2<=0 else f2)*np.pi if 0 else np.pi*(fl+f2);cs=np.cos(an);cs=abs(cs)+.001
    rise=sm(w(10,16)-.35,w(10,16)+.45,t)
    if rise>0:
        yb=-2.6*(1-rise);c.append(dict(c=(0,1.78+yb,-1.5),u=(1.12*cs,0,-1.12*np.sin(an)*.6),w=(0,1.62,0),tex=T_[nm]))
    return c
def toss(t,t0,x,tex,z=2.95):       # a clue card slides in from the player's side and settles leaning back
    k=sm(t0,t0+.62,t)
    if t<t0:return []
    q=1-k;x0=x*.15
    return [pcard(T_[tex],x0+(x-x0)*k,z+2.9*q,.42,.246,.42+1.0*q+.10*np.sin(k*9)*q,y=.02+.55*np.sin(np.pi*k)*.5,yaw=.9*q*np.sign(x))]
def s12(t):
    a,b=A['s12'];return s07b(t,a,b)
def s07b(t,a,b):                   # "with friends it gets uncomfortable": the two glasses slide close, the tube pulls tighter
    g=G-.20*sm(a+.1,b,t);c=cam(lerp((0,1.7,7.6),(0,1.45,6.5),sm(a,b,t)),(0,.92,0),34,t);f=t*.9
    return dict(**c,plate=P.wall(),bb=.8,glasses=[dict(x=-g,lev=.78,glow=.4,tx=slosh(t,a+.2,.08),edge=.4,bub=1.),dict(x=g,lev=.24,tx=slosh(t,a+.2,.08),edge=.3)],cards=[pcard(T_['HIM'],-g-.02,.62,.40,.20),pcard(T_['YOU'],g+.02,.62,.40,.20)],tube=rim(g,rev=1.1,flow=-f),**PL)
def game(t,cm,bb=.80,man=0):
    a=A['g1'][0];x=.84
    ap=sm(w(10,12)-.40,w(10,12)+.05,t);bp=sm(w(10,15)-.40,w(10,15)+.05,t)
    fr=.12+.62*sm(w(11,7),w(11,10)+.2,t);st=.12+.14*sm(w(11,7)+.3,w(11,10)+.3,t)
    r1=sm(w(12,2),w(12,6),t);fr=fr*(1-r1)+.12*r1;st=st*(1-r1)+.12*r1
    fr=fr+.07*sm(w(12,12),w(12,14)+.2,t);st=st+.60*sm(w(12,12),w(12,14)+.2,t)
    cds=[] if man else table(t,0)
    if ap>0:cds.append(pcard(T_['FRIEND'],-x,.45,.52,.26,.32+1.2*(1-ap)))
    if bp>0:cds.append(pcard(T_['STRANGER'],x,.45,.52,.26,.32+1.2*(1-bp)))
    out=w(12,2)
    if t<A['g5'][0]:
        q=sm(out,out+.55,t);A1=toss(t,w(11,7)-.45,-x*.86,'easy')+toss(t,w(11,7)-.15,x*.86,'hard')
        for c_ in A1:c_['c']=(c_['c'][0]*(1+1.6*q),c_['c'][1],c_['c'][2]+1.6*q)
        cds+=A1
    cds+=toss(t,w(12,14)-.62,-x*.80,'hard')+toss(t,w(12,12)-.35,x*.80,'easy')
    c=cm
    return dict(**c,plate=P.man(t,3.2) if man else P.wall(),glasses=[dict(x=-x,z=-.45,lev=fr,tx=slosh(t,w(11,7),.05),edge=.4,glow=.25,a=1),dict(x=x,z=-.45,lev=st,edge=.4,glow=.25)],cards=cds,bb=1. if man else bb,**PL)
def K(c,g,f,r=0.): return dict(cam=tuple(c),tgt=tuple(g),fov=f,roll=r)
def g1(t): a,b=A['g1'];k=sm(a-.2,b+.2,t);return game(t,K(lerp((-1.5,1.3,6.4),(.3,1.7,8.6),k),lerp((-.45,.95,0),(0,1.0,0),k),36),man=1)
def g2(t): a,b=A['g2'];k=sm(a-.4,b,t);return game(t,K(lerp((1.5,1.9,5.4),(.25,2.35,4.4),k),lerp((0,2.0,-1.5),(0,2.45,-1.5),k),36,-.04*(1-k)))
def g3(t): a,b=A['g3'];k=sm(a,b+.3,t);return game(t,K(lerp((-2.6,2.0,4.6),(-1.3,2.2,3.9),k),(0,2.35,-1.5),36,.05))
def g4(t): a,b=A['g4'];k=sm(a-.3,b,t);return game(t,K(lerp((-.25,1.6,9.2),(-.1,1.8,9.7),k),lerp((-.02,.42,.3),(0,.42,.3),k),36),man=1)
def g5(t): a,b=A['g5'];k=sm(a-.2,b+.2,t);return game(t,K(lerp((1.2,.75,5.6),(.35,1.9,3.5),k),lerp((0,1.95,-1.5),(0,2.58,-1.5),k),38,-.10*(1-k)),.42)
def g6(t): a,b=A['g6'];k=sm(w(12,14)+.1,b-.15,t);return game(t,K(lerp((-.6,1.5,9.1),(0,1.9,9.7),k),lerp((-.02,.40,.4),(0,.42,.2),k),lerp([36],[34],k)[0]),man=1)
def s16(t):
    a,b=A['b1'][0],A['b3'][1];f=w(14,7);k=sm(w(14,5),f+.2,t);n=sm(w(14,7)-.1,w(14,11)+.1,t);z=-6.-36.*sm(w(14,3)-.1,w(14,5)+.55,t)
    hx=-3.6+(3.6-.60)*sm(w(14,8)-.25,w(14,11)+.15,t);eq=sm(w(14,13)-.2,w(14,14)+.3,t)
    gl=[dict(x=.60,lev=.20,edge=.2,tx=slosh(t,w(14,11)+.12,.16)),dict(x=(-.85-2.9*sm(w(14,3),w(14,5)+.4,t))*(1-n),z=z,s=1.9,lev=.92,glow=.6)]
    cds=[pcard(T_['YOU'],.62,.62,.40,.20)]
    cds.append(pcard(T_['BILL'],(-.85-2.9*sm(w(14,3),w(14,5)+.4,t))*(1-n),z+1.2,1.25,.55,.25))
    rv=1.12*sm(w(14,11)+.1,w(14,12)+.45,t)
    if hx>-3.5: gl.append(dict(x=hx,lev=.78-.58*eq,glow=.4,tx=slosh(t,w(14,11)+.12,.22)-.10*sm(w(14,8)-.2,w(14,9),t)*(1-sm(w(14,10),w(14,11)+.1,t)),edge=.5,bub=1.));cds.append(pcard(T_['HIM'],hx-.02,.62,.40,.20))
    c=cam(lerp((.10,1.55,7.2),(0,1.62,8.0),n),lerp((-.05,1.32,-2),(0,1.02,0),n),36,t,o=.30,ph=2.)
    op=eq
    if op>0: cds.append(dict(c=(0,.93+.20*.97,.55),u=(1.45,0,0),w=(0,.05,0),tex=T_['line'],mode=1,op=op*.95))
    return dict(**c,plate=P.wall(),glasses=gl,cards=cds,tube=rim(.60,rev=rv,flow=t*.6) if rv>.01 else None,bz=-46.,bw=46.,by=-10.5)
def s17(t):
    a,b=A['p1'][0],A['p3'][1];ro=sm(w(15,4)-.1,w(15,9),t);up=sm(w(15,4),w(15,6)+.4,t);y=sm(w(15,16)-.35,w(15,20)+.3,t);pr=sm(w(15,12),w(15,15)+.3,t)
    c=cam(lerp((0,1.75,8.6),(0,1.6,7.9),sm(a,b,t)),(0,.94,0),34,t)
    return dict(**c,plate=P.man(t),glasses=[dict(x=-G,lev=.22+.66*up,rose=ro,glow=.25+.25*up,tx=slosh(t,w(15,4),.10),edge=.5,bub=1.),dict(x=G,lev=.22+.10*pr+.50*y,rose=.75*y,glow=.05+.45*y,tx=slosh(t,w(15,16),.08),edge=.4,bub=1.)],cards=tags(),tube=rim(rev=1.1,flow=(t-a)*(.25+1.0*0)+2.2*sm(w(15,12),b,t)),**PL)
def p1(t):
    d=s17(t);a,b=A['p1'];k=sm(a,b,t);d.update(cam=(-.9+.9*k,1.7,7.2+1.3*k),tgt=(-.45+.45*k,.92,0));return d
def p2(t):      # inside the tube: what comes across changes sign
    d=s17(t);a,b=A['p2'];k=sm(a-.2,b+.2,t);d.update(cam=(-1.25+2.1*k,.95-.25*k,3.5+.2*k),tgt=(-.42+.92*k,.42+.12*k,0),fov=36,cards=[],plate=P.man(t,7),tube=rim(rev=1.1,flow=(t-a)*2.1));return d
def p3(t):
    d=s17(t);a,b=A['p3'];k=sm(w(15,18),w(15,20)+.5,t);d.update(cam=(1.15-1.15*k,1.55+.1*k,6.0+2.6*k),tgt=(.72-.72*k,.60+.32*k,0));return d
def s19(t):
    a,b=A['s19'][0],A['q2'][1];p=sm(w(16,12)-.2,w(16,14)+.3,t);lv=.24;f=.88
    c=cam(lerp((.90,1.70,6.8),(.80,1.58,6.0),sm(a,b,t)),(.62,.64,0),34,t);yl=.93+(lv+(f-lv)*p)*.97
    return dict(**c,plate=P.man(t,3.6),glasses=[dict(x=-G,lev=.88,glow=.4,bub=1.),dict(x=G,lev=lv,edge=.35,tx=slosh(t,a,.05))],cards=tags()+[dict(c=(G,yl,.46),u=(.52*(.6+.4*sm(a,a+.5,t)),0,0),w=(0,.045,0),tex=T_['line'],mode=1,op=sm(a+.2,a+.7,t))],coins=pile(),**PL)
def s04b(t):    # the last sip of light goes
    d=s04(t);a,b=A['s04b'];k=sm(a-.2,b+.2,t);d.update(cam=(.05+.5*k,1.75-.1*k,4.5-.35*k),tgt=(.74,1.40-.03*k,0),plate=P.man(t,8),cards=[]);return d
def b1(t):
    d=s16(t);a,b=A['b1'];k=sm(a-.2,b,t);d.update(cam=(-.30+.4*k,1.35+.2*k,7.1+.4*k),tgt=(.05,1.62,-1));return d
def b2(t):
    d=s16(t);a,b=A['b2'];k=sm(a-.1,b,t);d.update(glasses=[g_ for g_ in d['glasses'] if g_.get('s',1)==1],cards=[c_ for c_ in d['cards'] if c_['tex']!=T_['BILL']],cam=(-1.5+1.4*k,1.25+.25*k,6.6+.9*k),tgt=(.15-.15*k,.90,0));return d
def b3(t):
    d=s16(t);a,b=A['b3'];k=sm(a-.2,b+.2,t);d.update(cam=(-.9+1.5*k,1.30,6.5-.5*k),tgt=(0,1.0,0),glasses=[g_ for g_ in d['glasses'] if g_.get('s',1)==1],cards=[c_ for c_ in d['cards'] if c_['tex']!=T_['BILL']]);return d
def q2(t):
    d=s19(t);a,b=A['q2'];k=sm(a-.2,b+.1,t);d.update(cam=(1.5-.45*k,2.0-.1*k,4.9-.5*k),tgt=(.74,1.52,0),plate=P.man(t,7),cards=[c_ for c_ in d['cards'] if c_['tex']==T_['line']]);return d
def s20(t):      # same shot as s07, unbroken: his glass fills again and he is glad it does
    a,b=A['s20'];e=s07(18.3);g0,g1=e['glasses'];q=sm(a,a+.75,t);k=sm(a,b+.3,t);c=cam(lerp((0,1.8,8.9),(.1,1.7,8.0),k),lerp((0,.94,0),(0,.90,0),k),34,t)
    return dict(**c,plate=P.man(t-91.06+18.3),glasses=[dict(x=-G,lev=lerp([g0['lev']],[.90],q)[0],glow=.42,edge=.5,bub=1.,tx=slosh(t,a,.05)),dict(x=G,lev=lerp([g1['lev']],[.24],q)[0],edge=.4,glow=.12*(1-q),tx=-slosh(t,a,.05))],cards=tags(),coins=pile()+six(),tube=rim(rev=1.12*(1-sm(a+.45,a+1.15,t)),flow=0.) if t<a+1.1 else None,**PL)
def s20b(t):     # the opening again, the other way round: now it lands in yours and his stays full
    a,b=A['s20b'];r=sm(a+.45,w(17,10)+.10,t);off=sm(w(17,10)-.05,w(17,10)+.30,t);cl=w(17,10)+.80;g=G-(G-.455)*sm(cl-.55,cl,t);hit=np.exp(-max(0,t-cl)*2.5)*(t>=cl);rk=slosh(t,cl,.20,1.7,1.0);ed=.4+1.2*(1-off)*sm(a,a+.4,t)+1.6*hit
    k=sm(a+.1,b,t);c=cam(lerp((.35,1.6,8.4),(0,1.66,8.1),k),lerp((0,1.06,0),(0,.90,0),k),36,t);yl=.24+.66*r
    return dict(**c,plate=P.man(t-91.06+18.3,off=330),glasses=[dict(x=-g,lev=.90,glow=.42,tx=rk,edge=ed,bub=1.),dict(x=g,lev=yl,glow=.06+.40*r,tx=-rk,edge=ed,bub=1.)],cards=[pcard(T_['HIM'],-g-.03*(g<.6),.66 if g<.6 else .62,.40,.20),pcard(T_['YOU'],g+.03*(g<.6),.66 if g<.6 else .62,.40,.20)],tube=arc(-g,.90,g,yl,t,3.30,.076*(1-off)+.004,1.1*sm(a-.15,a+.55,t)) if off<.97 else None,coins=[dict(q,c=(q['c'][0]+G-g,*q['c'][1:])) for q in pile()]+[dict(q,c=(q["c"][0]-G+g,*q["c"][1:])) for q in six()],**PL)
FN={k:globals()[k] for k in OURS}
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='cuts':
        for n in N: print(n,'%.2f %.2f  %.2f'%(*A[n],A[n][1]-A[n][0]))
        tot=END+.12;print('ours',sum(A[n][1]-A[n][0] for n in OURS)/tot,'real',sum(A[n][1]-A[n][0] for n in REAL)/tot)
    elif mode=='st':   # stills: st W H spp shot@frac ...
        W_,H_,sp=map(int,sys.argv[2:5]);r=R(W_,H_,sp,'tex.bin');o=[]
        for q in sys.argv[5:]:
            n,f=q.split('@');a,b=A[n];t=a+(b-a)*float(f);im=r.frame(t,**FN[n](t)).copy();cv2.putText(im,f'{q} {t:.1f}',(8,24),0,.6,(255,255,0),2);o.append(im[...,::-1])
        k=min(6,len(o));o+= [np.zeros_like(o[0])]*(-len(o)%k);cv2.imwrite('stills.jpg',np.vstack([np.hstack(o[i:i+k]) for i in range(0,len(o),k)]))
    else:              # render shots
        W_,H_,sp=1080,1920,int(os.environ.get('SPP',3));os.makedirs('clips',exist_ok=True)
        for n in sys.argv[2:]:
            a,b=A[n];r=R(W_,H_,sp,'tex.bin');nf=int(round((b-a)*60))+2
            q=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W_}x{H_} -r 60 -i - -vf scale=out_color_matrix=bt709 -c:v libx264 -preset veryfast -crf 11 -g 15 -bf 0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 clips/{n}.mp4',shell=True,stdin=-1)
            for i in range(nf): t=a+i/60;q.stdin.write(r.frame(t,**FN[n](t)).tobytes())
            q.stdin.close();q.wait();r.p.stdin.close();print(n,nf,flush=True)
