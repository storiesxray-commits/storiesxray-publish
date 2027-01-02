"""xr079: our world (cloud parts) + the two friends (real takes, local only) + X-ray of the sofa + words.
python comp.py <parts dir> <mix.wav> <out.mp4> [--range a b]  |  --still t,.. <out dir>"""
import sys,os,glob,json,subprocess,re,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import film as F, sofa as Z
R=F.R; W,H=1080,1920; PD=sys.argv[1]; T=json.load(open(R+'/out/xr079-friend-moved-away/timing.json')); sm=F.ss; MINT=np.float32([.60,.91,.86])   # rgb
# ---- our world, frame by frame
IDX={}
for p in sorted(glob.glob(PD+'/**/f_*.json',recursive=True)):
    for k,i in enumerate(json.load(open(p))): IDX[i]=(p,k)
class Part:
    def __init__(s,p,k0=0): q=lambda a,b:subprocess.Popen(['ffmpeg','-v','error','-i',p.replace('/f_',f'/{a}_').replace('.json','.mkv'),*(['-vf',f'select=gte(n\\,{k0})','-vsync','0'] if k0 else []),'-f','rawvideo','-pix_fmt',b,'-'],stdout=subprocess.PIPE,bufsize=1<<24); s.p,s.k,s.a,s.b=p,k0,q('c','rgb48le'),q('m','rgb24')
    def next(s): s.k+=1; return F.dec(np.frombuffer(s.a.stdout.read(W*H*6),np.uint16).reshape(H,W,3)),np.frombuffer(s.b.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
    def close(s): [q.kill() for q in(s.a,s.b)]
cur=None
def world(i):
    global cur
    p,k=IDX[i]
    if cur is None or cur.p!=p or cur.k!=k:
        if cur: cur.close()
        cur=Part(p,k)
    return cur.next()
def mist(c,m,cam,fov,t):
    """the crane: the field's horizon seam is healed and the stretched far ground melts into the mist"""
    e,a=np.asarray(cam[0],float),np.asarray(cam[1],float); d=a-e; d[2]=0; y=Z.project(cam,fov,W,H,e+d/np.linalg.norm(d)*4000)[1]; h=int(round(y)); free=(cv2.dilate(m[...,1],np.ones((5,5),np.uint8))<8)[...,None].astype(np.float32); q=np.flatnonzero((m[max(h-20,0):h+40,:,1]>90).mean(1)>.3); h=h if not len(q) else int(q.mean())+max(h-20,0); free[:h+14]=1.   # nothing of ours reaches the horizon
    if 30<h<H-30:
        A,B=c[h-14:h-10].mean(0),c[h+10:h+14].mean(0); k=np.linspace(0,1,21)[:,None,None]; c[h-10:h+11]=cv2.GaussianBlur((A*(1-k)+B*k).astype(np.float32),(0,0),5)*free[h-10:h+11]+c[h-10:h+11]*(1-free[h-10:h+11])
    q=free*np.minimum(c,2.2); b=lambda x:cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),9),(W,H)); B=b(q)/np.maximum(b(free[...,0]),.05)[...,None]
    c=np.where((free>.5)&(YY>h)[...,None]&(YY<h+430)[...,None],np.minimum(c,B*1.25),c)
    S=lambda p,q:(lambda v:v*v*(3-2*v))(np.clip((YY-p)/(q-p),0,1)); w=(S(h-60,h+10)*(1-S(h+250,h+420)))[...,None]*free*sm(3.9,4.7,t)*.88; return c*(1-w)+B*w
# ---- words
KEY={'moving','away','nothing','close','18','family','friends','drifted','call','women','men','talking','together','25','promise','her','him','coming','closer','difference'}; CH=[]; NUM={'eighteen':'18'}
for s in T['sentences']:
    c=[]
    for w in s['words']:
        c.append((NUM.get(w['w'],w['w']),w['s'],w.get('e',w['s']+.3))); 
        if w['w'][-1] in '.?!:,' or len(' '.join(x[0] for x in c))>34 or w['w'] in('followed','ended'): CH.append(c); c=[]
    if c: CH.append(c)
M=[]                                                                  # a word never stands alone
for c in CH:
    if M and len(c)==1 and len(' '.join(x[0] for x in M[-1]+c))<36 and not any(M[-1][0][1]<k<=c[0][1] for k in F.CUTS): M[-1]+=c
    else: M.append(c)
