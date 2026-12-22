from post import *
W,H=1280,720
p=Plate('/tmp/b/viking',32,W,H); c,z=p.view(); c=fog(c,z,75,(.62,.42,.27),3,1.,.45); save('/tmp/b/p1.jpg',finish(bloom(c,.9,.10),1.15,1.18,1.0,.5,(.90,1.0,1.10),(1.05,1,.93)))
p=Plate('/tmp/b/giza',25,W,H); c,z=p.view((.0,0,0)); c=fog(c,z,900,(.95,.72,.46),3,.9,.4); save('/tmp/b/p2.jpg',finish(bloom(c,1.,.10),.92,1.25,1.12,.45,(.92,.98,1.08),(1.06,1,.92)))
p=Plate('/tmp/b/molten',27,W,H); c,z=p.view(); c=fog(c,np.where(z>2000,0,z),330,(.42,.085,.018),3,1.,.6); save('/tmp/b/p3.jpg',finish(bloom(c,.8,.16,1.,(1,.55,.3)),1.25,1.15,1.05,.4))
