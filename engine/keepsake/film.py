"""xr069 as ONE film: one timeline, every cut carries something across. film.py still <t,..> | cut <n,..> (sheet of a join) | run <ids|all>
Clips are 60 fps files with their own start time; the joins are pictures of ours (through, rack, pan, light), never a dissolve between strangers."""
import sys,os,cv2,math,subprocess,json,numpy as np
W,H,F=1080,1920,60;C='/tmp/w69/clips/';O='/tmp/w69/film/';os.makedirs(O,exist_ok=True);cv2.setNumThreads(2)
sys.path.insert(0,'/tmp/w69');import takes69 as K
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1));END=113.5
S=[('s01',0),('r02',2.6),('r03',4.6),('s04',7.02),('r05',11.6),('r06',14.2),('h07',20.4),('gA',23.42),('r12',33.95),('r13',35.95),('gW',38.0),('r15',42.8),('gB',46.6),('r18',54.55),('sh',57.2),('r23',66.75),('d25',76.35),('s27',81.55),('r28',84.3),('s29',87.75),('s30',90.5),('r31',94.4),('r32',97.55),('s34',102.85),('s35',105.35),('r36',108.5),('s37',111.05)]
T0=dict(s01=0,s04=7.02,h07=20.1,gA=23.1,gW=37.6,gB=46.6,sh=56.9,d25=76.35,s27=81.55,s29=87.75,s30=90.5,s34=102.85,s35=105.35,s37=111.05);T0.update({k:v[0] for k,v in K.T.items() if k.startswith('r')})
OWN={'s04','h07','sh','d25','s29','s34','s35','s37','s27','s30'}
# join into shot: (kind, seconds before the cut, seconds after, options)
J=dict(r02=('hole',.52,.24,{}),r03=('cut',),s04=('pan',.30,.34,dict(d=1,y=1010)),r05=('rack',.34,.36,{}),r06=('cut',),h07=('rack',.36,.40,dict(a=(330,900),b=(820,900))),gA=('thru',.36,.40,dict(a=(560,800),b=(560,900),z=2.6,zb=1.5)),
 r12=('rack',.38,.40,{}),r13=('cut',),gW=('thru',.40,.42,dict(a=(560,470),b=(560,900),z=2.4,zb=1.25)),r15=('rack',.36,.40,{}),gB=('thru',.42,.40,dict(a=(170,1330),b=(540,1200),z=3.4,zb=1.5,g=1.7,m=(.48,.80))),
 r18=('thru',.40,.42,dict(a=(540,960),b=(300,800),z=3.0,zb=1.2,g=1.7,m=(.48,.80))),sh=('light',.30,.40,dict(d=1)),r23=('pan',.30,.40,dict(d=1)),d25=('thru',.55,.38,dict(a=(470,470),b=(540,900),z=4.6,zb=1.3,g=1.7,m=(.52,.82))),s27=('thru',.40,.34,dict(a=(560,960),b=(540,900),z=2.3,zb=1.2)),r28=('rack',.30,.42,dict(a=(560,760),b=(420,1000))),
 s29=('thru',.40,.40,dict(a=(430,900),b=(540,1300),z=1.9,zb=1.3)),s30=('thru',.55,.40,dict(a=(680,330),b=(540,900),z=5.2,zb=1.25,g=1.5,m=(.55,.85))),r31=('rack',.34,.42,{}),r32=('pan',.24,.34,dict(d=1)),s34=('pan',.30,.36,dict(d=1)),s35=('mix',.20,.30,{}),r36=('thru',.62,.36,dict(a=(238,985),b=(450,560),z=6.5,zb=1.15,g=1.5,m=(.56,.85))),s37=('pan',.24,.34,dict(d=1)))
class R:
    def __init__(s,k):s.k=k;s.c=cv2.VideoCapture(C+k+'.mp4');s.n=int(s.c.get(7));s.i=-1;s.f=None
    def at(s,t):
        j=int(round((t-T0[s.k])*F));j=min(max(j,0),s.n-1)
        if j<s.i or j>s.i+40:s.c.set(1,j);s.i=j-1
        while s.i<j:
            ok,f=s.c.read();s.i+=1
            if ok:s.f=f
        return s.f
