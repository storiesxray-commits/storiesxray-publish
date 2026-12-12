# xr049 (hyperframes, X-Ray Everyday): why the gym is "always" packed (class-size / inspection paradox).
# Frame 0 hit + gym bed (muffled four-on-the-floor through the speakers, treadmill whir, plate clanks), one blip per counted head
# up to FORTY, the X-ray zap on the freeze, a rising blip per hourly bar, a lonely 3 a.m. fluorescent hum with a single treadmill,
# the clock spin + light-bank CLACKS + crowd murmur when 6 p.m. hits, a campus bell, a riser and a real silence before
# "a hundred forty-seven", the number THUMP, a crash-zoom whoosh, the X-ray zap and a rain of dot ticks, the gym again,
# and a warm daylight resolve for 2 p.m.
def st(i): return tm["sentences"][i - 1]["start"]
C = [0, 3.3, 5.0, 9.0, 10.78, 15.05, 18.08, 19.3, 23.55, 25.0, 27.25, 28.9, TOT]
MUSIC.update(tension_start=st(5), tension_len=st(8) - st(5) + 2.0, resolve=st(12) - 0.3, dip=wd(8, 3) - 0.35, dip_w=0.5)
def whir(d): t = t_(d); return bp(rng.standard_normal(len(t)), 300, 1600) * 0.9 * env(d, 0.2, 0.3) * (0.8 + 0.2 * np.sin(2 * np.pi * 3.1 * t))
def clank(): t = t_(0.35); return (np.sin(2 * np.pi * 820 * t) + 0.7 * np.sin(2 * np.pi * 1310 * t) + 0.4 * np.sin(2 * np.pi * 2290 * t)) * np.exp(-t * 16) * 0.7 + hp(rng.standard_normal(len(t)), 2000) * np.exp(-t * 60) * 0.5
def murmur(d): t = t_(d); return bp(rng.standard_normal(len(t)), 220, 1300) * 1.5 * env(d, 0.25, 0.3) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.9 * t))
def flhum(d): t = t_(d); return (np.sin(2 * np.pi * 120 * t) * 0.5 + np.sin(2 * np.pi * 240 * t) * 0.25) * env(d, 0.2, 0.3)
def clack(): t = t_(0.18); return hp(rng.standard_normal(len(t)), 900) * np.exp(-t * 40) + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30) * 0.6
def beat(d, bpm=124):
    t = t_(d); y = np.zeros(len(t)); per = 60 / bpm
    for k in range(int(d / per)):
        a = int(k * per * SR); n = min(len(t) - a, int(0.25 * SR)); tt = np.arange(n) / SR
        y[a:a + n] += np.sin(2 * np.pi * (62 - 30 * tt) * tt) * np.exp(-tt * 13)
        if k % 2: m = min(len(t) - a, int(0.06 * SR)); y[a:a + m] += hp(rng.standard_normal(m), 5000) * np.exp(-np.arange(m) / SR * 70) * 0.25
    return lp(y, 900)
