# xr052 (hyperframes, X-Ray Mind): the second hand that "freezes" when you look at a clock (chronostasis, Yarrow et al., Nature 2001).
# Frame-0 hit in a quiet living room with a ticking wall clock, a held tick that finally lands, an X-ray zap and a riser while the
# first second stretches, a crash on WHY, a hush for the whisper and a muffled drop into darkness on the jump, blips for every eye jump
# (three a second), snips when the blur frames are cut, two whip-pans and an eerie no-tick hold, a rewind warble, a true silence before
# +120 ms, a shimmer of jumps across the room and a chord on the seam.
C = [0, 2.8, 6.42, 9.3, 12.74, 13.8, 18.62, 20.95, 24.15, 25.45, 29.5, 31.95, 38.58, 40.5, TOT]
N120 = wd(12, 10)
MUSIC.update(tension_start=C[5] - 1.0, tension_len=N120 - C[5], resolve=wd(14, 9) - 0.2, dip=N120 - 0.32, dip_w=0.5)
def ticks(t0, t1, s0, g=0.012, skip=()):
    k = 0
    while True:
        tt = t0 + k
        if tt >= t1: break
        if not any(a <= tt < b for a, b in skip): put(tick(k % 2 == 0), tt, g, pan=0.2)
        k += 1
def warble(d=0.6): t = t_(d); f = 900 - 600 * t / d + 80 * np.sin(2 * np.pi * 14 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.02, 0.15)
# S1: hit on frame 0, room tone, the hand is stuck (no ticks) until 2.05, a dull thump on FROZE
put(thump(48, 0.6), 0, 0.17); put(boom(1.0), 0.02, 0.03); put(hum(C[2]), 0, 0.006)
put(thump(60, 0.35), wd(1, 4), 0.07); put(tick(True), 2.05, 0.03, pan=0.1)
# S2: freeze zap, ticks resume, riser on "stretched"
put(zap(0.55), C[1] - 0.15, 0.03); ticks(C[1] + 0.15, C[2], 1, 0.016)
put(sweep(240, 820, 0.8), wd(2, 4) - 0.2, 0.014); put(bell(1318), wd(2, 4) + 0.35, 0.01)
# S3: room, a tick, whoosh crash on WHY
ticks(C[2] + 0.4, C[3], 4, 0.01); put(whoosh(0.3), wd(3, 2) - 0.2, 0.03); put(thump(72, 0.3), wd(3, 2) - 0.02, 0.05)
# S4: hush; the eye jumps (smear swoosh), muffled drop into the dark
put(rumble(C[4] - C[3]), C[3], 0.008); put(whoosh(0.5), wd(4, 3) - 0.15, 0.02); put(thump(40, 0.8), wd(4, 3) + 0.2, 0.06)
put(sweep(320, 120, 1.2), wd(4, 3) + 0.25, 0.006)
# S5: BLIND hit
put(whoosh(0.25), C[4] - 0.1, 0.03); put(thump(64, 0.4), C[4] + 0.02, 0.1); put(boom(1.0), C[4] + 0.02, 0.03)
# S6: one blip per eye jump, 3 a second; glitch on "three"; snips when the blur frames are cut
for i in range(15): put(blip(1300 + 90 * (i % 5), 0.06), C[5] + i * 0.333, 0.012, pan=-0.6 + 0.3 * (i % 5))
put(zap(0.35), wd(6, 4) - 0.05, 0.02); put(thump(70, 0.25), wd(6, 4), 0.04)
put(whoosh(0.35), wd(6, 8) - 0.35, 0.02)
for k in range(2): put(click(2600, 0.03), wd(6, 12) - 0.05 + 0.06 * k, 0.03); put(click(2200, 0.03), wd(6, 12) - 0.02 + 0.06 * k, 0.025)
put(paper(0.2), wd(6, 12) + 0.2, 0.02); put(thud(), wd(6, 12) + 0.55, 0.03)
# S7: an unresolved bell for the gap
put(bell(740), C[6] + 0.1, 0.012); put(bell(698), C[6] + 0.9, 0.008)
# S8: two whip-pans, then an eerie hold with no ticks
A0 = wd(8, 2) - 0.05; B0 = wd(8, 5) - 0.05
ticks(C[7] + 0.3, B0, 20, 0.012)
put(whoosh(0.4), A0 - 0.05, 0.04, pan=-0.5); put(whoosh(0.35), B0 - 0.05, 0.04, pan=0.5); put(thump(80, 0.2), B0 + 0.3, 0.04)
put(sweep(900, 940, 1.6), B0 + 0.3, 0.004)
# S9: the held tick finally lands on AGAIN
put(tick(True), wd(9, 2) + 0.08, 0.05); put(thump(66, 0.3), wd(9, 2) + 0.08, 0.04); put(bell(1046), wd(9, 2) + 0.1, 0.01)
# S10: X-ray zap; lift, slide backward, clunk when pasted
put(zap(0.5), C[9] - 0.15, 0.03); put(hum(C[10] - C[9]), C[9], 0.008)
put(sweep(400, 900, 0.35), wd(10, 2) - 0.1, 0.012); put(whoosh(0.45), wd(10, 7) - 0.25, 0.025, pan=-0.4)
put(click(1400, 0.05), wd(10, 8) + 0.05, 0.05); put(thump(70, 0.3), wd(10, 8) + 0.05, 0.05); put(bell(1568), wd(10, 8) + 0.1, 0.012)
# S11: tape rewind warble, then a tape stop before the silence
put(warble(1.2), C[10] + 0.05, 0.012); put(sweep(500, 60, 0.35), wd(11, 3) + 0.4, 0.012)
# S12: lab hum, beep when the number appears, silence, +120 ms hit
put(hum(N120 - C[11] - 0.6), C[11], 0.008); put(whoosh(0.3), wd(12, 3) - 0.1, 0.02); put(beep(1000, 0.1), wd(12, 3) + 0.12, 0.014)
put(thump(52, 0.6), N120, 0.12); put(boom(1.2), N120, 0.04); put(bell(1318), N120 + 0.02, 0.014); put(bell(1760), N120 + 0.08, 0.01)
put(sweep(300, 700, 0.6), wd(12, 12) - 0.1, 0.01)
# S13: a blip for every +1
for i in range(6): put(blip(1500 + 120 * (i % 2), 0.05), C[12] + i * 0.333, 0.012, pan=-0.4 if i % 2 == 0 else 0.4)
# S14: shimmer of jumps across the room, whoosh into the clock, the seam chord, last tick
for i in range(44):
    if i % 2 == 0: put(blip(1700 + 60 * (i % 7), 0.04), C[13] + 0.04 + i * 0.05, 0.006, pan=-0.7 + 1.4 * ((i * 3) % 11) / 10)
put(whoosh(0.6), wd(14, 5) - 0.6, 0.03)
put(zap(0.4), wd(14, 9) - 0.4, 0.02); put(bell(1046), wd(14, 9), 0.014); put(bell(1318), wd(14, 9) + 0.05, 0.012); put(bell(1568), wd(14, 9) + 0.1, 0.01)
ticks(C[13] + 0.35, C[13] + 0.35 + 3.5, 56, 0.012)  # the last tick lands on 12, then the hand holds in silence (echo of frame 0)
