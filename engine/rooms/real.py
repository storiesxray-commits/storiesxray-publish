"""real takes: smooth reframing, print removal, grade, soft person mask. /opt/fv/bin/python real.py [ids]"""
import sys,os,subprocess,cv2,numpy as np
sys.path.insert(0,'/home/claude/storiesxray-publish/tools');import footage as F
C='/tmp/cv/';H_='looking-around-an-abandoned-house-t9oa6liehz';T='walking-down-a-hallway-nu9hwi6ehn';W,H=1080,1920
# id: clip, in, seconds, [(t,focus 0-1)..], look, mask, print, speed
S={
's01':(H_,8.85,2.5,[(0,.45),(2.5,.40)],'warm',1,1,1),
's02':(H_,14.0,2.0,[(0,.40),(2.2,.42)],'warm',1,0,1),
's03':(T,5.0,2.9,[(0,.53),(1.0,.50),(1.5,.66),(2.0,.74),(2.9,.80)],'warm',0,0,1),
's04':('empty-room-with-a-window-peegts0hp9',2.0,4.6,[(0,.5)],'warm',0,0,1),
's05':(T,7.3,3.2,[(0,.78),(2.4,.80)],'warm',1,0,1),
's07':(H_,4.9,3.3,[(0,.42),(3.3,.48)],'warm',0,0,1),
's08':('a-man-putting-a-vr-headset-on-ve43reixko',8.7,2.6,[(0,.72),(2.6,.66)],'clean',0,0,1),
's10':('a-man-putting-a-vr-headset-on-ve43reixko',19.6,2.4,[(0,.62),(2.4,.66)],'clean',1,0,1),
's20':(H_,10.7,3.3,[(0,.38),(3.3,.42)],'warm',1,1,1),
's23':('going-up-the-stairs-of6sztsion',.35,3.6,[(0,.50),(1.2,.46),(2.2,.44),(3.6,.47)],'warm',0,0,.80),
's24':('going-up-the-stairs-of6sztsion',3.15,4.8,[(0,.47),(1.6,.52),(3.2,.52),(4.8,.47)],'warm',0,0,.54),
's25':('an-adult-man-using-vr-glasses-while-standing-gotnmu2dmz',6.0,2.4,[(0,.45)],'warm',0,0,1),
's30':(H_,0.0,2.6,[(0,.50),(2.6,.50)],'warm',1,1,1),
's32':(T,0.1,3.4,[(0,.52),(3.4,.52)],'warm',1,0,1),
's33':('hotel-room-tour-thlihgx1i6',11.0,3.6,[(0,.35)],'warm',0,0,1),
's08b':('an-adult-man-using-his-vr-headset-agakexfagj',4.0,2.4,[(0,.50)],'warm',0,0,1),
's17a':('a-man-putting-a-vr-headset-on-ve43reixko',8.15,2.4,[(0,.60)],'clean',0,0,1),
's19a':('an-adult-man-using-his-vr-headset-agakexfagj',11.5,3.2,[(0,.56)],'warm',0,0,1),
's29a':(H_,3.0,2.8,[(0,.44),(2.8,.46)],'warm',1,1,1),
's35':('hiding-face-from-the-sun-evmgz38a02',2.85,3.4,[(0,.58),(.7,.63),(1.3,.67),(2.2,.63),(3.4,.63)],'warm',0,0,1),
's36':('an-alleyway-in-spain-ito9es58kx',8.0,2.0,[(0,.5)],'night',0,0,1),
's38':(T,2.15,3.0,[(0,.55),(1.0,.67),(2.0,.62),(3.0,.50)],'warm',0,0,1),
's39':('hotel-room-tour-thlihgx1i6',4.0,4.2,[(0,.42),(4.2,.52)],'warm',0,0,1),
}
sys.path.insert(0,'/home/claude/storiesxray-publish/engine/flesh');import smooth
def take(p,a,d,sp=1):
    """the take as real 60 fps, in-between frames made from the native pictures (never from a repeated 30)"""
    r=subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0',p]).decode().strip().split('/');src=int(r[0])/int(r[1])
    q=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a),'-t',str(d*sp+.1),'-i',p,'-an','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    def g():
        while True:
            b=q.stdout.read(1920*1080*3)
            if len(b)<1920*1080*3:return
            yield np.frombuffer(b,np.uint8).reshape(1080,1920,3)
    return smooth.resample(g(),src*sp,60,round(d*60))
def WR(p):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-crf','10','-preset','fast','-pix_fmt','yuv420p',p],stdin=subprocess.PIPE)
def qat(Q,i):
    i=min(max(i,0),len(Q)-1);j=int(i);return Q[j]*(1-i+j)+Q[min(j+1,len(Q)-1)]*(i-j)
