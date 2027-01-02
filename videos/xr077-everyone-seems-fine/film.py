"""xr077: every house has a face, and the smiles are plywood.  python film.py still <t,t,..> <out.png> [--w 270] [--spp 8]
python film.py world <out dir> [--w 1080] [--spp 7] [--fps 60] [--part i/n]   our world only (cloud)
python film.py comp <world dir> <out dir>   the two real people (never in the repo) and one file per shot. Everything is a function of time; the words come from timing.json."""
import sys,os,json,numpy as np,cv2
V=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(V+'/../..'); sys.path.insert(0,R+'/engine/facades')
ss=lambda a,b,t:(lambda u:float(u*u*(3-2*u)))(np.clip((t-a)/(b-a),0,1)); se=lambda a,b,t:(lambda u:float(u**3*(u*(6*u-15)+10)))(np.clip((t-a)/(b-a),0,1)); mx=lambda a,b,k:np.array(a,float)*(1-k)+np.array(b,float)*k
spring=lambda a,t,f=3.2,z=5.:0. if t<a else float(1-np.exp(-z*(t-a))*np.cos(2*np.pi*f*(t-a)))
AZ=30.; END=53.80; CUTS=[-2.07,1.61,4.88,13.86,17.45,21.72,25.72,31.62,36.42,42.95,46.36,48.45]; NAMES=['street','stare','town','fights','friend','pairs','lean','behind','hide','corridor','ease','you']
TMAP=json.load(open(V+'/timemap.json')); OLD=lambda t:float(np.interp(t,[a for a,b in TMAP],[b for a,b in TMAP])); NEW=lambda o:float(np.interp(o,[b for a,b in TMAP],[a for a,b in TMAP])); END2=TMAP[-1][0]   # cut 3 (1/1/2027): same film clock, new pauses, without 'Fights?'
SEQ=[(n,round(NEW(c)*60)/60) for n,c in zip(NAMES,CUTS) if n!='fights']
P=4.62; COLS=[(.95,.58,.10),(.13,.58,.56),(.90,.32,.34),(.93,.78,.30),(.42,.62,.24),(.86,.45,.62),(.25,.45,.78),(.95,.50,.28)]; TIRED=[(.60,.54,.46),(.47,.57,.55),(.58,.50,.50),(.55,.56,.60),(.52,.56,.48)]; MINE=(.46,.58,.70)
def blink(i,t): u=(t*.9+i*1.37)%3.7; return float(np.exp(-((u-1.8)/.07)**2))
def happy(i,t,**k): d=dict(k=.95+.05*np.sin(t*2.1+i),lid=.08+.9*blink(i,t),brow=-.20+.10*np.sin(t*1.3+i*2),gaze=(.25*np.sin(t*.8+i),0.),power=2.0); d.update(k); return d
def tired(i,t,**k): import street as Z; d=dict(k=-.85,lid=.40+.55*blink(i+5,t),brow=-.85,gaze=(.12*np.sin(t*.6+i),-.55),power=.60,light=Z.COLD,old=1.,y=0.); d.update(k); return d
def at(Z,x,y,t=0,i=0,yaw=0,roll=0,pitch=0,sway=1.,sc=1.): b=.010*sway*np.sin(t*2.6+i*1.9); return Z.T().translate([x,y,0]).rotate([0,0,1],yaw).rotate([0,1,0],roll+.35*sway*np.sin(t*1.5+i*2.3)).rotate([1,0,0],pitch).scale([sc*(1-b*.5),sc,sc*(1+b)])
def town_state(j,t):
    """one of 100 houses, filled row by row from the front so the gap can be seen: 0 smiles .. 1 sad; missed = nobody guessed this one"""
    (g,h,t0,t1)=(22,31,11.18,12.78) if t<13.86 else (30,43,15.40,16.55)
    if j<g: a=t0+.020*j; return se(a,a+.20,t),0
    if j<h: a=t1+.040*(j-g); return se(a,a+.20,t),1
    return 0.,0
