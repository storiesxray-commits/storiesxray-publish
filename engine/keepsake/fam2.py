import cv2,numpy as np,subprocess
exec(open('tears.py').read().split("L=[")[0])
A='/tmp/cv/boy-taking-a-photo-of-his-family-oxotjzin7c.mp4';B='/tmp/cv/boy-taking-pictures-of-his-family-gjjfceikvy.mp4'
def cut(p,t,x,y,w,h,hx,hy,r,i,sd):
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t+.02),'-i',p,'-frames:v','1','/tmp/cv/_f.png']);f=cv2.imread('/tmp/cv/_f.png');K=f.shape[1]/640
    c=f[int(y*K):int((y+h)*K),int(x*K):int((x+w)*K)];z=600/c.shape[1];c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);c=np.clip(c.astype('f4')*min(max(118/c.mean(),1),2.2),0,255).astype(np.uint8)
    cv2.imwrite(f'fw{i}.png',tear(c,(hx-x)*600/w,(hy-y)*600/w,r*600/w,sd))
cut(B,15/8*2,358,30,145,112,433,90,29,2,32);cut(A,17.708/8,330,40,190,140,488,99,31,3,33)
# the friends: no print on the trousers
K=1920/464.8;f=cv2.imread('/tmp/cv/fam_k1.png');x,y,w,h=150,55,290,128;c=f[int(y*K):int((y+h)*K),int(x*K):min(int((x+w)*K),1920)];z=600/c.shape[1];c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_AREA);c=np.clip(c.astype('f4')*min(max(118/c.mean(),1),2.4),0,255).astype(np.uint8);cv2.imwrite('fw13.png',tear(c,(297*K-int(x*K))*z,(95*K-int(y*K))*z,24*K*z,43))
cv2.imwrite('A.jpg',np.hstack([cv2.resize(cv2.imread(f'fw{i}.png'),(600,420)) for i in(2,3,13)]))
