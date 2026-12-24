"""opening cut: voice timeline, picture and titles. usage: film.py voice | film.py film a b out.mp4 | film.py stills t1,t2"""
import sys; sys.path.insert(0,'/tmp/b')
from post import *
import json, os, subprocess, soundfile as sf, OpenEXR
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R='/home/claude/storiesxray-publish'; W,H,FPS=1920,1080,24; SPD=1.07
AT=[.30,1.55,5.50,6.75,13.55,23.05,29.95,33.0,36.25,40.95,44.45,46.15,52.75]; TOTAL=56.6
tm=json.load(open(f'{R}/out/lf003-c01/timing.json'))['sentences']
def w(s,k): q=tm[s-1]; ws=q['words']; return AT[s-1]+(ws[k if k>=0 else len(ws)+k]['s']-q['start'])/SPD
def e(s): q=tm[s-1]; return AT[s-1]+(q['end']-q['start'])/SPD
def voice():
    a,sr=sf.read(f'{R}/out/lf003-c01/voice.wav'); a=a.mean(1) if a.ndim>1 else a; out=np.zeros(int(sr*TOTAL))
    for q,t in zip(tm,AT):
        s=a[max(0,int((q['start']-.02)*sr)):int((q['end']+.22)*sr)].copy(); n=int(.02*sr); s[:n//2]*=np.linspace(0,1,n//2); s[-n*4:]*=np.linspace(1,0,n*4); sf.write('/tmp/b/_s.wav',s,sr); subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/b/_s.wav','-af',f'atempo={SPD}','/tmp/b/_t.wav'],check=True); s,_=sf.read('/tmp/b/_t.wav'); i=int((t-.02)*sr); out[i:i+len(s)]+=s[:len(out)-i]
    sf.write('/tmp/b/voice.wav',out,sr); print([(i+1,round(t,2),round(e(i+1),2)) for i,t in enumerate(AT)])
# ---------- picture sources
def exr(p): c=OpenEXR.File(p).channels(); return np.clip(np.nan_to_num((c['RGBA'] if 'RGBA' in c else c['RGB']).pixels[...,:3].astype(np.float32)),0,60)
_c={}
def fr(name,i):
    k=(name,i)
    if k not in _c:
        if len(_c)>6: _c.pop(next(iter(_c)))
        _c[k]=exr(f'/tmp/b/f/{name}/{i:04d}.exr')
    return _c[k]
def enc(x): return (np.clip(x/(1+x),0,1)**(1/2.2)*255).astype(np.uint8)
_fl={}
def seq(name,t):
    """12 fps render -> 24 fps with optical flow in-betweens"""
    n=len([q for q in os.listdir(f'/tmp/b/f/{name}') if len(q)==8]); x=min(max(t*12,0),n-1.001); i=int(x); f=x-i; G=lambda q:fr(name,q)
    if os.path.exists(f'/tmp/b/f/{name}_h/0000.exr'): j=int(x*2); f=x*2-j; G=lambda q:fr(name,q//2) if q%2==0 else fr(name+'_h',q//2); i=j     # in-between frames rendered for fast motion
    a=G(i)
    if f<.12: out=a
    else:
        b=G(i+1); k=(name,i)
        if k not in _fl:
            _fl.clear(); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); ga,gb=[cv2.cvtColor(enc(q),cv2.COLOR_RGB2GRAY) for q in(a,b)]; _fl[k]=(d.calc(ga,gb,None),d.calc(gb,ga,None))
        F,B=_fl[k]; h,w_=a.shape[:2]; yy,xx=np.mgrid[0:h,0:w_].astype(np.float32); A2=cv2.remap(a,xx-f*F[...,0],yy-f*F[...,1],1,borderMode=1); B2=cv2.remap(b,xx-(1-f)*B[...,0],yy-(1-f)*B[...,1],1,borderMode=1); out=A2*(1-f)+B2*f
    return cv2.resize(out,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
_p={}
def plate(n,lens):
    if n not in _p: _p[n]=Plate('/tmp/b/'+n,lens,W,H)
    return _p[n]
def crop(img,cx,cy,z,ox=0,oy=0):
    h,w_=img.shape[:2]; s=W*z/w_; M=np.float32([[s,0,W/2-cx*w_*s+ox],[0,s,H/2-cy*h*s+oy]]); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC if s>=1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT).clip(0)
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(min(1,max(0,(x-a)/(b-a))))
# ---------- eye
EY={0:'E00',.3:'E30',.6:'E60',.85:'E85',1.:'E100'}
def eyeimg(cl):
    k=min(EY,key=lambda q:abs(q-cl)); 
    if ('eye',k) not in _p: a=exr(f'/tmp/b/{EY[k]}.exr'); _p['eye',k]=cv2.resize(a,(1920,1080),interpolation=cv2.INTER_CUBIC).clip(0)
    return _p['eye',k]
IC=(.463,.541); IR=.150
def eye(t,cl=0.,z=1.,refl=None,ra=.8,dil=1.):
    a=eyeimg(cl).copy()
    if refl is not None and cl<.45:
        cx,cy=IC[0]*1920,IC[1]*1080; r=IR*1920*.80; x0,x1,y0,y1=int(cx-r),int(cx+r),int(cy-r),int(cy+r); yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32); u=(xx-cx)/r; v=(yy-cy)/r; q=np.sqrt(u*u+v*v)+1e-6; k=np.minimum(q,1); g=np.sin(k*1.25)/np.sin(1.25)/q*.5*(.55+.45*k*k); rh,rw=refl.shape[:2]
        s=cv2.remap(refl,(rw/2+u*g*rh*1.45).astype(np.float32),(rh/2+v*g*rh*1.0).astype(np.float32),1,borderMode=1); m=np.clip((1-q)/.22,0,1)**1.2*ra; m=m*(.35+.65*np.clip((.62-q)/.2,0,1)); 
        m=m*np.clip((yy-(cy-(178 if cl<.15 else 38)+((xx-cx)/r)**2*(26 if cl<.15 else 8)))/34,0,1)
        a[y0:y1,x0:x1]+=s*m[...,None]
    dx=.0012*math.sin(t*2.1); dy=.0010*math.sin(t*2.9+1); mx=min(1,(z-1)/2.2); return crop(a,.5+(IC[0]-.5)*mx+dx,.5+(IC[1]-.5)*mx+dy,z)
