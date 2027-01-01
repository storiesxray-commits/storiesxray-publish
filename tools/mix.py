"""Sound: synthesized effects + music under the narration, ducked and normalized to -14 LUFS.
Each video's videos/<id>/sound.py places cues with put(sound, time, gain, pan=...).
Available in sound.py: every sound function below, put, tm (timing), wd(i, j), cuts (shot start times), rng, TOT, MUSIC (dict to tweak).
Usage: python tools/mix.py <video-id>  -> out/<id>/mix.wav (+ level report per shot)"""
import numpy as np, soundfile as sf, json, sys, os, subprocess
from scipy import signal
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = sys.argv[1]; OUT = f"{ROOT}/out/{VID}"
SR = 48000; tm = json.load(open(f"{OUT}/timing.json")); TOT = tm["total"] + 0.12; N = int(SR * TOT)
SHOTS = json.load(open(f"{OUT}/shots.json")); cuts = [s["start"] for s in SHOTS[1:]]
def wd(i, j): return tm["sentences"][i - 1]["words"][j]["s"]
rng=np.random.default_rng(7)
def t_(d): return np.arange(int(SR*d))/SR
def lp(x,f,o=2): b,a=signal.butter(o,f/(SR/2)); return signal.lfilter(b,a,x)
def hp(x,f,o=2): b,a=signal.butter(o,f/(SR/2),'high'); return signal.lfilter(b,a,x)
def bp(x,f1,f2): b,a=signal.butter(2,[f1/(SR/2),f2/(SR/2)],'band'); return signal.lfilter(b,a,x)
def env(d,a=0.01,r=0.1): n=int(SR*d); e=np.ones(n); na=max(1,int(SR*a)); nr=max(1,int(SR*r)); e[:na]=np.linspace(0,1,na); e[-nr:]*=np.linspace(1,0,nr); return e
L=np.zeros(N); R=np.zeros(N)
CUES = []   # every sound effect placed: time, length, peak level (evidence for the audio reviewer, who cannot listen)
def put(x,t0,g=1.0,pan=0.0):
    i=int(SR*t0); 
    try:
        import inspect as _in, linecache as _lc; _src = ""
        for _fr in _in.stack()[1:6]:   # skip thin wrappers (a video's own put() that only scales the gain)
            _l = _lc.getline(_fr.filename, _fr.lineno).strip()
            if _l and "_put(" not in _l and "def put" not in _l: _src = _l[:90]; break
    except Exception: _src = ""
    CUES.append({"t": round(float(t0), 3), "dur": round(len(x) / SR, 3), "peak_dbfs": round(float(20 * np.log10(max(1e-9, np.max(np.abs(x)) * g))), 1), "src": _src})
    if i>=N: return
    x=x[:N-i]; L[i:i+len(x)]+=x*g*(1-max(0,pan)); R[i:i+len(x)]+=x*g*(1+min(0,pan))
def thump(f=55,d=0.35,drop=0.5):
    t=t_(d); return np.sin(2*np.pi*(f*t - f*drop*t*t/d/2*1.0))*np.exp(-t*12)
def heartbeat(): 
    x=np.zeros(int(SR*0.5)); a=thump(105,0.3); b=thump(88,0.3)*0.7; x[:len(a)]+=a; j=int(SR*0.16); x[j:j+len(b)]+=b; return lp(x,450)
def whoosh(d=0.4):
    t=t_(d); n=rng.standard_normal(len(t)); f=np.linspace(400,3000,len(t)); 
    y=np.zeros(len(t)); 
    # time-varying bandpass via chunks
    k=8; seg=len(t)//k
    for i in range(k):
        s=slice(i*seg,(i+1)*seg if i<k-1 else len(t)); fc=f[s][0]; y[s]=bp(n,fc*0.6,fc*1.5)[s]
    return y*np.sin(np.pi*t/d)**2
def hiss(d=1.8):
    t=t_(d); return hp(rng.standard_normal(len(t)),2500)*(np.exp(-t*2.4))*env(d,0.004,0.2)
def zap(d=0.55):
    t=t_(d); f=80+420*(t/d)**2; ph=2*np.pi*np.cumsum(f)/SR; y=signal.sawtooth(ph)*0.5+np.sin(ph*2)*0.3; y=lp(y,2500)+bp(rng.standard_normal(len(t)),3000,7000)*0.15*(t/d)
    return y*env(d,0.02,0.08)*(0.3+0.7*t/d)
