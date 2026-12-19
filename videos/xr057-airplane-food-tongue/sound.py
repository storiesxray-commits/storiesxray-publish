# xr057 (hyperframes, X-Ray Everyday): why airplane food tastes bad (Fraunhofer for Lufthansa; Yan & Dando, Cornell 2015).
# Frame-0 hit + the cabin's engine bed (the roar is part of the story, kept low under the voice), a sour sting on "tongue",
# the X-ray zap into the mouth, a salt-packet rustle and crystals ticking down, a quiet before "thirty", a window whoosh,
# wind for the cutaway, the air nozzle hiss, the engine swelling with the sound rings on "roar", a hush before the sting,
# the noise zap into her head, a sweet bell that sours and a savory thump, the cart, the pour, cans clinking, a warm resolve.
# Hit times measured on the voice track. The brand sting adds its own sounds (mix.py).
C = [0, 1.45, 3.15, 4.34, 5.82, 7.38, 8.35, 9.45, 10.62, 11.95, 14.22, 16.04, 18.47, 20.02, 22.39, 24.05, 25.26, 27.92, TOT]
H = dict(food=0.41, bad=1.07, tongue=1.67, my=3.25, tongue2=3.58, up=4.47, salt=5.04, thirty=5.92, weaker=6.7, because=7.49, high=8.48, partly=9.46, thin=10.2, dry=10.74, air=11.41, roar=12.28, e85=12.68, db=13.41, wait=14.24, engine=15.35, welcome=16.12, noise=18.69, mutes=19.0, sweet=19.43, turns=20.19, savory=20.63, upw=21.17, thats=22.64, tomato=23.65, juice=24.12, here=24.62, airline=25.45, served=25.83, tomato2=26.48, beer=27.3, cheers=28.0, tongue3=28.9)
MUSIC.update(tension_start=C[3], tension_len=H["savory"] - C[3], resolve=C[17], dip=H["thirty"] - 0.35, dip_w=0.35)
# cabin bed: low engine rumble across the cabin shots (quieter in the X-ray shots)
put(rumble(C[11]), 0, 0.006); put(rumble(C[17] - C[14]), C[14], 0.005)
# S1-S2: frame-0 hit, fork clink, sour sting on "tongue", zap into the mouth
put(thump(50, 0.6), 0, 0.16); put(boom(1.0), 0.02, 0.03); put(glass(), 0.12, 0.01)
put(sweep(700, 420, 0.35), H["tongue"] - 0.05, 0.012); put(zap(0.45), C[1] - 0.15, 0.024)
# S3: MY TONGUE
put(whoosh(0.25), C[2] - 0.12, 0.02); put(thump(58, 0.35), H["tongue2"], 0.05)
# S4-S5: packet rustle, crystals ticking down, zap into the macro, quiet before "thirty", counter blips
put(paper(0.5), H["salt"] - 0.25, 0.012)
for i in range(10): put(tick(i % 2 == 0), H["salt"] + i * 0.06, 0.006)
put(zap(0.45), C[4] - 0.15, 0.022)
for i in range(10): put(click(1500 + 40 * i, 0.03), C[4] + 0.05 + i * 0.03, 0.01)
for i in range(6): put(blip(1200 + 70 * i, 0.05), H["thirty"] + i * 0.12, 0.009)
put(thump(52, 0.45), H["thirty"] + 0.02, 0.07)
# S6-S7: turn to the window, whoosh into the view
put(whoosh(0.35), C[6] - 0.15, 0.03); put(hiss(1.2), C[6], 0.004)
# S8-S9: wind in the cutaway, scan, the nozzle hiss
put(zap(0.4), C[7] - 0.12, 0.02); put(sweep(400, 900, 0.5), H["thin"] - 0.3, 0.008)
put(hiss(1.4), C[8], 0.007); put(bell(1046), H["dry"], 0.009)
# S10-S11: the engine swells with the rings, counter to 85, ear
put(rumble(1.8), H["roar"] - 0.1, 0.02); put(airin(1.6), C[9], 0.006)
for i in range(8): put(blip(900 + 90 * i, 0.04), H["e85"] + i * 0.09, 0.008)
put(thump(48, 0.5), H["e85"] + 0.75, 0.06); put(whoosh(0.3), C[10] - 0.12, 0.02); put(thump(56, 0.35), H["engine"], 0.045)
# S13: noise zap into her head, the sweet bell sours
put(zap(0.45), C[12] - 0.15, 0.022); put(bell(1318), H["sweet"] - 0.05, 0.01); put(sweep(1300, 700, 0.4), H["sweet"] + 0.1, 0.007)
# S14: savory up
put(sweep(300, 800, 0.45), H["savory"] - 0.1, 0.01); put(thump(56, 0.4), H["upw"], 0.06)
# S15-S16: she grabs the cup; the cart; the pour
put(whoosh(0.3), H["thats"] - 0.1, 0.02); put(glass(), H["tomato"] + 0.1, 0.01); put(trickle(1.2), C[15] + 0.4, 0.01)
# S17: cans stacking
for i in range(11): put(click(1100 + 30 * i, 0.04), C[16] + 0.1 + i * 0.09, 0.012)
for i in range(11): put(click(900 + 30 * i, 0.04), 26.48 - 0.6 + i * 0.1, 0.012)
put(bell(1046), H["beer"], 0.011)
# S18: cheers: cup tap and a warm chord
put(glass(), 29.45, 0.008); put(bell(1046), 29.49, 0.006); put(bell(1318), 29.54, 0.005); put(bell(1568), 29.59, 0.004)