def go(k):
    clip,a,d,fo,look,mask,pr,sp=S[k];p=C+clip+'.mp4';lut,sat=F.grade_lut(look)
    G=take(p,a,d,sp);w=WR(f'real/{k}.mp4');mw=None;sg=None;pm=None
    if mask or pr:
        import mediapipe as mp;sg=mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0);mw=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','gray','-s','540x960','-r','60','-i','-','-c:v','ffv1',f'real/{k}_m.mkv'],stdin=subprocess.PIPE)
    QQ=quads_h(k) if k in HAND else (quads_k(k) if k in KEY else quads(k)) if pr else None;i=0
    for f in G:
        f=cv2.resize(f,(3413,H),interpolation=cv2.INTER_LANCZOS4)[:,:3412];t=i/60;u=np.interp(t,[z[0] for z in fo],[z[1] for z in fo]);x=int(round((3412-W)*u));f=f[:,x:x+W].copy()
        if sg:
            s=cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA);m=sg.process(cv2.cvtColor(s,cv2.COLOR_BGR2RGB)).segmentation_mask.astype('f4');m=np.clip(cv2.ximgproc.guidedFilter(cv2.cvtColor(s,cv2.COLOR_BGR2GRAY).astype('f4')/255,m,8,1e-3),0,1);m=np.clip((m-.35)/.4,0,1);pm=m if pm is None else .41*m+.59*pm
            mw.stdin.write((pm*255).astype(np.uint8).tobytes())
            if pr:f=fill(f,qat(QQ,i/2)-[x,0],pm,(1.01,1.05) if k in HAND else (1.13,1.10))
        w.stdin.write(F.grade(f,lut,sat).tobytes());i+=1
    w.stdin.close();w.wait();mw and (mw.stdin.close(),mw.wait());print(k,i,flush=True)
REF={'s29a':[(3.2,[(866,646),(904,622),(962,880),(880,890)]),(4.4,[(898,684),(922,662),(989,942),(912,950)])],'s01':[(10.0,[(423,767),(763,691),(786,1080),(464,1152)])],'s20':[(11.0,[(576,753),(886,681),(910,1058),(612,1130)]),(11.8,[(673,570),(916,535),(900,816),(683,820)]),(12.5,[(735,480),(916,475),(892,752),(722,746)])],'s30':[(.2,[(727,632),(950,596),(953,832),(746,850)])]}
def quads(k):
    """follow the print: SIFT homography against one reference frame of the untouched take. quad in the uncropped 3412 frame"""
    clip,a,d,*_=S[k];p=C+clip+'.mp4';sc=.5
    def rd(ss,n=None):
        o=subprocess.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(n)] if n else [])+['-i',p,'-an','-vf','fps=30,scale=1706:960']+(['-frames:v','1'] if not n else [])+['-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout;return np.frombuffer(o,np.uint8).reshape(-1,960,1706)
    sf=cv2.SIFT_create(1500,contrastThreshold=.01);RR=[];out=[];last=None
    for tr,q0 in REF[k]:r=rd(tr)[0];q0=np.float32(q0);m=np.zeros_like(r);cv2.fillPoly(m,[q0.astype(int)],255);RR.append((q0,*sf.detectAndCompute(r,m)))
    for g in rd(a,d+.1):
        roi=np.zeros_like(g)
        if last is not None:cv2.fillPoly(roi,[cv2.convexHull((last+(last-last.mean(0))*.35).astype(int))],255)
        else:roi[:]=255
        k1,d1=sf.detectAndCompute(g,roi);Q=None
        best=0
        for q0,k0,d0 in (RR if d1 is not None and len(k1)>8 else []):
            M=[x for x,y in cv2.BFMatcher().knnMatch(d0,d1,k=2) if x.distance<.75*y.distance]
            if len(M)>=9:
                A,inl=cv2.findHomography(np.float32([k0[x.queryIdx].pt for x in M]),np.float32([k1[x.trainIdx].pt for x in M]),cv2.RANSAC,4)
                if A is not None and inl.sum()>=8 and inl.sum()>best:best=inl.sum();Q=cv2.perspectiveTransform(q0[None],A)[0]
        out.append(Q);last=Q if Q is not None else last
    ok=[i for i,q in enumerate(out) if q is not None];print(k,'print followed',len(ok),'/',len(out));Z=np.stack([np.interp(range(len(out)),ok,[out[i].ravel()[j] for i in ok]) for j in range(8)],1)
    ke=np.exp(-.5*(np.arange(-4,5)/1.6)**2);ke/=ke.sum();Z=np.stack([np.convolve(np.pad(Z[:,j],4,'edge'),ke,'valid') for j in range(8)],1);return Z.reshape(-1,4,2)*2
KEY={'s29a':{3.0:[(886,598),(932,583),(994,805),(911,836)],3.6:[(858,690),(928,665),(980,922),(884,954)],4.2:[(908,686),(968,658),(1034,897),(948,944)],4.8:[(841,673),(876,652),(934,895),(858,934)],5.4:[(893,650),(922,643),(974,865),(916,929)]}}
def quads_k(k):
    """print seen on edge: corners placed by hand every 0.6 s, carried in between by the motion of the cloth beside them (optical flow, forwards and backwards)"""
    clip,a,d,*_=S[k];o=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d+.1),'-i',C+clip+'.mp4','-an','-vf','fps=30,scale=1706:960','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout;G=np.frombuffer(o,np.uint8).reshape(-1,960,1706);K=sorted((int(round((t-a)*30)),np.float32(q)) for t,q in KEY[k].items());K=[x for x in K if x[0]<len(G)]
    def walk(i0,q,i1):
        out={i0:q};st=1 if i1>i0 else -1;i=i0
        while i!=i1:
            c=q.mean(0);m=np.zeros_like(G[i]);x,y=c.astype(int);m[max(y-190,0):y+170,max(x-190,0):x+30]=255;p=cv2.goodFeaturesToTrack(G[i],160,.004,6,mask=m)
            if p is not None:
                n,s,_=cv2.calcOpticalFlowPyrLK(G[i],G[i+st],p,None,winSize=(31,31),maxLevel=4);s=s[:,0]==1
                if s.sum()>8:
                    M,_=cv2.estimateAffinePartial2D(p[s],n[s],ransacReprojThreshold=2)
                    if M is not None:q=cv2.transform(q[None],M)[0]
            i+=st;out[i]=q
        return out
    Z=[None]*len(G)
    for (i0,q0),(i1,q1) in zip(K,K[1:]):
        f,b=walk(i0,q0,i1),walk(i1,q1,i0)
        for i in range(i0,i1+1):u=(i-i0)/(i1-i0);Z[i]=f[i]*(1-u)+b[i]*u
    for i,q in walk(K[-1][0],K[-1][1],len(G)-1).items():Z[i]=q
    for i,q in walk(K[0][0],K[0][1],0).items():Z[i]=q
    return np.array(Z)*2
