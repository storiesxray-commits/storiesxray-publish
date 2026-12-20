# xr058 (hyperframes, X-Ray Everyday): why Finland is the happiest country (WHR 2025-2026, Cohn et al. Science 2019, Reader's Digest 2013).
# Frame-0 hit on the dark square + a winter wind bed in the street shots (kept low under the voice), a frost crackle on the
# temperature sign, a soft rise into the #1 board and nine ticks for the nine years, sauna steam hiss, cash flick, board scroll,
# the wallet's fall and soft thump in the snow, the stranger's footsteps, eleven wallets sliding onto the desk and one missing,
# café murmur and a cup, the X-ray scan and the balance creak and drop, the world blooming in blips, wallets landing in the bin,
# the "with cash" bar rising, and a warm resolve when the wallet comes home. Hit times measured on the voice track.
# The brand sting adds its own sounds (mix.py).
C = [0, 2.0, 4.3, 5.95, 7.68, 10.62, 11.6, 12.9, 15.05, 17.12, 18.45, 22.2, 24.78, 26.1, 27.55, 29.25, 31.3, 33.48, 35.4, 39.02, 41.12, 43.45, 45.95, TOT]
H = dict(freezing=2.05, happiest=5.26, country=6.02, finland=7.76, nine=9.05, straight=9.96, saunas=10.73, money=11.75, richer=12.97, ranks=13.71, twenty=14.07,
         lost=16.11, wallet=16.61, wallet2=17.38, twelve=23.09, hey=24.87, thisw=25.75, eleven=26.32, back=27.18, sowhat=28.25, wallet3=30.13, doubling=32.21, income=32.83,
         double=34.06, seventeen=36.09, wallets2=37.14, forty=37.88, way=39.14, guessed=40.56, even=41.24, MORE=41.51, so=43.66, nicer2=46.31, expect=47.71)
MUSIC.update(tension_start=C[8], tension_len=H["income"] - C[8], resolve=C[22], dip=H["eleven"] - 0.3, dip_w=0.3)
# winter wind / city bed in the street shots (quiet); a softer room tone in the café and the desk
put(hiss(C[3]), 0, 0.006); put(hiss(C[11] - C[8]), C[8], 0.005); put(hiss(C[13] - C[12]), C[12], 0.005); put(hiss(TOT - C[21]), C[21], 0.006)
put(rumble(C[16] - C[14]), C[14], 0.004)
# S1: frame-0 hit, a distant clock bell at four
put(thump(48, 0.6), 0, 0.16); put(boom(1.0), 0.02, 0.03); put(bell(523), 0.35, 0.007); put(bell(392), 1.0, 0.006)
# S2: frost crackles on the sign, teeth chatter
put(whoosh(0.25), C[1] - 0.12, 0.02)
for i in range(9): put(paper(0.05), H["freezing"] + 0.05 + i * 0.05, 0.006)
for i in range(6): put(click(900 + 50 * i, 0.02), 2.9 + i * 0.07, 0.006)
# S3-S4: gasp, a rise into the board, the #1 lands
put(whoosh(0.3), C[3] - 0.15, 0.025); put(sweep(300, 900, 0.5), C[3] - 0.1, 0.01); put(thump(56, 0.4), C[3] + 0.1, 0.07); put(bell(784), H["country"], 0.008)
# S5: FINLAND, nine ticks for the nine years
put(thump(60, 0.3), H["finland"], 0.05)
for i in range(9): put(blip(1100 + 60 * i, 0.05), H["nine"] - 0.05 + i * 0.1, 0.009)
put(bell(1046), H["straight"] + 0.05, 0.009)
# S6-S7: sauna steam on the stones, the cash flick
put(hiss(0.9), C[5], 0.012); put(splash(0.4), C[5] + 0.05, 0.006); put(whoosh(0.25), C[6] - 0.1, 0.02)
for i in range(3): put(paper(0.08), H["money"] - 0.1 + i * 0.07, 0.012)
# S8: the board scrolls down to 23, bars grow
put(whoosh(0.3), C[7] - 0.12, 0.02)
for i in range(8): put(tick(i % 2 == 0), H["ranks"] - 0.1 + i * 0.045, 0.007)
put(thump(52, 0.35), H["twenty"] + 0.1, 0.05); put(sweep(400, 700, 0.4), H["richer"], 0.006)
# S9-S10: the wallet falls and lands in the snow; she shouts
put(whoosh(0.5), H["lost"] - 0.4, 0.025); put(thud(), H["wallet"], 0.05); put(paper(0.2), H["wallet"] + 0.02, 0.012); put(zap(0.35), H["wallet"] + 0.12, 0.012)
put(thump(58, 0.35), H["wallet2"], 0.05)
# S12: twelve wallets drop around town (blips + rings)
for i in range(12): put(blip(900 + 45 * i, 0.05), H["twelve"] - 0.35 + i * 0.11 + 0.15, 0.008)
# S13: footsteps in the snow as he jogs up
for i in range(5): put(paper(0.07), C[12] + 0.05 + i * 0.2, 0.012)
# S14: eleven wallets slide onto the desk, a hush before "eleven", one slot stays empty
for i in range(11): put(click(600 + 25 * i, 0.04), C[13] + 0.3 + i * 0.07, 0.012)
put(thump(52, 0.45), H["back"] + 0.02, 0.07)
# S15: café: cup on the saucer
put(glass(), C[14] + 0.3, 0.008)
# S16-S17: X-ray scan, the balance rises, creaks and tips
put(zap(0.45), C[15] - 0.15, 0.024); put(sweep(200, 500, 0.6), H["wallet3"] - 0.05, 0.008)
put(blip(700, 0.08), H["doubling"], 0.01); put(sweep(500, 260, 0.5), H["income"] - 0.15, 0.01); put(thump(50, 0.5), H["income"] + 0.25, 0.08)
# S18: gasp beat
put(whoosh(0.25), C[17] - 0.1, 0.02); put(thump(60, 0.3), H["double"], 0.04)
# S19: the world blooms, counter to 17,000, 40 countries
put(zap(0.4), C[18] - 0.12, 0.02)
for i in range(14): put(blip(1000 + 50 * i, 0.04), H["seventeen"] - 0.25 + i * 0.11, 0.007)
put(thump(54, 0.4), H["forty"], 0.06)
# S20: wallets landing in the bin; the bar overtakes the guess
for i in range(14): put(click(800 + 30 * (i % 5), 0.04), C[19] + 0.25 + i * 0.13, 0.011)
put(sweep(300, 800, 0.6), H["way"], 0.009); put(bell(880), H["guessed"] + 0.1, 0.008)
# S21: the wallet opens, cash; the WITH CASH bar rises higher
put(paper(0.2), C[20] + 0.1, 0.014); put(sweep(400, 1000, 0.5), H["MORE"] - 0.1, 0.01); put(thump(56, 0.4), H["MORE"] + 0.3, 0.06)
# S22-S23: footsteps behind her; the handoff; a warm chord
for i in range(4): put(paper(0.06), C[21] + 0.4 + i * 0.4, 0.008)
put(whoosh(0.3), C[22] - 0.12, 0.018); put(paper(0.12), H["nicer2"] + 0.1, 0.012)
put(bell(784), H["expect"] - 0.1, 0.006); put(bell(988), H["expect"] - 0.05, 0.005); put(bell(1175), H["expect"], 0.004)
