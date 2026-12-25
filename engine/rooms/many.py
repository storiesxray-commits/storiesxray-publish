"""hundreds of small rooms, only their bones; one of them has the same bed"""
from xr import *
_s={}
def bx(a,b):
    P=[(a[0],a[1],a[2]),(b[0],a[1],a[2]),(b[0],a[1],b[2]),(a[0],a[1],b[2])];o=[]
    for i in range(4):p,q=P[i],P[(i+1)%4];o+=[(p,q),((p[0],b[1],p[2]),(q[0],b[1],q[2])),(p,(p[0],b[1],p[2]))]
    return o
def room(k,r):
    w,d,h=r.uniform(3.4,5),r.uniform(3.6,6),2.6;L=bx((-w/2,0,-d/2),(w/2,h,d/2))
    if k=='bed':w,d=4,4.6;L=bx((-2,0,-2.3),(2,h,2.3));L+=bx((-.9,.0,-.1),(.9,.5,2.1))+bx((-1.1,.0,2.1),(1.1,1.1,2.25))+bx((-.8,.5,1.5),(-.08,.65,2.05))+bx((.08,.5,1.5),(.8,.65,2.05))+bx((1.15,0,1.75),(1.55,.5,2.2))
    elif k==0:
        for i in range(3):
            for j in range(3):x,z=-1.3+i*1.3,-1.5+j*1.3;L+=bx((x-.35,.68,z-.25),(x+.35,.72,z+.25))
    elif k==1:
        for i in range(8):L+=bx((-.8,i*.3,-1.6+i*.38),(.8,i*.3+.02,-1.25+i*.38))
    elif k==2:L+=bx((-w/2,0,d/2-.6),(w/2,.9,d/2))+bx((-.8,.72,-.6),(.8,.76,.6))
    else:L+=bx((-w/2+.1,0,-1),(-w/2+.9,.8,1))+bx((w/2-.9,0,-1),(w/2-.1,.8,1))+bx((-.4,0,-.4),(.4,.4,.4))
    return L
def build():
    r=random.Random(12);V=[];F=[];n=0;S=Scene();C=[]
    def put(L,p,ry,s,rad):
        c,q=math.cos(ry),math.sin(ry);out=[]
        for a,b in L:
            g=lambda v:np.array([(v[0]*c+v[2]*q)*s+p[0],(v[1]-1.2)*s+p[1],(-v[0]*q+v[2]*c)*s+p[2]]);out.append((g(a),g(b)))
        v_=[];f_=[];k=0
        for a,b in out:
            d=b-a;d/=np.linalg.norm(d);u=np.cross(d,(.3,.9,.2));u/=np.linalg.norm(u);w_=np.cross(d,u)
            for e in(a,b):
                for i in range(4):an=i*math.pi/2;v_.append(e+(u*math.cos(an)+w_*math.sin(an))*rad)
            for i in range(4):j=(i+1)%4;f_+=[[k+i,k+j,k+4+i],[k+j,k+4+j,k+4+i]]
            k+=8
        return np.array(v_),np.array(f_)
    for i in range(-1,2):
        for j in range(-1,2):   # few places, each one easy to read
            if i==1 and j==1:continue
            if i==0 and j==0:continue
            v,f=put(room((i+1+(j+1)*3)%4,r),(i*6.4,j*6.0,32+r.uniform(-1,1)),r.uniform(-.45,.45),1.,.045);V.append(v);F.append(f+n);n+=len(v)
    S.add(mesh(np.concatenate(V),np.concatenate(F)));A=S.build()
    T_=Scene();v,f=put(room('bed',r),(6.4,6.0,32),.35,1.1,.06);T_.add(mesh(v,f));B=T_.build();M=Scene();v,f=put(room('bed',r),(0,0,5.0),.35,1.,.014);M.add(mesh(v,f));return A,B,M.build()
d_=lambda t,tm:ez(min(max((t-tm+.15)/.3,0),1))
def layer(t,D,tm,tc):
    if 's' not in _s:_s['s']=build()
    A,B,M=_s['s'];u=t/D;e=1-(1-u)**2.2;cam=((0,.9,-.6-7.5*e),(0,.0,24),56);x=lambda s,k:xray(s,cam,1080,1920,3,layers=14,fade=.012,pw=1.2,base=.10)*k
    sw=ez(min(max((t-tm+.5)/max(tc+.6-tm+.5,.3),0),1));Y,X_=np.mgrid[0:1920,0:1080];lx,ly=-250+1700*sw,1250-900*sw;sp=np.exp(-(((X_-lx)/300)**2+((Y-ly)/360)**2))
    fd=1-.75*ez(min(max((t-tc-.35)/.6,0),1));a=x(A,.55)*(.50+1.5*sp*(t>tm-.5))*min(1,t/.5);b=x(B,1.)*(.8+1.6*d_(t,tm))*fd;d=max(0,1-abs(lx-740)/330);g=x(M,.8)*(1.1-.45*e);v=a+b*(.75+1.8*d)+g
    return v+cv2.GaussianBlur(np.minimum(v,1.3),(0,0),8)*.5

def rooms():
    """three places as bones, one at a time: bed, tables, stairs"""
    if 'r' not in _s:
        o={}
        for n,k in(('bed','bed'),('a',0),('b',1)):
            S=Scene();P=room(k,random.Random(4));c,q=math.cos(.35),math.sin(.35);T=[]
            for a,b in P:
                g=lambda v:np.array([v[0]*c+v[2]*q,v[1],-v[0]*q+v[2]*c+5.0]);T.append((g(a),g(b)))
            for a,b in T:S.add(tube(tuple(a),tuple(b),.021))
            o[n]=S.build()
        _s['r']=o
    return _s['r']
