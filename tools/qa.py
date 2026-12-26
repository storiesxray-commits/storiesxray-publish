"""Pre-publication audit (owner rule 20/11/2026): no video goes out unless voice, picture and text pass with zero errors.
handoff.py refuses (status hold) any video whose out/<id>/qa_report.json is missing, failed, or belongs to another file.

Automatic checks (python tools/qa.py <id>):
  STYLE   render_style "cartoon" or "hyperframes" (owner 22/11/2026: half the videos in each engine)
  VOICE   ElevenLabs take (no kokoro fallback), word timings complete and in order, narration not cut off
  AUDIO   -14 LUFS +-1, true peak <= -0.9 dBTP, voice over music/SFX >= 6 dB in every shot, audio as long as the picture
  VIDEO   1080x1920, 30 fps (60 fps + bitrate 7-13.5 Mbps + dynamism gate from xr053, QUALITY 2.0), H.264 + AAC 48 kHz, < 59 s, picture length = narration, no frozen spans >= 0.6 s, no black frames
  TEXT    captions = the script words exactly (tags removed), max 3 words / 12 letters per caption, spelling of script, title,
          description, Instagram caption and pinned comment (unknown words must be listed in meta.json "qa_words_ok")
Then it writes out/<id>/qa_sheet.jpg (one frame every 0.5 s) and out/<id>/qa_mid.jpg (middle of every shot, full size).
Visual sign-off (a person or Claude must LOOK at both sheets first; QUALITY.md §4 + engine/cartoon/README.md traps):
  python tools/qa.py <id> --visual-ok "what was checked"      (bound to the SHA-256 of this exact video)
Exit code 0 only when everything passes."""
import sys, os, json, re, subprocess, hashlib, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VID = sys.argv[1]; OUT = f"{ROOT}/out/{VID}"; V = f"{ROOT}/videos/{VID}"
final = f"{OUT}/{VID}.mp4"
meta = json.load(open(f"{V}/meta.json")); script = json.load(open(f"{V}/script.json"))
sha = hashlib.sha256(open(final, "rb").read()).hexdigest()
errs, notes = [], []
def run(*c): return subprocess.run(c, capture_output=True, text=True)

if "--visual-ok" in sys.argv:
    rep = json.load(open(f"{OUT}/qa_report.json"))
    if rep.get("sha256") != sha: sys.exit("qa_report.json is for another render: run python tools/qa.py <id> first")
    note = sys.argv[sys.argv.index("--visual-ok") + 1] if len(sys.argv) > sys.argv.index("--visual-ok") + 1 else ""
    if len(note) < 20: sys.exit("describe what you checked (>= 20 characters)")
    rep["visual"] = {"ok": True, "sha256": sha, "note": note}
    rep["pass"] = not rep["errors"]
    json.dump(rep, open(f"{OUT}/qa_report.json", "w"), indent=1, ensure_ascii=False)
    print("visual sign-off saved;", "PASS" if rep["pass"] else "still FAILING: " + ", ".join(rep["errors"])); sys.exit(0 if rep["pass"] else 2)

# ---- SYSTEM 3.0 (owner 13/12/2026): hook lab, loops, claim-level fact-check, second-by-second audit (tools/xr3.py) ----
sys.path.insert(0, f"{ROOT}/tools"); import xr3
if xr3.num(VID) >= xr3.XR3_FROM:
    _e, _w = xr3.check(VID, quiet=True); errs += [f"xr3:{e}" for e in _e]; notes += [f"xr3:{w}" for w in _w]
# ---- STYLE ----
STYLE = meta.get("render_style")
if STYLE not in ("cartoon", "hyperframes"): errs.append("style_not_cartoon_or_hyperframes")
# ---- VOICE ----
tm = json.load(open(f"{OUT}/timing.json"))
if not str(tm.get("engine", "")).startswith("elevenlabs"): errs.append("voice_not_elevenlabs")
TAG = re.compile(r"\[[^\]]*\]")
words_script = [w for s in script["sentences"] if not (len(s) > 3 and s[3] == "drop") for w in TAG.sub(" ", s[0]).split()]
words_tm = [w["w"] for s in tm["sentences"] for w in s["words"]]
if words_script != words_tm: errs.append("timing_words_differ_from_script")
prev = -1
for s in tm["sentences"]:
    for w in s["words"]:
        if w["s"] < prev - 1e-3 or w["e"] < w["s"]: errs.append(f"word_timing_out_of_order:{w['w']}"); break
        prev = w["s"]
