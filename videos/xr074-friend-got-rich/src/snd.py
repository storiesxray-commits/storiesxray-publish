import sys,re,json;sys.argv=['x','none']
from scenes import *
p='/home/claude/storiesxray-publish/videos/xr074-friend-got-rich/sound.py';L=open(p).read().split('\n');o=[]
def T0(st):   # time of a put(...) = argument after the sound expression
    d=0;i=st.index('(')+1;arg=[];c=''
    for ch in st[i:]:
        if ch in '([':d+=1
        if ch in ')]':
            if d==0:break
            d-=1
        if ch==',' and d==0:arg.append(c);c='';continue
        c+=ch
    arg.append(c);return float(arg[1])
for l in L:
    if l.startswith('put('):
        k=[q for q in l.split('; ') if not(18.5<=T0(q)<42.1 or 48.45<=T0(q)<62.4)]
        if k:o.append('; '.join(k))
    else:o.append(l)
t=lambda s,k:round(w(s,k),3);a=o.append;B=lambda n:round(A[n][0],2)
a(f'# the scanner tunnel'); 
for i in range(6): a(f'put(whoosh(.34), {B("m1")+.15+.27*i:.2f}, {.010+.0015*i:.4f}, pan={(-1)**i*.35}); put(thump({70-4*i}, .22), {B("m1")+.32+.27*i:.2f}, .030)')
a(f'put(hum(2.4), {B("m1")}, .0060); put(sweep(160, 420, 2.0), {B("m1")}, .008); put(boom(.9), {B("m1")+2.0:.2f}, .030)')
a(f'put(whoosh(.8), {B("m2")-.1:.2f}, .014, pan=-.4); put(whoosh(.8), {B("m2")-.05:.2f}, .014, pan=.4); put(thud(), {B("m2")+.72:.2f}, .050); put(hum(2.4), {B("m2")}, .0045); put(blip(700, .1), {t(5,6)}, .010)')
for i in range(0,46,2): a(f'put(click({1500+26*i}, .03), {B("m3")+.05+i/30:.3f}, .010, pan={-.4+.8*((i*7)%46)/46:.2f})')
for i in range(9): a(f'put(coin({3300+140*((i*5)%9)}), {t(5,13)-.05+.09*i:.3f}, .012, pan={-.4+.1*i:.1f})')
a(f'put(airin(1.2), {B("m4")}, .012); put(bell(880), {t(6,3)}, .024); put(bell(1318.5), {t(6,3)+.10:.2f}, .020); put(thump(60, .5), {t(6,3)}, .050)')
import math
for i in range(12): a(f'put(coin({2500+85*i}), {t(6,5)-.30+i*.115+math.sqrt(3.8/17):.3f}, .026, pan=-.2); put(thump({150+6*i}, .12), {t(6,5)-.30+i*.115+math.sqrt(3.8/17):.3f}, .026, pan=-.2)')
for i in range(6): a(f'put(coin({2500+85*i}), {t(6,12)-.28+i*.13+math.sqrt(3.8/17):.3f}, .026, pan=.25); put(thump({150+6*i}, .12), {t(6,12)-.28+i*.13+math.sqrt(3.8/17):.3f}, .026, pan=.25)')
a(f'put(card(), {t(6,7)+.22:.2f}, .032); put(card(), {t(6,14)+.18:.2f}, .032, pan=.3); put(whoosh(.7), {B("m6")-.1:.2f}, .012)')
a(f'put(hum(1.9), {B("m7")}, .0050); put(whoosh(.8), {B("m7")}, .006); put(airin(1.8), {B("m8")-.3:.2f}, .016); put(heartbeat(), {B("m8")+.35:.2f}, .040); put(heartbeat(), {B("m8")+1.05:.2f}, .040); put(sweep(520, 90, 1.1), {t(7,10)-.1:.2f}, .024); put(boom(1.3), {t(7,11):.2f}, .050)')
for i in range(6): a(f'put(bell({1900-160*i}), {t(7,10)+.12+.13*i:.2f}, .005, pan={(-1)**i*.3})')
a(f'put(ring(2093, 1.8, 2), {B("m9")+.05:.2f}, .020)')
for i in range(8): a(f'put(whoosh(.14), {B("m9")+.1+.21*i:.2f}, .008, pan={(-1)**i*.3}); put(coin({3500+90*i}), {B("m9")+.15+.2*i:.2f}, .008, pan={(-1)**i*.4})')
a(f'put(ring(660, 1.8), {B("m10")}, .018, pan=.2); put(whoosh(1.2), {t(8,5)-.1:.2f}, .009); put(ring(1318.5, 1.8), {t(8,8)}, .018, pan=-.4); put(pour(1.5, 1000, 380), {t(8,10)}, .020, pan=.3); put(ring(330, 2.), {t(8,14)}, .018, pan=.3); put(room(3.8), {B("m10")}, .005)')
a(f'put(room(3.6), {B("g1")}, .006); put(whoosh(1.2), {B("g1")}, .006); put(card(), {t(10,12)}, .036, pan=-.4); put(card(), {t(10,15)}, .036, pan=.4); put(whoosh(.7), {t(10,16)-.35:.2f}, .014); put(thud(), {t(10,16)+.40:.2f}, .034)')
a(f'put(whoosh(.45), {t(11,3)-.22:.2f}, .014); put(card(), {t(11,3)+.2:.2f}, .028); put(room(3.3), {B("g3")}, .005); put(whoosh(.5), {t(11,7)-.45:.2f}, .012, pan=-.3); put(card(), {t(11,7)+.12:.2f}, .036, pan=-.3); put(card(), {t(11,7)+.42:.2f}, .024, pan=.4); put(pour({t(11,10)-t(11,7)+.3:.2f}, 420, 1100), {t(11,7)}, .028, pan=-.3); put(ring(880, 1.3), {t(11,10)+.2:.2f}, .018, pan=-.3)')
a(f'put(hum(2.6), {B("g5")}, .0045); put(sweep(110, 170, 2.4), {B("g5")}, .010); put(whoosh(.6), {t(12,5)-.3:.2f}, .016); put(boom(1.), {t(12,5)+.25:.2f}, .040)')
a(f'put(whoosh(.45), {t(12,14)-.55:.2f}, .016); put(card(), {t(12,14)-.05:.2f}, .050, pan=-.2); put(thump(56, .6), {t(12,14)-.05:.2f}, .070); put(whoosh(1.), {t(12,14)+.2:.2f}, .010); put(ring(988, 1.6), {t(12,15)+.4:.2f}, .016, pan=.4); put(room(3), {B("g6")}, .005)')
open(p,'w').write('\n'.join(o)+'\n')
