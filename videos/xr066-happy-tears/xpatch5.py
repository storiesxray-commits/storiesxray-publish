"""xr066 V3, round 5 (26/12): the sea of tears. Picks each passage from its clean source and draws ours on top.
 0-4.25 xsea A | 4.25-9.72 the real night and the real breakfast (V3 of commit 76741c0) | 9.72-19.55 her answer and the X-ray | 19.55-28.55 xsea B + brand
 28.55-57.45 the experiment, the coffee | 57.45-63.35 xsea D (the room stops on 'pause?') | 63.35-66.8 the hug | 66.8-68.4 xsea C, still
python xpatch5.py <v3 first> <v3 round 4> <dir with fA fB fC fD> <sting frames dir> <mix.wav> <out.mp4> [--still t,..]"""
import sys,os,json,subprocess,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
V1,V4,WK,SG,WAV,OUT=sys.argv[1:7]; R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..'); W,H,FPS=1080,1920,60; END=68.4
T=json.load(open(R+'/out/xr066-happy-tears/timing.json')); sm=lambda a,b,t:(lambda u:float(u*u*(3-2*u)))(np.clip((t-a)/(b-a),0,1))
YY,XX=np.mgrid[0:H,0:W].astype(np.float32); rng=np.random.default_rng(9)
VG=(1-.30*np.clip(np.hypot((XX-540)/760,(YY-960)/1240)-.55,0,1))[...,None].astype(np.float32); GR=[rng.normal(0,2.2,(H,W,1)).astype(np.float32) for _ in range(9)]
F5,F7=[ImageFont.truetype(R+f'/assets/fonts/SpaceGrotesk-{w}.ttf',74) for w in(500,700)]; KEY={'crying','happy','sad','same','joy','cry','roaring','go','roar','pause','still','stay','93%','91%','gland','fine'}; CH=[]
for s in T['sentences']:                                           # the same chunks as v3cut.py
    cur=[]
    for w in s['words']:
        d=w['w']
        if d=='percent': continue
        d={'93':'93%','91':'91%','GO.':'GO.','JOY':'joy'}.get(d,d)
        if cur and (len(cur)>=6 or len(' '.join(x[0] for x in cur)+d)>27): CH.append(cur); cur=[]
        cur.append((d,w['s']))
        if d[-1] in '.?!:' : CH.append(cur); cur=[]
    if cur: CH.append(cur)
CH=[c for c in CH if c]; CH[0]=[(w,-1) for w,_ in CH[0]]
def capim(t):
    i=max([k for k,c in enumerate(CH) if c[0][1]-.05<=t],default=None)
    if i is None or 24.6<t<26.0 or t-CH[i][-1][1]>1.6: return None
    if t>=19.55 and CH[i][-1][1]<19.55: return None              # 'eye.' ends with its shot
    c=CH[i]; im=Image.new('RGBA',(W,240),(0,0,0,0)); d=ImageDraw.Draw(im); sp=20; lines=[[]]
    for w in c:
        if sum(F7.getlength(x[0])+sp for x in lines[-1])+F7.getlength(w[0])>960: lines.append([])
        lines[-1].append(w)
    for r,L in enumerate(lines):
        x=(W-sum((F7 if x[0].lower().strip('.,?!:') in KEY else F5).getlength(x[0])+sp for x in L)+sp)/2
        for w,ts in L:
            k=w.lower().strip('.,?!:') in KEY; f=F7 if k else F5; a=int(255*sm(ts-.08,ts+.08,t)) if ts>=0 else 255; d.text((x,20+r*88),w,font=f,fill=((134,232,219) if k else (255,255,255))+(a,),stroke_width=4,stroke_fill=(8,12,18,int(a*.75))); x+=f.getlength(w)+sp
    return np.array(im)
def caps(g,t,y=1330):
    q=capim(t)
    if q is None: return g
    a=q[...,3:].astype(np.float32)/255; g=g.copy(); z=g[y:y+240].astype(np.float32); g[y:y+240]=np.uint8(z*(1-a)+q[...,2::-1]*a); return g
def cold(g,k):
    if k<=0: return g
    f=g.astype(np.float32); y=f.mean(2,keepdims=True); red=np.clip((f[...,2]-np.maximum(f[...,0],f[...,1])*1.45)/45,0,1)[...,None]; c=y*np.float32([1.10,1.04,.90]); return np.uint8(np.clip(f*(1-k*(1-red)*.82)+c*k*(1-red)*.82,0,255))
