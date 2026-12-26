import json,re
tm=json.load(open('out/xr065-deja-vu-layout/timing.json'))
n=lambda w:re.sub(r'[.,!?…:"]','',w.lower())
W={(S['i'],n(w['w']),sum(n(q['w'])==n(w['w']) for q in S['words'][:j])):w['s'] for S in tm['sentences'] for j,w in enumerate(S['words'])}
L=[(4,'that',0),(5,'what',0),(7,'an',0),(10,'both',0),(11,'a',0),(13,'more',0),(15,'part',0),(16,'the',0),(7,'a',0),(25,'this',0),(17,'what',0),(19,'a',0),(20,'before',0),(21,'really',0),(23,'if',0),(24,'see',0),(27,'they',0),(28,'what',0)]
sp=[round(W[k]-.02,2) for k in L];print(','.join(map(str,sp)))
p='videos/xr065-deja-vu-layout/hyperframes/index.html';s=open(p).read()
import re as _r;s=_r.sub(r'split: \[[^\]]*\]','split: '+json.dumps(sp),s)
s=s.replace('cuts: S.map((x) => x[1])','cuts: S.map((x) => x[1]).filter((x) => x > .1)').replace('big: ["KNOW", "skeleton."]','big: ["skeleton."]').replace('"before", "déjà"','"know", "before", "déjà"')
open(p,'w').write(s)
