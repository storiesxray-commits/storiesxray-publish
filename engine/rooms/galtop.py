"""the brick tour seen from above, without its ceiling: same camera as the garden, so the thread can stay still while one becomes the other"""
import inspect,props,shots,sys
from props import *
src=inspect.getsource(props.gallery);a=src.index("    for a,b in SEG:");b=src.index("    S.sky=");src=src[:a]+"    S.add(quad((6,-.03,6),(60,0,0),(0,0,-60),flat([.012,.016,.022],.9)))\n    for p,q,n in walls():\n        L=np.linalg.norm(q-p);b=q-n*.22;S.add(box((min(p[0],b[0]),2.60,min(p[1],b[1])),(max(p[0],b[0]),2.70,max(p[1],b[1])),flat([.30,.27,.22],.7)));S.add(box((min((p-n*.02)[0],b[0]),0,min((p-n*.02)[1],b[1])),(max((p-n*.02)[0],b[0]),2.60,max((p-n*.02)[1],b[1])),flat([.10,.05,.035],.8)))\n"+src[b:].replace("[.05,.05,.05]","[1.15,1.05,.92]")
ns=dict(vars(props));exec(src.replace("def gallery","def gt"),ns)
shots._S.clear();shots._S['galt']=ns['gt']();shots.EXP['galt']=.62
shots.R['CT']=('galt',shots.C2H,3.6,(1080,1920),dict(rng=(0,64)))
shots.run('CT',[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else None)
