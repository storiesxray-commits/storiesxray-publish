# xr065: a big empty hall, a water hall, a quiet waiting room, brick corridors, a garden. The X-ray is a thin high scan; the double has its own reversed breath.
# Music: slow piano question in minor; silence before "guessed"; major from "Next time".
_wd = wd; _put = put
def put(x, at, g=1.0, **k): return _put(x, at, g * 1.55, **k)
def wd(i, j): return _wd(i, j - 1)      # words counted from 1 here
_C = {s["id"]: s["start"] for s in cuts} if isinstance(cuts, list) and cuts and isinstance(cuts[0], dict) else {s["id"]: s["start"] for s in __import__("json").load(open(f"{ROOT}/videos/{VID}/hyperframes/shots.json"))}
_o = list(_C); _E = {a: (_C[_o[i + 1]] if i + 1 < len(_o) else TOT) for i, a in enumerate(_o)}
c = lambda k: _C[k]; L_ = lambda k: _E[k] - _C[k]
MUSIC.update(voice_lift=[(0.0, 1.45, 8)], tension_start=6.0, tension_len=80.0, resolve=c("s38"), dip=c("s31") + .1, dip_w=.55, gain=1.12, sfx_duck=.7, motif=dict(start=0.0, bpm=54, minor=[220.0, 329.63, 246.94, 329.63, 174.61, 261.63, 220.0, 261.63], major=[220.0, 329.63, 277.18, 329.63, 185.0, 277.18, 220.0, 277.18], gain=.09))
N_ = lambda d: rng.standard_normal(len(t_(d)))
def air(d, g=.35): return under(d) * g
def hall(d): t = t_(d); return bp(N_(d), 120, 700) * env(d, .35, .35) * (.8 + .2 * np.sin(2 * np.pi * .23 * t))
def step(): t = t_(.26); return lp(N_(.26), 300) * np.exp(-t * 24) * 1.8 + .45 * np.sin(2 * np.pi * 76 * t) * np.exp(-t * 22) + bp(N_(.26), 1200, 3600) * np.exp(-t * 60) * .25
def cloth(d=.35): t = t_(d); return bp(N_(d), 500, 3800) * np.sin(np.pi * t / d) ** 2
def scan(d=.9): t = t_(d); f = 420 + 900 * (t / d); return (.35 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .5 * bp(N_(d), 1800, 5200)) * np.sin(np.pi * t / d) ** 1.5
def breath(d=.8): t = t_(d); return bp(N_(d), 700, 2600) * (t / d) ** 2.2 * env(d, .02, .04)          # swells backwards: the double
def shimmer(d): t = t_(d); return (np.sin(2 * np.pi * 1318.5 * t) + .6 * np.sin(2 * np.pi * 1975.5 * t + 1) + .4 * np.sin(2 * np.pi * 2637 * t)) * env(d, .3, .4) * (.7 + .3 * np.sin(2 * np.pi * 3.1 * t))
def water(d): t = t_(d); return (lp(N_(d), 420, 3) * 2.2 + bp(N_(d), 500, 1500) * .25 * (1 + np.sin(2 * np.pi * .7 * t))) * env(d, .3, .3)
def drops(d, r=5):
    t = t_(d); y = np.zeros(len(t))
    for k in range(int(d * r)):
        a = rng.random() * d * .92; f = 520 + 700 * rng.random(); q = np.clip(t - a, 0, 9); y += np.where(t >= a, np.sin(2 * np.pi * (f * q + f * 2.2 * q * q)) * np.exp(-q * 34), 0) * (.4 + .6 * rng.random())
    return y
def fill(d=1.3): t = t_(d); f = 260 + 420 * t / d; return (bp(N_(d), 500, 2400) * .8 + .5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * (.5 + .5 * np.sin(2 * np.pi * 9 * t))) * env(d, .08, .45)
def birds(d):
    t = t_(d); y = np.zeros(len(t))
    for k in range(int(d * 1.6)):
        a = rng.random() * d * .85; f = 2900 + 1500 * rng.random(); q = np.clip(t - a, 0, .16); y += np.where((t >= a) & (t < a + .16), np.sin(2 * np.pi * (f * q + 2600 * np.sin(q * 38) * q)) * np.sin(np.pi * q / .16), 0)
    return y
