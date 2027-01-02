"""Pool shots of xr071. python3 shots.py <shot|all> [--sheet]   -> /tmp/w71/p_<shot>.mp4 (60 fps native)"""
import sys,subprocess,os,math,numpy as np,cv2,time
O='/tmp/w71/';WARM='1.0 .78 .48';WHITE='1.0 .88 .70';MINT='.30 1.0 .78'
io=lambda a,b,x:(lambda q:q*q*q*(q*(q*6-15)+10))(min(max((x-a)/(b-a),0),1));ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(min(max((x-a)/(b-a),0),1));mx=lambda a,b,k:tuple(p*(1-k)+q*k for p,q in zip(a,b))
rng=np.random.default_rng(11);PICK=np.zeros(375,bool);PICK[0]=1;PICK[1+rng.permutation(374)[:134]]=1;assert PICK.sum()==135
ORD=rng.random(375)
def fpos(i,spr,t):
    r=2.35*math.sqrt((i+.5)/375);a=i*2.399963;return r*math.cos(a)*spr+.035*math.sin(t*.5+i*1.7),4.6+r*math.sin(a)*1.18*spr+.035*math.cos(t*.43+i*2.3)
def F(t,cam,aim,fov,pan=0.,rings=(),fl=None,spr=1.,fog=.012,lens=0.,foc=6.,roll=0.,board=None,dec=(),sph=(),tap=None):
    rings=[r for r in rings if r[2]>0 and r[3]>.003]
    s=' '.join(f'{x:.5f}' if isinstance(x,float) else str(x) for x in map(lambda q:float(q),(t,*cam,*aim,fov,lens,foc,roll,pan)))+f' {len(rings)} {1 if fl is not None else 0} {spr} {fog}\n'
    for x,z,a,m,c,d in rings:s+=f'{x:.4f} {z:.4f} {a:.4f} {m:.4f} {c} {d}\n'
    if fl is not None:s+=' '.join(f'{x:.3f}' for x in fl)+'\n'
    s+=('1 '+' '.join(f'{x:.4f}' for x in board) if board else '0 0 0 0 1 0 0')+f'\n{len(dec)}\n'
    for k,x,z,h,g,c in dec:s+=f'{k} {x:.4f} {z:.4f} {h:.4f} {g:.4f} {c}\n'
    s+=f'{len(sph)}\n'+''.join(f'{a:.4f} {b:.4f} {c:.4f} {d:.4f}\n' for a,b,c,d in sph)+(' '.join(map(str,tap)) if tap else '0 0 0 0')+'\n';return s
def flash(t,a,d=.45):return .80*ss(a-.02,a+.12,t)*(1-ss(a+d-.05,a+d+.34,t))
TOP=((0,4.5,4.35),(0,0,4.6),1.20)
def s05(t):   # 10.10 one float, then a field without end, then 1 in 3
    k=io(.9,4.1,t);cam=mx((.30,.22,3.95),TOP[0],k);aim=mx((.10,.05,4.62),TOP[1],io(.7,3.8,t));cam=(cam[0]+.25*math.sin(math.pi*k),cam[1],cam[2]-1.0*math.sin(math.pi*k)*(1-k))
    fl=np.zeros(375);n=np.arange(375);on=1.15+2.5*np.sqrt(n/375)+.35*ORD;tm=6.02+1.1*ORD;RG=[]
    for i in n:
        w=1. if i==0 else ss(on[i],on[i]+.35,t);m=ss(tm[i],tm[i]+.22,t) if PICK[i] else 0
        fl[i]=m*1.0 if m>.5 else -w*(.62*(1-2*m if PICK[i] else 1-.80*ss(6.0,7.1,t)))
        if PICK[i] and t>tm[i]:x,z=fpos(i,.68,t);q=t-tm[i];RG.append((x,z,.04+q*.13,.17*(1-ss(.25,.85,q)),MINT,.25))
    return F(t,cam,aim,.66+(TOP[2]-.66)*k,0.,RG,fl,.68,lens=.012*(1-k),foc=.72+3.8*k)
