"""lf003 full film. full.py voice | stills t1,t2 | shots | film a b out | info"""
import sys; sys.path.insert(0,'/tmp/b')
import film as F
from film import *
_p=F._p
CH=[11,12,13,14,15]; TM={c:json.load(open(f'{R}/out/lf003-c{c}/timing.json'))['sentences'] for c in CH}; SC={c:json.load(open(f'{R}/videos/lf003-c{c}/script.json'))['sentences'] for c in CH}
OV={(11,13):1,(13,16):2,(14,5):3,(14,16):4,(15,23):5}   # sentences spoken again after the science review: chunk 16
_t16=json.load(open(f'{R}/out/lf003-c16/timing.json'))['sentences']; _s16=json.load(open(f'{R}/videos/lf003-c16/script.json'))['sentences']
for (c_,s_),k_ in OV.items():   # the change of length is made up to whole frames, so finished shots stay valid
    _o=TM[c_][s_-1]; _n=_t16[k_-1]; _d=(_n['end']-_n['start'])-(_o['end']-_o['start']); _dx=math.ceil(_d*24-1e-6)/24-_d; OVX=globals().setdefault('OVX',{}); OVX[c_,s_]=_dx
for (c_,s_),k_ in OV.items(): TM[c_][s_-1]=dict(_t16[k_-1],i=s_,src=16); SC[c_][s_-1]=[_s16[k_-1][0]]+list(SC[c_][s_-1][1:])
SP={'narrator':1.0,'you':1.0}; XG={(11,2):1.75,(11,8):.35,(11,17):.5,(12,9):.4,(12,29):.4,(13,7):.4,(13,19):.4,(14,6):.3,(14,15):.4,(14,21):.4,(15,18):.4,(15,30):.5,(15,35):.5,(15,41):.5}   # breaths
# a jump (closed eyes, the year counter) follows these sentences: (chunk, sentence): (from years, to years, label)
JUMP={(11,10):(0,100,1),(11,21):(100,677,2),(12,11):(677,1150,3),(12,23):(1150,2000,4),(12,32):(2000,4500,5),(13,9):(4500,10000,6),(13,22):(10000,50000,7),(14,11):(50000,66e6,8),(14,25):(66e6,300e6,9),(15,11):(300e6,700e6,10),(15,18):(700e6,4.5e9,11),(15,24):(4.5e9,13.8e9,12)}
JD=1.62; POS={}; t=.35
for c in CH:
    for q,s in zip(TM[c],SC[c]):
        i=q['i']; sp=SP['you' if len(s)>2 else 'narrator']; POS[c,i]=(t,sp); t+=(q['end']-q['start'])/sp+max(.22,s[1]*.85)+XG.get((c,i),0)+OVX.get((c,i),0)
        if (c,i) in JUMP: t+=JD-.45
TOTAL=round(t+.6,2); F.TOTAL=TOTAL
def w(c,s,k=0,o=0.):
    p,sp=POS[c,s]; q=TM[c][s-1]; ws=q['words']; k=k if k>=0 else len(ws)+k; k=min(max(k,0),len(ws)-1); return p+(ws[k]['s']-q['start'])/sp+o
def e(c,s,o=0.): p,sp=POS[c,s]; q=TM[c][s-1]; return p+(q['end']-q['start'])/sp+o
def wd(c,s,word,n=1,o=-.08):
    """time of the n-th word that starts with `word`"""
    k=0
    for i,x in enumerate(TM[c][s-1]['words']):
        if x['w'].lower().strip('.,?!…"').startswith(word.lower()): k+=1
        if k==n and x['w'].lower().strip('.,?!…"').startswith(word.lower()): return w(c,s,i,o)
    raise KeyError((c,s,word))
EASE_={}
def voice():
    sr=24000; out=np.zeros(int(sr*TOTAL)+sr); cache={}
    for c in CH:
        a,r0=sf.read(f'{R}/out/lf003-c{c}/voice.wav'); a=a.mean(1) if a.ndim>1 else a; assert r0==sr; a16=sf.read(f'{R}/out/lf003-c16/voice.wav')[0]; a16=a16.mean(1) if a16.ndim>1 else a16
        for q in TM[c]:
            p,sp=POS[c,q['i']]; s=(a16 if q.get('src') else a)[max(0,int((q['start']-.03)*sr)):int((q['end']+.20)*sr)].copy(); n=int(.02*sr); s[:n]*=np.linspace(0,1,n); s[-n*4:]*=np.linspace(1,0,n*4); i=int((p-.03/sp)*sr); out[i:i+len(s)]+=s
    sf.write('/tmp/b/voice_full.wav',out[:int(sr*TOTAL)],sr)
