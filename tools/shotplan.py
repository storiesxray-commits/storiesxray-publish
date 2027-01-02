"""Shot plan gate (owner 22/12/2026, protocolo maestro §4, §19, §27): no shot exists without a technical sheet, and every
animated Blender shot must have passed the scene auditor (tools/blend_audit.py) and the frame auditor (tools/frame_audit.py).

  python3 tools/shotplan.py template <id>     # writes videos/<id>/shotplan.json from hyperframes/shots.json + timing
  python3 tools/shotplan.py check <id>        # exit 2 on any missing field, gap, or audit not passed
  python3 tools/shotplan.py audit <id>        # runs blend_audit + frame_audit for every animated shot and stores the reports

shotplan.json: {"shots": [{"id","start","end","narration","objective","protagonist","source": "anim:<module>:<shot>" | "still:<png>",
  "fps","focus": [objects], "camera": {"start","end","lens","fstop","move"}, "light","materials","sound","transition_in","transition_out",
  "risks","approval", "motion": {...} (from xr065, see tools/motion_audit.py), "frames_used": [first, last] (optional: the frames the edit shows; cuts and dissolves trim clip ends)}]}
"""
import sys, os, re, json, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import motion_audit
REQ = ["id", "start", "end", "narration", "objective", "protagonist", "source", "camera", "light", "materials", "sound", "transition_in", "transition_out", "risks", "approval"]
CAM = ["start", "end", "lens", "fstop", "move"]

def is_blender(vid):
    """meta.json experiment.blender true, or any animated Blender shot in the plan"""
    mp, sp = f"{ROOT}/videos/{vid}/meta.json", f"{ROOT}/videos/{vid}/shotplan.json"
    if os.path.exists(mp) and (json.load(open(mp)).get("experiment") or {}).get("blender"): return True
    return os.path.exists(sp) and any(str(s.get("source", "")).startswith("anim:") for s in json.load(open(sp))["shots"])

def footage_check(vid):
    """licensed footage (topics/REALISMO.md): every clip declared, with licence and page, and a clean tool report"""
    v = f"{ROOT}/videos/{vid}"; fp = f"{v}/footage.json"; e = []
    if not os.path.exists(fp): return ["footage.json_missing"] if (json.load(open(f"{v}/meta.json")).get("experiment") or {}).get("footage") else []
    for c in json.load(open(fp)).get("clips", []):
        i = c.get("name", "?")
        for k in ("name", "page", "author", "license", "downloaded", "shows", "used_for"):
            if not str(c.get(k) or "").strip(): e.append(f"{i}:{k}_missing")
        if not str(c.get("page", "")).startswith("https://"): e.append(f"{i}:page_not_https")
        for w in c.get("warnings") or []:
            if w.split(":")[0] in ("soft_source", "short_source") or (c.get("xray") and w.split(":")[0] in ("body_lost", "body_jump", "object_lost", "object_cut")): e.append(f"{i}:{w.split(':')[0]}")
    mx = json.load(open(fp)).get("mix") or {}
    try: r, g, o = (float(mx[k]) for k in ("real", "augmented", "ours"))
    except (KeyError, TypeError, ValueError): e.append("mix_missing(real, augmented, ours in % of screen time)")
    else:
        if abs(r + g + o - 100) > 1: e.append("mix_does_not_add_to_100")
        import story
        if r > story.MAX_PLAIN + .05: e.append(f"too_much_plain_footage_{r:.0f}%(max {story.MAX_PLAIN:.0f})")
        if story.applies(vid):   # owner 25/12/2026 10:25: only plain footage is limited; a take with our X-ray is not plain
            if r + g <= 0: e.append("no_bank_footage(there is always some)")
            S = (story.load(vid, "treatment.json") or {}).get("shots") or []
            if S and abs(story.plain(S) - r) > 2: e.append(f"mix_says_{r:.0f}%_plain_but_the_shots_add_up_to_{story.plain(S):.0f}%")
    n = len({c.get("page") for c in json.load(open(fp)).get("clips", [])})
    if n < len(json.load(open(fp)).get("clips", [])): e.append("same_source_used_twice")
    used = {c["page"]: d for d in os.listdir(f"{ROOT}/videos") if d != vid and os.path.exists(f"{ROOT}/videos/{d}/footage.json") for c in json.load(open(f"{ROOT}/videos/{d}/footage.json")).get("clips", [])}
    e += [f"{c['name']}:already_used_in_{used[c['page']]}" for c in json.load(open(fp)).get("clips", []) if c.get("page") in used]
    m = re.match(r"xr(\d+)", vid)
    if m and int(m.group(1)) >= 65: e += rights_check(json.load(open(fp)), json.load(open(f"{v}/meta.json")).get("description", ""))
    return e

