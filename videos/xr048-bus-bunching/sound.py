# xr048 (hyperframes, X-Ray Everyday): bus bunching. A diesel idle + air-brake hiss and three horn blasts under the cold open,
# city traffic bed at street level, the X-ray zap on the bird's-eye pull, split-flap clatter on the departure board,
# a red-light tick, crowd murmur growing at the stops, door chimes and a dwell-timer tick while people board,
# near silence + a slow heartbeat under the whispered loop, an engine rev for the bus behind, a metallic CLUNK when they bunch,
# a riser and a real silence before "twenty", a door hiss for bus #2, gym music thump through the glass, a soft tag sting.
def st(i): return tm["sentences"][i - 1]["start"]
C = [0, 2.95, 7.26, 10.3, 12.8, 14.8, 16.5, 18.9, 22.45, 24.98, 26.9, 29.8, 34.35, 38.95, 43.45, TOT]
MUSIC.update(tension_start=st(6), tension_len=st(12) - st(6), resolve=st(13) - 0.2, dip=wd(12, 7) - 0.3, dip_w=0.45)
def diesel(d): t = t_(d); return (lp(rng.standard_normal(len(t)), 180, 3) * 3 + 0.5 * np.sin(2 * np.pi * 38 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))) * env(d, 0.05, 0.3)
def traffic(d): t = t_(d); return lp(rng.standard_normal(len(t)), 600, 2) * 1.6 * env(d, 0.2, 0.3) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t))
def horn(d=0.35): t = t_(d); return (np.sign(np.sin(2 * np.pi * 330 * t)) * 0.4 + np.sign(np.sin(2 * np.pi * 415 * t)) * 0.4) * env(d, 0.01, 0.06) * 0.6
def airbrake(d=0.5): t = t_(d); return hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 6) * env(d, 0.005, 0.2)
def flap(): t = t_(0.03); return hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 180)
def murmur(d): t = t_(d); return bp(rng.standard_normal(len(t)), 250, 1400) * 1.4 * env(d, 0.3, 0.3) * (0.7 + 0.3 * np.sin(2 * np.pi * 2.3 * t))
def chime(): return bell(988) * 0.6 + np.concatenate([np.zeros(int(0.18 * SR)), bell(784)])[:len(bell(988))] * 0.6
def rev(d=1.4): t = t_(d); f = 40 + 70 * (t / d) ** 1.5; return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * lp(rng.standard_normal(len(t)), 300)) * env(d, 0.1, 0.25)
def clunk(): t = t_(0.5); return lp(rng.standard_normal(len(t)), 700) * np.exp(-t * 12) * 1.4 + np.sin(2 * np.pi * (110 - 60 * t) * t) * np.exp(-t * 7) + (np.sin(2 * np.pi * 1700 * t) + np.sin(2 * np.pi * 2650 * t)) * np.exp(-t * 18) * 0.4
def gymthump(d): t = t_(d); y = np.zeros(len(t))
for _ in range(0): pass
def beat(d):
    t = t_(d); y = np.zeros(len(t))
    for k in range(int(d / 0.48)):
        a = int(k * 0.48 * SR); n = min(len(t) - a, int(0.25 * SR)); tt = np.arange(n) / SR
        y[a:a + n] += np.sin(2 * np.pi * (60 - 30 * tt) * tt) * np.exp(-tt * 14)
    return lp(y, 300)
# cold open: diesel idle, air brakes, three horn blasts on "THREE"
put(diesel(C[1] + 0.2), 0, 0.03); put(traffic(C[1]), 0, 0.02); put(thump(50, 0.4), 0, 0.12)
put(airbrake(0.6), 0.35, 0.03); put(airbrake(0.5), 0.9, 0.022, pan=0.3)
for k in range(3): put(horn(0.26), wd(1, 3) + k * 0.2, 0.03, pan=-0.2 + 0.2 * k)
# bird's-eye pull
put(zap(0.5), C[1] - 0.22, 0.035); put(whoosh(0.6), C[1] - 0.1, 0.03); put(sweep(300, 1400, 1.8), C[1] + 0.2, 0.008); put(bell(1318), C[1] + 0.35, 0.01)
put(traffic(C[2] - C[1]), C[1], 0.008)
# Rosa under the el: train rumble + traffic
put(rumble(C[3] - C[2]), C[2], 0.02); put(traffic(C[3] - C[2]), C[2], 0.015); put(whoosh(0.25), C[2] - 0.12, 0.02)
# map: blips, number count, bunch pulses
for k in range(13): put(blip(900 + 60 * k), wd(4, 1) - 0.12 + k * 0.035, 0.006)
put(zap(0.4), C[3] - 0.15, 0.02); put(bell(1568), wd(4, 1) + 0.4, 0.009)
# departure board flaps
for r in range(3):
    for k in range(9): put(flap(), C[4] + 0.05 + r * 0.32 + k * 0.025, 0.03)
