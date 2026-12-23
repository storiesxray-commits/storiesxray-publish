# xr061 (Blender real animation): a piece of you never left your mom (fetal microchimerism).
# Kitchen room tone at night (fridge hum, a clock), a sub hit on frame 0; inside the body: a slow heartbeat under the blood
# flow (filtered rumble + soft whoosh), the X-ray scan tone on the cut into the vessel; the placenta: underwater bed; the lab:
# fluorescent hum; the birthday candles: a match strike and soft flames; the brain: a cold lab hum and a soft blip per Mint
# point. The heartbeat returns on 'both ways' and resolves warm on the Echo Frame. Everything sits low under the voice
# (owner 22/12: music and effects >= 10 dB under the voice, no extra compression on the voice).
C = [0, 4.0, 7.85, 11.45, 15.0, 19.25, 21.05, 23.4, 28.5, 31.0, 35.45, 37.0, TOT]
H = dict(hook=0.09, inside=5.98, cells=8.59, pregnancy=10.26, left=11.93, stay=14.08, n27=16.68, years=20.02, this=21.24,
         science=23.83, scientists=26.01, brains=27.77, brain=28.93, dna=31.04, sons=32.37, n63=33.31, percent=34.27, ways=36.22,
         moms=37.23, you=39.4)
MUSIC.update(tension_start=4.0, tension_len=H["n63"] - 4.0, resolve=H["moms"], dip=H["n27"] - 0.25, dip_w=0.3)
# --- S1 kitchen: frame-0 sub hit, room tone, fridge hum, a clock
put(thump(48, 0.6), 0, 0.12); put(boom(1.1), 0.02, 0.02)
put(hum(C[1]), 0, 0.003); put(hiss(C[1]), 0, 0.002)
for i in range(4): put(tick(i % 2 == 0), 0.6 + i * 0.9, 0.003)
put(sweep(900, 1500, 0.9), 2.6, 0.003)                      # the mint scan sweeping the table
# --- S2 into the vessel: scan zap on the cut, heartbeat + flow
put(zap(0.45), C[1] - 0.12, 0.016); put(whoosh(0.45), C[1] - 0.2, 0.02)
put(rumble(C[3] - C[1]), C[1], 0.004)
for k in range(5): put(heartbeat(), C[1] + 0.25 + k * 0.92, 0.035)
put(thump(55, 0.35), H["inside"] + 0.1, 0.04)
# --- S3 the placenta: underwater bed, soft bubbles as the cells slip out
put(whoosh(0.4), C[2] - 0.15, 0.015); put(under(C[3] - C[2]), C[2], 0.006)
for k in range(4): put(bubble(500 + 90 * k), H["cells"] + 0.3 + k * 0.45, 0.006)
# --- S4 cells wash away; one holds on (a small click as it touches the wall)
put(whoosh(0.5), C[3] - 0.1, 0.015)
for k in range(3): put(heartbeat(), C[3] + 0.4 + k * 0.92, 0.03)
put(click(900, 0.04), H["stay"] + 0.05, 0.02); put(bell(523), H["stay"] + 0.1, 0.004)
# --- S5 the lab tube: fluorescent hum, glass tick, beat + silence on 27
put(whoosh(0.35), C[4] - 0.12, 0.014); put(hum(C[5] - C[4]), C[4], 0.003); put(glass(), C[4] + 0.6, 0.006)
put(thump(52, 0.45), H["n27"] + 0.05, 0.06)
# --- S6 the 27 candles: match strike, soft flame breath
put(paper(0.1), C[5] - 0.05, 0.02); put(hiss(1.6), C[5], 0.003); put(thump(58, 0.3), H["years"] + 0.1, 0.04)
# --- S8-S10 the brain lab: cold hum, a blip per point on 'My BRAIN?!', the 63 beat
put(hum(C[10] - C[7]), C[7], 0.003); put(whoosh(0.4), C[7] - 0.1, 0.012)
put(sweep(140, 90, 2.0), H["scientists"], 0.004)
for k in range(9): put(blip(1000 + 70 * k, 0.06), C[8] + 0.25 + k * 0.24, 0.006)
put(thump(54, 0.4), H["brain"] + 0.1, 0.05)
put(thump(50, 0.5), H["n63"] + 0.05, 0.07); put(bell(659), H["percent"] + 0.2, 0.004)
# --- S11 both ways: the heartbeat comes back
put(whoosh(0.4), C[10] - 0.12, 0.014); put(under(C[11] - C[10]), C[10], 0.005)
for k in range(2): put(heartbeat(), C[10] + 0.2 + k * 0.92, 0.03)
# --- S12 Echo Frame: kitchen room tone again, one warm bell on 'you'
put(hum(TOT - C[11]), C[11], 0.003)
for i in range(3): put(tick(i % 2 == 0), C[11] + 0.5 + i * 0.9, 0.003)
put(bell(392), H["you"] + 0.1, 0.005)