# Monetization shield (owner 24/12/2026, topics/REALISMO.md "Licencia y monetización"), from xr065
BANKS = {"freestockfootagearchive.com": "Free Stock Footage Archive", "mixkit.co": "Mixkit", "coverr.co": "Coverr", "pexels.com": "Pexels", "dareful.com": "Dareful", "nasa.gov": "NASA", "cdc.gov": "CDC", "archive.org": "Internet Archive", "vecteezy.com": "Vecteezy", "videezy.com": "Videezy"}
def rights_check(foot, desc):
    """own work >= 50 % of screen time (story.MIN_OURS); only known banks; licence usable on a monetised channel; the description names each bank and what we made"""
    import story
    e = []; low = desc.lower(); mx = foot.get("mix") or {}
    try:
        if float(mx["ours"]) < story.MIN_OURS - .05: e.append(f"own_work_{float(mx['ours']):.0f}%(min {story.MIN_OURS:.0f} fully ours)")
    except (KeyError, TypeError, ValueError): pass      # mix_missing is already reported
    for c in foot.get("clips", []):
        i = c.get("name", "?"); host = (re.match(r"https://([^/]+)", str(c.get("page", ""))) or [0, ""])[1].lower(); lic = str(c.get("license", ""))
        bank = next((n for h, n in BANKS.items() if host == h or host.endswith("." + h)), None)
        if not bank: e.append(f"{i}:unknown_bank_{host}"); continue
        if bank.lower() not in low: e.append(f"description_does_not_name_{bank}")
        if re.search(r"restricted|personal use only|non.?commercial|no.?deriv|editorial|\bCC[ -]BY-(NC|ND|SA)", lic, re.I): e.append(f"{i}:licence_not_usable")
        if re.search(r"\bCC[ -]BY\b|attribution required", lic, re.I) and (str(c.get("author", "")).lower() not in low or c.get("page", "") not in desc): e.append(f"{i}:cc_by_needs_author_and_link_in_description")
    if foot.get("clips") and not re.search(r"\b(we|our|ours|us)\b[^\n]*\b(made|built|drew|wrote|animated|animation|x-ray|script)|\b(made|built|drawn|written|animated)\b[^\n]*\b(we|our|ours|us|this channel|for this video)\b", low): e.append("description_does_not_say_what_we_made")
    return sorted(set(e))

def motion_gate(vid):
    """body motion + physics gate (owner 24/12/2026): every Blender Short from xr065"""
    m = re.match(r"xr(\d+)", vid); return bool(m) and int(m.group(1)) >= 65

def paths(vid): return f"{ROOT}/videos/{vid}/shotplan.json", f"{ROOT}/out/{vid}/audit"

def template(vid):
    sh = json.load(open(f"{ROOT}/videos/{vid}/hyperframes/shots.json")); tm = json.load(open(f"{ROOT}/out/{vid}/timing.json"))
    words = [(w["s"], w["w"]) for s in tm["sentences"] for w in s["words"]]; out = []
    for i, s in enumerate(sh):
        e = sh[i + 1]["start"] if i + 1 < len(sh) else tm["total"]
        out.append({"id": s["id"], "start": s["start"], "end": round(e, 3), "narration": " ".join(w for t, w in words if s["start"] <= t < e),
                    "objective": "", "protagonist": "", "source": "anim:<module>:<shot>", "fps": 30, "focus": [],
                    "motion": {"actors": [], "bodies": [], "action": "", "physics": "", "unit_m": 1.0, "fall": [], "contact": [], "feet": []},
                    "camera": {k: "" for k in CAM}, "light": "", "materials": "", "sound": "", "transition_in": "", "transition_out": "", "risks": "", "approval": ""})
    p, _ = paths(vid); json.dump({"shots": out}, open(p, "w"), indent=1, ensure_ascii=False); print("wrote", p)

