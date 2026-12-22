# xr060 (Blender plates + HyperFrames finish): three times roulette lost (Jagger, Thorp & Shannon, the 2004 London trio).
# Casino room tone, the ball rattling round the track while the wheel spins, a hit on frame 0, chips clicking, a warm gaslit
# murmur and a clock in the 1800s salon, a quill scratch, coins sliding, the X-ray zap, the toe-switch click and the earpiece
# tones, the wire snap, a modern casino bed in London, and the ball dropping into zero on "the house wins". Hits on the voice.
C = [0, 2.12, 4.75, 5.85, 10.05, 13.5, 16.4, 18.0, 20.7, 23.8, 24.85, 28.8, 30.85, 34.95, 36.2, 39.25, TOT]
H = dict(beat=0.96, physics=4.17, random=5.13, zero=7.16, n27=8.17, forever=9.39, month=13.1, balance=14.11, more=15.7, those=17.12, francs=18.52,
         movable=19.53, n1961=20.77, computer=22.7, shoe=23.98, toe=25.29, passes=25.9, zone=27.24, n44=27.65, snapped=29.97, ldn=31.46,
         n13=32.64, kept=34.4, ban=39.62, nothing=42.09, wins=44.35)
MUSIC.update(tension_start=0.3, tension_len=H["nothing"] - 0.3, resolve=None, dip=H["n27"] - 0.2, dip_w=0.25)
# casino bed (modern) / salon bed (1800s) / London bed
put(hiss(C[4]), 0, 0.004); put(rumble(C[8] - C[4]), C[4], 0.004); put(hiss(TOT - C[12]), C[12], 0.004)
# S1: frame-0 hit + the ball racing round the track (fast rattle that slows)
put(thump(50, 0.6), 0, 0.15); put(boom(1.0), 0.02, 0.025)
for i in range(16): put(click(2600 - 40 * i, 0.012), 0.05 + i * 0.12, 0.008)
put(whoosh(0.3), H["beat"] - 0.15, 0.02)
# S2: hero wheel, low rumble of the rotor
put(whoosh(0.35), C[1] - 0.12, 0.02); put(sweep(120, 90, 2.4), C[1], 0.006); put(thump(58, 0.3), H["physics"], 0.05)
# S3-S4: the ball skips and settles, the X-ray zap, zero lights, the 2.7 beat
put(whoosh(0.25), C[2] - 0.1, 0.018)
for i in range(6): put(click(1800 - 120 * i, 0.02), C[2] + 0.1 + i * 0.16 + i * i * 0.01, 0.012)
put(zap(0.4), C[3] - 0.08, 0.02); put(bell(523), H["zero"] + 0.05, 0.007); put(thump(52, 0.45), H["n27"] + 0.05, 0.07)
# S5: 1800s salon: clock tick, quill scratches as the clerks write numbers
put(whoosh(0.4), C[4] - 0.12, 0.02)
for i in range(7): put(tick(i % 2 == 0), C[4] + 0.2 + i * 0.5, 0.004)
for i in range(5): put(paper(0.12), 11.6 + i * 0.28, 0.01)
# S6: off balance: a creak and the bias glowing in
put(zap(0.35), C[5] - 0.08, 0.016); put(sweep(300, 160, 0.6), H["balance"], 0.008); put(bell(659), H["more"], 0.006)
# S7-S8: coins piling, francs, movable parts clicking into place
put(whoosh(0.25), C[6] - 0.1, 0.018)
for i in range(9): put(glass(), C[6] + 0.1 + i * 0.09, 0.006)
put(thump(56, 0.4), H["francs"], 0.06)
for i in range(4): put(click(900 + 100 * i, 0.03), H["movable"] + i * 0.12, 0.012)
# S9-S11: X-ray zap on the shoe, the toe switch, the earpiece tones, the predicted zone
put(zap(0.45), C[8] - 0.1, 0.022); put(blip(1200, 0.06), H["computer"], 0.01)
put(whoosh(0.25), C[9] - 0.1, 0.016)
for i, x in enumerate((H["toe"], H["toe"] + 0.42)): put(click(1500, 0.025), x, 0.03)
for i, x in enumerate((H["passes"] + 0.1, H["passes"] + 0.32, H["zone"])): put(beep(880 + 220 * i, 0.08), x, 0.008)
put(thump(54, 0.4), H["n44"], 0.06)
# S12: the wire snaps (a dry tick + a short buzz cut)
put(beep(1400, 0.4), C[11] + 0.1, 0.004); put(click(3000, 0.015), H["snapped"], 0.05); put(paper(0.06), H["snapped"], 0.02)
# S13-S14: London: chips stacking, a beat on 1.3 million
put(whoosh(0.3), C[12] - 0.12, 0.018)
for i in range(8): put(click(700 + 40 * i, 0.03), C[12] + 0.6 + i * 0.1, 0.01)
put(thump(52, 0.45), H["n13"], 0.07); put(bell(784), H["kept"], 0.006)
# S16: the dome camera, then the ball drops into zero on "wins"
put(whoosh(0.3), C[15] - 0.1, 0.018); put(hum(1.6), C[15] + 0.1, 0.004)
for i in range(14): put(click(2400 - 60 * i, 0.012), 41.6 + i * (0.12 + i * 0.012), 0.008)
put(thud(), H["wins"] - 0.05, 0.05); put(thump(48, 0.6), H["wins"], 0.08)
