# real takes: 60 fps, printed words on the shirt removed, one grade
import cv2,numpy as np,subprocess,os
def mi(src,a,b,out):
    if not os.path.exists(out): subprocess.run(f"ffmpeg -y -loglevel error -ss {a} -to {b} -i raw/{src}.mp4 -vf minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1 -c:v libx264 -crf 8 -preset fast -an {out}",shell=True,check=True)
def rd(p):
    c=cv2.VideoCapture(p);F=[]
    while 1:
        ok,f=c.read()
        if not ok:return F
        F.append(f)
W='man-drinking-white-wine-2926';Fr='friends-talking-at-a-restaurant-8705'
mi(W,12.2,15.40,'w_sit.mp4');mi(W,.35,3.1,'w_raise.mp4');mi(W,3.0,8.7,'w_drink.mp4');mi(W,8.7,12.2,'w_down.mp4');mi(Fr,2.6,4.9,'f_smile.mp4');mi(Fr,8.2,12.0,'f_smile2.mp4')
for f in ('w_sit','w_raise','w_drink','w_down','f_smile','f_smile2'):
    F=rd(f+'.mp4');print(f,len(F));s=[cv2.resize(F[int(i)],(640,360)) for i in np.linspace(0,len(F)-1,6)];cv2.imwrite(f'st_{f}.jpg',np.vstack([np.hstack(s[:3]),np.hstack(s[3:])]))