# ---------------- the cut
C=[]
def S(t,n,**k): C.append((t,n,k))
def blink_eye(c,s): return dict(bk=w(c,s,-1,.10))
# 11 opening
S(0,'eye',r='bed',z=1.0,v=.045); S(w(11,2)-.1,'eye',r='viking',z=1.35,v=.10,bk=wd(11,2,'blinks',1,.02)); _t=wd(11,2,'blinks',1,.02)+.36
MONT=[_t+i*.88 for i in range(5)]
for a,(n,o) in zip(MONT,(('viking',.3),('giza',.4),('london',.4),('dino',.6),('molten',1.))): S(a,n,o=o)
S(max(w(11,3)-.12,MONT[-1]+.88),'bed'); BLK=MONT[1:]+[C[-1][0]]
S(wd(11,4,'Tonight'),'bed',o=2.,z=1.3,p=(.12,.05)); S(wd(11,4,'left'),'tv',o=0); S(w(11,5)-.1,'eye',r='viking',z=1.2,v=.10,bk=wd(11,5,'blink',1,.02)); S(wd(11,5,'wake',1,.05),'street',o=.4); S(wd(11,5,'almost'),'london',o=0); S(wd(11,5,'thousands'),'giza',o=0); S(wd(11,5,'millions'),'dino',o=.3)
S(w(11,6)-.1,'viking',o=0); S(wd(11,6,'year',1,-.5),'london',o=1.); S(wd(11,6,'question',1,-.7),'eye',r='dino',z=1.9,v=.16)
S(w(11,7)-.1,'eye',r='bed',z=1.3,v=.14); S(w(11,8)-.1,'burst'); S(wd(11,8,'proof',1,-.2),'bed',o=1.); S(w(11,9)-.1,'bed',o=5.,slow=1); S(w(11,10)-.1,'eye',r='bed',z=1.05,v=.05,bk=w(11,10,-1,.05))
# 1926
S(e(11,10)+JD-.25,'street',o=0); S(wd(11,11,'No'),'street',o=2.6,z=1.55,p=(-.24,.06)); S(w(11,12)-.1,'street',o=1.6,z=1.12); S(w(11,13)-.1,'street',o=1.2,z=1.5,p=(.12,.10)); S(w(11,14)-.1,'street',o=2.4,z=1.25,p=(-.10,.06)); S(w(11,15)-.1,'tennis'); S(wd(11,15,'sixteen',1,-.5),'tennis',z=1.9,p=(-.24,.04)); S(wd(11,15,'blister',1,-.6),'foot'); S(w(11,16)-.1,'foot',z=1.6,p=(.04,.06))
S(w(11,17)-.1,'sick'); S(w(11,18)-.1,'germs'); S(wd(11,18,'best',1,-.7),'sick',z=1.55,p=(.05,-.06)); S(wd(11,18,'Because'),'sick',z=1.9,p=(-.02,-.02),v=.03); S(w(11,19)-.1,'sick',z=1.2,p=(.08,-.04)); S(wd(11,19,'your'),'pills'); S(w(11,20)-.1,'foot',z=1.25); S(w(11,21)-.1,'street',o=.8,z=1.1); 
# London
S(e(11,21)+JD-.25,'london',o=0); S(w(12,2)-.1,'beak0'); S(wd(12,3,'plague',1,-.4),'beak0',z=1.6,p=(.23,-.02)); S(w(12,4)-.1,'london',o=1.); S(wd(12,4,'Where'),'beak0',z=1.1); S(w(12,5)-.05,'beak'); S(w(12,6)+.05,'beakout'); S(w(12,7)-.1,'london',o=1.8,z=1.35,p=(-.02,.10)); S(wd(12,7,'this'),'plague'); S(wd(12,7,'microscope',1,-.5),'plague',z=1.5,p=(.12,.03))
S(w(12,8)-.1,'london',o=.4,z=1.7,p=(-.04,.09)); S(wd(12,8,'cemeteries',1,-.2),'trench'); S(wd(12,8,'More',1,-.1),'trench',z=1.7,p=(0,.12)); S(w(12,9)-.1,'candles'); S(w(12,11)-.1,'london',o=2.2)
# Vikings
S(e(12,11)+JD-.25,'viking',o=0,fogin=1,creep=.075); S(w(12,14)-.1,'viking',o=.75); S(w(12,15)-.1,'viking',o=1.75); S(w(12,16)-.1,'warriors',o=0); S(wd(12,16,'something'),'warriors',o=1.3,z=1.35,p=(-.05,.02)); S(w(12,18)-.1,'warriors',o=1.6,z=2.2,p=(-.24,.22)); S(w(12,18)+.35,'comb'); S(w(12,20)-.1,'comb',z=1.35,o=2); S(wd(12,20,'So'),'grave'); S(wd(12,20,'tiny'),'grave',z=1.6,p=(.20,-.05))
S(w(12,21)-.1,'monk'); S(wd(12,21,'combed',1,-.4),'comb',o=1.,z=1.15); S(wd(12,21,'bath',1,-.5),'bath'); S(wd(12,21,'English',2,-.4),'bath',z=1.6,p=(0,-.05)); S(w(12,22)-.1,'warriors',o=.6,z=1.2); S(w(12,23)-.1,'warriors',o=1.4,z=1.7,p=(-.12,.02))
# Jerusalem
S(e(12,23)+JD-.25,'temple',o=0); S(wd(12,24,'Somewhere'),'temple',o=1.9,z=1.45,p=(0,.10)); S(w(12,25)-.1,'temple',o=2.6,z=1.2,p=(.02,.08)); S(wd(12,25,'under'),'under'); S(w(12,27)-.1,'under',z=1.35,p=(0,.10)); S(wd(12,27,'newest'),'coin'); S(w(12,29)-.1,'pilate'); S(w(12,30)-.1,'pilate',z=1.5,p=(-.01,.02)); S(w(12,31)-.1,'pilate',z=1.2,p=(-.03,-.02)); S(wd(12,31,'Not'),'coin',o=2.,z=1.3); S(wd(12,31,'paved',1,-.3),'under',z=1.25,p=(0,-.06)); S(w(12,32)-.1,'temple',o=3.)
# Giza
S(e(12,32)+JD-.25,'giza',o=0,bright=1); S(w(13,3)-.1,'giza',o=1.4); S(wd(13,3,'taller',1,-.9),'giza',o=2.6,z=1.35,p=(.02,-.09)); S(w(13,4)-.1,'giza',o=.6,z=1.5,p=(-.05,.15)); S(wd(13,4,'which',1,-.2),'eye',r='giza',z=1.5,v=.10); S(w(13,6)-.1,'eye',r='arctic',z=1.7,v=.35); S(wd(13,6,'Look'),'arctic',o=0); S(w(13,8)-.1,'arctic',o=1.4,z=1.3,p=(-.18,.03)); S(wd(13,8,'outlive',1,-.3),'arctic',o=2.2); S(w(13,9)-.1,'split')
# White Sands
S(e(13,9)+JD-.25,'tracks'); S(w(13,11)-.1,'tracks',z=1.4,p=(-.14,.05)); S(w(13,12)-.1,'walk',o=0); S(wd(13,12,'What'),'tracks',z=1.2); S(w(13,13)-.1,'tracks',z=2.1,p=(.13,-.02)); S(w(13,14)-.1,'walk',o=.6,z=1.15); S(wd(13,14,'Here'),'slip',z=1.05); S(wd(13,14,'slipped',1,-.5),'slip'); S(wd(13,14,'put',1,-.6),'tracks',z=1.7,p=(.08,.0)); S(wd(13,14,'kept',1,-.4),'walk',o=1.8); S(w(13,15)-.1,'walk',o=2.6,z=1.2); S(w(13,16)-.1,'tracks',z=1.5,p=(.10,.02)); S(wd(13,16,'something',1,-.3),'ghost'); S(wd(13,16,'around',1,.35),'sloth',o=0,dark=1); S(w(13,17)-.1,'sloth',o=.35); S(wd(13,17,'like',1,-.1),'sloth',o=2.2,z=1.6,p=(.0,-.02)); S(wd(13,17,'mud',1,-.2),'slip',z=1.15); S(w(13,19)-.1,'alone'); S(wd(13,19,'Alone',1,-.2),'ghost'); S(w(13,20)-.1,'ghost',z=1.3); S(w(13,21)-.1,'alone',z=1.5,p=(.03,.04))
# the cave
S(e(13,22)+JD-.25,'out'); S(w(14,2)-.1,'wide'); S(wd(14,3,'So'),'wide',z=1.3,p=(.05,.02)); S(wd(14,5,'man',1,-.2),'man'); S(wd(14,5,'one',1,-.2),'man',z=1.9,p=(.0,-.14)); S(wd(14,5,'lower',1,-.2),'man',z=1.75,p=(-.11,.13)); S(w(14,6)-.1,'bones'); S(wd(14,6,'injuries',1,-.3),'bones',z=1.7,p=(.04,.09)); S(wd(14,6,'lived',1,-.2),'man',z=1.15); S(w(14,8)-.1,'wide',z=1.15); S(wd(14,8,'brought',1,-.2),'feed'); S(w(14,9)-.1,'feed',z=1.10,p=(-.03,0)); S(w(14,10)-.1,'wide',z=1.05,o=4); S(w(14,11)-.1,'eye',r='wide',z=1.4,v=.14)
# the last day
S(e(14,11)+JD-.25,'dino',o=0); S(wd(14,12,'something',1,-.1),'dino',o=1.6,z=1.35,p=(-.12,.07)); S(w(14,14)-.1,'dino',o=2.4); S(wd(14,14,'Look'),'dino',o=3.,z=1.4,p=(.05,-.13)); S(w(14,15)-.1,'dino',o=3.6,z=1.5,p=(.05,-.14)); S(wd(14,16,'already',1,-.3),'impact'); S(wd(14,16,'rock',1,-.2),'impact',z=1.5,p=(-.05,.0)); S(wd(14,16,'not',1,-.2),'dino',o=4.2); S(w(14,17)-.1,'dino',o=4.9,z=1.1,quake=1,creep=.04); S(wd(14,17,'river',1,-.3),'river',o=0); S(w(14,18)-.1,'rain'); S(wd(14,19,'Rock'),'impact',z=1.15,p=(-.02,.02)); S(wd(14,19,'falling',1,-.2),'rain',z=1.3,p=(0,-.05)); S(w(14,20)-.1,'fish'); S(wd(14,20,'stuck',1,-.4),'fish',z=1.9,p=(-.205,.03)); S(w(14,21)-.1,'wave'); S(wd(14,21,'Three',1,-.1),'three'); S(w(14,22)-.1,'eye',r='wave',z=1.5,v=.10); S(w(14,23)-.1,'burrow'); S(w(14,25)-.1,'burrow',z=1.35,p=(.02,.03)); S(wd(14,25,'lying',1,-.3),'bed'); S(wd(14,25,'about',1,-.2),'eye',r='bed',z=1.1,v=.08,bk=w(14,25,-1,.05))
# the swamp
S(e(14,25)+JD-.25,'logstill'); S(wd(15,1,'something',1,-.3),'fly',o=.2); S(wd(15,1,'Not'),'logstill',z=1.5,p=(-.22,-.05)); S(w(15,3)-.1,'fly',o=.8); S(w(15,4)-.05,'fly',o=2.0,z=1.3); S(w(15,5)-.1,'logstill'); S(wd(15,5,'three',1,-.6),'logstill',z=1.12); S(w(15,7)-.1,'log',o=0,z=1.42,v=-.045,p=(0,-.035),dd=.95); S(w(15,9)-.1,'log',o=2.2,z=1.3,p=(.10,.03)); S(wd(15,10,'more',1,-.3),'fly',o=1.1,z=1.1); S(w(15,11)-.1,'log',o=3.0,z=1.9,p=(.22,.02))
# the ice
S(e(15,11)+JD-.25,'icew'); S(wd(15,13,'Planet',1,-.1),'ice'); S(wd(15,13,'close',1,-.5),'icew',z=1.25,o=3); S(wd(15,13,'fifty',1,-.9),'ice',z=1.2,o=2); S(w(15,14)-.1,'icew',z=1.6,p=(.10,.0)); S(w(15,16)-.1,'crack'); S(wd(15,16,'something',1,-.2),'cell'); S(w(15,17)-.1,'cell',z=1.3); S(w(15,18)-.1,'eye',r='cell',z=1.2,v=.12)
# the crash
S(e(15,18)+JD-.25,'molten',o=0); S(w(15,20)-.1,'molten',o=1.,z=1.5,p=(-.08,.16)); S(w(15,21)-.1,'crash'); S(wd(15,21,'Now'),'molten',o=2.,z=1.32,p=(.08,-.07)); S(w(15,22)-.1,'molten',o=2.,z=2.1,p=(.13,-.17)); S(w(15,23)-.1,'crash',z=1.4,p=(.06,-.05)); S(wd(15,23,'twenty',1,-.6),'molten',o=1.,z=1.35,p=(.10,-.10)); S(wd(15,23,'drifting',1,-.6),'moon'); S(w(15,24)-.1,'molten',o=3.)
# the first light
S(e(15,24)+JD-.25,'fog'); S(w(15,26)-.1,'fog',o=3.,z=1.15); S(wd(15,27,'Light'),'fog',o=4.5,z=1.55); S(wd(15,27,'three'),'fog',o=7.5,z=1.); S(wd(15,27,'cools',1,-.4),'clear'); S(w(15,28)-.1,'stars'); S(wd(15,28,'everywhere',1,-.3),'roof'); S(w(15,29)-.1,'bed',o=.5); S(wd(15,29,'Did'),'bed',o=4.,z=1.35,p=(.10,.02)); S(w(15,31)-.1,'tv',o=0); S(wd(15,31,'one',1,-.3),'snow'); S(wd(15,31,'landing',1,-.3),'roof',z=1.4,p=(.0,-.12)); S(w(15,32)-.1,'tv',o=1.5); S(w(15,33)-.1,'stars',o=4); S(wd(15,35,'Maybe',1,-.2),'fog',o=8.,z=1.25); S(w(15,36)-.1,'eye',r=None,z=1.3,v=.06); S(w(15,37)-.1,'eye',r=None,z=1.6,v=.05,bk=e(15,37,.05)); S(e(15,37)+.55,'black')
S(w(15,38)-.75,'eyeopen'); S(w(15,39)-.1,'bed',o=0); S(w(15,40)-.1,'chest'); S(wd(15,40,'Most',1,-.1),'chest',z=1.3,p=(.0,.05)); S(wd(15,40,'hydrogen',1,-.35),'hyd'); S(wd(15,40,'Big',1,-.4),'stars',o=2.); S(w(15,41)-.1,'hyd',o=3); S(wd(15,41,'Part',1,-.1),'chest',z=1.15,o=2); S(w(15,42)-.1,'eye',r='bed',z=1.15,v=.05); S(w(15,43)-.1,'eye',r='bed',z=1.3,v=.05,bk=w(15,43,-1,.12)); S(e(15,43,.75),'black')
C.sort(key=lambda q:q[0])
HARD={'black','eyeopen','beakout','impact','crash'}
_bk=set(round(b,3) for b in BLK)|{round(MONT[0],3)}
def _short():
    for i in range(1,len(C)-1):
        d=C[i+1][0]-C[i][0]
        if d<.95 and round(C[i][0],3) not in _bk and C[i][1] not in HARD and C[i+1][1]!='black': return i,d
