"""xr069: her room at night and the old tube radio, outside and inside. Mitsuba 3 (CPU) + our own models + Poly Haven CC0 furniture"""
from lib import *
from PIL import Image, ImageDraw, ImageFont
import glob
RP=(.05,.745,2.80)      # radio: centre of its base, on the nightstand; front looks to -z
RW,RH,RD=.44,.285,.19
def tr(P,c=RP):         # radio local (x right as seen from the front, y up, z depth into the radio from its front face) -> world
    P=np.asarray(P,float);return np.stack([c[0]+P[...,0],c[1]+P[...,1],c[2]-RD/2+P[...,2]],-1)
def tube(P,r,n=10):
    """swept tube along a polyline"""
    P=np.asarray(P,float);T_=np.gradient(P,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-12;u=np.cross(T_[0],[.31,.8,.52]);u/=np.linalg.norm(u);V=[];N=[]
    for p,t in zip(P,T_):
        u=u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);a=np.arange(n)*2*np.pi/n;d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*w;V.append(p+d*r);N.append(d)
    k=len(P);F=[]
    for i in range(k-1):
        for j in range(n):a=i*n+j;b=i*n+(j+1)%n;F+=[[a,b,a+n],[b,b+n,a+n]]
    return np.concatenate(V),np.array(F),np.concatenate(N)
def bez(P,n=60):
    """smooth curve through points (Catmull-Rom)"""
    P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(len(P)-1):
        p0,p1,p2,p3=Q[i:i+4]
        for t in np.linspace(0,1,n,endpoint=i==len(P)-2):o.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return np.array(o)
def lathe(prof,c,axis='y',n=64):
    a=np.arange(n)*2*np.pi/n;V=[];F=[]
    for r,h in prof:
        q=np.stack([r*np.cos(a),np.full(n,h),r*np.sin(a)],1)
        if axis=='z':q=q[:,[0,2,1]]
        V.append(q+c)
    for i in range(len(prof)-1):
        for j in range(n):p=i*n+j;q=i*n+(j+1)%n;F+=[[p,q,p+n],[q,q+n,p+n]]
    m=trimesh.Trimesh(np.concatenate(V),F,process=False);return np.asarray(m.vertices),np.asarray(m.faces),np.asarray(m.vertex_normals)
def rboxm(lo,hi,r,n=3):
    lo,hi=np.array(lo,float),np.array(hi,float);m=trimesh.creation.box(extents=hi-lo-2*r);s=trimesh.creation.icosphere(n,r);h=trimesh.convex.convex_hull(np.concatenate([s.vertices+c for c in m.vertices]));h.apply_translation((lo+hi)/2);return h
def smoothbox(S,lo,hi,r,b,uvs=2.,rot=False):
    h=rboxm(lo,hi,r,4);n=np.asarray(h.vertex_normals);v=np.asarray(h.vertices);an=np.abs(n);uv=np.where(an[:,[0]]>.7,v[:,[2,1]],np.where(an[:,[1]]>.7,v[:,[0,2]],v[:,[0,1]]))*uvs
    if rot:uv=uv[:,::-1]
    S.add(mesh(v,h.faces,uv,b,n))
def dialtex():
    W_,H_=1200,520;im=Image.new('RGB',(W_,H_),(214,150,72));d=ImageDraw.Draw(im);f=ImageFont.truetype('/home/claude/repo/assets/fonts/SpaceGrotesk-700.ttf',62);g=ImageFont.truetype('/home/claude/repo/assets/fonts/SpaceGrotesk-700.ttf',40)
    yy,xx=np.mgrid[0:H_,0:W_];b=1.05-.55*np.hypot((xx-600)/900,(yy-250)/420);im=Image.fromarray(np.clip(np.asarray(im)*b[...,None],0,255).astype(np.uint8));d=ImageDraw.Draw(im);ink=(52,26,8)
    for y,L,st in((150,['55','60','70','80','100','120','140','160'],0),(350,['4','5','6','7','9','12','15','18'],60)):
        d.line((70,y+52,1130,y+52),fill=ink,width=5)
        for i,s in enumerate(L):x=110+i*140;d.text((x-d.textlength(s,f)/2,y-40),s,font=f,fill=ink);d.line((x,y+34,x,y+70),fill=ink,width=6)
        for i in range(71):x=90+i*15;d.line((x,y+44,x,y+60),fill=ink,width=3)
    return np.asarray(im)
