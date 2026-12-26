import subprocess,sys,os,cv2,numpy as np
n,of,spp,film=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; from post import full,inv
for d in("pl","plf","raw","out"): os.makedirs(d,exist_ok=True)
F=[f for r in sys.argv[5].split(",") for f in range(*map(int,r.split(":")))][n::of]; T=lambda f:(858+f-2000)/60 if f>=2000 else 48.7166667+(f-1000)/60 if f>=1000 else f/60; big=lambda f:f>=126 and (f<1000 or f<1050 or 2000<=f<2040 or f>2135)
for w,FF in((540,[f for f in F if not big(f)]),(1080,[f for f in F if big(f)])):
    if FF: subprocess.run([sys.executable,film,"takes",f"pl{w}",str(w),"60","10","still",*[repr(T(f)) for f in FF]],check=True)
    for f in FF:
        a=cv2.imread(f"pl{w}/{int(round(T(f)*60)):05d}.jpg")[...,::-1].astype(np.float32)/255; inv(a).tofile(f"plf/{f:04d}.f32"); subprocess.run(["./hd","1080",spp,"raw",str(w),str(f)],check=True)
        cv2.imwrite(f"out/{f:04d}.png",full(f"raw/{f:04d}.f32",1080,f/60)[...,::-1]); os.remove(f"raw/{f:04d}.f32"); print(f,flush=True)
