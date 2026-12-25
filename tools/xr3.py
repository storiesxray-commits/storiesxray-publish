"""System 3.0 per-video gate (owner 13/12/2026): Anti-Swipe, Hyperretention and claim-level fact-checking.
Spec: topics/SYSTEM_3.md. Every new video (id >= XR3_FROM) needs videos/<id>/xr3.json; qa.py calls check() and any
error becomes a qa error -> handoff.py puts the video on hold.

  python tools/xr3.py template <id>   # writes videos/<id>/xr3.json skeleton from script.json + meta.json (fill it in)
  python tools/xr3.py check <id>      # prints errors / warnings, exit 0 only when it passes

What is checked automatically (the rest is editorial judgment that must be written down so it can be audited):
  HOOK LAB      >= 20 hooks, >= 8 different architectures, no near-duplicate hooks, chosen hook = 1st spoken line
  FIRST FRAME   6 components (visual, verbal, audio, emotional, cognitive, motion), no banned openings
  WINDOWS       0-0.3 / 0.3-1 / 1-2 / 2-3 / 3-5 s described; first concrete reward <= 5 s
  LOOPS         1 macroloop closed in the last 35 %, >= 2 microloops, every loop opened and closed in order,
                <= 3 open at once, each loop with promise + reward
  CLAIMS        every number / study / factual line of the script maps to a claim; each claim has a source URL that is
                in meta.json sources, an epistemic class, status verified; the hook meets the same standard
  SECONDS       segments cover 0..duration with no gap, none longer than 3.5 s, each gives info, emotion or curiosity
  ANTI-FATIGUE  banned empty-suspense phrases; opening architecture differs from the previous 2 videos with xr3.json
  SCORE 3.0     weights respected, penalties listed, total >= 80 (evidence is a hard requirement, not points)
  RED TEAM      8 roles, each with a real objection and what was changed
  GATES         the 24 gates of SYSTEM_3 §9 present; critical ones pass"""
import sys, os, json, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XR3_FROM = 52   # cutover: xr052 and later need xr3.json (earlier videos are already in YouTube and are never re-uploaded)
ARCH = ["impossible_claim", "personal_question", "moral_dilemma", "unsettling_reveal", "scientific_contradiction", "true_story",
        "impossible_scenario", "existential_question", "extraordinary_number", "instant_experiment", "visual_demo", "emotional_inversion",
        "perspective_shift", "contextual_warning", "paradox", "documented_mystery", "historical_reveal", "childhood_identification",
        "future_anticipation", "extreme_comparison", "documented_business_secret", "known_brand_question", "unexpected_consequence",
        "hidden_discovery", "inexplicable_everyday", "economic_contradiction", "false_intuition", "surprising_probability", "survival_story",
        "death_question", "sensory_experience", "creepy_phenomenon", "social_dilemma", "alien_perspective", "alternate_world", "scale_shift",
        "famous_person_question", "tech_reveal", "child_question_deep_answer", "humanity_unknown"]
EPI = ["HECHO DEMOSTRADO", "CONSENSO CIENTÍFICO", "TEORÍA CIENTÍFICA", "HIPÓTESIS", "CORRELACIÓN", "CAUSALIDAD", "PREDICCIÓN",
       "EXPERIMENTO MENTAL", "ESCENARIO HIPOTÉTICO", "ESPECULACIÓN", "PREGUNTA FILOSÓFICA", "INCÓGNITA ABIERTA"]
LOOP_TYPES = ["macro", "micro", "conceptual", "visual", "emotional", "consequence", "perspective"]
ROLES = ["antiviral_editor", "scientific_researcher", "antiboredom_editor", "hook_specialist", "clarity_specialist",
         "audiovisual_director", "identity_editor", "originality_editor"]
GATES = ["01_originality", "02_antiboredom", "03_universal_curiosity", "04_first_frame", "05_first_second", "06_immediate_clarity",
         "07_researchable", "08_scientific_verification", "09_hook_matches_evidence", "10_macroloop", "11_microloops", "12_second_by_second",
         "13_no_redundancy", "14_explanation_clarity", "15_educational_depth", "16_payoff", "17_audiovisual", "18_sound", "19_sync",
         "20_visual_originality", "21_rights", "22_technical", "23_identity", "24_final_editorial"]
