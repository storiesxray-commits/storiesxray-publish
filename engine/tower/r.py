import asyncio,sys,base64,time,http.server,threading,os
from playwright.async_api import async_playwright
os.chdir(os.path.dirname(os.path.abspath(__file__)))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve(p): threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1',p),Q).serve_forever,daemon=True).start()
async def page(pw,w,port,args=()):
    b=await pw.chromium.launch(args=['--disable-web-security',*args]); p=await b.new_page(viewport={'width':300,'height':300})
    p.on('console',lambda m:print('JS',m.text[:300],file=sys.stderr)); p.on('pageerror',lambda e:print('ERR',str(e)[:600],file=sys.stderr))
    await p.goto(f'http://127.0.0.1:{port}/tower.html?w={w}'); await p.wait_for_function('window.READY===true',timeout=120000); return b,p
async def still(shot,ts,w=540,n=8,out='st'):
    os.makedirs(out,exist_ok=True); port=8100+os.getpid()%800; serve(port)
    async with async_playwright() as pw:
        b,p=await page(pw,w,port)
        for t in ts:
            t0=time.time(); d=await p.evaluate(f"async()=>{{const s=SHOTS['{shot}'];if(s.pre)await s.pre({t});X.render({t},{n},x=>s.set(x));return X.grab();}}"); open(f'{out}/{shot}_{t:07.3f}.jpg','wb').write(base64.b64decode(d.split(',')[1])); print(shot,t,round(time.time()-t0,2),'s',flush=True)
        await b.close()
if __name__=='__main__' and 'r.py' in sys.argv[0]:
    asyncio.run(still(sys.argv[1],[float(x) for x in sys.argv[2].split(',')],int(sys.argv[3]),int(sys.argv[4])))