HAND={'s30': {0: [(750, 630), (961, 593), (968, 800), (771, 828)], 9: [(717, 632), (944, 597), (946, 814), (737, 840)], 18: [(707, 635), (938, 599), (939, 814), (734, 842)], 27: [(729, 630), (950, 594), (958, 806), (758, 831)], 36: [(777, 632), (971, 601), (985, 797), (809, 828)], 45: [(792, 632), (940, 601), (948, 795), (812, 821)], 54: [(811, 614), (909, 595), (918, 784), (825, 803)], 63: [(840, 601), (903, 591), (921, 778), (858, 800)]}, 's01': {0: [(648, 620), (823, 601), (851, 893), (682, 949)], 9: [(551, 664), (798, 636), (819, 954), (588, 982)], 18: [(434, 713), (747, 664), (766, 1005), (477, 1055)], 27: [(388, 746), (737, 686), (750, 1061), (432, 1117)], 36: [(442, 752), (786, 681), (805, 1061), (486, 1128)], 45: [(502, 771), (836, 696), (860, 1072), (544, 1145)], 54: [(548, 779), (877, 698), (897, 1078), (593, 1150)], 63: [(576, 748), (899, 670), (925, 1050), (619, 1117)]}}
def quads_h(k):
    """corners placed by hand every 9 frames, smooth curve in between"""
    from scipy.interpolate import PchipInterpolator as P
    S30=HAND[k];n=sorted(S30);z=P(n,np.float32([S30[i] for i in n]).reshape(len(n),8))(np.clip(np.arange(90),0,63));return z.reshape(-1,4,2)*2
def fill(f,Q,m,g=(1.13,1.10)):
    """cloth over the print: smooth membrane from the cloth around it, plus fine weave"""
    s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA).astype('f4');q=Q/4.;c=q.mean(0);q=c+(q-c)*np.float32(g);z=np.zeros((480,270),np.uint8);cv2.fillPoly(z,[q.astype(int)],255);z=cv2.dilate(z,np.ones((5,5),np.uint8))
    if not z.any():return f
    body=cv2.resize(m,(270,480))>.75;hole=z>0;src=(~hole)&body&(cv2.dilate((s[...,2]-s[...,1]>=26).astype(np.uint8),np.ones((13,13),np.uint8))==0 if g[0]<1.05 else s[...,2]-s[...,1]<30)&(s.max(-1)>95)
    A=s*src[...,None];w=src.astype('f4');fl=np.zeros_like(s);W_=np.zeros((480,270),'f4')
    tight=g[0]<1.05
    for g in(4,8,16,32,64):b=cv2.GaussianBlur(A,(0,0),g);bw=cv2.GaussianBlur(w,(0,0),g);k=1/(g**2.2);fl+=b*k;W_+=bw*k
    fl/=np.maximum(W_,1e-6)[...,None];fl=np.where(hole[...,None],fl,s)
    for _ in range(60):fl=np.where(hole[...,None],cv2.blur(fl,(5,5)),s)
    big=cv2.resize(fl,(W,H),interpolation=cv2.INTER_CUBIC);al=cv2.GaussianBlur(cv2.resize(z,(W,H),interpolation=cv2.INTER_LINEAR),(0,0),7).astype('f4')[...,None]/255;al*=1 if tight else np.clip(cv2.resize(m,(W,H))*3-1.4,0,1)[...,None]
    n=np.random.default_rng(1).normal(0,1.6,(H,W,1)).astype('f4');return np.clip(f*(1-al)+(big+n)*al,0,255).astype(np.uint8)
if __name__=='__main__':
    for k in(sys.argv[1:] or S):go(k)
