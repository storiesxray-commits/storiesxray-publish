"""Director gate (owner 24/12/2026: "una inteligencia... que antes de desarrollar el video vea bien cómo lo podemos desarrollar de la mejor manera").
An independent agent, with fresh eyes, decides the form of the video BEFORE production. Automatic: nobody is asked to confirm.
  python3 tools/director.py prompt <id>    # brief for the agent (tools/director_prompt.md filled in)
  python3 tools/director.py check  <id>    # exit 2 until videos/<id>/treatment.json is complete and coherent (also part of qa.py from xr061)"""
import json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KEYS = ["stops_scroll", "clarity", "curiosity_to_the_end", "explains_the_science", "feasible_perfectly", "originality_vs_last_5"]
SUBJ = ["body", "object", "place", "social", "number", "invisible"]

def total(vid):
    for p in (f"{ROOT}/out/{vid}/timing.json",):
        if os.path.exists(p): return float(json.load(open(p))["total"])

def num(vid):
    m = re.match(r"xr(\d+)", vid); return int(m.group(1)) if m else 0

def words(s): return {w for w in re.findall(r"[a-z0-9]+", str(s).lower()) if w not in ("a", "an", "the", "of", "in", "on", "and", "with", "that", "to")}

def same(a, b):
    a, b = words(a), words(b); return bool(a and b) and len(a & b) / min(len(a), len(b)) >= .67

def devices_check(vid, d):
    """never the same way of explaining (owner 25/12/2026). Compares names only: the independent reviewer still judges the pictures"""
    D = d.get("devices") or []; e = []; ids = {s.get("id") for s in d.get("shots") or []}
    if len(D) < 3: e.append("fewer_than_3_devices")
    for i, x in enumerate(D):
        n = x.get("device") or f"device_{i}"
        for k in ("idea", "kind", "device", "why_best"):
            if len(str(x.get(k) or "")) < 4: e.append(f"{n}:{k}_missing")
        if len(x.get("rejected") or []) < 2: e.append(f"{n}:needs_2_rejected_alternatives")
        if x.get("shot") not in ids: e.append(f"{n}:shot_not_in_the_list")
        if any(same(n, y.get("device")) for y in D[:i]): e.append(f"{n}:repeated_inside_the_video")
    prev = sorted((v for v in os.listdir(f"{ROOT}/videos") if 0 < num(v) < num(vid)), key=num)[-8:]
    for v in prev:
        p = f"{ROOT}/videos/{v}/treatment.json"
        if not os.path.exists(p): continue
        for y in json.load(open(p)).get("devices") or []:
            e += [f"{x.get('device')}:already_used_in_{v}" for x in D if same(x.get("device"), y.get("device"))]
    return e

def check(vid):
    p = f"{ROOT}/videos/{vid}/treatment.json"
    if not os.path.exists(p): return ["treatment_missing(run the director agent: python3 tools/director.py prompt <id>)"]
    d = json.load(open(p)); e = [f"{k}_missing" for k in ("about", "why_this_form", "chosen") if len(str(d.get(k) or "")) < 3]
    if d.get("subject") not in SUBJ: e.append("subject_invalid")
    T = d.get("treatments") or []
    if len(T) < 3: e.append("fewer_than_3_treatments")
    sc = {}
    for t in T:
        s = t.get("scores") or {}
        if any(not isinstance(s.get(k), (int, float)) for k in KEYS): e.append(f"{t.get('name')}:scores_incomplete"); continue
        sc[t.get("name")] = sum(s[k] for k in KEYS)
        if t.get("name") == d.get("chosen"):
            if s["feasible_perfectly"] < 7: e.append("chosen_not_feasible")
            if s["stops_scroll"] < 8: e.append("chosen_does_not_stop_the_scroll")
    if d.get("chosen") not in sc: e.append("chosen_is_not_one_of_the_treatments")
    elif sc[d["chosen"]] < max(sc.values()): e.append("a_better_scored_treatment_was_not_chosen")
    if len(d.get("attacks") or []) < 3 or any(not a.get("fix") for a in d.get("attacks") or []): e.append("needs_3_attacks_with_fix")
    S = d.get("shots") or []; sec = dict(real=0.0, augmented=0.0, ours=0.0)
    if not S: return e + ["shots_missing"]
    for s in S:
        i = s.get("id"); L = float(s.get("t1", 0)) - float(s.get("t0", 0))
        for k in ("see", "sound", "music", "transition"):
            if not str(s.get(k) or "").strip(): e.append(f"{i}:{k}_missing")
        if s.get("kind") not in sec: e.append(f"{i}:kind_invalid"); continue
        sec[s["kind"]] += L
        if s["kind"] != "ours" and (not s.get("search") or not s.get("fallback")): e.append(f"{i}:search_or_fallback_missing")
        if L <= 0 or L > 12: e.append(f"{i}:length_{L:.1f}s(0-12)")   # long continuous takes are welcome (one film, 25/12/2026)
    if int("".join(c for c in vid[2:5] if c.isdigit()) or 0) >= 70:   # one film, not stock clips in a row (owner 25/12/2026)
        sp = d.get("spine") or {}
        for k in ("person", "place", "series", "thread"):
            if len(str(sp.get(k) or "")) < 3: e.append(f"spine_{k}_missing")
        import joins
        for s in S[1:]:
            j = s.get("join") or {}
            if j.get("link") not in joins.LINKS or len(str(j.get("carries") or "")) < 8: e.append(f"{s.get('id')}:join_missing(link + what survives the cut)")
        if sum((s.get("join") or {}).get("link") == "contrast" for s in S) > joins.MAX_BREAKS: e.append("too_many_hard_breaks")
    if num(vid) >= 73: e += devices_check(vid, d)
    import creative
    if num(vid) >= creative.FROM: e += creative.check(vid, d)   # creative + virality directors (owner 25/12/2026)
    import variety
    e += variety.check(vid)   # the script never follows the same skeleton as the last ones (owner 2/1/2027, from xr083)
    for a, b in zip(S, S[1:]):
        if abs(float(b["t0"]) - float(a["t1"])) > .05: e.append(f"gap_or_overlap_at_{a['t1']}")
    if float(S[0]["t0"]) > .01: e.append("does_not_start_at_0")
    if float(S[0]["t1"]) > 2.6: e.append("first_shot_longer_than_2.6s")
    tt = total(vid)
    if tt and float(S[-1]["t1"]) < tt - .1: e.append("shots_end_before_the_narration")
    al = sum(sec.values()); r = 100 * sec["real"] / al
    import story
    if not story.applies(vid) and r > story.MAX_PLAIN + .05: e.append(f"too_much_plain_footage_{r:.0f}%(max {story.MAX_PLAIN:.0f})")
    if story.applies(vid): e += story.plan(vid, d)   # plain bank footage max 26 %, one idea that grows, every shot with a reason (owner 25/12/2026)
    elif sec["real"] + sec["augmented"] <= 0: e.append("no_real_scene")
    return e

if __name__ == "__main__":
    cmd, vid = sys.argv[1:3]
    if cmd == "prompt": print(open(f"{ROOT}/tools/director_prompt.md").read().replace("{ID}", vid))
    else: e = check(vid); print("\n".join(e) if e else "PASS"); sys.exit(2 if e else 0)
