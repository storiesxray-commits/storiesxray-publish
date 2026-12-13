# xr050 (hyperframes, X-Ray Everyday): a coin toss lands on the side it started on 50.8% of the time (Bartos et al., JASA 2025).
# Frame-0 hit + a metallic coin ring, living-room night bed (soft TV hum), the freeze zap, a coin "ting" when Jake shows it,
# balance-beam creaks and a TIE stamp, a riser into the 48-people grid with a ticking counter and a flurry of coin flicks,
# Jake's crash zoom with popcorn, then REAL silence before the whisper "fifty point eight percent" and a heavy number slam,
# bar pops for the 48 flippers and an amber sting on 60%, a whooshing flip, the X-ray zap and a wobbling hum for precession,
# a measuring tick run, and the final flick, whoosh up, slap of the catch and a warm resolve on HEADS.
def st(i): return tm["sentences"][i - 1]["start"]
C = [0, 3.0, 4.97, 7.45, 9.8, 14.2, 15.65, 19.8, 21.0, 25.11, 26.7, 29.45, 32.3, 35.95, 36.83, 38.85, 40.28, TOT]
MUSIC.update(tension_start=st(7) - 1.0, tension_len=st(13) - st(7) + 1.0, resolve=wd(17, 2) + 1.5, dip=wd(9, 2) + 0.65, dip_w=0.75)
def ting(f=2637, d=1.2): t = t_(d); return (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 2.76 * t) + 0.35 * np.sin(2 * np.pi * f * 5.4 * t)) * np.exp(-t * 4.5)
def flick(): t = t_(0.08); return hp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 90) + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 70) * 0.5
def tvhum(d): t = t_(d); return (np.sin(2 * np.pi * 60 * t) * 0.3 + bp(rng.standard_normal(len(t)), 200, 900) * 0.4) * env(d, 0.3, 0.3)
def creak(): t = t_(0.5); return bp(rng.standard_normal(len(t)), 600, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)) * env(0.5, 0.05, 0.2)
def wobble(d): t = t_(d); return np.sin(2 * np.pi * (180 + 25 * np.sin(2 * np.pi * 0.55 * t)) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.55 * t)) * env(d, 0.15, 0.3)
def slap(): t = t_(0.2); return lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 35) + np.sin(2 * np.pi * 110 * t) * np.exp(-t * 25) * 0.7
# cold open: frame-0 hit, coin ring, quiet room bed
put(thump(50, 0.5), 0, 0.17); put(ting(2637, 1.4), 0.03, 0.02); put(tvhum(C[1]), 0, 0.02); put(bell(1318), 0.4, 0.008)
put(boom(0.9), wd(1, 4), 0.035)
# Jake shows the coin: ting + room
put(tvhum(C[2] - C[1]), C[1], 0.02); put(ting(3135, 0.8), wd(2, 2), 0.014)
# Reality Freeze: zap, hiss, the coin hangs (a high ring), the UP arrow pings
put(zap(0.5), C[2] - 0.2, 0.035); put(hiss(1.6), C[2], 0.006); put(flick(), C[2] + 0.02, 0.03); put(sweep(1200, 2400, 0.4), C[2] + 0.05, 0.006)
put(bell(1760), wd(3, 4), 0.012)
# Jake hopeful: sparkle chimes
put(tvhum(C[4] - C[3]), C[3], 0.018)
for k in range(5): put(bell(2093 + 180 * k), wd(4, 1) + k * 0.1, 0.006, pan=-0.5 + 0.25 * k)
# balance: whoosh in, creaks while it settles, TIE stamp, relabel flip, the tip and EDGE sting
put(whoosh(0.45), C[4] - 0.12, 0.028); put(creak(), C[4] + 0.15, 0.02); put(creak(), C[4] + 0.6, 0.012)
put(thump(64, 0.3), wd(5, 2), 0.07); put(paper(0.12), wd(5, 2), 0.02)
put(flick(), wd(5, 4) - 0.15, 0.03); put(flick(), wd(5, 4) - 0.1, 0.025, pan=0.4); put(creak(), wd(5, 5), 0.02)
put(thump(58, 0.35), wd(5, 8), 0.06); put(bell(1318), wd(5, 8) + 0.03, 0.012)
# skeptical snap zoom
put(whoosh(0.25), wd(6, 1) - 0.1, 0.025); put(tvhum(C[6] - C[5]), C[5], 0.015)
# 48 flippers: riser, coin flicks all over, the counter ticks, a thump at the total
put(sweep(250, 900, C[7] - C[6]), C[6], 0.006)
for k in range(48): put(flick(), C[6] + 0.3 + k * 0.08 + 0.03 * np.sin(k), 0.008, pan=-0.7 + 1.4 * ((k * 7) % 11) / 10)
for k in range(26): put(tick(k % 2 == 0), wd(7, 2) + k * (wd(7, 6) - wd(7, 2) + 0.15) / 26, 0.007)
put(thump(56, 0.45), wd(7, 6) + 0.12, 0.08); put(ting(2349, 0.9), wd(7, 6) + 0.15, 0.012)
# FOR SCIENCE: crash zoom, popcorn burst
put(whoosh(0.35), C[7] - 0.05, 0.04); put(thump(72, 0.3), C[7] + 0.06, 0.06)
for k in range(14): put(click(900 + 120 * (k % 5), 0.04), C[7] + 0.1 + k * 0.04, 0.012, pan=-0.6 + 1.2 * (k % 7) / 6)
# the table: a single flip arc, the land, then SILENCE, then the slam
put(flick(), C[8] + 0.05, 0.035); put(whoosh(0.6), C[8] + 0.1, 0.012)
put(ting(2637, 0.6), wd(9, 2) + 0.15, 0.02); put(slap(), wd(9, 2) + 0.15, 0.02); put(bell(1568), wd(9, 2) + 0.2, 0.01)
for k in range(8): put(tick(True), wd(9, 3) + k * 0.12, 0.006)
put(thump(52, 0.6), wd(9, 5), 0.16); put(boom(1.2), wd(9, 5), 0.04); put(bell(1760), wd(9, 5) + 0.05, 0.012)
# barely anything
put(tvhum(C[10] - C[9]), C[9], 0.015); put(click(2400, 0.03), wd(10, 1), 0.02)
# bars: a pop per bar, amber sting on 60
put(whoosh(0.4), C[10] - 0.12, 0.025)
for i in range(47): put(blip(500 + 18 * i, 0.05), C[10] + 0.1 + i * 0.02, 0.005)
put(sweep(400, 1600, 0.35), wd(11, 3) - 0.15, 0.012); put(thump(60, 0.4), wd(11, 3) + 0.2, 0.07); put(bell(1046), wd(11, 3) + 0.22, 0.014); put(bell(1318), wd(11, 3) + 0.3, 0.01)
# the flip: flick + whoosh up, metallic shimmer
L0 = wd(12, 0) + 0.1
put(flick(), L0, 0.05); put(whoosh(1.0), L0, 0.03)
for k in range(10): put(tick(k % 2 == 0), L0 + 0.1 + k * 0.11, 0.004)
# X-ray: zap, axis hum, wobble hum from WOBBLES
put(zap(0.55), C[12] - 0.2, 0.035); put(hum(wd(13, 4) - C[12]), C[12], 0.012)
put(thump(58, 0.4), wd(13, 5), 0.07); put(wobble(C[13] - wd(13, 5) + 0.1), wd(13, 5), 0.02)
# Wobbles?! a cartoon boing
put(sweep(220, 520, 0.26), C[13] + 0.03, 0.02); put(sweep(520, 260, 0.28), C[13] + 0.27, 0.016)
# measure: a tick per coin on the arc, a ping on "longer"
for i in range(9): put(tick(i % 2 == 0), C[14] + 0.05 + i * 0.09, 0.008)
put(bell(1568), wd(15, 6), 0.012)
# so I just...: room tone, a sly bass note
put(tvhum(C[16] - C[15]), C[15], 0.015); put(thump(48, 0.6), wd(16, 2), 0.04)
# payoff: peek ping, call, flick, whoosh up and down, the slap of the catch, warm resolve
put(bell(1760), wd(17, 0) + 0.05, 0.01); put(thump(64, 0.25), wd(17, 2), 0.04)
F = wd(17, 2) + 0.3
put(flick(), F, 0.05); put(whoosh(1.0), F, 0.03)
put(slap(), F + 0.95, 0.06); put(ting(2637, 1.0), F + 0.96, 0.022); put(bell(1046), F + 1.0, 0.014); put(bell(1318), F + 1.1, 0.012)