CH=M; CH[0]=[(a,-1 if k<6 else b,e) for k,(a,b,e) in enumerate(CH[0])]; F5,F7=[ImageFont.truetype(R+f'/assets/fonts/SpaceGrotesk-{w}.ttf',80) for w in(500,700)]; BIG=ImageFont.truetype(R+'/assets/fonts/SpaceGrotesk-700.ttf',112)
def words(g,t):
    i=max([k for k,c in enumerate(CH) if c[0][1]-.06<=t],default=None)
    if i is None: return g
    c=CH[i]; cut=next((k for k in F.CUTS+[F.END] if k>max(c[0][1],0)+.01 and k>=c[-1][1]-.05),99); end=min(c[-1][2]+.75,cut)
    if t>=end or any(k>0 and c[0][1]<k<=t and k>c[-1][1] for k in F.CUTS): return g
    f=lambda w:(BIG if w[0].isdigit() else F7 if w.lower().strip('.,?!:') in KEY else F5); sp=20; L=[[]]
    for w in c:
        if sum(f(x[0]).getlength(x[0])+sp for x in L[-1])+f(w[0]).getlength(w[0])>860: L.append([])
        L[-1].append(w)
    im=Image.new('RGBA',(W,330),(0,0,0,0)); d=ImageDraw.Draw(im); out=1-sm(end-.12,end,t) if end<cut-.02 else 1
    for r,l in enumerate(L):
        x=(W-sum(f(w[0]).getlength(w[0])+sp for w in l)+sp)/2
        for w,ts,_ in l:
            q=f(w); k=w.lower().strip('.,?!:') in KEY or w[0].isdigit(); t0=c[0][1]; on=sm(ts-.05,ts+.12,t) if ts>=0 else 1; a=sm(t0-.06,t0+.12,t) if t0>=0 else 1; y=150+r*96+22*(1-a)**2; a*=out; k=k and on>.02; mixc=tuple(int(255+(q_-255)*on) for q_ in (134,232,219)); A=int(255*a); d.text((x+2,y+4),w,font=q,anchor='ls',fill=(6,10,14,int(A*.55)),stroke_width=5,stroke_fill=(6,10,14,int(A*.30))); d.text((x,y),w,font=q,anchor='ls',fill=(mixc if k else (255,255,255))+(A,),stroke_width=2,stroke_fill=(10,16,20,int(A*.8))); x+=q.getlength(w)+sp
    q=np.asarray(im); a=q[...,3:].astype(np.float32)/255; y=1275; z=g[y:y+330].astype(np.float32); sh=cv2.GaussianBlur(a,(0,0),26)[...,None]; z=z*(1-.42*np.clip(sh*1.5,0,1)); g=g.copy(); g[y:y+330]=np.uint8(z*(1-a)+q[...,2::-1]*a); return g