def shot(t,Z):
    i=max(k for k,c in enumerate(CUTS) if t>=c-1e-6); n=NAMES[i]; u=t-CUTS[i]; o={}; d=dict(name=n,env='kloofendal_48d_partly_cloudy_puresky',az=AZ,light=1.,fov=46.,lens=0.,focus=10.); A=lambda *a,**k:at(Z,*a,**k)
    def row(xs,y=0.,**k):
        for j in xs: Z.put(o,f'f{j+20}','front',COLS[j%8],A(j*P,y,t=t,i=j),happy(j,t,**k.get('face',{})),back=False); Z.put(o,f'b{j+20}','house',TIRED[j%5],A(j*P,y+3.3,sway=0),None) if k.get('behind') else None
    if n in('street','stare','ease'):
        o.update(Z.memo(('ground',),lambda:Z.ground()))
        v=t+2.07                                                     # the opening (2/1/2027) is written on the clock of the film: 'Imagine everyone you know is a house. They're all smiling. | Except yours. So what's wrong with you?'
        if n=='street':
            g=se(2.45,2.95,v); hi=lambda a:np.sin(np.pi*np.clip((v-a)/.34,0,1))
            for j in(-2,-1,1,2):
                h=hi({-1:.36,1:.74}.get(j,1.1)); w=hi(2.62+.07*(j>0)); Z.put(o,f'f{j+2}','front',COLS[j%8],A(j*P,-.15*h,t=t,i=j,roll=-np.sign(j)*(1.2*h+2.0*g))@Z.T().scale([1-.02*(h+w),1,1+.045*(h+w)]),happy(j,t,gaze=(-np.sign(j)*.95*se(3.0,3.3,v)+.25*np.sin(v*1.7+j)*(1-se(2.9,3.2,v)),-.1),lid=.06+.8*blink(j,t)*(v>.3),k=.62+.36*g),back=True); Z.put(o,f'b{j+2}','house',TIRED[j%5],A(j*P,3.4,sway=0),None)
            Z.put(o,'me','house',MINE,A(0,.35,t=t,i=3),tired(0,t,k=-.62-.1*g,lid=.22+.10*g,gaze=(.75*np.sin((v-.2)*2.2),-.15),brow=-.6-.15*g))
            d.update(cam=(mx((.15,-22.4,2.3),(0,-21.0,2.3),ss(-.4,3.9,v)),(.0,0,4.35)),fov=54.,people=['her'])
        if n=='stare':
            slip=se(5.62,6.02,v)*(1-se(6.52,6.76,v)); dr=se(3.70,4.08,v); k=se(4.75,5.35,v)*(1-se(5.55,5.95,v)); Z.put(o,'me','house',MINE,A(0,.35,t=t,i=3,roll=-1.6*dr),tired(0,t,k=-.70-.28*dr,lid=.20+.28*dr*(1-.6*slip),gaze=(.8*np.sin((v-4.7)*5.2)*k-.95*se(5.7,5.95,v)*(1-.5*se(6.7,6.9,v)),-.25-.35*dr*(1-k)*(1-slip)),brow=-.6-.35*dr))
            for j,q in((-1,1),(1,-1)):
                B=A(j*(P-.55*k),-1.35*k,t=t,i=j,yaw=q*34*k,roll=q*(2.5+2.5*k)*(1-(slip if j<0 else 0)))
                if j<0: B=Z.T().translate([-P-Z.W2,0,0]).rotate([0,0,1],-82*slip).translate([P+Z.W2,0,0])@B   # a door, hinged on its outer edge
                Z.put(o,f'n{j+2}','front',COLS[j%8],B,happy(j,t,gaze=(q*.95,-.1),brow=.45*k,lid=.05,k=.95-.55*k),back=True); Z.put(o,f'b{j+2}','house',TIRED[j%5],A(j*P,3.0,sway=.3,t=t),tired(j+3,t,gaze=(.7*slip,-.2)) if j<0 else None)
            for j in(-2,2): Z.put(o,f'n{j+2}','front',COLS[j%8],A(j*P,0,t=t,i=j),happy(j,t,gaze=(-np.sign(j)*.9,0)),back=False)
            q=se(5.35,6.0,v); d.update(cam=(mx((-.1,-10.4,3.0),(.35,-15.2,3.0),q)+np.array([0,.6*ss(3.68,5.2,v)*(1-q)-.35*ss(5.9,6.95,v),0]),(float(-2.35*q),float(.6*q),float(mx(4.9,4.75,q)))),fov=60.)
        if n=='ease':
            e=se(47.15,47.95,t); w=se(47.0,48.1,t); d.update(env='belfast_sunset_puresky',az=322.,light=1.5); Z.put(o,'me','house',MINE,A(0,.35,t=t,i=3,roll=-1.6*(1-e)),tired(0,t,k=-.92+.92*e,lid=.48-.34*e,gaze=(0,-.5+.5*e),brow=-.9+.75*e,power=.6+.25*e))
            for j,q in((-1,1),(1,-1),(-2,1),(2,-1)): Z.put(o,f'f{j+2}','front',COLS[j%8],A(j*(P+.9*w*(abs(j)==1)),-.2,t=t,i=j,yaw=q*-46*w*(abs(j)==1)),happy(j,t),back=True); Z.put(o,f'h{j+2}','house',TIRED[j%5],A(j*P,3.4,sway=.4,t=t,i=j),tired(j+2,t,gaze=(q*.8,-.2)))
            d.update(cam=(mx((0,-16.4,1.95),(0,-16.0,1.95),ss(46.3,48.5,t)),(0,0,4.7)),fov=56.,people=['her2'])
    elif n in('town','fights'):
        o['lawn']={'type':'ply','filename':Z.ply('tl',[(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[[0,1,2],[0,2,3]],[(-900,-900),(900,-900),(900,900),(-900,900)]),'bsdf':Z.memo(('b','tl'),lambda:Z.mi.load_dict(Z.tex('leafy_grass',.22,.95,tint=(.56,.86,.44))))}
        rd=Z.M(); [rd.box((0,-4.1+r_*11.,.0),(34,1.7,.02)) for r_ in range(10)]; o['rd']={'type':'ply','filename':rd.save('trd'),'bsdf':Z.memo(('b','trd'),lambda:Z.mi.load_dict(Z.tex('asphalt_02',.2,.9)))}
        lean=se(7.5,8.3,t)*(1-se(9.75,10.2,t)); no=se(8.55,8.95,t)*(1-se(9.9,10.5,t)); hurt=se(8.85,9.2,t)*(1-se(9.72,9.9,t)); seen=ss(9.68,9.8,t)
        for j in range(100):
            a,b=j%10,j//10; s,miss=town_state(j,t); hop=(1.1 if miss else .6)*np.sin(np.pi*min(1,s))*(1 if 0<s<1 else 0); s=round(s*6)/6; c=COLS[(j*5+j//10)%8]; g=(.055,.045,.075) if miss else (.34,.39,.46)
            f=dict(k=.95-1.9*s,lid=.06+.30*s,brow=-.2-.7*s,gaze=(0,-.4*s),power=2.2-1.5*s,light=Z.WARM if s<.5 else Z.COLD,old=0.); dx=roll=0.; yaw=3*np.sin(j)
            if t<11.1 and j==4: f.update(k=.95-1.75*hurt,gaze=(.95*lean*(1-hurt)*(1-seen),-.55*hurt),brow=-.2-.7*hurt,lid=.06+.34*hurt,light=Z.WARM if hurt<.5 else Z.COLD,power=2.2-1.4*hurt); roll=7*lean*(1-.75*hurt)-2.5*hurt; dx=.45*lean*(1-hurt); yaw=0
            if t<11.1 and j==5: f.update(gaze=(-.9*ss(8.0,8.3,t)*(1-no)+.95*no,.15*no),brow=-.2+.75*no,k=.95-1.0*no); yaw=38*no; dx=1.0*no; roll=4*no
            if t<11.1 and j==6: dx=.5*no; roll=3*no; f.update(gaze=(-.9*no,0))
            B=Z.T().translate([(a-4.5)*5.5+dx,b*11.,hop]).rotate([0,0,1],yaw).rotate([0,1,0],roll).scale([1.12,1.,1.+.008*np.sin(t*2.6+j)]); Z.put(o,f't{j}','house',tuple(np.round(mx(c,g,s),3)),B,f,age=0.,sag=0.,depth=5.)
        if t<7.85: Z.put(o,'me','house',MINE,A(0,-22.,t=t,i=3,roll=-1.6),tired(0,t,k=-.98,lid=.48),depth=3.6)
        u1=se(4.75,6.45,t); u2=se(6.1,7.95,t); u3=se(9.95,11.25,t); z=ss(11.,13.9,t); cam=mx(mx((0,-31.4,3.3),(0,-29.,19.),u1),(.2,-14.2,4.4),u2); cam[2]=float(mx(mx(3.3,19.,u1),4.4,se(6.85,8.15,t))); tg=mx(mx((0,-22,5.15),(0,-3,2.5),u1),(.25,0,5.1),u2); cam=mx(cam+np.array([.25,.5,0])*ss(7.9,10,t),(0,-44,52),u3); tg=mx(tg,(0,46,0),u3)
        d.update(cam=(mx(cam,(1.5,-39,53),z) if t>11.25 else cam,tg),fov=float(mx(mx(60,70,u2),50,u3)))
    elif n=='friend':
        o.update(Z.memo(('ground',),lambda:Z.ground())); w=ss(21.0,21.2,t)*(1-ss(21.5,21.7,t)); row([2,3,4]); Z.put(o,'me','house',MINE,A(-.12*se(20.65,20.8,t),.35,t=t,i=3,roll=-1.5-1.2*spring(20.7,t,1.6,4.)),tired(0,t,gaze=(.8,-.2),k=-.85+.25*ss(20.8,21.3,t))); Z.put(o,'f1','front',COLS[1],A(P-.30*se(20.3,20.75,t),-.25,t=t,i=1,roll=-4.5*spring(20.35,t,1.5,4.)),happy(1,t,gaze=(-.8*se(19.6,20.2,t),0),lid=(.08+.9*blink(1,t)*(t<20.5),.08+.92*w),k=.95),back=False)
        d.update(cam=(mx((1.2,-14.6,2.3),(2.4,-11.0,2.5),se(17.4,21.2,t)),mx((3.0,0,5.0),(3.35,0,5.3),se(17.4,21.,t))),fov=56.)
    elif n=='pairs':
        o.update(Z.memo(('ground',),lambda:Z.ground())); L=[(0,COLS[1],0,1),(9.3,COLS[5],0,0),(9.3+4.22,COLS[5],0,0),(22.6,COLS[2],6.5,0),(22.6+5.32,COLS[6],-6.5,0)]; hop=lambda a:.0
        for j,(x,c,rl,_) in enumerate(L):
            a=(22.7,23.5,23.5,24.72,24.72)[j]; s=spring(a-.1,t,1.6,3.5); Z.put(o,f'p{j}','front',c,A(x,0,t=t,i=j,roll=rl*s),happy(j,t,gaze=((0,.9,-.9,.9,-.9)[j]*ss(a-.2,a+.3,t),0),k=.7+.3*ss(a-.1,a+.3,t),brow=-.2),back=False)
        for j in(-1,1.02,3.95,7.1): Z.put(o,f'pb{int(j*10)+20}','front',COLS[int(j*3)%8],A(j*P*1.0-.1,.9,t=t,i=j),happy(j,t),back=False) if j<0 else None
        x=9.3+2.11; X=mx(mx(0,x,se(22.95,23.75,t)),25.26,se(24.15,25.0,t)); d.update(cam=((X-1.2+.5*ss(21.7,25.8,t),-14.2+.9*(0 if t<23 else 1)*0,2.5),(X,0,5.0)),fov=56.)
    elif n=='lean':
        o.update(Z.memo(('ground',),lambda:Z.ground())); q=1.6*np.sin(t*26)*np.exp(-((t-26.35)/.22)**2)+.6*np.sin(t*31)*np.exp(-((t-28.6)/.25)**2)+.8*np.sin(t*29)*np.exp(-((t-29.65)/.30)**2)
        sl=ss(29.86,30.12,t)*(1-ss(31.02,31.28,t))
        Z.put(o,'f','front',COLS[1],A(0,0,t=t,i=1,roll=q,pitch=1.2*q),happy(1,t,k=.95-1.55*sl,lid=.08+.25*sl,light=tuple(np.round(mx(Z.WARM,Z.COLD,sl),2)),power=2.0-1.2*sl,gaze=(-.5+.9*ss(27.0,27.6,t)+.6*np.sin(t*2.)*(1-sl)*ss(27.6,28.,t),-.45*sl),brow=-.2-.65*sl),back=True); Z.put(o,'h','house',TIRED[1],A(-.0,3.3,sway=.3,t=t),tired(1,t,gaze=(-.9,-.3)))
        for j in(1,2): Z.put(o,f'f{j}','front',COLS[j+1],A(j*P,0,t=t,i=j),happy(j,t),back=False); Z.put(o,f'h{j}','house',TIRED[j],A(j*P,3.3,sway=0),None)
        k=se(26.5,29.7,t); d.update(cam=(mx((.6,-11.5,2.5),(-5.2,-8.6,2.7),k)+np.array([-.5*ss(29.5,31.7,t),0,0]),mx((.1,0,5.1),(-.9,.6,5.0),k)),fov=57.)
    elif n=='behind':
        o.update(Z.memo(('ground',),lambda:Z.ground()))
        for j in range(0,4): Z.put(o,f'f{j}','front',COLS[j+1],A(j*P,0,t=t,i=j+1,roll=(1.1*np.sin(t*24)*np.exp(-((t-32.55)/.22)**2) if j==0 else 0)),happy(j+1,t,lid=.05,k=1.02),back=True); Z.put(o,f'h{j}','house',TIRED[(j+1)%5],A(j*P,4.2,sway=.4,t=t,i=j),tired(j+1,t,gaze=(-.5,-.4)))
        k=se(33.95,35.25,t); a=mx(mx((-.15,-6.0,3.9),(-.25,-4.9,3.9),ss(31.6,33.6,t)),(-5.6,-1.2,3.2),se(33.45,34.55,t)); cam=mx(a,(-7.4,1.15,3.3),k); tg=mx((0.05,0,4.1),(.55,2.35,3.95),se(33.6,35.1,t)); drift=ss(35.5,36.5,t); d.update(cam=(mx(cam,cam+np.array([.35,.05,.1]),drift),tg),fov=mx(50,62,k))
    elif n=='hide':
        g=se(40.45,40.95,t); shut=[0.]*15; 
        for m_,j in enumerate((7,1,13,4,10,11)): shut[j]=spring(36.98 if m_==0 else 38.70+.11*m_,t,1.5,9.)*(1-g)
        for m_,j in enumerate((3,12)): shut[j]=shut[j]+spring(41.60+.16*m_,t,1.5,9.)
        Z.window_wall(o,'w',Z.T(),np.clip(shut,0,1.04),tuple(np.round(mx(Z.COLD,Z.WARM,g),3)),float(mx(1.1,2.3,g)),up=g,t=t,col=tuple(np.round(mx((.47,.57,.55),(.60,.60,.50),g),3)),age=1.); z=ss(36.4,42.9,t); fl=Z.memo(('ground',),lambda:Z.ground()); o.update(fl); d.update(cam=(mx((-1.3,-13.4,4.4),(.7,-12.5,5.6),z),mx((-.1,0,7.25),(.05,0,7.3),z)),fov=54.)
    elif n=='corridor':
        o.update(Z.memo(('ground',),lambda:Z.ground()))
        for j in range(-1,11): Z.put(o,f'f{j+1}','front',COLS[(j+1)%8],A(j*P,0,t=t,i=j+1),happy(j+1,t),back=True); Z.put(o,f'h{j+1}','house',TIRED[(j+1)%5],A(j*P,4.4,sway=.4,t=t,i=j),tired(j+1,t))
        k=se(43.9,46.2,t); d.update(cam=(mx(mx((-8.6,2.3,2.1),(-7.9,2.3,2.4),ss(42.9,44.2,t)),(-12.5,-6.5*se(44.5,46.2,t)+.4,13.5),k),mx((9.,2.0,3.5),(9.5,3.2,2.0),k)),fov=mx(60,54,k),env='belfast_sunset_puresky',az=322.,light=1.5)
    elif n=='you':
        o.update(Z.memo(('ground',),lambda:Z.ground())); up=se(48.85,49.65,t); set_=np.exp(-max(0,t-49.65)*7)*np.sin(max(0,t-49.65)*22)*1.2; k=se(49.65,51.0,t)
        for j in(-2,-1,0,1,2):
            op=1-se(48.55,49.55,t) if abs(j)==1 else 0; B=A(j*(P+.9*op),0,t=t,i=j+4,roll=set_ if j==0 else 0,yaw=np.sign(j)*46*op); B=Z.T().translate([0,0,-9.4*(1-up)])@B if j==0 else B
            Z.put(o,f'f{j+2}','front',MINE if j==0 else COLS[j%8],B,happy(j+4,t,gaze=(0,0) if j==0 else (.2,0),k=.97,power=2.6),back=True); Z.put(o,f'h{j+2}','house',MINE if j==0 else TIRED[j%5],A(j*P,1.9 if j==0 else 3.4,sway=.4,t=t,i=3 if j==0 else j),tired(0 if j==0 else j+4,t,k=-.25 if j==0 else -.85,lid=.2 if j==0 else .4,brow=-.3 if j==0 else -.85))
        c=mx(mx((-1.4,-9.6,3.0),(-1.7,-10.2,3.0),ss(48.4,49.8,t)),(-.9,-16.4,1.9),k); c=c+np.array([.2,-.5,0])*ss(51.2,53.8,t); d.update(cam=(c,mx((0,0,4.4),(0,0,4.7),k)),fov=float(mx(58,55,k)),env='belfast_sunset_puresky',az=322.,light=1.5,people=['him'])
    d['o']=o; return d
def clock(i,F=60):                                                   # film frame -> clock of shot(), kept inside its own shot
    n,c=[x for x in SEQ if i/F>=x[1]-1e-6][-1]; k=NAMES.index(n); return float(np.clip(OLD(i/F),CUTS[k]+1e-4,(CUTS+[END])[k+1]-1e-4))
def world(t,W,H,spp,seed=0):
    import street as Z; d=shot(t,Z); c,z=Z.render(d['o'],d['cam'],float(d['fov']),W,H,spp,env=d['env'],az=d['az'],light=d['light'],seed=seed); return Z.tone(c,1.25),d
TAGS=dict(street=dict(f1='MOM',me='YOU',f3='BEST FRIEND'),stare=dict(n1='MOM',me='YOU',n3='BEST FRIEND'),friend=dict(me='YOU',f1='BEST FRIEND'),pairs=dict(p0='BEST FRIEND',p1='ROOM MATE',p2='ROOM MATE',p3='BOY FRIEND',p4='GIRL FRIEND'),lean=dict(f='BEST FRIEND'),behind=dict(f0='BEST FRIEND'),ease=dict(f1='MOM',me='YOU',f3='BEST FRIEND'),you=dict(f1='MOM',f2='YOU',f3='BEST FRIEND'))
class Lite:                                                           # shot() without geometry: only where things are
    def __init__(s): import mitsuba as mi; mi.set_variant('scalar_rgb'); s.T=mi.ScalarTransform4f; s.mi=mi; s.WARM,s.COLD,s.W2=(1.,.66,.30),(.30,.48,.78),2.1
    def put(s,o,k,kind,col,A_,face_=None,**q): o[k]=np.array(A_.matrix)
    def memo(s,k,f): return {}
    def window_wall(s,*a,**k): pass
_bd={}
def board(txt,W=1000,H=480):
    if txt in _bd: return _bd[txt]
    from PIL import Image,ImageDraw,ImageFont
    I=Image.new('RGB',(W,H),(250,246,236)); D_=ImageDraw.Draw(I); D_.rounded_rectangle((14,14,W-15,H-15),26,outline=(36,44,66),width=12); L=txt.split(' '); F=R+'/assets/fonts/SpaceGrotesk-700.ttf'; z=400
    while True:
        f=ImageFont.truetype(F,z); B=[D_.textbbox((0,0),x,font=f) for x in L]; cap=max(b[3]-b[1] for b in B); gap=.20*cap
        if max(b[2]-b[0] for b in B)<=W-110 and cap*len(L)+gap*(len(L)-1)<=H-110: break
        z-=4
    y=(H-cap*len(L)-gap*(len(L)-1))/2
    for x,b in zip(L,B): D_.text(((W-b[2]+b[0])/2-b[0],y-b[1]),x,font=f,fill=(36,44,66)); y+=cap+gap
    _bd[txt]=np.asarray(I)[...,::-1].astype(np.float32)/255; return _bd[txt]
def tags(c,d):
    """a painted board with a name on the gable: this house is a person (owner 2/1/2027: 'son casas, que tiene que ver?')"""
    import street as Z; H,W=c.shape[:2]; cam,fov=d['cam'],float(d['fov']); eve=d['env'].startswith('belfast'); g=c.astype(np.float32)/255; Q=[]
    for k,txt in TAGS.get(d['name'],{}).items():
        M=d['o'].get(k)
        if M is None: continue
        w=lambda x,y,z:(M@np.array([x,y,z,1.]))[:3]; C=w(0,-.2,6.75); n=w(0,-1.2,6.75)-C; to=np.array(cam[0],float)-C; fc=float(n@to/np.linalg.norm(to)/np.linalg.norm(n))
        if fc<.06: continue
        P4=[Z.project(cam,fov,W,H,w(x,-.2,z)) for x,z in((-1.3,7.38),(1.3,7.38),(1.3,6.13),(-1.3,6.13))]
        if min(p[3] for p in P4)<.5: continue
        Q.append((-np.linalg.norm(to),txt,np.float32([p[:2] for p in P4]),fc))
    for _,txt,q,fc in sorted(Q,key=lambda x:x[0]):
        b=board(txt); h,w_=b.shape[:2]; s_=2; K=cv2.getPerspectiveTransform(np.float32([[0,0],[w_,0],[w_,h],[0,h]]),(q+.5)*s_-.5); x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-30,0); x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+40,(W,H))
        if x1<=x0 or y1<=y0: continue
        K=np.float64([[1,0,-x0*s_],[0,1,-y0*s_],[0,0,1]])@K; sz=(int(x1-x0)*s_,int(y1-y0)*s_); sc=max(1.,w_/(np.linalg.norm(q[1]-q[0])*s_)); b=cv2.GaussianBlur(b,(0,0),.42*sc) if sc>1.2 else b
        f=cv2.warpPerspective(b,K,sz,flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); a=cv2.warpPerspective(np.ones((h,w_),np.float32),K,sz,flags=cv2.INTER_LINEAR); D2=(sz[0]//s_,sz[1]//s_); f=cv2.resize(f,D2,interpolation=cv2.INTER_AREA); a=cv2.resize(a,D2,interpolation=cv2.INTER_AREA)
        u=np.linalg.norm(q[3]-q[0]); sh=cv2.GaussianBlur(cv2.warpAffine(a,np.float32([[1,0,.03*u],[0,1,.07*u]]),D2),(0,0),max(.6,.035*u))*.42; f=f*np.float32((.88,.82,.90) if eve else (.93,.95,.97))*(.80+.20*min(1,fc*1.3))
        r=g[y0:y1,x0:x1]; r=r*(1-sh[...,None]); g[y0:y1,x0:x1]=r*(1-a[...,None])+f*a[...,None]
    return np.uint8(np.clip(g,0,1)*255+.5)
PP=os.environ.get('XR_PP','/home/claude/w77/pp'); WHO=dict(her=((-.75,-15.6),1.68,(985,165),930.,-2.07,(1.16,1.05,.96)),her2=((-.55,-13.5),1.68,(985,165),930.,46.36,(1.16,1.05,.96)),him=((-.30,-14.35),1.80,(1000,170),1010.,49.9,(.86,.84,.95)))
def people(c,d,t):
    import street as Z; H,W=c.shape[:2]
    for w in d.get('people',()):
        (x,y),top,anc,ppm,t0,wb=WHO[w]; L=sorted(os.listdir(f'{PP}/{w}/a')); j=f'{PP}/{w}/f/{int(np.clip(round((t-t0)*60),0,len(L)-1))+1:04d}.jpg'; px,py,k,z=Z.project(d['cam'],float(d['fov']),W,H,(x,y,top))
        if z<.55: continue
        s=k/ppm; M=np.float32([[s,0,px-anc[0]*s],[0,s,py-anc[1]*s]]); f=cv2.imread(j).astype(np.float32)/255; a=cv2.imread(j.replace('/f/','/a/').replace('.jpg','.png'),0).astype(np.float32)/255
        if w!='him': a=a*(1-np.clip((f.min(2)-.50)/.16,0,1))                 # no sky between her curls
        hd=(a>.93).astype(np.float32); q=cv2.GaussianBlur(hd,(0,0),9)[...,None]; F=cv2.GaussianBlur(f*hd[...,None],(0,0),9)/np.maximum(q,1e-3); e=np.where(q>.02,1-hd[...,None],0); f=f*(1-e)+F*e
        f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)*ss(.55,.95,z); r=max(1.,.010*k); g=c.astype(np.float32)/255
        f=cv2.GaussianBlur(f,(0,0),max(.35,W/1080*.8))
        f=np.clip(f*np.float32(wb)[::-1],0,1); f=np.clip((f-.5)*1.08+.5,0,1); rim=np.clip(1-cv2.GaussianBlur(a,(0,0),r),0,1)*a; f=f*(1-.55*rim[...,None])+.55*rim[...,None]*cv2.GaussianBlur(g,(0,0),r*2); bl=max(0,(1.6-z))*.012*k
        if bl>.6: f=cv2.GaussianBlur(f,(0,0),bl); a=cv2.GaussianBlur(a,(0,0),bl)
        c=np.uint8(np.clip(g*(1-a[...,None])+f*a[...,None],0,1)*255+.5)
    return c
