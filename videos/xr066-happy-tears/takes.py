"""Real takes of xr066: cut from the original file, native 24 fps and natural speed, one grade. /opt/fv/bin/python takes.py <work> <id,..|all>"""
import sys,subprocess,cv2,numpy as np
W0=sys.argv[1]; P='emotionally-talking-by-mobile-phone-rpkkoummqw'; MD='mother-and-daughter-hugging-each-other-ge49dshhap'; CRY='face-of-a-very-sad-woman-crying-43851'; GM='happy-couple-win-at-a-video-game-jmfhvoqfkg'; TN='tennis-player-reacts-to-winning-a-tennis-match-ouvy49ulie'
#      out start,end   clip   source s   left edge a->b   zoom a->b  exposure  warmth
T=dict(                                                            # last value: how far up the window is moved (px of the source)
 r01=(0,2.27,CRY,7.77,472,415,1.13,1.17,1.95,.2,-200), r02=(2.27,4.1,MD,.10,1050,690,1,1.03,1.22,.0,0),   # opening 25/12: a real sobbing face on "Best day of your life", then the smile that sinks into the hug
 r03=(4.1,4.9,P,12.9,640,640,1.04,1.06,1.45,.25,0), r04=(4.9,7.1,P,8.25,790,790,1.10,1.13,1.45,.25,0), r05=(7.1,9.3,P,10.45,790,740,1.0,1.0,1.45,.25,0),
 r06=(9.3,11.25,'a-guy-surprises-his-loving-girlfriend-with-a-gift-qnnrnuuyej',4.2,600,600,1.10,1.14,1.22,.2,45),
 r07=(11.25,13.05,'couple-meeting-up-and-hugging-mewimlp43p',16.0,780,870,1,1.03,.98,.15,0),
 r09=(16.8,20.05,MD,2.5,830,850,1.0,1.05,1.25,.0,0), r10=(20.05,23.15,P,16.25,640,640,1,1,1.45,.25,0),
 r11=(23.15,24.45,GM,9.15,1040,960,1,1.04,1.12,.0,0), r12=(24.45,26.05,MD,10.95,905,945,1.06,1.10,1.25,.0,-20),
 r16=(34.6,36.2,TN,3.75,700,700,1.32,1.32,.97,.25,120), r17=(36.2,37.6,TN,7.0,800,690,1.22,1.24,.97,.25,90),
 r20=(42.0,43.4,'part/close-up-of-a-man-free-stock-video-footage-or-coverr-0vuzhg9k3c',4.0,560,570,1,1.03,1.1,.0,0),
 r22=(49.8,51.5,'part/girl-studying-in-the-cafe-nk0z12z0vq',7.0,800,810,1.25,1.30,1.15,.2,-20),
 r23=(55.9,57.75,P,4.3,760,760,1.05,1.08,1.45,.25,0),
 r24=(57.75,62.65,'three-friends-hugging-each-other-x8sz7pa3ds',4.6,600,600,1.50,1.56,1.0,.1,220),
 r26=(67.1,69.5,GM,10.5,380,380,1,1.04,1.12,.0,0), r28=(73.35,75.3,P,13.9,600,650,1,1.02,1.45,.25,0),
 r29=(75.0,77.65,'mom-picking-her-daughter-up-and-spinning-her-around-tocdgm8wgq',6.80,820,960,1.12,1.12,1.12,.1,60),
 r30=(77.65,79.9,MD,9.4,880,930,1,1.04,1.25,.0,0), r32=(84.95,87.1,P,.1,700,700,1.06,1.11,1.45,.25,0),
 r33=(87.1,92.7,'friends-hugging-pvmicnbkq4',.05,850,880,1,1.04,1.05,.0,0),
 r34=(92.7,95.2,'girl-surprises-her-friend-on-school-campus-mewd9kyqhj',7.3,560,600,1,1.03,1.05,.15,0),
 r35=(95.2,97.85,'girl-jumping-up-and-hugging-her-boyfriend-pej7s8ei02',8.4,760,760,1,1.05,1.15,.25,0))
X=np.arange(256)/255.
def lut(ex,wm):                                                    # one look: soft contrast, warm skin, graphite shadows
    x=np.clip(X*ex,0,None); x=x/(1+np.maximum(x-.72,0)*.62); s=np.clip(x+.055*np.sin((x-.5)*np.pi*2)*-1*.0+(x-.5)*.07*(1-np.abs(2*x-1)),0,1); L=np.zeros((1,256,3),np.uint8)
    for c,(lo,hi) in enumerate([(.012,.955-.05*wm),(.006,.985),(.0,1.0+.05*wm)]): L[0,:,c]=np.clip((lo*(1-s)+s*hi)*255,0,255)
    return L
