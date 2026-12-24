"""Channel sting v3: python sting3.py <work> --alpha -> engine/sting3/sting_C.webm (transparent, goes OVER the footage: the one hf_build uses); without --alpha the old studio version -> engine/sting3/sting_C.mp4 (60 fps, 4.0 s; the name is complete and readable from 1.1 to 3.8)"""
import sys,os,struct,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as D
H0=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(os.path.dirname(H0)); W0=sys.argv[1]; os.makedirs(W0,exist_ok=True); half='--half' in sys.argv; alpha='--alpha' in sys.argv; st=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None
FT=f'{R}/assets/fonts/SpaceGrotesk-700.ttf'; PX=.0125; CAP=3.96                      # cap height of X-RAY (same as the X)
def field(text,cap,dep,track=0,fat=0.):
    s=4; f=ImageFont.truetype(FT,1000); b=f.getbbox('H'); size=cap/((b[3]-b[1])/1000)/PX*s; f=ImageFont.truetype(FT,int(size)); adv=[f.getlength(c) for c in text]; wd=sum(adv)+track/PX*s*(len(text)-1); hb=f.getbbox('H'); m=int(.35/PX)*s
    W,H=int(wd)+2*m,int(hb[3]-hb[1])+2*m; W-=W%s; H-=H%s; im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); x=m
    for c,a in zip(text,adv): d.text((x,m-hb[1]),c,font=f,fill=255); x+=a+track/PX*s
    a=np.array(im)>127; e=(D(~a)-D(a))/s*PX-fat; e=e.reshape(H//s,s,W//s,s).mean((1,3)).astype(np.float32); ys,xs=np.where(e<0); x0=xs.min();x1=xs.max(); cx=(x0+x1)/2; cy=(H//s)/2; h,w=e.shape
    return dict(d=e,w=w,h=h,x0=-cx*PX,y0=cy*PX,hw=(x1-x0)/2*PX+.03,hh=h/2*PX-.02,dep=dep,wid=(x1-x0)*PX)
XW=3.96+.12
def build():
    F=[field('-',CAP,.34,fat=.05),field('R',CAP,.34,fat=.05),field('A',CAP,.34,fat=.05),field('Y',CAP,.34,fat=.05),field('STORIES',1.78,.16,track=.80)]
    with open(f'{W0}/fields.bin','wb') as o:
        for f in F: o.write(struct.pack('2i6f',f['w'],f['h'],f['x0'],f['y0'],PX,f['hw'],f['hh'],f['dep'])); o.write(f['d'].tobytes())
    return F
F=build(); gaps=[.26,.30,.10,-.18]; w=[XW]+[f['wid'] for f in F[:4]]; tot=sum(w)+sum(gaps); x=-tot/2; PXs=[]
for i,a in enumerate(w): PXs.append(x+a/2); x+=a+(gaps[i] if i<4 else 0)
SX=1.; YB=-.30; print('width',tot)
eo=lambda u:1-(1-np.clip(u,0,1))**3
io=lambda u:(lambda q:q*q*q*(q*(q*6-15)+10))(np.clip(u,0,1))
def back(u,s=1.1): u=np.clip(u,0,1)-1; return 1+(s+1)*u**3+s*u**2
DUR=4.0
def items(t):
    o=[]; k=back(t/.42)                                                             # the two bars fly in and lock at 0.42
    a=1-k; o.append((PXs[0]-7.*a,YB+7.*a,-3*a,1.2*a,-np.pi/4,1,1)); o.append((PXs[0]+7.*a,YB+7*a,-4*a,-1.2*a,np.pi/4,1,1))
    for i in range(1,5):
        u=(t-.50-.085*(i-1))/.46; q=back(u,.9); o.append((PXs[i]-1.6*(1-q),YB,2.4*(1-q),-1.15*(1-q),0,.55+.45*q,1 if u>0 else 0))
    u=(t-.80)/.40; q=eo(u); o.append((0,YB+3.72+.55*(1-q),0,0,0,1.0,float(np.clip(u*2.2,0,1)))); return o
def frame(t):
    p=io((t-.12)/.95); dist=(19.+35.*p)-1.3*io((t-1.1)/3.0); cx=(PXs[0]*.92)*(1-p); yaw=.30*(1-io((t-.1)/1.35))-.035*np.sin((t-1.3)*.9)*io((t-1.2)/.6); ax=cx; cam=(ax-np.sin(yaw)*dist,YB+2.2-.6*(1-p),-np.cos(yaw)*dist); aim=(ax,YB+.95*p+.10,0)
    s0=(t-1.15)/1.35; scan=-tot/2-1.2+(tot+6.4)*io(s0)*1. if 0<s0<1 else -99; xr=io((t-.62)/.40); dot=float(np.clip((t-1.0)/.12,0,1))*(1+.22*np.exp(-((t-1.12)/.10)**2)); li=1-io((t-3.78)/.2)
    return (t,*cam,*aim,.62,scan,xr,min(dot,1.2),1 if alpha else li,li,0)
line=lambda t: ' '.join(f'{x:.5f}' for x in frame(t))+' '+' '.join(' '.join(f'{x:.5f}' for x in it) for tt in(t,t+.5/60) for it in items(tt))+'\n'
if __name__=='__main__':
    W,H,S=(540,960,6) if half else (1080,1920,8); T=st or list(np.arange(0,int(DUR*60))/60)
    p=subprocess.Popen([f'{W0}/sting3',str(W),str(H),str(S),f'{W0}/fields.bin']+(['alpha'] if alpha else []),stdin=subprocess.PIPE,stdout=subprocess.PIPE); out=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba' if alpha else 'rgb24','-s',f'{W}x{H}','-r','60','-i','-']
    out+=[f'{W0}/s_%02d.png'] if st else ['-vf','scale=out_color_matrix=bt709','-c:v','libvpx-vp9','-pix_fmt','yuva420p','-crf','14','-b:v','0','-g','30','-auto-alt-ref','0','-deadline','good','-cpu-used','3','-row-mt','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{H0}/sting_C.webm'] if alpha else ['-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','slow','-crf','12','-pix_fmt','yuv420p','-g','30','-bf','0','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',f'{H0}/sting_C.mp4']
    q=subprocess.Popen(out,stdin=p.stdout); p.stdin.write(''.join(line(t) for t in T).encode()); p.stdin.close(); q.wait(); print(len(T),p.wait())
