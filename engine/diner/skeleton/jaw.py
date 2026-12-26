import numpy as np,subprocess,os,cv2
from r import fr
O=[]
for k,o in enumerate(np.linspace(.03,.42,8)):
    c=f'hc_j{k}.bin'; p=subprocess.Popen(['./headj','900','900'],stdin=-1,stdout=-1,env={**os.environ,'HEADCACHE':c,'OPEN':f'{o:.3f}'}); q=p.communicate(fr(.14,.10))[0]; os.path.exists(c) and os.remove(c); O.append(np.frombuffer(q,np.float32).reshape(900,900,4)[...,:3])
np.save('jaw.npy',np.array(O)); cv2.imwrite('t.png',np.clip(np.hstack([O[0],O[4],O[7]])*255,0,255).astype(np.uint8))