if __name__=='__main__':
    opt=lambda k,q:type(q)(sys.argv[sys.argv.index(k)+1]) if k in sys.argv else q
    if sys.argv[1]=='still':
        import time; W=opt('--w',270); I=[]
        for t in map(float,sys.argv[2].split(',')): a=time.time(); c,d=world(OLD(t),W,W*16//9,opt('--spp',6)); c=tags(c,shot(OLD(t),Lite())); c=people(c,d,OLD(t)) if os.path.isdir(PP+'/her/a') and '--nop' not in sys.argv else c; cv2.putText(c,f'{t:.2f}',(6,22),0,.6,(0,0,255),2); I.append(c); print(t,d['name'],round(time.time()-a,1),flush=True)
        n=min(8,len(I)); I+=[np.zeros_like(I[0])]*(-len(I)%n); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]))
    elif sys.argv[1]=='world':
        OD=sys.argv[2]; W=opt('--w',1080); F=opt('--fps',60); pi,pn=map(int,opt('--part','0/1').split('/')); os.makedirs(OD,exist_ok=True); L=list(range(round(END2*F))); q=[x for x in opt('--only','').split(',') if x and ':' not in x]; rg=[x for x in opt('--only','').split(',') if ':' in x]; L=[i for i in L if not rg or any(int(x.split(':')[0])<=i<int(x.split(':')[1]) for x in rg)]; L=[i for i in L if not q or [n for n,c in SEQ if i/F>=c-1e-6][-1] in q][pi::pn]
        for i in L:
            p=f'{OD}/{i:05d}.jpg'
            if not os.path.exists(p): c,d=world(clock(i,F),W,W*16//9,opt('--spp',7),seed=i%7); cv2.imwrite(p,c,[1,96]); print(i,flush=True)
    elif sys.argv[1]=='comp':                                         # one file per shot, people on top
        import subprocess,street as Z; WD,OD=sys.argv[2:4]; LT=Lite(); os.makedirs(OD,exist_ok=True); E=[c for n,c in SEQ[1:]]+[END2]
        for (n,a),b in zip(SEQ,E):
            if '--only' in sys.argv and n not in sys.argv[sys.argv.index('--only')+1].split(','): continue
            p=None; i1=round(b*60)
            for i in range(round(a*60),i1+(2 if b<END2 else 0)):
                i=min(i,i1-1); c=cv2.imread(f'{WD}/{i:05d}.jpg'); H,W=c.shape[:2]
                if p is None: p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-c:v','libx264','-preset','medium','-crf','13','-pix_fmt','yuv420p','-g','30',f'{OD}/{n}.mp4'],stdin=subprocess.PIPE)
                t=clock(i)
                d=shot(t,LT) if n in TAGS else None; c=tags(c,d) if d else c; c=people(c,d,t) if n in('street','ease') or n=='you' and t>49.9 else c
                p.stdin.write(c.tobytes())
            p.stdin.close(); p.wait(); print(n,flush=True)