vcfg = json.load(open(f"{ROOT}/tools/voices.json"))
tone = script.get("tone"); cast = vcfg.get("casting", {}).get(tone)
# Owner 28/11/2026: THE MIRROR series exception (series/mirror/BIBLE.md). Narrator xr10 per the bible; the closing
# vote screen ("SIGNAL LOST", last shot) is static and silent by design. Nothing else is relaxed.
MIRROR = meta.get("series") == "THE MIRROR" and meta.get("fiction") is True
VOTE_T = json.load(open(f"{OUT}/shots.json"))[-1]["start"] if MIRROR else None
if not cast: errs.append("script_tone_missing_or_unknown(see tools/voices.json casting)")
elif tm.get("voice_key", script.get("voice")) not in cast["voices"] and not (MIRROR and tm.get("voice_key", script.get("voice")) == "xr10"): errs.append(f"voice_not_cast_for_{tone}:{tm.get('voice_key', script.get('voice'))}")
# ---- VIDEO / AUDIO ----
pr = json.loads(run("ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", final).stdout)
v = next(s for s in pr["streams"] if s["codec_type"] == "video"); a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
dur = float(pr["format"]["duration"])
if (int(v["width"]), int(v["height"])) != (1080, 1920): errs.append("not_1080x1920")
if xr3.num(VID) >= 65:   # one film, not stock clips in a row (owner 25/12/2026); xr061, xr063 and xr064 were already scheduled
    import joins; errs += [f"joins:{e}" for e in joins.check(VID)][:12]
    import story; errs += [f"story:{e}" for e in story.film(VID, final)][:12]   # a blind viewer tells the topic back (owner 25/12/2026)
Q2 = xr3.num(VID) >= 53   # QUALITY 2.0 (owner 14/12/2026): 60 fps, high bitrate, dynamism gate (tools/dynamics.py)
FPS = 60 if Q2 else 30
if v["r_frame_rate"] != f"{FPS}/1" or abs(int(v.get("nb_frames", 0)) / float(v["duration"]) - FPS) > 0.3: errs.append(f"not_{FPS}fps")
if v["codec_name"] != "h264": errs.append("not_h264")
if not a or a["codec_name"] != "aac" or int(a["sample_rate"]) != 48000: errs.append("audio_not_aac_48k")
if dur >= 125: errs.append("over_125s")      # owner 24/12/2026: up to 2 minutes if the explanation needs it (was 59 s)
if not Q2 and int(v.get("bit_rate") or 0) > 5_000_000: errs.append("video_bitrate_over_5mbps")
if Q2:
    if int(v.get("bit_rate") or 0) > 13_500_000: errs.append("video_bitrate_over_13.5mbps")
    if os.path.getsize(final) > 94.5e6: errs.append("file_over_94MB(Make and GitHub limit 100MB)")
    import dynamics
    _dy = dynamics.measure(final); notes.append({"dynamics": {k: _dy[k] for k in ("motion_mean", "calm_share", "calm_max_s", "events_per_10s", "event_gap_max_s", "kbps")}})
    errs += [f"dynamics:{f}" for f in _dy["fails"]]
if dur < tm["total"] - 0.05: errs.append("picture_shorter_than_narration")
if a and abs(float(a.get("duration", dur)) - float(v.get("duration", dur))) > 0.15: errs.append("audio_video_length_mismatch")
lo = run("ffmpeg", "-hide_banner", "-i", final, "-af", "ebur128=peak=true", "-f", "null", "-").stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", lo)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", lo)[-1])
if not -15.0 <= I <= -13.0: errs.append(f"loudness_{I}")
if TP > -0.9: errs.append(f"true_peak_{TP}")
mr = f"{OUT}/mix_report.json"
margin = json.load(open(mr))["smallest_voice_margin_db"] if os.path.exists(mr) else None
if margin is None or margin < 6: errs.append(f"voice_margin_{margin}")
# owner 22/12/2026: "más lento y que se entienda bien… una voz más limpia" (new videos from xr061)
_n = int(re.sub(r"\D", "", VID.split("-")[0]) or 0) if VID.startswith("xr") else 0
if _n >= 61:
    _scr = json.load(open(f"{V}/script.json")); _words = sum(len(s["words"]) for s in tm["sentences"]); _wpm = _words / max(1e-6, tm["total"]) * 60
    if _wpm > 155: errs.append(f"voice_too_fast_{_wpm:.0f}wpm(max 155)")
    if float(_scr.get("tempo") or 1.0) > 1.0: errs.append("voice_tempo_above_1")
    if margin is not None and margin < 10: errs.append(f"voice_not_clear_margin_{margin}(min 10 dB)")
    # protocolo maestro (owner 22/12/2026): shot sheets + scene/frame audits, frame audit of the exported file, 10-reviewer gate
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import shotplan, frame_audit, director
    errs += [f"director:{e}" for e in director.check(VID)]
    # owner 24/12/2026: production is HyperFrames again. The Blender protocol (shot sheets, scene audits, 1000-point review)
    # only binds videos made of Blender shots; HyperFrames videos keep every other gate + the CRAFT section 10 reviewer.
    BL = shotplan.is_blender(VID)
    if BL: errs.append("blender_video_rejected_by_owner_24/12(remake it in HyperFrames)")
    errs += [f"footage:{e}" for e in shotplan.footage_check(VID)]
    _sh = json.load(open(f"{V}/hyperframes/shots.json")) if os.path.exists(f"{V}/hyperframes/shots.json") else []
    _cuts = [s["start"] for s in _sh]
    # planned transitions declared per shot ("transition": seconds of dissolve, or the brand sting clip's length)
    _win = [(s["start"], s["start"] + float(s["transition"])) for s in _sh if s.get("transition")]
    _fa = frame_audit.audit(final, _cuts, _win); errs += [f"frames:{e}" for e in _fa["fails"]]
