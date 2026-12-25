"""xr072 BLINK TRACES (s22, s24, s39b): the eyeblink recording of the startle study, as light on a dark glass panel in a dim lab.
Every trace is the same burst shape the papers show (a fast spike some 40-120 ms after the noise, then back to calm); no numbers, no units.
python3 blink.py <shot>|all [--still t]  -> /tmp/w72/plate/<shot>/NNNN.png (30 fps). Times are absolute seconds of the narration.
  s22  43.35-46.10  'Bigger blink, bigger scare': one row; a small blink, then a big one
  s24  47.55-50.75  'Same noise. Bigger blink.': two rows, lamp on above, lamp off below; one noise mark crosses both, the dark row jumps higher
  s39b 91.20-94.15  'But why does the DARK make it worse?': the two rows again; the dark one pulses"""
import sys, os, math, numpy as np, cv2
W, H, FPS, SS = 1080, 1920, 30, 2
SHOT = {'s22': (43.35, 46.10), 's24': (47.55, 50.75), 's39b': (91.20, 94.15)}
WARM, COLD, MINT, WHITE = (120, 190, 255), (255, 190, 120), (219, 232, 134), (245, 245, 245)   # BGR
ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(max((x - a) / (b - a + 1e-9), 0), 1))
def burst(x, x0, amp):
    """eyeblink EMG burst: sharp rise, ragged top, quick fall; x in seconds of 'signal time'"""
    d = x - x0; env = np.where(d > 0, (1 - np.exp(-d / .018)) * np.exp(-d / .075), 0)
    return amp * env * (1 + .35 * np.sin(d * 900) * np.sin(d * 330 + 1))
def noise(x, seed): r = np.random.default_rng(seed); k = r.uniform(0, 6.28, 6); return sum(.0045 * np.sin(x * f + p) for f, p in zip((37, 61, 113, 173, 241, 317), k))
def row(img, t, cy, w0, w1, col, events, seed, live=1., gain=1., S=SS):
    """a trace scrolling right to left; events = [(t_noise, t_blink, amp)] in absolute seconds; the pen is at x=w1"""
    span = 2.8; xs = np.linspace(w0, w1, 700); ts = t - span * (w1 - xs) / (w1 - w0); y = noise(ts * 3, seed)
    for tn, tb, a in events: y = y + burst(ts, tb, a)
    pts = np.stack([xs * S, (cy - y * 900 * gain) * S], 1).astype(np.int32)
    glow = np.zeros_like(img); cv2.polylines(glow, [pts], False, col, int(10 * S), cv2.LINE_AA); img += cv2.GaussianBlur(glow, (0, 0), 14 * S) * .55 * live
    cv2.polylines(img, [pts], False, tuple(min(255, c * 1.15) for c in col), int(3.2 * S), cv2.LINE_AA)
    cv2.circle(img, tuple(pts[-1]), int(7 * S), WHITE, -1, cv2.LINE_AA)                                  # the pen
    for tn, tb, a in events:   # the noise: a thin white mark that scrolls with the trace
        if t - 2.8 < tn < t:
            x = w1 - (t - tn) / 2.8 * (w1 - w0); k = ss(tn, tn + .08, t) * .9
            cv2.line(img, (int(x * S), int((cy - 230) * S)), (int(x * S), int((cy + 60) * S)), tuple(c * k for c in WHITE), int(2 * S), cv2.LINE_AA)
            for r in (14, 26, 38): cv2.ellipse(img, (int(x * S), int((cy - 250) * S)), (int(r * S), int(r * .55 * S)), 0, 200, 340, tuple(c * k * (1 - r / 60) for c in WHITE), int(2 * S), cv2.LINE_AA)
def bulb(img, c, on, col, S=SS):
    x, y = c; k = .25 + .75 * on
    if on > 0: g = np.zeros_like(img); cv2.circle(g, (int(x * S), int(y * S)), int(40 * S), col, -1); img += cv2.GaussianBlur(g, (0, 0), 30 * S) * on * .7
    cv2.circle(img, (int(x * S), int(y * S)), int(22 * S), tuple(c * k for c in col), int(3 * S), cv2.LINE_AA)
    cv2.rectangle(img, (int((x - 10) * S), int((y + 24) * S)), (int((x + 10) * S), int((y + 38) * S)), tuple(c * k for c in col), int(3 * S), cv2.LINE_AA)
