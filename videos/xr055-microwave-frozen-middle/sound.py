# xr055 (hyperframes, X-Ray Everyday): microwave lava edges, frozen middle (dielectric loss of ice vs liquid water + thermal runaway).
# Frame-0 hit inside a running microwave (magnetron hum + sizzle), the three "done" beeps before Jess yells, kitchen room tone,
# a fork that clinks on ice and ice chips skittering, the X-ray zap, wave hum as the microwaves come in, a hush for the whisper
# (ice: thin glassy ticks, nothing heats), sizzle and bubbling for liquid water, a riser into the 4,000x slam, true silence
# right before it, the thaw creak, bubbling edge, a climbing sweep for the runaway curve, the door-mesh hum,
# defrost button clicks + magnetron cycling on/off, and the echo with a warm resolve.
# Hit times measured on the voice track (the ElevenLabs word stamps run up to 0.2 s off inside some lines).
C = [0, 2.85, 4.55, 6.0, 7.6, 9.05, 11.2, 12.6, 14.45, 16.3, 18.0, 19.5, 20.45, 23.3, 24.95, 26.5, 28.2, TOT]
H = dict(lava=0.08, edges=0.8, ice=1.62, five=2.95, frozen=4.86, hit=4.74, micro=6.1, reach=7.2, half=8.05, inch=8.5,
         ice2=9.3, barely=9.9, water=11.32, soaks=11.68, four=12.66, thousand=13.0, FOUR=14.5, THOU=15.0, thaws=17.1,
         first=17.5, MORE=18.75, boils=19.72, hotter=20.6, faster=21.8, heats=22.42, microwave=23.85, fav=25.2,
         defrost=26.6, low=27.62, heat=28.5, up=29.33)
MUSIC.update(tension_start=C[3], tension_len=H["thousand"] - C[3], resolve=C[16] + 0.1, dip=H["thousand"] - 0.4, dip_w=0.45)
# S1: frame-0 hit, the microwave running (hum) + sizzling edges
put(thump(50, 0.6), 0, 0.16); put(boom(1.0), 0.02, 0.03); put(hum(C[1] + 0.1), 0, 0.02); put(hiss(C[1]), 0, 0.006)
for i in range(7): put(bubble(380 + 60 * (i % 4)), 0.15 + i * 0.36, 0.007, pan=(-0.4 if i % 2 else 0.4))
put(glass(), H["ice"], 0.014); put(thump(66, 0.3), H["ice"], 0.04)
# S2: three "done" beeps right before the cut, then kitchen tone; Jess points on FIVE
for i in range(3): put(beep(2050, 0.13), 2.25 + i * 0.2, 0.02)
put(under(C[2] - C[1]), C[1], 0.012); put(whoosh(0.22), H["five"] - 0.16, 0.025); put(thump(62, 0.3), H["five"], 0.05)
# S3: fork comes down, clinks on ice, chips skitter
put(whoosh(0.3), H["hit"] - 0.28, 0.03); put(glass(), H["hit"], 0.04); put(click(3200, 0.05), H["hit"], 0.03)
for i in range(8): put(click(2600 + 220 * (i % 4), 0.02), H["hit"] + 0.06 + i * 0.05, 0.012, pan=-0.5 + 0.14 * i)
put(thump(58, 0.4), H["frozen"], 0.06)
# S4-S5: X-ray zap, the waves come in (hum + sweep), half an inch
put(zap(0.5), C[3] - 0.15, 0.03); put(hum(C[5] - C[3]), C[3], 0.012)
put(sweep(300, 700, 1.2), H["micro"], 0.008); put(blip(1300, 0.07), H["reach"], 0.012)
put(thump(54, 0.45), H["half"], 0.07); put(bell(1046), H["half"], 0.011)
# S6: whisper: hush (no hum), thin glassy ticks of the ice lattice
for i in range(6): put(tick(i % 2 == 0), C[5] + 0.2 + i * 0.32, 0.005, pan=-0.3 + 0.12 * i)
put(glass(), H["barely"], 0.008)
# S7: water: sizzle + jittering molecules
put(hiss(C[7] - C[6]), C[6], 0.01)
for i in range(10): put(click(1500 + 90 * (i % 5), 0.02), C[6] + 0.08 + i * 0.13, 0.008, pan=(-0.5 if i % 2 else 0.5))
put(thump(60, 0.3), H["soaks"], 0.04)
# S8: riser into the slam, silence right before (music dip), 4,000x
put(sweep(220, 1200, H["thousand"] - C[7] - 0.12), C[7] + 0.02, 0.012); put(thump(46, 0.7), H["thousand"], 0.11); put(boom(1.2), H["thousand"], 0.035)
# S9: Jess: FOUR THOUSAND?!
put(whoosh(0.25), C[8] - 0.12, 0.03); put(thump(66, 0.3), H["THOU"], 0.04)
# S10-S11: zap back into the section, thaw creak, the band grabs more (rising hum)
put(zap(0.4), C[9] - 0.12, 0.022); put(paper(0.25), H["thaws"], 0.02); put(sweep(500, 380, 0.5), H["first"], 0.006)
put(sweep(260, 900, C[11] - C[10]), C[10], 0.012); put(thump(56, 0.4), H["MORE"], 0.07)
# S12: the edge boils
for i in range(12): put(bubble(320 + 70 * (i % 5)), C[11] + 0.05 + i * 0.08, 0.01, pan=-0.4 + 0.07 * i)
put(hiss(C[12] - C[11]), C[11], 0.012)
# S13: the runaway curve climbs (accelerating sweep), microwave hum behind the glass
put(hum(C[13] - C[12]), C[12], 0.014); put(sweep(200, 1500, C[13] - C[12] - 0.3), H["hotter"] - 0.1, 0.01); put(thump(60, 0.3), H["faster"], 0.05)
# S14-S15: kitchen tone, the point, the glare through the mesh
put(under(C[15] - C[13]), C[13], 0.012); put(whoosh(0.25), H["microwave"] - 0.15, 0.025); put(hum(C[15] - C[14]), C[14], 0.012); put(thump(52, 0.4), H["fav"], 0.06)
# S16: button press, beep, the magnetron cycling on/off
put(click(1900, 0.04), H["defrost"], 0.035); put(beep(1800, 0.1), H["defrost"] + 0.05, 0.016)
for i in range(4): put(click(900, 0.03), H["low"] - 0.15 + i * 0.07, 0.016)
put(hum(0.3), 27.85, 0.012); put(hum(0.3), 28.25, 0.008)
# S17: zap into the echo frame, gentle hum, warm resolve chord
put(zap(0.4), C[16] - 0.12, 0.022); put(hum(TOT - C[16]), C[16], 0.01)
put(bell(1046), H["up"] + 0.1, 0.012); put(bell(1318), H["up"] + 0.15, 0.01); put(bell(1568), H["up"] + 0.2, 0.009)
put(paper(0.2), 29.72, 0.012); put(bubble(420), 29.8, 0.01); put(bubble(520), 30.0, 0.008)