q=_short()
while q:
    i,d=q; print('merge',C[i][1],round(C[i][0],1),round(d,2),file=sys.stderr); C[i+1]=(C[i][0],)+C[i+1][1:] if C[i-1][1]!=C[i+1][1] and C[i][1]!='sloth' else C[i+1]; C.pop(i); q=_short()
LENS=dict(logstill=30,foot=58,tennis=30,sick=33,germs=38,plague=38,pills=50,trench=26,candles=30,grave=52,monk=44,bath=34,under=30,coin=52,pilate=36,beak=30,beak0=30,tracks=33,slip=36,ghost=28,alone=40,out=30,wide=27,man=44,feed=38,bones=40,rain=30,wave=27,fish=32,burrow=50,impact=40,ice=38,crash=34,moon=50,icew=25,crack=26,cell=30,roof=27,chest=52,hyd=30)
EXP=dict(logstill=1.05,sick=1.8,trench=1.9,monk=1.5,bath=1.3,beak=2.,beak0=2.,out=1.5,roof=1.5,chest=1.25,pills=.8,feed=1.25,burrow=1.25,street=1.,warriors=1.,temple=.9,walk=1.05,sloth=1.15,alone=1.05,arctic=.92,log=1.05,wave=1.4,fly=1.05)
ANIM={'river','viking','giza','london','dino','street','warriors','temple','arctic','walk','sloth','log','fly','under','tennis','wave','monk','rain','fish','germs','plague','cell','impact','crash','moon','ice'}
ONCE={'impact','crash','moon','ice'}   # one event, played once over the whole take
LOOP=dict(monk=.80,rain=.62,fish=.55,germs=.42,plague=.42,cell=.42)   # seamless 3 s loops and the speed they play at
SCL=dict(logstill=0.22,roof=0.03,coin=0.004,grave=0.05,comb=0.02,burrow=0.0,foot=0.12,pills=0.1,tracks=0.16,slip=0.16,ghost=0.18,man=0.06,feed=0.05,bones=0.09,monk=0.14,chest=0.0,fish=0.35,cell=0.4,germs=1.0,plague=1.0,hyd=1.2,impact=3.0,ice=3.0,crash=4.0,moon=2.0,candles=0.05,under=0.4,crack=0.6,sick=0.15,bath=0.14,wide=0.11,beak=0.14,beak0=0.14,pilate=0.12,trench=0.18,out=0.16)
RP=lambda n:'P/'+n
FIRE={'wide','man','feed','out','monk','bath','trench','beak','beak0','candles'}
SP2=Dust(300,(11,7,12),11); SN=Dust(500,(16,9,16),12)
def nfr(n):
    d='/tmp/b/f/'+n
    return max(2,len([q for q in os.listdir(d) if len(q)==8])) if os.path.isdir(d) else 2
