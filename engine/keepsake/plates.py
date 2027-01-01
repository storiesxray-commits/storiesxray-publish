"""foregrounds of our own room to stand in front of the real takes: the torn photo on the table, and the two cups"""
import sys;sys.argv=['x']
import shots69 as Z,numpy as np,cv2
W,H=1080,1920
def plate(name,cam,cups,on,keep,a=1.6,b=.8):
    Z._S.clear();Z._TX.clear();m=Z.face(Z.F_('pm',lambda:Z.A('moon',cups)),on)(cam)
    for _ in range(3):m=Z.F_('pm',None)(cam)
    P,_=Z.F_('pm',None).center(cam,W,H);m=np.asarray(m)
    Z._TX.clear();l=Z.face(Z.F_('pl',lambda:Z.A('lamp',cups)),on)(cam)
    for _ in range(3):l=Z.F_('pl',None)(cam)
    c=Z.tone(Z.bloom(m*a+np.asarray(l)*b,.05),1.12);k=cv2.GaussianBlur(keep(P).astype('f4'),(0,0),1.2);o=np.dstack([(np.clip(c,0,1)*255)[...,::-1],k*255]).astype(np.uint8);cv2.imwrite(name,o);return np.vstack([cv2.resize((o[...,:3]*k[...,None]).astype(np.uint8),(432,768))])
k=sys.argv
o=[plate('fg_photo.png',((-.50,1.08,2.02),(-.385,.885,2.8),44),(),0.,lambda P:(P[...,2]<2.96)&(P[...,0]<-.215)|(P[...,1]<Z.RP[1]+.004)&(P[...,2]<2.96)),
   plate('fg_cups.png',((-.17,1.07,1.95),(-.17,.90,2.62),44),((-.255,2.61,.6),(-.075,2.60,2.5)),1.,lambda P:(P[...,2]<2.70))]
cv2.imwrite('Q.jpg',np.hstack(o))