def bubble(f0):
    d=0.07+rng.random()*0.05; t=t_(d); f=f0*(1+1.2*t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/d)**2
def boom(d=1.3):
    t=t_(d); return (np.sin(2*np.pi*(46*t-9*t*t))*np.exp(-t*3.2)+0.6*np.sin(2*np.pi*(120*t-40*t*t))*np.exp(-t*6)+lp(rng.standard_normal(len(t)),300)*0.5*np.exp(-t*7))
def hum(d):
    t=t_(d); y=sum(np.sin(2*np.pi*60*h*t)/h for h in (1,2,3,5)); y+=lp(rng.standard_normal(len(t)),300)*0.4; return y*env(d,0.25,0.25)
def rumble(d):
    t=t_(d); return lp(rng.standard_normal(len(t)),160,3)*2.5*env(d,0.3,0.4)*(1+0.3*np.sin(2*np.pi*0.3*t))
def airin(d=2.4):
    t=t_(d); return lp(hp(rng.standard_normal(len(t)),300),2600)*np.sin(np.pi*np.clip(t/d,0,1))**1.5
def alarm(d):
    t=t_(d); g=(np.sin(2*np.pi*1.75*t)>0).astype(float); g=lp(g,30); return (np.sin(2*np.pi*740*t)+0.4*np.sin(2*np.pi*1480*t))*g*env(d,0.02,0.1)
def thud(): t=t_(0.4); return (np.sin(2*np.pi*(70*t-60*t*t))*np.exp(-t*14)+lp(rng.standard_normal(len(t)),400)*np.exp(-t*30)*0.6)
def click(f=1800,d=0.03): t=t_(d); return np.sin(2*np.pi*f*t)*np.exp(-t*160)
def blip(f=1400,d=0.07): t=t_(d); return np.sin(2*np.pi*(f*t+f*0.6*t*t/d))*np.sin(np.pi*t/d)**2
def bell(f): t=t_(0.9); return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.01*t))*np.exp(-t*6)
def splash(d=0.9): t=t_(d); return bp(rng.standard_normal(len(t)),500,5000)*np.exp(-t*5)*env(d,0.004,0.2)
def under(d): t=t_(d); return lp(rng.standard_normal(len(t)),350,3)*3*env(d,0.3,0.3)
def trickle(d): t=t_(d); return bp(rng.standard_normal(len(t)),900,3500)*env(d,0.3,0.3)*(0.6+0.4*np.sin(2*np.pi*7*t))
def sweep(f0,f1,d): t=t_(d); f=np.linspace(f0,f1,len(t)); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(d,0.05,0.2)
def tick(hi=True): t=t_(0.04); return np.sin(2*np.pi*(2200 if hi else 1500)*t)*np.exp(-t*120)
def glass(): t=t_(0.12); return (np.sin(2*np.pi*3100*t)+0.5*np.sin(2*np.pi*4700*t))*np.exp(-t*45)
def beep(f=1000,d=0.12): t=t_(d); return np.sin(2*np.pi*f*t)*env(d,0.005,0.03)
def paper(d=0.12): t=t_(d); return hp(rng.standard_normal(len(t)),3000)*np.exp(-t*30)

# music defaults: dark drone, rising tension, optional warm resolve and a near-silent dip before a reveal
MUSIC = dict(tension_start=10.0, tension_len=24.0, resolve=None, dip=None, dip_w=0.4)
_cut = f"{ROOT}/videos/{VID}/cut.json"   # tools/recut.py (1/1/2027): a finished film was shortened; every cue keeps its master time and is moved here, or dropped with its scene
if os.path.exists(_cut):
    sys.path.insert(0, f"{ROOT}/tools"); import recut as _rc; _cj = json.load(open(_cut)); _SEG = _rc.segs(_cj); _put_all = put
    def put(x, t0, g=1.0, pan=0.0):
        m = _rc.remap(_SEG, t0)
        if m is None: return
        n = int(SR * (m[1] + .25 - m[0])); long_ = len(x) > n; x = np.array(x[:n])
        if long_: k = min(len(x), int(.25 * SR)); x[-k:] *= np.linspace(1, 0, k)
        _put_all(x, m[0], g, pan)
