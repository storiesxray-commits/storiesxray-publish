"""LF003: closed captions (.srt from the real word times) + YouTube metadata with chapters from the real cut. Run after copying blender/ to /tmp/b."""
import sys, json, os; sys.argv=['x']; sys.path.insert(0,'/tmp/b'); import full as U
HERE=os.path.dirname(os.path.abspath(__file__)); R=U.R
ts=lambda x:f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(round(x%1*1000))%1000:03d}"
cues=[]
for (c,s),(p,sp) in U.POS.items():
    g=[]
    for i,q in enumerate(U.TM[c][s-1]['words']):
        if q['w'].startswith('['): continue
        st=U.w(c,s,i)+max(0,(q['e']-q['s'])/sp-.42-.045*len(q['w']))      # the aligner sometimes adds the pause before a word to the word
        g.append((q['w'],st,U.w(c,s,i)+(q['e']-q['s'])/sp)); n=len(' '.join(x[0] for x in g))
        if n>66 or (q['w'][-1] in '.?!' and n>34): cues.append(g); g=[]
    if g: cues.append(g)
L=[]
for i,g in enumerate(cues):
    a=g[0][1]; b=max(g[-1][2]+.25,a+.9); b=min(b,cues[i+1][0][1]-.02) if i+1<len(cues) else b; t=' '.join(x[0] for x in g)
    if len(t)>42: ws=t.split(); k=min(range(1,len(ws)),key=lambda k:abs(len(' '.join(ws[:k]))-len(t)/2)); t=' '.join(ws[:k])+'\n'+' '.join(ws[k:])
    L.append(f"{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n")
open(f'{HERE}/lf003.en.srt','w').write('\n'.join(L))
N=["1926: cars or shoes?","London, 1349","Who's on the beach?","Jerusalem, 2,000 years ago","The white pyramid","Ice age footprints","The people in the cave","66 million years: the last day","300 million years: find what's alive","700 million years: ice to the horizon","4.5 billion years: what's that in the sky?","13.8 billion years: the first light"]
mm=lambda x:f"{int(x)//60}:{int(x)%60:02d}"
chap='0:00 The rule\n'+'\n'.join(f"{mm(U.e(*k)+U.JD-.2)} {n}" for k,n in zip(U.JUMP,N))+f"\n{mm(U.w(15,33)-.1)} One blink left"
SRC=json.load(open(f'{R}/longform/lf002-blink-back/sources.json'))
SRCU=list(dict.fromkeys(c['source'] for c in json.load(open(f'{HERE}/claims.json'))))
desc=("Twelve places, twelve questions, and one rule: when your eyes close, you fall further back.\n\n"
"You start in your own bed, late at night, with an old TV hissing in the corner. A few blinks later you're standing in plague London, then on a beach with longships coming in, then next to the Great Pyramid when it was still white. After that there are no people left to ask for directions.\n\n"
"The places and the finds are real: the comb from the Viking graves, the footprints of someone carrying a toddler across the mud, the fish that died with glass in their gills. The pictures are our own 3D reconstructions, so faces, clothes and weather are our best guess. Where scientists still disagree, you'll hear it in the video.\n\n"
"Small print for the curious: birds are dinosaurs too, so when the voice says dinosaurs it means the big ones that didn't make it. The Moon drifts away about an inch and a half a year now; in the past that number was different. And our Earth from space shows today's coastlines, which were not the same 66 or 700 million years ago.\n\n"
"Keep score. Most people miss the one in the swamp.\n\n"
+chap+"\n\nWhere it comes from:\n"+'\n'.join(SRCU)+"\n\n#history #earth #science").replace("Keep score. Most people miss the one in the swamp.\n\n","Keep score as you go.\n\n")
meta=dict(id='lf003-blink-cine',format='longform',title='Every time you BLINK, you go further back in time',title_variants=['every blink takes you further back in time','12 blinks back to the beginning of time'],description=desc,
 tags=["going back in time","what was earth like millions of years ago","history of earth","time travel simulation","black death london 1349","viking combs","great pyramid white limestone","mammoths and pyramids","white sands footprints","shanidar neanderthal","day the dinosaurs died","arthropleura giant millipede","snowball earth","moon formation","cosmic microwave background tv static"],
 pinned_comment="How many did you get before the answer? Cars or shoes, the thing on the Viking's belt, the log, and the one hiding in the bedroom. Post your score, no cheating.",
 playlist='X-Ray Deep Dives',series='X-Ray Deep Dives',made_for_kids=False,altered_or_synthetic_realistic=False,language='en',chapters=chap,voice='xr10 (narrator) + xr2 (you), eleven_v3',render='Blender Cycles 3D + own film pass, 1920x1080, 24 fps',duration=U.TOTAL,
 human_angle="A guessing game played with your own eyelids: every stop asks one question, and the last answer has been on screen since the first minute.",sources=SRC,
 experiment=dict(brand_line='This is Stories X-Ray, where we X-ray everything. Even time.',brand_line_family='promesa',brand_position='mid',cta='none'),writing=dict(title_form='MAYÚSCULA',desc_form='reglas del juego + capítulos',desc_len='larga',pinned_type='reto'))
json.dump(meta,open(f'{HERE}/meta.json','w'),indent=2,ensure_ascii=False); print(chap); print(len(cues),'cues; description',len(desc))
