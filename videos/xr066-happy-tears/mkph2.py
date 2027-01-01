"""The two instant photos of the experiment, v2 (1/1/2027): the same anonymous player, now clearly a tennis player at the end of a match: court, net, crowd, racket, headband, ball. Needs ph_34.0.png and ph_36.6.png (see mkph.py). Writes bedph.rgb"""
import cv2,numpy as np
S=1200; rng=np.random.default_rng(3); yy,xx=np.mgrid[0:S,0:S].astype(np.float32); o=[]
def mask(f,y0,y1,x0,x1,j):
    p=cv2.resize(cv2.imread(f)[y0:y1,x0:x1],(S,S),interpolation=cv2.INTER_AREA); y=cv2.GaussianBlur(p,(0,0),3).max(2); m=np.uint8(y<55)*255
    if j==0: m[500:,:565]=0
    n,l,st,_=cv2.connectedComponentsWithStats(m); i=1+st[1:,4].argmax(); m=np.uint8(l==i)*255; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))); return cv2.threshold(cv2.GaussianBlur(m,(0,0),6),127,255,0)[1]
def court(j):
    g=np.zeros((S,S,3),np.float32); g[:]=(112,70,34); hz=640                          # BGR: dusk stadium, blue hard court
    for _ in range(900):                                                              # the crowd, out of focus
        x,y,r=rng.uniform(0,S),rng.uniform(-20,430),rng.uniform(9,20); c=np.array([(210,190,170),(90,110,200),(200,150,90),(120,200,230),(235,235,240),(80,70,160)][rng.integers(6)],float)*rng.uniform(.25,.95); cv2.circle(g,(int(x),int(y)),int(r),c.tolist(),-1,cv2.LINE_AA)
    g=cv2.GaussianBlur(g,(0,0),13)
    for x,y in ((140,40),(330,28),(900,34),(1080,52)): g+=np.exp(-((xx-x)**2+(yy-y)**2)/1500.)[...,None]*np.float32([190,215,235])+np.exp(-((xx-x)**2+(yy-y)**2)/22000.)[...,None]*np.float32([60,70,85])
    g[430:hz]=np.float32([70,92,38])*(1+.15*np.sin(xx[430:hz,:,None]/190)); g[hz:]=np.float32([176,104,38])*(1-.22*(yy[hz:,:,None]-hz)/560)
    L=np.zeros((S,S),np.uint8); cv2.line(L,(-40,1010),(S+40,930),255,26,cv2.LINE_AA); cv2.line(L,(160,hz+20),(-160,S),255,17,cv2.LINE_AA); cv2.line(L,(1010,hz+10),(1420,S),255,17,cv2.LINE_AA); a=cv2.GaussianBlur(L,(0,0),3).astype(np.float32)[...,None]/255; g=g*(1-a)+np.float32([238,240,240])*a
    N=np.zeros((S,S),np.uint8)                                                        # the net
    for k in range(0,S+60,24): cv2.line(N,(k,560),(k-8,742),150,2,cv2.LINE_AA)
    for k in range(566,744,20): cv2.line(N,(0,k),(S,k-6),150,2,cv2.LINE_AA)
    a=cv2.GaussianBlur(N,(0,0),1.6).astype(np.float32)[...,None]/255; g=g*(1-a)+np.float32([30,28,26])*a; cv2.line(g,(0,560),(S,552),(236,238,240),24,cv2.LINE_AA); return cv2.GaussianBlur(g,(0,0),3.2)
def racket(cx,cy,ang,s):                                                              # frame, strings, throat, grip -> (alpha of the dark parts, alpha of the strings)
    R=np.zeros((S,S),np.uint8); T=np.zeros((S,S),np.uint8); c,q=np.cos(np.radians(ang)),np.sin(np.radians(ang)); P=lambda u,v:(int(cx+(u*c-v*q)*s),int(cy+(u*q+v*c)*s)); E=np.zeros((S,S),np.uint8); cv2.ellipse(E,P(0,0),(int(118*s),int(150*s)),ang,0,360,255,-1,cv2.LINE_AA)
    for k in range(-112,113,15): cv2.line(T,P(k,-160),P(k,160),255,max(2,int(2.4*s)),cv2.LINE_AA)
    for k in range(-150,151,15): cv2.line(T,P(-130,k),P(130,k),255,max(2,int(2.4*s)),cv2.LINE_AA)
    T=cv2.bitwise_and(T,E); cv2.ellipse(R,P(0,0),(int(118*s),int(150*s)),ang,0,360,255,int(20*s),cv2.LINE_AA); [cv2.line(R,P(d*62,128),P(d*12,235),255,int(15*s),cv2.LINE_AA) for d in(-1,1)]; cv2.line(R,P(0,232),P(0,420),255,int(30*s),cv2.LINE_AA); return R,T,P