ns = dict(globals()); code = open(f"{ROOT}/videos/{VID}/sound.py").read()
code = "\n".join(l for l in code.split("\n") if not l.startswith("cuts=["))   # cut times now come from the shot list
exec(compile(code, f"{ROOT}/videos/{VID}/sound.py", "exec"), ns); MUSIC = ns["MUSIC"]
if os.path.exists(_cut): MUSIC.update(_cj.get("music") or {})   #   # compiled with its file name so mix_report.json can label every cue with its source line
# brand sting (owner 18/12/2026, written by hf_build.py): bars fly in, crash, scan zap, red-dot blip, exit whoosh
if os.path.exists(f"{OUT}/sting.json"):
    _s = json.load(open(f"{OUT}/sting.json")); _a = _s["at"]; _k = min(1.45, max(1.0, _s["dur"] / 1.3))   # same pace as sting.js
    _sg = MUSIC.get("sting_gain", 1.0); _put0 = put; put = lambda x, t0, g=1.0, pan=0.0: _put0(x, t0, g * _sg, pan)   # per-video level of the sting sounds
    if _s.get("blender") == "C" or os.path.exists(f"{ROOT}/engine/sting3/sting_C.webm"):     # sting v3: every sound on its frame (clip of 4.0 s, stretched to the length of the brand line)
        _r = _s["dur"] / 4.0; _at = lambda x: _a + x * _r
        put(whoosh(.42), _at(0), .045, pan=-.4); put(whoosh(.42), _at(.02), .036, pan=.4); put(thump(52, .6), _at(.42), .14); put(glass(), _at(.42), .012)
        for _i in range(4): put(whoosh(.28), _at(.48 + .085 * _i), .016, pan=-.3 + .2 * _i); put(thump(90 + 12 * _i, .2), _at(.86 + .085 * _i), .035)
        put(bell(784), _at(1.12), .012); put(blip(1900, .08), _at(1.12), .012); put(zap(1.3 * _r), _at(1.15), .010); put(sweep(300, 1100, 1.3 * _r), _at(1.15), .006); put(airin(2.2), _at(1.0), .016); put(whoosh(.35), _at(3.62), .018)
    else:
        put(whoosh(0.3 * _k), _a - 0.06, 0.045, pan=-0.35); put(whoosh(0.3 * _k), _a - 0.02, 0.035, pan=0.35)
        put(thump(58, 0.45), _a + 0.24 * _k, 0.09); put(glass(), _a + 0.25 * _k, 0.010); put(zap(0.38 * _k), _a + 0.30 * _k, 0.022)
        put(thump(74, 0.3), _a + 0.62 * _k, 0.05); put(blip(1900, 0.08), _a + 0.59 * _k, 0.014); put(whoosh(0.35), _a + _s["dur"] - 0.34 * _k, 0.04)
    put = _put0
sfxL, sfxR = L.copy() * 0.42, R.copy() * 0.42
t = np.arange(N) / SR
def pad(freqs, det=0.3):
    y = np.zeros(N)
    for f in freqs:
        for d in (-det, 0, det): y += np.sin(2 * np.pi * (f + d) * t + rng.uniform(0, 6))
    return y / len(freqs) / 3
