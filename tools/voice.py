"""Narration: videos/<id>/script.json -> out/<id>/voice.wav + out/<id>/timing.json
Engine 1 (default since 16/11/2026): ElevenLabs eleven_v3 voices from tools/voices.json, fetched through
Make (tools/tts.py explains the flow). Word timings come from ElevenLabs character alignment.
Engine 2 (fallback): local kokoro-onnx; per-word timings anchored to the real pauses in the audio.
Usage: python tools/voice.py <video-id> [--kokoro]"""
import json, numpy as np, soundfile as sf, re, sys, os, base64, subprocess, difflib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{ROOT}/tools")
import tts as TTS
VID = sys.argv[1]; cfg = json.load(open(f"{ROOT}/videos/{VID}/script.json"))
OUT = f"{ROOT}/out/{VID}"; os.makedirs(OUT, exist_ok=True)
S = [tuple(x) for x in cfg["sentences"]]
TAG = re.compile(r"\[[^\]]*\]")
clean = lambda x: re.sub(r"\s+", " ", TAG.sub(" ", x)).strip()

def elevenlabs():
    name, key = TTS.out_name(VID, cfg)
    mp3, js = f"{ROOT}/tts/{name}.mp3", f"{ROOT}/tts/{name}.json"
    if not (os.path.exists(mp3) and os.path.exists(js)):
        print(f"WARNING: no ElevenLabs audio at tts/{name}.* -> run `python tools/tts.py request {VID}` + Make XR-07, then git pull")
        return False
    sr = 24000
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, dtype=np.float32).copy()
    al = json.load(open(js)); chars = base64.b64decode(al["chars_b64"]).decode("utf-8"); cs, ce = al["s"], al["e"]
    text = TTS.full_text(cfg)
    if chars == text: amap = list(range(len(text)))
    else:  # map text index -> alignment index
        amap = [None] * len(text)
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, text, chars, autojunk=False).get_opcodes():
            if tag == "equal":
                for k in range(i2 - i1): amap[i1 + k] = j1 + k
        last = 0
        for k in range(len(text)):
            if amap[k] is None: amap[k] = last
            last = amap[k]
        print("NOTE: alignment text differs from script text; mapped by diff")
    T = lambda k, arr: float(arr[min(amap[k], len(arr) - 1)])
    sents = []; off = 0
    for txt, pause in S:
        txt = txt.strip(); blank = TAG.sub(lambda m: " " * len(m.group(0)), txt)
        ws = [(m.group(0), off + m.start(), off + m.end() - 1) for m in re.finditer(r"\S+", blank)]
        words = [dict(w=w, s=T(i0, cs), e=T(i1, ce)) for w, i0, i1 in ws]
        sents.append(dict(text=clean(txt), pause=pause, words=words, first_char=T(off, cs)))
        off += len(txt) + 1
    # cut the take into sentences: pre-word sounds (laughs, gasps) stay with the sentence they introduce
    # owner 21/11/2026 ("se cortan los videos"): never cut inside sound. ElevenLabs timestamps can run early or late by
    # a few hundred ms, so each cut goes to the QUIETEST 10 ms point between the two sentences (searched a little
    # beyond the timestamps), and every segment gets 6 ms fades so a cut can never click.
    L = len(a) / sr; mono = a if a.ndim == 1 else a.mean(axis=1)
    def quietest(t0, t1):
        i0, i1 = max(0, int(t0 * sr)), min(len(mono), int(t1 * sr)); w = int(0.01 * sr)
        if i1 - i0 <= w: return (t0 + t1) / 2
        e = np.convolve(mono[i0:i1] ** 2, np.ones(w) / w, mode="valid"); return (i0 + int(np.argmin(e)) + w // 2) / sr
    cuts = [quietest(max(0.0, sents[0]["first_char"] - 0.25), sents[0]["words"][0]["s"] + 0.02)]
    for i in range(1, len(sents)):
        e0, s1 = sents[i - 1]["words"][-1]["e"], sents[i]["words"][0]["s"]
        c = quietest(min(e0, s1) - 0.04, max(e0, s1) + 0.12)
        lv = lambda x: 20 * np.log10(np.sqrt(np.mean(mono[max(0, int((x - 0.01) * sr)):int((x + 0.01) * sr)] ** 2)) + 1e-9)
        if lv(c) > -40:  # timestamps ran late (xr025 "Earth. Otherwise"): the real gap is earlier, search back to the last word's start
            c = quietest(max(sents[i - 1]["words"][-1]["s"] + 0.08, min(e0, s1) - 0.7), max(e0, s1) + 0.12)
        cuts.append(c)
    cuts.append(L)  # the take always ends where ElevenLabs ended it (never trimmed)
    out = [np.zeros(int(sr * 0.03), dtype=np.float32)]; t = 0.03; meta = []; seams = []
    for i, se in enumerate(sents):
        c0, c1 = cuts[i], cuts[i + 1]; seg = a[int(c0 * sr):int(c1 * sr)].copy(); sh = t - c0
        fz = min(int(0.006 * sr), len(seg) // 4); ramp = np.linspace(0, 1, fz)
        if fz: seg[:fz] = (seg[:fz].T * ramp).T; seg[-fz:] = (seg[-fz:].T * ramp[::-1]).T
        nat = (sents[i + 1]["words"][0]["s"] - se["words"][-1]["e"]) if i + 1 < len(sents) else 0
        extra = max(0.0, se["pause"] - nat)
        ws = [dict(w=w["w"], s=round(w["s"] + sh, 3), e=round(w["e"] + sh, 3)) for w in se["words"]]
        meta.append(dict(i=i + 1, text=se["text"], start=ws[0]["s"], end=ws[-1]["e"], words=ws, gaps=1, punct=1))
        out.append(seg); out.append(np.zeros(int(sr * extra), dtype=np.float32)); seams.append(round(t + len(seg) / sr, 4)); t += len(seg) / sr + extra
    audio = np.concatenate(out); audio = audio / np.abs(audio).max() * 0.9
    # realign words to the real sound: a word whose timestamp window is silent starts at the next onset
    am = audio if audio.ndim == 1 else audio.mean(axis=1); W10 = int(0.01 * sr)
    lvl = lambda t0, t1: 20 * np.log10(np.sqrt(np.mean(am[int(t0 * sr):max(int(t0 * sr) + 1, int(t1 * sr))] ** 2)) + 1e-9)
    allw = [w for m in meta for w in m["words"]]
    for k, w in enumerate(allw):
        if lvl(w["s"], w["e"]) > -42: continue
        lim = allw[k + 1]["e"] if k + 1 < len(allw) else len(am) / sr
        t = w["s"]
        while t < lim and lvl(t, t + 0.01) < -36: t += 0.01
        if t < lim:
            d = round(t - 0.02 - w["s"], 3); nxt = allw[k + 1]["s"] if k + 1 < len(allw) else 1e9
            w["s"] = round(w["s"] + d, 3); w["e"] = round(max(w["s"] + 0.12, min(w["e"] + d, nxt)), 3)
        if k + 1 < len(allw) and allw[k + 1]["s"] < w["e"]: allw[k + 1]["s"] = w["e"]
    # ElevenLabs alignment can give a word that starts 10 ms before the previous one ("if" / "you", xr023): keep starts in order
    for k in range(1, len(allw)):
        if allw[k]["s"] < allw[k - 1]["s"]: allw[k]["s"] = allw[k - 1]["s"]
        if allw[k]["e"] < allw[k]["s"]: allw[k]["e"] = allw[k]["s"]
    for m in meta: m["start"], m["end"] = m["words"][0]["s"], m["words"][-1]["e"]
    # optional "word_fix" (xr071): {"2": [1.14, 1.78]} real start/end of a one-word line whose acting tag confused the alignment (1-based, seconds in the final voice.wav)
    for k, (a, b) in (cfg.get("word_fix") or {}).items():
        m = meta[int(k) - 1]; m["words"][0]["s"], m["words"][-1]["e"] = a, b; m["start"], m["end"] = a, b
    # optional per-sentence lift (script.json "gain_db": {"8": 9}): v3 whispers can come out ~18 dB under the read
    for k, g in (cfg.get("gain_db") or {}).items():
        m = meta[int(k) - 1]; a0 = int(max(0, m["start"] - 0.08) * sr); a1 = int(min(len(audio) / sr, m["end"] + 0.25) * sr)
        ramp = np.ones(a1 - a0); n = min(int(0.03 * sr), len(ramp) // 4); ramp[:n] = np.linspace(0, 1, n); ramp[-n:] = np.linspace(1, 0, n)
        gain = 1 + (10 ** (g / 20) - 1) * ramp
        audio[a0:a1] = audio[a0:a1] * (gain[:, None] if audio.ndim == 2 else gain)
    audio = np.clip(audio, -0.99, 0.99)
    sf.write(f"{OUT}/voice.wav", audio, sr)
    v = TTS.CFG["voices"][key]
    json.dump(dict(total=round(meta[-1]["end"] + 1.1, 3), voice=key, voice_key=key, voice_name=v["name"], engine="elevenlabs:" + TTS.CFG["model"],
                   tts_file=f"tts/{name}.mp3", seams=seams[:-1], sentences=meta), open(f"{OUT}/timing.json", "w"), indent=1)
    print("elevenlabs", key, v["name"], "total", round(meta[-1]["end"] + 1.1, 2))
    [print(m["i"], m["start"], m["end"], m["text"][:40]) for m in meta]
    return True

def multi():
    """Several speakers (script "cast", owner 29/11/2026): one take per speaker, each sliced into its sentences at the
    quietest point between them, every take levelled to the same loudness, then interleaved in script order."""
    sr = 24000; takes = TTS.takes(VID, cfg); segs = {}
    for tk in takes:
        mp3, js = f"{ROOT}/tts/{tk['name']}.mp3", f"{ROOT}/tts/{tk['name']}.json"
        if not (os.path.exists(mp3) and os.path.exists(js)):
            print(f"WARNING: no ElevenLabs audio at tts/{tk['name']}.* -> run `python tools/tts.py request {VID}` + Make XR-07 (one run per speaker), then git pull")
            return False
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(pcm, dtype=np.float32).copy()
        fr = int(0.02 * sr); en = np.array([np.sqrt(np.mean(a[i:i + fr] ** 2)) for i in range(0, len(a) - fr, fr)])
        act = en[en > 10 ** (-40 / 20)]; a = a * (0.1 / (np.sqrt(np.mean(act ** 2)) if len(act) else 0.1))   # same level for every voice
        al = json.load(open(js)); chars = base64.b64decode(al["chars_b64"]).decode("utf-8"); cs, ce = al["s"], al["e"]
        text = tk["text"]
        if chars == text: amap = list(range(len(text)))
        else:
            amap = [None] * len(text)
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, text, chars, autojunk=False).get_opcodes():
                if tag == "equal":
                    for k in range(i2 - i1): amap[i1 + k] = j1 + k
            last = 0
            for k in range(len(text)):
                if amap[k] is None: amap[k] = last
                last = amap[k]
        T = lambda k, arr: float(arr[min(amap[k], len(arr) - 1)])
        sents = []; off = 0
        for i in tk["idx"]:
            txt = S[i][0].strip(); blank = TAG.sub(lambda m: " " * len(m.group(0)), txt)
            ws = [(m.group(0), off + m.start(), off + m.end() - 1) for m in re.finditer(r"\S+", blank)]
            sents.append(dict(i=i, words=[dict(w=w, s=T(i0, cs), e=T(i1, ce)) for w, i0, i1 in ws], first_char=T(off, cs)))
            off += len(txt) + 1
        L = len(a) / sr
        def quietest(t0, t1):
            i0, i1 = max(0, int(t0 * sr)), min(len(a), int(t1 * sr)); w = int(0.01 * sr)
            if i1 - i0 <= w: return (t0 + t1) / 2
            e = np.convolve(a[i0:i1] ** 2, np.ones(w) / w, mode="valid"); return (i0 + int(np.argmin(e)) + w // 2) / sr
        lv = lambda x: 20 * np.log10(np.sqrt(np.mean(a[max(0, int((x - 0.01) * sr)):int((x + 0.01) * sr)] ** 2)) + 1e-9)
        cuts = [quietest(max(0.0, sents[0]["first_char"] - 0.25), sents[0]["words"][0]["s"] + 0.02)]
        for k in range(1, len(sents)):
            e0, s1 = sents[k - 1]["words"][-1]["e"], sents[k]["words"][0]["s"]
            c = quietest(min(e0, s1) - 0.04, max(e0, s1) + 0.12)
            if lv(c) > -40: c = quietest(max(sents[k - 1]["words"][-1]["s"] + 0.08, min(e0, s1) - 0.7), max(e0, s1) + 0.12)
            cuts.append(c)
        cuts.append(L)
        for k, se in enumerate(sents):
            c0, c1 = cuts[k], cuts[k + 1]; seg = a[int(c0 * sr):int(c1 * sr)].copy()
            if k == len(sents) - 1:   # end of a take: drop the long tail of silence (keep 0.35 s after the last word, faded)
                c1 = min(c1, se["words"][-1]["e"] + 0.35); seg = a[int(c0 * sr):int(c1 * sr)].copy()
            fz = min(int(0.006 * sr), len(seg) // 4); ramp = np.linspace(0, 1, fz)
            if fz: seg[:fz] *= ramp; seg[-fz:] *= ramp[::-1]
            if k == len(sents) - 1: n = min(int(0.12 * sr), len(seg) // 3); seg[-n:] *= np.linspace(1, 0, n)
            segs[se["i"]] = dict(seg=seg, words=[dict(w=w["w"], s=w["s"] - c0, e=w["e"] - c0) for w in se["words"]],
                                 lead=se["words"][0]["s"] - c0, trail=c1 - se["words"][-1]["e"], speaker=tk["speaker"], key=tk["key"], tts=tk["name"])
    g0 = segs[0]
    if g0["lead"] > 0.1:   # the first word must start almost at frame 0 (opening rule): trim a leading audio-tag breath
        cut = int((g0["lead"] - 0.04) * sr); g0["seg"] = g0["seg"][cut:].copy(); n0 = min(int(0.006 * sr), len(g0["seg"]) // 4)
        g0["seg"][:n0] *= np.linspace(0, 1, n0); g0["words"] = [dict(w=w["w"], s=w["s"] - cut / sr, e=w["e"] - cut / sr) for w in g0["words"]]; g0["lead"] = 0.04
    from scipy import signal as SG
    for k, f in (cfg.get("fx") or {}).items():   # "fx": {"10": "radio"} -> drive-thru speaker / phone / headset sound
        g = segs[int(k) - 1]
        if f == "radio":
            b, a2 = SG.butter(4, [350 / (sr / 2), 3200 / (sr / 2)], "band"); x = SG.lfilter(b, a2, g["seg"]) * 2.2
            y = np.tanh(x * 1.6) / np.tanh(1.6); y = y * (0.085 / max(1e-6, np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2))))
            g["seg"] = np.clip(y, -0.95, 0.95).astype(np.float32)
    # optional tight dialogue (script.json "max_gap": 0.3, xr053): trims ONLY silence at the edges of each line so the
    # silence between two lines is at most max_gap (+ the sentence pause). Breaths/gasps/tags are sound, so they stay.
    mg = cfg.get("max_gap")
    # owner 22/12/2026 ("más lento y que se entienda bien, una voz más limpia"): never tighter than natural speech
    if mg: mg = max(float(mg), 0.35)
    if mg:
        for g in segs.values():
            x = g["seg"]; fr = int(0.01 * sr)
            loud = [i for i in range(0, max(1, len(x) - fr), fr) if 20 * np.log10(np.sqrt(np.mean(x[i:i + fr] ** 2)) + 1e-9) > -45]
            if not loud: continue
            s0, s1 = loud[0], loud[-1] + fr
            c0 = min(max(0, s0 - int(mg / 2 * sr)), max(0, int((g["words"][0]["s"] - 0.03) * sr)))
            c1 = min(len(x), max(s1 + int(mg / 2 * sr), int((g["words"][-1]["e"] + 0.03) * sr)))   # never cut inside a timestamped word
            if c0 > 0 or c1 < len(x):
                y = x[c0:c1].copy(); fz = min(int(0.006 * sr), len(y) // 4)
                if fz: y[:fz] *= np.linspace(0, 1, fz); y[-fz:] *= np.linspace(1, 0, fz)
                g["seg"] = y; d = c0 / sr
                g["words"] = [dict(w=w["w"], s=w["s"] - d, e=w["e"] - d) for w in g["words"]]
                g["lead"] = max(0.0, g["lead"] - d); g["trail"] = max(0.0, len(y) / sr - (g["words"][-1]["e"]))
    # optional "max_pause" (xr058): silent runs INSIDE a line (below -38 dB) longer than max_pause are shortened to
    # max_pause; word timestamps after the cut move back. "keep_pause": [line numbers] leaves those lines untouched
    # (e.g. the silence before a key number). Only true silence is removed: breaths and tags are sound and stay.
    mp = cfg.get("max_pause")
    if mp: mp = max(float(mp), 0.45)
    if mp:
        keep = set(int(k) for k in (cfg.get("keep_pause") or []))
        for i, g in segs.items():
            if i + 1 in keep: continue
            x = g["seg"]; fr = int(0.01 * sr); nfr = len(x) // fr
            q = [20 * np.log10(np.sqrt(np.mean(x[j * fr:(j + 1) * fr] ** 2)) + 1e-9) < -38 for j in range(nfr)]
            w0 = int(g["words"][0]["s"] * sr) // fr + 2; w1 = min(nfr, int(g["words"][-1]["s"] * sr) // fr)
            runs = []; j = w0
            while j < w1:
                if q[j]:
                    k = j
                    while k < w1 and q[k]: k += 1
                    if (k - j) * 0.01 > mp: runs.append((j, k))
                    j = k
                else: j += 1
            for (j, k) in reversed(runs):
                keepn = int(round(mp / 0.01)); a0 = (j + keepn // 2) * fr; a1 = (k - (keepn - keepn // 2)) * fr
                if a1 <= a0: continue
                L = (a1 - a0) / sr; c = a0 / sr; fz = int(0.004 * sr)
                y = np.concatenate([x[:a0], x[a1:]]).astype(np.float32)
                if fz and a0 > fz: y[a0 - fz:a0] *= np.linspace(1, 0, fz); y[a0:a0 + fz] *= np.linspace(0, 1, fz)
                x = y
                g["words"] = [dict(w=w["w"], s=(w["s"] - L if w["s"] >= c else w["s"]), e=(w["e"] - L if w["e"] > c + L else (c if w["e"] > c else w["e"]))) for w in g["words"]]
            g["seg"] = x
            g["trail"] = max(0.0, len(x) / sr - g["words"][-1]["e"])
    # optional "add_pause" (xr067): {"line": {"word": seconds}} opens real silence after that word (both counted from 1), cut at the quietest instant of the gap.
    # Slower film without touching the voice itself: no stretching, no new take.
    for li, ps in (cfg.get("add_pause") or {}).items():
        g = segs[int(li) - 1]; fr = int(0.005 * sr)
        for wk, add in sorted(((int(k), float(v)) for k, v in ps.items()), reverse=True):
            x = g["seg"]; wa, wb = g["words"][wk - 1], g["words"][wk]; lo = int((wa["s"] + .6 * (wa["e"] - wa["s"])) * sr); hi = max(int(wb["s"] * sr), lo + 4 * fr)
            en = [np.mean(x[j:j + fr] ** 2) for j in range(lo, hi - fr, fr)]; c = lo + int(np.argmin(en)) * fr + fr // 2
            db_ = 10 * np.log10(np.mean(x[max(c - fr // 2, 0):c + fr // 2] ** 2) + 1e-12)
            if db_ > -38: print(f"add_pause line {li} word {wk}: no silence there ({db_:.0f} dB), skipped"); continue
            fz = int(.008 * sr); z = c + int(add * sr); y = np.concatenate([x[:c], np.zeros(z - c, np.float32), x[c:]]).astype(np.float32); y[c - fz:c] *= np.linspace(1, 0, fz); y[z:z + fz] *= np.linspace(0, 1, fz); g["seg"] = y
            for q, w in enumerate(g["words"]):
                if q >= wk: w["s"] += add; w["e"] += add
                elif w["e"] > c / sr: w["e"] = c / sr
    out = [np.zeros(int(sr * 0.03), dtype=np.float32)]; t = 0.03; meta = []; seams = []
    keepS = [i for i in range(len(S)) if not (len(S[i]) > 3 and S[i][3] == "drop")]   # 4th item "drop": spoken in the take, left out of the film (xr063: a line replaced without re-recording the rest)
    S[:] = [S[i] for i in keepS]; segs = {k: segs[i] for k, i in enumerate(keepS)}; n = len(S)
    for i in range(n):
        g = segs[i]; sh = t
        ws = [dict(w=w["w"], s=round(w["s"] + sh, 3), e=round(w["e"] + sh, 3)) for w in g["words"]]
        meta.append(dict(i=i + 1, text=clean(S[i][0]), start=ws[0]["s"], end=ws[-1]["e"], words=ws, gaps=1, punct=1, speaker=g["speaker"], voice=g["key"]))
        nat = (g["trail"] + segs[i + 1]["lead"]) if i + 1 < n else 0
        extra = max(0.0, S[i][1] - nat)
        out.append(g["seg"]); out.append(np.zeros(int(sr * extra), dtype=np.float32)); seams.append(round(t + len(g["seg"]) / sr, 4)); t += len(g["seg"]) / sr + extra
    audio = np.concatenate(out).astype(np.float32); audio = audio / np.abs(audio).max() * 0.9
    allw = [w for m in meta for w in m["words"]]
    lvl = lambda t0, t1: 20 * np.log10(np.sqrt(np.mean(audio[int(t0 * sr):max(int(t0 * sr) + 1, int(t1 * sr))] ** 2)) + 1e-9)
    for k, w in enumerate(allw):   # a word whose timestamp window is silent starts at the next onset (same rule as one voice)
        if lvl(w["s"], w["e"]) > -42: continue
        lim = allw[k + 1]["e"] if k + 1 < len(allw) else len(audio) / sr
        t = w["s"]
        while t < lim and lvl(t, t + 0.01) < -36: t += 0.01
        if t < lim:
            d = round(t - 0.02 - w["s"], 3); nxt = allw[k + 1]["s"] if k + 1 < len(allw) else 1e9
            w["s"] = round(w["s"] + d, 3); w["e"] = round(max(w["s"] + 0.12, min(w["e"] + d, nxt)), 3)
        if k + 1 < len(allw) and allw[k + 1]["s"] < w["e"]: allw[k + 1]["s"] = w["e"]
    for k in range(1, len(allw)):
        if allw[k]["s"] < allw[k - 1]["s"]: allw[k]["s"] = allw[k - 1]["s"]
        if allw[k]["e"] < allw[k]["s"]: allw[k]["e"] = allw[k]["s"]
    for m in meta: m["start"], m["end"] = m["words"][0]["s"], m["words"][-1]["e"]
    for k, (wa, wb) in (cfg.get("word_fix") or {}).items(): m = meta[int(k) - 1]; m["words"][0]["s"], m["words"][-1]["e"] = wa, wb; m["start"], m["end"] = wa, wb
    for k, g in (cfg.get("gain_db") or {}).items():
        m = meta[int(k) - 1]; a0 = int(max(0, m["start"] - 0.08) * sr); a1 = int(min(len(audio) / sr, m["end"] + 0.25) * sr)
        ramp = np.ones(a1 - a0); nn = min(int(0.03 * sr), len(ramp) // 4); ramp[:nn] = np.linspace(0, 1, nn); ramp[-nn:] = np.linspace(1, 0, nn)
        audio[a0:a1] = audio[a0:a1] * (1 + (10 ** (g / 20) - 1) * ramp)
    audio = np.clip(audio, -0.99, 0.99)
    sf.write(f"{OUT}/voice.wav", audio, sr)
    # optional "tempo" (xr058): pitch- and formant-preserving time stretch of the whole dialogue (ffmpeg rubberband,
    # e.g. 1.06 = 6 % faster) to land in the duration bucket without re-generating good takes; all times scale with it.
    tp = float(cfg.get("tempo") or 1.0)
    if tp > 1.0: print(f"tempo {tp} ignored: owner 22/12/2026, never speed the voice up (time-stretch smears it)"); tp = 1.0
    if abs(tp - 1.0) > 1e-3:
        tmp = f"{OUT}/voice_pre_tempo.wav"; os.replace(f"{OUT}/voice.wav", tmp)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", f"rubberband=tempo={tp}:formant=preserved:pitchq=quality:transients=smooth",
                        "-ar", str(sr), "-ac", "1", f"{OUT}/voice.wav"], check=True)
        os.remove(tmp)
        for m in meta:
            for w in m["words"]: w["s"] = round(w["s"] / tp, 3); w["e"] = round(w["e"] / tp, 3)
            m["start"], m["end"] = m["words"][0]["s"], m["words"][-1]["e"]
        seams = [round(s / tp, 4) for s in seams]
    key = TTS.pick_voice(VID, cfg); v = TTS.CFG["voices"][key]
    json.dump(dict(total=round(meta[-1]["end"] + 1.1, 3), voice=key, voice_key=key, voice_name=v["name"], engine="elevenlabs:" + TTS.CFG["model"],
                   cast={tk["speaker"]: tk["key"] for tk in takes}, tts_file=[f"tts/{tk['name']}.mp3" for tk in takes],
                   seams=seams[:-1], sentences=meta), open(f"{OUT}/timing.json", "w"), indent=1)
    print("elevenlabs multi-voice", {tk["speaker"]: tk["key"] for tk in takes}, "total", round(meta[-1]["end"] + 1.1, 2))
    [print(m["i"], m["speaker"], m["voice"], m["start"], m["end"], m["text"][:40]) for m in meta]
    return True

if "--kokoro" not in sys.argv and cfg.get("cast"):
    sys.exit(0 if multi() else 1)

if "--kokoro" not in sys.argv and elevenlabs():
    sys.exit(0)

from kokoro_onnx import Kokoro
k = Kokoro(f"{ROOT}/models/kokoro-v1.0.onnx", f"{ROOT}/models/voices-v1.0.bin")
VOICE = cfg.get("voice", "am_michael")
if VOICE in TTS.CFG["voices"]: VOICE = cfg.get("kokoro_voice", "am_michael")
S = [(clean(x), p) for x, p in S]
sr=24000; out=[]; t=0.03; out.append(np.zeros(int(sr*t),dtype=np.float32)); meta=[]  # voice starts almost at frame 0 (opening rule 16/11/2026)
def trim(a,th=0.012):
    e=np.abs(a); idx=np.where(e>th)[0]
    return a[max(0,idx[0]-int(.02*sr)):min(len(a),idx[-1]+int(.06*sr))]
for i,(txt,pause) in enumerate(S):
    a,_=k.create(txt, voice=VOICE, speed=cfg.get("speed", 1.08), lang=cfg.get("lang", "en-us")); a=trim(a.astype(np.float32))
    d=len(a)/sr
    # word timing: anchor punctuation to real pauses in the audio, spread the rest by letters
    words=txt.split(); n=len(words)
    wt=lambda x: len(re.sub(r'[^A-Za-z]','',x))+1.5
    env_=np.convolve(np.abs(a),np.ones(int(.02*sr))/int(.02*sr),'same'); quiet=env_<0.02
    gaps=[]; i0=None
    for ii,q in enumerate(quiet):
        if q and i0 is None: i0=ii
        if (not q) and i0 is not None:
            if ii-i0>int(.09*sr) and i0>int(.15*sr) and ii<len(a)-int(.15*sr): gaps.append((i0/sr,ii/sr))
            i0=None
    punct=[j for j,x in enumerate(words[:-1]) if x[-1] in ',.:?']
    gaps=sorted(sorted(gaps,key=lambda g:g[0]-g[1])[:len(punct)]) if len(gaps)>=len(punct) else []
    bounds=[(0,0.0)]+[(punct[kq]+1,None) for kq in range(len(punct))]+[(n,d)]
    c=np.zeros(n+1); 
    if gaps:
        segs=[]; st_=0.0; wi=0
        for kq,pj in enumerate(punct):
            segs.append((wi,pj+1,st_,gaps[kq][0])); st_=gaps[kq][1]; wi=pj+1
        segs.append((wi,n,st_,d))
    else: segs=[(0,n,0.0,d)]
    ends=np.zeros(n)
    for (w0,w1,t0,t1) in segs:
        ww=np.array([wt(x) for x in words[w0:w1]]); cc=np.concatenate([[0],np.cumsum(ww)])/ww.sum()*(t1-t0)+t0
        for j in range(w0,w1): c[j]=cc[j-w0]; ends[j]=cc[j-w0+1]
    c[n]=d
    meta.append(dict(i=i+1,text=txt,start=round(t,3),end=round(t+d,3),
        words=[dict(w=x,s=round(t+c[j],3),e=round(t+ends[j],3)) for j,x in enumerate(words)],gaps=len(gaps),punct=len(punct)))
    out.append(a); out.append(np.zeros(int(sr*pause),dtype=np.float32)); t+=d+pause
audio=np.concatenate(out); audio=audio/np.abs(audio).max()*0.9
sf.write(f"{OUT}/voice.wav",audio,sr)
json.dump(dict(total=round(t+0.85,3),voice=VOICE,engine="kokoro",sentences=meta),open(f"{OUT}/timing.json","w"),indent=1)
bad=[m["i"] for m in meta if m["punct"] and m["gaps"]<m["punct"]]
if bad: print("WARNING: caption timing fell back to letter-count spread in sentences", bad)
print(VOICE,"total",round(t,2)); [print(m['i'],m['start'],m['end'],m['text'][:40]) for m in meta]