# ---- light that runs along the seam: a call
def pulse(c,cam,fov,y0,y1,k,side=-.43,z=.462,w=1.):
    """k 0..1 along the seam from y0 to y1"""
    ys=np.linspace(y0,y1,260); u=np.linspace(0,1,260); P=[Z.project(cam,fov,W,H,(side,y,z)) for y in ys]; e=np.zeros((H,W),np.float32); g=np.zeros((H//4,W//4),np.float32)
    for j in range(259):
        a=max(0,1-abs(u[j]-k)/.10)*(u[j]<=k+.01)
        if a<=0 or P[j][3]<.2: continue
        p,q=P[j],P[j+1]; cv2.line(e,(int(p[0]*8),int(p[1]*8)),(int(q[0]*8),int(q[1]*8)),float(a),max(1,int(.010*w*p[2])),cv2.LINE_AA,3); cv2.line(g,(int(p[0]*2),int(p[1]*2)),(int(q[0]*2),int(q[1]*2)),float(a),max(1,int(.018*w*p[2]/4)),cv2.LINE_AA,3)
    g=cv2.resize(cv2.GaussianBlur(g,(0,0),5)+.6*cv2.GaussianBlur(g,(0,0),16),(W,H)); return c+(e*1.3+g*.9)[...,None]*MINT
CALLS=[(17.55,18.45),(18.05,18.95),(18.55,19.45)]; WOMEN=[(20.35,20.95),(21.30,21.90),(21.75,22.30),(22.15,22.67)]; MEN=[(23.75,24.35),(24.35,24.95)]; LINE=[(25.35,26.3),(26.2,27.1)]
rng=np.random.default_rng(4); GR=[cv2.resize(rng.normal(0,3.0,(H,W,1)).astype(np.float32),(W,H))[...,None]*.9 for _ in range(11)]; YY,XX=np.mgrid[0:H,0:W].astype(np.float32); VG=(1-.24*np.clip(np.hypot((XX-540)/800,(YY-930)/1300)-.55,0,1))[...,None]
def bump(t):                                                          # the promise: a real fist bump on their real sofa
    L=sorted(glob.glob(F.PP+'/d60/f/*.jpg')); u=t-F.CUTS[1]; f=cv2.imread(L[min(len(L)-1,int(round((.62+u*.985)*60)))]); z=1.80+.13*sm(F.CUTS[1],F.CUTS[2],t); cx,cy=905,480+10*u; m=np.float32([[z,0,540-cx*z],[0,z,960-cy*z]]); cy=max(960/z,min(1080-960/z,cy)); m[1,2]=960-cy*z; g=cv2.warpAffine(f,m,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); q=cv2.GaussianBlur(g,(0,0),2.0); g=cv2.addWeighted(g,1.30,q,-.30,0).astype(np.float32); return g*np.float32([1.02,1.08,1.14])+4
def frame(i):
    t=T_=i/60; d=F.shot(t); n=d['name']
    if n=='bump': g=bump(t)
    else:
        t=F.warp(T_)                                                   # the effects were drawn on the old clock; words and people live on the real one
        c,m=world(i); c=c.copy(); cam,fov=d['cam'],float(d['fov'])
        if n=='crane': c=mist(c,m,cam,fov,t).astype(np.float32)
        if n=='call':
            xs=sorted(glob.glob(PD+f'/**/x_{i:05d}.jpg',recursive=True)); x=cv2.imread(xs[-1],0).astype(np.float32)/255; Y=m[...,2].astype(np.float32)/255*20-1; on=m[...,2]>6; line=-1.2+21*F.se(17.25,18.9,t)**1.15; a=(1/(1+np.exp(np.clip((Y-line)*9,-30,30))))*on; a=a*np.clip((Y-.40)/.06,0,1); a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.2)[...,None]; y=c.mean(2,keepdims=True); q=(y/(1+y))**1.05*np.float32([.13,.40,.39])*1.5; pv=F.pulse(t); gl=np.exp(-((Y-pv)/.55)**2)*on; X=q+x[...,None]*MINT*(1.15+2.2*gl[...,None]); c=c*(1-a)+X*a; e=np.exp(-((Y-line)/.10)**2)*on; c=c+(e+.35*cv2.GaussianBlur(e.astype(np.float32),(0,0),18))[...,None]*MINT*2.2*(1-sm(18.8,18.95,t))
        if n=='call':                                                  # the calls: light that leaves her phone and runs through the springs to him
            for a,b in CALLS:
                if a<t<b: c=pulse(c,cam,fov,.15,d['F'],((t-a)/(b-a))**1.25*1.1)
        if n=='women':
            for a,b in WOMEN:
                if a<t<b: c=pulse(c,cam,fov,.2,d['F'],(t-a)/(b-a)*1.1,w=2.2)
        if n=='men':
            for a,b in MEN:
                if a<t<b+.1: c=pulse(c,cam,fov,-.2,-3.2,(t-a)/(b-a)*1.1)
        if n=='line':
            for a,b in LINE:
                if a<t<b: c=pulse(c,cam,fov,-.3,-8*F.S,(t-a)/(b-a)*1.1,w=5.)
        c=F.put_people(Z,c,None,[m[...,0],m[...,1]],d,T_)
        b=cv2.resize(np.minimum(np.maximum(c-1.1,0),6),(W//4,H//4),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(b,(0,0),9)*.6+cv2.GaussianBlur(b,(0,0),30)*.4; c=c+cv2.resize(b,(W,H))*.10
        if n=='men': z_=1.16; c=cv2.warpAffine(c.astype(np.float32),np.float32([[z_,0,(1-z_)*380],[0,z_,0]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)   # the take ends under his knees
        if n=='study': k=sm(33.62,34.35,T_); c=c*(np.float32([.060,.085,.17])*(1-k)+k)                                  # the night they spent turns into morning while the seats arrive
        if n=='night':                                                 # the projector over their heads, and its picture flickering on them
            fl=1+.10*np.sin(t*23)+.07*np.sin(t*37+1); ax=(XX-1180)*-.985+(YY-420)*-.17; off=np.abs((YY-420)*.985-(XX-1180)*.17*-1*-1); bm=np.exp(-(off/np.maximum(.16*ax,8))**2*2.2)*(ax>0)*np.exp(-ax/1100.)*.16*fl; bm=cv2.GaussianBlur(bm.astype(np.float32),(0,0),6); c=c*(1+.10*(fl-1)*5*(YY>900)[...,None])+bm[...,None]*np.float32([.80,.90,1.05])
        g=Z.tone(c,1.06).astype(np.float32)
        if d['env'][0]=='s': g=g*(1-.20*sm(900,0,0) if 0 else 1)
    g=np.uint8(np.clip(g*VG+GR[(i//2)%11],0,255)); return words(g,T_)
if __name__=='__main__':
    if '--still' in sys.argv:
        k=sys.argv.index('--still'); os.makedirs(sys.argv[k+2],exist_ok=True)
        for x in sys.argv[k+1].split(','):
            try: cv2.imwrite(f'{sys.argv[k+2]}/{float(x):06.2f}.jpg',frame(round(float(x)*60)),[1,93])
            except Exception as e: print(x,repr(e)[:160])
        sys.exit()
    WAV,OUT=sys.argv[2:4]; a,b=(int(sys.argv[sys.argv.index('--range')+1]),int(sys.argv[sys.argv.index('--range')+2])) if '--range' in sys.argv else (0,round(F.END*60))
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','11','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',OUT],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait(); print('ok',a,b)
