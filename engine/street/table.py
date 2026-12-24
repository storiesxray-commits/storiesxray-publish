"""Shots of world B (100 phones). python table.py <work> <B13,B14,B16,B17|all> [--stills t,..] [--half]"""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.interpolate import PchipInterpolator as PI
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W0=sys.argv[1]; which=sys.argv[2]; half='--half' in sys.argv; st=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None
F=lambda s,w=700: ImageFont.truetype(f'{R}/assets/fonts/SpaceGrotesk-{w}.ttf',s)
AM,BL=(255,168,72),(70,140,255)
def grad(c0,c1):
    y=np.linspace(0,1,832)[:,None,None]; return Image.fromarray(np.uint8(np.broadcast_to(np.array(c0)*(1-y)+np.array(c1)*y,(832,384,3))))
def heart(d,x,y,s,c): t=np.linspace(0,2*np.pi,80); d.polygon([(x+s*.0625*16*np.sin(a)**3,y-s*.0625*(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))) for a in t],fill=c)
def person(d,x,y,s,c): d.ellipse((x-s*.32,y-s*.95,x+s*.32,y-s*.31),fill=c); d.rounded_rectangle((x-s*.62,y-s*.18,x+s*.62,y+s*.9),int(s*.5),fill=c); 
def atlas():
    L=[]; a=grad((12,16,24),(6,8,12)); L.append(a.copy())                                   # 0 off/dark
    a=grad((24,34,52),(10,14,22)); d=ImageDraw.Draw(a); d.text((192,400),'?',font=F(420),fill=(240,246,255),anchor='mm'); L.append(a)      # 1 question
    a=grad((16,22,34),(8,11,18)); d=ImageDraw.Draw(a); d.rounded_rectangle((26,60,358,400),52,fill=(150,92,34)); d.rounded_rectangle((26,432,358,772),52,fill=(34,72,150)); heart(d,192,200,84,(255,226,190)); d.text((192,340),'FAMILY',font=F(66),fill=(255,244,228),anchor='mm'); person(d,192,545,70,(206,224,255)); d.text((192,662),'SOMEONE',font=F(54),fill=(232,240,255),anchor='mm'); d.text((192,718),'ELSE',font=F(54),fill=(232,240,255),anchor='mm'); L.append(a)   # 2 choice
    a=grad((255,172,74),(208,100,24)); d=ImageDraw.Draw(a); heart(d,192,300,128,(255,246,230)); d.text((192,510),'FAMILY',font=F(84),fill=(66,30,4),anchor='mm'); L.append(a)     # 3 family
    a=grad((84,146,255),(28,72,190)); d=ImageDraw.Draw(a); person(d,192,300,108,(226,238,255)); d.text((192,480),'SOMEONE',font=F(68),fill=(8,20,58),anchor='mm'); d.text((192,552),'ELSE',font=F(68),fill=(8,20,58),anchor='mm'); L.append(a)   # 4 someone else
    A=Image.new('RGB',(384*len(L),832)); [A.paste(x,(384*i,0)) for i,x in enumerate(L)]; A.save(f'{W0}/atlas.ppm'); A.save(f'{W0}/atlas.jpg')
rng=np.random.default_rng(12)
def spread(n,fix):                                                 # scattered set (no clumps): best candidate of many draws; fix = phones forced in/out
    best=None
    for _ in range(4000):
        s=np.zeros(100,bool); i=rng.permutation([k for k in range(100) if k not in fix]); k0=[k for k,v in fix.items() if v]; s[k0]=1; s[i[:n-len(k0)]]=1; g=s.reshape(10,10); c=(g[1:]&g[:-1]).sum()+(g[:,1:]&g[:,:-1]).sum(); q=np.abs(g.sum(0)-n/10).sum()+np.abs(g.sum(1)-n/10).sum(); v=c*.5+q
        if best is None or v<best[0]: best=(v,s)
    return best[1]
HERO=64                                                             # the lonely amber phone of s14; its neighbours stay blue
fx={HERO:True,**{k:False for k in(63,65,54,74,53,55,73,75)}}; S35=spread(35,fx)
S80=S35.copy(); H17=25; must=[k for k in(H17,35,45,55,24,26,36,34) if not S35[k]]; S80[must]=1; rest=rng.permutation([k for k in range(100) if not S80[k]]); S80[rest[:80-S80.sum()]]=1
assert S35.sum()==35 and S80.sum()==80
sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
col=np.arange(100)%10; row=np.arange(100)//10; X=(col-4.5)*.112; Z=.09+row*.192; J=np.random.default_rng(5).random(100)
class K:
    def __init__(s,*k): s.T=[a[0] for a in k]; s.c=PI(s.T,np.array([[*a[1],*a[2],a[3],a[4],a[5]] for a in k]))
    def __call__(s,t): return s.c(np.clip(t,s.T[0],s.T[-1]))
