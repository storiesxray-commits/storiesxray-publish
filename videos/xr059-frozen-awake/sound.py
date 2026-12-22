# xr059 (hyperframes, X-Ray Everyday): sleep paralysis (Sharpless & Barber 2011; Denis 2018; Cheyne et al. 1999).
# Night room tone (very low air + a clock tick), a deep frame-0 hit, the ceiling fan's slow swish, a heartbeat under the
# frozen shots, a creak when the doorway shadow creeps in, the bird's-eye pull whoosh and 13 soft ticks for the rooms,
# the X-ray scan zap, a warm swell when the brain lights up, the brainstem switch click and the nerve cascade going down,
# a dreamy shimmer in the dream, the alarm pulses and the radar rings, dry paint strokes on the coat, the finger twitch,
# the lamp switch and a warm resolve on "coat". Silence (music dip) just before "threat". Hit times measured on the voice.
# The brand sting adds its own sounds (mix.py).
C = [0, 1.98, 4.12, 6.35, 8.95, 11.85, 13.68, 15.62, 18.42, 20.92, 23.1, 24.6, 26.55, 28.5, TOT]
H = dict(awake=0.19, move=1.35, someone=2.12, doorway=3.04, one=4.21, thirteen=4.73, mind=6.72, body=7.74, didnt=8.15,
         brainstem=10.04, switches=10.60, muscles=11.19, off=11.52, act=12.62, dreams=13.03, who=14.00, door=14.82,
         trapped=18.49, alarm=19.38, screams=19.79, threat=20.34, dream=21.24, paints=21.68, room=22.66, dream2=23.58,
         open_=26.23, harmless=26.80, coat=29.23)
MUSIC.update(tension_start=0.5, tension_len=H["threat"] - 0.5, resolve=C[13] - 0.3, dip=H["threat"] - 0.25, dip_w=0.3)
# night room tone: low air under everything until the lamp goes on, a slow clock tick
put(hiss(C[12]), 0, 0.004); put(rumble(C[12]), 0, 0.003)
for i in range(int(C[12] / 1.0)): put(tick(i % 2 == 0), 0.5 + i * 1.0, 0.0035)
# S1: frame-0 hit, heartbeat, the shadow creeps in (floor creak), fan swish
put(thump(46, 0.7), 0, 0.16); put(boom(1.2), 0.02, 0.03)
for i in range(3): put(heartbeat(), 0.25 + i * 0.62, 0.05)
put(sweep(160, 90, 0.9), 0.6, 0.006)
# S2: the doorway: a slow push and a low hit on DOORWAY
put(whoosh(0.3), C[1] - 0.12, 0.018); put(thump(52, 0.5), H["doorway"] + 0.02, 0.08); put(sweep(300, 140, 0.6), H["doorway"], 0.008)
# S3: bird's-eye pull out of the room, 13 rooms tick in, hers stays lit
put(whoosh(0.7), C[2] - 0.1, 0.03); put(airin(1.2), C[2], 0.006)
for i in range(13): put(blip(900 + 40 * i, 0.04), H["thirteen"] - 0.2 + i * 0.045, 0.006)
put(bell(659), H["thirteen"] + 0.45, 0.007)
# S4: Reality Freeze -> X-ray scan; the brain lights warm, the body stays cold
put(zap(0.45), C[3] - 0.08, 0.024); put(sweep(200, 520, 0.6), H["mind"] - 0.05, 0.009); put(bell(523), H["mind"] + 0.1, 0.006)
put(sweep(420, 180, 0.6), H["body"], 0.007); put(thump(50, 0.4), H["didnt"], 0.05)
# S5: the brainstem switch flips, the signal runs down the cord and the muscles go dark one by one
put(whoosh(0.25), C[4] - 0.1, 0.016); put(hum(1.0), H["brainstem"] - 0.1, 0.005)
put(click(1500, 0.03), H["switches"] + 0.05, 0.03); put(thump(70, 0.25), H["switches"] + 0.06, 0.05)
put(sweep(700, 160, 0.8), H["muscles"] - 0.1, 0.01)
for i in range(6): put(click(700 - 60 * i, 0.03), H["muscles"] + 0.05 + i * 0.09, 0.01)
# S6: the dream: shimmer and running steps that land nowhere; below, the legs stay silent
put(whoosh(0.4), C[5] - 0.12, 0.02)
for f in (784, 988, 1175): put(bell(f), C[5] + 0.05 + (f - 784) / 2000, 0.004)
for i in range(6): put(thud(), C[5] + 0.15 + i * 0.23, 0.012)
# S7: extreme close on the eyes: heartbeat, eyes snap to the door
put(whoosh(0.25), C[6] - 0.1, 0.016)
for i in range(3): put(heartbeat(), C[6] + 0.1 + i * 0.55, 0.06)
put(click(2400, 0.02), H["who"], 0.01)
# S9: the alarm: pulses and radar rings that sweep the room, ping on the doorway
put(zap(0.4), C[8] - 0.08, 0.02)
for i, x in enumerate((H["alarm"], H["screams"], H["screams"] + 0.28)): put(beep(620 - 40 * i, 0.12), x, 0.008)
put(sweep(300, 1100, 0.5), H["threat"] - 0.1, 0.009); put(thump(54, 0.5), H["threat"] + 0.15, 0.08)
# S10: dry paint strokes drawing a figure over the coat, the eyes open
put(whoosh(0.25), C[9] - 0.1, 0.016)
for i in range(7): put(paper(0.16), H["paints"] - 0.15 + i * 0.16, 0.012)
put(sweep(180, 90, 0.8), H["room"] - 0.1, 0.01); put(thump(44, 0.6), H["room"] + 0.05, 0.07)
# S11-S12: the gasp; the shadow dissolves; one finger twitches
put(whoosh(0.25), C[10] - 0.1, 0.016); put(sweep(500, 900, 0.4), H["dream2"], 0.006)
put(click(900, 0.03), 25.25, 0.012); put(click(1000, 0.03), 25.7, 0.014); put(paper(0.2), H["open_"] + 0.02, 0.012)
# S13: she sits up, the lamp clicks on, a warm room tone comes up
put(whoosh(0.35), C[12] - 0.12, 0.018); put(paper(0.3), C[12] + 0.05, 0.012)
put(click(1800, 0.025), 27.0, 0.03); put(hum(1.4), 27.05, 0.004)
# S14: the coat in the light: a warm chord on COAT
put(whoosh(0.25), C[13] - 0.1, 0.014)
put(bell(784), H["coat"] - 0.05, 0.006); put(bell(988), H["coat"], 0.005); put(bell(1175), H["coat"] + 0.05, 0.004)
