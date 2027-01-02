import json,urllib.request,os,sys,subprocess
H={'User-Agent':'Mozilla/5.0 (storiesxray)'}; g=lambda u:json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H)))
def dl(u,p):
    os.makedirs(os.path.dirname(p) or '.',exist_ok=True)
    if not os.path.exists(p): subprocess.run(['curl','-sSf','--retry','4','-A',H['User-Agent'],'-o',p,u],check=True)
D=sys.argv[1]   # Poly Haven, CC0: materials, workshop light and props
for t in 'marble_01 marble_cliff_04 rough_plaster_brick_02 worn_plaster_wall concrete_floor_worn_001 brown_planks_09 white_rough_plaster'.split():
    d=g('https://api.polyhaven.com/files/'+t)
    for k,o in(('Diffuse','diff'),('Displacement','disp')): dl(d[k]['2k']['jpg']['url'],f'{D}/{t}_{o}.jpg')
for h in('artist_workshop',): dl(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/{h}_2k.hdr',f'{D}/{h}_4k.hdr')
for m in 'wooden_hammer_01 wooden_ladder wooden_stool_01 wooden_crate_01 wooden_bucket_01'.split():
    d=g('https://api.polyhaven.com/files/'+m)['gltf']['1k']['gltf']; dl(d['url'],f'{D}/m/{m}/{m}.gltf')
    for k,v in d['include'].items(): dl(v['url'],f'{D}/m/{m}/{k}')
