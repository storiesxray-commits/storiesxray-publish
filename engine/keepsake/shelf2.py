import cv2,numpy as np,subprocess
A='/tmp/cv/boy-taking-a-photo-of-his-family-oxotjzin7c.mp4';B='/tmp/cv/boy-taking-pictures-of-his-family-gjjfceikvy.mp4'
L=[('sd',A,17.708/8*1,(348,46,98,110)),('sg',A,0,(432,42,108,131)),('ss',B,15/8*6,(311,8,94,75)),('sf',B,15/8*2,(358,30,145,112))]
o=[]
for nm,p,t,(x,y,w,h) in L:
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t+.02}','-i',p,'-frames:v','1','/tmp/cv/_f.png']);f=cv2.imread('/tmp/cv/_f.png');K=f.shape[1]/640;print(nm,f.shape)
    c=f[int(y*K):int((y+h)*K),int(x*K):int((x+w)*K)];z=700/c.shape[1];c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);c=cv2.convertScaleAbs(c,alpha=min(max(125/c.mean(),1),2.));cv2.imwrite(nm+'.png',c);o.append(cv2.resize(c,(int(500*c.shape[1]/c.shape[0]),500)))
cv2.imwrite('Q.jpg',np.hstack(o))
