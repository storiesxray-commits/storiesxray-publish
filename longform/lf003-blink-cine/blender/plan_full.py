"""shot list of the film (technical sheet of every shot) for tools/cine"""
import sys,json,math,os; sys.argv=['x']; sys.path.insert(0,'/tmp/b')
import full as U, film as F
N=int(round(U.TOTAL*24)); ST=[min(N,max(0,math.ceil(c[0]*24-1e-6))) for c in U.C]+[N]; ST[0]=0
clean=lambda s:' '.join(w for w in s.split())
import re
WL=[]
for (c,s),(p,sp) in U.POS.items():
    for i,q in enumerate(U.TM[c][s-1]['words']):
        if not q['w'].startswith('['): WL.append((U.w(c,s,i),q['w']))
LID=[(b-.25,b+.30) for b in U.BLK]+[(U.MONT[0]-.2,U.MONT[0]+.35)]+[(U.e(*k)-.25,U.e(*k)+U.JD+.45) for k in U.JUMP]+[(c[2]['bk']-.1,c[2]['bk']+.4) for c in U.C if 'bk' in c[2]]+[(U.BT-.05,U.e(14,10)+.5)]+[(U.w(15,38)-.8,U.w(15,38)+.1)]
FULL={'river':37,'walk':37,'sloth':37,'warriors':37,'fly':30,'log':51,'street':49,'temple':42,'arctic':37,'viking':52,'giza':52,'dino':64,'london':37,'tennis':37,'under':44,'monk':37,'rain':37,'wave':37,'fish':37,'germs':37,'plague':37,'cell':37,'impact':37,'crash':37,'moon':37,'ice':37}
S=[]
for i,(a,n,k) in enumerate(U.C):
    if ST[i+1]<=ST[i]: continue
    d=U.dis(i); tr='blink' if U.isjump(a) else 'continuous' if U.GR[i]!=i else 'dissolve' if d else 'cut'; z=k.get('z',1.)
    q=dict(id=i,start_f=ST[i],end_f=ST[i+1],place=n,narration=' '.join(x for t,x in WL if a-.05<=t<U.C[i+1][0]-.05) if i+1<len(U.C) else '',purpose='silence before the answer' if n=='black' else 'reveal',lens_mm=U.LENS.get(n),framing=dict(zoom=round(z,2),centre=k.get('p',[0,0])),camera='slow push' if n not in U.ANIM else 'camera moves inside the 3D scene',curve='quintic ease between framings' if tr=='continuous' else 'constant slow drift',transition=tr,dissolve_f=int(math.ceil(d*24)),lids=[[int(x*24),int(y*24)] for x,y in LID if y>=a-1 and x<=(U.C[i+1][0] if i+1<len(U.C) else U.TOTAL)+1],title=[' '.join(p for p,_ in r[0]) if kd=='big' else ' '.join(r[:2]) for kd,x,y,r in U.TX if x<(U.C[i+1][0] if i+1<len(U.C) else U.TOTAL) and y>a],beat=bool(a in U.MONT or round(a,3) in U._bk or n in('black','eyeopen')))
    if n in('ice','icew','crack','cell'): q['region']='ice'
    if n in U.ANIM:
        if not k.get('still'): q['speed']=1. if n=='fly' or n in U.ONCE else U.LOOP.get(n) or U.speed(n)
        q['render']=dict(have=U.nfr(n) if U.nfr(n)>2 else 0,want=FULL[n])
        if n=='fly' and k.get('o',0)>0: q['restarts']=[]
    S.append(q)