# ---- the radio: outside
def radio_out(S,needle=.62):
    x0,x1=-RW/2,RW/2;w=lambda lo,hi:(np.minimum(tr(lo),tr(hi)),np.maximum(tr(lo),tr(hi)))
    wood=pbr('dark_wood',2.4,rough=.32,tint=(1.55,1.15,.85));dark=pbr('dark_wood',2.4,rough=.3,tint=(.6,.45,.35))
    smoothbox(S,*w((x0,0.012,.012),(x1,RH,RD)),.022,wood,1.6,True);smoothbox(S,*w((x0-.006,0,.004),(x1+.006,.018,RD+.004)),.006,dark,1.6)
    # speaker: cloth behind slats, on the left as seen
    cl=pbr('poly_wool_herringbone',9.,tint=(1.5,1.05,.6));q=tr([-.098,.150,.0095]);S.add(quad(q,(-.098,0,0),(0,.098,0),cl,uv=1.));fr=flat([.62,.44,.2],.32,metal=1)
    for i in range(7):
        x=-.098+(-.078+i*.026);smoothbox(S,*w((x-.0042,.046,-.004),(x+.0042,.254,.016)),.0035,wood,2.,True)
    for lo,hi in(((-.202,.040,-.004),(.006,.050,.016)),((-.202,.250,-.004),(.006,.260,.016)),((-.205,.040,-.004),(-.196,.260,.016)),((0,.040,-.004),(.009,.260,.016))):smoothbox(S,*w(lo,hi),.003,fr)
    # dial, needle, brass frame
    t=dialtex();c=tr([.112,.186,.006]);hw,hh=.088,.050
    V=[c+[-hw,-hh,0],c+[hw,-hh,0],c+[hw,hh,0],c+[-hw,hh,0]];b=two({'type':'diffuse','reflectance':bmp(t)});S.add(mesh(np.array(V),[[0,2,1],[0,3,2]],np.array([[0,1],[1,1],[1,0],[0,0]],float),b))
    nx=.112-hw+2*hw*needle;smoothbox(S,*w((nx-.0011,.186-hh+.004,.0005),(nx+.0011,.186+hh-.004,.0035)),.0009,flat([.55,.04,.02],.4))
    for lo,hi in(((.018,.128,-.005),(.206,.136,.014)),((.018,.236,-.005),(.206,.244,.014)),((.016,.128,-.005),(.024,.244,.014)),((.200,.128,-.005),(.208,.244,.014))):smoothbox(S,*w(lo,hi),.003,fr)
    kn=flat([.10,.05,.03],.25)
    for x,r in((.052,.021),(.112,.015),(.172,.021)):
        v,f,n=lathe([(0.0001,-.030),(r*.86,-.030),(r,-.027),(r,-.006),(r*1.08,-.003),(r*1.08,.012)],tr([x,.078,0]),'z');S.add(mesh(v,f,v[:,:2]*9,kn,n))
        v,f,n=lathe([(r*.5,-.0308),(r*.62,-.0308),(r*.62,-.029)],tr([x,.078,0]),'z',48);S.add(mesh(v,f,v[:,:2],fr,n))
