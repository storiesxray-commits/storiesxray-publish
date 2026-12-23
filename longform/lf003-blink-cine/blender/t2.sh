python3 pl.py s3.cave 800 10 tman man 2>&1 | grep -E "skew";python3 pl.py s3.cave 800 8 tfeed feed 2>&1 | grep -E "Error|line"; python3 - <<'P'
import sys;sys.path.insert(0,'/tmp/b')
import post,cv2,numpy as np
o=[]
for n in('tman','tfeed','tfish'): c=post.load('/tmp/b/P/'+n)[0]; o.append(post.finish(post.bloom(c),exp=1.6))
cv2.imwrite('/tmp/b/p0.jpg',np.hstack(o)[...,::-1])
P
