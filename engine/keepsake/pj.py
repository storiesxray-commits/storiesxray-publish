import join69 as Jn,shots69 as Z,numpy as np
sj=Jn.S_[np.argmin(np.linalg.norm(Jn.PP-Jn.JO,axis=1))]
A,B=[Jn.PP[np.argmin(abs(Jn.S_-g))] for g in(sj-.016,sj+.016)];Q=np.array(Jn.tr(np.stack([A,B])));print('world',Q, 'J',np.array(Z.RP)+[-.092,.040,.12])
for t in(90.5,92,93,94):print(t,[v.round(2).tolist() if hasattr(v,'round') else v for v in Jn.proj(Z.D3(t),Q,1080,1920)])