T=[]
for kd,a,b,r in U.TX:
    if kd=='card': tx=' '.join(r[:2]); g=F.glyph(r[1],104,F.MINT); wd=g[1].shape[1]/1920; cy=r[2]; T.append(dict(t0=a,t1=b,text=r[1],box=[.5-wd/2,cy-.02,.5+wd/2,cy+.075],card=True))
    else: parts,cy,size=r; w_=sum(F.glyph(p,size,(255,255,255))[1].shape[1] for p,_ in parts)/1920; T.append(dict(t0=a,t1=b,text=' '.join(p for p,_ in parts),box=[.5-w_/2,cy-size/1080*.7,.5+w_/2,cy+size/1080*.7],card=False,beat=len(parts)==1 and len(parts[0][0])==1))
SN=[dict(t0=U.w(c,s),t1=U.e(c,s),words=re.sub(r'\[[^]]*\]','',U.SC[c][s-1][0]).strip(),who='you' if len(U.SC[c][s-1])>2 else 'narrator') for (c,s) in U.POS]
SC=[('bed','bed'),]
fn=lambda n,f,sec=0,*a:dict(name=n,fn=f,seconds=sec,args=list(a))
SCN=[fn('street','s1.street',4.),fn('foot','s1.foot'),fn('tennis','s1.tennis',3.,'1'),fn('sick','s1.sick'),fn('beak','s2.beak'),fn('trench','s2.trench'),fn('warriors','s2.warriors',3.),fn('monk','s2.monk',3.,'1'),fn('under','s2.under',3.6,'1'),fn('bath','s2.bath'),fn('temple','s2.temple',3.4),fn('pilate','s2.pilate'),fn('arctic','s3.arctic',3.),fn('walk','s3.plain',3.,'walk'),fn('sloth','s3.plain',3.,'sloth'),fn('wide','s3.cave',0,'wide'),fn('man','s3.cave',0,'man'),fn('feed','s3.cave',0,'feed'),fn('burrow','s4.burrow'),fn('fish','s4.fish',3.,'1'),fn('rain','s4.valley',3.,'rain','1'),fn('wave','s4.valley',3.,'wave','1'),fn('impact','s7.go',3.,'impact'),fn('crash','s7.go',3.,'crash'),fn('moon','s7.go',3.,'moon'),fn('ice','s7.go',3.,'ice'),fn('germs','s6.drift',3.,'s1.germs','.05'),fn('cell','s6.drift',3.,'s4.icefield','.02','0','cell'),fn('fly','s4.swamp',2.4,'fly'),fn('log','s4.swamp',4.2,'log'),fn('icew','s4.icefield',0,'wide'),fn('chest','s4.chest')]
src=json.load(open(f'{U.R}/longform/lf002-blink-back/sources.json')); CL=json.load(open(f'{U.R}/longform/lf003-blink-cine/claims.json')) if os.path.exists(f'{U.R}/longform/lf003-blink-cine/claims.json') else []
P=dict(film='lf003-blink-cine',fps=24,duration=U.TOTAL,shots=S,titles=T,sentences=SN,black_ok=[[U.e(*k)-.3,U.e(*k)+U.JD+.5] for k in U.JUMP]+[[b-.3,b+.35] for b in U.BLK]+[[U.BT-.1,U.e(14,10)+.6],[U.e(15,37)-.2,U.w(15,38)+.4],[U.e(15,43),U.TOTAL+1],[U.MONT[0]-.3,U.MONT[0]+.4]]+[[c[0]-.1,U.C[i+1][0]+.4] for i,c in enumerate(U.C[:-1]) if c[2].get('dark') or c[1] in('burst','three')],silence_ok=[[U.e(15,37),U.w(15,38)+.5],[U.e(15,43),U.TOTAL]],voice='/tmp/b/stem_voice.wav',bed='/tmp/b/stem_bed.wav',scenes=SCN,claims=CL,not_verifiable=['Nobody listened to the sound: only its levels, timing and words were measured','Real phone playback: checked at phone size on frames, not on a device'])
json.dump(P,open(f'{U.R}/longform/lf003-blink-cine/plan.json','w'),indent=1,ensure_ascii=False); print(len(S),'shots',len(T),'titles')
