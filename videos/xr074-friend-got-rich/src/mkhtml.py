import sys,json;sys.argv=['x','none']
from scenes import *
V='/home/claude/storiesxray-publish/videos/xr074-friend-got-rich/'
json.dump([{"id":n,"start":round(A[n][0],3)} for n in N],open(V+'hyperframes/shots.json','w'));json.dump({n:[round(x,3) for x in A[n]] for n in N},open('cuts.json','w'))
D=round(END+.12,3);S=json.dumps([[n,round(A[n][0],3),round(min(A[n][1],D),3)] for n in N]);p=V+'hyperframes/index.html';h=open(p).read()
i=h.index('const S = ');j=h.index('\n',i);h=h[:i]+'const S = '+S+';'+h[j:]
i=h.index('pos: (t)');j=h.index('\n',i);P_=dict(s20b=1400,s06=1440,s04=1392,s05=1400,s19=1392,s01=1425,s07=1400,p1=1412,p2=1400,p3=1400,s20=1400,s18=1400,s02=1410,s12=270,b1=270,b2=270,b3=270,q2=1400,s04b=1400,m2=1360,m5=1440,m6=1400,m7=1440,m8=1400,m9=1395,m10=1400,g1=1400,g2=246,g3=246,g4=1400,g5=236,g6=1410)
h=h[:i]+'pos: (t) => { const q = at(Math.max(0, t + .1))[0]; return ('+json.dumps(P_)+')[q] || "bottom"; },'+h[j:];open(p,'w').write(h)
