from rooms import *
def lathe(prof,b,c=(0,0,0),n=96):
    prof=np.array(prof,float);k=len(prof);V=[];F=[]
    for i in range(n):
        a=2*np.pi*i/n;V+=[[r*math.cos(a)+c[0],y+c[1],r*math.sin(a)+c[2]] for r,y in prof]
    for i in range(n):
        for j in range(k-1):a=i*k+j;d=((i+1)%n)*k+j;F+=[[a,a+1,d],[a+1,d+1,d]]
    return mesh(np.array(V),F,None,b)
def rb(S,lo,hi,r,b,M=np.eye(4),sub=2):
    lo,hi=np.array(lo,float),np.array(hi,float);m=trimesh.creation.box(extents=hi-lo-2*r);s=trimesh.creation.icosphere(4,r);h=trimesh.convex.convex_hull(np.concatenate([s.vertices+c for c in m.vertices]));v=h.vertices+(lo+hi)/2
    S.add(mesh((M[:3,:3]@v.T).T+M[:3,3],h.faces,v[:,[0,1]],b,(M[:3,:3]@h.vertex_normals.T).T))
# ---- the two tours: the same path under two skins. cells of a corridor, half width HW
HW=.95
P0=P
PTS=[(0,-3),(0,6),(6,6),(6,12.2)]   # walk line; the T opens at the end (x 0..12, z 12.2)
SEG=[((0,-3),(0,6)),((0,6),(6,6)),((6,6),(6,12.2)),((0.5,12.2),(11.5,12.2))]
def inside(x,z,m=0.):
    return any(min(a[0],b[0])-HW-m<x<max(a[0],b[0])+HW+m and min(a[1],b[1])-HW-m<z<max(a[1],b[1])+HW+m for a,b in SEG)
