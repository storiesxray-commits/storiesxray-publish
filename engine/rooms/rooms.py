from lib import *
import random
# ONE layout, two skins. (x, z, facing) of the five units; footprint 1.86 x .84
W,HT,D=4.3,2.8,9.6
UN=[(-1.66,3.0,math.pi/2),(-1.66,5.75,math.pi/2),(1.66,3.0,-math.pi/2),(1.66,5.75,-math.pi/2),(0,8.95,math.pi)]
TB=(0,5.1)
WL=[4.6*2,4.3*2,3.8*2]
def shell(S,wall,floor,ceil,window=True,top=False):
    h=W/2
    if top:
        q=S.add;ce=quad((0,HT,D/2),(h,0,0),(0,0,D/2),ceil)
        def add(*m):
            for x in m:
                if x is not None:q(x)
        S.add=add
    S.add(quad((0,0,D/2),(h,0,0),(0,0,-D/2),floor,uv=1),None if top else quad((0,HT,D/2),(h,0,0),(0,0,D/2),ceil,uv=1))
    S.add(quad((-h,HT/2,D/2),(0,0,D/2),(0,HT/2,0),wall),quad((0,HT/2,D),(-h,0,0),(0,HT/2,0),wall))
    if window: # right wall with an opening z 2.2..6.6 y 1.05..2.35
        z0,z1,y0,y1=2.1,6.65,1.05,2.4
        for a,b,c,d in((0,z0,0,HT),(z1,D,0,HT),(z0,z1,0,y0),(z0,z1,y1,HT)):S.add(quad((h,(c+d)/2,(a+b)/2),(0,0,-(b-a)/2),(0,(d-c)/2,0),wall))
    else:S.add(quad((h,HT/2,D/2),(0,0,-D/2),(0,HT/2,0),wall))
    # front wall with door 1.0 x 2.1
    for a,b,c,d in((-h,-.55,0,HT),(.55,h,0,HT),(-.55,.55,2.1,HT)):S.add(quad(((a+b)/2,(c+d)/2,0),((b-a)/2,0,0),(0,(d-c)/2,0),wall))
def couch(S,x,z,a,L=1.86,Dp=.84):
    """clinic couch: oak plinth legs, padded seat, back and arms in woven fabric; footprint L x Dp"""
    M=rig((x,0,z),a);fab=pbr('poly_wool_herringbone',5.,tint=(.62,.92,.95));
    def rb(lo,hi,r,b):
        lo,hi=np.array(lo,float),np.array(hi,float);m=trimesh.creation.box(extents=hi-lo-2*r);s=trimesh.creation.icosphere(3,r);h=trimesh.convex.convex_hull(np.concatenate([s.vertices+c for c in m.vertices]));h=h.subdivide().subdivide();v=h.vertices.copy()
        c=(lo+hi)/2;e=(hi-lo)/2
        q=v/e;puff=(1-np.clip(np.abs(q[:,[0]]),0,1)**6)*(1-np.clip(np.abs(q[:,[2]]),0,1)**6)*(1-np.clip(np.abs(q[:,[1]]),0,1)**0*0) ;v+=np.sign(v)*np.array([0,.012,0])*puff
        n=h.vertex_normals;an=np.abs(n);uv=np.where(an[:,[0]]>.6,v[:,[2,1]],np.where(an[:,[1]]>.6,v[:,[0,2]],v[:,[0,1]]))
        v=v+c;S.add(mesh((M[:3,:3]@v.T).T+M[:3,3],h.faces,uv,b,(M[:3,:3]@n.T).T))
    h=L/2;w=.13
    wood=flat([.42,.27,.15],.5)
    rb((-h+.03,.12,-Dp/2+.03),(h-.03,.20,Dp/2-.03),.012,wood)
    for sx in(-1,1):
        for sz in(-1,1):rb((sx*(h-.10)-.025,0,sz*(Dp/2-.10)-.025),(sx*(h-.10)+.025,.13,sz*(Dp/2-.10)+.025),.008,wood)
        rb((sx*(h-w/2)-w/2,.19,-Dp/2),(sx*(h-w/2)+w/2,.62,Dp/2),.045,fab)
    n=2;cw=(L-2*w)/n
    for k in range(n):
        x0=-h+w+k*cw;rb((x0+.004,.20,-Dp/2+.2),(x0+cw-.004,.44,Dp/2),.05,fab);rb((x0+.004,.42,-Dp/2+.1),(x0+cw-.004,.84,-Dp/2+.27),.06,fab)
    rb((-h,.19,-Dp/2),(h,.78,-Dp/2+.13),.045,fab)