# ---- the radio: inside (for the true X-ray). returns named light paths
TB=[(-.150,.085),(-.075,.128),(.0,.085),(.075,.128),(.150,.085)]     # tubes x,z
def paths():
    P={}
    P['in']=bez([(.215,.250,.165),(.19,.262,.15),(.168,.225,.135),(.150,.150,.090),(.150,.068,.085)])
    P['a']=bez([(.150,.066,.085),(.135,.046,.10),(.110,.040,.122),(.085,.046,.128),(.075,.066,.128)])
    P['b']=bez([(.075,.066,.128),(.060,.040,.12),(.035,.036,.095),(.012,.044,.086),(.0,.066,.085)])
    P['c']=bez([(.0,.066,.085),(-.018,.042,.095),(-.04,.036,.12),(-.062,.046,.128),(-.075,.066,.128)])
    P['d']=bez([(-.075,.066,.128),(-.092,.040,.12),(-.118,.036,.092),(-.138,.046,.084),(-.150,.066,.085)])
    P['e']=bez([(-.150,.066,.085),(-.178,.05,.07),(-.186,.10,.06),(-.165,.16,.058),(-.125,.158,.052),(-.098,.150,.050)])
    return P
def dead():
    """worn wires: they end in the air"""
    r=np.random.default_rng(5);L=[]
    for a,b,c in(((.19,.05,.06),(.12,.10,.04),(.07,.07,.05)),((.02,.05,.15),(.04,.13,.16),(.10,.17,.15)),((-.03,.05,.05),(-.02,.12,.04),(.03,.15,.045)),((-.19,.04,.15),(-.16,.12,.165),(-.10,.20,.16)),((.18,.10,.165),(.13,.19,.17),(.05,.215,.16)),((-.05,.21,.16),(-.12,.235,.15),(-.18,.20,.13)),((.10,.05,.165),(.02,.09,.17),(-.06,.075,.165)),((-.12,.05,.16),(-.16,.08,.12),(-.19,.15,.10))):
        L.append(bez([a,b,c],40))
    return L
def radio_in(S):
    g=flat([.5]*3);A=lambda v,f,n=None:S.add(mesh(v,f,None,g,n))
    def B(lo,hi,r=.003):h=rboxm(np.minimum(tr(lo),tr(hi)),np.maximum(tr(lo),tr(hi)),r,2);A(np.asarray(h.vertices),h.faces,np.asarray(h.vertex_normals))
    x0,x1=-RW/2,RW/2;B((x0,.012,.012),(x1,RH,RD),.022);B((x0+.012,.022,.024),(x1-.012,RH-.012,RD-.012),.016);B((-.205,.034,.055),(.205,.062,.170),.003)
    for x,r in((.052,.021),(.112,.015),(.172,.021)):A(*lathe([(.0001,-.030),(r,-.028),(r,.004),(.003,.005),(.003,.055)],tr([x,.078,0]),'z',40))
    # glass tubes
    for i,(x,z) in enumerate(TB):
        c=tr([x,.066,z]);h=.100 if i%2==0 else .120;R=.0155 if i%2==0 else .019
        A(*lathe([(.012,0),(.014,.004),(.014,.016),(R*.9,.020),(R,.030),(R,h*.62),(R*.78,h*.80),(R*.42,h*.93),(.0025,h),(.0005,h+.006)],c,'y',48))
        A(*lathe([(R*.55,.030),(R*.55,h*.66)],c,'y',32));A(*lathe([(R*.70,.028),(R*.70,.0295)],c,'y',32));A(*lathe([(R*.70,h*.68),(R*.70,h*.695)],c,'y',32))
        t=np.linspace(0,1,150);s=np.stack([R*.30*np.cos(t*14*2*np.pi),.030+t*(h*.66-.03),R*.30*np.sin(t*14*2*np.pi)],1)+c;v,f,n=tube(s,.0005,6);A(v,f,n)
        for k in range(5):a=k*2*np.pi/5;v,f,n=tube(np.linspace([.008*math.cos(a),-.010,.008*math.sin(a)],[.006*math.cos(a),.030,.006*math.sin(a)],6)+c,.0007,6);A(v,f,n)
    # loudspeaker
    c=tr([-.098,.150,.020]);A(*lathe([(.094,0),(.096,.002),(.090,.004),(.082,.006),(.030,.042),(.018,.046),(.0001,.040)],c,'z',72))
    for r in(.088,.074,.058,.043):A(*lathe([(r,.008+(.088-r)*.62),(r-.002,.0095+(.088-r)*.62)],c,'z',72))
    A(*lathe([(.030,.046),(.034,.048),(.034,.078),(.0001,.079)],c,'z',48));A(*lathe([(.020,.040),(.020,.070)],c,'z',40))
    # transformer, tuning condenser, coils, cans
    for k in range(9):B((.155,.066,.118+k*.0052),(.200,.118,.1212+k*.0052),.001)
    for k in range(11):
        a=np.linspace(0,np.pi,24);x=.095+k*.0052;q=np.r_[[[0,0]],np.stack([np.cos(a),np.sin(a)],1)*.026];v=tr(np.stack([np.full(25,x),.098+q[:,1],.075+q[:,0]],1));f=[[0,i,i+1] for i in range(1,24)];v2=v+[.0009,0,0];A(np.r_[v,v2],np.r_[f,np.array(f)[:,::-1]+25])
    for x,y,z,r,h,nn in((.036,.066,.150,.012,.055,20),(-.030,.066,.155,.010,.045,18),(-.185,.066,.130,.011,.05,18)):
        t=np.linspace(0,1,nn*22);s=np.stack([r*np.cos(t*nn*2*np.pi),t*h,r*np.sin(t*nn*2*np.pi)],1)+tr([x,y,z]);v,f,n=tube(s,.0008,5);A(v,f,n);A(*lathe([(r*.8,0),(r*.8,h*1.1)],tr([x,y,z]),'y',32))
    for x,z,r,h in((.120,.155,.012,.07),(-.045,.075,.010,.06)):A(*lathe([(.0001,0),(r,0),(r,h),(.0001,h+.002)],tr([x,.062,z]),'y',40))
    for p in paths().values():v,f,n=tube(tr(p),.0013,8);A(v,f,n)
    r=np.random.default_rng(2)
    for p in dead():
        v,f,n=tube(tr(p),.0013,8);A(v,f,n);d=p[-1]-p[-4];d/=np.linalg.norm(d)
        for k in range(5):e=d+r.normal(0,.55,3);v,f,n=tube(tr(bez([p[-1],p[-1]+e*.006,p[-1]+e*.013+r.normal(0,.002,3)],8)),.00035,5);A(v,f,n)
