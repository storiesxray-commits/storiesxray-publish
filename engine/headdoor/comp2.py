import numpy as np,cv2,sys,os
from PIL import Image,ImageDraw,ImageFont
D="/home/claude/w/fonts/"; W,H=1080,1920; F5=ImageFont.truetype(D+"500.ttf",90); F7=ImageFont.truetype(D+"700.ttf",90); LS=-1.2; WH=(255,255,255); CE=(134,232,219); P=44; TOP=1362
def width(t,F): return sum(F.getlength(c)+LS for c in t)
def spr(t,col,F):
    w=int(width(t,F))+2*P+4; S=2
    def mk(sw):
        im=Image.new("L",(w*S,(110+2*P)*S),0); d=ImageDraw.Draw(im); G=ImageFont.truetype(F.path,90*S); x=P
        for ch in t: d.text((x*S,P*S),ch,font=G,fill=255,stroke_width=sw); x+=F.getlength(ch)+LS
        return cv2.resize(np.asarray(im),(w,110+2*P),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    a=mk(0); o=mk(3)*.55; sh=cv2.GaussianBlur(a,(0,0),2.5); sh=np.roll(sh,3,0)*.45; dark=1-(1-o)*(1-sh); A=a+dark*(1-a); return dict(rgb=np.float32(col)*a[...,None]+np.float32((8,12,20))*(A-a)[...,None],a=A,w=width(t,F))
L=[dict(ws=[("You",-.2,WH,F5),("left",.21,WH,F5),("home.",.418,WH,F5)],z=1.10),dict(ws=[("Did",1.188,WH,F5),("you",1.478,WH,F5),("lock",1.586,WH,F5),("the",1.858,WH,F5),("door?",1.978,CE,F7)],z=9.)]
for l in L: l["s"]=[spr(w[0],w[2],w[3]) for w in l["ws"]]
E=[dict(ws=[("Now",-9,WH,F5),("walk",-9,WH,F5),("away.",-9,CE,F7)],z=.95)]
M=[dict(ws=[("And",-9,WH,F5),("every",14.469,WH,F5),("picture",14.796,CE,F7)],z=15.243),dict(ws=[("is",15.323,WH,F5),("almost",15.593,WH,F5),("the",15.976,WH,F5),("same.",16.16,CE,F7)],z=99)]
for l in E+M: l["s"]=[spr(w[0],w[2],w[3]) for w in l["ws"]]
SP=F5.getlength(" ")+LS; cl=lambda x:min(1,max(0,x)); eo=lambda x:1-(1-cl(x))**3
def cap(im,t,L=L):
    for l in L:
        if not(l["ws"][0][1]-.05<=t<l["z"]): continue
        out=cl((l["z"]-t)/.10); vis=[eo((t-w[1]+.04)/.24) for w in l["ws"]]; tot=sum((s["w"]+SP)*k for s,k in zip(l["s"],vis))-SP; x=(W-tot)/2
        for w,s,k in zip(l["ws"],l["s"],vis):
            op=cl((t-w[1]+.04)/.16)*out
            if op>0:
                h,ww=s["a"].shape; M=np.float32([[1,0,x-P+(1-k)*26],[0,1,0]]); y=TOP-P; R=cv2.warpAffine(s["rgb"],M,(W,h)); Q=cv2.warpAffine(s["a"],M,(W,h))*op; im[y:y+h]=im[y:y+h]*(1-Q[...,None])+R*op
            x+=(s["w"]+SP)*k
    return im
def clean(a):      # speckle of the light only: strong cleaning where single pixels disagree with their neighbours, untouched wood everywhere else
    r=cv2.absdiff(a,cv2.medianBlur(a,3)).max(2).astype(np.float32); m=np.clip((cv2.GaussianBlur(np.minimum(r,30),(0,0),5)-2.2)/2.2,0,1); m=cv2.GaussianBlur(m,(0,0),3)[...,None]
    return (a*(1-m)+cv2.fastNlMeansDenoisingColored(a,None,9,9,7,15)*m+.5).astype(np.uint8), m
def ring(im,t):      # the latch: the same mint ring that answers "Locked."
    v=(t-1.72)/.72
    if not 0<v<1: return im
    m=np.zeros((H//2,W//2),np.float32); r=(34+330*(1-(1-v)**2.2)); a=min(v*9,1)*(1-v)**1.3; cv2.circle(m,(int(728*8),int(958*8)),int(r*8),1.,3,cv2.LINE_AA,4); g=cv2.GaussianBlur(m,(0,0),9)*3+m; g=cv2.resize(g,(W,H))[...,None]*a
    return im*(1-.55*np.clip(g,0,1))+np.float32(CE)*np.clip(g,0,1.1)
def lut():      # what the finished film did to the colours of the bare render
    o=cv2.imread("tt/o181.png")[...,::-1]; a=cv2.imread("plt/00181.jpg")[...,::-1]; o=cv2.GaussianBlur(o,(0,0),2); a=cv2.GaussianBlur(a,(0,0),2); m=np.ones((H,W),bool); m[1120:]=0; T=[]
    for k in range(3):
        x=a[...,k][m].astype(int); y=o[...,k][m].astype(float); n=np.bincount(x,minlength=256); s=np.bincount(x,y,minlength=256); v=np.arange(256.)
        g=n>60; q=np.polynomial.Polynomial.fit(v[g],(s[g]/n[g]-v[g]),3,w=np.sqrt(n[g])); d=np.interp(v,v[g],q(v[g])); T.append(np.clip(v+d,0,255))
    T=np.stack(T,1); b=np.stack([T[...,k][a[...,k]] for k in range(3)],2); r=o[:,40:470].astype(float).mean((1,2))/b[:,40:470].mean((1,2)); y=np.arange(H); g=(y>1080)&((y<1345)|(y>1495)); q=np.polynomial.Polynomial.fit(y[g],r[g],4)(y); q[y<1080]=1; k=np.clip((y-1080)/60,0,1); return T,np.float32(1+(q-1)*k)
if __name__=="__main__":
    T,G=lut(); print(G[1080::120]); print(np.round((T-np.arange(256)[:,None])[::32],1).tolist()); os.makedirs("png",exist_ok=True); rng=np.random.default_rng(3); SRC=sys.argv[1]
    sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1,max(0,(x-a)/(b-a))))
    for d in("png","pne","pnm"): os.makedirs(d,exist_ok=True)
    for f in map(int,sys.argv[2:]) if len(sys.argv)>2 else [*range(180),*range(1000,1144),*range(2000,2179)]:
        im=cv2.imread(f"{SRC}/{f:04d}.png"); im=clean(im)[0]; w=sm(172,178,f) if f<1000 else 1-sm(1000,1008,f) if f<2000 else max(1-sm(2000,2008,f),sm(2171,2178,f))
        if w>0:
            q=cv2.imread(f"plx/{f if f<1000 else f-2000+858 if f>=2000 else f-1000+2923:05d}.jpg"); im=cv2.addWeighted(im,1-w,q,w,0)
        im=im[...,::-1]; im=np.stack([T[...,k][im[...,k]] for k in range(3)],2).astype(np.float32)*G[:,None,None]; g=np.zeros((H,W),np.float32); cv2.randn(g,0,2.3); im+=g[...,None]*(1-.5*im.mean(2,keepdims=True)/255)
        im=cap(im,f/60) if f<1000 else cap(ring(im,(f-1000)/60),(f-1000)/60,E) if f<2000 else cap(im,(858+f-2000)/60,M)
        cv2.imwrite(f"png/{f:04d}.png" if f<1000 else f"pne/{f-1000:04d}.png" if f<2000 else f"pnm/{f-2000:04d}.png",np.clip(im+.5,0,255).astype(np.uint8)[...,::-1],[16,1])