_sp={}
def speed(n):
    if n not in _sp:
        Ln=nfr(n)/12-.09; d=max([C[i+1][0]-c[0]+.35 for i,c in enumerate(C[:-1]) if c[1]==n and not c[2].get('still')] or [Ln]); _sp[n]=max(.40,min(1.,Ln/d)) if n!='fly' else 1.
    return _sp[n]
def aseq(n,t): return seq(n,t) if nfr(n)>2 else plate(RP(n),LENS.get(n,30)).view((0,0,0),1.)[0]
def flicker(c,t): f=1+.09*math.sin(t*17)+.06*math.sin(t*29+1)+.05*math.sin(t*43); m=np.clip(c[...,:1]/(c[...,2:]+.02)/3.5,0,1); return c*(1+(f-1)*m)
# still plates get life where life would show: chests rise and fall, flames lick upwards. (cx,cy,rx,ry in the plate; pixels; seconds per breath)
BREATH=dict(man=[(.53,.62,.12,.22,2.6,3.6)],feed=[(.36,.58,.10,.22,2.0,3.8),(.70,.42,.12,.25,1.8,3.3)],wide=[(.26,.45,.05,.12,1.3,3.7),(.61,.42,.05,.10,1.4,3.2),(.70,.44,.04,.09,1.2,2.6),(.76,.44,.05,.11,1.3,3.5)],sick=[(.30,.50,.14,.10,1.6,2.9),(.64,.35,.09,.22,1.3,4.1)],bath=[(.50,.52,.12,.16,2.4,3.9)],chest=[(.50,.50,.32,.40,4.2,4.0)],burrow=[(.50,.42,.22,.30,3.2,1.3)],pilate=[(.52,.60,.08,.20,1.6,3.9)],beak=[(.52,.62,.09,.20,1.8,3.4)],foot=[(.45,.5,.3,.4,.8,2.6)],alone=[(.44,.60,.03,.08,1.0,2.4)],trench=[(.40,.30,.03,.08,1.,2.8)])
def alive(n,P_,t):
    kb='alv_'+n
    if kb not in _p or _p[kb][0] is not P_:
        b=P_.c.copy(); h,w=b.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); fm=None
        if (n in FIRE or n=='wide') and n not in('beak','beak0'):      # those streets have lit windows: glass must not wave like a flame
            hot=((b[...,0]>2.2)&(b[...,0]>b[...,2]*2.0)).astype(np.float32); hot=cv2.morphologyEx(hot,cv2.MORPH_OPEN,np.ones((3,3))); fm=cv2.GaussianBlur(cv2.dilate(hot,np.ones((9,9))),(0,0),5)
        _p[kb]=(P_,b,yy,xx,fm,[(np.exp(-(((xx/w-q[0])/q[2])**2+((yy/h-q[1])/q[3])**2)),q) for q in BREATH.get(n,[])])
    _,b,yy,xx,fm,G=_p[kb]
    if fm is None and not G: return
    h,w=b.shape[:2]; dx=np.zeros((h,w),np.float32); dy=np.zeros((h,w),np.float32)
    for g,q in G: s_=math.sin(2*math.pi*t/q[5]+q[0]*9)*q[4]; dy+=g*s_; dx+=g*s_*.35*np.clip((xx/w-q[0])/q[2],-1,1)
    if fm is not None:
        fz=w/1600.; n1=noise(w,h,9.,.3,-t*.9)-.5; n2=noise(w,h,20.,.7,-t*1.7)-.5; dx+=fm*(n1*26+n2*10)*fz; dy+=fm*(n1*10+n2*9)*fz
    P_.c=cv2.remap(b,xx+dx,yy+dy,1,borderMode=1)