CAM=((0,1.5,-1.5),(0,1.75,12),.85)
def s10(t):   # 23.85 the hall, then the test: 27.20 beep, 28.60 beep, 30.00 nothing
    k=io(-1.6,2.5,t);cam=mx((0,2.05,-5.6),CAM[0],k);p=.045*ss(.15,.9,t)+flash(t,3.35)+flash(t,4.75)+flash(t,6.15)
    R=[(0,5.2,(t-a)*1.12,1.05*(1-ss(.95,1.45,t-a)),WHITE,1) for a in(3.35,4.75)];return F(t,cam,CAM[1],CAM[2],p,R)
def s10n(t):   # 2/1/2027: the board wakes while it is named, a shorter wait, then beep, beep, nothing
    k=io(-1.2,2.3,t);cam=mx((.55,1.15,-3.4),CAM[0],k);p=.07*ss(-.1,.25,t)+.17*ss(.35,.85,t)*(1-ss(1.7,2.5,t))+.0*t+flash(t,2.90)+flash(t,4.30)+flash(t,5.70)
    R=[(0,5.2,(t-a)*1.12,1.05*(1-ss(.95,1.45,t-a)),WHITE,1) for a in(2.90,4.30)];return F(t,cam,CAM[1],CAM[2],p,R)
def s13(t):   # 33.40 the last one again, from the water: not one ripple
    k=io(-.8,3.6,t);return F(t,mx((.95,.30,1.2),(.45,.24,2.0),k),(0,1.72,12),.80,.045+.80*ss(1.42,1.58,t)*(1-ss(2.22,2.6,t)),lens=.01,foc=7)
def s21(t):   # 55.95 same frame as the test; a ring of light crosses, the water does not move
    u=t-1.02;return F(t,CAM[0],CAM[1],CAM[2],.045+.80*ss(.28,.45,t)*(1-ss(2.35,2.8,t)*.55),[(0,5.2,1.0*u+1.15*max(u,0)**2,2.0*(1-ss(1.55,1.8,u)),MINT,0)])
def s24(t):   # 63.40 drip, drip, and a ring that did not wait for the drop
    TZ,TY=5.2,1.92;S=[]
    for hit in(.10,.90):
        q=t-(hit-.40)
        if 0<q<.40:S.append((0,TY-.10-(TY-.10)*(q/.40)**2,TZ,.075))
    for a,b in((.12,.50),(.95,99)):   # the next drop swells at the lip and stays
        if a<t<b:g=ss(a,a+.7,t);S.append((.004*math.sin(t*7),TY-.02-.085*g,TZ,.03+.052*g))
    R=[(0,TZ,(t-h)*1.0,1.0*(1-ss(.9,1.7,t-h)),WHITE,1) for h in(.10,.90)]+[(0,TZ,(t-1.72)*.95,2.1*ss(1.72,1.95,t),MINT,0)]
    k=io(-.5,3.4,t);return F(t,mx((.55,1.55,-.35),(.30,1.42,.35),k),(0,.62,5.2),.66,-1.,R,sph=S,tap=(5.,0,TY,TZ),lens=.05,foc=5.6)
