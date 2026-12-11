# xr047 (hyperframes, X-Ray Everyday): first night in a hotel. Low hotel-room air hum and a ticking clock under the bed shots,
# the X-ray zap + a slow radar ping on "guard duty", a lamp click on "Half my WHAT?", a sleep-lab beep chorus counting to 35,
# deep slow-wave drones (one calm, one restless) for the two halves, a sharp beep and a stopwatch tick for the wake-up,
# the ice machine's clunk and ice cascade in the hallway, a cartoon-free low growl swell under the bear thought (soft),
# a sweeping sonar for the night watch, a door-hanger flip, and a warm settle as both halves fall asleep.
def st(i): return tm["sentences"][i - 1]["start"]
MUSIC.update(tension_start=st(4), tension_len=st(9) - st(4), resolve=st(10) - 0.2, dip=wd(5, 8) - 0.25, dip_w=0.3)
def aircon(d): t = t_(d); return lp(rng.standard_normal(len(t)), 220, 3) * 2.5 * env(d, 0.3, 0.3)
def clk(): t = t_(0.03); return np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 200)
def ping(f=1800): t = t_(0.8); return np.sin(2 * np.pi * f * t) * np.exp(-t * 5) * (1 + 0.3 * np.sin(2 * np.pi * 7 * t))
def lampclick(): t = t_(0.06); return (bp(rng.standard_normal(len(t)), 1500, 6000) + np.sin(2 * np.pi * 900 * t)) * np.exp(-t * 90)
def drone(d, f): t = t_(d); return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2 * t)) * env(d, 0.3, 0.4) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.8 * t))
def clunk(): t = t_(0.5); return (lp(rng.standard_normal(len(t)), 500) * np.exp(-t * 14) * 1.4 + np.sin(2 * np.pi * (90 - 40 * t) * t) * np.exp(-t * 8))
def ice(d=0.6): t = t_(d); x = np.zeros(len(t))
for _ in range(0): pass
def cascade(d=0.6):
    t = t_(d); y = np.zeros(len(t))
    for k in range(14):
        a = int(rng.uniform(0, d * 0.8) * SR); n = min(len(t) - a, int(0.05 * SR)); tt = np.arange(n) / SR
        y[a:a + n] += np.sin(2 * np.pi * rng.uniform(2500, 4200) * tt) * np.exp(-tt * 90)
    return y
def growl(d=1.0): t = t_(d); return lp(rng.standard_normal(len(t)), 160, 3) * 3 * env(d, 0.25, 0.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
def flip(): t = t_(0.18); return hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 25)
C = [0, 3.75, 5.9, 7.5, 11.92, 15.87, 19.25, 20.35, 21.76, 23.77, 25.74, TOT]
put(aircon(C[1]), 0, 0.02); put(aircon(C[2] - C[1]), C[1], 0.012); put(aircon(C[3] - C[2]), C[2], 0.015); put(aircon(TOT - C[10]), C[10], 0.015)
for k in range(int(C[1] / 0.5)): put(clk(), 0.25 + k * 0.5, 0.012)
for k in range(int((TOT - C[10]) / 0.5)): put(clk(), C[10] + 0.25 + k * 0.5, 0.008)
for c in C[1:-1]:
    if abs(c - C[1]) > 0.2 and abs(c - C[4]) > 0.2: put(whoosh(0.22), c - 0.12, 0.02, pan=rng.uniform(-.4, .4))
put(zap(0.5), C[1] - 0.25, 0.03); put(ping(1500), C[1] + 0.3, 0.012)
put(lampclick(), C[2] + 0.28, 0.06); put(sweep(500, 1600, 0.3), wd(3, 2) - 0.1, 0.012)
for i in range(35):
    put(blip(1200 + 30 * (i % 7)), wd(4, 3) - 0.3 + i * 0.022, 0.004)
put(bell(1760), wd(4, 3) + 0.5, 0.01)
put(zap(0.5), C[4] - 0.25, 0.035); put(drone(C[5] - C[4], 55), C[4], 0.012); put(drone(C[5] - wd(5, 4), 82.4), wd(5, 4), 0.01)
put(beep(2400, 0.14), wd(6, 1), 0.03); put(beep(2400, 0.14), wd(6, 1) + 0.18, 0.025)
for i in range(6): put(tick(i % 2 == 0), wd(6, 5) - 0.6 + i * 0.1, 0.018)
put(sweep(600, 1900, 0.3), wd(6, 5) - 0.1, 0.012)
put(clunk(), wd(7, 2) + 0.05, 0.07); put(cascade(0.6), wd(7, 2) + 0.08, 0.03)
put(growl(1.1), C[7] + 0.2, 0.012)
put(ping(1100), C[8] + 0.1, 0.01); put(ping(1100), C[8] + 1.2, 0.008)
put(flip(), wd(9, 1), 0.05)
put(sweep(900, 400, 1.0), wd(10, 2), 0.008)
put(bell(1318), TOT - 1.2, 0.008); put(bell(1760), TOT - 0.8, 0.007)
