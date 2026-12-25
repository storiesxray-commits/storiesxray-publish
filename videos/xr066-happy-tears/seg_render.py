"""Captions + finish on the re-edited stretches of xr066, then splice them into the finished picture without touching the rest.
python seg_render.py <work> render <ids|all>   |   python seg_render.py <work> splice <v1.mp4> <mix.wav> <out.mp4>"""
import sys,os,re,json,shutil,subprocess
H0=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(H0+'/../..'); W0=os.path.abspath(sys.argv[1]); E=R+'/engine/hyperframes/'
SPAN=dict(A=(9.3,13.05),B=(23.15,27.95),C=(34.6,37.6),D1=(42.0,43.4),D2=(49.8,51.5),E=(67.1,69.5),F1=(75.0,77.65),F3=(92.7,97.72)); INNER=(11.12,24.45,26.05,36.2,95.2)
FOOT=dict(A='.8-.55*sm(12.3,13.0,t)',B='.8-.55*sm(27.1,27.9,t)',C='sm(34.7,35,t)*(1-sm(37.25,37.55,t))',D1='.5',D2='.5',E='.8-.55*sm(69.15,69.45,t)',F1='1',F3='.8-.55*sm(97,97.65,t)')
def comp(k):
    a,b=SPAN[k]; d=f'{W0}/hf_{k}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/assets/fonts'); s=open(H0+'/hyperframes/index.html').read(); D=round(b-a,3)
    cuts=[float(x) for x in re.findall(r'\["\w+", ([\d.]+), [\d.]+,',s[s.index('const S = ['):].split('\n')[0])]; cuts=sorted({c for c in cuts if c>0 and c not in INNER}|{89.68})
    i=s.index('const S = [['); j=s.index('\n',i); s=s[:i]+f'const S = [["{k}", {a}, {b}, 0]];'+s[j:]
    s=re.sub(r'cuts: \[.*?\]\.filter\(\(x\) => x > 0\)','cuts: '+json.dumps(cuts),s); s=re.sub(r'\s*<audio id="mix".*?</audio>','',s,flags=re.S)
    s=s.replace('data-duration="101.733"',f'data-duration="{D}"').replace('D = 101.733',f'D = {D}').replace('data-start="${a}"','data-start="0"').replace('(b - a + (S','(b - a + .02 + (S')
    s=s.replace('const q = S.find((x) => x[0] === id); return t','const q = S.find((x) => x[0] === id); return q && t')
    s=re.sub(r'\$\("foot"\)\.style\.opacity = .*?;\n',f'$("foot").style.opacity = {FOOT[k]};\n',s); s=s.replace('clock = { t: 0 }, gr = { k: 0 }',f'clock = {{ t: {a} }}, gr = {{ k: {a} }}').replace('{ t: D, duration',f'{{ t: {b}, duration').replace('{ k: D, duration',f'{{ k: {b}, duration').replace('X.tick(0)',f'X.tick({a})')
    open(d+'/index.html','w').write(s)
    for f in('lib.js','grain.png'): shutil.copy(E+f,d+'/assets/'+f)
    shutil.copy(E+'hyperframes.json',d); shutil.copy(R+'/node_modules/gsap/dist/gsap.min.js',d+'/assets/')
    for f in('SpaceGrotesk-500.ttf','SpaceGrotesk-700.ttf'): shutil.copy(R+'/assets/fonts/'+f,d+'/assets/fonts/')
    shutil.copy(f'{W0}/seg/{k}.mp4',f'{d}/assets/{k}.mp4'); tm=json.load(open(R+'/out/xr066-happy-tears/timing.json')); open(d+'/assets/timing.js','w').write('window.TIMING_FULL='+json.dumps(tm)+';window.TIMING={};window.SHOTS=[];'); json.dump(dict(id=k,name=k),open(d+'/meta.json','w'))
    subprocess.run([R+'/node_modules/.bin/hyperframes','render','-o',f'{W0}/fin_{k}.mp4','--fps','60','--crf','8'],cwd=d,env={**os.environ,'HYPERFRAMES_NO_TELEMETRY':'1'},stdout=open(f'{W0}/hf_{k}.log','w'),stderr=subprocess.STDOUT); print(k,os.path.exists(f'{W0}/fin_{k}.mp4'),flush=True)
