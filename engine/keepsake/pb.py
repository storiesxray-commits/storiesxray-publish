import sys;sys.argv=['x','none']
import living as L,numpy as np,math
ss=L.ss;Mw=np.array([[1.369,-.134,410.],[.134,1.369,-162.],[0,0,1.]]);o=[]
for t in np.arange(66.2,67.3,1/60):
    q=140+min(max((t-66.2)/(77.0-66.2),0),1)*126;i=min(int(round(q)),268);ear=L.SE[i];hc=ear+np.array([18,-62]);a=ss(66.5,67.9,t);s=.92+.95*a;tg=np.array([540-60*a,880-20*a]);p=np.array([1010,470])*(1-a)+hc*a;V=L.view(p,s,tg)@L.M0@np.array([[1,0,-L.X0],[0,1,0],[0,0,1.]])@Mw
    c=np.array([[0,0,1],[1000,0,1],[1000,885,1],[0,885,1.]]).T;x=V@c;o.append((x[:2]/x[2]).T)
np.save('pb.npy',np.array(o));print(o[0],o[33])
