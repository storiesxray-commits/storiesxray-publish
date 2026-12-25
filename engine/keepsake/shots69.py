"""xr069 own shots. shots69.py run <id..> | still <id> <t..>   frames at 15 fps -> fr/<id>/%04d.jpg"""
from world import *
import world,sys,time
FPS=15
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(max((x-a)/(b-a),0),1))
mix=lambda a,b,u:tuple(np.array(a,float)*(1-u)+np.array(b,float)*u)
im=lambda n:np.asarray(Image.open(f'/tmp/w69/{n}.png').convert('RGB'))
CUP=flat([.80,.77,.70],.22);TEA=flat([.16,.06,.02],.1)
def cup(S,x,z,ry=0):
    y=RP[1];c=(x,y,z)
    v,f,n=lathe([(.0001,.004),(.030,.004),(.055,.012),(.074,.016),(.075,.018),(.055,.0145),(.028,.008),(.0001,.008)],c,'y',64);S.add(mesh(v,f[:,::-1],v[:,:2],CUP,-n))
    v,f,n=lathe([(.022,.008),(.026,.012),(.036,.030),(.040,.055),(.0415,.070),(.0395,.070),(.037,.052),(.030,.028),(.0001,.018)],c,'y',64);S.add(mesh(v,f,v[:,:2],CUP,n))
    v,f,n=lathe([(.0001,.060),(.0384,.060)],c,'y',48);S.add(mesh(v,f,v[:,:2],TEA,n))
    a=np.linspace(-1.35,1.35,24);q=np.stack([.036+.022*np.cos(a),.040+.021*np.sin(a),0*a],1);co,si=math.cos(ry),math.sin(ry);q=np.stack([q[:,0]*co,q[:,1],q[:,0]*si],1)+np.array(c);v,f,n=tube(q,.0040,10);S.add(mesh(v,f,None,CUP,n))
def A(group,cups):
    bd=Scene.build;Scene.build=lambda s,e={}:s;_p=world.photo;world.photo=lambda S,c,w,h,img,ry=0,tilt=.16,fr=None:_p(S,(-.30,RP[1],2.80),.205,.1815,im('torn'),.10,.13,fr);S=room(group,im('torn'));world.photo=_p;Scene.build=bd
    for c in cups:cup(S,*c)
    return S.build()
SH=[(-.135,1.62,'p2',.150,.185,.13),(.125,1.62,'p0',.160,.194,-.10),(-.120,1.27,'p3',.205,.167,.08),(.130,1.27,'p1',.210,.157,-.08),(-.02,.94,'p4',.235,.168,.04)]
SY=1.27;SZ=2.90
from scipy.interpolate import PchipInterpolator as _PI
def path(K,t):
    """a hand-held path through key positions: it goes in, it stays, it comes back"""
    T_=[k[0] for k in K];e=_PI(T_,np.array([k[1] for k in K]))(min(max(t,T_[0]),T_[-1]));g=_PI(T_,np.array([k[2] for k in K]))(min(max(t,T_[0]),T_[-1]));return tuple(map(float,e)),tuple(map(float,g))
KS=[(56.9,(.06,1.37,.98),(.03,1.33,2.9)),(58.7,(.03,1.40,1.16),(.0,1.37,2.9)),(60.15,(-.10,1.66,2.02),(-.115,1.69,2.9)),(60.55,(-.07,1.63,2.02),(-.08,1.66,2.9)),(61.75,(.06,1.24,1.96),(.01,1.16,2.9)),(62.15,(.05,1.23,1.92),(.01,1.17,2.9)),(63.25,(.0,1.34,1.16),(.0,1.31,2.9)),(67.1,(.25,1.40,1.33),(.0,1.31,2.9))]
K4=[(7.0,(-.14,1.18,1.25),(.0,.93,2.8)),(8.05,(-.145,1.17,1.29),(-.01,.93,2.8)),(8.95,(-.245,1.06,1.98),(-.185,.895,2.8)),(10.15,(-.25,1.05,2.05),(-.19,.892,2.8)),(10.95,(-.19,1.12,1.62),(-.08,.91,2.8)),(11.9,(-.18,1.12,1.60),(-.07,.91,2.8))]
_TX={}
def face(F,k):
    """the couple's photo: 0 = his head torn out, 1 = he is there"""
    if not _TX:_TX['a'],_TX['b']=[np.asarray(im(n)).astype('f4')/255 for n in('torn','whole')]
    if id(F) not in _TX:
        P=mi.traverse(F.S.sc);sh=_TX['a'].shape;q=[x for x in P.keys() if x.endswith('.data') and tuple(getattr(P[x],'shape',()))[:2]==sh[:2]];assert len(q)==1,q;_TX[id(F)]=(P,q[0],[None])
    P,q,l=_TX[id(F)];k=round(float(k),2)
    if l[0]!=k:
        x=_TX['a']*(1-k)+_TX['b']*k;x=(x*255+.5).astype(np.uint8);P[q]=type(P[q])(x);P.update();l[0]=k
    return F