def picture(S,c,n,w,h,k):
    """a framed abstract landscape of our own"""
    r=np.random.default_rng(k);H_,W_=160,int(160*w/h);y=np.linspace(0,1,H_)[:,None];x=np.linspace(0,1,W_)[None];pal=[((.75,.55,.35),(.25,.35,.45),(.12,.16,.14)),((.55,.65,.7),(.3,.38,.3),(.1,.12,.1)),((.8,.7,.5),(.5,.25,.15),(.15,.1,.1))][k%3]
    im=np.ones((H_,W_,3))*np.array(pal[0])*(.7+.5*y[...,None])
    for l in range(3):
        rid=.45+.16*l+.07*np.sin(x*(5+3*l)+r.uniform(0,6))+.03*np.sin(x*17+r.uniform(0,6));im=np.where((y>rid)[...,None],np.array(pal[1])*(1-l/3)+np.array(pal[2])*l/3,im)
    im*=1+r.normal(0,.05,(H_,W_,1));im=cv2.GaussianBlur(np.clip(im,0,1).astype('f4'),(0,0),1.2)
    u=np.array([n[1],0,-n[0]]) if True else 0;c=np.array([c[0]+n[0]*.03,c[1],c[2]+n[1]*.03]);up=np.array([0,1,0.]);nn=np.array([n[0],0,n[1]],float)
    V=[c-u*w/2-up*h/2,c+u*w/2-up*h/2,c+u*w/2+up*h/2,c-u*w/2+up*h/2];S.add(mesh(np.array(V),[[0,1,2],[0,2,3]],np.array([[0,1],[1,1],[1,0],[0,0]]),two({'type':'diffuse','reflectance':bmp(im**(1/2.2)*255)})))
    g=flat([.30,.20,.09],.35);t=.05
    for a,b_,q in((-w/2-t,w/2+t,-h/2-t),(-w/2-t,w/2+t,h/2)):
        lo=c+u*a+up*q-nn*.03;hi=c+u*b_+up*(q+t)+nn*.025;S.add(box(np.minimum(lo,hi),np.maximum(lo,hi),g))
    for a in(-w/2-t,w/2):
        lo=c+u*a-up*(h/2)-nn*.03;hi=c+u*(a+t)+up*(h/2)+nn*.025;S.add(box(np.minimum(lo,hi),np.maximum(lo,hi),g))
