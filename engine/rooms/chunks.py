import json,re,sys
tm=json.load(open('out/xr065-deja-vu-layout/timing.json'));cuts=[s['start'] for s in json.load(open('videos/xr065-deja-vu-layout/hyperframes/shots.json'))]
chars,words=int(sys.argv[1]),int(sys.argv[2]);split=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 and sys.argv[3] else []
big={"skeleton"};show={'percent':'','27':'27%','17.':'17%','17':'17%'}
n=lambda w:re.sub(r'[.,!?…:"]','',w.lower())
for S in tm['sentences']:
    W=S['words']
    for i in range(1,len(W)):
        p,w=W[i-1],W[i]
        if w['s']>=0 and w['s']<p['e']<w['e']:w['s']=max(p['e']+.02,w['e']-.42)
    cur=[];out=[]
    def fl():
        global cur
        if cur:out.append((round(cur[0][1],2),' '.join(c[0] for c in cur),round(cur[-1][2],2)));cur=[]
    for w in W:
        d=show.get(w['w'],show.get(n(w['w']),w['w']))
        if d=='':continue
        b=n(d) in big;l=len(' '.join(c[0] for c in cur))+len(d)
        if cur and (any(k>cur[-1][1] and k<=w['s']+.05 for k in split) or l>chars or len(cur)>=words or b or (words!=4 and any(k>cur[-1][1]+.05 and k<=w['s']+.15 for k in cuts))):fl()
        cur.append((d,w['s'],w['e']))
        if re.search(r'[.,!?]$',d) or b:fl()
    fl();print(S['i'],out)