CRITICAL = {"01_originality", "04_first_frame", "05_first_second", "08_scientific_verification", "09_hook_matches_evidence",
            "10_macroloop", "12_second_by_second", "16_payoff", "19_sync", "21_rights", "22_technical", "23_identity"}
WEIGHTS = {"first_second_visual": 15, "verbal_hook": 15, "curiosity": 15, "universal_identification": 10, "originality": 10,
           "microhook_capacity": 10, "payoff": 10, "educational_depth": 5, "audiovisual_potential": 5, "emotional_shareable": 5}
BANNED = [r"but that'?s not all", r"wait for it", r"(?<!guesses )what comes next", r"you won'?t believe", r"in today'?s video", r"stay (tuned|till the end)",
          r"keep watching", r"it gets (even )?(crazier|weirder|better)", r"science has the answer", r"and here'?s why", r"let me explain why",
          r"like and subscribe", r"hey guys", r"welcome back"]
TAG = re.compile(r"\[[^\]]*\]")

def vdir(vid):
    c = glob.glob(f"{ROOT}/videos/{vid}*") if not os.path.isdir(f"{ROOT}/videos/{vid}") else [f"{ROOT}/videos/{vid}"]
    c = [p for p in c if os.path.isdir(p)]
    if len(c) != 1: sys.exit(f"cannot resolve video folder for {vid}: {c}")
    return c[0]
def num(vid): m = re.match(r"xr(\d+)", os.path.basename(vid)); return int(m.group(1)) if m else -1
def clean(t): return re.sub(r"\s+", " ", TAG.sub(" ", t)).strip()
def norm(t): return re.sub(r"[^a-z0-9 ]", "", clean(t).lower().replace("’", "'"))
def sim(a, b):
    A, B = set(norm(a).split()), set(norm(b).split())
    return len(A & B) / max(1, len(A | B))
NUM = re.compile(r"(?<![A-Za-z])(\d[\d,.]*\s*(%|percent|x)?|\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|half|double|twice|triple)\b)", re.I)
FACT = re.compile(r"\b(study|studies|scientists?|researchers?|found|measured|proved|percent|MIT|NASA|university|harvard|stanford|journal|data|experiment|years? ago|in \d{4})\b", re.I)

def template(vid):
    d = vdir(vid); s = json.load(open(f"{d}/script.json")); m = json.load(open(f"{d}/meta.json"))
    lines = [clean(x[0]) for x in s["sentences"] if not (len(x) > 3 and x[3] == "drop")]
    dur = (m.get("experiment") or {}).get("duration_s") or 0
    t = {"_doc": "System 3.0 production record, see topics/SYSTEM_3.md. Fill every field honestly; xr3.py check audits it.",
         "idea_id": "", "topic": m.get("title", ""), "central_question": "", "duration_estimated_s": 0, "duration_real_s": dur,
         "hook_lab": {"chosen": lines[0] if lines else "", "why": "", "hooks": [{"text": "", "architecture": ""} for _ in range(20)]},
         "first_frame": {k: "" for k in ("visual", "verbal", "audio", "emotional", "cognitive", "motion")},
         "opening_test": {"candidates": [{"frame0": "", "contradiction_seen": "", "score": None} for _ in range(3)], "chosen": 0, "strongest_later_shot": {"shot": "", "score": None}, "scored_by": "", "why": ""},
         "windows": {"0-0.3": "", "0.3-1": "", "1-2": "", "2-3": "", "3-5": "", "first_reward_s": None},
         "loops": [{"id": "L0", "type": "macro", "question": "", "open_s": 0, "close_s": None, "promise": "", "reward": ""}],
         "claims": [{"id": f"C{i+1}", "line": i, "claim": x, "source_url": "", "evidence": "", "study_type": "", "quality": "",
                     "limitations": "", "interpretation": "", "epistemic": "", "confidence": "", "status": "pending"}
                    for i, x in enumerate(lines) if NUM.search(x) or FACT.search(x)],
         "seconds": [{"t0": 0, "t1": 0, "sees": "", "hears": "", "understands": "", "open_question": "", "new_info": "", "emotion": "",
                      "visual_aid": "", "device": "", "exit_risk": "", "reward": ""}],
         "payoff": {"type": "", "answers_macroloop": "", "text": ""},
         "rewatch": {"used": False, "how": ""}, "share_reason": "",
         "viral_score": {"parts": {k: 0 for k in WEIGHTS}, "penalties": [], "total": 0},
         "red_team": [{"role": r, "objection": "", "change": ""} for r in ROLES],
         "audience_simulation": "editorial simulation only, not real audience data",
         "abandon_risks": [], "gates": {g: "pending" for g in GATES}}
    p = f"{d}/xr3.json"
    if os.path.exists(p): sys.exit(f"{p} exists; not overwriting")
    json.dump(t, open(p, "w"), ensure_ascii=False, indent=1); print("wrote", p)

