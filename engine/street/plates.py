"""Shots of world A for xr064. python plates.py <work dir> <shot|all> [--stills t,t] [--half]. Clips graded for the night live in <work>/tex/<clip>/%04d.ppm (30 fps)"""
import sys,os,subprocess,numpy as np
from scipy.interpolate import PchipInterpolator as PI
W0=sys.argv[1]; which=sys.argv[2]; half='--half' in sys.argv; st=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None
PZ,CW,FH,B=43.,2.2,3.1,4.2; FAR=9
wz=lambda k,c:k*PZ+(c+.5)*CW; wy=lambda r:B+r*FH+1.57
sm=lambda a,b,t:(lambda u:u*u*u*(u*(u*6-15)+10))(np.clip((t-a)/(b-a),0,1))
MZ,MY=wz(1,7),wy(6); DZ,DY=wz(0,8),wy(7); LZ=wz(FAR-1,7)
class K:                                             # smooth camera through keys: (t, cam xyz, aim xyz, fov); C2-ish, no overshoot; x eased in log distance from the facade
    def __init__(s,*k): T=[a[0] for a in k]; s.c=PI(T,np.array([[np.log(max(-a[1][0],.3)),*a[1][1:],*a[2],a[3]] for a in k])); s.T=T
    def __call__(s,t): q=s.c(np.clip(t,s.T[0],s.T[-1])); return np.array([-np.exp(q[0]),q[1],q[2]]),q[3:6],q[6]
M1=K((-.4,(-2.75,MY+.10,MZ+.10),(0,MY+.10,MZ),.82),(0,(-2.95,MY+.10,MZ+.08),(0,MY+.12,MZ),.82),(1.1,(-4.6,MY+.05,MZ-.3),(0,MY+.2,MZ),.86),(2.35,(-15.,MY-1,MZ-5),(0,MY+1,MZ+1),.98),(3.05,(-22,MY-9,MZ-20),(-10,MY-1,MZ+22),1.04),(3.8,(-25,MY-17,MZ-30),(-26,MY-7,MZ+50),1.06))
M4=K((6.5,(-2.75,DY+.05,DZ),(0,DY+.1,DZ),.82),(8.5,(-3.3,DY+.05,DZ+.1),(0,DY+.1,DZ),.84),(9.5,(-9,DY,DZ+1.5),(0,DY+.6,DZ+.2),.95),(10.6,(-34,DY+6,DZ+6),(0,DY+9,DZ+1),1.05),(11.6,(-46,DY+6,DZ+15),(0,DY+10,DZ+9),1.06))
M7=K((13.1,(-40,68,MZ-17),(0,66,MZ),.92),(13.75,(-36,58,MZ-14),(0,54,MZ),.92),(14.5,(-22,MY+7,MZ-7),(0,MY+5,MZ),.9),(15.0,(-13,MY+1,MZ-3),(0,MY+.4,MZ),.88))
M8=K((14.8,(-3.7,MY+.05,MZ-.25),(0,MY+.12,MZ),.82),(16.3,(-2.85,MY+.08,MZ+.02),(0,MY+.12,MZ),.82),(16.9,(-3.3,MY+.08,MZ+.1),(0,MY+.12,MZ),.82),(17.4,(-7,MY+1,MZ),(0,MY+1.5,MZ),.9),(18.1,(-62,34,MZ-3),(0,40,MZ),1.0),(19.5,(-70,42,MZ-2),(0,42,MZ),1.0),(20.2,(-52,66,MZ+8),(-22,50,MZ+60),1.05),(21.4,(-40,86,MZ+150),(-31,40,MZ+300),1.05))
TK=31; TZ=TK*PZ+16.5
M10=K((21.3,(-88,38,TZ-46),(0,34,TZ-14),1.0),(22.3,(-70,34,TZ-26),(0,34,TZ-3),1.0),(23.3,(-34,56,TZ-9),(0,60,TZ),.98),(24.4,(-33,69,TZ-4),(0,72,TZ),.98),(25.3,(-29,72,TZ-1),(0,74,TZ),.98))
Z9=lambda k:k*PZ
M19=K((50.2,(-37,26,-40),(-36,24,60),1.02),(51.6,(-37,24,Z9(3)),(-35,24,Z9(6)),1.02),(52.6,(-34,24,Z9(6)),(-22,24,Z9(9)),1.02),(53.3,(-22,25,LZ-24),(-3,25,LZ+9),.98),(54.,(-9.5,MY-.2,LZ-5.5),(0,MY-.9,LZ+.7),.92),(55.6,(-5.8,MY-.2,LZ-1.8),(0,MY-1.0,LZ+.1),.90))
# on 'Until' (51.50) a new, high angle: the fog opens and the street ends at the sea
M19b=K((51.4,(-37,88,Z9(2.6)),(-34,52,Z9(6.2)),1.04),(52.2,(-35,80,Z9(4.6)),(-29,46,Z9(8.2)),1.04),(52.8,(-29,58,Z9(6.6)),(-15,37,Z9(8.8)),1.02),(53.35,(-19,32,LZ-20),(-2,27,LZ+5),.98),(54.,(-9.5,MY-.2,LZ-5.5),(0,MY-.9,LZ+.7),.92),(55.6,(-5.8,MY-.2,LZ-1.8),(0,MY-1.0,LZ+.1),.90))
M22=K((56.9,(-6.2,MY+.1,LZ-1.6),(0,MY+.2,LZ-.5),.90),(58.,(-3.3,MY+.1,LZ-.1),(0,MY+.12,LZ),.84))
arr=lambda i:21.55+1.75*(i/299.)**.85                      # arrival time of day i
NT={c:len(os.listdir(f"{W0}/tex/{c}")) for c in "md"}
def tex(clip,t): return f"{W0}/tex/{clip}/{min(NT[clip],max(1,int(round(t*30))+1)):04d}.ppm"
def frame(s,t):                                      # -> cam function, lens, mode, xray, cut, dawn, pulse, tex, texgain, far
    if s=='A1': return M1,.012 if t<1 else 0,0,0,0,0,0,tex('m',t),1.5,64,(1,6,7)
    if s=='A4': return M4,.010 if t<9 else 0,1,0,0,0,(t-9.9)*1.0 if t>9.9 else -9,tex('d',t-6.7),1.5,64,(0,7,8)
    if s=='A7': return M7,0,2,0,26-27*sm(13.45,14.75,t),0,0,tex('m',2.8),1.5,64,(1,6,7)
    if s=='A8': return M8,.010 if t<17 else 0,4 if t>17.95 else 0,96*sm(17.95,19.45,t),0,0,0,tex('m',t-14.9+2.9),1.5,31,(1,6,7)
    if s=='A10': return M10,0,3,0,sum(1 for i in range(300) if arr(i)<=t),0,0,'-',1,64,(TK,0,0)
    if s=='A19': return (M19b if t>=51.49 else M19),.02 if t>53.6 else 0,5,0,0,sm(51.45,52.9,t),0,tex('m',.3+(t-50.3)%2),1.0,FAR,(FAR-1,6,7)
    if s=='A22': return M22,.012,5,0,0,1,sm(57.05,57.3,t),tex('m',max(0,t-57.835+.001+0) if t>57.835 else 1.9-(57.835-t)*1.0),1.0,FAR,(FAR-1,6,7)
