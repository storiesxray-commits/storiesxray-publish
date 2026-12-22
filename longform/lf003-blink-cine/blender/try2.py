from post import *
W,H=1280,720
p=Plate('/tmp/b/london',25,W,H); c,z=p.view(); save('/tmp/b/p1.jpg',finish(bloom(c,.8,.14,1.,(1,.78,.5)),2.1,1.15,1.05,.5,(.88,.98,1.12),(1.05,1,.93)))
