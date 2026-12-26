# four real looks at the lock, the same ones the film drops on the door
import sys,numpy as np,cv2; from post import inv
film=sys.argv[1]; sys.argv=[film,"takes","/tmp/ph","1080","60","10"]; import runpy; g=runpy.run_path(film); dr=g["dr"]; o=[]
for i in(1,2,4,6):
    a=dr.grade(g["photo"](i),1.12,.2)[...,::-1]; o.append(inv(cv2.resize(a,(300,418),interpolation=cv2.INTER_AREA).astype(np.float32)/255))
np.stack(o).astype(np.float32).tofile("photos.f32"); cv2.imwrite("photos.jpg",np.hstack([a]))
