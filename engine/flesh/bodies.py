"""Living bodies made with organ.c: the baby in the womb (rgba, goes inside the real belly) and the sleeping mouse.
python3 bodies.py <work> baby|mouse [--stills t,..]  -> <work>/baby_%03d.png , <work>/mouse.mp4"""
import sys,os,subprocess,numpy as np
from cells import key,ss,io,mix,arg,W0,FPS
from organ import fr
def spl(P,n):   # smooth curve through points (any columns)
    P=np.array(P,float); N=len(P)-1; o=[]
    for s in np.linspace(0,N,n): i=min(int(s),N-1); u=s-i; a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,N)]; o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    return np.array(o)
def chain(P,n,m): Q=spl(P,n); return [[*a[:3],*b[:3],a[3],m,b[3]] for a,b in zip(Q[:-1],Q[1:])]
def one(a,b,ra,rb,m): return [*a,*b,ra,m,rb]
def hand(c,d,s,m=0,cl_=.6):   # small closed fingers
    c=np.array(c,float); d=np.array(d,float)/np.linalg.norm(d); u=np.cross(d,(0,0,1.)); u/=np.linalg.norm(u)+1e-6; o=[]
    for i in range(4): q=c+u*(i-1.5)*.052*s; a=q+d*.11*s; b=a+(d*(1-cl_)+np.array([0,0,-1.])*cl_*.8)*.10*s; o+=[one(q,a,.034*s,.030*s,m),one(a,b,.030*s,.024*s,m)]
    return o
def baby(t):   # curled, head low, thumb near the mouth; breathing and slow kicks; cord up to the placenta
    w=lambda a,b=0:np.sin(t*a+b); p=[]; br=1+.02*w(2.3)
    p+=chain([(-.05,-.42,0,.27),(.30,-.16,0,.40*br),(.46,.26,0,.46*br),(.38,.70,0,.45),(.10,1.0,0,.40)],9,0)
    hx,hy=-.50,-.92+.02*w(1.1); H=lambda x,y,z=0:(hx+x,hy+y,z)                     # head: big round skull, face looks left and up into the chest
    p+=[one(H(.16,-.10),H(-.06,.02),.60,.58,0),one(H(-.30,.18),H(-.38,.22),.36,.30,0),one(H(-.56,.20),H(-.665,.235),.075,.055,0),one(H(-.52,.345),H(-.585,.365),.060,.050,0),one(H(-.49,.43),H(-.53,.455),.060,.055,0),one(H(-.30,.42),H(-.42,.50),.17,.10,0),one(H(-.30,.20),H(-.12,.30),.27,.25,0)]
    for z in(-1,1): p+=[one(H(-.50,.04,z*.17),H(-.44,-.02,z*.24),.085,.080,0),one(H(-.545,.03,z*.13),H(-.50,.045,z*.26),.018,.016,5),one(H(.13,.12,z*.56),H(.16,.02,z*.57),.085,.095,0),one(H(.10,.17,z*.60),H(.17,.0,z*.61),.040,.040,0)]
    for z,a in((-.30,0.),(.30,1.7)):
        q=.05*w(1.5,a); hd=np.array([-.86,-.20+q*1.6,z*.55]); p+=chain([(.14,-.12,z*1.1,.17),(-.18,.10+q,z*1.45,.135),(-.55,-.06+q*1.3,z*1.0,.105),(*hd,.080)],8,0); p+=[one(hd,hd+(-.07,-.05,0),.095,.085,0)]+hand(hd+np.array([-.10,-.08,0]),(-.8,-.6,-.2),1.15)
        q=.06*w(1.15,a+1); ft=np.array([-.62,.02+q,z*.62]); p+=chain([(.12,.95,z*.95,.29),(-.30,.86+q,z*1.25,.235),(-.62,.62+q,z*1.1,.185),(-.52,.34+q,z*.9,.14),(ft[0]+.12,ft[1]+.14,ft[2],.105)],11,0); p+=[one(ft+(.12,.12,0),ft+(-.18,.05,0),.105,.080,0)]+[one(ft+np.array([-.22,.05,(k-2)*.042]),ft+np.array([-.29,.07,(k-2)*.046]),.034-.003*k,.028-.003*k,0) for k in range(5)]
    p+=chain([(-1.00,1.55,.35,.24),(-.45,1.80,.45,.32),(.25,1.92,.45,.30),(.80,1.75,.35,.20)],9,2)
    p+=chain([(-.12,.42,-.10,.060),(-.30,.55,-.75,.058),(-.85,.55,-.70,.058),(-1.12,.95,-.35,.058),(-.90,1.25,.05,.058),(-.45,1.55,.25,.062)],30,1)
    L=[[*spl([(-.45,1.55,.25),(-.90,1.25,.05),(-1.12,.95,-.35),(-.85,.55,-.70),(-.30,.55,-.75),(-.12,.42,-.10)],60)[int(((t*.36+k/4)%1)*59)],.085,.85*np.sin(np.pi*((t*.36+k/4)%1)),1,1,0,1,0,0] for k in range(4)]
    return fr(4,t,(-.9,.45,-9.),(-.04,.36,0),.50,0,9,0,0,.13,0,L,p)
