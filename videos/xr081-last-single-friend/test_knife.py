from t4 import *
def lights2(o): 
    for i,(x,z) in enumerate(((-4.6,3.2),(-3.4,3.2),(-4.6,4.9),(-3.4,4.9))): lamp(o,f'w{i}',(x,-4.5,z),(0,-.6,.4),.50,62,(1,.90,.76))
    [lamp(o,f'v{i}',(x,-5.5,3.6),(.3,-.6,.4),.45,30,(.86,.92,1.)) for i,x in enumerate((1.6,2.7))]; lamp(o,'r',(4.5,3.5,3.2),(0,-.6,.4),.9,30,(1,.62,.36))
def crumbs(o,n=160,x=-.05,seed=2):
    r=np.random.default_rng(seed); g,G=ball(6); V=[];F=[]
    for i in range(n): p=V3(x+r.normal(0,.10),r.uniform(-1.1,-.75),0)+V3(0,0,r.uniform(-.9,.22)*(1 if i%2 else .1)); V.append(g*r.uniform(.006,.020)*r.uniform(.6,1.3,3)+p); F.append(G+i*len(g))
    o['cr']={'type':'ply','filename':ply('cr',np.concatenate(V).astype(np.float32),np.concatenate(F),None,True),'bsdf':mat((.72,.47,.22),.85)}
def blade(o,x,z,y0=-2.6,y1=2.4,W=.50,pitch=.24):
    """a steel cake knife seen from its edge: spine on top, ground to a thin edge"""
    n=60; y=np.linspace(y0,y1,n); k=np.minimum(1,((y-y0)/.5+.02)**.5); top=W*k; c=np.array([[0,0],[.55,.026],[1,.032],[1,-.032],[.55,-.026]]); V=np.stack([np.stack([np.full(n,x)+c[i,1]*(.3+.7*k),y,z+(y-y0)*pitch+W-top+c[i,0]*top if i else z+(y-y0)*pitch+(W-top)*.0],1) for i in range(5)]).reshape(-1,3); i=np.arange(n-1); F=[]
    for a in range(5): b=(a+1)%5; F+=[np.stack([a*n+i,b*n+i,b*n+i+1],1),np.stack([a*n+i,b*n+i+1,a*n+i+1],1)]
    o['K']={'type':'ply','filename':ply('K',V.astype(np.float32),np.concatenate(F)),'bsdf':{'type':'twosided','b':{'type':'roughconductor','material':'Ag','alpha':.24}}}
def D1(o):
    g=.06; tier(o,'a',2.5,-1.25,0.,cx=-.03-g,cy=1.35,a0=D(-215),a1=D(-90),cut=True,size=.05); tier(o,'s',2.5,-1.25,0.,cx=-.03+g,cy=1.35,a0=D(-90),a1=D(-10),cut=True,size=.05)
    person(o,'y','woman',(-.47,-.62,.02),.42,hair=3,dress=(.62,.035,.03),pose=dict(hl=(-.13,-.09,.44),hr=(.28,-.13,.64),turn=.55,lean=.25,tilt=.25,nod=.25),mood=dict(smile=-.9,brow=-1.7,gaze=(.8,0),lid=.15),h=.007,base=.20)
    at=V3(.37,-.60,.02); J=person(o,'pf','bride',at,-.25,hair=2,skin=2,pose=dict(hl=(-.25,-.15,.62),hr=(.17,-.10,.46),turn=-.55,lean=-.15),mood=dict(smile=.25,brow=-.5,gaze=(-.8,0)),h=.007); veil(o,'pv',J,at,-.25); person(o,'pg','groom',at+V3(.30,.10,0),-.15,hair=1,skin=1,dress=(.018,.022,.040),pose=dict(hl=(-.17,-.10,.46),hr=(.15,-.08,.44),turn=.1),mood=dict(smile=.6),h=.007)
    blade(o,-.03,-.34); crumbs(o)
    for i,(x,y,q) in enumerate(((-1.55,4.2,-112),(1.75,4.6,-68),(.15,6.4,-90),(-3.3,6.2,-112),(3.6,6.8,-68))):
        tier(o,f'x{i}',1.35,-1.1,.1,cx=x,cy=y,a0=D(q-27),a1=D(q+27),cut=True,size=.05); z=V3(x+.9*np.cos(D(q)),y+.9*np.sin(D(q)),.12); pair(o,f'q{i}',z-V3(.17,0,0),-.2*np.sign(x),sk=((1,3),(0,2),(3,3),(0,0),(1,0))[i],hr=((1,1),(0,2),(1,1),(3,0),(1,2))[i],h=.014,gap=.34)
    plate(o,0,3.2,2.6,-.02)
    bokeh(o,'bk',60,(10,17),(-7,7),(-3,7),.06,10); lights2(o); return ((.16,-6.0,1.30),(.09,-.5,.33)),25.5,5.4
if __name__=='__main__':
    t=time.time(); o={}; cam,fov,fo=D1(o); c,_=render(o,cam,fov,720,1280,spp=40,env='ballroom',az=120,light=.16,lens=.045,focus=fo,depth=6); cv2.imwrite('t5.jpg',tone(c*np.float32([1,.98,1.02]),1.15)); print(time.time()-t)