_r={};PUSH=dict(s35=(105.0,107.6,1.27,(400,960)),d25=(78.35,79.75,1.30,(560,960)))
def get(k,t):
    if k not in _r:
        for q in list(_r):
            if len(_r)>3:_r.pop(q)
        _r[k]=R(k)
    f=_r[k].at(t);over=max(0,(T0[k]-t),t-(T0[k]+(_r[k].n-1)/F))
    if over>0:f=zoom(f,(540,900),1+.05*over)      # past the end of a clip the camera keeps going
    if k in PUSH:a_,b_,z_,p_=PUSH[k];u_=min(max((t-a_)/(b_-a_),0),1);f=zoom(f,p_,1+(z_-1)*(u_ if k=='s35' else u_*u_*(3-2*u_)))
    if k in OWN:   # our worlds are filmed by the same hand as the real ones
        a=.10*math.sin(t*.9+1)+.05*math.sin(t*2.3);M=cv2.getRotationMatrix2D((540,960),a,1.014);M[0,2]+=5*math.sin(t*1.1)+2*math.sin(t*2.7+2);M[1,2]+=4.5*math.sin(t*.83+.6)+2*math.sin(t*3.1);f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return f
def zoom(f,p,z,q=None):
    q=q or p;return cv2.warpAffine(f,np.float32([[z,0,q[0]-z*p[0]],[0,z,q[1]-z*p[1]]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
_k={}
def disc(r):
    if r not in _k:n=2*r+1;y,x=np.mgrid[-r:r+1,-r:r+1];m=np.clip(r+.5-np.hypot(x,y),0,1).astype('f4');_k[r]=m/m.sum()
    return _k[r]
def bokeh(f,r):
    """real defocus: a disc, in light, highlights open into balls"""
    if r<1.2:return f
    s=2 if r<10 else 4;x=cv2.resize(f,(W//s,H//s),interpolation=cv2.INTER_AREA).astype('f4')/255;x=x**2.2;l=x.max(-1,keepdims=True);w=1+7*np.clip(l-.55,0,1);q=r/s;a=int(q);k=disc(a)*(1-(q-a))
    if a<1:k=np.zeros((3,3),'f4');k[1,1]=1-q;b=disc(1)*q;k=k+b
    else:b=disc(a+1)*(q-a);b[1:-1,1:-1]+=k;k=b
    n=cv2.filter2D(x*w,-1,k);d=cv2.filter2D(w[...,0].astype('f4'),-1,k)[...,None];o=np.clip(n/d,0,1)**(1/2.2);o=cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR);u=min(1,(r-1.2)/3);return cv2.addWeighted((o*255).astype(np.uint8),u,f,1-u,0) if u<1 else (o*255).astype(np.uint8)
def lmix(a,b,m):
    """mixed as light, not as paint"""
    if np.isscalar(m):return (255*np.sqrt((a/255.)**2*(1-m)+(b/255.)**2*m)).astype(np.uint8)
    return (255*np.sqrt((a.astype('f4')/255)**2*(1-m)+(b.astype('f4')/255)**2*m)).astype(np.uint8)
def rad(f,p,k,n=7):
    """motion blur of a camera that goes in"""
    if k<.004:return f
    s=cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA);o=np.zeros((H//2,W//2,3),'f4');q=(p[0]/2,p[1]/2)
    for i in range(n):z=1+k*i/(n-1);o+=cv2.warpAffine(s,np.float32([[z,0,q[0]*(1-z)],[0,z,q[1]*(1-z)]]),(W//2,H//2),borderMode=cv2.BORDER_REFLECT)
    o=cv2.resize((o/n).astype(np.uint8),(W,H));u=min(1,k/.02);return cv2.addWeighted(o,u,f,1-u,0)
def holemask(f):
    g=cv2.cvtColor(f,6);d=(cv2.GaussianBlur(g,(0,0),1.5)<24).astype(np.uint8);d[:300]=0;d[1500:]=0;d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((9,9)));n,l,st,ce=cv2.connectedComponentsWithStats(d);b=[(st[i,4],i) for i in range(1,n) if 250<ce[i][0]<1000 and 400<ce[i][1]<1200 and st[i,2]<700];i=max(b)[1];m=cv2.morphologyEx((l==i).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)));return cv2.GaussianBlur(m*1.,(0,0),2.2).astype('f4'),(float(st[i,0]+st[i,2]/2),float(st[i,1]+st[i,3]/2)),st[i,2]
def join(k,pk,t,c):
    kd,p,q,o=J[k];u=min(max((t-c+p)/(p+q),0),1);A,B=get(pk,t),get(k,t)
    if kd=='mix':return lmix(A,B,ss(0,1,u))
    if kd=='rack':
        r=44*math.sin(math.pi*u)**1.3;m=ss(.30,.70,u);a,b=o.get('a',(540,900)),o.get('b',(540,900));x=ss(0,1,u);mv=(b[0]-a[0]),(b[1]-a[1])
        A=zoom(A,a,1+.16*x*x,(a[0]+mv[0]*x*.55,a[1]+mv[1]*x*.55));B=zoom(B,b,1+.16*(1-x)**2,(b[0]-mv[0]*(1-x)*.55,b[1]-mv[1]*(1-x)*.55));return lmix(bokeh(A,r),bokeh(B,r),m)
    if kd=='thru':
        g_=o.get('g',2.6);e=u**g_;z=o['z']**e;v=o['z']**((min(u+.03,1))**g_)/z-1;A=rad(zoom(A,o['a'],z,(o['a'][0]+(540-o['a'][0])*e,o['a'][1]+(900-o['a'][1])*e)),(540,900),min(v*1.6,.16));y=(1-u)**2.6;zb=o['zb']**y;B=zoom(B,o['b'],zb,(o['b'][0]+(540-o['b'][0])*y,o['b'][1]+(900-o['b'][1])*y));r=34*math.sin(math.pi*min(max((u-.18)/.82,0),1))**1.4;return lmix(bokeh(A,r),bokeh(B,r),ss(*o.get('m',(.38,.72)),u))
    if kd=='pan':
        d=o['d'];e=lambda w:ss(0,1,w)*.55+.45*ss(.12,.88,w);x=e(u);sp=(e(min(u+.02,1))-e(max(u-.02,0)))/.04/((p+q)*F)*W*1.10;bl=int(abs(sp)*.75)|1;g=int(.10*W);X=x*(W+g);o_=np.zeros((H,W*2+g,3),np.uint8);L,Rr=(A,B) if d>0 else (B,A);o_[:,:W]=L;o_[:,W+g:]=Rr
        s=np.linspace(0,1,g)[None,:,None];L1,R1=cv2.blur(L[:,-12:],(23,81))[:,-1:],cv2.blur(Rr[:,:12],(23,81))[:,:1];wl=(L1[:,:].astype('f4')*(1-s)+R1.astype('f4')*s)*(.10+.9*np.abs(2*s-1)**1.6);o_[:,W:W+g]=wl.astype(np.uint8);a=X if d>0 else (W+g)-X;f=cv2.warpAffine(o_,np.float32([[1,0,-a],[0,1,0]]),(W,H),flags=cv2.INTER_LINEAR);return cv2.blur(f,(bl,1)) if bl>2 else f
    if kd=='light':
        xx=np.linspace(0,1,270,dtype='f4')[None];yy=np.linspace(0,1,480,dtype='f4')[:,None];s=xx*.8+yy*.2 if o['d']>0 else 1-xx*.8-yy*.2;pos=-.25+1.5*ss(0,1,u);m=np.clip((pos-s)/.42+.5,0,1);m=m*m*(3-2*m);m=cv2.resize(m,(W,H))[...,None];r=16*math.sin(math.pi*u);return lmix(bokeh(A,r),bokeh(B,r*.6),m)
    if kd=='hole':
        global _hm
        fz=get(pk,c-p)
        if '_hm' not in globals():_hm=holemask(get(pk,c-p))
        m,ce,w=_hm;e=u**2.2;z=9.0**e;q=(ce[0]+(540-ce[0])*ss(0,.8,u),ce[1]+(820-ce[1])*ss(0,.8,u));v=9.0**((min(u+.025,1))**2.2)/z-1;Az=zoom(fz,ce,z,q);mz=cv2.warpAffine(m,np.float32([[z,0,q[0]-z*ce[0]],[0,z,q[1]-z*ce[1]]]),(W,H),flags=cv2.INTER_LINEAR);x=ss(0,1,u);zb=.31+.69*x
        Bz=cv2.warpAffine(B,np.float32([[zb,0,q[0]*(1-x)+540*x-zb*540],[0,zb,q[1]*(1-x)+820*x-zb*820]]),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT);mz=np.maximum(mz,ss(.80,1,u))[...,None];br=ss(0,.35,u);sh=1-.45*(1-x)*(1-cv2.GaussianBlur(cv2.resize(mz[...,0],(135,240)),(0,0),7));sh=cv2.resize(sh.astype('f4'),(W,H))[...,None];Az=rad(Az,(int(q[0]),int(q[1])),min(v*1.5,.12));return np.clip(Az*(1-mz)+Bz*mz*br*sh,0,255).astype(np.uint8)
# --- the thread: her voice leaves his phone and arrives at her radio
def thread(f,t):
    if not 7.0<=t<=7.75:return f
    l=np.zeros((H,W),np.uint8);u=ss(7.12,7.50,t);x=np.linspace(0,1,120);X=-20+x*(560);Y=1010+34*np.sin(x*9)*(1-x)-110*x**2*(3-2*x);b=u;a=max(0,ss(7.30,7.70,t));m=(x<=b)&(x>=a);pt=np.stack([X,Y],1)[m]
    if len(pt)>1:cv2.polylines(l,[np.int32(pt*16)],False,255,4,cv2.LINE_AA,4)
    s=cv2.resize(l,(270,480),interpolation=cv2.INTER_AREA);g=cv2.resize(cv2.GaussianBlur(s,(0,0),2.2),(W,H)).astype('f4')*1.3+cv2.resize(cv2.GaussianBlur(s,(0,0),8),(W,H)).astype('f4')*1.5;c=K.MINT*(1-u)+np.array([96,190,255],'f4')*u;return np.clip(f+((l*.95+g)/255)[...,None]*c,0,255).astype(np.uint8)
_x=np.arange(256)/255.;_L=np.zeros((1,256,3),np.uint8)
for _c,(lo,hi) in enumerate(((.020,.965),(.014,.985),(.008,1.0))):_y=_x+.012*np.sin((_x-.5)*2*np.pi);_L[0,:,_c]=np.clip((lo+(hi-lo)*np.clip(_y,0,1))*255,0,255)
def look(f):
    """one lens and one print for everything: soft halation round the lights, the same blacks, the same whites"""
    s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA);h=cv2.subtract(s,np.full_like(s,150));h=cv2.addWeighted(cv2.GaussianBlur(h,(0,0),5),.6,cv2.GaussianBlur(h,(0,0),16),.5,0);h=cv2.multiply(h,np.array([.45,.65,1.,0.]),scale=.42);return cv2.LUT(cv2.add(f,cv2.resize(h,(W,H))),_L)
def frame(t):
    i=max(q for q in range(len(S)) if S[q][1]<=t+1e-6);k,c=S[i]
    if i+1<len(S):
        n,cn=S[i+1];j=J[n]
        if j[0]!='cut' and t>=cn-j[1]:return look(thread(join(n,k,t,cn),t))
    if i>0:
        j=J[k]
        if j[0]!='cut' and t<c+j[2]:return look(thread(join(k,S[i-1][0],t,c),t))
    return look(thread(get(k,t),t))
def writer(p):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-g','15','-bf','0','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p],stdin=subprocess.PIPE)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='still':cv2.imwrite('/tmp/w69/Q.jpg',np.hstack([cv2.resize(frame(float(t)),(360,640),interpolation=cv2.INTER_AREA) for t in sys.argv[2].split(',')]))
    elif m=='cut':
        rows=[]
        for k in sys.argv[2].split(','):
            c=dict(S)[k];p,q=(J[k][1:3] if J[k][0]!='cut' else (.1,.1));rows.append(np.hstack([cv2.putText(cv2.resize(frame(c-p-.05+(p+q+.1)*i/8),(200,356),interpolation=cv2.INTER_AREA),k if i==0 else '',(6,24),0,.7,(0,255,255),2) for i in range(9)]))
        cv2.imwrite('/tmp/w69/Q.jpg',np.vstack(rows))
    else:
        ids=[k for k,_ in S] if sys.argv[2]=='all' else sys.argv[2].split(',')
        for k in ids:
            i=[q for q,_ in S].index(k);a=int(round(S[i][1]*F));b=int(round((S[i+1][1] if i+1<len(S) else END)*F));w=writer(O+k+'.mp4')
            for n in range(a,b+(2 if i+1==len(S) else 0)):w.stdin.write(frame(n/F).tobytes())
            w.stdin.close();w.wait();print(k,b-a,flush=True)