def waiting(sun=1.,top=False):
    S=Scene();h=W/2
    wall=flat([.74,.70,.60],.8);wood=pbr('oak_veneer_01',.8,rough=.45)
    shell(S,wall,pbr('laminate_floor_02',.55,rough=.42,tint=(1.25,1.2,1.1)),flat([.82,.81,.78],.9,.2),top=top)
    white=flat([.8,.79,.76],.45)
    for x in(-h+.012,h-.012):S.add(box((x-.012,0,0),(x+.012,.11,D),white))
    S.add(box((-h,0,D-.02),(h,.11,D),white))
    for i,(x,z,a) in enumerate(UN):couch(S,x,z,a)
    S.put('coffee_table_round_01',(TB[0],0,TB[1]),.4,.92)
    r=random.Random(4)
    cov=[[.55,.16,.12],[.12,.25,.42],[.75,.68,.5],[.2,.4,.33],[.85,.83,.78]]
    for i in range(7):
        a=r.uniform(0,6.28);d=r.uniform(.02,.30);x,z=TB[0]+math.cos(a)*d,TB[1]+math.sin(a)*d;y=.455+.007*i;t=r.uniform(0,6.28);c,s=math.cos(t),math.sin(t)
        b=trimesh.creation.box(extents=(.21,.006,.285));v=b.vertices@np.array([[c,0,s],[0,1,0],[-s,0,c]])+[x,y,z];S.add(mesh(v,b.faces,None,flat(cov[i%5],.25)))
    for p,(x,z),sc in(('potted_plant_01',(-1.72,7.6),1.),('potted_plant_02',(1.72,7.6),1.15),('potted_plant_01',(1.75,1.2),.95)):S.put(p,(x,0,z),x*2,sc)
    # pictures on the left wall, clock at the back
    for z,w_,h_,k in((3.0,.78,.56,1),(4.38,.46,.62,3),(5.75,.78,.56,2)):picture(S,(-h+.012,1.66,z),(1,0),w_,h_,k)
    S.put('wall_clock',(0,2.05,D-.012),math.pi,1.15)
    ink=flat([.03,.03,.035],.6);C_=np.array([0,2.05,D-.075])
    for a_,l_,w_ in((math.radians(-52),.085,.010),(math.radians(62),.125,.007)):
        q=np.array([math.sin(a_),math.cos(a_)]);t_=np.array([q[1],-q[0]]);V=[np.array([-(o[0]),o[1],0])+C_ for o in(q*-.02-t_*w_/2,q*-.02+t_*w_/2,q*l_+t_*w_/3,q*l_-t_*w_/3)];S.add(mesh(np.array(V),[[0,1,2],[0,2,3]],None,ink))
    for k_ in range(12):
        a_=k_*math.pi/6;q=np.array([math.sin(a_),math.cos(a_)]);t_=np.array([q[1],-q[0]]);l0,l1=(.118,.142) if k_%3==0 else(.130,.142);V=[np.array([-(o[0]),o[1],.004])+C_ for o in(q*l0-t_*.004,q*l0+t_*.004,q*l1+t_*.004,q*l1-t_*.004)];S.add(mesh(np.array(V),[[0,1,2],[0,2,3]],None,ink))
    # reception counter beside the door, side tables
    S.add(box((-2.13,0,.55),(-1.35,1.05,1.75),wood),box((-2.14,1.05,.5),(-1.3,1.09,1.8),flat([.86,.85,.82],.2)))
    S.put('side_table_01',(-1.8,0,4.38),math.pi/2,.9);S.put('side_table_01',(1.8,0,4.38),-math.pi/2,.9);S.put('potted_plant_04',(1.8,.5,4.38),1,1.1);S.put('potted_plant_04',(-1.8,.5,4.38),2,1.1)
    # blinds + window frame
    slat=flat([.86,.84,.78],.5)
    for k in range(27):
        y=1.07+k*.05;V=quad((h+.03,y,4.375),(0,0,-2.27),(.021,-.003,0),slat);S.add(V)
    for z in(2.1,3.6,5.13,6.65):S.add(box((h+.07,1.05,z-.03),(h+.12,2.4,z+.03),white))
    for y in(1.02,2.4):S.add(box((h-.05,y-.02,2.05),(h+.12,y+.02,6.7),white))
    for z in(() if top else (2.4,4.8,7.2)):S.add(quad((0,HT-.01,z),(.6,0,0),(0,0,.3),flat([.9]*3),em=[13,12.3,11]))
    # soft sky outside, sun through the slats
    ex={'sky':{'type':'constant','radiance':{'type':'rgb','value':[1.6,1.8,2.1]}},'sun':{'type':'directional','direction':[-1,-.50,.42],'irradiance':{'type':'rgb','value':[52*sun,42*sun,29*sun]}}}
    if top:S.add(quad((0,19,D/2),(5,0,0),(0,0,5),flat([.5]*3),em=[5.5,5.3,4.9]));ex['sky']={'type':'constant','radiance':{'type':'rgb','value':[.10,.11,.13]}};ex['sun']['direction']=[-.55,-1,.25];ex['sun']['irradiance']['value']=[9,8,6.5]
    else:S.add(quad((0,HT+.4,D/2),(6,0,0),(0,0,6),flat([.5]*3)))
    S.sky=ex['sky']['radiance']['value'];return S.build(ex)
