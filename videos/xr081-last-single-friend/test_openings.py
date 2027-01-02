import sys,time; sys.path.insert(0,'/home/claude/storiesxray-publish/engine/cake')
from cake import *; import cv2
D=np.radians; RED=(.75,.07,.06)
P0=[(-1.34,3.6),(-1.30,3.64),(-1.27,3.55),(-1.265,0)]
def plate(o,cx=0,cy=1.1,R=1.,z=0.,key='plate'): v,F=lathe([(a+z,b*R) for a,b in P0]); o[key]={'type':'ply','filename':ply(key,v+V3(cx,cy,0),F,None,True),'bsdf':mat((.55,.57,.62),.10,.9,metal=1.)}
def you(o,at,rot,**k): return person(o,'y','woman',at,rot,hair=3,dress=RED,pose=dict(dict(hl=(-.17,-.10,.42),hr=(.28,-.14,.66),turn=.5,lean=.45,tilt=.2),**k.pop('pose',{})),mood=dict(dict(smile=-.8,brow=-1.,gaze=(.8,.1)),**k.pop('mood',{})),h=.008)
def pair(o,key,at,rot,sk=(2,1),hr=(2,1),pose=None,mood=None,suit=(.03,.035,.06),h=.008,gap=.47,vl=True,gpose=None):
    at=V3(*at); J=person(o,key+'f','bride',at,rot,hair=hr[0],skin=sk[0],pose=pose or {},mood=mood or dict(smile=1),h=h); vl and veil(o,key+'v',J,at,rot); d=V3(np.cos(rot),np.sin(rot),0); person(o,key+'g','groom',at+d*gap+V3(0,.12,0),rot,hair=hr[1],skin=sk[1],dress=suit,pose=gpose or dict(hl=(-.20,-.12,.5)),mood=dict(smile=1,brow=-.2),h=h)
def lights(o,k=1.): lamp(o,'k',(-3,-5,5),(0,-1,.4),1.4,15*k); lamp(o,'r',(4,3,4),(0,-1,.5),1.3,20*k,(1,.72,.5))
def A(o):
    tier(o,'a',2.5,-1.25,0.,cx=-.55,cy=1.35,a0=D(-250),a1=D(-88),cut=True,size=.055); tier(o,'s',2.3,-1.25,0.,cx=.62,cy=1.55,a0=D(-82),a1=D(-34),cut=True,size=.055); plate(o)
    you(o,(-.74,-.74,0),.45); pair(o,'p',(1.02,-.42,0),-.42,pose=dict(hl=(-.25,-.12,.82),hr=(.16,-.14,.5),turn=-.45,lean=-.1),mood=dict(smile=.9,brow=-.6,gaze=(-.8,0)),gap=.44)
    bokeh(o,'bk',150,(9,16),(-7,7),(-3,7),.065,18); lights(o); return ((-1.9,-7.4,2.5),(.22,-.5,-.05)),29,7.2
def B(o):
    tier(o,'a',1.5,-1.0,0.,cx=0,cy=0,a0=D(-122),a1=D(-58),cut=True,size=.05); plate(o,0,1.6,1.75,.25); you(o,(0,-1.02,0),0.,pose=dict(hr=(.15,-.10,.42),turn=.0,lean=0,tilt=.25),mood=dict(gaze=(0,.6),smile=-.9))
    for i,(x,y,t) in enumerate(((1.30,.55,-62),(-1.35,.75,-118),(.10,2.0,-90),(-2.0,2.6,-112),(2.25,2.5,-68),(.35,4.2,-90),(-1.5,4.6,-100),(2.0,4.9,-80))):
        tier(o,f's{i}',1.35,-1.0,0.,cx=x,cy=y,a0=D(t-27),a1=D(t+27),cut=True,size=.05); q=V3(x+.92*np.cos(D(t)),y+.92*np.sin(D(t)),0); w=i==0; pair(o,f'p{i}',q-V3(.20,0,0),-.35 if w else -.2*np.sign(x),sk=((2,1),(1,3),(0,2),(3,3),(0,0),(1,0),(2,2),(0,1))[i],hr=((2,1),(1,1),(0,2),(1,1),(3,0),(1,2),(2,3),(0,1))[i],pose=dict(hl=(-.25,-.12,.82),turn=-.35) if w else {},h=.008 if i<3 else .013,gap=.40)
    bokeh(o,'bk',150,(9,16),(-9,9),(-3,8),.065,18); lights(o); return ((-.1,-7.4,3.5),(.12,.3,.10)),31,7.2
def C(o):
    tier(o,'a',2.5,-1.25,0.,cx=-.30,cy=1.35,a0=D(-250),a1=D(-90),cut=True,size=.055); tier(o,'s',2.5,-1.25,0.,cx=-.10,cy=1.35,a0=D(-90),a1=D(-10),cut=True,size=.055); plate(o)
    you(o,(-.60,-.80,0),.45); pair(o,'p',(.48,-.72,0),-.35,pose=dict(hl=(-.27,-.14,.62),hr=(.16,-.14,.5),turn=-.45,lean=-.35),mood=dict(smile=-.3,brow=-1,gaze=(-.8,0)),gap=.44)
    V=np.array([(x,y,z) for x in(-.03,.03) for y,z in((-2.9,.10),(2.2,1.2),(2.2,3.4),(-2.5,2.3))],np.float32); V[[0,4],0]*=.1;V[[1,5],0]*=.1; F=[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,3,7],[0,7,4],[3,2,6],[3,6,7],[0,4,5],[0,5,1]]; o['K']={'type':'ply','filename':ply('K',V+V3(-.16,0,-.9),F),'bsdf':{'type':'twosided','b':{'type':'roughconductor','material':'Ag','alpha':.10}}}
    bokeh(o,'bk',150,(9,16),(-7,7),(-3,7),.065,18); lights(o); return ((-1.25,-6.3,2.0),(-.02,-.5,.15)),27,5.9
if __name__=='__main__':
    im=[]
    for n,f in(('A',A),('B',B),('C',C)):
        t=time.time(); o={}; cam,fov,fo=f(o); c,_=render(o,cam,fov,540,960,spp=32,env='ballroom',az=120,light=.33,lens=.05 if n!='B' else .028,focus=fo); I=tone(c*np.float32([.97,.97,1.07]),1.1); cv2.imwrite(f't4{n}.jpg',I); im.append(I); print(n,time.time()-t)
    cv2.imwrite('t4.jpg',np.hstack(im))