hx,hz=X[HERO],Z[HERO]; qx,qz=X[H17],Z[H17]
#          t     cam                 aim              fov  lens  focus
C=dict(B13=K((31.2,(.10,.075,-.34),(.05,.0,.22),.80,.0050,.46),(32.7,(.03,.060,-.10),(.0,.0,.50),.80,.0050,.36),(34.0,(-.05,.17,.12),(-.03,.0,.62),.85,.0045,.45),(35.4,(-.03,1.10,.05),(-.0,.0,.72),.95,.0028,1.25),(36.5,(0,2.02,.22),(0,0,.90),1.02,.0008,2.05)),
 B14=K((36.4,(0,2.02,.22),(0,0,.90),1.02,.0008,2.05),(37.5,(0,1.97,.26),(0,0,.92),1.02,.0008,2.0),(38.2,(.0,1.35,.25),(.02,0,.95),.95,.002,1.5),(39.4,(hx+.03,.42,hz-.33),(hx,0,hz+.01),.80,.0055,.52)),
 B16=K((41.8,(-.02,.105,-.24),(.0,.0,.30),.84,.0045,.42),(43.0,(-.02,.13,-.16),(.0,.0,.38),.84,.0045,.42),(44.0,(-.03,.62,-.05),(-.0,.0,.62),.90,.0030,.90),(45.0,(0,2.02,.22),(0,0,.90),1.02,.0008,2.05),(45.9,(0,1.90,.24),(0,0,.90),1.02,.0010,1.95)),
 B17=K((45.8,(qx-.10,.115,qz-.27),(qx,.004,qz+.03),.62,.0060,.31),(47.0,(qx-.03,.090,qz-.235),(qx,.002,qz+.01),.62,.0060,.262),(48.3,(qx+.03,.075,qz-.21),(qx+.004,.0,qz+.0),.62,.0065,.235)))
SPAN=dict(B13=(31.25,36.45),B14=(36.45,39.3),B16=(41.9,45.85),B17=(45.85,48.25))
def phones(s,t):
    a=np.ones(100,int); b=a.copy(); m=np.zeros(100); br=np.ones(100); ln=-np.ones(100); fin=lambda S:np.where(S,3,4)
    if s=='B13':
        tw=31.30+.19*row+J*.22; br=.0+sm(0,.28,t-tw); tc=34.75+J*.55; b[:]=2; m=sm(0,.22,t-tc)
    elif s=='B14': a[:]=2; b=fin(S35); m=sm(0,.20,t-(36.50+J*.72)); br=1-.0*m
    elif s=='B16':
        a=fin(S35); b=fin(S80); d=np.hypot(X-X[14],Z-Z[4]); br=1-.55*sm(41.93,42.4,t)+.55*sm(0,.25,t-(43.05+d/d.max()*1.35)); m=sm(0,.24,t-(43.05+d/d.max()*1.35)); ln=np.full(100,1-.72*np.clip((t-41.95)/5.8,0,1)) if t>41.95 else np.full(100,1.)
    else: a=fin(S80); b=a.copy(); br=.75+.35*sm(45.9,47.6,t)*np.ones(100); u=np.clip((t-45.85)/(47.66-45.85),0,1); ln=np.full(100,.52-.47*(u*(2-u)*.4+u*.6))
    return ' '.join(f'{a[i]} {b[i]} {m[i]:.3f} {br[i]:.3f} {ln[i]:.4f}' for i in range(100))
def line(s,t):
    k=C[s](t); d=C[s](t+1/60)[:3]-k[:3]; return ' '.join(f'{x:.6f}' for x in(t,*k[:3],*k[3:6],k[6],k[7],k[8],*d))+' '+phones(s,t)+'\n'
if __name__=='__main__':
    atlas(); w,h,spp=(540,960,12) if half else (1080,1920,14)
    for s in (SPAN if which=='all' else which.split(',')):
        a,b=SPAN[s]; TT=[t for t in st if a<=t<b] if st else np.arange(int(round(a*30)),int(np.ceil(b*30))+1)/30
        if len(TT)==0: continue
        p=subprocess.Popen([f'{W0}/table',str(w),str(h),str(8 if s in('B14','B16') else spp),f'{W0}/atlas.ppm'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        out=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-']+([f'{W0}/tb_{s}_%02d.jpg'] if st else ['-c:v','libx264','-preset','veryfast','-crf','11','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/{s}.mp4'])
        q=subprocess.Popen(out,stdin=p.stdout); p.stdin.write(''.join(line(s,t) for t in TT).encode()); p.stdin.close(); q.wait(); p.wait(); print(s,len(TT),p.returncode)
