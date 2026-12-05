# xr038 (cartoon, X-Ray Everyday): the new TV that stops being exciting. Party sparkle on day one, a fast calendar
# riffle from day 1 to day 30 with a deflating slide whistle, the phone buzz on the couch, time freezes on "his brain did"
# (zap + low hum), a rising-then-falling sweep for the joy curve, a 1978 tape click for the lottery interview, two soft
# bells for the everyday-joy bars, Rick's "BIGGER?" boom, a warm lift when the friend comes over, and a chime on the loop.
MUSIC.update(tension_start=wd(5, 0), tension_len=10.0, resolve=wd(12, 0) - 0.2, dip=wd(5, 0) - 0.3, dip_w=0.4)
def riffle(n=14): 
    out = np.zeros(int(SR * (n * 0.05 + 0.1)))
    for k in range(n):
        t = t_(0.04); s = hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 90); i = int(k * 0.05 * SR); out[i:i + len(s)] += s[:len(out) - i]
    return out
def deflate(): t = t_(0.9); f = 900 - 650 * (t / 0.9); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.9, 0.02, 0.2) * 0.6
def buzz(d=0.3): t = t_(d); return np.sign(np.sin(2 * np.pi * 150 * t)) * 0.35 * env(d, 0.01, 0.05) * (np.sin(2 * np.pi * 12 * t) > -0.2)
def click(): t = t_(0.12); return hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 70) * 1.6
for c in cuts:
    if 0.1 < c < TOT - 1: put(whoosh(0.22), c - 0.11, 0.025, pan=rng.uniform(-.4, .4))
put(bell(1568), 0.2, 0.016); put(bell(2093), 0.45, 0.012)                 # day-one sparkle
put(boom(0.6), wd(2, 3) + 0.02, 0.05)                                     # WINDOW to HEAVEN
put(riffle(), wd(3, 0) - 0.05, 0.03); put(deflate(), wd(3, 1) + 0.1, 0.03) # day 1 -> 30, joy drains
for k in range(2): put(buzz(0.25), wd(3, 4) + k * 0.45, 0.018)            # phone on the couch
put(zap(0.5), wd(5, 0) + 0.05, 0.045); put(hum(7.5), wd(5, 0) + 0.15, 0.012)   # freeze
put(sweep(300, 900, 0.3), wd(6, 3) - 0.1, 0.015)
put(sweep(500, 1800, 0.35), wd(7, 0) + 0.1, 0.02); put(sweep(1800, 400, 1.6), wd(7, 0) + 0.5, 0.018)  # the joy curve
put(click(), wd(8, 0), 0.05); put(tick(True), wd(8, 2), 0.01)            # 1978 tape
put(bell(988), wd(10, 2), 0.014); put(bell(1318), wd(10, 2) + 0.18, 0.014)
put(boom(0.5), wd(11, 4), 0.05)                                           # BIGGER
put(sweep(400, 1600, 0.5), wd(12, 1) - 0.3, 0.022)                        # friend over, joy climbs
put(bell(1760), wd(13, 0) + 0.05, 0.012); put(bell(2349), wd(13, 0) + 0.25, 0.009)