def check(vid, quiet=False):
    d = vdir(vid); E, W = [], []
    p = f"{d}/xr3.json"
    if not os.path.exists(p): return ["xr3_missing (python tools/xr3.py template <id>)"], W
    x = json.load(open(p)); s = json.load(open(f"{d}/script.json")); m = json.load(open(f"{d}/meta.json"))
    lines = [clean(t[0]) for t in s["sentences"] if not (len(t) > 3 and t[3] == "drop")]   # a dropped line is not in the film (same as qa.py)
    dur = float(x.get("duration_real_s") or (m.get("experiment") or {}).get("duration_s") or 0)
    if dur <= 0: E.append("duration_real_s_missing")
    # HOOK LAB
    hl = x.get("hook_lab", {}); hooks = [h for h in hl.get("hooks", []) if (h.get("text") or "").strip()]
    if len(hooks) < 20: E.append(f"hook_lab_only_{len(hooks)}_hooks(need 20)")
    archs = {h.get("architecture", "") for h in hooks}
    bad_arch = [a for a in archs if a not in ARCH and not str(a).startswith("new:")]
    if bad_arch: E.append("hook_architecture_unknown:" + ",".join(sorted(map(str, bad_arch)))[:120])
    if len(archs) < 8: E.append(f"hook_lab_only_{len(archs)}_architectures(need 8)")
    for i in range(len(hooks)):
        for j in range(i + 1, len(hooks)):
            if sim(hooks[i]["text"], hooks[j]["text"]) >= 0.6: E.append(f"hooks_too_similar:{i}/{j}")
    ch = hl.get("chosen", "")
    if not any(sim(ch, h["text"]) >= 0.8 for h in hooks): E.append("chosen_hook_not_in_lab")
    if lines and sim(ch, lines[0]) < 0.7 and norm(lines[0]) not in norm(ch) and norm(ch) not in norm(lines[0]): E.append("chosen_hook_is_not_the_first_spoken_line")
    if not (hl.get("why") or "").strip(): E.append("hook_why_missing")
    # FIRST FRAME + WINDOWS
    n_ = re.match(r"xr(\d+)", vid)
    if n_ and int(n_[1]) >= 66:   # owner 25/12/2026: the opening must grip MORE than anything else in the video
        ot = x.get("opening_test") or {}; cs = [c for c in ot.get("candidates", []) if (c.get("frame0") or "").strip() and (c.get("contradiction_seen") or "").strip() and isinstance(c.get("score"), (int, float))]
        k = ot.get("chosen"); st = (ot.get("strongest_later_shot") or {}); bs = st.get("score")
        if len(cs) < 3: E.append(f"opening_test_only_{len(cs)}_complete_candidates(need 3)")
        elif not isinstance(k, int) or not 0 <= k < len(cs): E.append("opening_test_no_choice")
        else:
            if cs[k]["score"] < max(c["score"] for c in cs): E.append("opening_is_not_the_best_candidate")
            if cs[k]["score"] < 9: E.append(f"opening_too_weak:{cs[k]['score']}(need 9)")
            if not isinstance(bs, (int, float)) or not (st.get("shot") or "").strip(): E.append("opening_not_compared_with_the_strongest_later_shot")
            elif cs[k]["score"] <= bs: E.append(f"a_later_shot_grips_more_than_the_opening:{bs}>={cs[k]['score']}")
        if not (ot.get("scored_by") or "").strip(): E.append("opening_test_not_scored_by_independent_reviewer")
    ff = x.get("first_frame", {})
    for k in ("visual", "verbal", "audio", "emotional", "cognitive", "motion"):
        if len((ff.get(k) or "").strip()) < 8: E.append(f"first_frame_{k}_missing")
    if re.search(r"\b(logo|black screen|intro|greeting|title card)\b", ff.get("visual", ""), re.I): E.append("first_frame_banned_opening")
    w = x.get("windows", {})
    for k in ("0-0.3", "0.3-1", "1-2", "2-3", "3-5"):
        if len((w.get(k) or "").strip()) < 8: E.append(f"window_{k}_missing")
    fr = w.get("first_reward_s")
    if not isinstance(fr, (int, float)) or fr > 5: E.append("first_reward_after_5s")
    # LOOPS
    L = x.get("loops", []); macro = [l for l in L if l.get("type") == "macro"]
    if len(macro) != 1: E.append("need_exactly_1_macroloop")
    if len([l for l in L if l.get("type") != "macro"]) < 2: E.append("need_>=2_micro_or_other_loops")
    ev = []
    for l in L:
        o, c = l.get("open_s"), l.get("close_s")
        if l.get("type") not in LOOP_TYPES: E.append(f"loop_type:{l.get('id')}")
        if not isinstance(o, (int, float)) or not isinstance(c, (int, float)) or not (0 <= o < c <= dur + 0.05): E.append(f"loop_times:{l.get('id')}"); continue
        for f in ("question", "promise", "reward"):
            if not (l.get(f) or "").strip(): E.append(f"loop_{f}_missing:{l.get('id')}")
        ev += [(o, 1), (c, -1)]
    if macro and isinstance(macro[0].get("close_s"), (int, float)) and dur and macro[0]["close_s"] < dur * 0.65: E.append("macroloop_closes_too_early(<65% of video)")
    op = mx = 0
    for t, k in sorted(ev, key=lambda e: (e[0], e[1])): op += k; mx = max(mx, op)
    if mx > 3: E.append(f"too_many_open_loops_at_once:{mx}")
    # CLAIMS
    srcs = {(s_.get("url") or "").rstrip("/") for s_ in m.get("sources", [])}
    C = x.get("claims", []); covered = set()
    for c in C:
        cid = c.get("id")
        if c.get("epistemic") not in EPI: E.append(f"claim_epistemic:{cid}")
        if c.get("status") != "verified": E.append(f"claim_not_verified:{cid}")
        u = (c.get("source_url") or "").rstrip("/")
        if c.get("epistemic") not in ("EXPERIMENTO MENTAL", "ESCENARIO HIPOTÉTICO", "PREGUNTA FILOSÓFICA"):
            if not u.startswith("http"): E.append(f"claim_without_source:{cid}")
            elif u not in srcs: E.append(f"claim_source_not_in_meta_sources:{cid}")
            if len((c.get("evidence") or "").strip()) < 15: E.append(f"claim_evidence_missing:{cid}")
        li = c.get("line"); covered |= set(li if isinstance(li, list) else [li])
    for i, t in enumerate(lines):
        if (NUM.search(t) or FACT.search(t)) and i not in covered: E.append(f"script_line_{i}_has_fact_without_claim:'{t[:40]}'")
    if lines and (NUM.search(lines[0]) or FACT.search(lines[0])) and 0 not in covered: E.append("hook_claim_unverified")
    for c in C:  # numbers said in a claimed line must appear in the claim text or its evidence
        li = c.get("line")
        for i in (li if isinstance(li, list) else [li]):
            if isinstance(i, int) and 0 <= i < len(lines):
                for n in re.findall(r"\d[\d,.]*", lines[i]):
                    n2 = n.rstrip(".,")
                    if n2 and n2 not in (c.get("claim", "") + " " + c.get("evidence", "")): E.append(f"number_{n2}_in_line_{i}_not_in_claim_{c.get('id')}")
    # SECONDS
    S = sorted(x.get("seconds", []), key=lambda g: g.get("t0", 0)); t = 0.0
    for g in S:
        a, b = g.get("t0"), g.get("t1")
        if not isinstance(a, (int, float)) or not isinstance(b, (int, float)) or b <= a: E.append(f"segment_bad_times:{a}"); continue
        if abs(a - t) > 0.05: E.append(f"segment_gap_or_overlap_at_{t:.2f}s")
        if b - a > 3.5: E.append(f"segment_too_long_{a}-{b}(max 3.5s: one new stimulus every 2-3 s)")
        if not any((g.get(k) or "").strip() for k in ("new_info", "emotion", "open_question")): E.append(f"segment_empty_{a}-{b}")
        for k in ("sees", "hears", "understands", "exit_risk"):
            if not (g.get(k) or "").strip(): E.append(f"segment_{k}_missing_{a}")
        t = b
    if dur and abs(t - dur) > 0.3: E.append(f"segments_end_at_{t:.2f}s_not_{dur:.2f}s")
    # ANTI-FATIGUE
    full = " ".join(lines).lower()
    for b in BANNED:
        if re.search(b, full): E.append(f"banned_phrase:{b}")
    my_arch = next((h.get("architecture") for h in hooks if sim(h["text"], ch) >= 0.8), None)
    prev = []
    for q in sorted(glob.glob(f"{ROOT}/videos/xr*/xr3.json")):
        if num(os.path.dirname(q)) < num(d):
            try: z = json.load(open(q)); zc = z["hook_lab"]["chosen"]; prev.append(next((h["architecture"] for h in z["hook_lab"]["hooks"] if sim(h["text"], zc) >= 0.8), None))
            except Exception: pass
    if my_arch and my_arch in prev[-2:]: E.append(f"opening_architecture_repeated_from_last_2:{my_arch}")
    # PAYOFF / SCORE / RED TEAM / GATES
    po = x.get("payoff", {})
    if not (po.get("answers_macroloop") or "").strip() or not (po.get("text") or "").strip(): E.append("payoff_missing")
    vs = x.get("viral_score", {}); parts = vs.get("parts", {})
    for k, mxw in WEIGHTS.items():
        v = parts.get(k)
        if not isinstance(v, (int, float)) or v < 0 or v > mxw: E.append(f"score_{k}_out_of_range(0-{mxw})")
    pen = sum(float(p_.get("points", 0)) for p_ in vs.get("penalties", []) if isinstance(p_, dict))
    tot = sum(v for v in parts.values() if isinstance(v, (int, float))) - pen
    if abs(tot - float(vs.get("total", -1))) > 0.01: E.append(f"score_total_mismatch(computed {tot})")
    if tot < 80: E.append(f"viral_score_3_below_80:{tot}")
    if sum(1 for k, v in parts.items() if WEIGHTS.get(k) and v == WEIGHTS[k]) >= 8: W.append("score_suspicious:almost_all_maximum")
    rt = {r.get("role"): r for r in x.get("red_team", [])}
    for r in ROLES:
        o = rt.get(r, {})
        if len((o.get("objection") or "").strip()) < 15 or len((o.get("change") or "").strip()) < 5: E.append(f"red_team_{r}_missing")
    g = x.get("gates", {})
    for k in GATES:
        v = g.get(k, "missing")
        if v != "pass" and k in CRITICAL: E.append(f"gate_{k}:{v}")
        elif v not in ("pass", "pass_with_note"): W.append(f"gate_{k}:{v}")
    if not quiet:
        print("XR3", os.path.basename(d), "->", "PASS" if not E else f"{len(E)} errors")
        for e in E: print("  ERROR", e)
        for e in W: print("  warn ", e)
    return E, W

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == "template": template(sys.argv[2])
    elif sys.argv[1] == "check": sys.exit(0 if not check(sys.argv[2])[0] else 2)
    else: sys.exit(__doc__)
