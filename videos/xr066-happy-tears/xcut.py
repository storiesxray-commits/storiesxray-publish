"""xr066 round 5, the film of 1/1/2027 (58.7 s). Film time in, one picture out. Two lines of the take are gone (script.json "drop"), so the sources sit at film time + a shift.
 0-4.205 sea A | 4.205-13.935 her answer, the X-ray (round 4, +5.615) | 13.935-19.40 sea E | 19.40-48.30 the experiment, the coffee (+9.151) | 48.30-54.20 sea D (the room stops on 'pause?') | 54.20-57.65 the hug | 57.65-59.0 sea C, still
python xcut.py <round 4 mp4> <dir with fA fE fC fD> <mix.wav> <out.mp4> [--still t,..]"""
import sys,os,json,subprocess,numpy as np,cv2
V4,WK,WAV,OUT=sys.argv[1:5]; HERE=os.path.dirname(os.path.abspath(__file__)); sv=sys.argv; sys.argv=['x',V4,V4,WK,'/none',WAV,OUT]
src_=open(HERE+'/xpatch5.py').read().replace("os.path.abspath(__file__)","HERE+'/x.py'"); exec(src_[:src_.index("C1,C4=")]); sys.argv=sv
S1,S2=5.615,9.151; END=json.load(open(R+'/out/xr066-happy-tears/timing.json'))['total']+.15
C4=cv2.VideoCapture(V4); pos=[None]
def src(i):
    if pos[0]!=i: C4.set(cv2.CAP_PROP_POS_FRAMES,i)
    pos[0]=i+1; return C4.read()[1]
def ft(w): return w                                                # words are already in film time
def capim(t,_c=capim):
    i=max([k for k,c in enumerate(CH) if c[0][1]-.05<=t],default=None)
    if i is None or t-CH[i][-1][1]>1.5: return None
    L=CH[i][-1][1]
    if 4.0<t<4.205 and c_first(i)>4.1 or 13.8<t<13.935 and c_first(i)>13.9: return None   # and never starts before it
    for cut in (4.205,13.935,19.40,48.30,54.20):
        if t>=cut>L: return None                                    # a caption ends with its shot
    return CAPT(i,t)
def c_first(i): return CH[i][0][1]
def CAPT(i,t):
    c=CH[i]; im=Image.new('RGBA',(W,240),(0,0,0,0)); d=ImageDraw.Draw(im); sp=20; lines=[[]]
    for w in c:
        if sum(F7.getlength(x[0])+sp for x in lines[-1])+F7.getlength(w[0])>960: lines.append([])
        lines[-1].append(w)
    for r,L in enumerate(lines):
        x=(W-sum((F7 if x[0].lower().strip('.,?!:') in KEY else F5).getlength(x[0])+sp for x in L)+sp)/2
        for w,ts in L:
            k=w.lower().strip('.,?!:') in KEY; f=F7 if k else F5; a=int(255*sm(ts-.08,ts+.08,t)) if ts>=0 else 255; d.text((x,20+r*88),w,font=f,fill=((134,232,219) if k else (255,255,255))+(a,),stroke_width=4,stroke_fill=(8,12,18,int(a*.75))); x+=f.getlength(w)+sp
    return np.array(im)
def sea(d,i,j,t):                                                   # i: number of the file, t: film time
    g=cv2.imread(f'{WK}/{d}/{i:05d}.jpg')
    if t<4.21:
        k=sm(2.6,2.75,t)*(1-sm(3.5,3.7,t)); g=cold(g,.8*k); g=pause(g,540,1180,104,sm(2.6,2.73,t)*(1-sm(3.38,3.5,t)))
        if t>=3.5: g=rew(g,540,1180,112,sm(3.5,3.6,t)*(1-sm(3.95,4.08,t)))
    elif 48<t<55: u=t+S2; g=pause(g,540,1180,104,sm(57.60,57.72,u)*(1-sm(58.25,58.6,u)))
    f=g.astype(np.float32)
    if capim(t) is not None and not 13.9<t<19.5: f=f*(1-(1-DK)*.6)
    return caps(np.uint8(np.clip(f*(1-(1-VG)*.6)+GR[(j//2)%9]*.8,0,255)),t,250 if 18.1<t<19.5 else 1330)   # 'Here's a clue.' sits where the next shot has it
E_=1e-6
def one(i):
    t=i/FPS
    if t<4.205-E_: return sea('fA',i,i,t)
    if t<13.935-E_: return src(round((t+S1)*FPS))
    if t<19.40-E_: return sea('fE',max(i,round(13.94*60)),i,t)
    if t<48.30-E_: return src(round((t+S2)*FPS))
    if t<54.20-E_: return sea('fD',round((t+S2)*FPS),i,t)
    if t<57.65-E_: return src(round((t+S2)*FPS))
    return sea('fC',min(round((t+S2)*FPS),4103),i,t)
def frame(i): return one(i)
if '--still' in sys.argv:
    for x in sys.argv[sys.argv.index('--still')+1].split(','): cv2.imwrite(f'{WK}/x_{float(x):06.2f}.jpg',frame(round(float(x)*60)),[1,93])
    sys.exit()
T0,T1=(0,END) if '--part' not in sv else map(float,sv[sv.index('--part')+1].split(','))
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-i',WAV,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','11','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i in range(int(END*FPS)): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait(); print('ok')
