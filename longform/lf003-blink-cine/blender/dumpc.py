import sys,math,pickle,importlib
U=importlib.import_module(sys.argv[1]); N=int(round(U.TOTAL*24)); ST=[min(N,max(0,math.ceil(c[0]*24-1e-6))) for c in U.C]+[N]; ST[0]=0
R=[]
for i,(a,n,k) in enumerate(U.C):
    b=U.C[i+1][0] if i+1<len(U.C) else U.TOTAL; a0=ST[i]/24; b0=ST[i+1]/24
    kk={q:(round(v-a,3) if q=='bk' else v) for q,v in k.items() if q!='dur'}
    tx=[(x[0],round(x[1]-a,2) if x[1]>a0 else -9,round(x[2]-a,2) if x[2]<b0 else 99,repr(x[3])) for x in U.TX if x[2]>=a0-.02 and x[1]<=b0+.02]
    jm=[(round(U.e(c,s)-a,2),n_) for (c,s),(y,z,n_) in U.JUMP.items() if a0-2.2<U.e(c,s)<b0+.3]
    g=[j for j in range(len(U.C)) if U.GR[j]==U.GR[i]]
    grp=[(round(U.C[j][0]-a,2),U.C[j][1],repr({q:v for q,v in U.C[j][2].items() if q not in('dur','bk')})) for j in g]+[round((U.C[g[-1]+1][0] if g[-1]+1<len(U.C) else U.TOTAL)-a,2)]
    sp=round(U.speed(n),2) if n in U.ANIM and n not in U.LOOP and n not in U.ONCE else 0
    R.append(dict(i=i,st=ST[i],en=ST[i+1],n=n,k=kk,tx=tx,jm=jm,grp=grp,sp=sp,dur=round(b-a,3),dis=round(U.dis(i),2)))
pickle.dump(R,open(sys.argv[2],'wb'))