def leaves(d): t = t_(d); return bp(N_(d), 1400, 6500) * (.45 + .55 * np.sin(2 * np.pi * .4 * t) ** 2) * env(d, .3, .3)
def clock(): return tick(True)
def switch(): t = t_(.12); return hp(N_(.12), 1500) * np.exp(-t * 90) + .6 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40)
def ring(f=3400): t = t_(.5); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.47 * t) + .3 * np.sin(2 * np.pi * f * 2.09 * t)) * np.exp(-t * 11)
# hall: Sam and his double
put(hall(3.0), 0, .022); put(thump(47, 1.1), 0, .10); put(step(), .0, .06); put(breath(.8), .02, .034); put(ring(1180), .02, .010); put(shimmer(1.6), 0, .008); put(step(), .62, .025); put(step(), 1.20, .24); put(np.flip(thump(47, 1.0)), .68, .10); put(breath(.5), 1.12, .10); put(thump(41, .9), 1.19, .98); put(step(), 1.75, .026); put(step(), 2.35, .024)
put(air(3.2), c("s03"), .008); put(cloth(.35), wd(3, 3) - .1, .030); put(thump(64, .4), wd(3, 3), .07); [put(step(), c("s03") + .25 + .62 * k, .018) for k in range(2)]
put(air(L_("s04") + L_("s04b")), c("s04"), .010); put(birds(L_("s04") + L_("s04b")), c("s04"), .0022); put(scan(.62), wd(4, 8) - .37, .024); put(shimmer(1.2), wd(4, 9) - .1, .003); put(glass(), wd(4, 9) + .1, .006)
put(air(L_("s05"), .3), c("s05"), .009); put(breath(.7), c("s05") + .05, .026); put(sweep(300, 90, .5), _E["s05"] - .45, .012); put(cloth(.45), wd(5, 7), .022); put(step(), wd(5, 7) + .35, .022)
put(np.flip(breath(.6)), wd(2, 3) - .05, .030); put(ring(1750), wd(3, 3) + .02, .010); put(shimmer(1.4), wd(3, 3), .004)   # the double breaks up; the place answers
# a place being built; the headset
put(hum(L_("s06")), c("s06"), .004); put(scan(1.3), c("s06") + .05, .014); [put(thump(58 + 6 * k, .3), wd(6, 3) - .05 + .22 * k, .050) for k in range(5)]; put(breath(.7), wd(6, 9) - .55, .026); put(whoosh(.6), _E["s06"] - .55, .014)
put(air(2.4, .3), c("s08"), .008); put(cloth(.5), c("s08") + .1, .024); put(click(520, .06), wd(7, 3) + .1, .06); put(thump(90, .2), wd(7, 3) + .1, .05); put(cloth(.4), c("s08b") + .1, .014); _p = wd(7, 6) - .25; _q = (_E["s08b"] - .62 - _p) / 4; [put(click(900, .04), _p + _q * k, .030) for k in range(5)]; put(whoosh(.55), _E["s08b"] - .50, .016)
# water hall / quiet room, the same steps in both
put(water(L_("s09") + .5), c("s09") - .15, .022); put(drops(L_("s09")), c("s09"), .006); [put(step(), c("s09") + .35 + .78 * k, .022) for k in range(4)]
put(sweep(420, 160, .5), c("s10") + .02, .010); [put(click(900, .03), c("s10") + .13 + .09 * k, .026) for k in range(4)]; put(whoosh(.40), _E["s10"] - .30, .014)
put(air(L_("s11"), .35), c("s11"), .010); [put(clock(), c("s11") + .4 + k, .010) for k in range(4)]; [put(step(), c("s11") + .35 + .78 * k, .020) for k in range(4)]; put(paper(.2), wd(8, 12), .008)
put(water(L_("s12")), c("s12"), .014); [put(clock(), c("s12") + .3 + k, .009) for k in range(2)]
# the skeleton, tank by tank
put(scan(L_("s13") - .6), wd(10, 2) - .1, .022); put(shimmer(1.2), _E["s13"] - .9, .003)
_t0 = c("s14") + .05; _t1 = wd(11, 6) + .45; [(put(whoosh(.34), _t0 + (_t1 - _t0 - .42) * j / 4 + .08, .012), put(ring(2300 + 260 * j), _t0 + (_t1 - _t0 - .42) * j / 4 + .42, .012), put(thump(60 + 7 * j, .3), _t0 + (_t1 - _t0 - .42) * j / 4 + .42, .055)) for j in range(5)]
put(hum(L_("s14") + L_("s15")), c("s14"), .003); put(scan(.9), c("s15") + .25, .018); put(scan(.7), wd(11, 12) + .55, .016); [put(tick(k % 2 == 0), wd(11, 12) - .05 + .1 * k, .010) for k in range(5)]
put(shimmer(L_("s16")), c("s16"), .004); put(hall(L_("s16")), c("s16"), .012); put(thump(46, .9), c("s16") + .05, .06)
# forgetting, and the new room
put(sweep(300, 120, 1.2), c("s17a") + .1, .008); put(water(L_("s17a") + L_("s17")), c("s17a"), .012); [put(switch(), c("s17") + .05 + .38 * k, .030) for k in range(5)]
put(sweep(160, 330, 1.0), c("s18") + .1, .006); [put(clock(), c("s18") + 1.2 + k, .009) for k in range(3)]; put(breath(.7), wd(13, 15) - .65, .020); put(shimmer(1.2), wd(13, 15) - .1, .004)
# 27 and 17
put(air(2.6, .3), c("s19a"), .008); put(ring(2300), c("s19a") + .22, .012); put(ring(2300), c("s19a") + .52, .012); put(whoosh(.5), c("s19") + .02, .010)
put(fill(1.4), wd(14, 8) + .05, .030); put(drops(1.6, 6), wd(14, 8) + 1.1, .007); put(fill(1.0), wd(14, 17) - .10, .028); put(drops(1.0, 6), wd(14, 17) + .7, .006); put(thump(52, .6), wd(14, 17) + .45, .05)
put(hall(L_("s20")), c("s20"), .014); put(scan(.8), wd(15, 3) - .3, .020); put(shimmer(1.6), wd(15, 3) + .1, .0035); put(whoosh(.8), c("s21") + .0, .010); put(sweep(520, 150, .7), wd(16, 7) + .12, .012)
put(hum(L_("s21")), c("s21"), .003); put(shimmer(2.2), c("s21") + .2, .003); put(sweep(300, 200, 1.0), wd(16, 8) - .1, .006)
put(hall(L_("s22")), c("s22"), .012); put(lp(water(2.2), 380) * 1.4, c("s22"), .018); put(np.flip(breath(.7)), wd(16, 16) - .15, .018); put(shimmer(1.5), wd(16, 16) + .1, .004)
# corridor, the name of the channel
put(hall(L_("s23") + L_("s24")), c("s23"), .016); [put(step(), c("s23") + .25 + .66 * k, .026) for k in range(10)]; [put(hp(step(), 500), c("s23") + .9 + .58 * k, .016) for k in range(9)]; put(breath(.7), wd(17, 3) - .4, .020)   # his double, lighter, always a step before him
put(rumble(1.6), wd(17, 7) - .2, .010)
put(scan(.55), wd(18, 5) - .1, .014)
# second test
put(whoosh(.35), wd(20, 8) - .28, .010); put(whoosh(.35), wd(20, 10) - .14, .010)
put(air(1.7, .3), c("s25"), .008); put(blip(620, .09), c("s25") + .22, .016); put(blip(780, .09), c("s25") + .56, .016); put(whoosh(.55), _E["s25"] - .50, .016)
put(hall(L_("s26")), c("s26"), .010); [put(whoosh(.5), c("s26") + a, .009) for a in (.5, 2.5)]; put(shimmer(L_("s26")), c("s26"), .0022)
put(birds(L_("s27") + L_("s28")), c("s27"), .0030); put(leaves(L_("s27") + L_("s28")), c("s27"), .007); put(hall(1.6), c("s27"), .012); put(scan(.65), c("s27") + .30, .020); put(ring(2700), wd(19, 17) + .2, .008)
[put(bp(N_(.2), 700, 3200) * np.exp(-t_(.2) * 22), c("s28") + .15 + .42 * k, .020) for k in range(4)]; put(scan(.4), wd(20, 8) - .1, .020); put(scan(.4), wd(20, 10) - .1, .020); put(sweep(300, 110, .3), wd(20, 3), .012)
put(birds(2.2), c("s29a"), .0025); put(leaves(2.2), c("s29a"), .006); put(breath(.7), c("s29a") + .05, .022); put(shimmer(1.4), c("s29a") + .6, .003)
put(birds(L_("s29")), c("s29"), .0022); put(leaves(L_("s29")), c("s29"), .005); [put(blip(620 + 70 * k, .10), wd(21, 5) - .03 + .10 * k, .012) for k in range(5)]; put(breath(.8), wd(21, 5) - .5, .020)
put(birds(1.7), c("s30"), .0025); put(leaves(1.7), c("s30"), .006); [put(hp(step(), 500), c("s30") + .3 + .36 * k, .018 - .004 * k) for k in range(4)]
# the coin
_g = wd(23, 6) + .25; put(leaves(L_("s31")), c("s31"), .004); [put(ring(3300 + 40 * (k % 3)), c("s31") + .05 + .165 * k, .0035) for k in range(max(0, int((_g - 1.05 - c("s31")) / .165)))]
[put(ring(3000), _g - 1.05 + 1.05 * (1 - (1 - k / 15) ** 1.7), .0045 + .0004 * k) for k in range(15)]; put(ring(2600), _g + .12, .009); put(thump(120, .16), _g, .030)
put(air(L_("s32"), .3), c("s32"), .009); put(np.flip(breath(.8)), wd(24, 3) - .1, .022); [put(step(), c("s32") + .3 + .6 * k, .018) for k in range(3)]
put(air(L_("s33"), .35), c("s33"), .010); put(scan(.95), wd(25, 2) - .40, .022)
[put(ring(1500 + 300 * k), c("s34") + .33 + .30 * k, .008) for k in range(3)]; put(thump(70, .4), wd(25, 9) + .28, .05); put(shimmer(L_("s34")), c("s34"), .0035); put(sweep(240, 700, 1.4), wd(25, 9) - .4, .006); put(ring(3100), wd(25, 9) + .1, .009); put(np.flip(breath(.7)), wd(25, 12), .016)
put(air(L_("s35") + L_("s36")), c("s35"), .010); put(birds(L_("s35") + L_("s36")), c("s35"), .0018); put(scan(.35), c("s35") + .08, .016); put(sweep(500, 220, .22), wd(26, 3) + .20, .012); put(scan(.35), wd(26, 3) + .32, .016); put(scan(.62), c("s36") + .0, .018); [put(blip(1100, .05), c("s36") + .66 + .09 * k, .010) for k in range(3)]
put(hum(L_("s37")), c("s37"), .004); put(switch(), c("s37") + .15, .030); put(whoosh(1.0), c("s37") + .3, .008); put(scan(1.0), wd(27, 6) - .1, .018); put(whoosh(.5), _E["s37"] - .42, .016)
# resolution
[put(step(), c("s38") + .3 + .7 * k, .020) for k in range(5)]; put(air(L_("s38"), .3), c("s38"), .008); [put(hp(step(), 500), c("s38") + .05 + .7 * k, .014 - .004 * k) for k in range(3)]; put(np.flip(breath(.9)), wd(28, 4), .016)
put(air(L_("s39"), .35), c("s39"), .010); put(scan(1.3), wd(28, 11) - .25, .020); put(breath(.9), wd(28, 14) - .75, .024); put(shimmer(1.6), wd(28, 14) - .2, .005); put(thump(48, 1.0), wd(28, 14) + .1, .07)
