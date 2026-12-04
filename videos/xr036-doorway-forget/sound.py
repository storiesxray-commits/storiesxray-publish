# xr036 (cartoon, X-Ray Everyday): the doorway effect. Quiet evening kitchen, a rewind sweep to "ten seconds earlier",
# footsteps, then time stops at the doorway (zap + low hum under the freeze), X-01 beeps, the clapperboard snaps,
# the plan whooshes back into the dark room, lab beeps (lost = falling blip, kept = rising blip), the phone buzzes,
# time restarts on "Your memory didn't fail" (warm resolve), a paper page turn and X-01's antenna chime. Soft ending.
MUSIC.update(tension_start=wd(4, 5), tension_len=16.0, resolve=wd(11, 0) - 0.3, dip=wd(11, 0) - 0.5, dip_w=0.45)
def step(): t = t_(0.09); return lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 45) * 1.5
def snap(): t = t_(0.18); return (hp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 60) * 2 + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40))
def buzz(d=0.35): t = t_(d); return np.sign(np.sin(2 * np.pi * 150 * t)) * 0.35 * env(d, 0.01, 0.05) * (np.sin(2 * np.pi * 12 * t) > -0.2)
def page(): t = t_(0.45); return bp(rng.standard_normal(len(t)), 1200, 7000) * np.sin(np.pi * t / 0.45) ** 2 * 0.9
for c in cuts:
    if 0.1 < c < TOT - 1: put(whoosh(0.22), c - 0.11, 0.025, pan=rng.uniform(-.4, .4))
put(tick(True), 0.35, 0.012); put(tick(False), 1.35, 0.012)
put(bubble(520), wd(2, 3) + 0.02, 0.03)                                  # the thought pops: "gone"
put(sweep(2400, 300, 0.45), wd(3, 0) - 0.4, 0.03)                        # rewind to ten seconds earlier
put(blip(1700), wd(3, 6) + 0.05, 0.02)                                   # "scissors" lights up
for k in range(4): put(step(), wd(4, 0) + 0.1 + k * 0.42, 0.05, pan=-0.2 + k * 0.1)
put(zap(0.55), wd(4, 5) + 0.12, 0.05); put(hum(26.0), wd(4, 5) + 0.2, 0.012)  # time stops
for k, f in enumerate([1500, 1900, 1700]): put(blip(f), wd(5, 0) + 0.2 + k * 0.11, 0.022)  # X-01 beeps
put(sweep(300, 900, 0.3), wd(5, 4) - 0.1, 0.015)
put(snap(), wd(6, 9) + 0.02, 0.09)                                       # clapperboard
put(whoosh(0.5), wd(7, 3) - 0.1, 0.035)                                  # the plan flies back
put(beep(880, 0.1), wd(8, 0), 0.012)
for k in range(5): put(step(), wd(8, 2) + k * 0.45, 0.03)
put(sweep(1200, 400, 0.4), wd(8, 9), 0.02)                               # memory lost after the doorway
put(sweep(600, 1500, 0.35), wd(9, 6), 0.02)                              # memory kept in one room
for k in range(3): put(buzz(0.3), wd(10, 0) + k * 0.5, 0.02)
put(bell(1318), wd(10, 4), 0.012); put(bell(1568), wd(10, 7), 0.012)
put(sweep(400, 1600, 0.5), wd(11, 0) - 0.45, 0.025)                      # time restarts
put(page(), wd(12, 2) - 0.2, 0.05)
put(bell(1760), wd(12, 3) + 0.05, 0.014); put(bell(2349), wd(12, 3) + 0.2, 0.01)   # X-01 antenna chime
put(tick(True), wd(13, 0), 0.01); put(tick(False), wd(13, 0) + 1.0, 0.01)
