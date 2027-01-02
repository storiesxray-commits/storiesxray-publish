"""once: museum scans (Three D Scans, free of copyright restrictions) -> small assets in engine/marble/a: her depth map from the front (1 mm), her mesh, the other statue and its broken pieces"""
import numpy as np,trimesh,os,glob,fast_simplification as fs,pymeshfix,cv2,manifold3d as mf
from scipy.ndimage import gaussian_filter
A='/home/claude/storiesxray-publish/engine/marble/a'; os.makedirs(A,exist_ok=True)
def load(p,n,up,az,h):
    m=trimesh.load(p,force='mesh',process=True); m.merge_vertices(); v,f=m.vertices.astype(np.float32),m.faces.astype(np.int32)
    if len(f)>n: v,f=fs.simplify(v,f,target_count=n)
    ax=[i for i in range(3) if i!=up]; P=np.stack([v[:,ax[0]],v[:,ax[1]],v[:,up]],1); P-= (P.max(0)+P.min(0))/2; P*=h/np.ptp(P[:,2]); a=np.radians(-90-az); c,s=np.cos(a),np.sin(a); P=P@np.array([[c,s,0],[-s,c,0],[0,0,1]]); P[:,2]-=P[:,2].min(); P[:,:2]-=(P[:,:2].max(0)+P[:,:2].min(0))/2
    if up==1: f=f[:,::-1] # swapping two axes mirrors: fixed below by checking the volume
    m=trimesh.Trimesh(P,f,process=False); 
    if m.volume<0: m.invert()
    return m
def sv(m,n,k): 
    v,f=(m.vertices.astype(np.float32),m.faces.astype(np.int32)); 
    if k<len(f): v,f=fs.simplify(v,f,target_count=k)
    np.savez_compressed(f'{A}/{n}.npz',v=v.astype(np.float16) if 0 else np.round(v,4).astype(np.float32),f=f); print(n,len(f),v.min(0).round(2),v.max(0).round(2),flush=True)
p=load('src/m/penelope/penelope.OBJ',1500000,1,135,1.62); sv(p,'her',260000)
# depth map: nearest y seen from -y, 1 mm
import mitsuba as mi; mi.set_variant('scalar_rgb'); T=mi.ScalarTransform4f; W,H=1400,1900
mi.Thread if 0 else None
p.vertex_normals; p.export('/tmp/p.ply'); s=mi.load_dict({'type':'scene','integrator':{'type':'aov','aovs':'dd:depth'},'m':{'type':'ply','filename':'/tmp/p.ply'},'s':{'type':'orthographic','to_world':T().look_at([0,-3,.9],[0,0,.9],[0,0,1])@T().scale([W/2000,W/2000,1]),'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'box'},'pixel_format':'rgb'}}})
d=np.array(mi.render(s,spp=16,integrator=None))[...,-1]; raw=np.array(mi.render(s,spp=1))[...,-1]; y=np.where(raw>0,raw-3,1.); print('depth',raw.shape,y[y<1].min(),y[y<1].max()); print('mirror check: her left/right columns',(y<1).any(0).nonzero()[0][[0,-1]])
np.save('/tmp/y.npy',y); cv2.imwrite(f'{A}/her_depth.png',np.uint16(np.clip((y+1)/2,0,1)*65535)); cv2.imwrite('depth.jpg',np.uint8(np.clip((.6-y)/1.2,0,1)*255))
# the other one: closed mesh, cut in noisy planes
z=load('src/m/zenobia-in-chains/Hosmer.OBJ',300000,2,100,1.72); q=pymeshfix.MeshFix(np.asarray(z.vertices),np.asarray(z.faces)); q.repair(); z=trimesh.Trimesh(q.points if hasattr(q,'points') else q.v,q.faces if hasattr(q,'faces') else q.f); print('closed',z.is_watertight,len(z.faces)); sv(z,'other',260000)
