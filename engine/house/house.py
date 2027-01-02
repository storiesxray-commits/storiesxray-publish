"""The empty house of xr071: a night hallway with real light transport (Mitsuba, engine/rooms/lib.py) and a wave of sound that runs along its surfaces.
copy engine/rooms/*.py and this file to /tmp/w65.  /opt/rt/bin/python house.py <shot> [--stills t,..]"""
import sys,subprocess
from props import *
HB,HT_,LZ=.98,2.55,9.4     # half width, height, length
def panel_door(S,M,w,h,b,knob):
    """a painted panelled door, hinge at local x=0, opening along +x, thickness .04"""
    f=lambda lo,hi,r=.004:rb(S,lo,hi,r,b,M)
    st=.11;f((0,0,-.02),(st,h,.02));f((w-st,0,-.02),(w,h,.02))
    for y0,y1 in((0,.2),(.92,1.04),(h-.12,h)):f((st-.002,y0,-.02),(w-st+.002,y1,.02))
    f((w/2-.045,.2,-.019),(w/2+.045,h-.12,.019))
    for x0,x1 in((st,w/2-.045),(w/2+.045,w-st)):
        for y0,y1 in((.2,.92),(1.04,h-.12)):f((x0-.002,y0-.002,-.009),(x1+.002,y1+.002,.009));f((x0+.045,y0+.045,-.016),(x1-.045,y1-.045,.016),.006)
    for s in(-1,1):
        P_=[(0,0),(.026,0),(.026,.006),(.012,.008),(.011,.03),(.024,.040),(.030,.052),(.026,.064),(.012,.070),(0,.0705)];m=np.array(P_);V=[];F=[];n=40
        for i in range(n):
            a=2*np.pi*i/n;V+=[[r*math.cos(a)+w-.055,r*math.sin(a)+1.0,s*(.02+z)] for r,z in m]
        for i in range(n):
            for j in range(len(m)-1):a=i*len(m)+j;d=((i+1)%n)*len(m)+j;F+=[[a,a+1,d],[a+1,d+1,d]]
        V=np.array(V);S.add(mesh((M[:3,:3]@V.T).T+M[:3,3],F,None,knob))
def casing(S,side,z,w,h,b):
    x=side*HB
    for z0,z1,y0,y1 in((z-w/2-.09,z-w/2,0,h+.09),(z+w/2,z+w/2+.09,0,h+.09),(z-w/2-.09,z+w/2+.09,h,h+.09)):S.add(box((min(x,x-side*.022),y0,z0),(max(x,x-side*.022),y1,z1),b))
