# xr051 (hyperframes, X-Ray Everyday): dry spaghetti almost never snaps in two (Audoly & Neukirch 2005); twist it almost a full turn first and it does (Heisser et al., PNAS 2018).
# Frame-0 hit over a boiling pot, the creak of a bending stick, a real CRACK and a freeze zap, a second louder snap, a sepia clock
# that races through hours with little snaps under it and a low FAILED hit, X-ray zaps, a springy snap-back, a riser that rides the
# bending wave into a second crack, a ratchet for the twist after a true silence, the clean snap, a chord on TWO and a splash into the pot.
C = [0, 2.5, 4.55, 6.05, 7.05, 11.18, 14.33, 15.22, 19.48, 20.45, 25.2, 26.2, 29.4, TOT]
TW0 = wd(10, 2) - 0.05
MUSIC.update(tension_start=C[5] - 0.5, tension_len=C[10] - C[5], resolve=C[11] + 0.1, dip=TW0 - 0.35, dip_w=0.55)
def crack(d=0.16): t = t_(d); return hp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 60) + np.sin(2 * np.pi * 3400 * t) * np.exp(-t * 90) * 0.5 + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 50) * 0.4
def creak(d=0.8): t = t_(d); return bp(rng.standard_normal(len(t)), 500, 1600) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * t)) * env(d, 0.1, 0.1)
def boilbed(t0, t1, g=0.006):
    n = int((t1 - t0) * 9)
    for k in range(n): put(bubble(180 + (k * 53) % 260), t0 + k / 9 + 0.04 * np.sin(k * 1.7), g, pan=-0.6 + 1.2 * ((k * 5) % 7) / 6)
def ratchet(t0, t1, n):
    for k in range(n): put(click(2600 if k % 2 else 2000, 0.025), t0 + (t1 - t0) * k / n, 0.018, pan=0.4)
# S1 cold open: hit, boiling pot, the stick creaks as it bows
put(thump(50, 0.5), 0, 0.17); put(boom(0.9), 0.02, 0.03); boilbed(0, C[2] - 0.1)
put(creak(2.0), 0.4, 0.012)
# S2 Mike: room, creak as he bends, then the SNAP on the cut
put(creak(1.0), wd(2, 2), 0.016)
put(crack(), C[2] - 0.02, 0.09); put(crack(0.1), C[2] + 0.05, 0.05, pan=-0.4); put(crack(0.1), C[2] + 0.09, 0.04, pan=0.4)
# S3 Reality Freeze: zap, hiss, pings for 1-2-3
put(zap(0.5), C[2] + 0.02, 0.03); put(hiss(1.4), C[2] + 0.05, 0.006)
for k in range(3): put(bell(1320 + 220 * k), wd(3, 0) + 0.15 * k, 0.012, pan=-0.5 + 0.5 * k)
put(thump(62, 0.3), wd(3, 1), 0.05)
# S4 AGAIN: whoosh in, bigger snap, pieces fly
put(whoosh(0.3), C[3] - 0.08, 0.03); put(creak(0.3), C[3] + 0.02, 0.016)
S4 = C[3] + 0.34
put(crack(0.2), S4, 0.1); put(crack(0.12), S4 + 0.04, 0.06, pan=-0.6); put(crack(0.12), S4 + 0.08, 0.06, pan=0.6); put(thump(70, 0.3), S4, 0.05)
put(bell(1046), S4 + 0.1, 0.01); put(bell(1568), S4 + 0.14, 0.008)
# S5 sepia hours: clock ticks accelerate, little snaps, FAILED
tt = C[4] + 0.05; k = 0
while tt < wd(5, 5) - 0.05:
    put(tick(k % 2 == 0), tt, 0.012); k += 1; tt += max(0.07, 0.5 - 0.035 * k)
for j in range(7): put(crack(0.08), C[4] + 0.3 + j * 0.55, 0.025, pan=-0.5 + (j % 3) * 0.5)
put(thump(44, 0.7), wd(5, 5), 0.13); put(boom(1.2), wd(5, 5), 0.035); put(paper(0.15), wd(5, 5), 0.02)
# S6 X-ray: zap, crack #1, springy snap-back
put(zap(0.55), C[5] - 0.2, 0.035); put(hum(C[6] - C[5]), C[5], 0.01)
put(crack(0.12), wd(6, 4) - 0.02, 0.05); put(bell(880), wd(6, 4), 0.008)
put(whoosh(0.35), wd(6, 5) - 0.1, 0.03); put(sweep(260, 640, 0.22), wd(6, 7), 0.02); put(sweep(640, 300, 0.25), wd(6, 7) + 0.22, 0.015)
# S7 crash zoom
put(whoosh(0.25), C[6] - 0.08, 0.035); put(thump(76, 0.25), C[6] + 0.03, 0.05)
# S8 slow motion: zap, low rumble, riser riding the wave, crack #2
B2 = wd(8, 7) - 0.02
put(zap(0.55), C[7] - 0.2, 0.03); put(rumble(B2 - C[7]), C[7], 0.012)
put(sweep(180, 900, B2 - wd(8, 0)), wd(8, 0), 0.01)
put(crack(0.22), B2, 0.1); put(thump(52, 0.5), B2, 0.11); put(boom(1.0), B2, 0.03)
# S9 bits fall
for j in range(7): put(click(1500 + 160 * j, 0.03), C[8] + 0.35 + j * 0.06, 0.02, pan=0.4)
# S10 MIT rig: lab hum, the silence, a ratchet while it twists, creak while it bends, clean snap
put(hum(TW0 - C[9] - 0.5), C[9], 0.012); put(click(1200, 0.05), wd(10, 0), 0.03)
ratchet(TW0, wd(10, 6) + 0.2, 26); put(thump(58, 0.4), wd(10, 6) + 0.2, 0.08); put(bell(1760), wd(10, 6) + 0.22, 0.012)
put(creak(0.7), wd(10, 7) - 0.1, 0.016)
put(crack(0.14), C[10] - 0.12, 0.09)
# S11 TWO
put(thump(64, 0.4), wd(11, 0), 0.09); put(bell(1046), wd(11, 0) + 0.02, 0.016); put(bell(1318), wd(11, 0) + 0.06, 0.014); put(bell(1568), wd(11, 0) + 0.1, 0.012)
# S12 X-ray: zap, fast twist whoosh, the bend hum drains away
put(zap(0.5), C[11] - 0.2, 0.03); put(whoosh(0.6), C[11] + 0.1, 0.025); put(sweep(300, 1400, 0.9), C[11] + 0.1, 0.008)
put(sweep(220, 90, 2.0), wd(12, 3) - 0.4, 0.012)
put(bell(1318), wd(12, 5), 0.012)
# S13 try it: boiling, creak, clean snap, splash
boilbed(C[12], TOT)
put(creak(0.6), C[12] + 0.6, 0.016)
put(crack(0.14), C[12] + 1.18, 0.09); put(splash(0.8), C[12] + 1.62, 0.02)
