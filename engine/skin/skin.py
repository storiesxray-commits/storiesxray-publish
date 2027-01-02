"""SKIN (xr082): a forearm seen so close that it is a place; the ink in it is alive.
Arm: MakeHuman base mesh and its young / old shapes (CC0). Skin, hair, tattoo and ink: ours. Path traced with Mitsuba 3 + OIDN.
Arm frame: +x elbow to wrist, +z the side we look at, metres. Skin uv: u = x, v = the way around the arm, both in metres (v=0 facing us)."""
import os,sys,numpy as np,cv2
from scipy.ndimage import gaussian_filter,map_coordinates,distance_transform_edt
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../marble'); import studio as Z
mi=Z.mi;T=Z.T;ss=Z.ss; ARM=HERE+'/a/arm.npz'; D=np.load(ARM); F=D['F']; U0,U1,VW=-.06,.34,.24; PX=10000   # texture window and pixels per metre
NX,NY=int((U1-U0)*PX),int(VW*PX)
def frame_uv(P):
    x=P[:,0]; b=np.linspace(-.13,.30,30); c=[P[(x>a-.012)&(x<a+.012)] for a in b]; yc=np.array([(q[:,1].min()+q[:,1].max())/2 for q in c]); zc=np.array([(q[:,2].min()+q[:,2].max())/2 for q in c]); r=np.array([np.hypot(q[:,1]-q[:,1].mean(),q[:,2]-q[:,2].mean()).mean() for q in c]); k=lambda a:np.interp(x,b,gaussian_filter(a,1.5))
    return np.stack([x,np.arctan2(P[:,1]-k(yc),P[:,2]-k(zc))*k(r)],1)
def fract(n,m,seed,blur=0):
    r=np.random.default_rng(seed).random((m,max(2,int(m*n[1]/n[0])))).astype(np.float32); r=gaussian_filter(r,blur) if blur else r; return cv2.resize(r,(n[1],n[0]),interpolation=cv2.INTER_CUBIC)
_c={}
def relief(age): return _rel(age) if age in(0,1) else _rel(0)*(1-age)+_rel(1)*age
def albedo(age): return _alb(age) if age in(0,1) else _alb(0)*(1-age)+_alb(1)*age
def _rel(age):
    """micro height of skin (0..1 about .5): cells between fine furrows, longer creases with age, pores"""
    if ('h',age) in _c: return _c['h',age]
    S=(NY,NX); r=np.random.default_rng(4); out=0
    for d,w in((.00072,.55),(.00044,.45)):                             # furrow nets
        n=int(NX*NY/(d*PX)**2); P=np.stack([r.random(n)*NX,r.random(n)*NY*(1.45 if d>.0006 else 1.15)],1); t=cKDTree(P); yy,xx=np.mgrid[0:NY:2,0:NX:2]; q=np.stack([xx.ravel(),yy.ravel()*(1.45 if d>.0006 else 1.15)],1).astype(np.float32); e,_=t.query(q,k=2,workers=-1); c=((e[:,1]-e[:,0])/(d*PX)).reshape(xx.shape).astype(np.float32); out=out+w*cv2.resize(1-np.exp(-(c/.16)**1.2),(NX,NY))
    f=fract(S,90,5); cr=np.abs(fract((NY,NX),70,6)-.5)*2; out=out*(.75+.5*f)-.35*age*np.exp(-(cr/.05)**1.2)
    if age>0:
        yy,xx=np.mgrid[0:NY:3,0:NX:3].astype(np.float32); g=0             # crepe: fine folds across the arm, in two slanted families, bent by the skin
        wb=(fract(yy.shape,24,31)-.5)*150
        for an,w0,sd in((74,.0010,32),(116,.0012,33),(95,.0019,34)): u=(xx*np.sin(np.radians(an))+yy*np.cos(np.radians(an))+wb)/(w0*PX); n_=map_coordinates(gaussian_filter(np.random.default_rng(sd).random((int(NX/40)+80,3200)).astype(np.float32),(3.,.7)),[((yy*.9+xx*.1)/60)%(NX/40),(u*2)%3199],order=1); n_=(n_-n_.mean())/n_.std(); g=g+np.clip(n_,-2.2,1.2)*(.55+w0*120)
        out=out+age*.15*cv2.resize(g,(NX,NY),interpolation=cv2.INTER_CUBIC)
    _c['h',age]=gaussian_filter(out.astype(np.float32),1.); return _c['h',age]
