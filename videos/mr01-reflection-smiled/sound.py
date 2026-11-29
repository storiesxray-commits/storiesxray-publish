# mr01 THE MIRROR Part 1 (HyperFrames, series bible "Sound and voices"): low drone + room tone, no melody;
# the same interference burst at 0; half a second of near silence before every scare and one dry hit on it;
# every glitch has its sound; a faint hummed tune behind the glass; the bed cuts dead when the vote appears.
MUSIC.update(tension_start=11.0, tension_len=27.0, resolve=None, dip=12.15, dip_w=0.35, bed_cut=38.3)
def interference(d=0.45): t = t_(d); return (bp(rng.standard_normal(len(t)), 1800, 7000) * 1.4 + np.sign(np.sin(2 * np.pi * 60 * t)) * 0.25) * env(d, 0.003, 0.08)
def gl(d=0.1): t = t_(d); return bp(rng.standard_normal(len(t)), 600, 6000) * (np.sin(2 * np.pi * 37 * t) > 0) * env(d, 0.002, 0.02)
def roomtone(d): t = t_(d); return (lp(rng.standard_normal(len(t)), 220, 3) * 2.0 + np.sin(2 * np.pi * 50 * t) * 0.15) * env(d, 0.4, 0.2)
def knock(): t = t_(0.25); return (np.sin(2 * np.pi * (180 * t - 120 * t * t)) * np.exp(-t * 28) + bp(rng.standard_normal(len(t)), 300, 1800) * np.exp(-t * 60) * 0.8)
def buzz(d=0.55): t = t_(d); return np.sign(np.sin(2 * np.pi * 150 * t)) * 0.4 * lp(np.ones(len(t)), 40) * env(d, 0.01, 0.05)
def hummed(d):   # original 5-note tune, muffled "behind the glass"; always the same
    notes = [(392, .55), (440, .55), (392, .55), (330, 1.1), (294, 1.0)]; y = np.zeros(int(SR * d)); i = 0
    while i < len(y):
        for f, l in notes:
            n = int(SR * l); tt = t_(l); s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * env(l, 0.08, 0.15)
            y[i:i + n] += s[:max(0, len(y) - i)]; i += n
        i += int(SR * 0.8)
    return lp(y, 900) * env(d, 0.6, 0.6)
put(roomtone(38.2), 0.0, 0.05)
put(interference(), 0.0, 0.16)                                        # series signature at second 0
put(gl(0.07), 1.66, 0.10)                                             # the smile
put(hummed(9.0), 2.5, 0.012, pan=0.3)                                 # tune behind the glass (very faint)
put(gl(0.12), 12.4, 0.14); put(glass(), 12.4, 0.10)                   # scare 1: the reflection is late (silence 11.9-12.4 via dip)
put(hiss(1.5), 15.1, 0.05)                                            # fog from inside
for k in range(10): put(paper(0.06), 16.75 + k * 0.12, 0.03, pan=-0.2 + k * 0.04)   # finger on the glass
put(gl(0.13), 19.09, 0.16); put(thud(), 19.1, 0.10)                   # scare 2: LET ME OUT flash
for k in range(4): put(buzz(), 19.37 + k * 1.2, 0.05, pan=0.2)       # phone buzzing
put(click(900, 0.04), 23.7, 0.08)                                     # call picked up
put(gl(0.1), 32.8, 0.12)
for k in range(3): put(knock(), 33.05 + k * 0.42, 0.22, pan=-0.3)     # three dry knocks (scare 3)
put(gl(0.07), 35.06, 0.10)
put(gl(0.13), 38.05, 0.16); put(interference(0.25), 38.05, 0.12)        # SIGNAL LOST (the bed cuts here)