# ---- her room
PH=None
def photo(S,c,w,h,img,ry=0,tilt=.16,fr=None):
    """standing frame with a print of ours"""
    M=trimesh.transformations.concatenate_matrices(trimesh.transformations.translation_matrix(c),trimesh.transformations.rotation_matrix(ry,[0,1,0]),trimesh.transformations.rotation_matrix(tilt,[1,0,0]))
    X=lambda v:(M[:3,:3]@np.asarray(v,float).T).T+M[:3,3];fr=fr or flat([.50,.33,.14],.35,metal=1);t=.011;m=.012
    V=X([(-w/2,t,0),(w/2,t,0),(w/2,t+h,0),(-w/2,t+h,0)]);S.add(mesh(V,[[0,2,1],[0,3,2]],np.array([[0,1],[1,1],[1,0],[0,0]],float),two({'type':'roughplastic','diffuse_reflectance':bmp(img),'alpha':.08,'nonlinear':False})))
    for lo,hi in(((-w/2-m,0,-.008),(w/2+m,t+.002,.012)),((-w/2-m,t+h-.002,-.008),(w/2+m,2*t+h,.012)),((-w/2-m,0,-.008),(-w/2+.002,2*t+h,.012)),((w/2-.002,0,-.008),(w/2+m,2*t+h,.012))):
        b=rboxm(lo,hi,.0035,2);S.add(mesh(X(b.vertices),b.faces,None,fr,(M[:3,:3]@np.asarray(b.vertex_normals).T).T))
