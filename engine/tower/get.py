import json,subprocess,sys
def api(a): return json.loads(subprocess.run(['curl','-s',f'https://api.polyhaven.com/files/{a}'],capture_output=True,text=True).stdout)
for a,r in [('black_walnut_veneer_02','2k'),('european_walnut_veneer_04','2k'),('american_walnut_veneer','2k'),('dark_wooden_planks','2k'),('oak_veneer_01','2k')]:
    d=api(a)
    for m in ('Diffuse','nor_gl','Rough'):
        if m in d:
            u=d[m][r]['jpg']['url']; subprocess.run(['curl','-s','-o',f'tex/{a}_{m}.jpg',u]); print(u)
h=json.loads(subprocess.run(['curl','-s','https://api.polyhaven.com/assets?t=hdris'],capture_output=True,text=True).stdout)
print([k for k in h if any(w in k for w in('christmas','lounge','living','fireplace','lebombo','cabin'))])
for a in ('christmas_photo_studio_04','fireplace'):
    try: subprocess.run(['curl','-s','-o',f'tex/{a}.hdr',api(a)['hdri']['1k']['hdr']['url']])
    except Exception as e: print(a,e)
