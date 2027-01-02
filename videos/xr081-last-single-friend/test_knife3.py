from t6 import *
def D3(o,h=.007,gap=.085,dz=0.):
    X0=-.02; tier(o,'a',2.5,-1.25,0.,cx=X0-gap,cy=1.35,a0=D(-215),a1=D(-90),cut=True,size=.042); tier(o,'s',2.5,-1.25,0.,cx=X0+gap,cy=1.35,a0=D(-90),a1=D(-10),cut=True,size=.042)
    person(o,'y','woman',(-.47,-.84,0),.18,s=1.04,hair=3,dress=(.62,.035,.03),pose=dict(hl=(-.15,-.06,.43),hr=(.385,-.06,.69),turn=.42,lean=.30,tilt=.35,nod=.1),mood=dict(smile=-1.4,brow=-2.0,gaze=(.8,.15)),h=h)
    at=V3(.50,-.46,0); J=person(o,'pf','bride',at,-.10,hair=2,skin=2,pose=dict(hl=(-.385,-.06,.70),hr=(.17,-.04,.50),turn=-.62,lean=-.22,tilt=-.1),mood=dict(smile=.1,brow=-.9,gaze=(-.8,0)),h=h); veil(o,'pv',J,at,-.10)
    person(o,'pg','groom',at+V3(.30,.12,0),-.12,hair=1,skin=1,dress=(.018,.022,.040),pose=dict(hl=(-.17,-.10,.50),hr=(.15,-.08,.44),turn=.15),mood=dict(smile=.9,brow=.2),h=h)
    cake_knife(o,'K',(X0,-.98,-.30+dz),(0,.16,1.),(0,1.,-.16),L=1.13,W=.30)
    def top(r,s): g=1 if r.random()>.5 else -1; return V3(X0+g*(gap+abs(r.normal(0,.05))),r.uniform(-1.08,-.2),s*.5)
    def fall(r,s): return V3(X0+r.uniform(-.07,.07),r.uniform(-1.18,-1.05),-r.uniform(.05,.9)**1.5)
    crumb_pile(o,'c1',130,top,1,(.80,.56,.29)); crumb_pile(o,'c2',14,fall,2,(.80,.56,.29)); crumb_pile(o,'c3',70,top,3,(.92,.88,.80))
    for i,(x,y,q) in enumerate(((-.75,2.9,-100),(1.55,2.6,-76),(.55,4.6,-88),(2.9,4.6,-70),(-1.9,4.9,-112))):
        tier(o,f'x{i}',1.15,-1.1,.16,cx=x,cy=y,a0=D(q-27),a1=D(q+27),cut=True,size=.045); z=V3(x+.78*np.cos(D(q)),y+.78*np.sin(D(q)),.16); pair(o,f'q{i}',z-V3(.16,0,0),(.12,-.12,0,-.1,.1)[i],sk=((1,3),(0,2),(3,3),(0,0),(2,1))[i],hr=((1,1),(0,2),(1,1),(3,0),(2,1))[i],h=.011 if i<2 else .014,gap=.32,suit=((.018,.022,.04),(.10,.10,.11),(.02,.02,.02),(.05,.035,.03),(.03,.05,.09))[i])
    plate(o,0,3.2,2.6,-.02); bokeh(o,'bk',54,(11,18),(-8,8),(2.2,7),.05,8)
    for i,(x,z) in enumerate(((-4.6,3.0),(-3.5,3.0),(-4.6,4.5),(-3.5,4.5))): lamp(o,f'w{i}',(x,-4.0,z),(0,-.6,.5),.48,80,(1,.88,.72))
    lamp(o,'st',(-3.2,7.5,1.7),(0,-.8,.6),.16,60,(.9,.95,1.)); lamp(o,'r',(4.5,3.5,3.2),(0,-.6,.4),.9,26,(1,.62,.36)); lamp(o,'f',(2.0,-6.5,2.0),(0,-.6,.1),1.3,3.0,(.9,.92,1.))
    return ((-1.45,-5.7,1.42),(.10,-.45,.63)),23.5,5.0
if __name__=='__main__': 
    shot('t7.jpg',D3)
    import glob
    from PIL import Image,ImageDraw,ImageFont
    f=[x for x in glob.glob('/home/claude/storiesxray-publish/**/*.[to]tf',recursive=True) if 'Grotesk' in x]; F=ImageFont.truetype(f[0],58); im=Image.open('t7.jpg'); d=ImageDraw.Draw(im)
    for j,t in enumerate(('Your last single friend','just got married.')): d.text((360,218+66*j),t,font=F,fill='white',anchor='mm',stroke_width=2,stroke_fill=(20,20,30))
    im.save('blind/opening6.jpg',quality=94)
