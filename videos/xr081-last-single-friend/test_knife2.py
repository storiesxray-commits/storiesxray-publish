from t5 import *
def cast(o,you=(-.47,-.66),fr=(.42,-.64),reach=.30,h=.007,ya={},fa={}):
    person(o,'y','woman',(*you,.0),.30,hair=3,dress=(.62,.035,.03),pose=dict(dict(hl=(-.15,-.06,.43),hr=(.118+reach,-.10,.70),turn=.62,lean=.35,tilt=.30,nod=.15),**ya),mood=dict(smile=-1.1,brow=-1.9,gaze=(.8,.1)),h=h)
    at=V3(*fr,0); J=person(o,'pf','bride',at,-.22,hair=2,skin=2,pose=dict(dict(hl=(-.118-reach,-.08,.71),hr=(.17,-.02,.50),turn=-.62,lean=-.25,tilt=-.2),**fa),mood=dict(smile=-.5,brow=-1.5,gaze=(-.8,0)),h=h); veil(o,'pv',J,at,-.22)
    person(o,'pg','groom',at+V3(.33,.10,0),-.20,hair=1,skin=1,dress=(.018,.022,.040),pose=dict(hl=(-.17,-.10,.50),hr=(.15,-.08,.44),turn=-.35),mood=dict(smile=.6,brow=.2,gaze=(-.7,0)),h=h)
def D2(o,h=.007,gap=.075,dz=0.):
    tier(o,'a',2.5,-1.25,0.,cx=-.03-gap,cy=1.35,a0=D(-215),a1=D(-90),cut=True,size=.045); tier(o,'s',2.5,-1.25,0.,cx=-.03+gap,cy=1.35,a0=D(-90),a1=D(-10),cut=True,size=.045)
    cast(o,h=h); cake_knife(o,'K',(-.03,-1.16,-.22+dz),(.02,.52,1.),(.55,.75,-.2),L=1.18,W=.27)
    def top(r,s): g=1 if r.random()>.5 else -1; return V3(-.03+g*(gap+abs(r.normal(0,.07))),r.uniform(-1.05,.1),s*.5)
    def fall(r,s): return V3(-.03+r.uniform(-.06,.06),r.uniform(-1.20,-1.08),-r.uniform(.0,1.)**1.6)
    crumb_pile(o,'c1',150,top,1); crumb_pile(o,'c2',26,fall,2); crumb_pile(o,'c3',60,top,3,(.92,.88,.80))
    for i,(x,y,q) in enumerate(((-2.1,5.2,-112),(2.2,4.9,-68),(4.2,7.4,-68))):
        tier(o,f'x{i}',1.35,-1.1,.1,cx=x,cy=y,a0=D(q-27),a1=D(q+27),cut=True,size=.05); z=V3(x+.9*np.cos(D(q)),y+.9*np.sin(D(q)),.1); pair(o,f'q{i}',z-V3(.17,0,0),-.2*np.sign(x),sk=((1,3),(0,2),(3,3))[i],hr=((1,1),(0,2),(1,1))[i],h=.014,gap=.34)
    plate(o,0,3.2,2.6,-.02); bokeh(o,'bk',40,(11,18),(-8,8),(-3,5),.06,9)
    for i,(x,z) in enumerate(((-4.6,3.0),(-3.5,3.0),(-4.6,4.5),(-3.5,4.5))): lamp(o,f'w{i}',(x,-4.0,z),(0,-.6,.5),.48,85,(1,.88,.72))
    lamp(o,'r',(4.5,3.5,3.2),(0,-.6,.4),.9,26,(1,.62,.36)); lamp(o,'f',(2.5,-6.5,2.5),(0,-.6,.4),1.3,2.6,(.8,.88,1.))
    return ((-.62,-5.9,1.45),(.06,-.55,.40)),26.5,5.25
def shot(n,f,W=720,spp=40,**k):
    t=time.time(); o={}; cam,fov,fo=f(o,**k); c,_=render(o,cam,fov,W,W*16//9,spp=spp,env='ballroom',az=120,light=.13,lens=.035,focus=fo,depth=7); cv2.imwrite(n,tone(c*np.float32([1,.98,1.03]),1.12)); print(n,round(time.time()-t))
if __name__=='__main__': shot('t6.jpg',D2)