def fishmesh(kind,seed=0):
    """body along +x, length 1, y up. returns v,f,uv(u=along)"""
    n,m=26,14;V=[];U=[]
    for i in range(n):
        u=i/(n-1)
        if kind==0:h=.21*np.sin(np.pi*min(u*1.02,1)**.62)**.85*(1-.55*u)+.030*(u>.8);w=.42*h
        else:h=.33*np.sin(np.pi*min(u*1.01,1)**.72)**.9*(1-.25*u)*(1 if u<.82 else 1)+.028*(u>.8);w=.24*h
        for j in range(m):
            t=2*np.pi*j/m;V.append([.5-u*.80,h*np.cos(t),w*np.sin(t)]);U.append([u,.5+.5*np.cos(t)])
    F=[]
    for i in range(n-1):
        for j in range(m):a=i*m+j;b=i*m+(j+1)%m;F+=[[a,b,a+m],[b,b+m,a+m]]
    def fin(pts,uvu):
        k=len(V)
        for p in pts:V.append(p);U.append([uvu,.5])
        for q in range(1,len(pts)-1):F.append([k,k+q,k+q+1])
    fin([[-.28,0,0],[-.36,.10,0],[-.50,.22,0],[-.45,.08,0],[-.43,0,0],[-.45,-.08,0],[-.50,-.22,0],[-.36,-.10,0]],1.0)
    if kind:fin([[.2,.26,0],[.0,.42,0],[-.18,.46,0],[-.24,.30,0],[-.2,.1,0],[.1,.2,0]],.97);fin([[.15,-.24,0],[-.05,-.40,0],[-.2,-.42,0],[-.22,-.25,0],[-.15,-.1,0]],.97)
    else:fin([[.16,.17,0],[.04,.27,0],[-.12,.20,0],[-.12,.08,0],[.1,.12,0]],.97);fin([[.0,-.15,0],[-.1,-.23,0],[-.16,-.12,0],[-.05,-.08,0]],.97)
    return np.array(V),np.array(F),np.array(U)
def fishtex(c1,c2,mode):
    a=np.zeros((64,256,3));u=np.linspace(0,1,256)[None,:,None];y=np.linspace(1,0,64)[:,None,None];c1,c2=np.array(c1),np.array(c2)
    s=(np.sin(u*2*np.pi*3.1+.6)>.35) if mode=='bars' else (np.abs(y-.62)<.10) if mode=='line' else (u>.72)
    a=c1*(.55+.45*(1-y))+0*u;a=np.where(s,c2,a);a=np.broadcast_to(a,(64,256,3)).copy()
    yy,uu=np.mgrid[0:64,0:256];e=((uu-24)/5.)**2+((yy-26)/5.)**2;a[e<1]=[.01,.01,.01];a[(e>=1)&(e<1.9)]=[.8,.8,.7]
    return bmp(np.clip(a,0,1)**(1/2.2)*255)
SPEC=[((.95,.45,.04),(.95,.93,.9),'bars',0,.115),((.95,.85,.08),(.02,.02,.03),'bars',1,.13),((.05,.18,.85),(.98,.8,.05),'tail',1,.14),((.75,.8,.85),(.9,.1,.08),'line',0,.085)]
LEAF=max(range(3),key=lambda k:len(trimesh.load(P+'potted_plant_02/potted_plant_02.gltf').geometry[trimesh.load(P+'potted_plant_02/potted_plant_02.gltf').graph[trimesh.load(P+'potted_plant_02/potted_plant_02.gltf').graph.nodes_geometry[k]][1]].faces))
def ripples(t,k=1.):
    """light thrown by the moving water on ceiling and floor"""
    t=dr.opaque(mi.Float,float(t))
    def f(si,al,ok):
        p=si.p;up=dr.abs(si.n.y);w=mi.Float(0)
        for x,z,_ in UN:w+=dr.exp(-(dr.square(p.x-x*.8)+dr.square(p.z-z))/1.5)
        c=(caustic(p.x*2.1,p.z*2.1,t)*.5+caustic(p.x*1.4+3,p.z*1.4,t*.8)*.35+caustic(p.x*3.1,p.z*3.1+5,t*1.2)*.3);return al*mi.Color3f(.35,.95,1.25)*(c*w*up*dr.select(p.y>2,1.15,.75)*k)*dr.select((p.y<.02)|(p.y>HT-.02),1,0)
    return f
