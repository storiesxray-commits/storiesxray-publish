# xr054 (hyperframes, X-Ray Everyday): waking up right before the alarm (Born et al. 1999, Nature).
# Frame-0 hit + night room tone, an LED blip on 5:58, five card slams for the week of mornings, a crash-up when Dana bolts
# upright, a red sting on HOW, the X-ray zap + rewinding clock clicks back one hour, a heartbeat that starts at 4:58,
# soft snores under OUT COLD, film flicker + paper/pen scratching for the 1999 lab, blips for the fifteen sleepers,
# a pen squeak on WAKE-UP 6:00, a riser while ACTH climbs, a body-clock tick, a hush (music dip) for the whispered trick,
# the lab bell at 6:00, true silence before FLAT, a low drone on "Wait", ledger whooshes, phone tap, the inner clock
# winding, a stamp on BACKUP, and the echo with a last chord.
# Hit times measured on the voice track (the ElevenLabs word stamps run 0.1-0.3 s early inside some lines).
C = [0, 2.35, 4.0, 5.6, 7.7, 10.65, 12.4, 14.3, 15.7, 17.75, 19.75, 21.05, 22.5, 24.15, 26.7, 28.9, 30.6, 32.9, 35.6, 37.75, 39.6, 41.45, 44.75, TOT]
H = dict(six=0.62, f58=2.5, again=3.3, every=4.33, morning=4.78, two=5.7, how=7.25, body=8.5, hour=9.95, anhour=11.3, cold=13.4,
         y99=14.42, fifteen=15.78, german=17.0, told=17.87, wake6=19.41, before=20.5, stress=21.12, acth=22.15, climb=23.3,
         bodyclock=25.64, trick=27.09, told9=27.78, nine=28.2, at6=29.63, six2=30.15, noclimb=30.77, flat=31.78, wait=33.04,
         time=34.45, expected=36.6, alarm=39.04, quietly=39.74, own=40.9, backup=43.79, second=46.1)
