"""Six MONTHS? a tear-off calendar on her wall: six sheets go, one after another. cal.py still <t..> | run"""
import sys,cv2,math,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920;ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1));r=np.random.default_rng(4)
CW,CH=720,860;Fs=lambda f,s:ImageFont.truetype(f,s)
import glob
SER=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if p.endswith('LiberationSerif-Bold.ttf') or p.endswith('DejaVuSerif-Bold.ttf')][0];SAN=[p for p in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'LiberationSans-Regular' in p or 'DejaVuSans.ttf' in p][0]
M=['MARCH','APRIL','MAY','JUNE','JULY','AUGUST','SEPTEMBER'];D0=[0,3,5,1,3,6,2];DN=[31,30,31,30,31,31,30]
fib=np.zeros((CH,CW),'f4')
for q,a in((90,.5),(22,.3),(5,.2)):fib+=a*cv2.resize(r.uniform(-1,1,(CH//q+2,CW//q+2)).astype('f4'),(CW,CH),interpolation=cv2.INTER_CUBIC)
def sheet(k):
    s=2;im=Image.new('RGB',(CW*s,CH*s),(244,238,224));d=ImageDraw.Draw(im);f=Fs(SER,104*s);n=M[k];w=d.textlength(n,font=f);d.text((CW*s/2-w/2,70*s),n,font=f,fill=(150,42,34));d.line((60*s,212*s,(CW-60)*s,212*s),fill=(60,54,48),width=3*s)
    g=Fs(SAN,24*s);cw=(CW-110)/7
    for j,t in enumerate('SMTWTFS'):w=d.textlength(t,font=g);d.text(((55+cw*(j+.5))*s-w/2,232*s),t,font=g,fill=(110,100,90))
    g=Fs(SER,46*s)
    for n in range(DN[k]):
        p=n+D0[k];x,y=p%7,p//7;t=str(n+1);w=d.textlength(t,font=g);d.text(((55+cw*(x+.5))*s-w/2,(286+y*92)*s),t,font=g,fill=(150,42,34) if x==0 else (46,42,38))
    a=np.asarray(im.resize((CW,CH),Image.LANCZOS))[...,::-1].astype('f4')/255;return a*(1+.035*fib[...,None])
SH=[sheet(k) for k in range(7)];X0,Y0=(W-CW)//2,520;TT=[54.72,54.98,55.24,55.50,55.74,55.96]   # six goodbyes
bg=cv2.imread('/tmp/w69/fr/s04/0004.jpg')[:700];bg=cv2.resize(bg,(W,H));bg=cv2.GaussianBlur(bg,(0,0),40).astype('f4')/255;wl=np.zeros((H,W),'f4')
for q,a in((160,.4),(30,.35),(7,.25)):wl+=a*cv2.resize(r.uniform(-1,1,(H//q+2,W//q+2)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
yy,xx=np.mgrid[0:H,0:W].astype('f4');LG=1.08*np.exp(-((xx-820)/760)**2-((yy-760)/900)**2)+.17;WARM=np.array([.62,.86,1.10],'f4');BG=np.array([.30,.355,.36],'f4')*(1+.05*wl[...,None])*(LG[...,None]*WARM)
def shadow(m,dx,dy,b):return cv2.GaussianBlur(np.roll(m,(dy,dx),(0,1)),(0,0),b)
def frame(t):
    o=BG.copy();k=sum(t>=q for q in TT);stack=np.zeros((H,W),'f4');stack[Y0-34:Y0+CH+10,X0-6:X0+CW+6]=1;o*=(1-.62*shadow(stack,-16,26,22))[...,None]
    e=(6-k)*2+3    # the block gets thinner
    for j in range(e,0,-1):o[Y0+CH-2:Y0+CH+j,X0+1:X0+CW-1]=np.array([.66,.76,.80])*(.72 if j%2 else .60)*LG[Y0+CH,X0+1:X0+CW-1,None]
    k0=min(k,6);o[Y0:Y0+CH,X0:X0+CW]=SH[k0]*(LG[Y0:Y0+CH,X0:X0+CW,None]*WARM*1.02)
    # sheets in the air
    for j,q in enumerate(TT):
        u=(t-q)/.62
        if not 0<=u<1:continue
        # peel from the bottom right, then up and away to the left
        n=44;c=ss(0,.42,u);fly=max(0,(u-.22)/.78);ang=-.20*fly-.9*fly*fly;px=-520*fly**1.7-60*fly;py=-1150*fly**1.5+90*fly;V=np.linspace(0,1,n+1);th=2.5*c*V**1.25*(1-.35*fly);dv=CH/n;Yc=np.concatenate([[0],np.cumsum(np.cos(th[:-1])*dv)]);Zc=np.concatenate([[0],np.cumsum(np.sin(th[:-1])*dv)]);f=2300.;ca,sa=math.cos(ang),math.sin(ang);L=np.zeros((H,W,3),'f4');A=np.zeros((H,W),'f4')
        P=[]
        for i in range(n+1):
            z=f/(f-Zc[i]);row=[]
            for x in(-CW/2,CW/2):
                x_=x*z;y_=(Yc[i]-CH/2)*z+CH/2;xr=x_*ca-(y_-0)*sa;yr=x_*sa+y_*ca;row.append((W/2+xr+px,Y0+yr+py))
            P.append(row)
        od=np.argsort((Zc[:-1]+Zc[1:])/2)
        for i in od:
            s0,s1=int(i*dv),int(min((i+1)*dv+1,CH));q4=np.float32([P[i][0],P[i][1],P[i+1][1],P[i+1][0]]);b0=q4.min(0)-2;b1=q4.max(0)+2;x0,y0=np.maximum(b0,0).astype(int);x1,y1=np.minimum(b1,[W,H]).astype(int)
            if x1<=x0 or y1<=y0:continue
            back=math.cos(th[i])<0;tx=(SH[j][s0:s1] if not back else np.full((s1-s0,CW,3),(.80,.88,.90),'f4')*(1+.03*fib[s0:s1,:,None]));shd=.52+.55*max(0,abs(math.cos(th[i]-.45)))
            G=cv2.getPerspectiveTransform(np.float32([[0,0],[CW,0],[CW,s1-s0],[0,s1-s0]]),q4-np.float32([x0,y0]));w=cv2.warpPerspective(tx*shd,G,(x1-x0,y1-y0),flags=1,borderMode=cv2.BORDER_REPLICATE);a=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillConvexPoly(a,np.int32((q4-np.float32([x0,y0]))*16),255,cv2.LINE_AA,4);a=(a/255.).astype('f4')[...,None];L[y0:y1,x0:x1]=L[y0:y1,x0:x1]*(1-a)+w*a;A[y0:y1,x0:x1]=np.maximum(A[y0:y1,x0:x1],a[...,0])
        A=cv2.GaussianBlur(A,(0,0),.8);d=18+90*c;o*=(1-.42*(1-fly*.6)*shadow(A,-int(d*.5),int(d*.8),10+d*.35))[...,None];lt=np.clip(LG*1.02,.35,1.7)[...,None]*WARM
        if fly>.05:mb=int(6+46*fly);K=np.zeros((mb,mb),'f4');cv2.line(K,(mb-1,mb-1),(int(mb*.45),0),1.,1);K/=K.sum();L=cv2.filter2D(L*A[...,None],-1,K);A=cv2.filter2D(A,-1,K);o=o*(1-A[...,None])+L*lt
        else:o=o*(1-A[...,None])+L*lt*A[...,None]
    # the metal strip that holds it
    y0,y1=Y0-40,Y0+22;gr=np.linspace(0,1,y1-y0)[:,None];m=(.34+.55*np.exp(-((gr-.32)/.16)**2)+.22*np.exp(-((gr-.85)/.08)**2))[...,None]*np.array([.42,.66,.86]);o[y0:y1,X0-14:X0+CW+14]=m*np.clip(LG[y0:y1,X0-14:X0+CW+14,None],.3,1.5)*.95
    z=1.0+.10*ss(54.2,57.3,t);sx,sy=4*math.sin(t*1.3),5*math.sin(t*1.7+1);o=cv2.warpAffine(o.astype('f4'),np.float32([[z,0,540*(1-z)+sx],[0,z,900*(1-z)+sy]]),(W,H),flags=1,borderMode=cv2.BORDER_REFLECT);q=np.random.default_rng(int(t*24));return (np.clip(o+cv2.resize(q.normal(0,1,(960,540)).astype('f4'),(W,H))[...,None]*.012,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='still':cv2.imwrite('/tmp/w69/Q.jpg',np.hstack([cv2.resize(frame(float(t)),(400,711),interpolation=cv2.INTER_AREA) for t in sys.argv[2].split(',')]))
    else:
        w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-crf','11','-preset','veryfast','-g','15','-bf','0','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','/tmp/w69/clips/cal.mp4'],stdin=subprocess.PIPE)
        for i in range(int(3.5*60)):w.stdin.write(frame(54.1+i/60).tobytes())
        w.stdin.close();w.wait();print('cal')