def faceon(sid,t):
    if sid=='s04':return ss(8.35,8.95,t)*(1-ss(10.25,10.75,t))
    if sid=='s35':return ss(106.9,107.8,t)
    return 1. if sid=='s37' else 0.
def doorlight(p,t):
    """someone opens the door behind us and comes in: warm light and a man's shadow on the wall (point light in the corridor)"""
    D=(.55,1.45,-1.6);k=(3.05-D[2])/dr.maximum(p.z-D[2],.05);x=D[0]+(p.x-D[0])*k;y=D[1]+(p.y-D[1])*k
    e=lambda a,b,q:dr.square(dr.clip((q-a)/(b-a),0,1))*(3-2*dr.clip((q-a)/(b-a),0,1))
    o=ss(102.85,103.75,t);xr=.62;xl=xr-1.35*o;lit=e(xl-.03,xl+.03,x)*(1-e(xr-.04,xr+.04,x))*(1-e(1.98,2.06,y))
    xc=.86-.80*ss(103.25,105.2,t);by=.012*math.sin((t-103)*7)
    head=dr.sqrt(dr.square((x-xc)/(.098-.018*dr.clip((1.62+by-y)/.12,0,1)))+dr.square((y-1.605-by)/.128));ear=dr.sqrt(dr.square((dr.abs(x-xc)-.088)/.013)+dr.square((y-1.595-by)/.026));head=dr.minimum(head,ear);neck=dr.maximum(dr.abs(x-xc)/(.062+.5*dr.square(dr.clip(1.47+by-y,0,.2))*4),dr.abs(y-1.43-by)/.12);v=dr.clip((1.445+by-y)/.24,0,1);sw=.245*dr.sqrt(dr.sqrt(dr.maximum(1-dr.square(dr.square(1-v)),0))*dr.sqrt(v));body=dr.select(y<1.445+by,dr.abs(x-xc)/dr.maximum(sw,.01),9.)
    m=dr.minimum(dr.minimum(head,neck),body);return .02+o*lit*(.10+.90*e(.93,1.10,m))
def C(group):
    S=Scene();Zb=3.05;S.add(quad((0,1.6,Zb),(-2,0,0),(0,1.2,0),pbr('beige_wall_001',.6,tint=(.62,.66,.60))));wd=pbr('oak_veneer_01',1.1,rough=.34,tint=(.72,.50,.33))
    for y in(1.62,1.27,.94,.60,1.98):smoothbox(S,(-1.05,y-.026,2.76),(1.05,y,3.05),.006,wd,1.3)
    for x,y,p,w,h,r in SH:photo(S,(x,y,SZ-.02),w,h,im(p),r,.13)
    S.put('book_encyclopedia_set_01',(-.72,1.62,2.95),0,.9);S.put('book_encyclopedia_set_01',(.17,.94,2.95),0,.85);S.put('book_encyclopedia_set_01',(-.30,1.98,2.95),0,.9)
    if group=='amb':S.add(quad((-1.7,1.9,.5),(.5,0,.6),(0,.8,0),em=(6.5,9.0,13.5)))
    else:S.add(quad((.25,1.75,.55),(.45,0,0),(0,.45,0),em=(25,16.5,8.6)))
    return S.build()
def XR():
    S=Scene();radio_in(S);return S.build()
MINT=np.array([.525,.91,.86])
_S={}
def F_(key,mk,**k):
    if key not in _S:_S[key]=Film(mk(),1080,1920,div=2,spp=5,hs=4,warm=8,amin=.10,**k)
    return _S[key]