MUSIC.update(tension_start=C[4], tension_len=H["flat"] - C[4], resolve=H["expected"] - 0.3, dip=H["flat"] - 0.35, dip_w=0.5)
# S1: frame-0 hit, night room tone, LED blip on the 5:58
put(thump(48, 0.6), 0, 0.17); put(boom(1.0), 0.02, 0.03); put(under(C[4]), 0, 0.016); put(hum(C[2]), 0, 0.004)
put(blip(1700, 0.06), H["six"], 0.012); put(beep(1200, 0.07), H["f58"], 0.012); put(thump(62, 0.3), H["f58"], 0.05)
# S2: a week of cards slamming in, AGAIN
for i in range(5): put(thump(70 - i * 3, 0.22), C[1] + 0.05 + i * 0.17, 0.05, pan=(-0.4 if i % 2 == 0 else 0.4)); put(paper(0.08), C[1] + 0.05 + i * 0.17, 0.01)
put(boom(1.0), H["again"], 0.035); put(thump(52, 0.5), H["again"], 0.08)
# S3: crash-up out of bed
put(whoosh(0.3), C[2] - 0.15, 0.04); put(thump(64, 0.35), H["every"], 0.07); put(paper(0.3), C[2] + 0.05, 0.012)
# S4: red sting on HOW
put(blip(1500, 0.07), H["two"], 0.012); put(whoosh(0.25), H["how"] - 0.15, 0.035); put(thump(58, 0.45), H["how"], 0.09); put(boom(0.9), H["how"], 0.025)
# S5: X-ray zap, the clock clicks back one hour, a heartbeat starts at 4:58
put(zap(0.5), C[4] - 0.15, 0.03)
for i in range(20): put(click(2400 if i % 2 else 1900, 0.025), H["body"] + i * 0.07, 0.012, pan=0.3)
put(bell(1046), H["hour"], 0.012); put(thump(54, 0.5), H["hour"], 0.07); put(heartbeat(), H["hour"] + 0.05, 0.05)
# S6: crash-in
put(whoosh(0.3), C[5] - 0.18, 0.035); put(thump(70, 0.3), H["anhour"], 0.06)
# S7: asleep: low snores, the heartbeat under the blanket
put(under(1.8), C[6], 0.02); put(heartbeat(), C[6] + 0.3, 0.04); put(heartbeat(), C[6] + 1.2, 0.04)
# S8: 1999: film flicker, EEG pens, year slam
put(zap(0.35), H["y99"] - 0.05, 0.022); put(thump(50, 0.6), H["y99"], 0.09); put(boom(1.1), H["y99"], 0.03)
for i in range(10): put(paper(0.06), C[7] + 0.05 + i * 0.13, 0.008, pan=-0.3 + 0.06 * i)
# S9: fifteen sleepers light up
for j in range(15): put(blip(1200 + 70 * (j % 5), 0.06), H["fifteen"] + j * 0.05, 0.011, pan=-0.6 + 1.2 * ((j * 7) % 15) / 14)
put(thump(60, 0.3), H["german"], 0.04)
# S10: clipboard + pen squeak around 6:00
put(paper(0.2), C[9], 0.02); put(sweep(1800, 2600, 0.5), H["wake6"] - 0.35, 0.006); put(thump(66, 0.3), H["wake6"], 0.05)
# S11: the marker slides back one hour
put(whoosh(0.45), C[10] + 0.1, 0.03, pan=-0.4); put(bell(1318), H["before"], 0.011)
# S12: the pituitary flares (zap), hormone pours (bubbles), ACTH slam
put(zap(0.4), C[11] - 0.12, 0.025); put(hum(C[12] - C[11]), C[11], 0.008)
for i in range(6): put(bubble(500 + 90 * i), H["stress"] + 0.08 * i, 0.008)
put(thump(52, 0.5), H["acth"], 0.08); put(bell(1568), H["acth"] + 0.02, 0.011)
# S13: the line climbs: riser
put(sweep(260, 1100, C[13] - C[12] - 0.1), C[12] + 0.05, 0.014); put(thump(62, 0.3), H["climb"], 0.05)
# S14: body-clock ticks + pop
for i in range(8): put(tick(i % 2 == 0), H["bodyclock"] - 0.1 + i * 0.12, 0.012)
put(blip(1100, 0.08), H["bodyclock"], 0.012)
# S15: the whisper (music dips via MUSIC), pen strike, NINE
put(hum(C[15] - C[14]), C[14], 0.006); put(paper(0.25), H["told9"], 0.02); put(thump(58, 0.35), H["nine"], 0.05)
# S16: the lab bell at 6:00, the jolt
put(alarm(0.9), H["at6"], 0.018); put(thump(56, 0.45), H["six2"], 0.08); put(whoosh(0.25), H["six2"] - 0.12, 0.03)
# S17: the flat line (music dip right before FLAT), stamp
put(sweep(600, 560, 0.8), C[16] + 0.05, 0.006); put(thump(48, 0.7), H["flat"], 0.1); put(boom(1.2), H["flat"], 0.03)
# S18: low drone under "Wait", strike on the clock
put(rumble(C[18] - C[17]), C[17], 0.02); put(click(1400, 0.05), H["time"], 0.03)
# S19: ledgers whoosh in, EXPECTED slam
put(whoosh(0.35), C[18] - 0.1, 0.035, pan=-0.5); put(whoosh(0.35), C[18] + 0.05, 0.035, pan=0.5); put(thump(52, 0.5), H["expected"], 0.09); put(bell(1046), H["expected"], 0.012)
# S20: phone tap + rings into the head
put(click(1800, 0.04), 38.3, 0.03)
for i in range(4): put(sweep(900, 1400, 0.3), H["alarm"] - 0.35 + i * 0.25, 0.006)
# S21: the inner clock winds and locks
put(zap(0.4), C[20] - 0.12, 0.022)
for i in range(12): put(tick(i % 2 == 0), C[20] + 0.05 + i * 0.03, 0.009)
for i in range(10): put(click(2000, 0.03), H["quietly"] + i * 0.11, 0.01)
put(bell(1318), H["own"], 0.013)
# S22: dawn, the BACKUP stamp
put(airin(1.6), C[21], 0.006); put(thump(60, 0.45), H["backup"], 0.1); put(paper(0.15), H["backup"], 0.02)
# S23: echo: zap, room tone, last chord on SECOND
put(zap(0.4), C[22] - 0.15, 0.025); put(under(TOT - C[22]), C[22], 0.014); put(heartbeat(), C[22] + 0.4, 0.035)
put(bell(1046), H["second"] + 0.1, 0.012); put(bell(1318), H["second"] + 0.15, 0.01); put(bell(1568), H["second"] + 0.2, 0.009)
