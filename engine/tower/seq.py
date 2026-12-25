# seq.py <out> <width> <passes> <fps> <shot:t0:t1[:passes]> ...   resumable. At 60 fps: even frames first, then every odd frame where something moves fast;
# only where nothing moves more than ~3 px between neighbours the odd frame is a true optical-flow in-between (engine/flesh/smooth.py)
import asyncio,sys,os,base64,time,cv2,numpy as np
sys.path.insert(0,'/home/claude/storiesxray-publish/engine/flesh'); import smooth
from r import serve,page
from playwright.async_api import async_playwright
out,w,n,fps=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
def calm(a,b):
    f,_=smooth.flows(cv2.resize(a,(540,960),interpolation=cv2.INTER_AREA),cv2.resize(b,(540,960),interpolation=cv2.INTER_AREA));d=cv2.absdiff(cv2.resize(a,(68,120),interpolation=cv2.INTER_AREA),cv2.resize(b,(68,120),interpolation=cv2.INTER_AREA)).max()
    return np.percentile(np.hypot(f[...,0],f[...,1]),99.7)*2<4.2 and d<16
async def go():
    port=9000+os.getpid()%900;serve(port)
    async with async_playwright() as pw:
        for a in sys.argv[5:]:
            s,t0,t1=a.split(':')[:3];pn=int(a.split(':')[3]) if a.count(':')>2 else n;os.makedirs(f'{out}/{s}',exist_ok=True);p_=lambda i:f'{out}/{s}/{i:05d}.jpg';A=list(range(round(float(t0)*fps),round(float(t1)*fps)))
            if all(os.path.exists(p_(i)) for i in A): continue
            b,p=await page(pw,w,port);T=time.time();c=[0,0]
            async def rn(i):
                if os.path.exists(p_(i)): return
                d=await p.evaluate(f"async()=>{{const s=SHOTS['{s}'];await s.pre({i/fps});X.render({i/fps},{pn},x=>s.set(x),{.5/fps});return X.grab({.97 if w>600 else .9});}}")
                open(p_(i)+'.t','wb').write(base64.b64decode(d.split(',')[1]));os.replace(p_(i)+'.t',p_(i));c[0]+=1
            if fps<60:
                for i in A: await rn(i)
            else:
                E=[i for i in A if i%2==0 or i==A[-1] or i==A[0]]
                for i in E: await rn(i)
                for i in A:
                    if os.path.exists(p_(i)): continue
                    x,y=cv2.imread(p_(i-1)),cv2.imread(p_(i+1))
                    if calm(x,y): cv2.imwrite(p_(i),smooth.between(x,y,.5),[1,97]);c[1]+=1
                    else: await rn(i)
            await b.close();print(time.strftime('%H:%M'),s,'rendered',c[0],'in-between',c[1],round((time.time()-T)/60,1),'min',flush=True)
asyncio.run(go())
