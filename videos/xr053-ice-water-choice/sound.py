# xr053 (hyperframes, X-Ray Mind): the cold-water experiment (Kahneman et al. 1993) and the peak-end rule.
# Frame-0 hit with lab hum and a cold water bed, glass ring on the ticked 1:30, a crash-in on PURPOSE, fast timer clicks
# for the time-lapse minute, a splash + stop beep on OW, a riser while round two runs past 1:00, a warm swell on "warmer",
# card whooshes, a true silence before the number, blips for every volunteer that lights up, a glitch slam on 22/32,
# a red crash on WHY, the X-ray zap into memory, a pin drop on WORST, a lower chime on END, monitor beeps, and the echo.
# Hit times measured on the voice track (ElevenLabs timestamps run ~0.3 s early on this take).
C = [0, 2.42, 3.95, 6.7, 7.5, 9.9, 12.8, 14.6, 16.5, 18.45, 20.25, 22.1, 24.1, 26.4, 29.45, TOT]
H = dict(more=1.04, purpose=2.84, sixty=4.18, ow=6.8, then=7.64, plus=8.76, slightly=10.0, warmer=10.5, which=11.64, redo=11.94,
         short=12.92, one=13.54, tt=14.9, t32=15.84, chose=16.54, long=17.35, morep=18.52, why=19.54, memory=20.34, seconds=21.54,
         worst=23.02, andthe=24.56, end=25.44, colon=27.12, gentler=28.36, kinder=29.68)
MUSIC.update(tension_start=C[4], tension_len=H["one"] - C[4], resolve=H["end"] - 0.2, dip=H["one"] + 0.5, dip_w=0.55)
# S1: hit on frame 0, lab hum, cold water bed, glass ring on MORE
put(thump(48, 0.6), 0, 0.17); put(boom(1.0), 0.02, 0.03); put(hum(C[2]), 0, 0.006); put(under(C[4]), 0, 0.02)
put(trickle(C[2]), 0, 0.006); put(glass(), H["more"], 0.03, pan=0.3); put(thump(62, 0.3), H["more"], 0.05)
# S2: crash-in
put(whoosh(0.3), C[1] - 0.18, 0.035); put(thump(70, 0.3), H["purpose"], 0.06)
# S3: timer clicks racing (time-lapse), water slosh
for i in range(22): put(click(2400 if i % 2 else 2000, 0.025), C[2] + 0.12 + i * 0.12, 0.012, pan=0.4)
put(splash(0.6), C[2] + 0.1, 0.01)
# S4: yank, splash, stop beep
put(whoosh(0.25), H["ow"] - 0.12, 0.04); put(splash(0.9), H["ow"], 0.05); put(beep(880, 0.18), H["ow"] + 0.1, 0.02); put(thump(60, 0.35), H["ow"], 0.08)
# S5: round two: clicks, a riser past 1:00
for i in range(18): put(click(2400 if i % 2 else 2000, 0.025), C[4] + 0.1 + i * 0.07, 0.01, pan=0.4)
put(sweep(300, 900, C[5] - H["plus"]), H["plus"], 0.012); put(bell(1046), H["plus"], 0.01)
# S6: warm swell, card whooshes, the question
put(sweep(180, 360, 1.2), H["slightly"], 0.012); put(bubble(600), H["slightly"] + 0.2, 0.01); put(bubble(820), H["warmer"], 0.01)
put(whoosh(0.35), H["which"] - 0.3, 0.035, pan=-0.5); put(whoosh(0.35), H["which"] - 0.15, 0.035, pan=0.5); put(thump(66, 0.3), H["redo"], 0.05)
# S7: smug ding on SHORT, then silence before the number (music dips)
put(bell(1318), H["short"] + 0.05, 0.01)
# S8: a blip for every volunteer who picked the long trial
for j in range(22): put(blip(1300 + 60 * (j % 6), 0.06), (H["tt"] - 0.05) + (H["chose"] - 0.15 - H["tt"] + 0.05) * j / 21, 0.012, pan=-0.6 + 1.2 * ((j * 5) % 11) / 10)
put(thump(52, 0.5), H["tt"] - 0.05, 0.08)
# S9: glitch slam, bar fill riser
put(zap(0.35), C[8] - 0.05, 0.025); put(thump(50, 0.6), C[8], 0.1); put(boom(1.2), C[8], 0.04); put(sweep(500, 1200, 0.7), C[8] + 0.25, 0.01); put(bell(1568), H["long"], 0.012)
# S10: red crash on WHY
put(whoosh(0.3), H["why"] - 0.2, 0.04); put(thump(58, 0.45), H["why"], 0.1); put(boom(1.0), H["why"], 0.03)
# S11: X-ray zap into memory, the seconds dissolve (paper rustle), strike
put(zap(0.5), C[10] - 0.15, 0.03); put(hum(C[11] - C[10]), C[10], 0.008)
for i in range(10): put(paper(0.08), C[10] + 0.2 + i * 0.12, 0.008, pan=-0.5 + i * 0.1)
put(click(1500, 0.05), H["seconds"], 0.04)
# S12: curves draw (sweep), pin drop on WORST
put(sweep(200, 700, 0.9), C[11], 0.01); put(thump(64, 0.3), H["worst"] + 0.15, 0.07); put(bell(1046), H["worst"] + 0.17, 0.014)
# S13: END chime (lower), bars fill, resolve
put(bell(784), H["end"], 0.014); put(sweep(400, 800, 0.5), H["end"] + 0.2, 0.01); put(bell(1318), H["end"] + 0.75, 0.01)
# S14: monitor beeps along the trace
for i in range(5): put(beep(1050, 0.08), C[13] + 0.3 + i * 0.55, 0.008)
put(beep(880, 0.14), H["gentler"], 0.01)
# S15: echo: zap, the water again, a last chord on "kinder memory"
put(zap(0.4), C[14] - 0.15, 0.025); put(under(TOT - C[14]), C[14], 0.015)
put(bell(1046), H["kinder"] + 0.4, 0.012); put(bell(1318), H["kinder"] + 0.45, 0.01); put(bell(1568), H["kinder"] + 0.5, 0.009)
