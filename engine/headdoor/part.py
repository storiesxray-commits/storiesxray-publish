import subprocess,sys,os,cv2,numpy as np
n,of,spp,film=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; from post import full,inv
for d in("pl","plf","raw","out"): os.makedirs(d,exist_ok=True)
F=list(range(0,182))[n::of]
for w,FF in((540,[f for f in F if f<126]),(1080,[f for f in F if f>=126])):
    if FF: subprocess.run([sys.executable,film,"takes",f"pl{w}",str(w),"60","10","still",*[repr(f/60) for f in FF]],check=True)
    for f in FF:
        a=cv2.imread(f"pl{w}/{f:05d}.jpg")[...,::-1].astype(np.float32)/255; inv(a).tofile(f"plf/{f:04d}.f32"); subprocess.run(["./hd","1080",spp,"raw",str(w),str(f)],check=True)
        cv2.imwrite(f"out/{f:04d}.png",full(f"raw/{f:04d}.f32",1080,f/60)[...,::-1]); os.remove(f"raw/{f:04d}.f32"); print(f,flush=True)
