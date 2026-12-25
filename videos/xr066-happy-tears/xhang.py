"""xr066 V3: the same paper hearts, hanging in the air round the embrace while the film is paused, falling when it plays. PNG with alpha, 30 fps, 63.35-67.87 s"""
import sys,os,subprocess,numpy as np,cv2
W0,OD=sys.argv[1:3]; w,h=810,1440; st=[float(x) for x in sys.argv[sys.argv.index('--stills')+1].split(',')] if '--stills' in sys.argv else None; rng=np.random.default_rng(31); J=rng.uniform(0,1,(30,9)); P=[]
for a in J:                                                       # never in front of the two faces
    y=-2.2+3.4*a[2]; k=(4+y)/4; x=(a[0]*2-1)*1.0*k; z=(a[1]*2-1)*1.75*k
    if abs(x/k)<.56 and -.95<z/k<.85: x=np.sign(x+1e-6)*(.62+.34*a[3])*k
    P.append((x,y,z))
sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
def H(t):
    o=[]
    for (x,y,z),a in zip(P,J):
        i=np.clip((t-63.35)/.55,0,1); drift=(1-i)**3; f=max(0,t-65.6); u=t-63.35
        o.append([x+.10*np.sin(f*3+a[4]*6)*min(1,f*2),y,z+.55*drift*(1 if a[5]>.4 else -1)-.012*u-(.30*f+.34*f*f)*(.7+.6*a[6]),(a[7]-.5)*1.6+1.8*f*(a[5]-.5)+.5*drift,1.35+.9*(a[8]-.5)+.10*np.sin(u*.9+a[4]*6)+1.6*f*(a[6]-.4),.35*(a[3]-.5),(.085+.045*a[6])*(.15+.85*sm(0,.30,t-63.35)),.18+.25*a[7]])
    return o
def fr(t,mode):
    d=1/60; k=np.zeros(32,np.float32); k[:23]=[len(P),0,-4,0,0,0,0,0,-4,0,0,0,0,.80,4.1,.045,0,.80,.55,0,0,0,.62]; k[23]=mode; z=[[0,0,90,0,0,0,1,0]]*2; return k.tobytes()+np.float32(z+H(t)).tobytes()+np.float32(z+H(t+d)).tobytes()
os.makedirs(OD,exist_ok=True); T=st or [i/30 for i in range(1901,2037)]; p=subprocess.Popen([f'{W0}/bed2',str(w),str(h),'14',f'{W0}/cloth.f32',f'{W0}/bedph.rgb'],stdin=subprocess.PIPE,stdout=subprocess.PIPE); rd=lambda: np.frombuffer(p.stdout.read(3*w*h),np.uint8).reshape(h,w,3)
for t in T:
    p.stdin.write(fr(t,1)); p.stdin.flush(); c=rd(); p.stdin.write(fr(t,2)); p.stdin.flush(); a=rd()[...,:1]; cv2.imwrite(f'{OD}/'+(f's_{t:06.2f}' if st else f'{round(t*30):05d}')+'.png',np.dstack([c,a]))
p.stdin.close()