fz = run("ffmpeg", "-hide_banner", "-i", final, "-vf", "freezedetect=n=0.0015:d=0.6,blackdetect=d=0.05:pix_th=0.06", "-an", "-f", "null", "-").stderr
_fz = [x for x in re.findall(r"freeze_start: ([\d.]+)", fz) if not (MIRROR and float(x) >= VOTE_T - 0.05)]
_bk = [x for x in re.findall(r"black_start:([\d.]+)", fz) if not (MIRROR and float(x) >= VOTE_T - 0.05)]
if _fz: errs.append("frozen_picture_" + ",".join(_fz)[:60])
if _bk: errs.append("black_frames_" + ",".join(_bk)[:60])
# ---- START / END / CUTS (owner 21/11/2026: nothing may sound or look cut, at the start, at the end or in between) ----
import numpy as np, soundfile as sf
last_txt = TAG.sub(" ", script["sentences"][-1][0]).strip()
if not re.search(r"[.!?][\"')]*$", last_txt) or re.search(r"(\.\.\.|…)$", last_txt): errs.append(f"ending_sentence_incomplete:{last_txt[-30:]}")
first_w, last_w = tm["sentences"][0]["words"][0], tm["sentences"][-1]["words"][-1]
if first_w["s"] > 0.25: errs.append(f"voice_starts_late_{first_w['s']}")
tail = dur - last_w["e"]
if tail < 0.7: errs.append(f"ends_{tail:.2f}s_after_last_word_(min_0.7)")
if tail > (6.0 if MIRROR else 3.0): errs.append(f"dead_air_{tail:.2f}s_after_last_word")
vst = next(s for s in pr["streams"] if s["codec_type"] == "video"); ast = next((s for s in pr["streams"] if s["codec_type"] == "audio"), {})
if abs(float(vst.get("start_time", 0)) - float(ast.get("start_time", 0))) > 0.02: errs.append(f"audio_video_offset_{float(vst.get('start_time', 0)) - float(ast.get('start_time', 0)):.3f}s")
wav = f"{OUT}/_qa_audio.wav"; run("ffmpeg", "-y", "-loglevel", "error", "-i", final, "-vn", "-ac", "1", "-ar", "48000", wav)
x, sr = sf.read(wav); os.remove(wav)
db = lambda a: 20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9)
if db(x[-int(0.15 * sr):]) > -35: errs.append(f"audio_ends_abruptly_{db(x[-int(0.15 * sr):]):.0f}dB_in_last_150ms")
if np.max(np.abs(x[:int(0.004 * sr)])) > 0.05: errs.append("click_at_start")
d = np.abs(np.diff(x)); env = np.convolve(np.abs(x), np.ones(480) / 480, mode="same")[1:] + 1e-4
clicks = np.where((d > 0.3) & (d > 25 * env))[0]
if len(clicks): errs.append("audio_clicks_at_" + ",".join(f"{c / sr:.2f}" for c in clicks[:6]))
# the narration itself: every word audible, the take not truncated (voice.wav = the ElevenLabs take, as placed)
vw, vsr = sf.read(f"{OUT}/voice.wav"); vw = vw.mean(axis=1) if vw.ndim > 1 else vw
for s_ in tm["sentences"]:
    for w in s_["words"]:
        seg = vw[int(w["s"] * vsr):int(max(w["e"], w["s"] + 0.06) * vsr)]
        if len(seg) and db(seg) < -45: errs.append(f"word_silent_in_take:{w['w']}@{w['s']:.2f}"); break
