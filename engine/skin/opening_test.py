import sys,os,time; os.environ['XR_FONT']='/home/claude/w81/fonts/Rye-Regular.ttf'; sys.path.insert(0,'/home/claude/storiesxray-publish/engine/skin')
import skin as S,numpy as np,cv2; Z=S.Z; t0=time.time(); M=S.design(); AT,SP,RO=(.125,-.004),.084,-90.; W=int(sys.argv[1]); f=S.fract((600,600),7,9)
fr=lambda x,y:(x*.80+(1-y)*.10+.30*(S.map_coordinates(f,[np.asarray(y)*599,np.asarray(x)*599],order=1)-.5))
def gone(x,y): return np.clip((fr(x,y)-.70)/.26,0,1)
s=M['line'].shape[0]; yy,xx=np.mgrid[0:s,0:s]/s; k=1-.93*Z.ss(.0,.10,gone(xx,yy)); N={q:(v*np.float32(k if q!='red' else 1-.55*Z.ss(.3,1.,gone(xx,yy)))) for q,v in M.items()}
c=S.tattoo(S.albedo(0).copy(),N,AT,SP,RO); o={}; P,uv=S.arm(o,c); S.hair(o,P,uv,1500); S.lights(o,1.25); C=S.escape(M,P,uv,AT,SP,RO,gone,n=170); V,Fm=S.ink_mesh(C); o['ink']=Z.shape('ink',V,Fm,None,S.INK()); print(len(V),time.time()-t0)
for i,(cam,fv) in enumerate([(((.085,-.035,.37),(.138,-.001,.02)),25.),(((.07,-.07,.20),(.136,-.010,.03)),31.)]):
    a=S.render(o,cam,fv,W,W*16//9,int(sys.argv[2]),lens=.0035,focus=float(np.linalg.norm(np.subtract(*cam)))-.006); cv2.imwrite(f'/home/claude/w81/t/op{i}.png',Z.tone(a,1.15)); print(i,time.time()-t0)
a,b=[cv2.imread(f'/home/claude/w81/t/op{i}.png') for i in(0,1)]; cv2.imwrite('/home/claude/w81/t/v.jpg',np.hstack([a,b]),[1,93])