DOORS=[(-1,2.1,None),(1,3.7,-.62),(-1,5.5,None),(1,7.2,None)]     # side, z, opening angle (None = closed)
def house(lamp=1.,moon=1.,ajar=-.62):
    S=Scene();wall=pbr('red_brick_plaster_patch_02',.32,tint=(1.55,1.6,1.62)) if False else flat([.50,.55,.55],.85);white=flat([.62,.62,.60],.42);brass=flat([.62,.44,.20],.28,metal=1.);W_=.84;Hh=2.06
    S.add(quad((0,0,LZ/2),(HB,0,0),(0,0,-LZ/2),pbr('laminate_floor_02',.55,rough=.30,tint=(.80,.62,.48)),uv=1),quad((0,HT_,LZ/2),(HB,0,0),(0,0,LZ/2),flat([.60,.61,.60],.9)))
    for sd in(-1,1):
        x=sd*HB;zz=[0.]+sorted(q for s,z,a in DOORS if s==sd for q in(z-W_/2,z+W_/2))+[LZ]
        for i in range(0,len(zz),2):S.add(quad((x,HT_/2,(zz[i]+zz[i+1])/2),(0,0,(zz[i+1]-zz[i])/2),(0,HT_/2,0),wall));S.add(box((min(x,x-sd*.016),0,zz[i]),(max(x,x-sd*.016),.13,zz[i+1]),white));S.add(box((min(x,x-sd*.012),.90,zz[i]),(max(x,x-sd*.012),.94,zz[i+1]),white))
        for s,z,a in DOORS:
            if s!=sd:continue
            S.add(quad((x,(HT_+Hh)/2,z),(0,0,W_/2),(0,(HT_-Hh)/2,0),wall));casing(S,sd,z,W_,Hh,white)
            a_=ajar if a is not None else None;M=np.eye(4)
            if a_ is None:M=rig((x+sd*.03,0,z-W_/2),-math.pi/2)
            else:M=rig((x+sd*.17,0,z-W_/2-.01),-math.pi/2+sd*1.75)           # hinged at the near side, swung into the room
            panel_door(S,M,W_,Hh,white,brass)
            if a_ is None:S.add(box((min(x+sd*.055,x+sd*.09),-.02,z-W_/2-.1),(max(x+sd*.055,x+sd*.09),Hh+.1,z+W_/2+.1),flat([.02]*3,.9)));continue
            for z_ in(z-W_/2-.035,z+W_/2):S.add(box((min(x,x+sd*.15),0,z_),(max(x,x+sd*.15),Hh,z_+.035),white))
            S.add(box((min(x,x+sd*.15),Hh,z-W_/2-.035),(max(x,x+sd*.15),Hh+.035,z+W_/2+.035),white))
            # the lit room behind: floor, walls, a lamp out of sight
            S.add(quad((x+sd*1.6,0,z+.2),(1.6,0,0),(0,0,-1.8),pbr('laminate_floor_02',.55,rough=.35,tint=(.80,.62,.48)),uv=1),quad((x+sd*3.2,HT_/2,z+.2),(0,0,1.8),(0,HT_/2,0),flat([.55,.45,.36],.9)),quad((x+sd*1.6,HT_/2,z+2.0),(1.6,0,0),(0,HT_/2,0),flat([.55,.45,.36],.9)),quad((x+sd*1.6,HT_/2,z-1.6),(1.6,0,0),(0,HT_/2,0),flat([.55,.45,.36],.9)),quad((x+sd*1.6,HT_,z+.2),(1.6,0,0),(0,0,1.8),flat([.6,.58,.54],.9)))
            S.add(cyl((x+sd*1.5,1.25,z-.75),.17,.24,flat([.9]*3),48,em=[46*lamp,26*lamp,11*lamp]))
    for sd in(-1,1):   # outer skin: no moonlight through the joints
        zz=[-.1]+[q for s,z,a in DOORS if s==sd and a is not None for q in(z-W_/2-.04,z+W_/2+.04)]+[LZ+.0]
        for i in range(0,len(zz),2):S.add(box((min(sd*(HB+.10),sd*(HB+.14)),-.05,zz[i]),(max(sd*(HB+.10),sd*(HB+.14)),HT_+.05,zz[i+1]),flat([.02]*3,.9)))
    S.add(box((-HB-.14,-.06,-.1),(HB+.14,-.02,LZ),flat([.02]*3,.9)),box((-HB-.14,HT_+.02,-.1),(HB+.14,HT_+.06,LZ),flat([.02]*3,.9)))
    # near wall and the far end: a tall window with the moon behind it
    S.add(quad((0,HT_/2,0),(HB,0,0),(0,HT_/2,0),wall));wx,wy0,wy1=.42,.75,2.15
    for x0,x1,y0,y1 in((-HB,-wx,0,HT_),(wx,HB,0,HT_),(-wx,wx,0,wy0),(-wx,wx,wy1,HT_)):S.add(quad(((x0+x1)/2,(y0+y1)/2,LZ),((x1-x0)/2,0,0),(0,(y1-y0)/2,0),wall))
    for a in((-wx-.07,wy0-.07,-wx,wy1+.07),(wx,wy0-.07,wx+.07,wy1+.07),(-wx-.07,wy1,wx+.07,wy1+.07),(-wx-.10,wy0-.06,wx+.10,wy0)):S.add(box((a[0],a[1],LZ-.03),(a[2],a[3],LZ+.02),white))
    for a in((-.012,wy0,.012,wy1),(-wx,1.20,wx,1.224),(-wx,1.67,wx,1.694)):S.add(box((a[0],a[1],LZ+.0),(a[2],a[3],LZ+.03),white))
    # sheer curtains pushed to the sides
    for sd in(-1,1):
        n,k=120,14;u=np.linspace(0,1,n);V=[];F=[]
        for j in range(k):
            y=2.32*(1-j/(k-1))+.03
            for i in range(n):V.append([sd*(.30+.40*u[i]),y,LZ-.10+.030*math.sin(u[i]*46+j*.05)])
        for j in range(k-1):
            for i in range(n-1):a=j*n+i;F+=[[a,a+1,a+n],[a+1,a+n+1,a+n]]
        S.add(mesh(np.array(V),F,None,two({'type':'diffuse','reflectance':{'type':'rgb','value':[.42,.46,.48]}})))
    S.add(box((-.8,2.34,LZ-.115),(.8,2.365,LZ-.09),brass))
    # life: a console with a plant, pictures, a runner on the floor
    S.put('ClassicConsole_01',(-HB+.21,0,3.8),math.pi/2,.92);S.put('potted_plant_04',(-HB+.22,.80,3.55),1.,1.1)
    for x_,z,w_,h_,k in((-HB+.013,3.8,.62,.46,1),(HB-.013,5.35,.44,.60,3),(HB-.013,1.5,.52,.40,2)):picture(S,(x_,1.55,z),(1 if x_<0 else -1,0),w_,h_,k)
    S.put('potted_plant_02',(.70,0,8.75),1.2,.95)
    S.add(box((-.40,.0006,1.0),(.40,.008,8.0),pbr('poly_wool_herringbone',3.,tint=(.75,.38,.32))))
    S.sky=[.55*moon,.80*moon,1.15*moon]
    return S.build({'sky':{'type':'constant','radiance':{'type':'rgb','value':S.sky}},'moon':{'type':'directional','direction':[.10,-.44,-1.],'irradiance':{'type':'rgb','value':[7.5*moon,10.5*moon,14*moon]}}})
