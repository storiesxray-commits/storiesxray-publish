# xr056 (hyperframes, X-Ray Everyday): why you hate photos everyone loves (Mita, Dermer & Knight 1977: mirror image vs true image).
# Frame-0 hit + party room tone, like blips counting up, a sour sting on "hate", the delete dialog pop and thumb tap, friends laughing
# (room murmur), the X-ray zap into the photo, a mirror "ting", the flip whoosh, toothbrush scrub for the mornings, day ticks,
# the 1977 film flicker + paper slides for the prints, a pen tap on each pick, the party back, a soft resolve and the heart tap.
# Hit times measured on the voice track. The brand sting adds its own sounds (mix.py).
C = [0, 2.05, 4.05, 5.6, 7.0, 8.9, 10.6, 13.3, 15.7, 17.8, 20.1, 22.4, 24.4, 26.2, 28.4, 30.4, 32.4, 33.55, TOT]
H = dict(hate=2.72, dele=4.12, weird=6.14, thats=8.22, real=9.16, mirror=12.48, flipped=14.54, every=15.83, y1977=23.37,
         mirrorface=25.19, realone=27.59, hate2=31.44, seen=32.59, tap=35.25)
MUSIC.update(tension_start=C[4], tension_len=H["realone"] - C[4], resolve=C[16], dip=H["y1977"] - 0.35, dip_w=0.4)
# S1-S2: frame-0 hit, party murmur, like blips, sour sting on "hate"
put(thump(50, 0.6), 0, 0.16); put(boom(1.0), 0.02, 0.03); put(under(C[4]), 0, 0.014)
for i in range(8): put(blip(1500 + 60 * i, 0.05), 0.1 + i * 0.22, 0.008, pan=0.2)
put(sweep(700, 420, 0.4), H["hate"] - 0.05, 0.012); put(thump(56, 0.4), H["hate"], 0.06)
# S3: dialog pop + thumb tap on DELETE
put(blip(900, 0.06), H["dele"] - 0.12, 0.014); put(click(1800, 0.04), 5.15, 0.03); put(thump(62, 0.3), 5.15, 0.04)
# S4: friends laughing (murmur up), "WEIRD"
put(rumble(1.2), C[3], 0.008); put(whoosh(0.25), H["weird"] - 0.15, 0.025); put(thump(58, 0.35), H["weird"], 0.05)
# S5-S6: zap into the photo, axis draw, REAL YOU
put(zap(0.5), C[4] - 0.15, 0.028); put(sweep(400, 900, 0.5), H["thats"] - 0.2, 0.008); put(bell(1046), H["real"], 0.012)
# S7: bathroom: drip + mirror ting
put(glass(), C[6] + 0.1, 0.012); put(thump(60, 0.3), H["mirror"], 0.05)
# S8: zap + the flip whoosh
put(zap(0.4), C[7] - 0.12, 0.022); put(whoosh(0.45), H["flipped"] - 0.15, 0.035); put(bell(1318), H["flipped"] + 0.35, 0.011)
# S9: toothbrush scrub + day ticks
put(paper(1.6), C[8] + 0.1, 0.006)
for i in range(5): put(tick(i % 2 == 0), H["every"] + i * 0.22, 0.012)
# S12-S14: 1977: zap, film flicker, prints sliding, pen taps on the picks
put(zap(0.4), C[11] - 0.12, 0.022); put(thump(50, 0.6), H["y1977"], 0.08)
for i in range(6): put(paper(0.06), C[11] + 0.05 + i * 0.15, 0.008)
put(click(1400, 0.05), H["mirrorface"], 0.03); put(click(1600, 0.05), H["realone"], 0.03); put(thump(56, 0.35), H["realone"], 0.05)
# S15-S17: party back, realisation, sightlines
put(under(C[17] - C[14]), C[14], 0.012); put(sweep(300, 700, 0.6), H["seen"] - 0.1, 0.008)
# S18: heart tap + warm chord
put(click(2000, 0.04), H["tap"], 0.03); put(blip(1700, 0.08), H["tap"] + 0.02, 0.014)
put(bell(1046), H["tap"] + 0.15, 0.012); put(bell(1318), H["tap"] + 0.2, 0.01); put(bell(1568), H["tap"] + 0.25, 0.009)