def plain(age):
    _alb(0),_alb(1); return _c['plain',0]*(1-age)+_c['plain',1]*age
def _alb(age):
    if ('a',age) in _c: return _c['a',age]
    S=(NY,NX); lo=fract(S,9,1)-.5; mid=fract(S,34,2)-.5; hi=fract(S,230,3)-.5; y=np.float32([.735,.505,.395]); o=np.float32([.70,.46,.365]); c=(y*(1-age)+o*age)[None,None]*np.ones((NY,NX,1),np.float32)
    c=c*(1+(lo*.10+mid*.09)[...,None]*np.float32([.55,1.,1.05])); red=np.clip(mid+.35*hi,0,1)*.28*(1+.5*age); c=c*(1-red[...,None]*np.float32([.12,.55,.52]))
    h=_rel(age); c=c*(.955+.05*np.clip(h,0,1.1))[...,None]; r=np.random.default_rng(8); m=np.zeros((NY//2,NX//2),np.float32)
    for k in range(int(60+520*age)): a=r.random()**3.4; cv2.ellipse(m,(int(r.random()*NX/2),int(r.random()*NY/2)),(int(2+(5+24*age)*a),int(2+(4+17*age)*a)),float(r.random()*180),0,360,float(.15+.50*r.random()**1.3),-1,cv2.LINE_AA)
    m=cv2.resize(gaussian_filter(m,1.6),(NX,NY)); m=m*(.7+.6*(hi+.5)); c=c*(1-m[...,None]*np.float32([.30,.48,.60]))
    v=np.zeros((NY//4,NX//4),np.float32)                             # veins
    for k in range(7):
        x=np.linspace(0,NX/4,60); yv=NY/8+(k-3)*.019*PX/4+np.cumsum(r.normal(size=60))*3.2+20*np.sin(x/180+k*2); cv2.polylines(v,[np.int32(np.stack([x,gaussian_filter(yv,2)],1))],False,float(.5+.5*r.random()),int(6+5*r.random()),cv2.LINE_AA)
    v=cv2.resize(gaussian_filter(v,4.),(NX,NY))*(.13+.13*age); _c['v',age]=v; c=c*(1-v[...,None]*np.float32([.95,.42,.25])); _c['plain',age]=np.clip(c,0,1); c=mark(c,age); _c['a',age]=np.clip(c,0,1); return _c['a',age]
SCAR=np.array([[.1835,-.0165],[.1795,-.0085],[.1785,.0000],[.1800,.0075]])  # the same scar on the young arm and on the old one: it is the same person
def mark(c,age):
    from scipy.interpolate import splprep,splev
    k,_=splprep(SCAR.T,s=0); q=np.array(splev(np.linspace(0,1,80),k)).T; m=np.zeros((NY,NX),np.float32); P=np.int32(np.stack([(q[:,0]-U0)*PX,(q[:,1]+VW/2)*PX],1)*16); cv2.polylines(m,[P],False,1.,17,cv2.LINE_AA,4); 
    for i in(14,30,46,62): t=q[i+1]-q[i-1]; t/=np.linalg.norm(t); n=np.array([-t[1],t[0]])*.0026; w=[(q[i]-n-[U0,-VW/2])*PX*16,(q[i]+n-[U0,-VW/2])*PX*16]; cv2.line(m,tuple(int(x) for x in w[0]),tuple(int(x) for x in w[1]),1.,8,cv2.LINE_AA,4)
    e=gaussian_filter(m,14.)*1.3; m=gaussian_filter(m,2.2); c=c*(1-np.clip(e,0,1)[...,None]*np.float32([.10,.46,.42])); return c*(1-m[...,None]*.80)+m[...,None]*.80*np.float32([.95,.74,.68])
FONT=HERE+'/a/Rye-Regular.ttf'
def design(word='FOREVER',S=2400,span=.088):
    """classic heart and banner. returns (line, red, gold) coverage maps, S px wide = span metres"""
    from PIL import Image,ImageDraw,ImageFont
    k=2; n=S*k; im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); L=Image.new('L',(n,n),0); l=ImageDraw.Draw(L); R=Image.new('L',(n,n),0); rr=ImageDraw.Draw(R)
    t=np.linspace(0,2*np.pi,400); hx=16*np.sin(t)**3; hy=-(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)); H=[(n/2+a*n*.0262,n*.455+b*n*.0262) for a,b in zip(hx,hy)]; rr.polygon(H,fill=255); l.line(H+H[:2],fill=255,width=int(n*.0125),joint='curve')
    for q in(.86,): pass
    x=np.linspace(-.46,.46,200); mid=.545+.055*np.cos(x/.46*np.pi)*-1+.03; hh=.088; up=[(n*(.5+a),n*(b-hh)) for a,b in zip(x,mid)]; dn=[(n*(.5+a),n*(b+hh)) for a,b in zip(x,mid)]
    for s in(-1,1):                                                   # folded ends of the banner
        xe=.5+s*.46; ye=mid[-1]; P=[(xe-s*.085,ye-hh*.35),(xe-s*.085,ye+hh*1.62),(xe+s*.035,ye+hh*1.75),(xe-s*.012,ye+hh*1.0),(xe+s*.035,ye+hh*.15)]; P=[(n*a,n*b) for a,b in P]; d.polygon(P,fill=255); rr.polygon(P,fill=0); l.polygon(P,fill=0); l.line(P+P[:2],fill=255,width=int(n*.0095),joint='curve'); Q=[(n*(xe-s*.085),n*(ye+hh)),(n*(xe-s*.085),n*(ye+hh*1.62)),(n*xe,n*(ye+hh))]; l.polygon(Q,fill=255)
    B=up+dn[::-1]; rr.polygon(B,fill=0); l.polygon(B,fill=0); l.line(B+B[:2],fill=255,width=int(n*.0125),joint='curve'); d.polygon(B,fill=255)
    f=ImageFont.truetype(FONT,int(n*.135)); g=[ (c,f.getlength(c)) for c in word]; tot=sum(a for _,a in g)*1.06; fs=.80*n/tot; f=ImageFont.truetype(FONT,int(n*.135*min(fs,1.15))); g=[(c,f.getlength(c)) for c in word]; tr=n*.012; tot=sum(a for _,a in g)+tr*(len(word)-1); cx=n/2-tot/2; LT=[]
    for c,a in g:
        u=(cx+a/2)/n-.5; b=float(np.interp(u,x,mid)); sl=float(np.interp(u+.02,x,mid)-np.interp(u-.02,x,mid))/.04; t_=Image.new('L',(int(a*2),int(n*.3)),0); ImageDraw.Draw(t_).text((int(a),int(n*.15)),c,font=f,fill=255,anchor='mm'); t_=t_.rotate(-np.degrees(np.arctan(sl)),resample=Image.BICUBIC); L.paste(255,(int(cx+a/2-t_.width/2),int(n*b-t_.height/2)),t_); cx+=a+tr
    s_=lambda q:np.float32(q.resize((S,S),Image.LANCZOS))/255; l,r_,b_=s_(L),s_(R),s_(im); yy,xx=np.mgrid[0:S,0:S]/S; dd=distance_transform_edt(r_>.5)/S; sh=np.clip(1-dd/.055,0,1)**1.3*.75+.0; hl=np.exp(-(((xx-.33)/.035)**2+((yy-.22)/.06)**2)); rng=np.random.default_rng(3); whip=(rng.random((S,S))<sh*.9).astype(np.float32)
    return dict(line=l,red=r_*(1-.55*hl),shade=gaussian_filter(whip,1.2)*r_,ban=b_*(1-l))
def tattoo(c,M,at=(.125,.0),span=.088,rot=90.,amt=1.,age=0.):
    """ink the skin map c with design M, centre at (u,v) metres"""
    S=M['line'].shape[0]; x0=(at[0]-U0)*PX; y0=(at[1]+VW/2)*PX; A=cv2.getRotationMatrix2D((S/2,S/2),rot,span*PX/S); A[:,2]+=[x0-S/2,y0-S/2]; w=lambda m,b:gaussian_filter(cv2.warpAffine(m,A,(NX,NY),flags=cv2.INTER_AREA),b+3*age)
    gr=.90+.16*relief(age)-.02; l=np.clip(w(M['line'],1.3)*gr*amt,0,1); r=np.clip(w(M['red'],1.6)*gr*amt*.92,0,1); s=np.clip(w(M['shade'],1.1)*.85*amt,0,1); b=np.clip(w(M['ban'],1.6)*amt*.35,0,1); hal=w(M['line'],11.)*.20*amt
    ink=lambda c,m,k:c*(1-m[...,None])+c*np.float32(k)*m[...,None]; c=ink(c,b,(1.10,1.16,1.10)); c=ink(c,r,(.80,.10,.12)); c=ink(c,s,(.16,.07,.09)); c=ink(c,hal,(.55,.70,.85)); return ink(c,l,(.045,.060,.085))
def save(n,a,g=True): p=f'{Z.TMP}/{n}_{os.getpid()}.png'; a=np.clip(a,0,1); a=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055) if g else a; cv2.imwrite(p,np.uint8(a[...,::-1]*255+.5) if a.ndim==3 else np.uint16(a*65535)); return p
def arm(o,c,age=0.,name='arm',pos=None):
    P=D['young']*(1-age)+D['old']*age if pos is None else pos; uv=frame_uv(D['young']); q=np.stack([(uv[:,0]-U0)/(U1-U0),1-(uv[:,1]+VW/2)/VW],1); bt=lambda p,raw=False:{'type':'bitmap','filename':p,'raw':raw,'wrap_mode':'mirror'}
    h=relief(age); hp=save('h',np.clip(h*.6+.2,0,1),False); b={'type':'principled','base_color':bt(save('c',c)),'roughness':.43,'specular':.45,'flatness':0.,'sheen':.25,'sheen_tint':.6}; b=mi.load_dict({'type':'twosided','b':{'type':'bumpmap','t':bt(hp,True),'scale':.00030*(1+1.6*age),'b':b}}); o[name]=Z.shape(name,P,F,q,b); return P,uv
def hair(o,P,uv,n=1500,seed=2,grey=0.,keep=None):
    """fine hair lying along the arm"""
    r=np.random.default_rng(seed); N=Z.normals(P,F); ok=np.where((P[:,0]>-.03)&(P[:,0]<.27)&(N[:,2]>-.2)&(r.random(len(P))<.9*np.clip(.35+np.abs(uv[:,1])/.035,0,1)))[0]; I=r.choice(ok,n); L=[]
    for i in I:
        if keep is not None and not keep(uv[i]): continue
        p=P[i].astype(float); nn=N[i]; t=np.array([.86+.1*r.normal(),.30*np.sign(uv[i,1]+.004)+.30*r.normal(),0]); t-=nn*(t@nn); t/=np.linalg.norm(t); ln=.006+.011*r.random(); s=np.linspace(0,1,6)[:,None]; w=.00002+.000014*r.random(); q=p+t*ln*s+nn*ln*(.50*s-.42*s**2)+r.normal(size=3)*.0012*s**2; L.append('\n'.join('%.6f %.6f %.6f %.7f'%(*a,w*(1.05-k/5.5)) for k,a in enumerate(q)))
    p=f'{Z.TMP}/hair_{os.getpid()}.txt'; open(p,'w').write('\n\n'.join(L)+'\n'); col=np.float32([.085,.055,.04])*(1-grey)+np.float32([.55,.53,.50])*grey; o['hair']=mi.load_dict({'type':'bsplinecurve','filename':p,'bsdf':{'type':'principled','base_color':{'type':'rgb','value':[float(x) for x in col]},'roughness':.4,'specular':.5}})
INK=lambda:Z.memo(('b','ink'),lambda:mi.load_dict({'type':'principled','base_color':{'type':'rgb','value':[.006,.007,.010]},'roughness':.07,'specular':.6,'clearcoat':1.,'clearcoat_gloss':.95}))
def lights(o,k=1.,warm=(1.,.90,.78)):
    def q(n,at,to,s,c,e): o[n]=mi.load_dict({'type':'rectangle','to_world':T().look_at(list(at),list(to),[0,0,1]).scale([s[0],s[1],1]),'emitter':{'type':'area','radiance':{'type':'rgb','value':[float(a*e) for a in c]}}})
    q('key',(.02,-.46,.30),(.13,0,.03),(.08,.13),warm,40*k); q('fill',(.45,.38,.42),(.13,0,0),(.22,.22),(.55,.72,1.),1.1*k); q('rim',(.10,.34,.05),(.13,0,.03),(.20,.03),(.60,.80,1.),9*k)
def render(o,cam,fov,W,H,spp=12,env=('artist_workshop',.25,0.),up=(1,0,0),lens=0.,focus=.3,seed=0,depth=6,guides=False):
    a,t=cam; d={'type':'scene','integrator':{'type':'aov','aovs':'al:albedo,nn:sh_normal,uu:uv','img':{'type':'path','max_depth':depth}},'env':Z.memo(('env',)+tuple(env[1:]),lambda:mi.load_dict({'type':'envmap','filename':f'{Z.PH}/{env[0]}_4k.hdr','scale':float(env[1]),'to_world':T().rotate([0,0,1],env[2]).rotate([1,0,0],90)})),**o}
    d['sensor']={'type':'thinlens' if lens else 'perspective','fov':float(fov),'fov_axis':'y','near_clip':.004,'far_clip':60,'to_world':T().look_at([float(x) for x in a],[float(x) for x in t],list(up)),'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'box'},'pixel_format':'rgb'},'sampler':{'type':'independent','sample_count':spp},**({'aperture_radius':float(lens),'focus_distance':float(focus)} if lens else {})}
    a=np.nan_to_num(np.array(mi.render(mi.load_dict(d),spp=spp,seed=seed)).astype(np.float32)); c=np.ascontiguousarray(np.minimum(a[...,:3],25)); c=np.nan_to_num(Z.denoise(c,np.ascontiguousarray(a[...,3:6]),np.ascontiguousarray(a[...,6:9]))); return (c,a) if guides else c
_g=[gaussian_filter(np.random.default_rng(50+k).random((40,40,40)).astype(np.float32),1.2,mode='wrap') for k in range(3)]; _g=[(g-g.mean())/g.std() for g in _g]
def flow(P,f=55.,t=0.):                                              # a smooth swirling field without sources
    e=.25; s=lambda k,Q:map_coordinates(_g[k],((Q*f+np.array([0,0,t*1.5]))%40).T,order=1,mode='grid-wrap'); E=np.eye(3)*e/f; d=lambda k,a:(s(k,P+E[a])-s(k,P-E[a]))/(2*e); return np.stack([d(2,1)-d(1,2),d(0,2)-d(2,0),d(1,0)-d(0,1)],1)
def strands(S,N,age,lift=.022,drift=(.060,0,0),t=0.,steps=26,seed=0):
    """threads of ink leaving the skin. S start points, N normals, age 0..1 how far each has gone. returns list of (points, radii)"""
    r=np.random.default_rng(seed); n=len(S); ph=r.random(n); P=S.astype(float).copy(); L=[P.copy()]; h=1/steps
    for k in range(steps):
        u=k*h; v=N*lift*(.55+.9*ph)[:,None]*(1.25-.6*u)+np.array(drift)*(.3+1.4*u)+flow(P,38.,t)*.055*min(1,u*2.2); P=P+v*h; L.append(P.copy())
    return np.stack(L,1),ph
def ink_mesh(C,res=.00022,k=.0006):
    """capsules (a,b,ra,rb) melted into one liquid surface"""
    from skimage.measure import marching_cubes
    a,b,ra,rb=C; lo=np.minimum(a,b).min(0)-.004; hi=np.maximum(a,b).max(0)+.004; n=np.int32((hi-lo)/res)+1; f=np.full(n,.02,np.float32)
    for i in range(len(a)):
        m=max(ra[i],rb[i])+.0012; l=np.maximum(np.int32((np.minimum(a[i],b[i])-m-lo)/res),0); h=np.minimum(np.int32((np.maximum(a[i],b[i])+m-lo)/res)+2,n); g=np.stack(np.meshgrid(*[np.arange(l[q],h[q])*res+lo[q] for q in range(3)],indexing='ij'),-1).astype(np.float32); ab=(b[i]-a[i]).astype(np.float32); u=np.clip(((g-a[i])@ab)/max(ab@ab,1e-12),0,1); dd=np.linalg.norm(g-a[i]-u[...,None]*ab,axis=-1)-(ra[i]*(1-u)+rb[i]*u); w=f[l[0]:h[0],l[1]:h[1],l[2]:h[2]]; q=np.clip(.5+.5*(w-dd)/k,0,1); w[:]=w*(1-q)+dd*q-k*q*(1-q)
    V,Fm,_,_=marching_cubes(f,0.,spacing=(res,)*3); return (V+lo).astype(np.float32),Fm
def escape(M,P,uv,at,span,rot,gone,t=0.,n=150,seed=1):
    """gone: function (x,y in 0..1 of the design) -> 0..1 how long ago that bit of line came loose. returns capsules"""
    S=M['line'].shape[0]; r=np.random.default_rng(seed); ys,xs=np.where(M['line'][::6,::6]>.6); i=r.choice(len(ys),min(n*6,len(ys)),replace=False); x=xs[i]*6/S; y=ys[i]*6/S; g=gone(x,y); ok=np.where(g>0)[0][:n]; x,y,g=x[ok],y[ok],g[ok]
    A=cv2.getRotationMatrix2D((.5,.5),rot,span); A[:,2]+=[at[0]-.5,at[1]-.5]; q=np.stack([x,y,np.ones_like(x)],1)@A.T*[1,-1]; kk=('t3',round(float(P[:,2].sum()),3)); _c[kk]=_c.get(kk) or (cKDTree(uv[P[:,2]>0]),np.where(P[:,2]>0)[0]); I=_c[kk][1][_c[kk][0].query(q)[1]]; N=Z.normals(P,F)[I]; L,ph=strands(P[I],N,g,t=t,seed=seed); a=[];b=[];ra=[];rb=[]
    K=L.shape[1]-1
    for j in range(len(I)):
        e=g[j]*K; s0=max(0,e-K*(.34+.3*ph[j])) if g[j]>.45 else 0.; at_=lambda u:np.array([np.interp(u,np.arange(K+1),L[j,:,c]) for c in range(3)]); T_=np.linspace(s0,e,9); pts=[at_(u) for u in T_]; w=.00022+.00042*ph[j]**3
        for m in range(8): u0,u1=m/8,(m+1)/8; rr=lambda u:w*(.55+.5*np.sin(u*9+ph[j]*9)**2)*(1.6 if u==0 and s0==0 else 1)+(w*(1.6+1.5*ph[j])*max(0,(u-.70)/.30)**.8 if ph[j]>.3 else 0); a.append(pts[m]);b.append(pts[m+1]);ra.append(rr(u0));rb.append(rr(u1))
    return tuple(np.float32(v) for v in(a,b,ra,rb))
