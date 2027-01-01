"""xr066 V3, round 5: the room filled by the tears of the balloon that laughs (engine/tearsea). No captions here, xpatch5.py draws them.
python xsea.py <work> <A|B|C|t0-t1> <out dir> [--w 1080] [--aa 2] [--step 1] [--part i/n]
A 0-4.25  the sea, the pause just before 'crying?', the rewind: the water runs back up into the eyes
B 19.55-28.55  'why would JOY make me cry?': up to the balloon, down its own water, brand over the sea, in
D 57.45-63.35 'the sad face means... pause?': the same room stops on the word; drops hang in the air
C 66.8-68.4  everything still, like a mirror"""
import sys,os,cv2,numpy as np
WK,MODE,OD=sys.argv[1:4]; opt=lambda k,d:type(d)(sys.argv[sys.argv.index(k)+1]) if k in sys.argv else d
R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../..'); sys.path[:0]=[R+'/engine/tearsea',WK]; import drive; from prep import grade,clean
W=opt('--w',1080); AA=opt('--aa',2); ST=opt('--step',1); PI,PN=map(int,opt('--part','0/1').split('/'))
sm=lambda a,b,t:(lambda u:float(u*u*u*(6*u*u-15*u+10)))(np.clip((t-a)/(b-a),0,1)); mx=lambda a,b,k:a+(b-a)*k; LAT=(1.0,.50,.56); OFF=opt('--off',8)
def balloon(T,up=0): return (1478+7*np.sin(T*1.1+.4),222-up+5*np.sin(T*1.7),222,.07+.035*np.sin(T*1.25+1))
def rings(T,k=1.): return [(x,z,((T*1.45+p+q/6.)%1.)*1.15+.04,.0024*k) for x,z in ((.62,2.62),(.87,2.62)) for q,p in ((0,.0),(1,.03),(2,.07),(3,.01),(4,.05),(5,.02))]
def A(t):
    c=min(t,2.60); idx=OFF+c*60; k=sm(3.5,4.25,t); T=c-1.9*max(0,t-3.5); 
    if t>3.5: idx=mx(OFF+156,OFF,sm(3.42,4.32,t))
    z=sm(-.2,3.5,min(t,3.5)); lv=sm(-.8,3.4,c)
    cam=(mx(1.42,.98,z),mx(1335,1166,z),mx(-10,150,z),.004*np.sin(T*.9)); fall=1-1.0*sm(3.5,3.95,t)
    return dict(idx=idx,t=T,cam=cam,amp=.50*(1-.55*k),h=mx(.43,.39,lv)+.10*k,ybase=mx(835,808,lv)+40*k,balloon=balloon(T),falls=(1 if fall>.02 else 0,T,max(fall,.02)),rings=rings(T,fall),ex=1.35,night=0)
def B(t):                                                          # from the eye in the X-ray to the eye of the balloon; back; down its own water; brand over the sea; in
    u=t-19.55; T=5+u; idx=min(148+max(0,t-23.55)*60,215); a=sm(19.2,21.6,t); a0=sm(19.2,21.6,19.55); a=(a-a0)/(1-a0); d=sm(23.6,25.2,t); q=sm(26.7,28.75,t); up=440
    s=mx(mx(3.3,2.02,a),1.32,d)*(1+1.5*q); cx=mx(mx(1552,1478,a),1330,d); yc=mx(mx(205,250,a)-up,1640,d); return dict(idx=idx,t=T,cam=(s,cx,900-yc*s,.004*np.sin(T)),amp=.46*(1-.15*d),h=.39,ybase=808,balloon=balloon(T,up),falls=(1,T,1),rings=rings(T),ex=1.35-.12*d,night=0)