if db(vw[-int(0.03 * vsr):]) > -40: errs.append("voice_take_ends_inside_sound(truncated)")
# every splice of the take (voice.py cuts it between sentences to add pauses) must fall where the voice is already silent
for b in tm.get("seams", []):
    if db(vw[max(0, int((b - 0.012) * vsr)):int((b - 0.002) * vsr)]) > -38: errs.append(f"voice_cut_inside_sound@{b:.2f}")
if "seams" not in tm and str(tm.get("engine", "")).startswith("elevenlabs"): errs.append("timing_without_seams_rerun_voice_py")
# ---- PICTURE: frame-by-frame composition audit written by the cartoon engine ----
import glob
fq = []
for p in sorted(glob.glob(f"{OUT}/shots/*.qa.json")): fq += [dict(q, shot=json.load(open(p))["shot"]) for q in json.load(open(p))["frames"]]
shot_ids = [s["id"] for s in json.load(open(f"{OUT}/shots.json"))]
missing = [s for s in shot_ids if not os.path.exists(f"{OUT}/shots/{s}.qa.json")] if STYLE == "cartoon" else []
# hyperframes: there is no 3D camera/face audit; the visual sign-off (qa_sheet + qa_mid, a fresh reviewer) covers it
if missing: errs.append("frame_audit_missing_for_" + ",".join(missing))
def runs(flags, n):  # first time of any run of >= n consecutive True
    k = 0
    for q, fl in flags:
        k = k + 1 if fl else 0
        if k == n: return q["t"]
    return None
fq.sort(key=lambda q: q["t"])
by_shot = {}
for q in fq: by_shot.setdefault(q["shot"], []).append(q)
for sid, Q in by_shot.items():
    ids = {h["id"] for q in Q for h in q["heads"]}
    for i in ids:
        hs = [(q, next((h for h in q["heads"] if h["id"] == i), None)) for q in Q]
        t = runs([(q, h is not None and not h.get("edgeOk") and 0.12 < h["vis"] < 0.9) for q, h in hs], 4)
        if t is not None: errs.append(f"face_cut_by_frame_edge:{sid}:{i}@{t:.2f}")
        t = runs([(q, h is not None and h.get("cap", 0) > 0.2) for q, h in hs], 3)
        if t is not None: errs.append(f"caption_over_face:{sid}:{i}@{t:.2f}")
        t = runs([(q, h is not None and h.get("title", 0) > 0.2) for q, h in hs], 3)
        if t is not None: errs.append(f"title_over_face:{sid}:{i}@{t:.2f}")
        t = runs([(q, h is not None and h.get("main") and h.get("occ")) for q, h in hs], 6)
        if t is not None: errs.append(f"main_character_hidden:{sid}:{i}@{t:.2f}")
    vis_frames = [q for q in Q if any(h["vis"] >= 0.9 for h in q["heads"])]
    if vis_frames and sum(max(h["h"] for h in q["heads"] if h["vis"] >= 0.9) < 85 for q in vis_frames) > 0.6 * len(vis_frames):
        errs.append(f"characters_too_small:{sid}")
    t = runs([(q, q["near"] > 0.04) for q in Q], 2)
    if t is not None: errs.append(f"camera_inside_object:{sid}@{t:.2f}")
    t = runs([(q, q["void"] > 0.01 and not q.get("exterior")) for q in Q], 2)
    if t is not None: errs.append(f"camera_outside_set_or_hole:{sid}@{t:.2f}")
    for a, b in zip(Q, Q[1:]):
        step = sum((u - v) ** 2 for u, v in zip(a["cam"], b["cam"])) ** 0.5
        if step > 0.6: errs.append(f"camera_jump_inside_shot:{sid}@{b['t']:.2f}"); break
# ---- TEXT: captions (same chunking as the engine) + spelling ----
chunks = []
for s in tm["sentences"]:
    cur = []
    def flush():
        global cur
        if cur: chunks.append(cur); cur = []
    for w in s["words"]:
        if cur and len(re.sub(r"[.,!?…]", "", " ".join(x["w"] for x in cur) + " " + w["w"])) > 12: flush()
        cur.append(w)
        if len(cur) >= 3 or re.search(r"[,.!?]$", w["w"]): flush()
    flush()