# ---------- particles
class Dust:
    def __init__(s,n,box,seed): r=np.random.RandomState(seed); s.p=r.rand(n,3)*np.array(box)-np.array([box[0]/2,box[1]/2,0]); s.b=np.array(box); s.v=r.randn(n,3); s.r=r.rand(n)
    def draw(s,c,t,vel,lens,col,size,wob=.2,flick=0,cam=(0,0,0)):
        p=(s.p+np.array(vel)*t+s.v*wob*np.sin(t*1.3+s.r*9)[:,None]*.5-np.array(cam)+np.array([s.b[0]/2,s.b[1]/2,0]))%s.b-np.array([s.b[0]/2,s.b[1]/2,0]); z=p[:,2]+.6; f=lens/36*W; x=W/2+p[:,0]/z*f; y=H/2-p[:,1]/z*f; rad=np.clip(size*f/z*(1+.0*s.r),.9,26); k=np.minimum(1,(1.6/rad))**1.1*(np.clip(z/1.2,0,1)); 
        if flick: k=k*(.55+.45*np.sin(t*flick*(1+s.r)+s.r*40))
        o=(x>0)&(x<W)&(y>0)&(y<H); return sprites(c,np.stack([x,y],1)[o],rad[o],(np.float32(col)[None]*k[o,None]).astype(np.float32))
EM=Dust(420,(16,9,14),1); DU=Dust(260,(9,6,9),2); ST=Dust(900,(26,15,30),5)
def static(shape,t,mask,cell):
    h,w_=shape; r=np.random.RandomState(int(t*24)*7+3); n=cv2.resize(r.rand(int(h/cell)+2,int(w_/cell/1.35)+2).astype(np.float32),(w_,h),interpolation=cv2.INTER_NEAREST); n=cv2.GaussianBlur(n,(0,0),cell*.22); bar=.75+.35*np.sin(np.linspace(0,1,h,dtype=np.float32)*9-t*5)[:,None]; return 1+mask*((.10+1.75*n**1.5)*bar-1)
_m={}
def tv(shot,lens,t,T=(0,0,0),zoom=1.,pan=(0,0)):
    P=plate(shot,lens); 
    if shot not in _m: pts=np.array(json.load(open(f'/tmp/b/{shot}.json')))*[P.w,P.h]; m=np.zeros((P.h,P.w),np.uint8); cv2.fillPoly(m,[np.round(pts*16).astype(np.int32)],255,cv2.LINE_AA,4); _m[shot]=(cv2.GaussianBlur(m,(0,0),1.).astype(np.float32)/255,P.c.copy())
    m,base=_m[shot]; P.c=(base*static((P.h,P.w),t,m,2.3 if shot=='bed' else 4.6)[...,None]*(1+.05*math.sin(t*40)+.03*math.sin(t*61))).astype(np.float32); return P.view(T,zoom,pan)[0]
