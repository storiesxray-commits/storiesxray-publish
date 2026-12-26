import numpy as np
V=[];F=[];g=None;G={}
for l in open("base.obj"):
    p=l.split()
    if not p: continue
    if p[0]=="v": V.append([float(q) for q in p[1:4]])
    elif p[0]=="g": g=p[1]
    elif p[0]=="f": G.setdefault(g,[]).append([int(q.split("/")[0])-1 for q in p[1:]])
V=np.array(V)
def tg(n,k):
    for l in open(f"mh/{n}.target"):
        if l[0]=="#" or not l.strip(): continue
        p=l.split(); V[int(p[0])]+=k*np.array([float(q) for q in p[1:4]])
tg("caucasian-female-young",1); tg("eye-left-closure",1); tg("eye-right-closure",1)
B=[f for f in G["body"]]; E=[f for k in("helper-l-eye","helper-r-eye") for f in G[k]]
def crop(FF,y): return [f for f in FF if V[f][:,1].max()>y]
def cc(V,F):   # Catmull-Clark, quads
    F=np.array(F); fp=V[F].mean(1); e=np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2); es=np.sort(e,1); u,inv,ct=np.unique(es,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
    fi=np.repeat(np.arange(len(F)),4); s=np.zeros((len(u),3)); np.add.at(s,inv,fp[fi]); mid=V[u].mean(1); ep=np.where((ct==2)[:,None],(V[u].sum(1)+s)/4,mid)
    n=np.zeros(len(V)); np.add.at(n,F.ravel(),1); Q=np.zeros_like(V); np.add.at(Q,F.ravel(),np.repeat(fp,4,0)); R=np.zeros_like(V); ne=np.zeros(len(V))
    for k in(0,1): np.add.at(R,u[:,k],mid); np.add.at(ne,u[:,k],1)
    n_=np.maximum(n,1)[:,None]; NV=(Q/n_+2*R/np.maximum(ne,1)[:,None]+(n_-3)*V)/n_
    b=ct==1; bs=np.zeros_like(V); bn=np.zeros(len(V))
    for k in(0,1): np.add.at(bs,u[b][:,k],mid[b]); np.add.at(bn,u[b][:,k],1)
    m=bn>0; NV[m]=(bs[m]/bn[m][:,None]+V[m])/2
    a=len(V); c=a+len(F); E=inv.reshape(-1,4)+c; f0=np.arange(len(F))+a
    nf=np.concatenate([np.stack([F[:,i],E[:,i],f0,E[:,i-1]],1) for i in range(4)]); return np.concatenate([NV,fp,ep]),nf
hd=V[sorted({i for f in B for i in f})]; print("head top",hd[:,1].max(), "y range",hd[:,1].min()); 
T=[]
for FF,k in((crop(B,5.0),2),(E,2)):
    v,f=V,FF
    for _ in range(k): v,f=cc(v,f)
    f=np.array(f); T.append(np.concatenate([v[f[:,[0,1,2]]],v[f[:,[0,2,3]]]]))
print([len(t) for t in T]); T=np.concatenate(T).astype(np.float32); T.tofile("tri.f32"); 
P=T.reshape(-1,3); h=P[P[:,1]>7.2]; print("z,x at y"); 
for y in np.arange(5.2,8.6,.2):
    q=P[abs(P[:,1]-y)<.05]; q=q[abs(q[:,0])<1.6]; print(round(y,1),q[:,0].min().round(2),q[:,0].max().round(2),q[:,2].min().round(2),q[:,2].max().round(2)) if len(q) else 0
