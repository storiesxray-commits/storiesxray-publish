"""film pass, one file per shot; waits for the 3D renders it needs"""
import sys,os,subprocess,time,math,gc; sys.argv=['x']; sys.path.insert(0,'/tmp/b')
import full as U, film as F, cv2
cv2.setNumThreads(1)
N=int(round(U.TOTAL*24)); ST=[min(N,max(0,math.ceil(c[0]*24-1e-6))) for c in U.C]+[N]; ST[0]=0
NEED=dict(river=37,fly=29,warriors=37,walk=37,london=37,tennis=37,under=83,monk=37,rain=37,wave=37,fish=37,germs=37,plague=37,cell=37,impact=37,crash=37,moon=37,ice=37)
def ready(names):
    names={('impact' if q=='three' else q) for q in names}
    dn=open('/tmp/b/done_jobs4.txt').read()+(open('/tmp/b/done_jobs6.txt').read() if os.path.exists('/tmp/b/done_jobs6.txt') else '')
    j8=open('/tmp/b/done_jobs8.txt').read() if os.path.exists('/tmp/b/done_jobs8.txt') else ''
    if 'under' in names and len([q for q in os.listdir('/tmp/b/f/under_h') if len(q)==8] if os.path.isdir('/tmp/b/f/under_h') else [])<82: return False
    for n in names:
        if n in('sick','logstill','man','wide','feed') and f' {n}' not in j8.replace('s1.sick',' sick'): return False
        if n in NEED and len([q for q in os.listdir(f'/tmp/b/f/{n}') if len(q)==8] if os.path.isdir(f'/tmp/b/f/{n}') else [])<NEED[n]: return False
        if n=='zz' and f's3.cave 1600 {32 if n=="man" else 34} {n} {n}' not in dn: return False
        if n=='zz' and 's2.bath 1600 32' not in dn: return False
        if n=='zz' and 's4.fish 1600 24 fish' not in dn: return False
    return True
def need(c):
    s={c[1]}
    if c[2].get('r'): s.add(c[2]['r'])
    if c[1]=='split': s.add('arctic')
    return s
def trim():
    ks=[k for k,v in F._p.items() if isinstance(v,F.Plate) and k not in('bed','tv')]
    if len(ks)>5: [F._p.pop(k) for k in ks+[q for q in F._p if str(q).startswith('alv_')]]; F._p.pop('cnd',None); F._p.pop('manfix',None); F._t.clear(); gc.collect()
while True:
    left=0; did=0
    for i,c in enumerate(U.C):
        a,b=ST[i],ST[i+1]; p=f'/tmp/b/V/f{a:06d}.mp4'
        if b<=a or os.path.exists(p): continue
        left+=1
        if not ready(need(c)|(need(U.C[i-1]) if i else set())): continue
        lk=p+'.lock'
        try: os.close(os.open(lk,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-c:v','libx264','-crf','13','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',p+'.tmp.mp4'],stdin=subprocess.PIPE); t=time.time()
        for f in range(a,b): q.stdin.write(U.frame(f/24).tobytes())
        q.stdin.close(); assert q.wait()==0; os.rename(p+'.tmp.mp4',p); os.remove(lk); did+=1; trim(); print(i,c[1],b-a,round((time.time()-t)/(b-a),2),flush=True)
    if not left: print('ALLDONE'); break
    if not did: time.sleep(20)
