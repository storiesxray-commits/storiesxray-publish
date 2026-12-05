# xr039 (cartoon, X-Ray Everyday): the frequency illusion. Bright Main Street: an orange hatchback rolls past (tyre swish),
# a friendly double horn on "EVERYONE", a little chime for Monday's new car, a horn down the block, then "Freeze":
# zap + low hum under the frozen X-ray street, mint glow sweeps up, the "background" drains down, the filter switch clicks,
# one rising blip per flagged orange car, a dull beep for the uncounted gray cars, the street restarts with a warm resolve,
# the X-ray signature chime on "frequency illusion", and the last orange car swishes in for the loop. Soft ending.
FRZ = wd(4, 0) + 0.08; RESTART = wd(9, 0) - 0.12
MUSIC.update(tension_start=FRZ, tension_len=14.0, resolve=RESTART, dip=wd(9, 6) - 0.25, dip_w=0.35)
def swish(d=0.9): t = t_(d); return bp(rng.standard_normal(len(t)), 300, 2400) * np.sin(np.pi * t / d) ** 2 * 0.9
def horn(f=392, d=0.16): t = t_(d); return (np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * 1.26 * t) * 0.5) * env(d, 0.01, 0.04)
for c in cuts:
    if 0.1 < c < TOT - 1: put(whoosh(0.22), c - 0.11, 0.022, pan=rng.uniform(-.4, .4))
put(swish(1.1), 0.0, 0.05, pan=0.3)                                   # orange hatchback rolling past (frame 0)
put(horn(392), wd(1, 2) + 0.05, 0.02, pan=-0.3); put(horn(392), wd(1, 2) + 0.27, 0.02, pan=-0.3)
put(bell(1318), wd(2, 6) + 0.05, 0.012); put(bell(1760), wd(2, 6) + 0.2, 0.01)   # Monday: new car
put(horn(330, 0.22), wd(3, 6) + 0.1, 0.015, pan=0.5)                  # down the block
put(zap(0.55), FRZ, 0.05); put(hum(15.5), FRZ + 0.1, 0.012)           # time stops
put(sweep(300, 1100, 0.45), wd(4, 1) - 0.1, 0.02)                     # the orange cars light up
put(sweep(1100, 250, 0.5), wd(5, 6) - 0.15, 0.018)                    # drained into background
put(click(1500, 0.04), wd(6, 2) + 0.05, 0.06); put(blip(1900), wd(6, 2) + 0.12, 0.018)   # the filter switch
for k in range(5): put(blip(1300 + k * 160), wd(7, 1) - 0.1 + k * 0.16, 0.02, pan=-0.4 + k * 0.2)   # flagged
put(beep(220, 0.25), wd(8, 5), 0.015)                                 # never counted
put(sweep(400, 1600, 0.5), RESTART - 0.2, 0.022)                      # time restarts
put(bell(1318), wd(9, 6) + 0.02, 0.016); put(bell(1760), wd(9, 6) + 0.16, 0.013); put(bell(2349), wd(9, 7) + 0.05, 0.009)   # X-ray signature
put(swish(1.3), TOT - 1.6, 0.04, pan=0.3)                             # the next orange hatchback (loop)