def check(vid):
    p, ad = paths(vid); errs = []
    if not os.path.exists(p): return ["shotplan_missing (python tools/shotplan.py template <id>)"]
    shots = json.load(open(p))["shots"]; tm = json.load(open(f"{ROOT}/out/{vid}/timing.json"))
    for s in shots:
        for k in REQ:
            if s.get(k) in (None, "", [], {}) or (isinstance(s.get(k), str) and "<" in s[k]): errs.append(f"{s.get('id')}:{k}_missing")
        for k in CAM:
            if not str((s.get("camera") or {}).get(k, "")).strip(): errs.append(f"{s.get('id')}:camera.{k}_missing")
        src = s.get("source", "")
        mg = motion_gate(vid)
        if mg and src.startswith("still:"): errs.append(f"{s.get('id')}:still_plate_not_allowed (every shot is animated)")
        if src.startswith("anim:"):
            if mg: errs += motion_audit.declared(s)
            for kind in ("blend", "frames") + (("motion",) if mg else ()):
                f = f"{ad}/{s['id']}_{kind}.json"
                if not os.path.exists(f): errs.append(f"{s['id']}:{kind}_audit_missing"); continue
                r = json.load(open(f))
                if r.get("fails"): errs.append(f"{s['id']}:{kind}_audit_failed: {r['fails'][0]}")
    ts = sorted((float(s["start"]), float(s["end"])) for s in shots if "start" in s and "end" in s)
    for (a0, a1), (b0, b1) in zip(ts, ts[1:]):
        if b0 - a1 > 0.05: errs.append(f"gap_between_shots {a1:.2f}-{b0:.2f}s")
    if ts and (ts[0][0] > 0.01 or ts[-1][1] < tm["total"] - 0.05): errs.append("shots_do_not_cover_the_narration")
    anim = sum(s.get("source", "").startswith("anim:") for s in shots)
    if shots and anim / len(shots) < 0.6: errs.append(f"only_{anim}_of_{len(shots)}_shots_are_real_animation (min 60 %)")
    return errs

def audit(vid):
    p, ad = paths(vid); os.makedirs(ad, exist_ok=True)
    for s in json.load(open(p))["shots"]:
        if not s.get("source", "").startswith("anim:"): continue
        _, mod, shot = s["source"].split(":"); secs = float(s["end"]) - float(s["start"]); fps = int(s.get("fps", 30))
        subprocess.run([sys.executable, f"{ROOT}/tools/blend_audit.py", f"{mod}:{shot}", "--fps", str(fps), "--secs", f"{secs:.3f}",
                        "--focus", ",".join(s.get("focus", [])), "--json", f"{ad}/{s['id']}_blend.json"], cwd=ROOT)
        if motion_gate(vid) or s.get("motion"):
            subprocess.run([sys.executable, f"{ROOT}/tools/motion_audit.py", f"{mod}:{shot}", "--fps", str(fps), "--secs", f"{secs:.3f}",
                            "--motion", json.dumps(s.get("motion") or {}), "--json", f"{ad}/{s['id']}_motion.json"], cwd=ROOT)
        frames = s.get("frames_dir") or f"{ROOT}/out/anim/{s['id']}"
        if os.path.isdir(frames) and s.get("frames_used"):   # audit only the frames the edit shows (cuts / dissolves trim the clip ends)
            a_, b_ = s["frames_used"]; tmp = f"{ad}/_used_{s['id']}"; subprocess.run(["rm", "-rf", tmp]); os.makedirs(tmp)
            for i in range(a_, b_ + 1):
                src = f"{frames}/{i:04d}.png"
                if os.path.exists(src): os.symlink(src, f"{tmp}/{i:04d}.png")
            frames = tmp
        if os.path.isdir(frames): subprocess.run([sys.executable, f"{ROOT}/tools/frame_audit.py", frames, "--json", f"{ad}/{s['id']}_frames.json"], cwd=ROOT)

if __name__ == "__main__":
    cmd, vid = sys.argv[1], sys.argv[2]
    if cmd == "template": template(vid)
    elif cmd == "audit": audit(vid)
    else:
        e = check(vid); print("\n".join(e) if e else "PASS"); sys.exit(2 if e else 0)