put(diesel(C[5] - C[4]), C[4] + 0.5, 0.012); put(whoosh(0.25), C[4] - 0.12, 0.02)
# red light tick + brake
put(whoosh(0.25), C[5] - 0.12, 0.02); put(airbrake(0.4), C[5] + 0.55, 0.025)
for k in range(4): put(tick(k % 2 == 0), C[5] + 0.3 + k * 0.32, 0.015)
put(beep(880, 0.1), wd(6, 5), 0.015)
# crowds piling up
put(murmur(C[7] - C[6]), C[6], 0.03); put(whoosh(0.25), C[6] - 0.12, 0.02)
for k in range(3): put(blip(1300 + 200 * k), C[6] + 0.7 + k * 0.45, 0.012)
# boarding: chime, steps, dwell timer ticks
put(whoosh(0.25), C[7] - 0.12, 0.02); put(chime(), C[7] + 0.05, 0.02); put(traffic(C[8] - C[7]), C[7], 0.012)
for k in range(int((C[8] - C[7]) / 0.25)): put(tick(k % 2 == 0), C[7] + 0.1 + k * 0.25, 0.01)
for k in range(7): put(thud(), C[7] + 0.3 + k * 0.36, 0.012)
put(airbrake(0.5), wd(8, 6), 0.025); put(diesel(0.9), wd(8, 7), 0.02)
# freeze: near silence, slow heartbeat under the whisper
put(zap(0.6), C[8] - 0.2, 0.025)
for k in range(3): put(heartbeat(), C[8] + 0.35 + k * 0.75, 0.04)
# Rosa looks back; distant horn
put(traffic(C[10] - C[9]), C[9], 0.015); put(horn(0.3), C[9] + 0.9, 0.008, pan=0.5)
# the bus behind catches up and CLUNK
put(rev(1.6), C[10] + 0.1, 0.03); put(whoosh(0.5), wd(11, 2), 0.025)
put(clunk(), wd(11, 6), 0.09); put(boom(1.0), wd(11, 6), 0.03)
# X-ray measure: zap, rising riser, SILENCE, then the number hit
put(zap(0.5), C[11] - 0.2, 0.03)
for k in range(30): put(blip(1100 + 15 * k), C[11] + 0.3 + k * 0.045, 0.003)
put(sweep(200, 900, 1.2), wd(12, 7) - 1.6, 0.012)
put(thump(60, 0.5), wd(12, 7), 0.14); put(bell(1760), wd(12, 7) + 0.05, 0.012)
# bus #2: packed bus pulls away, door hiss + chime
put(diesel(2.4), C[12] + 0.3, 0.025); put(airbrake(0.6), C[12] + 0.6, 0.03); put(chime(), C[12] + 0.75, 0.015)
put(traffic(C[13] - C[12]), C[12], 0.012); put(sweep(500, 1500, 0.3), wd(14, 2), 0.01)
# gym: glass door slide, muffled beat
put(whoosh(0.5), C[13] - 0.15, 0.03); put(airbrake(0.5), C[13], 0.02); put(beat(C[14] - C[13]), C[13], 0.05)
put(thump(55, 0.35), wd(15, 5), 0.08)
# tag: bird's-eye pull + sting
put(whoosh(0.6), C[14] - 0.15, 0.03); put(sweep(400, 1600, 1.2), C[14] + 0.1, 0.008)
put(bell(1318), wd(16, 2), 0.012); put(bell(1760), wd(16, 2) + 0.18, 0.01)