def walls():
    """edges of the union of corridors, as (p0,p1,inward normal)"""
    xs=sorted({v for a,b in SEG for v in(min(a[0],b[0])-HW,max(a[0],b[0])+HW)});zs=sorted({v for a,b in SEG for v in(min(a[1],b[1])-HW,max(a[1],b[1])+HW)});E=[]
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            cx,cz=(xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2
            if not inside(cx,cz):continue
            for (p,q,n,o) in(((xs[i],zs[j]),(xs[i],zs[j+1]),(1,0),(xs[i]-.01,cz)),((xs[i+1],zs[j]),(xs[i+1],zs[j+1]),(-1,0),(xs[i+1]+.01,cz)),((xs[i],zs[j]),(xs[i+1],zs[j]),(0,1),(cx,zs[j]-.01)),((xs[i],zs[j+1]),(xs[i+1],zs[j+1]),(0,-1),(cx,zs[j+1]+.01))):
                if not inside(*o):E.append((np.array(p),np.array(q),np.array(n)))
    return E
def floor_(S,b):
    for a,c in SEG:
        x0,x1=min(a[0],c[0])-HW,max(a[0],c[0])+HW;z0,z1=min(a[1],c[1])-HW,max(a[1],c[1])+HW;S.add(quad(((x0+x1)/2,-.0004*SEG.index((a,c)),(z0+z1)/2),((x1-x0)/2,0,0),(0,0,-(z1-z0)/2),b))
def gallery():
    S=Scene();HTT=2.7;wl=pbr('red_brick_plaster_patch_02',.4,tint=(1.7,1.6,1.45));floor_(S,pbr('herringbone_parquet',.45,rough=.4,tint=(1.2,1.1,1.)))
    dado=flat([.16,.22,.20],.5)
    for i,(p,q,n) in enumerate(walls()):
        m=(p+q)/2;L=np.linalg.norm(q-p);u=(q-p)/L;U=np.array([n[1],0,-n[0]])*L/2;S.add(quad((m[0],HTT/2,m[1]),U,(0,HTT/2,0),wl))
        lo=np.array([*(p-0*n),0]);a=p;b=q+n*.03;S.add(box((min(a[0],b[0]),0,min(a[1],b[1])),(max(a[0],b[0]),.14,max(a[1],b[1])),flat([.75,.72,.66],.5)));a=p;b=q+n*.025;S.add(box((min(a[0],b[0]),.95,min(a[1],b[1])),(max(a[0],b[0]),1.0,max(a[1],b[1])),flat([.75,.72,.66],.5)))
        k=int(L//1.9)
        for j in range(k):
            c=p+u*(L*(j+.5)/k);
            if L>1.5:picture(S,(c[0],1.62,c[1]),n,.78 if (i+j)%2 else .55,.55 if (i+j)%2 else .72,i*3+j)
    for a,b in SEG:
        x0,x1=min(a[0],b[0])-HW,max(a[0],b[0])+HW;z0,z1=min(a[1],b[1])-HW,max(a[1],b[1])+HW;S.add(quad(((x0+x1)/2,HTT+.0004*SEG.index((a,b)),(z0+z1)/2),((x1-x0)/2,0,0),(0,0,(z1-z0)/2),flat([.72,.69,.62],.9)))
        L=max(x1-x0,z1-z0);k=int(L//2.4)
        for j in range(k):
            t=(j+.5)/k;x=(a[0]+(b[0]-a[0])*t);z=(a[1]+(b[1]-a[1])*t);S.add(cyl((x,HTT-.05,z),.17,.04,flat([.9]*3),48,em=[52,41,28]))
    S.sky=[.05,.05,.05];return S.build({'sky':{'type':'constant','radiance':{'type':'rgb','value':S.sky}}})
def leaves(P,N,s,seed=0,spread=.6):
    """one small folded leaf per point"""
    r=np.random.default_rng(seed);n=len(P);d=N+r.normal(0,spread,(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);a=np.cross(d,r.normal(0,1,(n,3)));a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(d,a);s=(s*r.uniform(.6,1.3,n))[:,None]
    V=np.stack([P-a*s,P-a*s*.1+b*s*.48+d*s*.16,P+a*s,P-a*s*.1-b*s*.48+d*s*.16],1).reshape(-1,3);k=np.arange(n)[:,None]*4;F=np.concatenate([k+[0,1,2],k+[0,2,3]],1).reshape(-1,3);uv=np.repeat(r.random((n,2)),4,0);return V,F,uv
def leafbsdf(seed=1):
    r=np.random.default_rng(seed);c=np.zeros((32,32,3));g=r.random((32,32,1));c=np.array([.055,.155,.028])*(1-g)+np.array([.16,.30,.055])*g;c=np.where(r.random((32,32,1))>.96,np.array([.35,.33,.09]),c);t=bmp(c**(1/2.2)*255);t['filter_type']='nearest';t2=dict(t)
    return {'type':'twosided','bsdf':{'type':'roughplastic','diffuse_reflectance':t,'alpha':.25}}
HH=2.25
def hedge(build=True,phase=0.,bare=False):
    S=Scene();floor_(S,pbr('gravel_floor_03',.7,tint=(1.5,1.4,1.25)));r=np.random.default_rng(5);core=flat([.05,.13,.025] if bare else [.012,.03,.008],.9);P=[];N=[]
    T_=.75
    for p,q,n in walls():
        L=np.linalg.norm(q-p);u=(q-p)/L;a=p;b=q-n*T_;e=u*T_*.0;S.add(box((min(a[0],b[0]),0,min(a[1],b[1])),(max(a[0],b[0]),HH-.04,max(a[1],b[1])),core))
        k=int(L*HH*2600);s=r.random(k)*L;y=r.random(k)*HH;bump=.09+.05*np.sin(s*2.1+y*1.7)+.03*np.sin(s*5.3-y*3.1);c=p+u*s[:,None]+n*(bump+.01+r.random(k)*.05)[:,None];P.append(np.stack([c[:,0],y,c[:,1]],1));N.append(np.tile([n[0],.35,n[1]],(k,1)))
        k=int(L*T_*2300);s=r.random(k)*L;w=r.random(k)*T_;c=p+u*s[:,None]-n*w[:,None];P.append(np.stack([c[:,0],HH-.03+.05*np.sin(s*3)+r.random(k)*.05,c[:,1]],1));N.append(np.tile([0,1.,0],(k,1)))
        k=int(L*150);s=r.random(k)*L;c=p+u*s[:,None]+n*(r.random(k)**2*.35)[:,None];P.append(np.stack([c[:,0],np.full(k,.008),c[:,1]],1));N.append(np.tile([0,1.,0],(k,1)))
    # every side of the hedge has leaves (seen from above), corners are closed and the leaves of the top hang over the edge
    r2=np.random.default_rng(77);OV=.17
    for p,q,n in walls():
        L=np.linalg.norm(q-p);u=(q-p)/L;e0=0 if inside(*(p-u*T_/2-n*T_/2)) or inside(*(p-u*.05+n*.05)) else T_;e1=0 if inside(*(q+u*T_/2-n*T_/2)) or inside(*(q+u*.05+n*.05)) else T_
        for s0,s1 in((-e0,0),(L,L+e1)):
            if s1-s0<.1:continue
            a=p+u*s0;b=p+u*s1-n*T_;S.add(box((min(a[0],b[0]),0,min(a[1],b[1])),(max(a[0],b[0]),HH-.04,max(a[1],b[1])),core))
            k=int((s1-s0)*T_*2600);s=s0+r2.random(k)*(s1-s0);w=r2.random(k)*T_;c=p+u*s[:,None]-n*w[:,None];P.append(np.stack([c[:,0],HH-.03+.05*np.sin(s*3)+r2.random(k)*.06,c[:,1]],1));N.append(np.tile([0,1.,0],(k,1)))
        S0,S1=-e0,L+e1
        k=int((S1-S0)*HH*1900);s=S0+r2.random(k)*(S1-S0);y=r2.random(k)**.85*HH;c=p+u*s[:,None]-n*(T_+.01+.06*r2.random(k)+.04*np.sin(s*2.3+y*2))[:,None];P.append(np.stack([c[:,0],y,c[:,1]],1));N.append(np.tile([-n[0],.35,-n[1]],(k,1)))
        k=int((S1-S0)*OV*2*3200);s=S0+r2.random(k)*(S1-S0);w=r2.random(k)*OV;sd=r2.random(k)<.5;w=np.where(sd,-w,T_-.05+w);c=p+u*s[:,None]-n*w[:,None];P.append(np.stack([c[:,0],HH-.05-.5*np.abs(np.where(sd,w,w-T_))+r2.random(k)*.08,c[:,1]],1));N.append(np.stack([np.where(sd,n[0],-n[0])*.7,np.ones(k),np.where(sd,n[1],-n[1])*.7],1))
    if not bare:
        P=np.concatenate(P);N=np.concatenate(N);P=P+(np.sin(P[:,[2]]*3+P[:,[1]]*2+phase)*[.006,.003,.004]);V,F,uv=leaves(P,N,.034,3);S.add(mesh(V,F,uv,leafbsdf()))
    S.add(quad((3,-.03,4.6),(30,0,0),(0,0,-30),pbr('leafy_grass',.42,tint=(.24,.46,.17))))
    S.sky=[.7,.9,1.25];S.ex=({'sky':{'type':'envmap','filename':P0+'sky.hdr','scale':.9,'to_world':T().rotate([0,1,0],60)},'sun':{'type':'directional','direction':[-.55,-1,.35],'irradiance':{'type':'rgb','value':[9,7.9,6.1]}}})
    return S.build(S.ex) if build else S
# ---- things
TKS=[(-.36,0.),(.36,0.)];TW,TH,TD,TY=.27,.95,.17,.95   # half width, height, half depth, bottom of the two measuring tanks
def levels():
    """two equal empty tanks on a dark bench, scale etched from empty to full; the water is added in the edit"""
    S=Scene();blk=flat([.03,.034,.04],.35);S.add(box((-3,-.2,-.42),(3,TY-.05,.6),pbr('black_walnut_veneer_01',1.1,rough=.35,tint=(.55,.5,.5))),quad((0,1.6,.75),(3,0,0),(0,2,0),flat([.05,.07,.09],.8)))
    for x,z in TKS:
        S.add(box((x-TW-.02,TY-.05,-TD-.02),(x+TW+.02,TY,TD+.02),blk),box((x-TW-.02,TY+TH,-TD-.02),(x+TW+.02,TY+TH+.035,TD+.02),blk))
        S.add(quad((x,TY+TH/2,TD),(-TW,0,0),(0,TH/2,0),flat([.45,.56,.60],.8)))
        for sx in(-1,1):
            for sz in(-1,1):S.add(box((x+sx*TW-.008,TY,sz*TD-.008),(x+sx*TW+.008,TY+TH,sz*TD+.008),blk))
        S.add(box((x-TW+.02,TY+TH-.012,-TD+.03),(x+TW-.02,TY+TH-.004,TD-.03),flat([.8]*3),em=[9,11,12]))
        for k in range(21):
            y=TY+TH*k/20;l=.075 if k%5==0 else .035;S.add(box((x-TW+.012,y-.0022,-TD-.0035),(x-TW+.012+l,y+.0022,-TD-.002),flat([.02,.03,.04],.6)))
        S.glass+=[quad((x,TY+TH/2,-TD-.001),(TW,0,0),(0,TH/2,0),flat([.5]*3))]
    S.sky=[.02,.025,.03];return S.build({'sky':{'type':'constant','radiance':{'type':'rgb','value':S.sky}},'k':{'type':'rectangle','to_world':T().look_at([-1.8,3.2,-2.4],[0,1.2,0],[0,1,0]).scale([.7,.5,1]),'emitter':{'type':'area','radiance':{'type':'rgb','value':[4,4.6,5.2]}}}})
def frame_wall():
    S=Scene();S.add(quad((0,1.5,0),(3,0,0),(0,2,0),pbr('floral_jacquard',.9,tint=(.42,.62,.60))),quad((0,.0,-2),(3,0,0),(0,0,2),flat([.2,.12,.07],.5)),box((-3,0,-.03),(3,.9,.0),flat([.10,.13,.12],.45)),box((-3,.9,-.05),(3,.95,0),flat([.24,.15,.08],.4)))
    S.put('fancy_picture_frame_02',(0,1.62,-.01),math.pi,1.9,sel=[1]);bk=1.9;S.add(quad((0,1.62-.004*bk,-.01-.009*bk+.004),(-.2*bk,0,0),(0,.255*bk,0),pbr('polar_fleece',3.,tint=(.42,.36,.27))));S.sky=[.02,.022,.03]
    return S.build({'sky':{'type':'constant','radiance':{'type':'rgb','value':S.sky}},'lamp':{'type':'spot','to_world':T().look_at([.15,2.9,-.75],[0,1.55,0],[0,0,1]),'intensity':{'type':'rgb','value':[9,6.6,4.]},'cutoff_angle':40.,'beam_width':14.},'w':{'type':'rectangle','to_world':T().look_at([-2.2,2.0,-2.2],[0,1.4,0],[0,1,0]).scale([.5,.8,1]),'emitter':{'type':'area','radiance':{'type':'rgb','value':[.5,.62,.8]}}}})
def headset(S,x,y,z,ry,on=None):
    M=rig((x,y,z),ry);sh=flat([.62,.63,.64],.32);dk=flat([.05,.052,.058],.55)
    rb(S,(-.095,-.05,0),(.095,.05,.085),.030,sh,M);rb(S,(-.088,-.047,-.035),(.088,.047,.02),.024,dk,M)
    for sx in(-1,1):
        c=M[:3,:3]@np.array([sx*.034,.002,-.040])+M[:3,3];ax=M[:3,:3]@np.array([0,0,-1.])
        m=trimesh.creation.cylinder(radius=.0265,height=.012,sections=64);v=(M[:3,:3]@m.vertices.T).T+c;S.add(mesh(v,m.faces,None,flat([.02,.03,.05],.12)))
        m=trimesh.creation.annulus(.0265,.031,.014,sections=64);v=(M[:3,:3]@m.vertices.T).T+c;S.add(mesh(v,m.faces,None,flat([.30,.31,.33],.4)))
    # strap
    t=np.linspace(0,np.pi,40);R=.105
    pts=np.stack([np.cos(t)*R,np.zeros(40)+.005,.03-np.sin(t)*.0],1)
    a=np.linspace(-np.pi*.02,np.pi*1.02,44);V=[]
    for q in a:
        for h in(-.016,.016):V.append([math.cos(q)*.098,h+.004,.045+math.sin(q)*.16])
    F=[[2*i,2*i+1,2*i+2] for i in range(43)]+[[2*i+1,2*i+3,2*i+2] for i in range(43)];V=np.array(V);S.add(mesh((M[:3,:3]@V.T).T+M[:3,3],F,None,flat([.05,.05,.055],.8)))
def shelf():
    """ten headsets on two dark shelves"""
    S=Scene();wd=pbr('black_walnut_veneer_01',1.2,rough=.4,tint=(.5,.5,.5));S.add(quad((0,1.2,.42),(3,0,0),(0,1.6,0),flat([.07,.10,.12],.8)))
    S.pos=[]
    for j,y in enumerate((.62,.98,1.34,1.70,2.06)):
        S.add(box((-1.2,y-.035,-.02),(1.2,y,.42),wd))
        for i,x in enumerate((-.17,.17)):
            rz=random.Random(j*2+i);ry=rz.uniform(-.16,.16);p=(x+rz.uniform(-.015,.015),y+.052,.12);headset(S,*p,ry);S.pos.append((p,ry))
    S.sky=[.02,.025,.032]
    return S.build({'sky':{'type':'constant','radiance':{'type':'rgb','value':S.sky}},'k':{'type':'rectangle','to_world':T().look_at([-1.4,2.7,-1.6],[0,1.3,.1],[0,1,0]).scale([.5,.8,1]),'emitter':{'type':'area','radiance':{'type':'rgb','value':[26,29,34]}}},'r':{'type':'rectangle','to_world':T().look_at([1.7,1.2,-1.0],[0,1.3,.1],[0,1,0]).scale([.2,1.,1]),'emitter':{'type':'area','radiance':{'type':'rgb','value':[14,10,6]}}}})
def coinmesh(S,M,R=.0125,th=.0021):
    g={'type':'twosided','bsdf':{'type':'roughconductor','specular_reflectance':{'type':'rgb','value':[.86,.80,.68]},'alpha':.16}};n=180;pr=[]
    for r,y in((0,.62),(.30,.62),(.34,.50),(.62,.50),(.66,.66),(.72,.66),(.76,.48),(.90,.48),(.93,1.),(.985,1.),(1.,.85)):pr.append((r*R,y*th/2))
    prof=pr+[(r,-y) for r,y in pr[::-1]];V=[];F=[];k=len(prof)
    for i in range(n):
        a=2*np.pi*i/n
        for j,(r,y) in enumerate(prof):
            q=r
            if 9<=j<=k-10:q=r*(1+.012*(i%2))
            e=0
            if j in(2,3):e=.10*th*max(0,math.cos(a*8))**2
            if k-1-j in(2,3):e=-.10*th*max(0,math.cos(a*5))**2
            V.append([q*math.cos(a),y+e,q*math.sin(a)])
    for i in range(n):
        for j in range(k-1):a_=i*k+j;d=((i+1)%n)*k+j;F+=[[a_,d,a_+1],[a_+1,d,d+1]]
    V=np.array(V);f=lambda M:(M[:3,:3]@V.T).T+M[:3,3];m=mesh(f(M),F,None,g);S.add(m);return m,f
def setmesh(S,m,v):
    p=mi.traverse(m);p['positions']=mi.TensorXf(v.astype(np.float32));p.update();S.sc.parameters_changed(['m'])
def coinpose(t,tf):
    """spins on edge, then leans, wobbles faster and lower, and lies flat at tf"""
    R,th=.0125*3.2,.0021*3.2;u=max(0,(t-(tf-1.05))/1.05)
    tilt=math.pi/2 if u<=0 else (0 if u>=1 else math.pi/2*(1-u)**.62*(1-.12*u));
    w=2*math.pi*3.0;ph=w*min(t,tf-1.05)
    if u>0:v=min(u,1);ph+=w*1.05*(v+1.6*v**3)
    c,s=math.cos(tilt),math.sin(tilt);X=np.array([[1,0,0],[0,c,-s],[0,s,c]]);Y=np.array([[math.cos(ph),0,math.sin(ph)],[0,1,0],[-math.sin(ph),0,math.cos(ph)]]);A=Y@X
    M=np.eye(4);M[:3,:3]=A*3.2;M[:3,3]=[0,R*abs(s)+th/2*abs(c),0];return M
def coin(tf=2.1,bare=False):
    """the junction again, very low; the coin is on a flat stone (drawn 3.2 x real size, like a macro lens)"""
    S=hedge.__wrapped__() if hasattr(hedge,'__wrapped__') else hedge(build=False,bare=bare);o=np.array([6,0.,11.9])
    S.add(box(o-[.17,.0,.15],o+[.17,.035,.17],pbr('stone_tile_wall',3.,tint=(1.1,1.1,1.05))));A=np.eye(4);A[:3,3]=o+[0,.035,0]
    if tf is None:return S.build(S.ex)
    S.m,f=coinmesh(S,A@coinpose(0,tf));S.coin=lambda t:setmesh(S,S.m,f(A@coinpose(t,tf)));S.o=S.o;S.c=o;return S.build(S.ex)
if __name__=='__main__':
    import sys,PIL.Image as I
    f=lambda S,c,ex=.7,spp=16,W=270:(tone(shoot(S,c,270,480,spp,depth=4),ex)*255).astype(np.uint8);o=[]
    for n in sys.argv[2:]:
        if n=='g':G=gallery();o+=[f(G,((0,1.6,1.5),(0,1.45,8),70)),f(G,((6,1.6,8.2),(6,1.4,14),70))];del G
        if n=='h':G=hedge();o+=[f(G,((6,1.6,8.2),(6,1.4,14),70)),f(G,((3,18,-4),(3,0,5.2),50))];del G
        if n=='f':G=frame_wall();o+=[f(G,((.5,1.5,-2.0),(0,1.6,0),50))];del G
        if n=='s':G=shelf();o+=[f(G,((-.1,1.40,-.95),(0,1.34,0),52)),f(G,((-.1,1.42,-.50),(.0,1.36,.1),50))];del G
        if n=='l':G=levels();o+=[f(G,((.03,1.50,-2.95),(0,1.18,0),45),.8)]
        if n=='c':G=coin();o+=[f(G,((6.03,.14,11.58),(6,.075,12.0),46))];G.coin(1.75);o+=[f(G,((6.03,.14,11.58),(6,.075,12.0),46))];G.coin(3);o+=[f(G,((6.03,.14,11.58),(6,.075,12.0),46))];del G
    I.fromarray(np.concatenate(o,1)).save(sys.argv[1])
