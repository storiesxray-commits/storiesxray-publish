# xr061 (Blender real animation): a piece of you never left your mom (fetal microchimerism). Sound design, round 2.
# Every visual event has its own motivated sound, all under the voice (owner 22/12: >= 10 dB margin, no extra compression):
#   kitchen at night: room tone, fridge hum, a wall clock; a soft sub on frame 0; the X-ray scan tone sweeping the table
#   inside her: heartbeat under the blood flow; the scan zap on the cut into the vessel; the lock-on rings click and chime
#   placenta: an underwater bed, the squeeze of the cell slipping out of the villus, soft bubbles
#   lab tube: fluorescent hum, a glass tick, the lock-on on '27' with a beat and a near-silent dip before the number
#   cake: match strike, flames breathing; the 3D sting has its own sounds (mix.py)
#   brain lab: cold hum, scan sweeps on 'looked inside', 'My BRAIN?!' and 'from sons', a blip per Mint point,
#   then the 37 jars lighting in a rising glass shimmer up to '63 percent'
#   'both ways': the heartbeat returns; Echo Frame: room tone again, the last scan, one warm bell on 'you'
# Music (mix.py bed): tension builds from the dive into her blood to the 63 %, a short dip before '27', warm resolve on "mom's cells".
C = [0, 4.0, 7.85, 11.45, 15.0, 19.25, 21.04, 22.92, 35.45, 37.0, TOT]
H = dict(hook=0.09, inside=5.98, cells=8.59, pregnancy=10.26, left=11.93, stay=14.08, n27=16.68, years=20.02, this=21.24,
         science=23.83, scientists=26.01, brains=27.77, brain=28.93, dna=31.04, sons=32.37, n63=33.31, percent=34.27, ways=36.22,
         moms=37.23, still=38.43, you=39.4)
_put = put
def put(x, t, g=1.0, pan=0.0): _put(x, t, g * 1.6, pan)   # every effect +4 dB: present, still >= 14 dB under the voice
MUSIC.update(tension_start=4.0, tension_len=H["n63"] - 4.0, resolve=H["moms"], dip=H["n27"] - 0.25, dip_w=0.3, gain=1.8, sfx_duck=1.0, sting_gain=0.5,
             motif=dict(start=0.0, bpm=66, minor=[220.0, 329.63, 440.0, 523.25, 440.0, 329.63], major=[220.0, 329.63, 440.0, 554.37, 659.25, 554.37], gain=0.17))
def lock(t):   # X-ray lock-on: the lens closes (short sweep down) and locks (click + soft chime)
    put(sweep(1400, 700, 0.4), t, 0.004); put(click(2200, 0.03), t + 0.42, 0.018); put(bell(1046), t + 0.44, 0.003)
def scan(t, d):  # X-ray scan line crossing the frame
    put(sweep(500, 1300, d), t, 0.0035)
# --- S1 kitchen (0-4 s)
put(thump(48, 0.6), 0, 0.07); put(boom(1.1), 0.02, 0.011)   # frame-0 hit (channel identity), softer
put(hum(C[1] + 0.3), 0, 0.003); put(hiss(C[1]), 0, 0.0018)
for i in range(4): put(tick(i % 2 == 0), 0.55 + i * 0.95, 0.0028)
scan(2.55, 1.3); put(blip(1500, 0.08), 3.1, 0.006); put(sweep(600, 1100, 0.65), 3.35, 0.004)   # the cell lifts off toward her                      # the scan finds the Mint cell in his cap
# --- S2 inside her blood (4-7.85)
put(zap(0.45), C[1] - 0.12, 0.014); put(whoosh(0.45), C[1] - 0.2, 0.018)
put(rumble(C[3] - C[1]), C[1], 0.004)
for k in range(4): put(heartbeat(), C[1] + 0.25 + k * 0.92, 0.032)
lock(H["inside"] - 0.05)
# --- S3 placenta (7.85-11.45)
put(whoosh(0.4), C[2] - 0.15, 0.013); put(under(C[3] - C[2] + 0.3), C[2], 0.006)
put(splash(0.5), C[2] + 0.35, 0.004)                                     # the cell squeezing out of the villus wall
for k in range(4): put(bubble(480 + 90 * k), 11.02 + k * 0.13, 0.0055)   # in the pause after "pregnancy", never on a word
# --- S4 cells wash away; one stays (11.45-15)
put(whoosh(0.5), C[3] - 0.1, 0.013)
for k in range(3): put(heartbeat(), C[3] + 0.4 + k * 0.92, 0.028)
put(click(900, 0.04), H["stay"] + 0.02, 0.016); lock(H["stay"] - 0.05)
# --- S5 lab tube (15-19.25)
put(whoosh(0.35), C[4] - 0.12, 0.012); put(hum(C[5] - C[4]), C[4], 0.003); put(glass(), C[4] + 0.6, 0.005)
lock(H["n27"] - 0.15); put(thump(52, 0.45), H["n27"], 0.055)
# --- S6 the 27 candles (19.25-21.04), the cake keeps burning under the sting
put(paper(0.1), C[5] - 0.05, 0.016); put(hiss(3.6), C[5], 0.0025); put(thump(58, 0.3), H["years"] - 0.01, 0.035)
# --- S8 brain lab, one continuous take (22.92-35.45)
put(hum(C[8] - C[7] + 0.3), C[7], 0.003); put(whoosh(0.4), C[7] - 0.1, 0.01)
scan(23.7, 1.4); put(sweep(140, 90, 2.0), H["scientists"], 0.0035)
scan(H["brain"] - 0.1, 1.1)
for k in range(8): put(blip(1000 + 70 * k, 0.06), 28.15 + k * 0.27, 0.005)   # Mint points lighting in the cortex
put(thump(54, 0.4), H["brain"] - 0.01, 0.045)
lock(H["dna"] - 0.1); scan(H["sons"] - 0.85, 1.3)
for k in range(37): put(glass(), 31.4 + k * (3.2 / 36), 0.0016 + 0.0001 * k)   # the 37 jars lighting: a rising glass shimmer
put(thump(50, 0.5), H["n63"], 0.065); put(bell(659), H["percent"] + 0.2, 0.0035)
# --- S10 both ways (35.45-37)
put(whoosh(0.4), C[8] - 0.12, 0.012); put(under(C[9] - C[8] + 0.3), C[8], 0.005)
for k in range(2): put(heartbeat(), C[8] + 0.2 + k * 0.92, 0.028)
# --- S11 Echo Frame (37-end)
put(hum(TOT - C[9]), C[9], 0.003)
for i in range(3): put(tick(i % 2 == 0), C[9] + 0.5 + i * 0.95, 0.0028)
scan(H["still"] - 0.3, 1.25); put(bell(392), H["you"], 0.0045)