def s28(t):   # 74.60 a sleeping brain over its reflection; 78.90 its own name; 80.30 other names
    k=io(-.6,6.2,t);br=.5+.5*math.sin(2*math.pi*(t-1.1)/3.4);w=.95*ss(4.22,4.5,t)*(1-.72*ss(4.9,5.6,t))+.20*ss(5.70,5.9,t)*(1-ss(6.1,6.7,t))
    D=[];mv=lambda a,b:io(a,b,t)
    a=mv(-4.1,4.35) if SLOW else mv(2.75,4.35);D.append((0,0,3.0+2.9*a,.95,1.5*(ss(-3.3,-2.5,t) if SLOW else ss(2.75,3.15,t))*(1-ss(4.25,4.75,t)),WHITE))
    a=mv(4.55,5.80);g=0. if SOLO else 1.15*(ss(5.22,5.45,t) if SLOW else ss(4.55,4.9,t))*(1-ss(5.9,6.4,t));D+=[(1,-.46 if SLOW else -.52,3.7+2.0*a,.50,g,WHITE),(2,.44 if SLOW else .52,3.5+2.0*a,.50,g,WHITE)]
    R=[(0,5.9,(t-4.25)*1.0,.9*(1-ss(.8,1.5,t-4.25)),WHITE,.5),(-.52,5.7,(t-5.75)*.7,.35*(1-ss(.4,.8,t-5.75)),WHITE,.3),(.52,5.5,(t-5.80)*.7,.35*(1-ss(.4,.8,t-5.80)),WHITE,.3)]
    R+=[(x,z,(t-b)*.55,.30*(1-ss(.7,1.5,t-b)),WHITE,.4) for x,z,b in((-1.5,8.6,.1),(1.3,8.0,1.0),(-.9,7.6,1.9))]
    if SLOW:   # three setups: beside it, from above, and in front for the answer
        if t<0:c,a=mx((1.75,.72,2.1),(1.25,.66,2.5),io(-3.6,.1,t)),(.05,1.08,7)
        elif t<2.95:c,a=mx((-.20,2.75,.10),(-.05,2.45,.60),io(-.2,3.1,t)),(0,1.06,6.4)
        else:c,a=mx((.06,1.12,.9),(0,1.02,1.7),io(2.8,6.7,t)),(0,.92,7)
        return F(t,c,a,.80,-1.,R,board=(0,1.12+.02*br,7.0,1.12,.50+.26*br+.5*w,w),dec=[d for d in D if d[4]>.01])
    return F(t,mx((.10,1.22,.1),(0,1.05,1.5),k),(0,.92,7),.80,-1.,R,board=(0,1.12+.02*br,7.0,1.12,.50+.26*br+.5*w,w),dec=[d for d in D if d[4]>.01])
def s33(t):   # 89.20 the same 135, calm; down to one; 92.80 its ring comes back, closer and closer
    k=io(.5,3.5,t);cam=mx(TOP[0],(.16,1.25,2.95),k);aim=mx(TOP[1],(.13,.03,4.66),k);far=ss(1.8,3.4,t);fl=np.where(PICK,.85,-.12)*(1-far*.94);fl[0]=.95+.15*math.sin(t*2.2)
    x,z=fpos(0,.68+.55*far,t);R=[(x,z,.05+(t-a)*.42,.42*(1-ss(.6,1.3,t-a)),MINT,.7) for a in(3.55,4.10,4.55,4.90,5.18,5.42)]
    w=ss(5.95,6.55,t);fl[1]=-1.05*w if w>0 else fl[1];x1,z1=fpos(1,.68+.55*far,t);R=[(a,b,c,d*(1-.75*ss(5.8,6.4,t)),e,g) for a,b,c,d,e,g in R]+[(x1,z1,.05+(t-6.15)*.34,.50*(1-ss(.9,1.7,t-6.15)),WARM,.7)]
    return F(t,cam,aim,TOP[2]+(.62-TOP[2])*k,0.,R,fl,.68+.55*far,lens=.012*k,foc=2.1+2.4*(1-k))
def s15p(t):   # 1/1/2027 short cut: round after round, flash and ring, seen from above the water; the fourth flash has no ring
    B=(.10,.95,1.80);k=io(-.4,3.8,t);p=.045+sum(flash(t,a,.30)*.72 for a in B)+flash(t,2.62,.55)
    R=[(0,5.2,(t-a)*1.5,1.15*(1-ss(.62,1.05,t-a)),WHITE,1) for a in B];return F(t,mx((-1.5,3.3,1.0),(-.55,2.9,1.7),k),(-.35,.55,6.9),.92,p,R)