SHOT_T0 = 0
def panel(shot, t):
    """the flat picture of the glass panel (1080x1920 at SS)"""
    img = np.zeros((H * SS, W * SS, 3), 'f4'); u = (t - SHOT[shot][0]) / (SHOT[shot][1] - SHOT[shot][0])
    if shot == 's22':
        row(img, t, 1050, 170, 930, COLD, [(43.25, 43.31, .20), (44.55, 44.61, .52)], 1)
        bulb(img, (110, 1050), 0, COLD)
    else:
        if shot == 's24': EV = (47.80, 47.86)   # one noise for both rows as 'Same' is said; both blink at once (startle comes within a tenth of a second)
        else: EV = (91.25, 91.48)
        tn, tb = EV; lt = tn + .06
        pulse = ss(91.45, 91.6, t) * (1 - ss(92.4, 93.4, t)) if shot == 's39b' else ss(48.92, 49.05, t) * (1 - ss(49.9, 50.6, t))   # on 'Bigger' the dark row lights up
        row(img, t, 700, 170, 930, WARM, [(tn, lt, .26)], 2); bulb(img, (110, 700), 1., WARM)
        row(img, t, 1380, 170, 930, COLD, [(tn, lt, .52)], 3, live=1 + 1.6 * pulse, gain=1 + .08 * pulse); bulb(img, (110, 1380), 0, COLD)
        y = (1050 + 0 * u) * SS; cv2.line(img, (170 * SS, int(y)), (930 * SS, int(y)), (40, 40, 40), 2, cv2.LINE_AA)
    return img
def frame(shot, t):
    global SHOT_T0; SHOT_T0 = SHOT[shot][0]; u = (t - SHOT[shot][0]) / (SHOT[shot][1] - SHOT[shot][0])
    p = cv2.resize(panel(shot, t), (W, H), interpolation=cv2.INTER_AREA)
    # the panel stands in a dark room: slight perspective that turns slowly, a reflection on the desk below, dust in the light, depth of field
    a = (-.06 + .12 * u) * (1 if shot != 's39b' else -1); sc = .92 + .03 * u
    src = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); dx = W * .5 * (1 - sc); dy = H * .5 * (1 - sc)
    dst = np.float32([[dx + W * a * .5, dy - H * a * .08], [W - dx + W * a * .5, dy + H * a * .08], [W - dx - W * a * .1, H - dy - H * a * .08], [dx - W * a * .1, H - dy + H * a * .08]])
    M = cv2.getPerspectiveTransform(src, dst); q = cv2.warpPerspective(p, M, (W, H))
    bg = np.zeros((H, W, 3), 'f4'); YY, XX = np.mgrid[0:H, 0:W].astype('f4'); bg[:] = (14, 10, 8); bg *= (1.1 - .6 * np.clip(np.hypot((XX - 540) / 900, (YY - 950) / 1200), 0, 1))[..., None]
    fl = cv2.flip(q, 0)[H - int(H * .30):, :] * .18; refl = np.zeros_like(q); refl[H - fl.shape[0]:] = cv2.GaussianBlur(fl, (0, 0), 9)
    out = bg + q + refl
    r = np.random.default_rng(7); n = 70; P = r.uniform(0, 1, (n, 3)); img = np.zeros_like(out)
    for x, y, z in P:
        X = (x * W + 40 * math.sin(t * .3 + z * 9)) % W; Y = (y * H - 25 * t * (.3 + z)) % H; cv2.circle(img, (int(X), int(Y)), int(1 + 5 * z), (170, 170, 160), -1, cv2.LINE_AA)
    out += cv2.GaussianBlur(img, (0, 0), 3) * .25
    out += np.random.default_rng(int(t * 1000)).normal(0, 4, out.shape).astype('f4')
    return np.clip(out, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    shots = list(SHOT) if sys.argv[1] == 'all' else [sys.argv[1]]
    for s in shots:
        a, b = SHOT[s]; o = f'/tmp/w72/plate/{s}'; os.makedirs(o, exist_ok=True)
        if '--still' in sys.argv: t = float(sys.argv[sys.argv.index('--still') + 1]); cv2.imwrite(f'/tmp/w72/still_{s}_{t}.png', frame(s, t)); continue
        N = round((b - a) * FPS) + 1
        for i in range(N): cv2.imwrite(f'{o}/{i:04d}.png', frame(s, a + i / FPS))
        print(s, N)