def wave(src,r,w=.34,k=1.,col=(.30,1.,.78),teeth=3):
    """a shell of sound: where it cuts walls, floor and things, thin bright lines, strongest at the front"""
    def f(si,al,ok):
        d=dr.norm(si.p-mi.Point3f(*map(float,src)))-float(r);e=dr.exp(-dr.square(d/w))*dr.select(d<0,1,dr.exp(-dr.square(d/(w*.18))));c=.5+.5*dr.cos(d*2*math.pi/(w*.62));l=c*c*c*c;l=l*l
        g=(l*2.1+.16)*e*k/(.55+.24*r);return mi.Color3f(*col)*(g*(.10+dr.mean(al)*1.1))*dr.select(ok,1,0)
    return f
io=lambda a,b,x:(lambda q:q*q*q*(q*(q*6-15)+10))(min(max((x-a)/(b-a),0),1))
ss_=lambda a,b,x:(lambda q:q*q*(3-2*q))(min(max((x-a)/(b-a),0),1))
def s03(t):   # his own voice (white = a real sound) runs ahead of us; the only open door shows a bare room
    k=io(-1.2,4.9,t);z=.45+2.05*k;p=io(2.3,4.1,t);cam=((.05-.28*p,1.46,z),(.0+.80*p,1.16-.02*p,z+3.2-1.75*p),58)
    L=[wave((0,1.35,.2),(t-t0)*4.6+.75,w=.40,k=2.3*k_*ss_(0,.18,t-t0),col=(1.,.84,.58)) for t0,k_ in((.23,1.),(1.85,.8)) if 0<(t-t0)*5.2<12]
    f=(lambda si,al,ok:sum((w(si,al,ok) for w in L[1:]),L[0](si,al,ok))) if L else None
    return cam,f
def s38(t):   # the same hallway; the call comes from the dark end and nothing moves
    cam=((.03,1.20-.10*io(-.5,2.6,t),.55+.35*io(-.6,2.8,t)),(-.02,1.12,9.4),57);r=(t-.20)*4.75
    return cam,(wave((0,1.2,9.3),r,w=.42,k=1.75*ss_(0,.35,t-.20)*(1+.9*ss_(5,8.5,r)))if r>0 else None)
def s30h(t):   # short cut: the quiet house, nothing in it; the camera walks in slowly
    return ((.16,1.38,.45+.34*t),(-.02,1.14,9.4),57),None
def s02h(t):   # the head turns to look for whoever called: an open door, an empty room, an empty hallway
    k=io(-.25,1.35,t);return ((-.18+.16*k,1.50,.50+.10*t),(.98-1.0*k,1.30-.14*k,3.5+5.9*k),60),None
zw=lambda t:4.55-.55*t
WY=1.92   # height of the word
def s01h(t):   # the house is empty and it says his name: letters of light come down the hallway and light the walls as they pass
    z=zw(t);cam=((.02,1.42,.35+.42*t),(0,1.36,9.4),58);L=[(x,WY,z) for x in np.linspace(-.58,.58,7)]
    def f(si,al,ok):
        o=mi.Float(0)
        for p in L:
            v=mi.Point3f(*map(float,p))-si.p;d2=dr.squared_norm(v);o=o+dr.abs(dr.dot(si.sh_frame.n,v/dr.sqrt(d2)))/(d2+.03)
        return al*mi.Color3f(.42,1.,.84)*(o*.021)*dr.select(ok,1,0)
    return cam,f