def schoolbell(): return bell(1046) * 0.7 + bell(1318) * 0.4
# cold open: hit on frame 0, gym bed, a blip per counted head, crash on FORTY
put(thump(52, 0.45), 0, 0.16); put(beat(C[1] + 0.1), 0, 0.06); put(whir(C[1]), 0, 0.02); put(murmur(C[1]), 0, 0.015)
for k in range(3): put(clank(), 0.5 + k * 0.9, 0.018, pan=-0.4 + 0.4 * k)
n0, f = 0.15, wd(1, 6)
for k in range(40): put(blip(900 + 18 * k, 0.05), n0 + (f - n0) * k / 40, 0.006, pan=-0.6 + 1.2 * ((k * 7) % 13) / 12)
put(boom(0.9), f, 0.05); put(clank(), f, 0.03)
# freeze: zap + glassy stop, checks ping
put(zap(0.5), C[1] - 0.2, 0.035); put(hiss(1.4), C[1], 0.006)
put(bell(1568), wd(2, 1), 0.012); put(bell(1760), wd(2, 2), 0.012)
# 24 bars rise: a blip each, then the clock sweep and a soft tick to 3 AM
put(whoosh(0.4), C[2] - 0.12, 0.025)
for i in range(24): put(blip(500 + 40 * i, 0.06), C[2] + 0.45 + i * 0.045, 0.006)
for k in range(10): put(tick(k % 2 == 0), C[2] + 0.5 + k * 0.14, 0.008)
put(sweep(900, 300, 0.6), wd(3, 5) - 0.35, 0.008); put(bell(988), wd(3, 6), 0.01)
# Mike yelling: gym bed back, a plate drop
put(beat(C[4] - C[3]), C[3], 0.045); put(murmur(C[4] - C[3]), C[3], 0.012); put(clank(), wd(4, 4), 0.025)
# 3 AM: fluorescent hum, one treadmill, then the clock spins, light banks CLACK, the room fills
six = wd(5, 3) - 0.15
put(flhum(six - C[4]), C[4], 0.03); put(whir(six - C[4]), C[4], 0.02, pan=-0.3)
for k in range(int((six - C[4]) / 0.36)): put(thud(), C[4] + 0.1 + k * 0.36, 0.006, pan=-0.3)
put(sweep(300, 1500, 0.55), six - 0.55, 0.012)
for k in range(10): put(tick(True), six - 0.55 + k * 0.05, 0.006)
for k in range(3): put(clack(), six + 0.03 * k, 0.05, pan=-0.5 + 0.5 * k)
put(beat(C[5] - six), six, 0.06); put(murmur(C[5] - six), six, 0.03); put(whir(C[5] - six), six, 0.02)
for k in range(4): put(clank(), six + 0.4 + k * 0.5, 0.015, pan=0.5 - 0.3 * k)
put(thump(60, 0.4), wd(5, 4), 0.06)
# campus: whoosh, bell, a pop per room tag, the 40 count
put(whoosh(0.5), C[5] - 0.15, 0.03); put(schoolbell(), C[5] + 0.1, 0.012)
for i in range(10): put(blip(1200 + 50 * i, 0.06), wd(6, 1) + i * 0.08, 0.008)
put(thump(58, 0.35), wd(6, 4), 0.05)
# Mike skeptical: muffled gym
put(beat(C[7] - C[6]), C[6], 0.035); put(whoosh(0.25), C[6] - 0.1, 0.02)
# the hall: riser, SILENCE, then 147 slam (count ticks up)
put(whoosh(0.4), C[7] - 0.12, 0.025); put(murmur(1.2), C[7], 0.012)
hn, fs = wd(8, 3), wd(8, 4)
put(sweep(200, 1000, 1.0), hn - 1.45, 0.012)
for k in range(20): put(blip(1000 + 30 * k, 0.04), hn + (fs + 0.15 - hn) * k / 20, 0.005)
put(thump(55, 0.55), fs + 0.1, 0.16); put(boom(1.2), fs + 0.1, 0.04); put(bell(1760), fs + 0.15, 0.012)
# crash zoom
put(whoosh(0.35), C[8] - 0.05, 0.04); put(thump(70, 0.3), C[8] + 0.08, 0.06)
# X-ray migration: zap, a rain of ticks, the MOST sting
put(zap(0.55), C[9] - 0.2, 0.03)
for k in range(36): put(tick(k % 2 == 0), wd(10, 0) + 0.15 + k * 0.03, 0.004, pan=-0.5 + (k % 9) / 8)
put(bell(1318), wd(10, 3), 0.012)
# back in the gym: the crowd, Mike tagged
put(whoosh(0.5), C[10] - 0.12, 0.03); put(beat(C[11] - C[10]), C[10], 0.05); put(murmur(C[11] - C[10]), C[10], 0.02)
for k in range(12): put(blip(1500, 0.04), C[10] + 0.4 + k * 0.04, 0.004)
put(bell(880), wd(11, 1), 0.014)
# 2 PM: clock spin back, the room empties, warm sting
put(sweep(1200, 400, 0.6), C[11], 0.01); put(whir(TOT - C[11]), C[11], 0.012)
put(bell(1318), wd(12, 4), 0.012); put(bell(1760), wd(12, 4) + 0.18, 0.01)