def curtain(S,x0,x1,z,y0,y1,b,amp=.028,k=9,seed=0):
    n,m=240,40;r=np.random.default_rng(seed);ph=r.uniform(0,6,3);u=np.linspace(0,1,n);v=np.linspace(0,1,m);U,V_=np.meshgrid(u,v);d=np.sin(U*k*2*np.pi+ph[0]+.5*np.sin(V_*2+ph[1]))*amp*(.75+.45*V_)+.4*amp*np.sin(U*k*4.3+ph[2]);P=np.stack([x0+(x1-x0)*(U+.01*np.sin(V_*3+U*9)),y1+(y0-y1)*V_,z+d],-1).reshape(-1,3);F=[]
    i=np.arange(m-1)[:,None]*n+np.arange(n-1)[None];i=i.ravel();F=np.r_[np.stack([i,i+1,i+n],1),np.stack([i+1,i+n+1,i+n],1)];t=trimesh.Trimesh(P,F,process=False);S.add(mesh(P,F,np.stack([U.ravel()*2,V_.ravel()*3],1),b,np.asarray(t.vertex_normals)))
def room(group,img=None):
    """group 'moon': cold light of the window. group 'lamp': bedside lamp + dial + tubes glow"""
    S=Scene();moon=group=='moon';Zb=3.05;X0,X1=-1.75,1.35;H=2.6
    wall=pbr('beige_wall_001',.6,tint=(.62,.66,.60),nor=True);S.add(quad(((X0+X1)/2,H/2,Zb),((X0-X1)/2,0,0),(0,H/2,0),wall));S.add(quad((X1,H/2,1.2),(0,0,-1.9),(0,H/2,0),wall));S.add(quad(((X0+X1)/2,H,1.2),((X1-X0)/2,0,0),(0,0,1.9),flat([.6,.6,.57],.9)))
    S.add(quad(((X0+X1)/2,0,1.2),((X1-X0)/2,0,0),(0,0,-1.9),pbr('laminate_floor_02',.6,rough=.42,tint=(.75,.62,.5))));S.add(box((X0,0,Zb-.018),(X1,.12,Zb),flat([.62,.60,.55],.5)))
    # window on the left wall
    y0,y1,z0,z1=.75,2.15,1.25,2.55
    for a,b,c,d in((-.7,z0,0,H),(z1,Zb,0,H),(z0,z1,0,y0),(z0,z1,y1,H)):S.add(quad((X0,(c+d)/2,(a+b)/2),(0,0,(b-a)/2),(0,(d-c)/2,0),wall))
    fr=flat([.72,.70,.66],.45)
    for lo,hi in(((X0-.05,y0-.03,z0-.03),(X0+.05,y0+.02,z1+.03)),((X0-.05,y1-.02,z0-.03),(X0+.03,y1+.03,z1+.03)),((X0-.05,y0,z0-.03),(X0+.03,y1,z0+.02)),((X0-.05,y0,z1-.02),(X0+.03,y1,z1+.03)),((X0-.03,y0,1.885),(X0+.01,y1,1.915)),((X0-.03,1.60,z0),(X0+.01,1.63,z1))):S.add(box(lo,hi,fr))
    if moon:S.add(quad((X0-.9,1.9,1.6),(0,0,-.9),(0,.8,0),em=(5.0,7.6,12)))
    # furniture
    S.put('mid_century_lounge_chair',(-.92,0,2.18),math.pi-.62,.95)
    wd=pbr('oak_veneer_01',1.1,rough=.36,tint=(.72,.50,.33));ty=RP[1]
    smoothbox(S,(-.42,ty-.034,2.56),(.80,ty,3.02),.008,wd,1.3);smoothbox(S,(-.38,ty-.19,2.60),(.76,ty-.03,3.0),.006,wd,1.3)
    for a in(-.37,.19):smoothbox(S,(a+.012,ty-.176,2.588),(a+.548,ty-.046,2.606),.004,wd,1.3);S.add(cyl((a+.28,ty-.12,2.572),.013,.018,flat([.62,.42,.18],.3,metal=1),32))
    for x in(-.36,.74):
        for z in(2.62,2.98):smoothbox(S,(x-.02,0,z-.02),(x+.02,ty-.18,z+.02),.006,wd,1.3)
    radio_out(S)
    lx,lz=.52,2.83;ly=ty;br=flat([.62,.42,.18],.28,metal=1)
    v,f,n=lathe([(.0001,0),(.062,0),(.066,.006),(.060,.014),(.020,.022),(.012,.04),(.020,.075),(.028,.10),(.020,.135),(.009,.16),(.009,.25)],(lx,ly,lz),'y',72);S.add(mesh(v,f,v[:,:2],br,n))
    sh=lathe([(.088,.40),(.128,.215)],(lx,ly,lz),'y',96);sh2=lathe([(.126,.215),(.086,.40)],(lx,ly,lz),'y',96);lin=two({'type':'diffuse','reflectance':{'type':'rgb','value':[.72,.62,.46]}})
    if moon:S.add(mesh(sh[0],sh[1],None,lin,sh[2]))
    else:
        for q in(sh,sh2):S.add(mesh(q[0],q[1],None,lin,None,em=(5.2,2.75,1.02)))
        S.add(quad((RP[0]+.112,RP[1]+.186,RP[2]-RD/2-.012),(.0001,0,0),(0,.0001,0),em=(1,1,1)))
    if img is not None:photo(S,(-.30,ty,2.80),.150,.195,img,math.pi+.30-math.pi,.14)
    # wall: a clock and two old frames
    S.put('wall_clock',(-.52,1.72,Zb-.02),math.pi,.85) if os.path.exists(P+'wall_clock') else None
    S.put('book_encyclopedia_set_01',(-.16,ty-.0,2.98),0,.0001) if False else None
    ln=two({'type':'diffuse','reflectance':{'type':'rgb','value':[.55,.55,.50]}});curtain(S,X0+.02,X0+.02,0,0,1,ln) if False else None
    # curtains along the left wall
    for a,b,sd in((z0-.32,z0+.10,1),(z1-.10,z1+.30,2)):
        n_,m_=200,30;u=np.linspace(0,1,n_);w_=np.linspace(0,1,m_);U,V_=np.meshgrid(u,w_);d=.028*np.sin(U*7*2*np.pi+sd+.5*np.sin(V_*2));Q=np.stack([X0+.075+d,2.32-2.26*V_,a+(b-a)*U],-1).reshape(-1,3);i_=(np.arange(m_-1)[:,None]*n_+np.arange(n_-1)[None]).ravel();F_=np.r_[np.stack([i_,i_+1,i_+n_],1),np.stack([i_+1,i_+n_+1,i_+n_],1)];t_=trimesh.Trimesh(Q,F_,process=False);S.add(mesh(Q,F_,np.stack([U.ravel(),V_.ravel()],1),ln,np.asarray(t_.vertex_normals)))
    return S.build()
