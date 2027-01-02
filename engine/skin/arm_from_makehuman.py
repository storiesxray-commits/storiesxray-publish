"""Cut the arm out of the MakeHuman base mesh (CC0), young and old shapes, smooth it (Catmull-Clark) and save npz. Forearm along +x, skin side to camera +z; metres."""
import numpy as np,gzip
M='/home/claude/w81/mh/mpfb/src/mpfb/data/'
V=[];F=[];g=''
for l in open(M+'3dobjs/base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': V.append([float(x) for x in p[1:4]])
    elif p[0] in 'go': g=p[1]
    elif p[0]=='f' and g=='body': F.append([int(x.split('/')[0])-1 for x in p[1:]])
V=np.array(V); F=np.array(F)
def tgt(n,w):
    D=np.zeros_like(V)
    for l in gzip.open(M+'targets/macrodetails/'+n+'.target.gz','rt'):
        p=l.split()
        if len(p)==4 and p[0][0]!='#': D[int(p[0])]=[float(x) for x in p[1:]]
    return D*w
Y=V+tgt('universal-male-young-averagemuscle-averageweight',1)+tgt('caucasian-male-young',1); O=V+tgt('universal-male-old-averagemuscle-averageweight',.85)+tgt('universal-male-old-minmuscle-averageweight',.15)+tgt('caucasian-male-old',1)
keep=(V[F][:,:,0]>2.05).all(1)&(V[F][:,:,1]>0).all(1); F=F[keep]; ix=np.unique(F); mp=-np.ones(len(V),int); mp[ix]=np.arange(len(ix)); F=mp[F]; S=[Y[ix],O[ix]]
def cc(Vs,F):                                                         # Catmull-Clark on quads
    n=len(Vs[0]); E=np.sort(np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2),1); U,inv,cnt=np.unique(E,axis=0,return_inverse=True,return_counts=True); inv=inv.reshape(-1); m=len(F); fe=inv.reshape(m,4); out=[]
    for V in Vs:
        fp=V[F].mean(1); em=V[U].mean(1); sf=np.zeros((len(U),3)); np.add.at(sf,inv,np.repeat(fp,4,0)); b=cnt==1; ep=np.where(b[:,None],em,(V[U].sum(1)+sf)/4)
        q=np.zeros((n,3)); k=np.zeros(n); np.add.at(q,F.ravel(),np.repeat(fp,4,0)); np.add.at(k,F.ravel(),1); r=np.zeros((n,3)); kr=np.zeros(n); np.add.at(r,U.ravel(),np.repeat(em,2,0)); np.add.at(kr,U.ravel(),1); q/=k[:,None]; r/=kr[:,None]
        vp=(q+2*r+(kr[:,None]-3)*V)/kr[:,None]; bv=np.zeros(n,bool); bv[U[b].ravel()]=True; rb=np.zeros((n,3)); np.add.at(rb,U[b].ravel(),np.repeat(em[b],2,0)); vp[bv]=(V[bv]*2+rb[bv])/4; out.append(np.vstack([vp,ep,fp]))
    e=fe+n; f=np.arange(m)+n+len(U); G=np.concatenate([np.stack([F[:,i],e[:,i],f,e[:,i-1]],1) for i in range(4)]); return out,G
for _ in range(4): S,F=cc(S,F)
Y,O=S; el=Y[(Y[:,0]>3.05)&(Y[:,0]<3.35)].mean(0); wr=Y[(Y[:,0]>4.0)&(Y[:,0]<4.2)].mean(0); ha=Y[Y[:,0]>4.55].mean(0); print('elbow',el,'wrist',wr,'hand',ha)
ax=wr-el; ax/=np.linalg.norm(ax); H=Y[Y[:,0]>4.3]; C=H-H.mean(0); w,U=np.linalg.eigh(C.T@C); nrm=U[:,0]; nrm-=ax*(nrm@ax); nrm/=np.linalg.norm(nrm); print('palm normal',nrm); nrm*=np.sign(nrm[1]); y=np.cross(nrm,ax); R=np.stack([ax,y,nrm])
S=[((X-el)@R.T)*.1 for X in S]; T=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]); print(len(S[0]),len(T),S[0].min(0),S[0].max(0),np.abs(S[1]-S[0]).max())
np.savez('/home/claude/w81/arm.npz',young=S[0].astype(np.float32),old=S[1].astype(np.float32),F=T.astype(np.int32))
