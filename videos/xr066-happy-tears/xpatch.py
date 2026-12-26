"""xr066 V3, round 4 (25/12 night): the finished V3 file with three passages replaced, so plain bank footage goes from ~35 % to under 26 %.
 2.50-3.50  the pause now lands at 2.5 s (the first shot was 2.9 s): her own frame at 2.5, colour drains, pause sign (same language as before)
 4.25-9.72  xnight.py A: our bed at night, the paper hearts land; the morning comes in   (was two real takes)
 58.75-63.35 xnight.py B: back on the bed, the sad photo; the hearts let go and hang    (was a real hug)
 66.00-end   on 'let go' a dry reframe onto her hands holding on (old caption removed, drawn again)
Captions in those passages are drawn again exactly like v3cut.py. Everything else is the V3 picture, frame for frame.
python xpatch.py <v3 video.mp4> <night frames dir A> <dir B> <mix.wav> <out.mp4>"""
import sys,os,json,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
SRC,DA,DB,WAV,OUT=sys.argv[1:6]; R=os.path.abspath(os.path.dirname(__file__)+'/../..'); W,H,FPS=1080,1920,60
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
def world(d,i,t):
    g=cv2.imread(f'{d}/{i:05d}.jpg'); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4); q=cv2.GaussianBlur(g,(0,0),1.6); g=cv2.addWeighted(g,1.35,q,-.35,0)
    return caps(np.uint8(np.clip(g*VG+GR[(i//2)%9],0,255)),t)
cap=cv2.VideoCapture(SRC); N=int(cap.get(7)); FZ=None
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-i',WAV,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(N):
    ok,f=cap.read(); t=i/FPS
    if not ok: break
    if 150<=i<210:                                                  # freeze on her own frame at 2.5 s
        if FZ is None:
            q=capim(2.5); m=np.zeros((H,W),np.uint8)
            if q is not None: m[1330:1570]=np.uint8(q[...,3]>8)*255
            FZ=cv2.inpaint(f,cv2.dilate(m,np.ones((7,7))),5,cv2.INPAINT_TELEA)
        u=t-2.5; s=1+.035*u; g=cv2.warpAffine(FZ,np.float32([[s,0,540*(1-s)],[0,s,700*(1-s)]]),(W,H),flags=cv2.INTER_CUBIC)
        k=sm(2.5,2.65,t); g=pause(cold(g,k),540,700,120,k*(1-sm(3.38,3.5,t))); f=caps(np.uint8(np.clip(g+GR[(i//2)%9]*.6,0,255)),t)
    elif 255<=i<584: f=world(DA,i,t)
    elif 3525<=i<3801: f=world(DB,i,t)
    elif i>=3960:                                                   # 'Then don't let go': cut in to the hands that hold on
        q=capim(t); m=np.zeros((240,W),np.uint8)
        if q is not None: m=cv2.dilate(np.uint8(q[...,3]>8)*255,np.ones((7,7)))
        b=f[1290:1610].copy(); mm=np.zeros((320,W),np.uint8); mm[40:280]=m; f=f.copy(); f[1290:1610]=cv2.inpaint(b,mm,5,cv2.INPAINT_TELEA)
        s=1.16+.012*(t-66.0); cx,cy=430,980; f=cv2.warpAffine(f,np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]]),(W,H),flags=cv2.INTER_CUBIC); f=caps(f,t)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait(); print('ok',N)
