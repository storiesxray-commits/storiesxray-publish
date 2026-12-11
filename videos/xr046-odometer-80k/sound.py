# xr046 (hyperframes, X-Ray Everyday): the odometer. Night-drive road rumble under the car shots, odometer drum ticks
# rolling into 80,000, a heavy hit + digital glitch when the offer drops, a gasp-sting for Dana, a wide whoosh up into the
# auction lot and a counter ticking to 22 million, the X-ray zap + low hum on the Reality Freeze, a dead-silent beat right
# before "two hundred" and a metal thud when the car falls off the price cliff, whooshes for each overhead mile sign with a
# drop tone per -$200, a dealer-lot buzz, a gavel knock on "You do." with the spotlights clunking on, the bid ticking down,
# the X-ray scan for the shopper's head, rain + one wiper swish for the sigh, and a soft shimmer as the echo frame loops.
def st(i): return tm["sentences"][i - 1]["start"]
MUSIC.update(tension_start=st(3), tension_len=st(9) - st(3), resolve=st(11) - 0.3, dip=wd(4, 8) - 0.22, dip_w=0.32)
def rumble2(d): t = t_(d); return lp(rng.standard_normal(len(t)), 120, 3) * 3.5 * env(d, 0.2, 0.3) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t))
def glitch(d=0.3): t = t_(d); sq = np.sign(np.sin(2 * np.pi * 180 * t)) * (np.sin(2 * np.pi * 23 * t) > 0); return bp(rng.standard_normal(len(t)), 1500, 6000) * 0.6 * env(d, 0.005, 0.05) + sq * 0.25 * env(d, 0.005, 0.05)
def hit(): t = t_(0.9); return (np.sin(2 * np.pi * (60 * t - 25 * t * t)) * np.exp(-t * 5) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 18) * 0.8)
def drum_tick(): t = t_(0.05); return (bp(rng.standard_normal(len(t)), 1800, 5000) * 0.5 + np.sin(2 * np.pi * 900 * t)) * np.exp(-t * 110)
def gavel(): t = t_(0.3); return (np.sin(2 * np.pi * 420 * t) + 0.6 * np.sin(2 * np.pi * 980 * t)) * np.exp(-t * 28) + lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 60) * 0.7
def clunk(): t = t_(0.25); return lp(rng.standard_normal(len(t)), 700) * np.exp(-t * 25) * 1.2
def rain(d): t = t_(d); return bp(rng.standard_normal(len(t)), 1200, 7000) * 0.5 * env(d, 0.15, 0.25)
def drop(f0=700): t = t_(0.35); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f0 * 0.45, len(t))) / SR) * np.exp(-t * 7)
def crowd(d): t = t_(d); return bp(rng.standard_normal(len(t)), 250, 1400) * 0.8 * env(d, 0.3, 0.3) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * t))
C = [0, 3.55, 6.0, 9.33, 12.72, 14.15, 17.27, 19.38, 23.32, 27.8, 29.92, TOT]
# ambience beds
put(rumble2(C[1] - 0.05), 0.0, 0.03); put(rumble2(C[2] - C[1]), C[1], 0.025); put(rumble2(C[6] - C[5]), C[5], 0.035)
put(rumble2(C[5] - C[4]), C[4], 0.02); put(rumble2(C[11] - C[10]), C[10], 0.02)
put(crowd(C[7] - C[6]), C[6], 0.01); put(crowd(C[8] - C[7]), C[7], 0.012)
put(rain(C[10] - C[9]), C[9], 0.005)
# S1 odometer
flip = wd(1, 7) + 0.02
for i in range(9): put(drum_tick(), flip - 0.9 + i * 0.1, 0.03 + 0.004 * i)
put(hit(), flip, 0.11); put(glitch(0.32), flip - 0.05, 0.03)
# cuts
for c in C[1:-1]:
    if abs(c - C[3]) > 0.2 and abs(c - C[8]) > 0.2: put(whoosh(0.22), c - 0.12, 0.022, pan=rng.uniform(-.4, .4))
put(sweep(300, 900, 0.3), wd(2, 0) - 0.1, 0.01)
put(whoosh(0.9), C[2] + 0.05, 0.03)
for i in range(14): put(tick(i % 2 == 0), wd(3, 1) + i * 0.07, 0.016)
put(bell(1760), wd(3, 4) + 0.05, 0.012)
# S4 X-ray
put(zap(0.5), C[3] - 0.25, 0.045); put(hum(C[4] - C[3]), C[3], 0.01)
put(sweep(400, 1300, 1.6), C[3] + 0.4, 0.008)
put(thud(), wd(4, 8) - 0.04, 0.09); put(drop(520), wd(4, 8), 0.03); put(bell(1318), wd(4, 8) + 0.12, 0.012)
put(sweep(900, 2600, 0.3), wd(5, 1) - 0.1, 0.012)
# S6 signs
for k, j in ((0, 3), (1, 8)):
    a = wd(6, j); put(whoosh(0.5), a + 0.25, 0.04, pan=0.0); put(drop(760 - 60 * k), a + 0.3, 0.035)
put(whoosh(0.4), C[5] + 0.0, 0.03)
# S8 auction
put(gavel(), wd(8, 0) - 0.01, 0.08); put(clunk(), wd(8, 1), 0.08); put(clunk(), wd(8, 1) + 0.09, 0.06)
for i in range(4): put(tick(i % 2 == 0), wd(8, 3) + i * 0.1, 0.018)
put(blip(1100), wd(8, 7) - 0.05, 0.015)
# S9 X-ray head
put(zap(0.4), C[8] - 0.2, 0.035); put(hum(C[9] - C[8]), C[8], 0.008)
put(blip(1500), wd(9, 3), 0.016); put(blip(1900), wd(9, 5), 0.014); put(blip(700), wd(9, 9), 0.016)
# S10 rain + wiper
put(whoosh(0.5), wd(10, 2), 0.008)
# S11 echo
put(sweep(500, 1500, 0.5), C[10] + 0.2, 0.01); put(blip(1300), wd(11, 2), 0.012)
put(bell(1568), TOT - 1.0, 0.008); put(bell(2093), TOT - 0.7, 0.007)