def clean(f,p=[None]):                                             # r01: the green lens reflection on the chin goes, the cold cast gets warmer; the face itself is untouched
    y0,y1,x0,x1=1500,1980,1380,1750; r=f[y0:y1,x0:x1].astype(np.float32); d=cv2.GaussianBlur(np.minimum(r[...,1],r[...,2])-r[...,0]+.6*(r[...,1]-r[...,2]),(0,0),7); _,v,_,q=cv2.minMaxLoc(d); q=(q[0]+x0,q[1]+y0)
    if p[0] is None or np.hypot(q[0]-p[0][0],q[1]-p[0][1])<60: p[0]=q
    D=np.zeros((160,160),np.uint8); cv2.ellipse(D,(80,80),(26,40),0,0,360,255,-1); z=f[1469:1629,1528:1688]; zi=cv2.inpaint(z,D,5,cv2.INPAINT_TELEA); da=cv2.GaussianBlur(D,(0,0),5).astype(np.float32)[...,None]/255; f=f.copy(); f[1469:1629,1528:1688]=np.uint8(z*(1-da)+zi*da)   # second lens dot, fixed on the glass
    X0,Y0=int(p[0][0]),int(p[0][1]); R=130; b=f[Y0-R:Y0+R,X0-R:X0+R]; s=cv2.resize(b,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); m=np.zeros(s.shape[:2],np.uint8); cv2.ellipse(m,(R//4,R//4),(17,17),0,0,360,255,-1)
    g=cv2.resize(cv2.inpaint(s,m,4,cv2.INPAINT_TELEA),(2*R,2*R),interpolation=cv2.INTER_CUBIC).astype(np.float32); a=cv2.GaussianBlur(cv2.resize(m,(2*R,2*R)),(0,0),9).astype(np.float32)[...,None]/255; n=np.random.default_rng(X0+Y0).normal(0,2,g.shape[:2]).astype(np.float32)[...,None]
    f=f.copy(); f[Y0-R:Y0+R,X0-R:X0+R]=np.uint8(np.clip(b*(1-a)+(g+n)*a,0,255)); return f
def warm(g):                                                       # r01: the cold night grade becomes the cream room of the next shot; green haze and blue lens dots lose their colour. The face, its light and its tears are not touched
    o=g.astype(np.float32)*np.float32([.80,.98,1.22]); m=o.mean(2,keepdims=True); e=np.clip((np.maximum(o[...,1],o[...,0]*1.08)-o[...,2]*.99)/16,0,1); e=cv2.GaussianBlur(cv2.resize(e,(270,480),interpolation=cv2.INTER_AREA),(0,0),1.2); e=cv2.resize(e,(g.shape[1],g.shape[0]))[...,None]*.85
    o=np.clip(o*(1-e)+m*np.float32([.86,.97,1.16])*e,0,255); m=o.mean(2,keepdims=True); o=m*np.float32([.93,.985,1.06])+(o-m)*np.float32([.80,.80,.80]); return np.uint8(np.clip(255*np.power(np.clip(o,0,255)/255,.90),0,255))
def frames(k):
    a,b,c,src,x0,x1,z0,z1,ex,wm,up=T[k]; n=int(np.ceil((b-a)*24))+2; cap=cv2.VideoCapture(f'{W0}/{c}.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES,int(round(src*24))); L=lut(ex,wm); last=None
    for i in range(n):
        ok,f=cap.read()
        if not ok: print(k,'source ends at frame',i,'of',n); f=last
        last=f; f=clean(f) if k=='r01' else f; u=i/max(1,n-1); e=u*u*(3-2*u); z=z0+(z1-z0)*u; w,h=607.5/z,1080/z; cx=x0+(x1-x0)*e+303.75; cy=540-(1-1/z)*60-up; cx=min(max(cx,w/2),1920-w/2); cy=min(max(cy,h/2),1080-h/2)
        A=np.float32([[1080/w,0,540-cx*1080/w],[0,1920/h,960-cy*1920/h]]); A[:,:2]/=f.shape[0]/1080; g=cv2.warpAffine(f,A,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
        q=cv2.GaussianBlur(g,(0,0),2.4); sh=.45 if k=='r01' else .55; g=cv2.addWeighted(g,1+sh,q,-sh,0); g=cv2.LUT(g,L); yield warm(g) if k=='r01' else g
def writer(p): return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-crf','12','-preset','veryfast','-g','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p],stdin=subprocess.PIPE)
if __name__=='__main__':
    for k in (T if sys.argv[2]=='all' else sys.argv[2].split(',')):
        w=writer(f'{W0}/{k}.mp4')
        for g in frames(k): w.stdin.write(g.tobytes())
        w.stdin.close(); w.wait(); print(k,flush=True)
