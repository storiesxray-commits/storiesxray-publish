"""After recut.py: puts the shots and times in hyperframes/index.html. Starts go 1 ms early so picture and caption shade change on the same frame."""
import json,re,os
V=os.path.dirname(os.path.abspath(__file__));S=json.load(open(V+'/hyperframes/shots.json'));T=json.load(open(V+'/../../out/xr071-heard-your-name/timing.json'));D=round(S[-1]['end'],3);p=V+'/hyperframes/index.html';h=open(p).read()
b=lambda t:round(max(0,t-.001),4);g=lambda i:next(s['start'] for s in S if s['id']==i)
h=re.sub(r'data-duration="[\d.]+"(?= data-width| data-track-index="2")',f'data-duration="{D}"',h);h=re.sub(r"D = [\d.]+",f"D = {D}",h)
h=re.sub(r"const S = \[\[.*\]\];","const S = "+json.dumps([[s['id'],b(s['start']),b(s['end']) if k<len(S)-1 else D,0] for k,s in enumerate(S)])+";",h)
c=g('s25');k=next(i for i,s in enumerate(T['sentences']) if s['text'].startswith('Your brain doesn'))
h=re.sub(r"TIMING_FULL\.sentences\[\d+\]\.words, k =.*",f"TIMING_FULL.sentences[{k}].words, k = w.findIndex((x) => x.w === 'And'); w[k].s = {c+.1:.2f}; w[k].e = {c+.18:.2f}; w[k + 1].s = Math.max(w[k + 1].s, {c+.2:.2f}); }}",h)
n=g('s28l');h=re.sub(r"\.concat\(\[[\d., ]+\]\)",f".concat([{n+3.45:.3f}, {n+6.4:.3f}])",h);open(p,'w').write(h);print(D)
