import cv2,numpy as np,mediapipe as mp,sys,os
src,out,a,b,cx,cw,name=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),[float(x) for x in sys.argv[5].split(',')],int(sys.argv[6]),sys.argv[7]
os.makedirs(out,exist_ok=True); cap=cv2.VideoCapture(src); f=cap.get(5); sg=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0); prev=None; n=0; i=0
w,h=864,1080; y0,ch=((100,2060) if name=='m' else (0,2160)); cw=int(ch*.8); yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
while True:
    ok,im=cap.read(); t=i/f; i+=1
    if not ok or t>b: break
    if t<a: continue
    u=np.clip((t-2.75)/.8,0,1); u=u*u*(3-2*u); x=int(cx[0]+(cx[-1]-cx[0])*u); full=cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA); m=sg.process(full[...,::-1]).segmentation_mask; m=cv2.resize(m,(im.shape[1],im.shape[0]))[y0:y0+ch, x:x+cw]; c=cv2.resize(im[y0:y0+ch,x:x+cw],(w,h),interpolation=cv2.INTER_AREA); m=cv2.resize(m,(w,h)); m=np.clip((m-.30)/.5,0,1); prev=m if prev is None else .55*m+.45*prev; m=cv2.ximgproc.guidedFilter(c,prev,10,60) if hasattr(cv2,'ximgproc') else cv2.GaussianBlur(prev,(0,0),2)
    L=(c.astype(np.float32)/255)**2.2; Y=L@np.float32([.07,.72,.21])
    if name=='m':
        S_=w/cw; q4=cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA)
        if n==0: tpl=q4[420:532,300:490].copy(); sh=np.zeros(2)
        r_=cv2.matchTemplate(q4[380:540,230:620],tpl,cv2.TM_CCOEFF_NORMED); _,_,_,p_=cv2.minMaxLoc(r_); nw=np.array([(p_[0]+230-300)*4.,(p_[1]+380-420)*4.]); sh=nw if n==0 else sh*.8+nw*.2
        ox=lambda X:(X+sh[0]-x)*S_; oy=lambda Y:(Y+sh[1]-y0)*S_                       # full-frame pixels -> texture pixels
        k0=np.zeros((h,w),np.uint8); P=[(1184,1905),(1200,1885),(1330,1868),(1560,1858),(1800,1868),(1950,1885),(1968,1905),(1952,1930),(1948,2098),(2020,2100),(2040,2122),(1990,2160),(1110,2160),(1180,2100)]
        cv2.fillPoly(k0,[np.int32([[ox(a),oy(b)] for a,b in P])],255,cv2.LINE_AA); cb=cv2.GaussianBlur(k0,(0,0),2).astype(np.float32)/255
        kx,ky=ox(1560),oy(1700); sat=(L[...,2]-L[...,0])/(L[...,2]+.02); ed=np.clip((.985-cv2.GaussianBlur(m,(0,0),13))/.04,0,1); m=m*(1-ed*np.clip((Y-.20)/.12,0,1)*np.clip((.22-sat)/.08,0,1)*(yy<600)); keep=np.maximum(cv2.GaussianBlur(m,(0,0),2.2),cb)
        d2=((xx-kx)/w)**2*.75+((yy-ky)/h)**2; key=1.25/(1+d2*5.2); hal=np.exp(-(((xx-kx)/250)**2+((yy-ky)/150)**2)); wall=.035+.50*hal+.10*np.exp(-d2*9)
        warm=np.float32([.40,.70,1.02]); per=L*(key[...,None]*warm+.10*np.float32([.8,.88,1.])); per=per*(1-.35*cb[...,None])
        soft=.4*L+.6*cv2.GaussianBlur(L,(0,0),9); Lc=L*np.minimum(1,.42/(Y[...,None]+1e-3)); soft=np.minimum(soft,.62); bg=(soft*(1-hal[...,None])+Lc*hal[...,None])*wall[...,None]*np.float32([.42,.72,1.05])
        o=per*keep[...,None]+bg*(1-keep[...,None]); fl=np.clip((Y-.80)/.14,0,1)*np.clip(1-((xx-kx)/170)**12,0,1)*((yy>oy(1555))&(yy<oy(1880))); fl=cv2.GaussianBlur(fl.astype(np.float32),(0,0),1.); o=o*(1-fl[...,None])+fl[...,None]*L*np.float32([.62,.86,1.0])*1.05
    else:
        d2=((xx-w*.75)/w)**2*.9+((yy-h*.12)/h)**2; key=1.05/(1+d2*2.6); per=L*(key[...,None]*np.float32([.42,.70,1.04])+.07); bg=(.5*L+.5*cv2.GaussianBlur(L,(0,0),10))*(key[...,None]*.42*np.float32([.36,.66,1.04])+.01); o=per*m[...,None]+bg*(1-m[...,None])
    n+=1; o=np.clip(o,0,1)**(1/2.0)*255; cv2.imwrite(f'{out}/r{n:04d}.ppm',o.astype(np.uint8))
print(n,f,sh if name=='m' else '')