class Fish:
    """every fish swims a lap inside its own tank; body bends in a travelling wave"""
    def __init__(s,S,per=9):
        r=random.Random(7);s.F=[];s.S=S
        for ti,(x,z,a) in enumerate(UN):
            for k in range(per):
                sp=SPEC[r.choice([0,0,1,2,3,3])];v,f,uv=fishmesh(sp[3]);L=sp[4]*r.uniform(1.15,1.6)
                q=dict(M=rig((x,0,z),a),v=v,L=L,rx=r.uniform(.35,.72),rz=r.uniform(.06,.22),y=r.uniform(.62,1.2),w=r.choice([-1,1])*r.uniform(.16,.30),ph=r.uniform(0,6.28),b=r.uniform(6,9),yb=r.uniform(.02,.06))
                q['m']=mesh(s.pose(q,0),f,uv,two({'type':'roughplastic','diffuse_reflectance':fishtex(*sp[:3]),'alpha':.18}));s.F.append(q);S.add(q['m'])
    def pose(s,q,t):
        th=q['ph']+q['w']*t;c=np.array([q['rx']*math.cos(th),q['y']+q['yb']*math.sin(t*.7+q['ph']),q['rz']*math.sin(th)]);d=np.array([-q['rx']*math.sin(th),0,q['rz']*math.cos(th)])*np.sign(q['w']);d/=np.linalg.norm(d)
        v=q['v']*q['L'];u=.5-q['v'][:,0];lat=(.01+.085*u**2)*q['L']*np.sin(q['b']*t*1.6+q['ph']*3-u*5.0);v=v.copy();v[:,2]+=lat
        n=np.array([-d[2],0,d[0]]);p=c+v[:,[0]]*d+v[:,[1]]*np.array([0,1,0])+v[:,[2]]*n;return (q['M'][:3,:3]@p.T).T+q['M'][:3,3]
    def at(s,t):
        for q in s.F:
            p=mi.traverse(q['m']);p['positions']=mi.TensorXf(s.pose(q,t).astype(np.float32));p.update()
        s.S.sc.parameters_changed(['fish'])
def tank(S,x,z,a,i,k=1.,top=False):
    """tank on a dark plinth, same footprint as the couch (1.86 x .84)"""
    M=rig((x,0,z),a);R=lambda p:(M[:3,:3]@np.array(p,float))+M[:3,3]
    def bx(lo,hi,b,em=None):
        p=R(lo);q=R(hi);S.add(box(np.minimum(p,q),np.maximum(p,q),b,em=em))
    blk=flat([.03,.034,.04],.4);h,d=.93,.42;y0,y1=.42,1.42
    bx((-h,0,-d),(h,y0,d),blk);top or bx((-h,y1,-d),(h,y1+.10,d),blk)
    bx((-h,y0,-d),(h,y1,-d+.02),two({'type':'diffuse','reflectance':{'type':'rgb','value':[.03,.16,.34]}}))
    for sx in(-1,1):
        for sz in(-1,1):bx((sx*h-.012,y0,sz*d-.012),(sx*h+.012,y1,sz*d+.012),blk)
    if not top:bx((-h+.02,y1-.012,-d+.05),(h-.02,y1-.004,d-.06),flat([.8]*3),em=[5.5*k,10*k,13*k])
    bx((-h+.02,y0,-d+.02),(h-.02,y0+.05,d-.02),pbr('sandy_gravel_02',2.5,tint=(1.5,1.5,1.4)))
    r=random.Random(20+i)
    for j in range(4):
        px=(-.68,-.25,.22,.66)[j]+r.uniform(-.06,.06);s=r.uniform(.13,.22);p=R((px,y0+.03,r.uniform(-.2,-.05)));S.put('namaqualand_boulder_02',p,r.uniform(0,6.28),(s,s*r.uniform(1.0,2.1),s),recolor=[(.30,.22,.30),(.42,.20,.16),(.22,.30,.28),(.34,.30,.22)][(i+j)%4])
    for j in range(7):
        p=R((r.uniform(-.80,.80),y0+.04,r.uniform(-.25,.05)));S.put('potted_plant_02',p-np.array([0,.17,0]),r.uniform(0,6.28),(.42,r.uniform(.6,1.15),.42),sel=[LEAF],recolor=[(.10,.42,.12),(.35,.10,.16),(.16,.36,.08)][(i+j)%3])
    g=[((0,(y0+y1)/2,d+.004),(h,0,0),(0,(y1-y0)/2,0)),((h+.004,(y0+y1)/2,0),(0,0,-d),(0,(y1-y0)/2,0)),((-h-.004,(y0+y1)/2,0),(0,0,d),(0,(y1-y0)/2,0))]
    for c,u,w in g:S.glass.append(quad(R(c),M[:3,:3]@np.array(u,float),M[:3,:3]@np.array(w,float),flat([.5]*3)))
