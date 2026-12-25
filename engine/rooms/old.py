"""X-ray of old furniture standing in the real empty room (camera matched by eye to its floor and corner)"""
from xr import *
_s=[None]
def layer(t):
    if _s[0] is None:
        S=Scene()
        for n,p,a,k in(('mid_century_lounge_chair',(-.38,0,3.5),2.5,1.),('vintage_grandfather_clock_01',(-.98,0,4.9),math.pi,1.),('side_table_01',(.50,0,4.2),.3,1.),('desk_lamp_arm_01',(.50,.5,4.2),.8,.8)):S.put(n,p,a,k)
        _s[0]=S.build()
    c=((.0-.05*t,1.45,0),(-.05-.02*t,1.12,4),50);v=xray(_s[0],c,1080,1920,3,layers=12,fade=.03);return v*1.1+cv2.GaussianBlur(np.minimum(v,1.2),(0,0),9)*.45