SPAN=dict(A1=(0,3.65),A4=(6.7,11.45),A7=(13.2,14.9),A8=(14.9,21.35),A10=(21.35,25.2),A19=(50.3,55.5),A22=(56.95,57.97))
def dist(cam,aim,k,r,c): return max(1.5,abs(cam[0]))
def sprites(t,path):
    def pos(i,t):
        k=1+i//10; rng=np.random.default_rng(i); a=np.array([-.5,wy(rng.integers(0,24)),wz(k,rng.integers(0,15))]); r,c=divmod(i,15); b=np.array([-.1,wy(r),wz(TK,c)]); t1=arr(i); t0=t1-.95-.25*rng.random(); u=np.clip((t-t0)/(t1-t0),0,1); e=u*u*(3-2*u); p=a+(b-a)*e; p[0]-=(14+16*rng.random())*np.sin(np.pi*e)**1.0; p[1]+=(12+22*rng.random())*np.sin(np.pi*e); return p,u
    with open(path,'w') as f:
        for i in range(300):
            p,u=pos(i,t-.004); q,_=pos(i,t+.012)
            if u<1: f.write(' '.join(f'{x:.3f}' for x in(*p,*q))+' 1.0\n')
def line(s,t,fps=30):
    cam,lens,mode,xr,cut,dawn,pul,tx,tg,far,(tk,tr,tc)=frame(s,t); c,a,f=cam(t); c1,_,_=cam(t+.5/fps); d=c1-c
    return ' '.join(f'{x:.5f}' for x in(t,*c,*a,f,lens,dist(c,a,tk,tr,tc),*d))+f' {mode} {xr:.3f} {cut:.3f} {dawn:.4f} {pul:.4f} {tx} {tk} {tr} {tc} {tg} {far}\n'
if __name__=='__main__':
    w,h,spp=(540,960,8) if half else (1080,1920,8); os.makedirs(f'{W0}/spr',exist_ok=True); env={**os.environ,'SPR':f'{W0}/spr'}
    cmd=[f'{W0}/street',str(w),str(h),str(spp),'1,6,7',*[f'{k},{r},{c}' for k,r,c in()]]
    for s in (SPAN if which=='all' else which.split(',')):
        a,b=SPAN[s]; T=[t for t in st if a<=t<b] if st else np.arange(int(round(a*30)),int(np.ceil(b*30))+1)/30
        if len(T)==0: continue
        if s=='A10': [sprites(t,f'{W0}/spr/sp_{int(round(t*30))}.txt') for t in T]
        L=''.join(line(s,t) for t in T); p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,env=env)
        out=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-']
        out+=[f'{W0}/st_{s}_%02d.jpg'] if st else ['-c:v','libx264','-preset','veryfast','-crf','11','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/{s}.mp4']
        q=subprocess.Popen(out,stdin=p.stdout); p.stdin.write(L.encode()); p.stdin.close(); q.wait(); p.wait(); print(s,len(T),p.returncode)
