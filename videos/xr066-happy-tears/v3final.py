"""xr066 V3 FINAL: v3cut.py with the real worlds in it (xeye.py, xbed.py, xhang.py) at true 60 fps.  python v3final.py <work> <mix.wav> <out.mp4> [--stills t,..] [--part i n]"""
import sys,os,subprocess,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import v3cut as C, xeye as E
W0,WAV,OUT=sys.argv[1:4]; W,H=1080,1920; sm=C.sm; FPS=60; N=int(round(C.DUR*FPS)); DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gx,gy=None,None
def between(a,b,u,cache,key):                                      # a real in-between picture: both neighbours moved along the measured motion
    if u<.02: return a
    if u>.98: return b
    if cache.get('k')!=key:
        h,w=a.shape[:2]; s=540/min(h,w); q=lambda f: cv2.cvtColor(cv2.resize(f,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); p,r=q(a),q(b); up=lambda f: cv2.resize(cv2.GaussianBlur(f,(0,0),1.5),(w,h))/s; cache.update(k=key,f=up(DIS.calc(p,r,None)),b=up(DIS.calc(r,p,None)))
    h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); f,g=cache['f'],cache['b']; A=cv2.remap(a,x-f[...,0]*u,y-f[...,1]*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); B=cv2.remap(b,x-g[...,0]*(1-u),y-g[...,1]*(1-u),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); return cv2.addWeighted(A,1-u,B,u,0)
near=C.raw; FC={}; mem={}
def fr(k,i):
    m=mem.setdefault(k,{}); 
    if i not in m: m[i]=near(k,i/24.).copy(); [m.pop(j) for j in list(m) if abs(j-i)>2]
    return m[i]
def raw(k,t):
    x=max(0,t*24); i=int(x); 
    if REW[0]: return near(k,t)
    a=fr(k,i); b=fr(k,i+1); return between(a,b,x-i,FC.setdefault(k,{}),(k,i))
REW=[False]; C.raw=raw
def seq(d,e,t,first,last,c={}):
    x=min(max(t*30,first),last); i=int(x); j=min(i+1,last); m=c.setdefault(d,{})
    for q in (i,j):
        if q not in m: m[q]=cv2.imread(f'{W0}/{d}/{q:05d}.{e}',-1); [m.pop(z) for z in list(m) if abs(z-q)>2]
    if m[i] is None or m[j] is None: raise SystemExit(f'missing {d} {i}')
    return m[i],m[j],x-i,i
def xray(t):                                                       # her real smile, and inside it, the X-ray
    f=C.raw('m',1.0) if t>12.95 else C.raw('m',.62+(t-9.72)*.11764); cx,cy,z=E.photo(t); g=C.fit(f,cx,cy,z,C.lut(1.25)).astype(np.float32); a,b,u,i=seq('xf','png',t,382,586); x=between(a,b,u,FC.setdefault('xf',{}),i); x=cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    y=g.mean(2,keepdims=True); und=(g*.42+y*np.float32([.66,.62,.38])*.58)*.92*E.back(t); o=255-(255-und)*(255-x)/255
    line=-200+2300*sm(12.98,13.85,t); m=1/(1+np.exp(np.clip((C.YY-line)/14,-30,30)))[...,None]; o=g*(1-m)+o*m; q=t>12.98 and line<2050
    if q: d=np.abs(C.YY-line); o=o+((np.exp(-(d/2.6)**2)*1.0+np.exp(-(d/42)**2)*.32)[...,None]*np.float32([219,232,134]))
    e=sm(19.30,19.55,t); return np.uint8(np.clip(o*(1-0*e),0,255))
def table(t):
    a,b,u,i=seq('xb','jpg',t,816,1661); g=between(a,b,u,FC.setdefault('xb',{}),i); g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4); q=cv2.GaussianBlur(g,(0,0),1.6); return cv2.addWeighted(g,1.35,q,-.35,0)
C.xray,C.table=xray,table; C.hearts=lambda img,*a,**k: img
def frame(t):
    REW[0]=3.5<=t<4.25; g=C.frame(t)
    if t>=63.35:
        a,b,u,i=seq('xh','png',t,1901,2035); A=a if u<.5 else b; q=cv2.resize(A,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); al=q[...,3:]/255; k=.74-.0*t; g=np.uint8(np.clip(g*(1-al)+q[...,:3]*k,0,255))
        if t<65.6: g=C.icon(g,'pause',540,330,92,sm(63.35,63.55,t)*(1-sm(65.3,65.55,t)))
    return g
VG=C.VG; GR=[C.rng.normal(0,2.2,(H,W,1)).astype(np.float32) for _ in range(9)]
fin=lambda t,i: C.caps(np.uint8(np.clip(frame(t)*VG+GR[(i//2)%9],0,255)),t)
if __name__=='__main__':
    if '--stills' in sys.argv:
        for x in sys.argv[sys.argv.index('--stills')+1].split(','): cv2.imwrite(f'{W0}/fs_{float(x):06.2f}.jpg',fin(float(x),0),[1,93])
    else:
        k=sys.argv.index('--range' if '--range' in sys.argv else '--part'); i,n=int(sys.argv[k+1]),int(sys.argv[k+2]); p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',OUT],stdin=subprocess.PIPE)
        for f in (range(i,n) if '--range' in sys.argv else range(N*i//n,N*(i+1)//n)): p.stdin.write(fin(f/FPS,f).tobytes())
        p.stdin.close(); p.wait(); print('part',i,'ok')
