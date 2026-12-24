"""writes hyperframes/index.html + out/<id>/shots.json from plates.json, copies the plates (/tmp/fl worlds, /tmp/p61 real takes) re-encoded with short GOPs"""
import json,os,subprocess,sys
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); ID='xr061-piece-of-you'; V=f'{R}/videos/{ID}'; END=115.8; P=json.load(open(f'{V}/plates.json')); T=[p[1] for p in P]+[END]; miss=[]
for (n,t,f),e in zip(P,T[1:]):
    src=f'/tmp/p61/{f}.mp4' if f.startswith('v_') else f'/tmp/fl/{f}.mp4'; dst=f'{V}/hyperframes/{n}.mp4'
    if not os.path.exists(src): miss.append(n); continue
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
    if d<e-t-.02: print('SHORT',n,d,'needs',round(e-t,2))
    if not os.path.exists(dst) or os.path.getmtime(dst)<os.path.getmtime(src): subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-t',str(round(e-t+.05,3)),'-c','copy','-movflags','+faststart',dst],check=True)
print('missing',miss)
vids='\n'.join(f'      <video id="v{n}" class="clip" data-start="{t}" data-duration="{round(e-t,3)}" data-track-index="0" src="assets/{n}.mp4" muted playsinline></video>' for (n,t,f),e in zip(P,T[1:]) if n not in miss)
html=open(f'{V}/index.tpl.html').read().replace('{{VIDEOS}}',vids).replace('{{END}}',str(END)); open(f'{V}/hyperframes/index.html','w').write(html)
os.makedirs(f'{R}/out/{ID}',exist_ok=True); S=[{'id':n,'start':t,'end':e} for (n,t,f),e in zip(P,T[1:])]; json.dump(S,open(f'{R}/out/{ID}/shots.json','w'),indent=1); json.dump(S,open(f'{V}/hyperframes/shots.json','w'),indent=1)