# ---------- grades
G=dict(eye=dict(exp=1.25,con=1.16,sat=1.06,vig=.55,shadow=(.92,.98,1.08),high=(1.04,1,.95)),viking=dict(exp=1.0,con=1.24,sat=1.05,vig=.5,shadow=(.90,1,1.08),high=(1.06,1,.92)),giza=dict(exp=.80,con=1.28,sat=1.12,vig=.45,shadow=(.95,.98,1.05),high=(1.06,1,.92)),london=dict(exp=2.2,con=1.16,sat=1.05,vig=.5,shadow=(.88,.98,1.12),high=(1.05,1,.93)),dino=dict(exp=.86,con=1.26,sat=1.05,vig=.52,shadow=(.92,1,1.05),high=(1.05,1,.93)),molten=dict(exp=1.25,con=1.15,sat=1.05,vig=.42),bed=dict(exp=1.9,con=1.12,sat=1.08,vig=.5,shadow=(.9,.98,1.10),high=(1.03,1,.96)),comb=dict(exp=1.2,con=1.16,sat=1.05,vig=.5))
def world(n,t,d=4.):
    """raw linear picture of a place, t seconds into its shot"""
    if n in('viking','giza','london','dino'):
        c=seq(n,t)
        if n=='viking': c=c*(1+.0*c); c=fog(c,np.full((H,W),60,np.float32),160,(.62,.42,.26),t,.2,.9)
        if n=='giza': DU.draw(c,t,(-1.1,.12,-.2),25,(.55,.42,.26),.006)
        if n=='london': c=fog(c,np.full((H,W),50,np.float32),150,(.05,.055,.07),t*2,.6,.95,(.72,.22)); DU.draw(c,t,(.25,-.5,-.1),25,(.05,.055,.07),.004)
        if n=='dino': DU.draw(c,t,(.12,.05,0),30,(.75,.5,.25),.0045,.35)
        return c
    if n=='molten':
        c,z=plate('molten',27).view((-.35+.18*t,.10*t,1.5*t)); c=c*(1+.10*math.sin(t*3.1)*(c[...,:1]>1.0)); hz=noise(W,H,2.2,t*.03,-t*.10)-.5; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); am=np.clip((yy/H-.45)*6,0,1)*3.2; c=cv2.remap(c,xx+hz*am,yy+hz*am*.6,1,borderMode=1); return EM.draw(c,t,(.5,1.25,-.5),27,(3.2,.85,.14),.0075,.8,6)
    if n=='comb': c,z=plate('comb',70).view((.012*math.sin(t*.9)-.008+.010*t,0,.030*t),1.02); return DU.draw(c,t,(.05,.02,0),50,(.30,.22,.14),.0016)
    if n=='bed': return tv('bed',23,t,(0,0,0),1.03+.050*t,(.004*t,-.003*t))
    if n=='tv': return tv('tv',35,t,(0,0,.03*t),1.03+.035*t)