XC=lambda i:SH[i][0]
def lampA(t,sid):
    if sid=='s04':u=ss(7.55,8.95,t)*(1-ss(10.2,10.95,t));return u,max(.055,u)
    if sid=='h07':u=.30+.70*ss(20.5,22.6,t);return u,max(.055,u*.4)
    if sid=='s35':u=ss(105.9,107.9,t)*.85;return u,max(.055,u)
    return 0,.055
def frame(sid,t):
    a,b=T[sid];u=(t-a)/(b-a)
    if sid in('s04','s34','s35','s37','s25','h07'):
        cam={'s04':(*path(K4,t),46),
             's34':(mix((.98,1.36,.95),(.92,1.34,1.05),u),(.04,.93,2.8),46),'s35':(mix((.36,1.26,1.22),(.10,1.16,1.50),u),mix((.0,.93,2.8),(-.07,.91,2.8),u),46),
             's37':(mix((-.36,1.12,1.70),(-.30,1.08,1.80),u),mix((-.17,.87,2.8),(-.175,.87,2.8),u),44),'s25':D1(t),'h07':(mix((-.10,1.12,1.42),(.47,1.075,2.33),u**1.5*(1.6-.6*u)),mix((.10,.92,2.8),(.52,1.050,2.83),ss(0,.62,u)),44)}[sid]
        cups={'s04':((-.13,2.64,.6),),'s34':((-.13,2.64,.6),),'s35':((-.13,2.64,.6),),'s37':((-.255,2.61,.6),(-.075,2.60,2.5)),'s25':(),'h07':((-.13,2.64,.6),)}[sid]
        L,k=lampA(t,sid);fo=faceon(sid,t);m=face(F_('m'+sid,lambda:A('moon',cups)),fo)(cam,every=1 if sid=='h07' else 2 if sid=='s04' and t>8 else 4,extra=lambda si,al,ok:dialglow(si,al,ok,k*1.15))
        if sid=='s37':c=m*np.array([2.5,2.05,1.5])*1.6
        else:
            c=m*{'s04':.95,'s34':1.05,'s35':.85,'s25':1.05,'h07':.9}[sid]
            if L>.001 or sid in('s04','s35','h07'):c=c+face(F_('l'+sid,lambda:A('lamp',cups)),fo)(cam,every=1 if sid=='h07' else 2 if sid=='s04' and t>8 else 4)*L*.62
        return tone(bloom(c,.07),1.12)
    if sid=='sh': # one long look at her shelf: named one by one, five minutes, then the months go by as one band of sun
        e1=ss(57.2,62.6,t);e2=ss(62.2,67.0,t);cam=(*path(KS,t),39);v=ss(63.55,64.25,t)
        on=[ss(q-.10,q+.38,t)*(1-v) for q in(60.37,60.71,60.94,61.30,61.52)];xb=-.75+1.55*(t-64.0)/2.75
        g=lambda p:.045+sum(dr.exp(-dr.square((p.x-SH[i][0])/.12)-dr.square((p.y-SH[i][1]-.09)/.13))*on[i] for i in range(5))*1.2+1.6*v*dr.exp(-dr.square((p.x-xb+(p.y-SY)*.45)/.17))
        return tone(bloom(F_('ash',lambda:C('amb'))(cam,every=2 if 58.6<t<63.4 else 4)*(.80+.35*v)+F_('wsh',lambda:C('lamp'))(cam,gain=g,every=2 if 58.6<t<63.4 else 4)*(np.array([1.,1.,1.])+v*np.array([.15,.08,0])),.05),1.08)
    if sid in('s19','s21','s29'):
        cam={'s19':(mix((.03,1.34,1.02),(.0,1.32,1.22),u),mix((.03,1.33,2.9),(.0,1.30,2.9),u),38),
             's21':(mix((.42,1.44,1.25),(.24,1.40,1.32),u),mix((.03,1.32,2.9),(.0,1.32,2.9),u),40),
             's29':(mix((-.22,1.02,1.30),(-.12,1.24,1.42),u),mix((.0,1.17,2.9),(.05,1.44,2.9),u),38)}[sid]
        if sid=='s19':
            on=[ss(q-.10,q+.38,t) for q in(60.37,60.71,60.94,61.30,61.52)]
            g=lambda p:.045+sum(dr.exp(-dr.square((p.x-SH[i][0])/.12)-dr.square((p.y-SH[i][1]-.09)/.13))*on[i] for i in range(5))*1.2
        elif sid=='s21':
            xb=-.62+1.24*(t-a+.1)/(b-a);g=lambda p:.16+1.5*dr.exp(-dr.square((p.x-xb+(p.y-SY)*.45)/.17))
        else:
            yl=.80+.93*ss(a+.05,89.35,t);dm=1-.25*ss(89.4,90.4,t);g=lambda p:(.03+1.15/(1+dr.exp((p.y+(p.x)*.9-yl-.03)/.022)))*dm
        m=F_('a'+sid,lambda:C('amb'))(cam);l=F_('w'+sid,lambda:C('lamp'))(cam,gain=g)
        return tone(bloom(m*({'s19':1.15,'s29':.5}.get(sid,1.0))+l*(np.array([1.15,1.08,1.0]) if sid=='s21' else 1.),.05),1.05)
    if sid in('x26','x27','x30'):
        S=_S.setdefault('XR',None) or XR();_S['XR']=S;cam={'x26':D1,'x27':D2,'x30':D3}[sid](t)
        c=xray(S,cam,1080,1920,4,int(t*100),layers=16,pw=2.4,base=.010,fade=.35);b_=~np.isfinite(c);c=np.where(b_,cv2.medianBlur(np.nan_to_num(c,nan=0,posinf=0,neginf=0).astype('f4'),5),c);c=c*1.05
        g=cv2.resize(cv2.GaussianBlur(cv2.resize(np.minimum(c,1.5),(270,480),interpolation=cv2.INTER_AREA),(0,0),6),(1080,1920));d=c*.85+g*.35
        o=d[...,None]*MINT+np.maximum(d-.75,0)[...,None]*.7;yy=np.linspace(0,1,1920)[:,None,None];bg=np.array([.010,.022,.030])*(1.25-abs(yy-.45));return np.clip(1-np.exp(-(o*1.25+bg)),0,1)**(1/1.55)