def pause(img,cx,cy,s,a):
    if a<=0: return img
    m=np.zeros((H,W),np.uint8); [cv2.rectangle(m,(int(cx+d*s-s*.2),int(cy-s*.62)),(int(cx+d*s+s*.2),int(cy+s*.62)),255,-1) for d in(-.38,.38)]
    q=cv2.GaussianBlur(m,(0,0),1.3).astype(np.float32)/255; sh=cv2.GaussianBlur(m,(0,0),22).astype(np.float32)/255; g=img*(1-.45*a*sh[...,None]); return np.uint8(np.clip(g*(1-q[...,None]*a*.95)+np.float32([250,255,252])*q[...,None]*a*.95,0,255))
DK=(1-.34*np.exp(-((YY-1420)/170)**4))[...,None].astype(np.float32)   # quiet water behind the words
stg=sorted(glob.glob(SG+'/st_*.png'))
def rew(img,cx,cy,s,a):
    m=np.zeros((H,W),np.uint8); [cv2.fillPoly(m,[np.int32([[cx+d*s+s*.45,cy-s*.55],[cx+d*s+s*.45,cy+s*.55],[cx+d*s-s*.45,cy]])],255,cv2.LINE_AA) for d in(-.46,.46)]; q=cv2.GaussianBlur(m,(0,0),1).astype(np.float32)[...,None]/255; return np.uint8(np.clip(img*(1-q*a*.95)+np.float32([250,255,252])*q*a*.95,0,255))
def sea(d,i,t):
    g=cv2.imread(f'{WK}/{d}/{i:05d}.jpg'); k=0
    if t<4.25:
        k=sm(2.6,2.75,t)*(1-sm(3.5,3.7,t)); g=cold(g,.8*k); g=pause(g,540,1180,104,sm(2.6,2.73,t)*(1-sm(3.38,3.5,t)))
        if t>=3.5: g=rew(g,540,1180,112,sm(3.5,3.6,t)*(1-sm(4.05,4.2,t)))
    elif 57<t<64: g=pause(g,540,1180,104,sm(57.60,57.72,t)*(1-sm(58.25,58.6,t)))
    has=capim(t) is not None; f=g.astype(np.float32)
    if has: f=f*DK
    if 23.95<=t<27.2:                                               # the brand, over the water that keeps moving
        u=(t-23.95)/3.25; q=sm(23.95,24.4,t)*(1-sm(26.8,27.2,t)); b=cv2.GaussianBlur(cv2.resize(np.uint8(np.clip(f,0,255)),(270,480)),(0,0),4); f=f*(1-q*.8)+cv2.resize(b,(W,H)).astype(np.float32)*q*.8*.74; im=cv2.imread(stg[min(len(stg)-1,int(u*len(stg)))],-1); a=im[...,3:].astype(np.float32)/255; f=f*(1-a)+im[...,:3]*a
    return caps(np.uint8(np.clip(f*(1-(1-VG)*.6)+GR[(i//2)%9]*.8,0,255)),t)
C1,C4=cv2.VideoCapture(V1),cv2.VideoCapture(V4); pos={}
def src(c,i):
    if pos.get(id(c))!=i: c.set(cv2.CAP_PROP_POS_FRAMES,i)
    pos[id(c)]=i+1; return c.read()[1]
def frame(i):
    t=i/FPS
    if t<4.25-1e-6: return sea('fA',i,t)
    if t<9.72-1e-6: return src(C1,i)
    if t<19.55-1e-6: return src(C4,i)
    if t<28.55-1e-6:
        g=sea('fB',i,t)
        return g
    if t<57.45-1e-6: return src(C4,i)
    if t<63.35-1e-6: return sea('fD',i,t)
    if t<66.80-1e-6: return src(C4,i)
    return sea('fC',i,t)
if '--still' in sys.argv:
    for x in sys.argv[sys.argv.index('--still')+1].split(','): cv2.imwrite(f'{WK}/x_{float(x):06.2f}.jpg',frame(round(float(x)*60)),[1,93])
    sys.exit()
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-i',WAV,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','11','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(round(END*FPS)): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print('ok')