# ---------- first-person lids
def lids(x,k,seed=0):
    if k<=0: return x
    k2=k*k*(3-2*k); yy,xx=np.mgrid[0:H:2,0:W:2].astype(np.float32); u=xx/W*2-1; up=-190+(H*.60+190)*k2; dn=H+190-(H*.44+190)*k2; ue=up+(1-u*u)*120*(1-.72*k2)-60; de=dn-(1-u*u)*90*(1-.72*k2)+45; n=noise(W//2,H//2,6.,seed*.37,.2,.6); lash=26*np.maximum(0,np.sin(u*95+3*np.sin(u*13+seed)))**3*(.5+n); s=34*(1-.55*k2)
    a=1/(1+np.exp(np.clip((yy-ue-lash)/s*3,-30,30)))+1/(1+np.exp(np.clip(-(yy-de+lash*.5)/s*3,-30,30))); a=cv2.resize(np.clip(a,0,1),(W,H))[...,None]; if_=np.float32((.020,.006,.004)); return x*(1-a)+if_*a
# ---------- type
FB=ImageFont.truetype(f'{R}/assets/fonts/SpaceGrotesk-700.ttf',10).path; FM=f'{R}/assets/fonts/SpaceGrotesk-500.ttf'; MINT=(134,232,219)
_t={}
def glyph(txt,size,col,font=FB,track=0):
    k=(txt,size,col,font,track)
    if k not in _t:
        f=ImageFont.truetype(font,size); ws=[f.getlength(c)+track for c in txt]; w_=int(sum(ws)+60); im=Image.new('RGBA',(w_,int(size*1.6)),(0,0,0,0)); sh=Image.new('L',im.size,0); x=30; d=ImageDraw.Draw(im); ds=ImageDraw.Draw(sh)
        for c,q in zip(txt,ws): ds.text((x,size*.18+3),c,font=f,fill=255,stroke_width=max(2,size//22),stroke_fill=255); d.text((x,size*.18),c,font=f,fill=(*col,255),stroke_width=max(1,size//60),stroke_fill=(10,16,20,150)); d.text((x,size*.18),c,font=f,fill=(*col,255)); x+=q
        s=np.array(sh.filter(ImageFilter.GaussianBlur(max(2,size*.07)))).astype(np.float32)/255; a=np.array(im).astype(np.float32); _t[k]=(a[...,:3],a[...,3]/255,np.clip(s*1.0,0,.82))
    return _t[k]
def paste(x,g,cx,cy,al=1.,sc=1.,clip=1.):
    rgb,a,s=g; h,w_=a.shape
    if sc!=1.: rgb,a,s=[cv2.resize(q,(max(2,int(w_*sc)),max(2,int(h*sc))),interpolation=cv2.INTER_AREA if sc<1 else 1) for q in(rgb,a,s)]; h,w_=a.shape
    if clip<1: m=np.clip((clip*(w_+80)-np.arange(w_))/80,0,1)[None]; a=a*m; s=s*m
    x0=int(cx-w_/2); y0=int(cy-h/2); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x0+w_),min(H,y0+h)
    if X1<=X0 or Y1<=Y0: return
    sl=(slice(Y0-y0,Y1-y0),slice(X0-x0,X1-x0)); r=x[Y0:Y1,X0:X1]; r*=1-(s[sl]*al)[...,None]; r[:]=r*(1-(a[sl]*al)[...,None])+rgb[sl]/255*(a[sl]*al)[...,None]
def card(x,t,a,b,place,when,cy=.80):
    """where are we, what year is it"""
    if t<a or t>b: return
    o=1-sm(b-.3,b,t); k=1-(1-min(1,(t-a)/.55))**3; k2=1-(1-min(1,max(0,t-a-.18)/.5))**3
    paste(x,glyph(place,50,(255,255,255),FB,9),W/2,H*cy-68+(1-k)*16,o*k); paste(x,glyph(when,104,MINT),W/2,H*cy+18,o*k2,1.0+.05*(1-k2))
def big(x,t,a,b,parts,cy=.5,size=150):
    if t<a or t>b: return
    o=1-sm(b-.18,b,t); gs=[glyph(p,size,MINT if m else (255,255,255)) for p,m in parts]; sp_=60-size*.30; tot=sum(g[1].shape[1]-sp_ for g in gs)+sp_; cx=W/2-tot/2
    for i,g in enumerate(gs): k=1-(1-min(1,max(0,t-a-i*.10)/.38))**3; wd=g[1].shape[1]; paste(x,g,cx+wd/2,H*cy+(1-k)*30,o*k,.9+.1*k); cx+=wd-sp_
# ---------- the cut: (start, name, offset into the shot)
Yr=w(6,8); NO=w(6,12)
CUT=[(0,'eyeA',0),(1.42,'viking',.2),(2.18,'giza',.4),(2.90,'london',.4),(3.55,'dino',.6),(4.20,'molten',1.),(5.22,'bed',0),(w(4,6)-.1,'tv',0),(13.42,'eyeB',0),(w(5,14)-.12,'london',0),(w(5,18)-.12,'giza',0),(w(5,21)-.12,'dino',.2),(22.9,'viking',0),(Yr-.12,'london',1.0),(NO-.1,'eyeC',0),(29.85,'viking',2.6),(w(7,2)-.12,'comb',0),(32.88,'giza',.75),(36.1,'dino',.55),(40.75,'molten',0),(44.3,'eyeD',0),(46.05,'burst',0),(w(12,9)-.15,'tv',.8),(52.6,'eyeE',0)]
BL=[1.42,2.18,2.90,3.55,4.20,5.22]   # first-person blinks
def frame(t):
    i=max(k for k,c in enumerate(CUT) if t>=c[0]-1e-6); a,n,o=CUT[i]; b=CUT[i+1][0] if i+1<len(CUT) else TOTAL; lt=t-a; g=n
    if n.startswith('eye'):
        g='eye'
        if n=='eyeA':
            cl=0 if t<1.12 else [.3,.6,.85,1,1,1,1,1][min(7,int((t-1.12)*24))]; c=eye(t,cl,1.0+.16*sm(0,1.4,t)+.10*t,world('viking',.4+t),1.0)
        elif n=='eyeB':
            bk=w(5,5); q=int((t-bk)*24); cl=[.3,.6,1,1,.85,.6,.3][q] if 0<=q<7 else 0; r='viking' if t<bk+.1 else 'giza' if t<w(5,9) else 'viking'; c=eye(t,cl,1.25+.10*lt+(.55 if t>w(5,9)-.05 else 0),world(r,.5+lt*.4),.9)
        elif n=='eyeC': c=eye(t,0,1.9+.35*lt,world('dino',1+lt),.95)
        elif n=='eyeD': c=eye(t,0,1.35+.22*lt,tv('bed',23,t),1.)
        else:
            bk=w(13,1)+.10; q=int((t-bk)*24); cl=0 if q<0 else [.3,.6,.85,1][min(3,q)]; c=eye(t,cl,1.02+.05*lt,tv('bed',23,t),1.); c=c*(1-sm(bk+.35,bk+.8,t))
    elif n=='burst':
        g='molten'; k=lt; c=np.zeros((H,W,3),np.float32); d0=eye(t,0,3.0*math.exp(1.1*k),None) if k<1.1 else None; ST.draw(c,k,(0,0,-9*min(1,k*.7)-2),24,(1.6,1.05,.7),.018); q=sm(.9,3.4,k); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt((xx-W/2)**2+(yy-H/2)**2)/W; n1=noise(W,H,1.5,.2+k*.012,.1-k*.01); n2=noise(W,H,3.2,.5-k*.02,.3); gl=np.exp(-r/(.05+.50*q))*(.5+1.1*n1)*q*1.15+np.exp(-(r/(.012+.02*q))**2)*2.2*q; c+=gl[...,None]*np.float32((1.5,.72,.30))*(0.6+.8*n2[...,None])
        if d0 is not None: m=sm(.45,1.05,k); c=c*m+d0*(1-m)
    else: c=world(n,o+lt)
    gr=dict(G[g if g in G else 'bed']); tint={'molten':(1,.6,.35),'london':(1,.78,.5),'bed':(.8,.92,1)}.get(g,(1,.9,.75)); x=finish(bloom(c,1. if g!='bed' else .7,.12 if g!='molten' else .16,1.,tint),seed=int(t*24),**gr).astype(np.float32)/255
    for b_ in BL[1:]:
        d=(t-b_)*24; k={-3:.45,-2:.85,-1:1.,0:1.,1:.80,2:.42,3:.12}.get(int(math.floor(d+1e-6)),0) ; x=lids(x,k,b_)
    if 0<=(t-1.42)*24<4: x=lids(x,[1.,.8,.42,.12][int((t-1.42)*24+1e-6)],1)
    # titles
    card(x,t,w(4,0)+.1,w(4,6)-.15,'YOUR BEDROOM','TONIGHT, 11:58 PM',.17)
    big(x,t,w(5,9)-.05,w(5,14)-.14,[('100',1),('years',0)],.80); big(x,t,w(5,14),w(5,18)-.14,[('677',1),('years',0)],.80); big(x,t,w(5,18)-.05,w(5,21)-.14,[('Thousands',1)],.115,130); big(x,t,w(5,21),22.88,[('Millions',1)],.16)
    card(x,t,w(6,3),Yr-.15,'COAST OF ENGLAND','AD 876',.80); card(x,t,Yr-.05,NO-.12,'LONDON, ENGLAND','AD 1349',.17)
    card(x,t,33.3,36.05,'GIZA, EGYPT','2560 BC',.125); card(x,t,36.6,40.7,'NORTH DAKOTA','66 MILLION YEARS AGO',.15); card(x,t,41.1,44.25,'NEWBORN EARTH','4.5 BILLION YEARS AGO',.50)
    big(x,t,w(12,7)-.05,w(12,9)-.18,[('13.8',1),('billion',0),('years',0),('ago',0)],.82,120)
    if t>54.55: big(x,t,54.75,TOTAL+1,[('100',1),('years',0),('ago',0)],.5,130)
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='voice': voice()
    elif sys.argv[1]=='stills':
        ts=[float(q) for q in sys.argv[2].split(',')]; o=[cv2.resize(frame(t),(640,360),interpolation=3) for t in ts]
        while len(o)%4: o.append(o[-1]*0)
        cv2.imwrite('/tmp/b/p.jpg',np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)])[...,::-1],[1,88])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait(); print('OK',a,b)
