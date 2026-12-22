import sys; sys.path.insert(0,'/tmp/b'); from post import *
import OpenEXR
o=[]
for n,e in(('giza',.85),('dino',.9),('london',2.0),('viking',1.1)):
    c=OpenEXR.File(f'/tmp/b/f/{n}/0000.exr').channels(); c=(c['RGBA'] if 'RGBA' in c else c['RGB']).pixels[...,:3].astype('f'); c=cv2.resize(c,(960,540),interpolation=3); o.append(finish(bloom(c,1.,.1),e,1.15,1.05))
cv2.imwrite('/tmp/b/p.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])])[...,::-1])
