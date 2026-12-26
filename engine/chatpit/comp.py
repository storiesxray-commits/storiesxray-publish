# captions in the film's own style (white + mint, words on the voice), then frames to a file
import numpy as np, cv2, sys, os
sys.path.insert(0,"op"); from post import grade
from PIL import Image, ImageDraw, ImageFont
W,H,SZ=1080,1920,86; F5=ImageFont.truetype("fonts/700.ttf",SZ)
def spr(txt,col,line=False):
    P=40; b=F5.getbbox(txt); w=int(F5.getlength(txt)); im=Image.new("RGBA",(w+2*P,SZ+2*P+30),(0,0,0,0)); d=ImageDraw.Draw(im)
    sh=Image.new("L",im.size,0); ds=ImageDraw.Draw(sh); ds.text((P,P+4),txt,font=F5,fill=255,stroke_width=2); s=cv2.GaussianBlur(np.asarray(sh),(0,0),5).astype(np.float32)/255*.75
    ol=Image.new("L",im.size,0); ImageDraw.Draw(ol).text((P,P),txt,font=F5,fill=255,stroke_width=2); o=np.asarray(ol).astype(np.float32)/255*.55
    tx=Image.new("L",im.size,0); ImageDraw.Draw(tx).text((P,P),txt,font=F5,fill=255); a=np.asarray(tx).astype(np.float32)/255
    dark=1-(1-s)*(1-o); A=a+dark*(1-a); rgb=np.zeros(a.shape+(3,),np.float32); rgb[...]=np.array(col,np.float32)*a[...,None]
    return dict(rgb=rgb,a=A,w=w,P=P)   # premultiplied
WH,MI=(255,255,255),(134,232,219)
L=[dict(ws=[("They",-1,WH),("saw",.25,MI),("your",.50,WH),("message.",.64,WH)],z=1.23),dict(ws=[("They",1.23,WH),("didn’t",1.645,WH),("reply.",1.98,MI)],z=2.69)]
for l in L: l["s"]=[spr(w[0],w[2]) for w in l["ws"]]
SP=SZ*.27; cl=lambda x:min(1,max(0,x)); eo=lambda x:1-(1-cl(x))**3
def cap(im,t):
    for l in L:
        if not(l["ws"][0][1]-.02<=t<l["z"]): continue
        out=cl((l["z"]-t)/.10); vis=[eo((t-w[1])/.25) for w in l["ws"]]; tot=sum((s["w"]+SP)*k for s,k in zip(l["s"],vis))-SP; x=(W-tot)/2
        for (w,s0,c),s,k in zip(l["ws"],l["s"],vis):
            a=t-s0; op=cl(a/.18)*out; bl=9*(1-eo(a/.34))+7*(1-out)
            if op>0:
                rgb,A=s["rgb"],s["a"]
                if bl>.3: rgb,A=cv2.GaussianBlur(rgb,(0,0),bl),cv2.GaussianBlur(A,(0,0),bl)
                h,ww=A.shape; M=np.float32([[1,0,x-s["P"]],[0,1,0]]); y=1372-s["P"]
                R=cv2.warpAffine(rgb,M,(W,h),flags=cv2.INTER_LINEAR); Q=cv2.warpAffine(A,M,(W,h),flags=cv2.INTER_LINEAR)*op
                im[y:y+h]=im[y:y+h]*(1-Q[...,None])+R*op
                if c==MI and s0>1.5:
                    u=eo((a-.05)/.3); cv2.rectangle(im,(int(x),1372+SZ+16),(int(x+s["w"]*u),1372+SZ+22),tuple(float(q)*op+(1-op)*40 for q in MI),-1) if u>.02 and out>.9 else None
            x+=(s["w"]+SP)*k
    return im
if __name__=="__main__":
    os.makedirs("png",exist_ok=True)
    for f in map(int,sys.argv[1:]) if len(sys.argv)>1 else range(162):
        im=grade(f"op/fin3/h{f:04d}.f32",1080).astype(np.float32); im=cap(im,f/60)
        cv2.imwrite(f"png/{f:04d}.png",cv2.cvtColor(np.clip(im+.5,0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,1])
