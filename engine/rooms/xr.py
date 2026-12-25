"""true X-ray passes of the two rooms (every surface the ray crosses adds its rim). grey PNG-quality jpg per frame"""
import rooms,shots
from rooms import *
from shots import K1,K2,K3,K4,TOP,DOLL,mix,ez
import PIL.Image as I,time,sys
def tube(a,b,r=.012):
    a,b=np.array(a,float),np.array(b,float);m=trimesh.creation.cylinder(radius=r,segment=[a,b],sections=10);return mesh(m.vertices,m.faces)
def edges(S,*a,**k):
    h=W/2;C=[(-h,0),(h,0),(h,D),(-h,D)]
    for i in range(4):
        p,q=C[i],C[(i+1)%4]
        for y in(0,HT):S.add(tube((p[0],y,p[1]),(q[0],y,q[1])))
        S.add(tube((p[0],0,p[1]),(p[0],HT,p[1])))
    for a,b in(((-.55,0,0),(-.55,2.1,0)),((.55,0,0),(.55,2.1,0)),((-.55,2.1,0),(.55,2.1,0))):S.add(tube(a,b))
def tedge(S,x,z,a):
    M=rig((x,0,z),a);R=lambda p:(M[:3,:3]@np.array(p,float))+M[:3,3];P_=[(-.93,-.42),(.93,-.42),(.93,.42),(-.93,.42)]
    for j in range(4):
        p,q=P_[j],P_[(j+1)%4]
        for y in(.02,.42,1.42):S.add(tube(R((p[0],y,p[1])),R((q[0],y,q[1])),.008))
        S.add(tube(R((p[0],0,p[1])),R((p[0],1.42,p[1])),.008))
def skel(which,part='all'):
    import lib,gc;lib.BONES[0]=True
    try:return _skel(which,part)
    finally:lib.BONES[0]=False;lib._c.clear();gc.collect()
def _skel(which,part='all'):
    """part: all | units (only the five) | shell"""
    o=rooms.shell;rooms.shell=edges;ob=Scene.build
    try:
        if which=='E':
            S=Scene();edges(S)
            if part=='grid':
                for k in range(-9,10):S.add(tube((k*1.1,0,-8),(k*1.1,0,18),.006));S.add(tube((-9.9,0,4.8+k*1.1),(9.9,0,4.8+k*1.1),.006))
            return S.build()
        if which=='T':   # one tank alone, with its fish bones
            S=Scene();x,z,a=UN[part];tank(S,x,z,a,part,1,True);tedge(S,x,z,a);S.glass=[]
            for k in range(3):
                v,f,uv=fishmesh(k%2);v=v*.24+[(-.5,.05,.5)[k],(1.15,.85,1.0)[k],0];M=rig((x,0,z),a);S.add(mesh((M[:3,:3]@v.T).T+M[:3,3],f))
            return S.build()
        if part=='room':  # everything but the five
            oc=rooms.couch;rooms.couch=lambda *a,**k:None
            try:return waiting()
            finally:rooms.couch=oc
        if which=='AB':
            S=Scene();edges(S)
            for i,(x,z,a) in enumerate(UN):couch(S,x,z,a);tedge(S,x,z,a)
            return S.build()
        if part=='units':
            S=Scene()
            for i,(x,z,a) in enumerate(UN):(couch(S,x,z,a) if which=='B' else tank(S,x,z,a,i,1,True))
            if which=='A':
                S.fish=Fish(S)
                for x,z,a in UN:tedge(S,x,z,a)
            S.glass=[];return S.build()
        S={'A':aquarium,'B':waiting}[which](**({'fish':True} if which=='A' else {}));return S
    finally:rooms.shell=o
def one(scn,parts,cam,W_=1080,H_=1920,spp=3,**k):return xray(scn,cam,W_,H_,spp,layers=12,**k)
if __name__=='__main__':
    o=[]
    for n,c in((('B','units'),K3(.0)),(('A','units'),K3(0)),(('B','all'),TOP(.5)),(('A','units'),TOP(.5)),(('E',),K3(.0))):
        S=skel(*n);t=time.time();x=xray(S,c,540,960,4,layers=12);print(n,time.time()-t);o.append(np.clip(x,0,1.5)/1.5)
    I.fromarray((np.concatenate(o,1)**.7*255).astype(np.uint8)).save('out/xr.png')
