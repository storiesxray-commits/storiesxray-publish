import json,os,sys,urllib.request,time
H={"User-Agent":"storiesxray-shorts"}
def j(u):return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60))
def dl(u,p):
    if os.path.exists(p):return
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120).read())
for a in sys.argv[2:]:
    try:
        d=j(f"https://api.polyhaven.com/files/{a}")
        if sys.argv[1]=='m':
            g=d['gltf']['2k']['gltf'];dl(g['url'],f"ph/{a}/{a}.gltf")
            for k,v in g['include'].items():dl(v['url'],f"ph/{a}/{k}")
        else:
            for k in('Diffuse','Rough','nor_gl'):
                if k in d:dl(d[k]['2k']['jpg']['url'],f"ph/{a}/{k}.jpg")
        print(a,'ok')
    except Exception as e:print(a,'ERR',e)