def s28n(t):
    return NO_OTHERS(t+1.62)
def NO_OTHERS(u):
    global SOLO
    SOLO=True;r=s28(u);SOLO=False;return r
SOLO=SLOW=False
def s28l(t):   # 1/1/2027: the whole answer about the name in one take: his name drifts in from far, slowly, and lands on 'own name'
    global SLOW
    SLOW=True;r=s28(t-3.45);SLOW=False;return r
SH=dict(s10n=(s10n,6.85),s15p=(s15p,3.4),s28n=(s28n,3.95),s28l=(s28l,10.05),s05=(s05,7.9),s10=(s10,7.23),s13=(s13,3.0),s21=(s21,2.8),s24=(s24,2.95),s28=(s28,6.6),s33=(s33,7.65))
def assets():
    sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../street'));from brain import make
    v,a,h=make(512);yy,xx=np.mgrid[0:512,0:512]/512.;a1=np.exp(-(((xx-.56)/.13)**2+((yy-.50)/.075)**2));a=cv2.GaussianBlur(a,(0,0),1.2)
    np.dstack([np.clip(v*.82,0,1),np.clip(a,0,1),np.clip(a1*a*h,0,1)]).__mul__(255).astype(np.uint8).tofile(O+'brain.raw')
    from PIL import Image,ImageDraw,ImageFont;out=[];ft=FONT
    for w in('Danny','Emma','Lucas'):
        im=Image.new('L',(512,128));d=ImageDraw.Draw(im);f=ImageFont.truetype(ft,112)
        try:f.set_variation_by_axes([700])
        except Exception:pass
        b=d.textbbox((0,0),w,font=f);d.text((256-(b[0]+b[2])/2,60-(b[1]+b[3])/2),w,255,font=f);q=np.asarray(im).astype(np.float32);q=np.maximum(cv2.GaussianBlur(q,(0,0),1.),cv2.GaussianBlur(q,(0,0),7)*.35);out.append(q.astype(np.uint8))
    np.stack(out).tofile(O+'names.raw')
import glob
FONT=(glob.glob('/usr/share/fonts/**/SpaceGrotesk*.ttf',recursive=True)+glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../../**/SpaceGrotesk*.ttf',recursive=True)+['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])[0]
def shoot(L,W,H,spp):
    p=subprocess.Popen([O+'pool',str(W),str(H),str(spp),O+'brain.raw',O+'names.raw'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    import threading;threading.Thread(target=lambda:(p.stdin.write(''.join(L).encode()),p.stdin.close()),daemon=True).start()
    for _ in L:yield np.frombuffer(p.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
if __name__=='__main__':
    if not os.path.exists(O+'brain.raw') or '--assets' in sys.argv:assets()
    for n in(SH if sys.argv[1]=='all' else sys.argv[1].split(',')):
        g,d=SH[n]
        if '--sheet' in sys.argv:
            T=np.arange(.1,d,.5 if d>5 else .32);cv2.imwrite(f'{O}sheet_{n}.jpg',np.hstack([cv2.resize(x,(216,384),interpolation=cv2.INTER_AREA) for x in shoot([g(float(t)) for t in T],432,768,5)])[...,::-1]);continue
        N=int(round(d*60))+6;q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','60','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','11','-g','30','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{O}p_{n}.part.mp4'],stdin=subprocess.PIPE);t0=time.time()
        for i,x in enumerate(shoot([g(j/60) for j in range(N)],1080,1920,7)):
            q.stdin.write(x.tobytes())
            if i%60==0:print(n,i,N,round(time.time()-t0),flush=True)
        q.stdin.close();q.wait();os.replace(f'{O}p_{n}.part.mp4',f'{O}p_{n}.mp4');print('DONE',n,flush=True)
