"""the coin: still garden from Film (with depth of field), the spinning coin and its shadow path traced fresh in a window every frame"""
from shots import *
from comp import pj
N=108
B=props.coin(None);F=Film(B,1080,1920);os.makedirs('fr/G1',exist_ok=True)
cam=G1(.55);c=F(cam);P,_=F.center(cam,540,960);d=np.linalg.norm(P-np.array(cam[0],'f4'),axis=-1);k=cv2.GaussianBlur(cv2.resize(np.clip((d-.55)/.75,0,1),(1080,1920)),(0,0),4)[...,None]   # the camera stands still (the slow push is added in the edit), so the garden is rendered once
b1=cv2.GaussianBlur(np.minimum(c,6),(0,0),7);b2=cv2.GaussianBlur(np.minimum(c,6),(0,0),17);BG=c*(1-np.minimum(k*2,1))+b1*np.minimum(k*2,1)*(1-np.maximum(k*2-1,0))+b2*np.maximum(k*2-1,0);cb=c;c0=cam
del B,F;import gc;gc.collect()
C=props.coin(2.2,bare=True)   # the coin only needs the masses around it for its reflections; the slab light is matched to the full garden
W0=None
for f in (range(16,96) if len(sys.argv)<2 else map(int,sys.argv[1].split(','))):
    if os.path.exists(f'fr/G1/{f:04d}.jpg'):continue
    c=BG.copy()
    C.coin(f/FPS);o=np.array([6,.035,11.9]);q,_=pj(cam,[o+[x,y,z] for x in(-.055,.06) for y in(0,.084) for z in(-.045,.05)]);x0,y0=np.maximum(np.floor(q.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(q.max(0)).astype(int),[1080,1920])
    w,h=int(x1-x0),int(y1-y0);r=shoot(C,cam,1080,1920,20,seed=f+1,depth=5,win=(int(x0),int(y0),w,h));r0=c[y0:y1,x0:x1]
    if W0 is None:
        E0=props.coin(None,bare=True);z=shoot(E0,cam,1080,1920,24,seed=5,depth=5,win=(int(x0),int(y0),w,h));W0=z;del E0;print('match')
    e=np.zeros((h,w),'f4');e[14:-14,14:-14]=1;e=cv2.GaussianBlur(e,(0,0),6)[...,None]
    # behind the coin the soft garden stays: only the coin, the slab and the shadow come from the fresh render
    kk=k[y0:y1,x0:x1];ray,_s,i=rays(cam,1080,1920,4,3,win=(int(x0),int(y0),w,h));si=C.sc.ray_intersect(ray);m=acc([dr.select((si.p.y>.0353)&(dr.square(si.p.x-6)+dr.square(si.p.z-11.9)<.0065),1.,0.)],i,w,h,4)[...,0][...,None]
    # the coin itself is the fresh render; around it the garden only receives the coin's shadow and bounce (with coin / without coin)
    g_=cv2.GaussianBlur(np.clip((r+.004)/(W0+.004),.15,1.25),(0,0),2.0);g_=1+(g_-1)*e*(1-np.minimum(kk*4,1));m=cv2.GaussianBlur(m,(0,0),.6)[...,None];c[y0:y1,x0:x1]=r0*g_*(1-m)+r*1.12*m
    I.fromarray((tone(bloom(c),EXP['coi'])*255).astype(np.uint8)).save(f'fr/G1/{f:04d}.jpg',quality=96,subsampling=0);print('G1',f,w,h,round(time.time()-T0,1),flush=True)