def aquarium(k=(1,1,1,1,1),fish=True,top=False):
    S=Scene();h=W/2
    shell(S,pbr('grey_plaster_02',.5,tint=(.10,.16,.25)),pbr('large_grey_tiles',.45,rough=.28,tint=(.30,.36,.44)),flat([.09,.13,.18],.9),window=False,top=top)
    for i,(x,z,a) in enumerate(UN):tank(S,x,z,a,i,k[i],top)
    if fish:S.fish=Fish(S)
    # touch pool where the table stood
    S.add(cyl((TB[0],0,TB[1]),.60,.40,flat([.035,.04,.05],.35)));
    ring=trimesh.creation.annulus(.52,.62,.07,sections=96);v=ring.vertices[:,[0,2,1]]*[1,1,-1]+[TB[0],.43,TB[1]];S.add(mesh(v,ring.faces,None,flat([.55,.6,.64],.3)))
    S.add(cyl((TB[0],.36,TB[1]),.53,.05,pbr('sandy_gravel_02',2.5,tint=(1.4,1.4,1.3))))
    r=random.Random(3)
    for j in range(6):a=j*1.05+.3;S.put('rock_07',(TB[0]+.33*math.cos(a),.41,TB[1]+.33*math.sin(a)),a*2,r.uniform(.5,.8))
    for a in(.8,3.4):S.put('lambis_shell',(TB[0]+.16*math.cos(a),.41,TB[1]+.16*math.sin(a)),a,1.1)
    # desk, rocks where the plants stood, small round lamps
    S.add(box((-2.13,0,.55),(-1.35,1.05,1.75),flat([.04,.06,.09],.4)),box((-2.14,1.05,.5),(-1.3,1.09,1.8),flat([.5,.55,.6],.2)))
    for x,z,s in((-1.72,7.6,.45),(1.72,7.6,.42),(1.75,1.2,.38)):S.put('namaqualand_boulder_02',(x,.0,z),x,(s*.7,s*1.9,s*.9),recolor=(.10,.12,.15))
    for x in(-1.8,1.8):S.add(cyl((x,0,4.38),.2,.45,flat([.05,.06,.08],.4)),cyl((x,.45,4.38),.13,.02,flat([.8]*3),em=[1.2,2.4,3.0]))
    ex={'sky':{'type':'constant','radiance':{'type':'rgb','value':[.012,.02,.035]}}}
    if top:
        S.add(quad((0,19,D/2),(5,0,0),(0,0,5),flat([.5]*3),em=[.7,1.2,1.7]))
        for_=[ex.__setitem__(f'sp{i}',{'type':'spot','to_world':T().look_at([x*.8,4.2,z],[x,.5,z],[0,0,1]),'intensity':{'type':'rgb','value':[34,60,78]},'cutoff_angle':17.,'beam_width':12.}) for i,(x,z,a) in enumerate(UN)]
    S.sky=ex['sky']['radiance']['value'];return S.build(ex)
if __name__=='__main__':
    import sys,time,PIL.Image as I
    sc=globals()[sys.argv[1]]();w=int(sys.argv[2]);spp=int(sys.argv[3])
    K={'k1':((0,1.62,.9),(0,.75,6.0),74),'k2':((-.75,.95,1.5),(.7,.5,6.5),70),'top':((0,11.2,4.8),(0,0,4.801),52,0,(0,0,1)),'k4':((.5,1.6,8.0),(-.3,.9,2),70)}
    for k in sys.argv[4:]:
        t=time.time();c=shoot(sc,K[k],w,w*16//9,spp,ap=.004,foc=4.5);print(k,time.time()-t);I.fromarray((tone(c,.62)*255).astype(np.uint8)).save(f'out/{sys.argv[1]}_{k}.png')