for c in chunks:
    txt = re.sub(r"[.,!?…:]", "", " ".join(w["w"] for w in c))
    if len(c) > 3 or len(txt.replace(" ", "")) > 14: errs.append(f"caption_too_long:{txt}")
if [w["w"] for c in chunks for w in c] != words_tm: errs.append("captions_do_not_cover_all_words")
from spellchecker import SpellChecker
sp = SpellChecker(); ok = {w.lower() for w in meta.get("qa_words_ok", [])} | {"x-ray", "xray", "storiesxray", "everydayxray", "youtube", "shorts", "stories"}
texts = {"script": " ".join(TAG.sub(" ", s[0]) for s in script["sentences"] if not (len(s) > 3 and s[3] == "drop")), "title": meta.get("title", ""), "description": re.sub(r"https?://\S+", " ", meta.get("description", "")),
         "caption_instagram": meta.get("caption_instagram", ""), "pinned_comment": meta.get("pinned_comment", "")}
for k, t in texts.items():
    t = re.sub(r"#\w+", " ", t)
    toks = [w.lower() for w in re.findall(r"[A-Za-z][A-Za-z'’-]*", t) if not re.match(r"^[A-Z]{2,}$", w) or len(w) > 4]
    toks = [re.sub(r"(n['’]t|['’](s|re|ve|ll|d|m))$", "", w).strip("'’-") for w in toks]
    toks = [p for w in toks for p in w.split("-") if p]
    bad = sorted({w for w in sp.unknown([w for w in toks if w and w not in ok and not w.startswith("#")]) if w not in ok})
    if bad: errs.append(f"spelling_{k}:" + ",".join(bad[:12]))
# ---- sheets for the visual sign-off ----
run("ffmpeg", "-y", "-loglevel", "error", "-i", final, "-vf", "fps=2,scale=216:384,tile=10x" + str(math.ceil(dur * 2 / 10)), "-frames:v", "1", "-q:v", "3", f"{OUT}/qa_sheet.jpg")
shots = json.load(open(f"{OUT}/shots.json")); files = []
for s in shots:
    f = f"{OUT}/review/qa_{s['id']}.jpg"; os.makedirs(f"{OUT}/review", exist_ok=True)
    run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{(s['start'] + s['end']) / 2:.2f}", "-i", final, "-frames:v", "1", "-vf", "scale=540:960", "-q:v", "3", f); files.append(f)
cols = 4; rows = math.ceil(len(files) / cols)
inp = sum([["-i", f] for f in files], [])
lay = "|".join(f"{(i % cols) * 540}_{(i // cols) * 960}" for i in range(len(files)))
run("ffmpeg", "-y", "-loglevel", "error", *inp, "-filter_complex", "".join(f"[{i}]" for i in range(len(files))) + f"xstack=inputs={len(files)}:layout={lay}:fill=black", "-q:v", "3", f"{OUT}/qa_mid.jpg")
old = json.load(open(f"{OUT}/qa_report.json")) if os.path.exists(f"{OUT}/qa_report.json") else {}
vis = old.get("visual") if (old.get("visual") or {}).get("sha256") == sha else None
# The owner may accept named shortfalls of ONE video (videos/<id>/owner_ok.json: his words, date, exact codes). Scores stay as they are, everything else still blocks.
_ok = f"{ROOT}/videos/{VID}/owner_ok.json"; accepted = []
if os.path.exists(_ok):
    _w = json.load(open(_ok)); accepted = [e for e in errs if e in _w.get("codes", [])] if _w.get("quote") and _w.get("sha256") == sha else []
    errs = [e for e in errs if e not in accepted]
    if accepted: print("ACCEPTED BY THE OWNER", _w.get("date"), accepted)
rep = {"id": VID, "sha256": sha, "duration": round(dur, 3), "loudness": I, "true_peak": TP, "voice_margin_db": margin, "voice": tm.get("voice_name"),
       "errors": errs, "accepted_by_owner": accepted, "visual": vis, "pass": not errs and bool(vis)}
json.dump(rep, open(f"{OUT}/qa_report.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: rep[k] for k in ("duration", "loudness", "true_peak", "voice_margin_db", "voice")}))
print("ERRORS:", errs if errs else "none")
print("visual sign-off:", "OK" if vis else f"PENDING -> look at {OUT}/qa_sheet.jpg and qa_mid.jpg, then: python tools/qa.py {VID} --visual-ok \"...\"")
print("Claude cannot hear audio: the audio checks are measurements (engine, timings, loudness, peak, voice margin), not listening.")
sys.exit(0 if rep["pass"] else 2)