def mouse(t):   # asleep on its nest; the heart shines through the ribs; small mint lights: the pups' cells
    w=lambda a,b=0:np.sin(t*a+b); br=1+.030*w(5.0); hd=.018*w(5.0,.5); p=[]
    p+=chain([(1.22,-.72,0,.50),(1.22,-.36,0,.74*br),(.72,-.22,0,.84*br),(.12,-.24,0,.78*br),(-.40,-.40+hd,0,.60),(-.84,-.58+hd,-.05,.50),(-1.22,-.76+hd,-.10,.35),(-1.52,-.88+hd,-.13,.18),(-1.64,-.92+hd,-.14,.10)],17,3)
    e1=np.array([-.80,-.02+hd,-.40]); e2=np.array([-.66,.02+hd,.30]); p+=[one(e1,e1+np.array([-.62,.35,-.70]),.36,.026,4),one(e2,e2+np.array([-.85,.30,-.42]),.36,.026,4),one((-.80,-.22+hd,-.33),(-.80,-.10+hd,-.36),.12,.10,3),one((-.66,-.18+hd,.25),(-.66,-.06+hd,.28),.12,.10,3),one((-1.74,-.90+hd,-.18),(-1.79,-.89+hd,-.18),.088,.074,6),one((-1.13,-.57+hd,-.485),(-1.17,-.585+hd,-.480),.098,.094,5)]
    p+=chain([(1.88,-.90,.05,.12),(2.02,-1.22,-.45,.095),(1.35,-1.30,-1.02,.085),(.25,-1.30,-1.22,.072),(-.75,-1.28,-1.12,.056),(-1.45,-1.27+.02*w(1.4),-.82,.034)],26,6)
    p+=chain([(1.15,-.60,-.50,.42),(.85,-.88,-.78,.27),(1.05,-1.12,-.86,.14)],6,3)+[one((1.05,-1.18,-.86),(.55,-1.24,-.98),.085,.070,6)]+[one((.50,-1.24+.0,-.98+.05*(k-1.5)),(.36,-1.27,-1.0+.07*(k-1.5)),.030,.022,6) for k in range(4)]
    p+=chain([(-.42,-.70,-.42,.24),(-.62,-1.0,-.58,.13)],4,3)+[one((-.62,-1.05,-.56),(-.86,-1.18,-.62),.058,.050,6)]+[one((-.88,-1.18,-.62+.04*(k-1.5)),(-.99,-1.22,-.63+.055*(k-1.5)),.022,.016,6) for k in range(4)]
    for i in range(5):
        for sg in(-1,1): a=np.array([-1.56,-.80+hd,-.14+sg*.09]); b=a+np.array([-.42+.13*i,.30-.13*i+.02*w(6,i),sg*.50-.10]); p.append(one(a,(a+b)/2+(0,.03,0),.0072,.0055,7)); p.append(one((a+b)/2+(0,.03,0),b,.0055,.0030,7))
    u=(t*3.2)%1; k=np.exp(-((u-.12)/.09)**2)+.5*np.exp(-((u-.42)/.10)**2); L=[[-.02,-.45,-.45,.26*(1+.10*k),1.0+1.15*k,1,1,0,1,0,1]]+[[1.42-.22*i,-.62-.12*np.sin(i*1.2),-.5,.075,.70+.12*w(2,i),0,1,0,1,0,0] for i in range(5)]
    z=io(0,3.4,t); cam=mix((-6.6,2.6,-8.4),(-5.6,1.35,-7.6),z); aim=mix((-.05,-.35,0),(-.02,-.42,-.2),z); return fr(5,t,cam,aim,.66,.05,float(np.linalg.norm(cam-aim)-.8),0,0,.20,0,L,p)
SH=dict(baby=(baby,3.4,630,900),mouse=(mouse,3.45,720,1280))
if __name__=='__main__':
    n=sys.argv[2]; F,d,w,h=SH[n]; ts=[float(x) for x in arg('--stills','').split(',')] if '--stills' in sys.argv else None; T=ts or list(np.arange(int(round(d*FPS)))/FPS); al=n=='baby'; q=1
    if ts: w//=2; h//=2
    p=subprocess.Popen([f'{W0}/organ',str(w),str(h),'5' if al else '6']+(['a'] if al else []),stdin=subprocess.PIPE,stdout=subprocess.PIPE); out=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba' if al else 'rgb24','-s',f'{w}x{h}','-r','30','-i','-']
    q=subprocess.Popen(out+(['-start_number','0',f'{W0}/{n}_%03d.png'] if al or ts else ['-vf','scale=1080:1920:flags=lanczos:out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','12','-g','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{W0}/{n}.mp4']),stdin=p.stdout)
    for t in T: p.stdin.write(F(float(t)).encode()); p.stdin.flush()
    p.stdin.close(); q.wait(); print(n,len(T),p.wait())