def word(im,cam,z,w='Danny',width=1.42):   # im: linear picture, float
    from PIL import Image,ImageDraw,ImageFont
    H_,W_=im.shape[:2];f=ImageFont.truetype('/home/claude/storiesxray-publish/assets/fonts/SpaceGrotesk-700.ttf',420);b=f.getbbox(w);q=Image.new('L',(b[2]-b[0]+80,b[3]-b[1]+80));ImageDraw.Draw(q).text((40-b[0],40-b[1]),w,255,font=f);g=np.asarray(q).astype('f4')/255;h,wd=g.shape;hh=width*h/wd
    P_=np.array([[-width/2,WY+hh/2,z],[width/2,WY+hh/2,z],[width/2,WY-hh/2,z],[-width/2,WY-hh/2,z]]);x,y,_=proj(cam,P_,W_,H_);T=cv2.getPerspectiveTransform(np.float32([[0,0],[wd,0],[wd,h],[0,h]]),np.float32(np.stack([x,y],1)))
    K=cv2.warpPerspective(cv2.GaussianBlur(g,(0,0),2),T,(W_,H_),flags=cv2.INTER_AREA);y2=2*0-1.36;P2=P_.copy();P2[:,1]=-P2[:,1];x,y,_=proj(cam,P2,W_,H_);T2=cv2.getPerspectiveTransform(np.float32([[0,0],[wd,0],[wd,h],[0,h]]),np.float32(np.stack([x,y],1)));R=cv2.GaussianBlur(cv2.warpPerspective(g,T2,(W_,H_),flags=cv2.INTER_AREA),(0,0),W_/90)
    s=W_/1080;gl=cv2.GaussianBlur(K,(0,0),14*s)*.42+cv2.GaussianBlur(K,(0,0),60*s)*.30;c=np.float32([.30,1.,.78]);return im+(K*1.10)[...,None]*np.float32([.50,1.,.86])+(gl*.55)[...,None]*c+(R*.10)[...,None]*c
SH=dict(s02h=(s02h,1.85),s30h=(s30h,2.65),s01h=(s01h,1.3),s03=(s03,4.2),s38=(s38,2.15))
if __name__=='__main__':
    n=sys.argv[1];g,d=SH[n];FPS=30;S=house(lamp=.42 if n=='s01h' else 1.,moon=.20 if n=='s01h' else 1.)
    st=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>2 else None;out=[];F_=None
    if not st:
        q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'out/{n}.part.mp4'],stdin=subprocess.PIPE);F_=Film(S,1080,1920,3,4,3,warm=40)
    import time;t0=time.time()
    PT=os.environ.get('PART');lo,hi=(0,10**9)
    if PT:k_,of_=map(int,PT.split('/'));N_=int(d*FPS)+3;lo,hi=N_*k_//of_,N_*(k_+1)//of_;os.makedirs('png',exist_ok=True)   # frames lo..hi-1 as PNG, joined afterwards
    for i,t in enumerate(st or np.arange(int(d*FPS)+3)/FPS):
        if not lo<=i<hi:continue
        cam,ex=g(float(t));f=F_ or Film(S,360,640,1,4,2,warm=int(os.environ.get('WARM',24)))
        im=f(cam,extra=ex);im=word(im,cam,zw(float(t))) if n=='s01h' else im;im=tone(bloom(im,.07),2.35);im=np.clip(im*255+np.random.default_rng(i).normal(0,.9,im.shape[:2])[...,None],0,255).astype('u1')
        if PT:cv2.imwrite(f'png/{n}_{i:04d}.png',im[...,::-1]);print(n,i,round(time.time()-t0),flush=True);continue
        if st:out.append(im)
        else:
            q.stdin.write(im.tobytes())
            if i%10==0:print(n,i,round(time.time()-t0),flush=True)
    if st:cv2.imwrite(f'out/{n}.jpg',np.hstack(out)[...,::-1])
    else:q.stdin.close();q.wait();os.replace(f'out/{n}.part.mp4',f'out/{n}.mp4');print('DONE',n,flush=True)
