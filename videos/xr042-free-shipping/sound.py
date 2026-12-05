# xr042 (HyperFrames, X-Ray Everyday): adding $22 of stuff to dodge $6 shipping. Phone tap + a sour "bonk" on the $6,
# Dev's yell with a cartoon shake, five items thunking into the cart with a rising cash-register ding each, the scale
# slamming down, the X-ray zap and a bright "prize" fanfare chime on FREE (grey dull blip on the price tag), a fast
# blip cascade as 81 of 100 light up, a tiny sneaky whisper sting on the socks, and the phone tap again (loop).
MUSIC.update(tension_start=wd(4, 0), tension_len=4.0, resolve=wd(5, 0), dip=wd(7, 2), dip_w=1.1)
def tap(): t = t_(0.06); return hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 110) * 1.2
def bonk(): t = t_(0.35); f = 300 - 140 * t / 0.35; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def thunk(): t = t_(0.2); return (lp(rng.standard_normal(len(t)), 500) * 1.5 + np.sin(2 * np.pi * 110 * t)) * np.exp(-t * 28)
for c in cuts:
    if 0.1 < c < TOT - 1: put(whoosh(0.2), c - 0.1, 0.022, pan=rng.uniform(-.4, .4))
put(tap(), 0.25, 0.018); put(bonk(), wd(1, 1) + 0.05, 0.0210)
put(boom(0.5), wd(2, 1) + 0.02, 0.0270)
for i in range(5):
    t0 = 5.55 + 0.35 + i * 0.62 + 0.45
    put(thunk(), t0, 0.024); put(bell(1046 * 2 ** (i / 6)), t0 + 0.04, 0.0072)
put(boom(0.6), 9.54 + 0.5, 0.0360)
put(zap(0.5), 11.92 + 0.03, 0.0270)
put(bell(1568), wd(5, 4), 0.016); put(bell(2093), wd(5, 4) + 0.14, 0.014); put(bell(2637), wd(5, 4) + 0.28, 0.0072)
put(beep(330, 0.12), wd(5, 7), 0.0072)
for i in range(9): put(blip(900 + i * 120), 15.4 + i * 0.22, 0.0072)
put(sweep(1800, 900, 0.25), wd(7, 1), 0.0060)
put(tap(), 19.95, 0.0180)
