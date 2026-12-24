"""side view of a brain, X-ray style, drawn from scratch: silhouette, folds grown by reaction-diffusion, cerebellum, stem"""
import numpy as np,cv2
from scipy.ndimage import gaussian_filter as G, distance_transform_edt as D
def spline(P,n=400):
    P=np.array(P,float); N=len(P); t=np.linspace(0,N,n,endpoint=False); i=t.astype(int); u=(t-i)[:,None]; a,b,c,d=(P[(i+k)%N] for k in(-1,0,1,2)); return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
def folds(N=512,lam=23.,seed=4,it=90):
    """labyrinth by iterated band-pass + clipping"""
    r=np.random.default_rng(seed); x=r.standard_normal((N,N)); s=lam/5.2
    for _ in range(it): x=G(x,s,mode='wrap')-G(x,s*1.6,mode='wrap'); x=np.tanh(x/(x.std()+1e-9)*1.4)
    return x
def make(S=900):
    # facing LEFT. unit square coordinates
    cer=[(.10,.50),(.13,.34),(.24,.20),(.40,.12),(.58,.11),(.75,.17),(.88,.30),(.93,.46),(.88,.58),(.76,.62),(.64,.60),(.55,.63),(.46,.71),(.33,.735),(.235,.69),(.24,.62),(.30,.575),(.21,.575)]
    cb=[(.585,.640),(.68,.600),(.80,.598),(.885,.612),(.905,.68),(.86,.765),(.76,.80),(.66,.775),(.60,.715)]
    st=[(.455,.60),(.60,.60),(.635,.70),(.640,.80),(.665,.965),(.575,.975),(.545,.86),(.485,.755)]
    def mask(P): m=np.zeros((S,S),np.uint8); cv2.fillPoly(m,[np.int32(spline(P)*S*16)],255,cv2.LINE_AA,4); return m.astype(np.float32)/255
    M,C,T=mask(cer),mask(cb),mask(st); f=cv2.resize(folds(),(S,S),interpolation=cv2.INTER_CUBIC)
    yy,xx=np.mgrid[0:S,0:S]/S
    def fissure(P,w=.007):
        c=np.zeros((S,S),np.uint8); cv2.polylines(c,[np.int32(np.array(P)*S)],False,255,1); return np.exp(-(D(c==0)/S/w)**2)
    lat=fissure([(.235,.625),(.36,.565),(.50,.50),(.62,.445),(.68,.40)],.010); cen=fissure([(.545,.115),(.535,.22),(.50,.32),(.455,.43),(.435,.50)],.008); pre=fissure([(.42,.14),(.42,.26),(.385,.38),(.35,.48)],.006); par=fissure([(.79,.20),(.755,.30),(.77,.40)],.007)
    h=np.clip(.5+.62*f,0,1); h=h*(1-np.clip(lat+cen*.9+pre*.6+par*.7,0,1)); d=D(M>.5)/S; dome=np.sqrt(np.clip(1-(1-np.clip(d/.20,0,1))**2,0,1))
    H=(G(h,2.2)*.055+dome*.16)*S; gy,gx=np.gradient(H); n=1/np.sqrt(1+gx*gx+gy*gy); L=np.clip((-gx*-.55-gy*-.65+.55)*n,0,1.6)
    v=M*(.10+.62*L*(.35+.65*G(h,1.2))+.55*(1-n)**1.1)
    fol=.5+.5*np.sin((np.hypot((xx-.60)*1.0,(yy-.70)*1.25))*S/3.1); dc=D(C>.5)/S; dcb=np.sqrt(np.clip(1-(1-np.clip(dc/.07,0,1))**2,0,1)); v=np.maximum(v*(1-C*.9),C*(.12+.55*fol*dcb+.25*(1-dcb)))
    ds=D(T>.5)/S; v=np.maximum(v,T*(1-M)*(1-C)*(.18+.6*np.exp(-(ds/.012)**2)))
    rim=np.exp(-(D(cv2.Canny((np.maximum(np.maximum(M,C),T)*255).astype(np.uint8),50,150)==0)/3.)**2)*.7
    a=np.clip(np.maximum(np.maximum(M,C),T),0,1); return np.clip(v+rim*a,0,1.3).astype(np.float32),a.astype(np.float32),M.astype(np.float32)
if __name__=='__main__':
    v,a,h=make(); import sys; np.savez(sys.argv[1]+'/brain.npz',v=v,a=a,m=h); x=v[...,None]*np.float32([219,232,134]); cv2.imwrite(sys.argv[1]+'/brain.jpg',np.clip(x+18,0,255).astype(np.uint8))