def rainfx(c,t,k=1.):
    r=np.random.RandomState(5); n=260; x=r.rand(n)*W; d=.4+r.rand(n)*.6; y=((r.rand(n)+t*1.5*d)%1.1)*H; o=np.zeros((H//2,W//2),np.float32)
    for a,b,q in zip(x,y,d): cv2.line(o,(int(a/2),int(b/2)),(int((a-6*q)/2),int((b+52*q)/2)),float(q),1,cv2.LINE_AA)
    return c+cv2.resize(o,(W,H))[...,None]*np.float32((1.6,.62,.16))*k
def crop(img,cx,cy,z,ox=0,oy=0):
    m=.5/max(z,1.)+.0015; return F.crop(img,min(1-m,max(m,cx)) if z>1.004 else .5,min(1-m,max(m,cy)) if z>1.004 else .5,max(z,1.004),ox,oy)
def frame_raw(n,k,lt,t):
    o=k.get('o',0); z=k.get('z',1.)*(1+k.get('v',.022)*lt); px,py=k.get('p',(0,0)); tt=o+lt
    if n in LOOP:
        c=seq(n,((t+7.)*LOOP[n])%3.); z=k.get('z',1.)*(1+k.get('v',.012)*lt)
        if n=='monk': c=flicker(c,t); DU.draw(c,t,(.05,.02,0),50,(.22,.17,.11),.0016)
        if n=='rain': c=rainfx(c,t,.25)
        if n in('fish','cell','germs','plague'): SP2.draw(c,t,(.12,.10 if n!='fish' else -.35,-.25),30,(.6,.35,.18) if n!='cell' else (.25,.55,.55),.006,.4)
        return crop(c,.5+px,.5+py,max(z,1.02))
    if n in ONCE:
        Ln=nfr(n)/12-.09; d_=max(k.get('dur',lt),.1); c=seq(n,min(Ln,lt*min(1.,Ln/d_))); z=k.get('z',1.)*(1+k.get('v',.010)*lt); return crop(c,.5+px,.5+py,z)
    if n in ANIM:
        d_=k.get('dur',lt); Ln=nfr(n)/12-.09; ra=k.get('creep') or min(speed(n),Ln/max(d_,.1)); tt=min(Ln,min(o,max(0,Ln-d_*ra))+lt*ra)   # one speed per place: nothing races, nothing drags
        if n=='under': tt=round(min(Ln,min(o,max(0,Ln-d_))+lt)*24)/24+1e-4   # every frame is a render: real walking speed, nothing interpolated
        if n=='fly' and o>0: q=(o+lt)%2.3; tt=1.2+(q if q<1.15 else 2.3-q)   # it stays on the arm, wings moving
        base={'viking':'viking','giza':'giza','london':'london','dino':'dino'}.get(n)
        if base: c=world(n,tt)
        else:
            c=aseq(n,0. if k.get('still') else tt)
            if n in('street','temple'): DU.draw(c,t,(.10,.05,-.1),27,(.55,.42,.26),.005)
            if n=='river': DU.draw(c,t,(.06,.05,0),30,(.42,.30,.16),.004,.35)
            if n=='wave': c=rainfx(c,t,.25)
            if n=='tennis': DU.draw(c,t,(.10,.05,-.1),27,(.35,.34,.28),.004)
            if n=='arctic': SN.draw(c,t,(-1.6,-.55,-.3),31,(.55,.55,.60),.007,.5)
            if n in('log','fly'): DU.draw(c,t,(.06,.05,0),30,(.42,.42,.20),.004,.35)
        if k.get('quake'): q_=sm(0,1.2,lt); px+=q_*(.0016*math.sin(t*15)+.0008*math.sin(t*22+2)); py+=q_*(.0020*math.sin(t*17+1)+.0008*math.sin(t*25))
        if z!=1. or px or py: c=crop(c,.5+px,.5+py,z)
        return c
    if n=='molten': c=world('molten',min(tt,2.6)+.0); return crop(c,.5+px,.5+py,z) if z!=1. or px or py else c
    if n in('bed','tv'): 
        c=tv(n,23 if n=='bed' else 35,t,(0,0,0),1.03*z*(1+.02*o),(px*.9,py*.9)); return c
    if n in LENS or n=='comb':
        lens=LENS.get(n,70); P_=plate(RP(n) if n!='comb' else 'comb',lens)
        if n=='man' and 'manfix' not in _p:   # a speck of skin through the sleeve, covered with the cloth just below it
            yy,xx=np.mgrid[478:510,646:676].astype(np.float32); m=np.clip(1.6-np.sqrt(((xx-661)/8)**2+((yy-494)/11)**2),0,1)[...,None]; P_.c[478:510,646:676]=P_.c[478:510,646:676]*(1-m)+P_.c[504:536,646:676]*m; _p['manfix']=1
        if n=='candles':   # one flame after another goes out: two renders of the same field, mixed flame by flame
            if 'cnd' not in _p:
                B_=load('/tmp/b/P/candles2')[0]; A_=P_.c.copy(); q_,lb,st,_=cv2.connectedComponentsWithStats((A_.max(-1)>2.2).astype(np.uint8),connectivity=8); r_=np.random.RandomState(4).rand(q_).astype(np.float32); r_[0]=0; k7=cv2.dilate(r_[lb],np.ones((9,9))); _p['cnd']=(A_,B_,k7,cv2.GaussianBlur((k7>0).astype(np.float32),(0,0),1.5))
            A_,B_,g,fm=_p['cnd']; u=sm(.7,4.6,lt); m=np.clip((u*1.2-g)/.12,0,1); m=(m*fm+u*(1-fm))[...,None]; P_.c=(A_*(1-m)+B_*m).astype(np.float32)
        if n in BREATH or n in FIRE: alive(n,P_,t) if n!='candles' else None
        s_=SCL.get(n,.35) ; a=math.sin(len(n)*2.+k.get('z0',k.get('z',1.))*3)
        le=6*(1-math.exp(-lt/6.)) if 'z0' in k else lt   # a long take keeps gliding but never walks so far that the picture tears
        T=(s_*.10*a*(le+o*.3-1.2),s_*.02*(le-1),s_*.085*le); c=P_.view(T,1.03*k.get('z',1.)*(1+k.get('v',.012)*lt),(px,py*.5625))[0]
        if n in FIRE: f=1+.09*math.sin(t*17)+.06*math.sin(t*29+1)+.05*math.sin(t*43); m=np.clip(c[...,:1]/(c[...,2:]+.02)/3.5,0,1); c=c*(1+(f-1)*m)
        if n in('wide','feed','out','man'): EM.draw(c,t,(.1,.55,-.1),30,(1.3,.40,.08),.0035,.5,6)
        if n in('rain','wave'): c=rainfx(c,t,1. if n=='rain' else .55)
        if n in('fish','cell','germs','plague'): SP2.draw(c,t,(.12,.10 if n!='fish' else -.35,-.25),30,(.6,.35,.18) if n!='cell' else (.25,.55,.55),.006,.6)
        if n in('monk','bath','sick','chest','grave','coin','bones','pills','comb','under','pilate'): DU.draw(c,t,(.05,.02,0),50,(.22,.17,.11),.0016)
        if n=='bath': c=fog(c,np.full((H,W),30,np.float32),60,(.30,.22,.16),t*4,.45,.95,(.62,.25))
        if n in('trench','out','beak','beak0','roof'): c=fog(c,np.full((H,W),40,np.float32),130,(.05,.06,.085),t*2,.5,.95,(.75,.3))
        if n=='candles':
            pass
        return c
    if n=='beakout': k_=sm(.15,1.1,lt); a=frame_raw('beak',dict(z=1.),lt,t); b=frame_raw('beak0',dict(z=1.),lt,t); nz=noise(W,H,3.,.1,.2+lt*.1); m=np.clip((nz-1+k_*2.2)*3,0,1)[...,None]; return a*(1-m)+b*m
    if n=='three': 
        Ln=nfr('impact')/12-.09; c=crop(seq('impact',min(Ln,2.2+lt*.13)),.5,.5,1.12+.02*lt); return c*(1-.62*sm(.1,1.6,lt))   # seen from far away, the lights go out
    if n=='split':
        a=world('giza',2.+lt*.7); b=aseq('arctic',.6+lt); x0=W*(.5+.02*lt); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=xx-(x0-(yy-H/2)*.12); a=np.roll(a*.85,-int(W*.12),1); m=np.clip(d/2,0,1)[...,None]; c=a*(1-m)+b*m; return c+np.exp(-(d/3.)**2)[...,None]*np.float32((.5,1.7,1.5))
    if n in('fog','clear','stars','burst','snow'): c=cosmic(n,lt+o,t); return crop(c,.5,.5,k['z']) if k.get('z',1.)>1 else c
    return np.zeros((H,W,3),np.float32)
def cosmic(n,k,t):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt((xx-W/2)**2+(yy-H/2)**2)/W
    if n=='snow':
        r_=np.random.RandomState(int(t*24)+9); g=cv2.GaussianBlur(cv2.resize(r_.rand(H//5+1,W//7+1).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST),(0,0),1.1); c=(g**1.7*.42)[...,None]*np.float32((.80,.92,1.)); q=np.random.RandomState(int(t*7)+3); m=26; k_=sm(.2,.9,k); pts=q.rand(m,2)*[W-160,H-160]+80; return sprites(c,pts,np.full(m,9.),np.tile(np.float32((4.2,2.3,.75))*k_,(m,1)))
    n1=noise(W,H,1.3,.2+k*.012,.1-k*.010); n2=noise(W,H,3.0,.5-k*.022,.3+k*.008); fogc=(.55+.9*n1)[...,None]*np.float32((1.25,.60,.22))*(.55+.75*n2[...,None])*(1-.35*r[...,None])
    if n=='burst': q=sm(.3,2.6,k); c=fogc*q*np.exp(-r/(.10+.5*q))[...,None]*1.3; ST.draw(c,k,(0,0,-9*min(1,k*.7)-2),24,(1.5,1.,.7),.018); return c
    if n in('fog','clear'):
        c=fogc.copy()
        # one ray of light, trapped: it meets a particle, turns, meets the next
        rs=np.random.RandomState(8); V=[np.array([W*.35,H*.45])]
        while len(V)<80:
            g_=rs.rand()*6.283; l_=130+rs.rand()*230; p_=V[-1]+np.array([math.cos(g_),math.sin(g_)*.8])*l_
            if W*.16<p_[0]<W*.84 and H*.14<p_[1]<H*.74 and (len(V)<2 or np.linalg.norm(p_-V[-2])>120): V.append(p_)
        V=np.array(V); q=max(0,(k-1.))*2.7 if n=='fog' else 30+k*2.7*0; o=np.zeros((H//2,W//2),np.float32); i1=int(q); f=q-i1
        cl=sm(.2,2.4,k) if n=='clear' else 0
        if n=='fog':
            for i in range(max(0,i1-5),i1+1):
                a=V[i%80]; b=V[(i+1)%80]; b=a+(b-a)*(f if i==i1 else 1); cv2.line(o,tuple(np.int32(a/2*16)),tuple(np.int32(b/2*16)),float(max(0,1-(i1-i)/6)),2,cv2.LINE_AA,4)
            c=c*.62+ (cv2.resize(cv2.GaussianBlur(o,(0,0),.8),(W,H))[...,None]*1.7+cv2.resize(cv2.GaussianBlur(o,(0,0),12),(W,H))[...,None]*1.6)*np.float32((1.5,1.3,1.)); h=V[i1%80]+(V[(i1+1)%80]-V[i1%80])*f; sprites(c,[tuple(h)],[22.],[np.float32((5,4.4,3.4))]) if q>0 else None
            pts=np.random.RandomState(4).rand(150,2)*[W,H]+np.stack([np.sin(t*1.7+np.arange(150)),np.cos(t*1.3+np.arange(150)*2)],1)*22; return sprites(c,pts,np.full(150,4.5),np.tile(np.float32((1.1,.7,.35)),(150,1)))
        st=(.75+.35*n1)[...,None]*np.float32((.62,.20,.055))*(1-.45*r[...,None])*(1-.55*sm(2.5,6.,k)); rays=np.maximum(0,noise(W,H,.6,.1,.1)-.0)*0; return c*(1-cl)*(1-.0)+st*cl+np.exp(-(r/(.03+.05*cl))**2)[...,None]*np.float32((1.8,1.1,.6))*cl
    c=np.zeros((H,W,3),np.float32); ST.draw(c,k+2,(0,0,-2.6),24,(1.5,1.12,.85),.018); gx=noise(W,H,.9,.3+k*.004,.6); c+=(np.clip(gx-.45,0,1)**1.6*.55)[...,None]*np.float32((.55,.26,.42)); c+=(np.clip(noise(W,H,1.6,.7,.2+k*.005)-.5,0,1)**1.5*.4)[...,None]*np.float32((.12,.25,.5)); return c
def refl(n,t):
    if n is None: return None
    return frame_raw(n,{},.6+(t%3.),t) if n!='bed' else tv('bed',23,t)
def eyeshot(k,lt,t):
    cl=0
    if 'bk' in k:
        q=int((t-k['bk'])*24); cl=0 if q<0 else [.3,.6,.85,1][min(3,q)]
    c=eye(t,cl,k['z']+k.get('v',.05)*lt,refl(k.get('r'),t) if cl<.45 else None,.95); return c
# ---------------- numbers and words
def fmt(y):
    if y>=1e9: return f'{y/1e9:.1f}','billion years ago'
    if y>=1e6: return f'{y/1e6:.0f}','million years ago'
    return f'{int(y):,}','years ago'
def mono(x,txt,size,cx,cy,al,sc=1.,col=MINT):
    """tabular digits so a rolling counter does not jitter"""
    ad=.62*size*sc; ws=[ad if ch.isdigit() else ad*.46 for ch in txt]; X=cx-sum(ws)/2
    for ch,q in zip(txt,ws): paste(x,glyph(ch,size,col),X+q/2,cy,al,sc); X+=q
def counter(x,t):
    for (c,s),(a,b,n) in JUMP.items():
        t0=e(c,s)+.18; d=JD-.36
        if not t0<=t<=t0+d+.25: continue
        u=min(1,max(0,(t-t0)/(d*.80))); u=1-(1-u)**3; la,lb=math.log(max(a,9)),math.log(b); y=math.exp(la+(lb-la)*u) if u<1 else b; num,un=fmt(b if u>.985 else y); o=sm(0,.12,t-t0)*(1-sm(d,d+.22,t-t0)); mono(x,num,230,W/2,H*.47,o,1.+.06*(1-u)); paste(x,glyph(un,60,(255,255,255)),W/2,H*.47+170,o); paste(x,glyph(f'BLINK {n}',56,(255,255,255),FB,14),W/2,H*.47-185,o)
TX=[]
def X_(kind,a,b,*r): TX.append((kind,a,b,r))
card_=lambda a,d,p,y,cy=.80: X_('card',a,a+d,p,y,cy); big_=lambda a,b,parts,cy=.80,size=130: X_('big',a,b,parts,cy,size)
card_(w(11,4,2,.0),4.2,'YOUR BEDROOM','TONIGHT, 11:58 PM',.135)
big_(w(11,2)+.1,wd(11,2,'Every',1,-.1),[('One',0),('rule',1)],.84,120)
big_(wd(11,5,'hundred',1,-.3),wd(11,5,'Blink',2,-.05),[('100',1),('years',0)]); big_(wd(11,5,'seven'),wd(11,5,'Then',1,-.05),[('677',1),('years',0)]); big_(wd(11,5,'thousands'),wd(11,5,'Then',2,-.05),[('Thousands',1)],.115); big_(wd(11,5,'millions'),e(11,5,.1),[('Millions',1)],.15)
card_(w(11,6,3),1.9,'COAST OF ENGLAND','AD 876',.80); card_(wd(11,6,'year',1,-.4),1.6,'LONDON, ENGLAND','AD 1349',.17); big_(wd(11,6,'one'),e(11,6),[('1',1),('question',0)],.84); big_(w(11,9)+.3,e(11,9,.3),[('Find',0),('it',1)],.14,120)
A0=lambda c,s:e(c,s)+JD-.02
card_(A0(11,10),3.4,'AN AMERICAN STREET','1926',.84); big_(wd(11,13,'cars'),e(11,14),[('Cars',1),('or',0),('shoes?',1)],.84); big_(wd(11,15,'sixteen',1,-.24),wd(11,15,'And'),[('16',1),('years old',0)],.14); big_(wd(11,17,'week',1,-.2),e(11,17,.3),[('1',1),('week',0)],.86); big_(wd(11,18,'penicillin'),e(11,18),[('Penicillin:',0),('1928',1)],.14,110)
card_(A0(11,21),3.6,'LONDON, ENGLAND','AD 1349',.15); big_(wd(12,3,'plague'),e(12,3,.25),[('The',0),('plague',1)],.14); big_(wd(12,4,'Where'),e(12,5),[('Where',0),('is he?',1)],.14); big_(wd(12,6,'almost'),e(12,6,.3),[('300',1),('years too early',0)],.14,110); big_(wd(12,7,'bacterium'),wd(12,7,'And'),[('Yersinia pestis',1)],.86,100); big_(wd(12,8,'seven',1,-.2),e(12,8,.2),[('700+',1),('people',0)],.14); big_(wd(12,9,'thirty',1,-.1),e(12,9,.4),[('30 to 50%',1),('of Europe',0)],.14,120)
card_(A0(12,11),3.8,'COAST OF ENGLAND','AD 876',.80); big_(wd(12,16,'Vikings',1,0),wd(12,16,'And'),[('Vikings',1)],.14,140); big_(wd(12,16,'What'),e(12,17),[('What',0),('is it?',1)],.14); big_(w(12,20,0,-.12),wd(12,20,'They'),[('A comb',1)],.87,120); big_(wd(12,21,'Saturday'),e(12,21,-1.6),[('Every',0),('Saturday',1)],.14,110)
card_(A0(12,23),4.,'JERUSALEM','2,000 YEARS AGO',.15); big_(wd(12,25,'who'),e(12,26),[('Who',0),('built this?',1)],.88,115); big_(wd(12,27,'hundred',1,-.3),wd(12,27,'newest',1,-.3),[('100+',1),('coins',0)],.88,115); big_(wd(12,27,'thirty',1,-.2),e(12,28),[('AD',0),('31',1)],.13,130); big_(wd(12,29,'Pontius'),e(12,29,.3),[('Pontius',0),('Pilate',1)],.88,125)
card_(A0(12,32),4.2,'GIZA, EGYPT','4,500 YEARS AGO',.125); big_(wd(13,3,'thirty',1,-.2),e(13,3,.3),[('3,800',1),('years',0)],.105,115); big_(wd(13,4,'Dinosaurs'),e(13,5),[('Dinosaurs',0),('or',0),('mammoths?',1)],.86,105); big_(w(13,8)+.3,wd(13,8,'They'),[('Alive',1)],.13,130)
card_(A0(13,9),4.2,'NEW MEXICO','10,000+ YEARS AGO',.15); big_(wd(13,14,'almost'),e(13,14,.2),[('Almost',0),('1 mile',1)],.14,115)
card_(A0(13,22),4.2,'MOUNTAINS OF IRAQ','50,000 YEARS AGO',.14); big_(wd(14,3,'Neanderthals'),wd(14,3,'So'),[('Neanderthals',1)],.14,120); big_(wd(14,3,'are'),e(14,4),[('In',0),('danger?',1)],.14,120)
card_(A0(14,11),4.4,'NORTH DAKOTA','66 MILLION YEARS AGO',.14); big_(wd(14,14,'asteroid'),e(14,15),[('Where is',0),('the asteroid?',1)],.88,105); big_(wd(14,16,'hundred',1,-.4),wd(14,16,'rock',1,-.3),[('1,900',1),('miles away',0)],.88,110); big_(wd(14,19,'glass'),wd(14,19,'Rock'),[('Glass',1)],.14,140); big_(wd(14,21,'half',1,-.9),wd(14,21,'Three'),[('30',1),('minutes',0)],.14,115); big_(wd(14,21,'Three'),e(14,21,.2),[('3',1),('out of',0),('4',1),('species',0)],.87,120)
card_(A0(14,25),4.,'A SWAMP NEAR THE EQUATOR','300 MILLION YEARS AGO',.14); big_(wd(15,3,'two',1,-.2),e(15,3,.1),[('2+ feet',1),('across',0)],.88,115)
for i,n in enumerate('321'): big_(e(15,5,.10+i*.62),e(15,5,.10+i*.62+.60),[(n,1)],.16,190)
card_(w(15,13,2),4.4,'PLANET EARTH','700 MILLION YEARS AGO',.84); big_(wd(15,13,'fifty',1,-.1),e(15,13),[('56 million',1),('years of ice',0)],.86,105); big_(w(15,14)+.5,e(15,15),[('Anything',0),('alive?',1)],.86,115)
card_(A0(15,18),3.6,'NEWBORN EARTH','4.5 BILLION YEARS AGO',.50); big_(wd(15,23,'twenty',1,-.1),wd(15,23,"It's",3),[('Up to',0),('20×',1),('closer',0)],.86,125); big_(wd(15,23,'inch',1,-.4),e(15,23),[('1.5 inches',1),('a year',0)],.86,110)
card_(A0(15,24),4.,'THE BEGINNING','13.8 BILLION YEARS AGO',.84); big_(wd(15,27,'three',1,-.1),wd(15,27,'Then'),[('380,000',1),('years of fog',0)],.88,105); big_(wd(15,29,'Did'),e(15,30,-.3),[('Did you',0),('find it?',1)],.14,115); big_(wd(15,31,'one',1,-.1),wd(15,31,'landing',1,-.3),[('1%',1),('of the snow',0)],.5,150); big_(wd(15,40,'hydrogen',1,-.1),wd(15,40,'And'),[('Hydrogen',1)],.86,125)
for _i,(kd,a_,b_,r_) in enumerate(TX):   # a title never hangs over the first moments of another place
    for c0,c1 in zip(C,C[1:]):
        if a_+.3<c1[0]<b_-.01 and b_-c1[0]<.5 and c1[1]!=c0[1]: TX[_i]=(kd,a_,c1[0]-.02,r_); break
TINT={'molten':(1,.6,.35),'crash':(1,.6,.35),'rain':(1,.6,.3),'wave':(1,.6,.3),'london':(1,.78,.5),'bed':(.8,.92,1),'crack':(.7,.95,1),'cell':(.7,1,.95)}
BT=w(14,10)-.15
def bar_img():
    if 'bars' in _p: return _p['bars']
    o=[]
    for xr in(0,1):
        im=Image.new('RGBA',(1000,1000),(0,0,0,0)); d=ImageDraw.Draw(im); b=(150,400,850,600)
        if xr: d.rounded_rectangle(b,100,fill=(10,42,51,235),outline=(92,230,238,255),width=14); [d.line((250,y,750,y),fill=(159,246,238,255),width=8) for y in(465,500,535)]; d.ellipse((735,470,795,530),fill=(255,60,60,255))
        else:
            d.rounded_rectangle(b,100,fill=(238,238,232,255)); d.rounded_rectangle((180,418,820,455),18,fill=(255,255,255,255))
        o.append(im.resize((720,720),Image.LANCZOS))
    _p['bars']=o; return o
_cap=[None,-1]
def brand(x,t):
    """the channel's 3D logo (engine/blender/sting.py), laid over the dimmed cave while its line is spoken"""
    lt=t-BT; D=e(14,10)-BT+.35
    if lt<0 or lt>D: return x
    al=sm(0,.45,lt)*(1-sm(D-.45,D,lt)); x=x*(1-.86*al)
    if _cap[0] is None: _cap[0]=cv2.VideoCapture(f'{R}/engine/blender/sting/sting_A.mp4')
    n=min(196,int(max(0,lt-.15)*60*.62)); c=_cap[0]; c.set(1,n); ok,f=c.read()
    if not ok: return x
    z=1.+.012*lt; im=f[340:1720,:,::-1]; fe=np.clip(np.minimum(np.arange(1080),1079-np.arange(1080))/170.,0,1)**1.3; im=(im*fe[None,:,None]).astype(np.uint8); h=930*z; M=np.float32([[h/1380,0,W/2-540*h/1380],[0,h/1380,H*.5-h/2]]); q=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if h<1380 else 1).astype(np.float32)/255
    return 1-(1-x)*(1-q*al)
GRD=dict(F.G)
def grade(n):
    if n in GRD: return dict(GRD[n])
    if n in('fog','clear','stars','burst'): return dict(exp=1.,con=1.12,sat=1.05,vig=.40)
    if n=='snow': return dict(exp=1.3,con=1.05,sat=1.,vig=.45)
    if n in('split',): return dict(exp=.85,con=1.22,sat=1.08,vig=.4)
    warm=dict(shadow=(.92,.98,1.08),high=(1.05,1,.94)); b='beak' if n=='beakout' else 'rain' if n=='three' else n; return dict(exp=EXP.get(b,1.),con=1.17,sat=1.06,vig=.48,**warm)
def lidk(t):
    k=0
    for b in BLK: d=int(math.floor((t-b)*24+1e-6)); k=max(k,{-5:.10,-4:.32,-3:.62,-2:.88,-1:1.,0:1.,1:.90,2:.68,3:.44,4:.24,5:.10}.get(d,0))
    d=(t-MONT[0])*24
    if 0<=d<6: k=max(k,[1.,.9,.68,.44,.24,.10][int(d)])
    for (c,s) in JUMP:
        a=e(c,s)+.02; b=e(c,s)+JD-.22
        if a-.17<=t<b+.30:
            q=1.
            if t<a: q=max(0,(t-a+.17)/.17)
            if t>=b: q=max(0,1-(t-b)/.30)
            k=max(k,q)
    return k
STILL_=lambda n:(n not in ANIM or n in LOOP or n in ONCE) and not n.startswith('eye') and n not in('black','beakout','three','split','fog','clear','stars','burst','snow')
JS=[e(c,s)+JD-.25 for c,s in JUMP]
def isjump(t0): return min(abs(t0-j) for j in JS)<.05 or round(t0,3) in _bk
GR=[]          # groups: consecutive shots of one place are one continuous take
for i,c in enumerate(C):
    if i and C[i-1][1]==c[1] and STILL_(c[1]) and not isjump(c[0]): GR.append(GR[-1])
    else: GR.append(i)
ease=lambda x:(lambda q:q*q*q*(q*(q*6-15)+10))(min(1,max(0,x)))
def picture(i,t):
    """linear picture of shot i at time t (also a little past its end, for dissolves)"""
    a,n,k=C[i]; end=C[i+1][0] if i+1<len(C) else TOTAL; g=GR[i]
    if n=='eye': return eyeshot(k,t-a,t)
    if n=='eyeopen': lt=t-a; q=int(lt*24); cl=[1,1,1,1,.85,.6,.3][max(0,q)] if q<7 else 0; return eye(t,cl,1.05+.05*lt,refl('bed',t) if cl<.45 else None,.95)*sm(0,.2,lt)
    if STILL_(n) and (g!=i or (i+1<len(C) and GR[i+1]==g)):
        a0,_,k0=C[g]; z=k0.get('z',1.); px,py=k0.get('p',(0,0))
        for j in range(g+1,i+1):
            aj,_,kj=C[j]; u=ease((t-aj+.15)/min(2.2,max(1.2,.7*((C[j+1][0] if j+1<len(C) else TOTAL)-aj)))); zj=kj.get('z',1.); pj=kj.get('p',(0,0)); z=math.exp(math.log(z)*(1-u)+math.log(zj)*u); px+=(pj[0]-px)*u; py+=(pj[1]-py)*u
        m=g
        while m+1<len(C) and GR[m+1]==g: m+=1
        return frame_raw(n,dict(k0,z=z,p=(px,py),v=.006,dur=(C[m+1][0] if m+1<len(C) else TOTAL)-a0,z0=k0.get('z',1.)),t-a0,t)
    return frame_raw(n,dict(k,dur=end-a+.35),t-a,t)
def dis(i):
    """length of the dissolve into shot i"""
    if 'dd' in C[i][2]: return C[i][2]['dd']
    if i==0 or GR[i]!=i or isjump(C[i][0]) or C[i][1] in HARD or C[i-1][1] in('black','beakout') or 'bk' in C[i-1][2]: return 0
    return .42 if C[i][1]==C[i-1][1] else .30
def frame(t):
    i=max(k for k,c in enumerate(C) if t>=c[0]-1e-6); a,n,k=C[i]; lt=t-a; k=dict(k,dur=(C[i+1][0] if i+1<len(C) else TOTAL)-a); kl=lidk(t); g='eye' if n.startswith('eye') else n
    if n=='black' or kl>=.995: x=np.zeros((H,W,3),np.float32)+np.float32((.020,.008,.006))*(n!='black')
    else:
        c=picture(i,t)
        if k.get('dark'): c=c*sm(0,.7,lt)
        if k.get('fogin'): q_=1-sm(w(12,13)-a-1.1,w(12,13)-a+1.6,lt); c=fog(c,np.full((H,W),60,np.float32),60,(.52,.42,.34),t,1.6*q_,.25)
        if k.get('bright'): c=c*(1+1.1*(1-sm(0,1.6,lt)))
        th={'bed':.7,'tv':.9}.get(n,1.); tint=TINT.get(n,(1,.88,.72)); _x={'molten':(1,.6,.35),'crash':(1,.6,.35),'rain':(1,.6,.3),'wave':(1,.6,.3),'london':(1,.78,.5),'bed':(.8,.92,1),'crack':(.7,.95,1),'cell':(.7,1,.95)}.get(n,(1,.88,.72)); am={'candles':.10,'wide':.10,'feed':.10,'crack':.05,'impact':.07}.get(n,.12)
        if n=='molten': c=c
        x=finish(bloom(c,th,am,1.,tint),seed=int(t*24)%997,**grade(g)).astype(np.float32)/255
        dd=dis(i)
        if dd and lt<dd:
            n0=C[i-1][1]; c0=picture(i-1,t); t0={'bed':.7,'tv':.9}.get(n0,1.); x0=finish(bloom(c0,t0,am,1.,TINT.get(n0,(1,.88,.72))),seed=int(t*24)%997,**grade('eye' if n0.startswith('eye') else n0)).astype(np.float32)/255; u=ease((lt+.02)/dd); x=np.sqrt(x*x*u+x0*x0*(1-u))
        if kl>0: x=lids(x,kl,i)
    x=np.ascontiguousarray(x); x=brand(x,t); x=np.ascontiguousarray(x); counter(x,t)
    for kd,a_,b_,r in TX:
        if a_-.01<=t<=b_+.01: (card if kd=='card' else big)(x,t,a_,b_,*r)
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='voice': voice(); print(TOTAL)
    if m=='info':
        print(TOTAL,len(C)); L=[(b[0]-a[0],a[1],round(a[0],1)) for a,b in zip(C,C[1:])]; print('long',[(round(d,1),n,t) for d,n,t in L if d>5.2]); print('short',[(round(d,2),n,t) for d,n,t in L if d<.5]); print('jumps',[round(e(*k),1) for k in JUMP]); need={}
        for a,b in zip(C,C[1:]):
            if a[1] in ANIM: need[a[1]]=max(need.get(a[1],0),a[2].get('o',0)+b[0]-a[0])
        print({k:round(v,1) for k,v in need.items()}); print('plates missing',sorted({c[1] for c in C if c[1] in LENS and not os.path.exists(f'/tmp/b/P/{c[1]}.exr')}))
    if m in('stills','shots'):
        ts=[float(q) for q in sys.argv[2].split(',')] if m=='stills' else [min(a[0]+(b[0]-a[0])*.55,b[0]-.05) for a,b in zip(C,C[1:])][int(sys.argv[2]):int(sys.argv[3])]; nc=5 if m=='shots' else 4; o=[]
        for t in ts: q=cv2.resize(frame(t),(480,270),interpolation=3); cv2.putText(q,f'{t:.1f}',(6,16),0,.45,(255,255,0),1); o.append(q)
        while len(o)%nc: o.append(o[0]*0)
        cv2.imwrite(sys.argv[-1] if sys.argv[-1].endswith('.jpg') else '/tmp/b/p.jpg',np.vstack([np.hstack(o[i:i+nc]) for i in range(0,len(o),nc)])[...,::-1],[1,88])
    if m=='film':
        a,b=int(sys.argv[2]),int(sys.argv[3]); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/24).tobytes())
        p.stdin.close(); assert p.wait()==0; os.rename(sys.argv[4]+'.tmp.mp4',sys.argv[4]); print('OK',a,b,flush=True)