def G(t):                                                          # round 6, film time: 'I'm fine! I'm just... happy!' the balloon holds it, trembles, and bursts on 'happy'
    u=t-4.205; b=sm(5.0,6.15,t)*(t<6.17); hit=max(0,t-6.17); w=np.exp(-hit*3.2)*(hit>0); T=1.26+u; z=sm(4.0,6.6,t); k=.98*(1-sm(6.2,7.3,t)); B=list(balloon(T)); B[2]+=15*b+20*w*np.cos(hit*17); B[3]+=b*.030*np.sin(t*52)+w*.075*np.sin(hit*21); B[0]+=b*3.2*np.sin(t*61); B[1]-=6*b
    return dict(idx=np.clip(8+(t-4.32)*52,8,215),t=T,cam=(mx(.98,1.50,z),mx(1166,1345,z),mx(150,40,z),.004*np.sin(T)),amp=.28+.5*sm(6.3,6.9,t),h=.39+.10*k,ybase=808+40*k,balloon=tuple(B),falls=(1 if hit>0 else 0,T,min(1,(hit/.42)**1.5)),rings=rings(T,sm(.35,.7,hit)),ex=1.35,night=0)
def P(t,dt,DR): w=t-48.449; return [(540+(x-540)*(1+.03*w*(r/46)),900+(y-900)*(1+.03*w*(r/46))+3*np.sin(w*.9+x)+.5*2600*dt*dt*(.8+.4*(x%7)/7),r,q,e) for x,y,r,q,e in DR]
D2_=[(150,1560,52,1.10,.8),(930,1230,66,1.06,.7),(95,520,34,1.15,1.),(1000,250,30,1.15,1.),(560,1500,38,1.1,.9),(700,190,24,1.15,1.)]
F2_=[(120,1180,60,1.08,.8),(975,620,40,1.12,1.),(880,1500,78,1.05,.6),(180,330,32,1.15,1.),(520,1620,40,1.1,.9),(820,210,26,1.15,1.),(60,800,26,1.15,1.)]
def D2(t): p=D(t+9.151) ; a=sm(48.3,52.2,t); s=mx(1.02,1.24,a); p['cam']=(s,mx(1190,1260,a),900-mx(790,690,a)*s,.004); return p
def D3(t):                                                         # 'Not: I'm sad. Pause. Let me stay here.' close on the hug, the drops in front; one move, no cut
    T=9.6; a=sm(51.0,57.6,t); s=mx(1.72,2.0,a); return dict(idx=182,t=T,cam=(s,mx(1262,1205,a),900-mx(470,405,a)*s,-.006+.006*a),amp=.46,h=.39,ybase=808,balloon=balloon(T),falls=(1,T,1),rings=rings(T),ex=1.35,night=0,tears=P(t,0,D2_))
def F(t):                                                          # 'Then don't let go': everything runs again and we come back to frame 0
    e=58.834; go=56.50
    if t<go: return D3(t)
    T=t-e; z=sm(go-.1,e-.05,t); q=A(0); cam=tuple(mx(x,y,z) for x,y in zip(D3(t)['cam'],q['cam'])); q.update(idx=8+174*(1-((t-go)/(e-go)))**1.15,t=T,cam=cam,balloon=tuple(mx(x,y,sm(go,go+.8,t)) for x,y in zip(balloon(9.6),balloon(T))),falls=(1,T,1),rings=rings(T)); q['tears']=[d for d in P(t,t-go,D2_) if d[1]<2000]; return q
def E(t):                                                          # cut of 1/1/2027 (58.7 s, film time): 'why would JOY make me cry?' up to the eyes, down its own water, in; lands on the bed of the photos
    u=t-13.94; T=5+u; idx=min(148+max(0,u-3.0)*60,215); a=sm(-.35,2.3,u); a0=sm(-.35,2.3,0); a=(a-a0)/(1-a0); d=sm(3.0,4.7,u); q=sm(3.9,5.9,u); up=440
    s=mx(mx(3.3,2.02,a),1.32,d)*(1+1.5*q); cx=mx(mx(1552,1478,a),1330,d); yc=mx(mx(205,250,a)-up,1640,d); return dict(idx=idx,t=T,cam=(s,cx,900-yc*s,.004*np.sin(T)),amp=.46*(1-.15*d),h=.39,ybase=808,balloon=balloon(T,up),falls=(1,T,1),rings=rings(T),ex=1.35-.12*d,night=0)
