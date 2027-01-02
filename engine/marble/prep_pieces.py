import numpy as np,trimesh,manifold3d as mf,sys
from scipy.ndimage import gaussian_filter
A='/home/claude/storiesxray-publish/engine/marble/a'; d=np.load(A+'/other.npz'); V,F=d['v'],d['f']
def man(v,f): return mf.Manifold(mf.Mesh(vert_properties=np.float32(v),tri_verts=np.uint32(f)))
import pymeshfix
q=pymeshfix.MeshFix(V.astype(float),F); q.repair(); v=q.points if hasattr(q,'points') else q.v; f=q.faces if hasattr(q,'faces') else q.f
M=man(v,f); print('status',M.status(),M.num_tri(),M.volume())
if M.volume()<0: M=man(v,f[:,::-1]); print(M.volume())
r=np.random.default_rng(4)
def half(p,n,amp=.022,N=90,S=1.6):                                    # a solid half space whose face is broken stone
    n=np.array(n,float); n/=np.linalg.norm(n); a=np.cross(n,[0,0,1.] if abs(n[2])<.9 else [1.,0,0]); a/=np.linalg.norm(a); b=np.cross(n,a); g=np.linspace(-S,S,N); X,Y=np.meshgrid(g,g); h=gaussian_filter(r.normal(size=(N,N)),3.)*6*amp+gaussian_filter(r.normal(size=(N,N)),1.)*1.1*amp
    top=np.array(p)+X[...,None]*a+Y[...,None]*b+h[...,None]*n; bot=np.array(p)+X[...,None]*a+Y[...,None]*b-2.5*n; P=np.concatenate([top.reshape(-1,3),bot.reshape(-1,3)]); i=np.arange(N*N).reshape(N,N); k=N*N; a_,b_,c_,d_=[x.ravel() for x in(i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1])]; T=[np.stack([a_,b_,c_],1),np.stack([a_,c_,d_],1),np.stack([a_,c_,b_],1)+k,np.stack([a_,d_,c_],1)+k]
    e=np.concatenate([i[0,:],i[1:,-1],i[-1,-2::-1],i[-2:0:-1,0]]); m=np.roll(e,-1); T+=[np.stack([m,e,e+k],1),np.stack([m,e+k,m+k],1)]; t=np.concatenate(T); H=man(P,t); 
    if H.volume()<0: H=man(P,t[:,::-1])
    return H
def parts(x): return [q for q in x.decompose()]
def save(x,n):
    m=x.to_mesh(); v=np.asarray(m.vert_properties)[:,:3]; f=np.asarray(m.tri_verts); np.savez_compressed(f'{A}/{n}.npz',v=np.round(v,4).astype(np.float32),f=f.astype(np.int32)); return v,f
SIDE=float(sys.argv[1]) if len(sys.argv)>1 else 1
# the arm side: everything beyond a diagonal from the shoulder to the hip
H=half((.075*SIDE,0,1.2),(1.0*SIDE,0,-.06),.014); H2=half((0,0,.74),(-.15*SIDE,0,1.)); H3=half((0,0,1.41),(-.25*SIDE,.1,1.),.010); arm=((M-H)-H2)^H3; body=M-arm; L=parts(arm); big=max(L,key=lambda x:x.volume()); B=parts(body); b0=max(B,key=lambda x:x.volume()); print('arm pieces',[round(x.volume()*1e3,2) for x in L],'body',[round(x.volume()*1e3,2) for x in B][:6]); save(b0,'other_body')
P=[big]
for p,n in(((.2*SIDE,0,1.22),(.2,.3,1)),((.2*SIDE,0,1.02),(-.3,.2,1)),((.2*SIDE,-.03,.9),(.5,1,.3)),((.24*SIDE,.0,1.1),(1,.2,.2)),((.2*SIDE,0,.83),(.1,-.4,1))):
    Q=[]; 
    for x in P: h=half(p,n,.016); Q+=[y for z in(x^h,x-h) for y in parts(z)]
    P=Q
P=sorted([x for x in P if x.volume()>1.2e-5],key=lambda x:-x.volume())[:14]; C=[]
for i,x in enumerate(P): v,f=save(x,f'piece{i:02d}'); C.append(v.mean(0)); print(i,round(x.volume()*1e3,3),v.mean(0).round(2),len(f))
np.save(A+'/pieces.npy',np.array(C))