dark = pad([55, 82.41, 110, 130.81, 164.81]); warm = pad([55, 110, 138.59, 164.81, 220, 277.18])
tens = np.clip((t - MUSIC["tension_start"]) / MUSIC["tension_len"], 0, 1)
hi = lp(pad([659.25, 987.77], 0.7), 1500) * 0.25 * tens
xm = np.clip((t - MUSIC["resolve"]) / 0.8, 0, 1) if MUSIC["resolve"] else np.zeros(N)
mus = (dark * (1 - xm) + hi * (1 - xm) + warm * xm * 1.1) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t))
puls = (np.sin(2 * np.pi * 55 * t) * (np.maximum(0, np.sin(2 * np.pi * 1.0 * t)) ** 6)) * 0.5 * np.clip((t - 11.5) / 3, 0, 1) * (1 - xm)
mus = lp(mus + puls, 1800)
# optional melodic motif per video (owner 23/12: "música de fondo… todo perfecto"): soft piano / music-box arpeggio at a
# heartbeat tempo, minor while the question is open, major after MUSIC["resolve"]. MUSIC["motif"] = {"start", "bpm",
# "minor": [Hz...], "major": [Hz...], "gain"}; MUSIC["gain"] scales the whole music bed (default 1).
_mo = MUSIC.get("motif")
if _mo:
    beat = 60.0 / _mo.get("bpm", 66); mt = np.zeros(N); k = 0; tt = _mo.get("start", 0.0)
    while tt < TOT - 0.3:
        notes = _mo["major"] if (MUSIC["resolve"] and tt >= MUSIC["resolve"]) else _mo["minor"]
        f0 = notes[k % len(notes)]; d = min(2.4, TOT - tt); i0 = int(tt * SR); n_ = int(d * SR); tn = np.arange(n_) / SR
        pl = (np.sin(2 * np.pi * f0 * tn) + 0.35 * np.sin(2 * np.pi * 2 * f0 * tn) + 0.12 * np.sin(2 * np.pi * 3.01 * f0 * tn)) * np.exp(-tn * 2.6) * np.clip(tn / 0.006, 0, 1)
        mt[i0:i0 + n_] += pl[:max(0, N - i0)] * (0.75 if k % 4 else 1.0); k += 1; tt += beat / 2
    mus = mus + lp(mt, 4200) * _mo.get("gain", 0.35)
menv = np.clip(t / 0.4, 0, 1)
if MUSIC["dip"]: menv = menv * (1 - 0.92 * np.clip(1 - np.abs(t - MUSIC["dip"]) / MUSIC["dip_w"], 0, 1))
for _a, _b in (MUSIC.get("mute") or []): menv = menv * (1 - np.clip((t - _a) / 0.6, 0, 1) * np.clip((_b - t) / 0.35, 0, 1))   # xr071: true silence for a listening test
menv = menv * (np.clip((TOT - t) / 0.25, 0, 1) * 0.6 + 0.4); mus = mus * menv
v, sr = sf.read(f"{OUT}/voice.wav"); v = signal.resample_poly(v, SR // sr if SR % sr == 0 else 2, 1); v = np.pad(v, (0, max(0, N - len(v))))[:N]
v = hp(v, 70); v = v / np.abs(v).max() * 0.89
# THE MIRROR (BIBLE.md, Voices): the double on the phone = narrator through a phone band-pass + an 80 ms echo.
# script.json -> "phone_filter_sentences": 0-based sentence indexes.
_scr = json.load(open(f"{ROOT}/videos/{VID}/script.json"))
for _k in _scr.get("phone_filter_sentences", []):
    _w = tm["sentences"][_k]["words"]; _a, _b = int(SR * max(0, _w[0]["s"] - 0.05)), int(SR * min(TOT, _w[-1]["e"] + 0.25))
    _seg = bp(v[_a:_b], 320, 3300) * 1.8; _d = int(SR * 0.08); _seg[_d:] += 0.45 * _seg[:-_d]
    _x = np.clip(np.arange(_b - _a) / (0.02 * SR), 0, 1) * np.clip((_b - _a - np.arange(_b - _a)) / (0.02 * SR), 0, 1)
    v[_a:_b] = v[_a:_b] * (1 - _x) + _seg * _x
v = v / np.abs(v).max() * 0.89
for _a, _b, _db in (MUSIC.get("voice_lift") or []): v = v * (1 + (10 ** (_db / 20) - 1) * np.clip((t[:len(v)] - _a) / .05 + 1, 0, 1) * np.clip((_b - t[:len(v)]) / .12, 0, 1))   # xr065: the opening line a touch louder [from s, to s, dB]
ve = lp(np.abs(v), 6); duck = 1 - 0.62 * np.clip(ve / 0.08, 0, 1)   # owner 22/12/2026: clean, clear voice -> deeper ducking, quieter bed
MG = 0.06 * MUSIC.get("gain", 1.0)
_sd = MUSIC.get("sfx_duck", 0.5)   # how much effects step back under the voice (1.0 = as much as the music)
bedL = mus * MG * duck + sfxL * duck ** _sd; bedR = np.roll(mus, 137) * MG * duck + sfxR * duck ** _sd
# optional hard cut of the whole bed (THE MIRROR: "audio cuts dead when the options appear")
if MUSIC.get("bed_cut"):
    _c = int(SR * MUSIC["bed_cut"]); bedL[_c:] = 0; bedR[_c:] = 0
out = np.stack([v + bedL, v + bedR], 1); pk = np.abs(out).max(); out = out / pk * 0.95   # no tanh saturation on the voice (cleaner)
# owner 21/11/2026: nothing may sound cut -> 15 ms fade-in and a smooth music tail after the last word (fade to silence)
_fi = int(0.015 * SR); out[:_fi] *= np.linspace(0, 1, _fi)[:, None]
_lw = tm["sentences"][-1]["words"][-1]["e"]; _f0 = int(SR * min(_lw + 0.15, TOT - 0.5))
_fo = np.ones(N); _fo[_f0:] = np.linspace(1, 0, N - _f0) ** 1.6; out *= _fo[:, None]
sf.write(f"{OUT}/mix_raw.wav", out, SR)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
bed = np.stack([bedL, bedR], 1) / pk * 0.95; worst = 99
for s in SHOTS:
    a, b = int(s["start"] * SR), int(s["end"] * SR)
    if sum(max(0, min(s["end"], w_["e"]) - max(s["start"], w_["s"])) for s_ in tm["sentences"] for w_ in s_["words"]) < 0.25 or db(v[a:b]) < -45: print(f'{s["id"]:6s} no speech in this shot'); continue   # nothing to mask
    gap = db(out[a:b]) - db(bed[a:b]); worst = min(worst, gap)
    print(f'{s["id"]:6s} mix {db(out[a:b]):6.1f} dB   bed {db(bed[a:b]):6.1f} dB   voice margin {gap:4.1f} dB{"   <-- LOW" if gap < 4 else ""}')
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", f"{OUT}/mix.wav"], check=True)
# one-pass loudnorm can undershoot on calm, dynamic narration (xr025: -15.2 LUFS): measure and trim the gain if there is peak room
import re as _re
_m = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{OUT}/mix.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
_I = float(_re.findall(r"I:\s+(-?[\d.]+) LUFS", _m)[-1]); _P = float(_re.findall(r"Peak:\s+(-?[\d.]+) dBFS", _m)[-1])
_g = min(-14.0 - _I, -1.6 - _P)
if abs(-14.0 - _I) > 0.3 and _g > 0.05:
    os.replace(f"{OUT}/mix.wav", f"{OUT}/mix_ln.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/mix_ln.wav", "-af", f"volume={_g:.2f}dB", f"{OUT}/mix.wav"], check=True); os.remove(f"{OUT}/mix_ln.wav")
    print(f"loudness trim: {_I} LUFS -> +{_g:.2f} dB")
