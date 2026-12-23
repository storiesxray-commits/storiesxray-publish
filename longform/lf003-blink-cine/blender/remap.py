import pickle,os,sys,difflib
O=pickle.load(open('o.pkl','rb')); Q=pickle.load(open('n.pkl','rb')); go='go' in sys.argv
CH={'three','impact','clear','roof','fly','warriors','walk','london','wave','man','wide','feed','sick','river','log','logstill'}
key=lambda r:(r['n'],repr(sorted(r['k'].items())),repr(r['tx']),repr(r['jm']),repr(r['grp']),r['sp'],r['dur'],r['dis'],r['en']-r['st'])
used={}; bad=[]; j0=0
for q in Q:
    why=[]
    c=[o for o in O if key(o)==key(q)]
    c.sort(key=lambda o:abs((q['st']-o['st'])))
    p=Q[q['i']-1] if q['i'] else None
    if not c: why.append('changed')
    if q['n'] in CH: why.append('scene')
    if q['k'].get('r') in CH: why.append('refl')
    if q['dis'] and p and p['n'] in CH: why.append('prev')
    if any(x[0]=='card' for x in q['tx']): why.append('card')
    if q['jm']: why.append('blink')
    z=q['k'].get('z',1.); 
    for g in q['grp'][:-1]:
        kk=eval(g[2]); zz=max(kk.get('z',1.),1.004); m=.5-.5/zz
        if any(abs(v)>m+.002 for v in kk.get('p',(0,0))) and q['n'] in {'viking','giza','london','dino','street','warriors','temple','arctic','walk','sloth','log','fly','under','tennis','wave','monk','rain','fish','germs','plague','cell','impact','crash','moon','ice','molten','bed','tv','river'}: why.append('edge')
    if c and not why:
        o=c[0]; 
        if q['i'] and p is not None and q['dis'] and O[o['i']-1]['n']!=p['n']: why.append('prevname')
    if why: bad.append((q['i'],q['n'],round(q['st']/24,1),q['en']-q['st'],why))
    else: used[q['st']]=c[0]['st']
print(len(Q),'keep',len(used),'redo',len(bad),'frames',sum(b[3] for b in bad)); [print(b) for b in bad]
if go:
    os.rename('V','Vold'); os.mkdir('V')
    for a,b in used.items(): os.link(f'Vold/f{b:06d}.mp4',f'V/f{a:06d}.mp4')