for j,(f,b) in enumerate((('ph_34.0.png',(390,1345,0,965)),('ph_36.6.png',(372,1340,90,1080)))):
    m=mask(f,*b,j); g=court(j)
    y1=np.where(m.any(1))[0].max()-95; L=np.where(m[y1]>0)[0]; m[y1:]=0; a,b=L.min(),L.max(); cv2.fillPoly(m,[np.int32([[a,y1-2],[b,y1-2],[b+70,S],[a-20,S]])],255)   # the body goes on to the edge of the picture
    if j==0: cv2.fillPoly(m,[np.int32([[478,372],[560,352],[590,400],[560,432],[500,440]])],0); cv2.fillPoly(m,[np.int32([[470,452],[590,425],[640,520],[560,545],[500,520]])],255)          # a mouth that shouts, with a jaw
    m=cv2.threshold(cv2.GaussianBlur(m,(0,0),7),127,255,0)[1]
    ys,xs=np.where(m>0); top=ys.min(); hx=int(xs[ys<top+150].mean()); 
    A=(215,300,-24,1.0) if j==0 else (205,1000,158,.92)
    R,T,P=racket(*A); arm=np.zeros((S,S),np.uint8)
    hand=P(0,330); sh=(int(xs[(ys>top+430)&(ys<top+470)].min())+75,top+500)
    el=((hand[0]+sh[0])//2-(-25 if j==0 else 55),max(hand[1],sh[1])-(-45 if j==0 else 130)); pts=[sh,el,hand]
    for (p,q),w0,w1 in zip(zip(pts,pts[1:]),(112,86),(84,58)):
        for u in np.linspace(0,1,60): cv2.circle(arm,(int(p[0]+(q[0]-p[0])*u),int(p[1]+(q[1]-p[1])*u)),int((w0+(w1-w0)*u)/2),255,-1,cv2.LINE_AA)
    cv2.circle(arm,hand,44,255,-1,cv2.LINE_AA); body=np.maximum(m,arm); k=cv2.GaussianBlur(body,(0,0),2).astype(np.float32)/255
    a=cv2.GaussianBlur(T,(0,0),1).astype(np.float32)[...,None]/255*.8; g=g*(1-a)+np.float32([232,236,238])*a; a=cv2.GaussianBlur(R,(0,0),1.5).astype(np.float32)[...,None]/255; g=g*(1-a)+np.float32([34,30,210])*a     # a red frame reads at once
    d=cv2.distanceTransform(np.uint8(body>127),cv2.DIST_L2,5); nx=cv2.Sobel(cv2.GaussianBlur(d,(0,0),9),cv2.CV_32F,1,0); rim=np.exp(-d/13)*(body>127); vol=np.clip(d/120,0,1)
    skin=np.float32([40,62,104]); shirt=np.float32([128,122,116]); ty=top+(395 if j==0 else 430); sl=1/(1+np.exp(-(yy-ty-.10*(xx-hx))/5)); col=skin*(1-sl[...,None])+shirt*sl[...,None]; af=cv2.GaussianBlur(arm,(0,0),3).astype(np.float32)[...,None]/255; fore=np.clip((np.hypot(xx-sh[0],yy-sh[1])-95)/8,0,1)[...,None]; col=col*(1-af*fore)+skin*1.05*af*fore
    hair=1/(1+np.exp((yy-(top+118)+.35*(xx-hx)*(1 if j==0 else -.2))/5)); col=col*(1-hair[...,None])+np.float32([20,22,30])*hair[...,None]
    fg=col*(.38+.50*vol+.35*np.clip(-nx*.8,0,1)*(1-vol))[...,None]+rim[...,None]*np.float32([150,175,200])*.75
    hb=np.zeros((S,S),np.uint8); cv2.line(hb,(hx-190,top+(150 if j==0 else 165)),(hx+190,top+(96 if j==0 else 120)),255,34,cv2.LINE_AA); a=(cv2.GaussianBlur(hb,(0,0),1.5).astype(np.float32)/255*k)[...,None]; fg=fg*(1-a)+np.float32([236,238,240])*(.62+.35*vol[...,None])*a      # headband
    fg=np.float32([22,17,14])+rim[...,None]*np.float32([120,160,205])*1.0+(fg*.10); a=(cv2.GaussianBlur(hb,(0,0),1.5).astype(np.float32)/255*k)[...,None]; fg=fg*(1-a*.9)+np.float32([225,230,235])*a*.9   # against the stadium lights: a dark player, a white headband
    g=g*(1-k[...,None])+fg*k[...,None]
    if j==0:
        for x,y in ((905,250),): cv2.circle(g,(x,y),34,(70,235,215),-1,cv2.LINE_AA); g[y-40:y+40,x-40:x+40]=cv2.GaussianBlur(g[y-40:y+40,x-40:x+40],(0,0),3)
    g=g*(1-.32*np.clip(np.hypot(xx/S-.5,yy/S-.5)*1.5-.35,0,1))[...,None]; g=g*.92+np.float32([16,20,26])+np.exp(-np.hypot(xx/S-.98,yy/S-.06)*3)[...,None]*np.float32([20,55,95])*.6; g+=rng.normal(0,4,(S,S,1))
    c=np.full((760,660,3),(222,234,238),np.uint8).astype(np.float32); c[30:630,30:630]=cv2.resize(np.clip(g,0,255),(600,600),interpolation=cv2.INTER_AREA); c+=cv2.GaussianBlur(rng.normal(0,5,(760,660)).astype(np.float32),(0,0),1.2)[...,None]; o.append(np.uint8(np.clip(c,0,255)))
np.stack(o).tofile('bedph.rgb'); cv2.imwrite('crop.jpg',np.hstack(o))