# per-word check: in every 100 ms window of every spoken word, how far the music + effects sit under the voice
_vb = bp(v / pk * 0.95, 250, 4000); _bm = bp((bed[:, 0] + bed[:, 1]) / 2, 250, 4000); _W = int(0.1 * SR); _words = []   # speech-intelligibility band
for _s in tm["sentences"]:
    for _w in _s["words"]:
        _a, _b = int(_w["s"] * SR), int(_w["e"] * SR); _ms = []
        _wins = [(np.sqrt(np.mean(_vb[_i:_i + _W] ** 2)), np.sqrt(np.mean(_bm[_i:_i + _W] ** 2)) + 1e-9) for _i in range(_a, max(_a + 1, _b - _W + 1), _W)]
        _vmax = max([x[0] for x in _wins] or [0])
        for _vv, _bb in _wins:   # only the body of the word (>= 1/4 of its loudest window): soft onsets and tails are not masking
            if _vv > 0.01 and _vv >= 0.25 * _vmax: _ms.append(20 * np.log10(_vv / _bb))
        if _ms: _words.append({"t": round(_w["s"], 2), "w": _w["w"], "min_margin_db": round(min(_ms), 1)})
_low = sorted(_words, key=lambda x: x["min_margin_db"])[:8]
print("lowest per-word margins:", [(x["w"], x["t"], x["min_margin_db"]) for x in _low])
json.dump({"smallest_voice_margin_db": round(float(worst), 2), "lowest_word_margins": _low, "cues": sorted(CUES, key=lambda c: c["t"])}, open(f"{OUT}/mix_report.json", "w"), indent=1)
print("mix.wav written; smallest voice margin", round(worst, 1), "dB")