def dialglow(si,al,ok,k):
    c=RP;hx=dr.abs(si.p.x-(c[0]+.112))<.0885;hy=dr.abs(si.p.y-(c[1]+.186))<.0505;hz=dr.abs(si.p.z-(c[2]-RD/2+.006))<.004
    return dr.select(ok&hx&hy&hz,al*mi.Color3f(1.9,1.25,.62)*k,0)
if __name__=='__main__':
    import sys,time
    cv=cv2.VideoCapture(glob.glob('/tmp/cv/old-mans-face*.mp4')[0]);cv.set(1,int(4.9*24));_,f=cv.read();h=1080;im=f[0:1080,560:560+830][:,:,::-1];im=cv2.resize(im,(460,600));g=im.mean(-1,keepdims=True);g=np.clip((g-28)*1.55,0,255);im=np.clip(g*np.array([1.04,.96,.82]),0,255).astype(np.uint8)
    np.save('ph_him.npy',im)
    cam=((-.25,1.32,.75),(.08,.98,2.8),46)
    out=[]
    for G,k in(('moon',0),('lamp',1)):
        t=time.time();S=room(G,im);F=Film(S,540,960,div=1,spp=6,hs=4,warm=8);c=F(cam,extra=(lambda si,al,ok:dialglow(si,al,ok,1.)) if k else None);out.append(c);print(G,time.time()-t);np.save(f't_{G}.npy',c)
    a=tone(bloom(out[0]),1.);b=tone(bloom(out[0]*.6+out[1]),1.)
    Image.fromarray((np.hstack([a,b])*255).astype(np.uint8)).save('room.jpg',quality=93)
