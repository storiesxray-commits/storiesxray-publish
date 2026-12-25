"""opening: his photo in her room, breath fog on the glass exactly over the face"""
from shots69 import *
from shots69 import _S
def cam(t):u=t/2.6;return (mix((-.205,.915,2.325),(-.215,.905,2.385),u),mix((-.299,.862,2.8),(-.299,.866,2.8),u),36)
def quad():
    c=(-.30,RP[1],2.80);w,h,t=.150,.195,.011;M=trimesh.transformations.concatenate_matrices(trimesh.transformations.translation_matrix(c),trimesh.transformations.rotation_matrix(.30,[0,1,0]),trimesh.transformations.rotation_matrix(.14,[1,0,0]));V=np.array([(-w/2,t+h,0),(w/2,t+h,0),(w/2,t,0),(-w/2,t,0)]);return (M[:3,:3]@V.T).T+M[:3,3]
def noise(n,seed,f):
    r=np.random.default_rng(seed);o=np.zeros((n,n),'f4')
    for k in f:g=r.uniform(0,1,(k,k)).astype('f4');o+=cv2.resize(g,(n,n),interpolation=cv2.INTER_CUBIC)/k**.45
    o-=o.min();return o/o.max()
N1,N2=noise(512,1,(4,8,16,32)),noise(512,2,(64,128,200))
def fog(f,t):
    x,y,_=proj(cam(t),quad(),1080,1920);M=cv2.getPerspectiveTransform(np.float32([[0,0],[512,0],[512,512],[0,512]]),np.float32(np.stack([x,y],1)));yy,xx=np.mgrid[0:512,0:512].astype('f4')
    d=np.hypot((xx-248)/178,(yy-205)/182);a=np.clip((1.25-d+.22*(N1-.5)+.05*math.sin(t*2.2))*2.6,0,1);e=np.clip((1.40-d)*2.2,0,1)*(N2>.62)*.35  # fog, then droplets at its edge
    for q,(x0,y0,w) in enumerate(DR):   # drops that slide down and leave clear glass
        e_=y0+26+t*(26+9*q);xc=x0+3*np.sin(yy/23+q);k=np.clip((w/2+1-np.abs(xx-xc))/2,0,1)*(yy>y0-70-9*q)*(yy<e_);a=a*(1-.80*k);a=np.maximum(a,np.clip(1.6-np.hypot(xx-xc,(yy-e_)*.8)/(w*.62),0,1)*.75)
    m=np.clip(a*.97+e*(1-a),0,1)*np.clip(np.minimum(np.minimum(xx,511-xx),np.minimum(yy,511-yy))/14,0,1)
    A=cv2.warpPerspective(m.astype('f4'),M,(1080,1920));tx=cv2.warpPerspective((.80+.24*N1+.10*N2).astype('f4'),M,(1080,1920))
    c=np.array([.545,.585,.600])*(1.06-.16*np.linspace(0,1,1920)[:,None,None]);return f*(1-A[...,None])+c*tx[...,None]*A[...,None]
DR=[(150,300,9),(205,322,6),(262,338,10),(318,318,7),(352,286,6)]
def fr(t):
    ex=lambda si,al,ok:dialglow(si,al,ok,.1);c=F_('m1',lambda:A('moon',()))(cam(t),extra=ex)*1.35+F_('l1',lambda:A('lamp',()))(cam(t))*.55*(1+.05*math.sin(t*5));return np.clip(fog(tone(bloom(c,.06),1.15),t),0,1)
if __name__=='__main__':
    if sys.argv[1]=='still':cv2.imwrite('open.jpg',(fr(0.)*255).astype(np.uint8)[...,::-1])
    elif sys.argv[1]=='run':
        os.makedirs('fr/s01',exist_ok=True)
        for i in range(41):cv2.imwrite(f'fr/s01/{i:04d}.jpg',(fr(i/15)*255).astype(np.uint8)[...,::-1],[1,96])