DROPS=[(170,520,46,1.12,.9),(905,300,34,1.15,1.),(760,1010,58,1.08,.7),(330,1290,40,1.10,.8),(955,1240,74,1.05,.6),(95,930,28,1.18,1.),(560,240,24,1.15,1.),(640,1420,30,1.1,1.)]
def D(t):                                                          # the word 'pause?' is at 57.60
    c=57.45+min(t-57.45,.20); T=9.4+(c-57.45); a=sm(57.5,60.9,t); b=sm(60.2,64.2,t); s=mx(mx(1.02,1.42,a),1.78,b); cx=mx(mx(1190,1330,a),1235,b); yc=mx(mx(790,560,a),470,b); k=sm(57.62,57.95,t); w=t-57.6
    dr=[(540+(x-540)*(1+.045*w*(r/46))-w*16*(r/40),900+(y-900)*(1+.045*w*(r/46))+3*np.sin(w*.9+x),r*(.55+.45*k)*(1+.03*w),q,e) for x,y,r,q,e in DROPS] if k>0 else []
    return dict(idx=170+(c-57.45)*60,t=T,cam=(s,cx,900-yc*s,.006*np.sin(w*.5)),amp=.46,h=.39,ybase=808,balloon=balloon(T),falls=(1,T,1),rings=rings(T),ex=1.35,night=0,tears=dr)
def C(t):
    u=t-66.8; T=11+u*.55; z=sm(66.0,69.0,t); return dict(idx=min(118+u*60,215),t=T,cam=(mx(1.02,.95,z),mx(1185,1165,z),mx(110,170,z),0),amp=.13,h=.39,ybase=808,balloon=balloon(T),falls=(0,0,1),rings=[],ex=1.35,night=0)
MM={'G':(4.205,7.10,G),'D2':(48.30,51.75,D2),'D3':(51.75,54.20,D3),'F':(54.20,58.83,F),'E':(13.93,19.40,E),'A':(0,4.25,A),'B':(19.55,28.55,B),'D':(57.45,63.35,D),'C':(66.8,68.4,C)}
def params(t): return next(f for a,b,f in MM.values() if a-1e-6<=t<b+.02)(t)
if __name__=='__main__':
    AR=MODE
    if MODE in MM: t0,t1,_=MM[MODE]
    else: t0,t1=map(float,MODE.split('-'))
    if MODE in('E','G','D2','D3','F'): MM={MODE:MM[MODE]}
    os.makedirs(OD,exist_ok=True); S=drive.Sea(WK+'/sea',WK+'/ph/wood_floor_deck/Diffuse.jpg',WK+'/face.png',W=W,H=W*16//9,AA=AA); L=[None,None]
    for i in range(round(t0*60),round(t1*60),ST):
        if (i//ST)%PN!=PI: continue
        fn=f'{OD}/{i:05d}.jpg'
        if os.path.exists(fn): continue
        p=params(i/60); j=int(round(np.clip(p.pop('idx'),0,215))); n=p.pop('night')
        if L[0]!=j: m=cv2.imread(f'{WK}/sM/{j:04d}.png',0); L=[j,(grade(clean(cv2.imread(f'{WK}/sA/{j:04d}.jpg'),m)),m)]
        g=S.frame(*L[1],caus=1.,yh=520,latex=LAT,**p)
        if n>0: f=g.astype(np.float32); y=f.mean(2,keepdims=True); g=np.uint8(np.clip(f*(1-.75*n)+y*np.float32([.50,.82,1.30])*.75*n,0,255))
        cv2.imwrite(fn+'.tmp.jpg',g,[1,96]); os.replace(fn+'.tmp.jpg',fn)
