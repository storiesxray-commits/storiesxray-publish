"""Shots of the drop (xr066). python shots.py <work> <s08,s27,s36|all> [--stills t,..] [--w 1080]"""
import sys,os,subprocess,numpy as np,cv2
W0=sys.argv[1]; FPS=30
sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
#          span          clip, source start, left edge of the 9:16 window (start,end)
SH=dict(s14=((27.95,31.35),'happy-couple-win-at-a-video-game-jmfhvoqfkg',9.0,(1010,960)),
        s08=((13.05,16.8),'couple-meeting-up-and-hugging-mewimlp43p',17.8,(870,870)),
        s27=((69.5,73.45),'mother-and-daughter-hugging-each-other-ge49dshhap',2.0,(835,850)),
        s36=((97.72,101.75),'mother-and-daughter-hugging-each-other-ge49dshhap',0.1,(1030,860)))
def clip(s,fr):                                                    # 24 fps material at natural speed
    (a,b),c,src,(x0,x1)=SH[s]; n=int(np.ceil((b-a)*24))+2; cap=cv2.VideoCapture(f'{W0}/{c}.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES,int(round(src*24))); L=[]
    for i in range(n):
        ok,f=cap.read()
        if not ok: f=L[-1][2]
        L.append((i,x0+(x1-x0)*i/n,f))
    return L
SECOND=((27.95,31.35),'mother-and-daughter-hugging-each-other-ge49dshhap',7.0,(850,850))      # s14: the hug that stays, beside the shout that lets go
def params(s,t):
    y=-.15
    if s=='s14':
        g=sm(28.0,28.85,t); br=.03*np.sin((t-28)*2*np.pi*.6); a=.35+.50*sm(29.6,30.42,t)**1.5; f=0.
        if t>30.42: a=1.05; f=-21.*(t-30.42)**2
        b=.40+br+.22*sm(29.8,30.7,t)-.20*sm(30.7,31.3,t); return [t,-44+3.4*sm(27.8,31.4,t),-.10-.25*sm(30.2,31.2,t),a,.0,.62*g,0.,1.,.42,2.78,f,0.],[b,.62*g+.12*sm(30.8,31.3,t),0.]
    if s=='s08': w=.030*np.exp(-(t-13.05)/1.1)*np.sin((t-13.05)*2*np.pi*2.0); return [t,-30+3*sm(13.0,16.9,t),y,.35,w,sm(13.95,15.0,t),sm(15.25,16.25,t),1.,.42]
    if s=='s27':
        g=.35+.57*(sm(69.5,71.05,t)**1.5)+.012*np.sin((t-71.05)*2*np.pi*5)*np.exp(-max(t-71.05,0)*2.6)*(t>71.05)-.32*sm(72.05,73.1,t); close=71.04<=t<72.12; return [t,-16.+.9*(t-71.04) if close else -28+2.4*(t-69.5)/3.85,1.05 if close else y-.25*sm(69.8,71.0,t),g,.010*np.sin((t-71.05)*2*np.pi*2.6)*np.exp(-max(t-71.05,0)*2.0)*(t>71.05),.50,0.,1.,.42]
    close=t>=99.28; return [t,-19.5+8.7*sm(99.0,101.95,t)**1.2 if close else -29+2.*sm(97.6,99.6,t),-.50 if close else y-.15*sm(97.7,99.5,t),.55+.03*np.sin((t-97.85)*2*np.pi*.35),0.,.40-.16*sm(99.6,101.5,t),0.,1.,.42]
if __name__=='__main__':
    st=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None; w=int(sys.argv[sys.argv.index('--w')+1]) if '--w' in sys.argv else 1080; h=w*16//9
    for s in (SH if sys.argv[2]=='all' else sys.argv[2].split(',')):
        (a,b)=SH[s][0]; F=clip(s,0); F2=None
        if s=='s14': keep=SH[s]; SH[s]=SECOND; F2=clip(s,0); SH[s]=keep
        TT=[t for t in st if a<=t<b] if st else np.arange(int(round(a*FPS)),int(round(b*FPS))+1)/FPS
        if len(TT)==0: continue
        p=subprocess.Popen([f'{W0}/drop',str(w),str(h),'4'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        out=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-']+([f'{W0}/dr_{s}_%02d.jpg'] if st else ['-c:v','libx264','-preset','veryfast','-crf','11','-g','15','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/{s}.mp4']); q=subprocess.Popen(out,stdin=p.stdout)
        for t in TT:
            _,x,f=F[min(int((t-a)*24+1e-6),len(F)-1)]; x=int(round(x)); im=cv2.resize(f[:,x:x+608],(540,960),interpolation=cv2.INTER_AREA)[:,:,::-1]
            bg=cv2.GaussianBlur(cv2.resize(im,(135,240),interpolation=cv2.INTER_AREA),(0,0),15).astype(np.float32); g=np.linspace(0,1,135)[None,:,None]; bg=bg*(1-g)*np.float32([1.12,1.0,.84])+bg*g*np.float32([.72,.82,.96])
            rs=np.random.default_rng(8)                             # far lamps, out of focus, drifting slowly
            for i in range(13):
                cx,cy,r=rs.uniform(0,135)+(t-a)*rs.uniform(-1.2,1.2),rs.uniform(25,190),rs.uniform(7,13); y_,x_=np.mgrid[0:240,0:135]; m=np.clip((r-np.hypot(x_-cx,y_-cy))/2.2,0,1)[...,None]; bg+=m*np.float32([60,44,26] if i%3 else [26,42,54])*rs.uniform(.5,1.1)
            q_=params(s,t)
            tail=b''
            if F2: _,x2,f2=F2[min(int((t-a)*24+1e-6),len(F2)-1)]; x2=int(round(x2)); im2=cv2.resize(f2[:,x2:x2+608],(540,960),interpolation=cv2.INTER_AREA)[:,:,::-1]; head=np.array(q_[0],np.float32).tobytes(); tail=np.array(q_[1],np.float32).tobytes()+np.ascontiguousarray(im2).tobytes()
            else: head=np.array(q_+[0]*3,np.float32).tobytes()
            p.stdin.write(head+np.ascontiguousarray(im).tobytes()+np.clip(bg,0,255).astype(np.uint8).tobytes()+tail)
        p.stdin.close(); q.wait(); p.wait(); print(s,len(TT),p.returncode,flush=True)
