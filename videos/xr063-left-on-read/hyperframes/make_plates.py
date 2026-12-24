"""s01-s02 of xr063: real hands put a real (green screen) phone on a desk, our chat on its screen. python3 make_plates.py <100080 4K mp4> <out dir>
Source: mixkit.co/free-stock-video/the-hands-place-a-mobile-phone-featuring-a-green-screen-100080/ (Mixkit Stock Video Free License). Do not commit the clip."""
import sys,os,cv2,numpy as np,subprocess; OUT=sys.argv[2] if len(sys.argv)>2 else '/tmp/pl'; sys.path.insert(0,'tools'); import screen as S
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; B='assets/fonts/SpaceGrotesk-700.ttf'; M5='assets/fonts/SpaceGrotesk-500.ttf'
ft=lambda p,s: ImageFont.truetype(p,s)
def ui(side='in',seen=0.0,dim=0.0):
    w,h=900,1900; im=Image.new('RGB',(w,h),(13,17,24)); d=ImageDraw.Draw(im)
    d.text((60,44),'11:42',font=ft(B,40),fill=(235,240,245)); d.rounded_rectangle((760,52,826,84),9,outline=(235,240,245),width=4); d.rectangle((768,60,804,76),fill=(235,240,245)); d.ellipse((434,40,466,72),fill=(0,0,0))
    d.ellipse((380,140,520,280),fill=(74,92,128)); d.text((450,210),'M' if side=='in' else 'S',font=ft(B,76),fill=(240,244,250),anchor='mm'); d.text((450,318),'Maya' if side=='in' else 'Sam',font=ft(M5,42),fill=(225,231,240),anchor='mm')
    d.line((0,372,w,372),fill=(34,41,54),width=3)
    for y,x0,x1,mine in ((430,60,470,0),(560,430,840,1),(690,60,560,0)): d.rounded_rectangle((x0,y,x1,y+96),46,fill=(38,46,60) if (mine==0)==(side=='in') or mine==0 else (30,74,74))
    for y,x0,x1 in ((466,104,420),(596,474,790),(726,104,510)): d.rounded_rectangle((x0,y,x1,y+24),12,fill=(86,97,116))
    f=ft(B,112); t='Are we\nokay?'; 
    if side=='in': d.rounded_rectangle((50,860,560,1170),70,fill=(56,66,86)); d.multiline_text((104,888),t,font=f,fill=(250,252,255),spacing=14)
    else: d.rounded_rectangle((340,860,850,1170),70,fill=(134,232,219)); d.multiline_text((394,888),t,font=f,fill=(10,30,32),spacing=14)
    d.rounded_rectangle((50,1730,850,1840),55,outline=(58,68,86),width=4); d.text((104,1785),'Message',font=ft(M5,44),fill=(104,116,136),anchor='lm')
    a=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR).astype(np.float32); return (a*(1-dim)).clip(0,255).astype(np.uint8)
def night(f,ex=.95):
    x=S.despill(f).astype(np.float32)/255; l=x@np.float32([.11,.59,.30]); x=x*.55+l[...,None]*.45; x=x**1.25*ex*np.float32([1.02,.97,1.0]); return x
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1/(1+np.exp(-((xx-250)+np.minimum(0,(yy-330))*.55)/75)))[...,None]*(np.exp(-(((xx-640)/760)**2+((yy-960)/1150)**2)**1.6)[...,None]*.9+.1)
if __name__=='__main__':
    cap=cv2.VideoCapture(''+(sys.argv[1] if len(sys.argv)>1 else '/tmp/st/hd/100080.mp4')+''); F=[cap.read()[1] for _ in range(112)]
    A0,A1=30,103; c=np.array([2150,995]); G=[]
    for i in range(A0,A1):
        u=(i-A0)/(A1-A0); sc=1.22+.10*u; M=cv2.getRotationMatrix2D((2150,995),62-1.2*u,sc); M[:,2]+=np.array([W/2,H/2-10])-c; G.append((M,cv2.warpAffine(F[i],M,(W,H),flags=cv2.INTER_AREA)))
    # one reference quad on the static phone, in source pixels; then per frame
    Mr,gr=G[-1]; ref=S.corners(S.green(gr)); inv=lambda M:cv2.invertAffineTransform(M); ap=lambda M,q:(np.array(q)@M[:,:2].T+M[:,2]).astype(np.float32); src=ap(inv(Mr),ref)
    Q=[None]*len(G); q=ref
    for j in range(len(G)-1,-1,-1):
        M,g=G[j]; guess=ap(M,src) if j==len(G)-1 else ap(M,Q[j+1]); q,ok=S.follow(S.green(g),guess,ap(M,src)); Q[j]=ap(inv(M),q); print(A0+j,round(ok,2),end=' ')
    Q=S.smooth(Q,.8); w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24000/1001','-i','-','-c:v','libx264','-crf','10','-pix_fmt','yuv420p',''+OUT+'/p1.mp4'],stdin=subprocess.PIPE)
    for j,(M,g) in enumerate(G):
        t=j/23.976; dim=float(np.clip((t-2.15)/.42,0,1))**1.5*.965; n=night(g)*vig; k=S.green(g); o=S.put((n*255).clip(0,255).astype(np.uint8),ap(M,Q[j]),ui('in',dim=dim),k,glow=.85,gain=1.06)
        w.stdin.write(o.tobytes()); 
        if j in(0,8,18,34,46,58,70): cv2.imwrite(OUT+f'/p1_{j:02d}.jpg',o)
    w.stdin.close(); w.wait()