def splice(v1,mix,out):
    """key frames of v1 are the seams: whole untouched GOPs are copied bit by bit, the others are encoded once"""
    q=lambda *c: subprocess.check_output(c).decode(); pk=[l.split(',') for l in q('ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time,flags','-of','csv=p=0',v1).split()]; key=[i for i,p in enumerate(pk) if 'K' in p[1]]; n=len(pk); key.append(n)
    rng={k:(int(round(a*60)),int(round(b*60))) for k,(a,b) in SPAN.items()}; rng['O']=(0,136); g=[]                      # O = the corrected opening
    for i in range(len(key)-1):
        a,b=key[i],key[i+1]; t=any(x<b and y>a for x,y in rng.values()); g.append([a,b,t]) if not g or g[-1][2]!=t else g[-1].__setitem__(1,b)
    parts=[]; T=f'{W0}/sp'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); subprocess.run(['ffmpeg','-v','error','-y','-i',v1,'-map','0:v','-c','copy','-bsf:v','h264_mp4toannexb',T+'/v1.h264'],check=True)
    raw=open(T+'/v1.h264','rb').read(); cutp=[m.start() for m in re.finditer(b'\x00\x00\x00\x01\x67',raw)]; assert len(cutp)==len(key)-1,(len(cutp),len(key)-1); cutp.append(len(raw)); pos=dict(zip(key,cutp))
    enc='-c:v libx264 -preset medium -profile:v high -b:v 11500k -maxrate 12M -bufsize 24M -bf 0 -g 30 -flags +cgop -x264-params aq-mode=3:deblock=-1,-1 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 60'.split()
    for a,b,t in g:
        f=f'{T}/{a:05d}.h264'
        if not t: open(f,'wb').write(raw[pos[a]:pos[b]])
        else:
            hit=[(k,*r) for k,r in rng.items() if r[0]<b and r[1]>a]; inp=['-ss',f'{max(0,a/60-.004):.4f}','-i',v1]; fc=f'[0:v]trim=end_frame={b-a},setpts=N/60/TB,fps=60[v0];'
            for i,(k,x,y) in enumerate(hit): inp+=['-i',f'{W0}/'+('open_raw' if k=='O' else f'fin_{k}')+'.mp4']; fc+=f"[{i+1}:v]trim=end_frame={y-x},setpts=(N+{x-a})/60/TB,format=yuv420p[s{i}];[v{i}][s{i}]overlay=eof_action=pass:enable='between(n,{x-a},{y-a-1})'[v{i+1}];"
            subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',fc.rstrip(';'),'-map',f'[v{len(hit)}]','-frames:v',str(b-a),*enc,f],check=True)
        parts.append(f)
    with open(T+'/all.h264','wb') as o: [o.write(open(f,'rb').read()) for f in parts]
    heads={raw[pos[key[0]]:pos[key[0]]+60][:45]}|{open(f,'rb').read(45) for f in parts}; print('different headers:',len(heads))
    subprocess.run(['ffmpeg','-v','error','-y','-r','60','-i',T+'/all.h264','-i',mix,'-map','0:v','-map','1:a','-c:v','copy','-af','alimiter=limit=0.7:attack=1:release=60:level=false','-c:a','aac','-b:a','128k','-ar','48000','-shortest','-movflags','+faststart','-use_editlist','0',out],check=True)
    print('copied',sum(b-a for a,b,t in g if not t),'encoded',sum(b-a for a,b,t in g if t),'frames of',n)
if __name__=='__main__':
    if sys.argv[2]=='render': [comp(k) for k in (SPAN if sys.argv[3]=='all' else sys.argv[3].split(','))]
    else: splice(*sys.argv[3:6])
