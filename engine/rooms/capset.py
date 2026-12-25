import json,re
tm=json.load(open('out/xr065-deja-vu-layout/timing.json'))
n=lambda w:re.sub(r'[.,!?…:"]','',w.lower())
W={(S['i'],n(w['w']),sum(n(q['w'])==n(w['w']) for q in S['words'][:j])):w['s'] for S in tm['sentences'] for j,w in enumerate(S['words'])}
L=[(4,'that',0),(10,'both',0),(11,'a',0),(13,'more',0),(15,'of',0),(17,'what',0),(19,'a',0),(21,'really',0),(23,'if',0),(24,'see',0),(27,'they',0),(28,'what',0)]
sp=[round(W[k]-.02,2) for k in L];print(','.join(map(str,sp)))
p='videos/xr065-deja-vu-layout/hyperframes/index.html';s=open(p).read()
s=s.replace('chars: 24, lockPos','chars: 24, words: 5, split: '+json.dumps(sp)+', lockPos').replace('pos: (t) => (TOP.has(at(t)) ? "top" : "bottom")','pos: (t) => (TOP.has(at(t)) ? "top" : at(t) === "s29" ? 545 : "bottom")').replace("left:30px!important;width:1020px!important","left:50px!important;width:980px!important")
s=s.replace('DARKFOOT.has(id) ? .45 : 1','DARKFOOT.has(id) ? .45 : id === "s29" ? .25 : 1');open(p,'w').write(s)