def D1(t):e=ss(76.35,82.2,t)*.6+.4*(t-76.35)/5.5;return (mix((.13,1.10,1.18),(.03,.96,1.52),e),mix((.05,.90,2.8),(.05,.888,2.8),e),40)
def D2(t):u=(t-81.55)/2.75;return (mix((.30,1.02,2.20),(-.18,.95,2.24),u),mix((.12,.84,2.80),(-.02,.85,2.80),u),44)
def D3(t):u=(t-90.5)/3.9;return (mix((-.34,1.10,2.36),(-.27,.985,2.50),u),mix((-.075,.825,2.80),(-.085,.82,2.80),u),42)
T=dict(h07=(20.1,23.6),sh=(56.9,67.1),s04=(7.02,11.7),s34=(102.85,105.35),s35=(105.35,108.6),s37=(111.05,113.45),s25=(76.35,79.6),s19=(57.2,62.35),s21=(64.13,66.8),s29=(87.75,90.6),x26=(78.3,81.65),x27=(81.55,84.4),x30=(90.5,94.5))
if __name__=='__main__':
    T0=time.time()
    if sys.argv[1]=='fix':
        k=sys.argv[2];a=T[k][0]
        for i in map(int,sys.argv[3].split(',')):cv2.imwrite(f'fr/{k}/{i:04d}.jpg',(frame(k,a+i/FPS)*255).astype(np.uint8)[...,::-1],[1,96])
    elif sys.argv[1]=='still':
        o=[]
        for t in map(float,sys.argv[3:]):o.append(cv2.resize((frame(sys.argv[2],t)*255).astype(np.uint8)[...,::-1],(540,960),interpolation=cv2.INTER_AREA));print(t,time.time()-T0,flush=True)
        cv2.imwrite(f'st_{sys.argv[2]}.jpg',np.hstack(o))
    else:
        for k in sys.argv[2:]:
            _S.clear();_TX.clear();a,b=T[k];os.makedirs(f'fr/{k}',exist_ok=True);n=int(round((b-a)*FPS))+1
            if len(os.listdir(f'fr/{k}'))>=n:continue
            for i in range(n):
                p=f'fr/{k}/{i:04d}.jpg'
                if os.path.exists(p) and os.path.getsize(p)>9000 and os.path.exists(f'fr/{k}/{i+1:04d}.jpg'):continue
                cv2.imwrite(p,(frame(k,a+i/FPS)*255).astype(np.uint8)[...,::-1],[1,96])
                if i%10==0:print(k,i,n,round(time.time()-T0),flush=True)
