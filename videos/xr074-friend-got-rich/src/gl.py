# driver for engine/glasses: scene description -> frames
import subprocess,struct,numpy as np,cv2,os,cairocffi as cairo
W0='/home/claude/w'
PW,PH=832,1080
wood=cv2.cvtColor(cv2.resize(cv2.imread(W0+'/wood.jpg'),(1024,1024),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)
wood.tofile(W0+'/wood.rgb')
F=os.path.expanduser('/home/claude/storiesxray-publish/assets/fonts/')
import ctypes
from PIL import Image,ImageDraw,ImageFont,ImageFilter
def font(s,b=700): return ImageFont.truetype(F+f'SpaceGrotesk-{b}.ttf',s)
def paper(w,h,seed=1):
    r=np.random.default_rng(seed); n=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),1.2)*7+cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),14)*30
    a=np.stack([238+n,232+n,220+n],-1).clip(0,255).astype(np.uint8); return Image.fromarray(a)
def place(txt,seed=1,w=512,h=256,size=150,sub=None):
    im=paper(w,h,seed); d=ImageDraw.Draw(im); d.rectangle((18,18,w-19,h-19),outline=(150,132,104),width=3)
    f=font(size)
    while d.textlength(txt,font=f)>w-90: size-=4; f=font(size)
    d.text((w/2,h/2-4 if not sub else h/2-22),txt,font=f,fill=(34,40,48),anchor='mm')
    if sub: d.text((w/2,h*.80),sub,font=font(40,500),fill=(90,84,74),anchor='mm')
    return np.dstack([np.array(im),np.full((h,w),255,np.uint8)])
class Tex:
    def __init__(s): s.l=[]; s.n={}
    def add(s,name,a): s.n[name]=len(s.l); s.l.append(np.ascontiguousarray(a.astype(np.uint8)))
    def write(s,p):
        with open(p,'wb') as f:
            f.write(struct.pack('i',len(s.l)))
            for a in s.l: f.write(struct.pack('ii',a.shape[1],a.shape[0])); f.write(a.tobytes())
class R:
    def __init__(s,w,h,spp,tex): s.w,s.h=w,h; s.p=subprocess.Popen([W0+'/glasses',str(w),str(h),str(spp),W0+'/wood.rgb',tex],stdin=subprocess.PIPE,stdout=subprocess.PIPE); s.last=None
    def frame(s,t,cam,tgt,fov,plate,glasses=(),cards=(),coins=(),rings=(),tube=None,bb=1.,bz=-4.2,bw=5.2,by=-.32,bx=0.,roll=0.):
        H=np.zeros(40,np.float32); H[0]=t; H[1:4]=cam; H[4:7]=tgt; H[7]=fov; H[8]=bb; H[9:13]=len(glasses),len(cards),len(coins),len(rings)
        if tube: H[13]=1; H[14]=tube.get('flow',0); H[15]=tube.get('rev',1.1); H[16:21]=tube['x1'],tube.get('y1',.93),tube['x2'],tube.get('y2',.93),tube.get('sag',-.02);H[27]=tube.get('strm',0);H[28]=tube.get('r',.058)
        H[21:26]=bz,bw,by,bx,roll; same=plate is s.last; H[26]=same; s.last=plate
        b=H.tobytes()
        for x in glasses: b+=np.array([x['x'],x.get('y',0),x.get('z',0),x.get('s',1),x['lev'],x.get('tx',0),x.get('tz',0),x.get('glow',0),x.get('rose',0),x.get('edge',.15),x.get('bub',.6),x.get('a',1)],np.float32).tobytes()
        for c in cards: b+=np.array([*c['c'],*c['u'],*c['w'],c['tex'],c.get('mode',0),c.get('op',1),c.get('emit',0),0],np.float32).tobytes()
        for c in coins: b+=np.array([*c['c'],*c['a'],c.get('r',.13),c.get('h',.014)],np.float32).tobytes()
        for c in rings: b+=np.array([*c['c'],c['R'],c['r'],c.get('l',.6)],np.float32).tobytes()
        if not same: b+=plate.tobytes()
        s.p.stdin.write(b); s.p.stdin.flush(); return np.frombuffer(s.p.stdout.read(s.w*s.h*3),np.uint8).reshape(s.h,s.w,3)
def pcard(tex,x,z,w=.42,h=.21,lean=.32,y=0.,yaw=0.):   # folded place card: its face leans back
    c,s=np.cos(yaw),np.sin(yaw); return dict(c=(x-np.sin(lean)*h*0,y+h*np.cos(lean),z-h*np.sin(lean)),u=(w*c,0,-w*s),w=(0,h*np.cos(lean),-h*np.sin(lean)),tex=tex)
