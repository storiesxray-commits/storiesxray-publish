"""STORY GATE (owner 25/12/2026: "muchos no tienen relación uno de otro, muchos no cuentan bien el tema... solo los videos de bancos máximo 30 %, todo lo otro lo tenés que desarrollar vos").
Two halves:
  PLAN  (part of director.py, xr065+): PLAIN bank footage max 26 % of the running time (owner 25/12 10:41, last word: "entre 18 a 26 %, vos fijate según lo que necesites": the director picks inside 18-26, only above 26 is blocked; 10:30, before: "video plano máximo 28 %"; what is plain, 10:25: "solo plano video sin ninguna animación nuestra... máximo entre 30 a 35 %; si tiene radiografía ya es otra cosa"); under 18 % is fine, but there is always some bank footage (10:42), each take there to support something, one visual idea that grows, a reason for every shot, an opening where picture, first words, music and effect are designed together (it may be a bank take if it is perfect).
  FILM  (part of qa.py, xr065+): somebody who has read nothing watches the exported file, tells the topic back and judges every shot. videos/<id>/story.json, tied to the SHA-256 of that exact file.
  python3 tools/story.py bank <id>       # measured bank share, shot by shot
  python3 tools/story.py plan <id>       # exit 2 until the plan passes
  python3 tools/story.py blind <id>      # brief for the blind viewer (an agent that must NOT read the repo)
  python3 tools/story.py template <id>   # videos/<id>/story.json, one entry per shot
  python3 tools/story.py film <id>       # exit 2 until the film passes
"real" = a bank take with nothing of ours moving in it (colour, grain, captions and the logo do not count): this is what the 26 % limits. "augmented" = our X-ray or animation acts on the take: not plain.
"ours" with a bank take filling >= 25 % of the picture ("bank_area": 0-1) counts as real presence, never as plain."""
import hashlib, json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FROM, MAX_PLAIN, MIN_OURS, MIN_SHOT, MIN_TELL, AREA = 65, 26.0, 50.0, 7, 9, .25
ROLES = {"opens_question", "shows_cause", "shows_proof", "shows_consequence", "answers", "feeling", "brand"}
OPENING = ("picture", "first_words", "music", "effect", "together", "next_2_seconds")
# owner 26/12/2026 09:06, 09:11 and 09:12: understood to the extreme and "no pueda creer lo espectacular... lo que aprendió, lo que vio"; "los primeros 3 segundos... de no creer"; bank takes searched on every site we can use and that do not look like bank takes
WOW_DONE, TAKES_FROM, MIN_FIRST3, MIN_AFTER, MIN_SITES, MIN_CANDIDATES = {65, 67, 73}, 74, 9, 8.5, 4, 8   # 65, 67, 73: judged or scheduled before the rule
# owner 1/1/2027: "que se entienda más los primeros 5 segundos pero que dé muchas ganas de seguir viendo", with retention targets for 30-50 s Shorts
MAX_UNDERSTOOD_AT, MIN_CLEAR, MIN_WANT, MAX_LEN, FIVE_DONE = 3.0, 8, 8, 50, {65, 67, 73, 75}
def five(v, d, mp4):
    """the first 5 seconds are understood AND leave a question; over 50 s it needs a reason and a viewer who never leaves"""
    if num(v) < FROM or num(v) in FIVE_DONE: return []
    e = []; f = d.get("first_5s") or {}
    for k in ("at_1s", "at_3s", "at_5s"):
        if len(str(f.get(k) or "")) < 10: e.append(f"first_5s_{k}_missing")
    u = f.get("understood_at")
    if not isinstance(u, (int, float)) or u > MAX_UNDERSTOOD_AT: e.append(f"first_5s_topic_clear_at:{u}(max {MAX_UNDERSTOOD_AT:.0f} s)")
    if len(str(f.get("question_in_my_head") or "")) < 12: e.append("first_5s_leaves_no_question")
    for k, n in (("score_understood", MIN_CLEAR), ("score_want_to_keep_watching", MIN_WANT)):
        if not isinstance(f.get(k), (int, float)) or f[k] < n: e.append(f"first_5s_{k}:{f.get(k)}(min {n})")
    if os.path.exists(mp4):
        import subprocess
        t = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout or 0)
        if t > MAX_LEN + .5:   # owner 1/1/2027 11:17: longer is fine when virality comes first, so a long one has to hold all the way
            if len(str(((load(v, "meta.json") or {}).get("experiment") or {}).get("long_reason") or "")) < 20: e.append(f"long_without_a_reason:{t:.0f}s(over {MAX_LEN}: experiment.long_reason)")
            if d.get("would_swipe_at", "") is not None: e.append(f"long_and_the_viewer_leaves_at:{d.get('would_swipe_at')}")
            if "slow_stretches" not in d or d["slow_stretches"]: e.append(f"long_with_slow_stretches:{d.get('slow_stretches', 'not judged')}")
    return e
def wow_applies(v): return num(v) >= FROM and num(v) not in WOW_DONE
def takes(v, d):
    """how every bank take was found: treatment.json -> takes_search {shot id: {sites, candidates: [{page, why_not}], chosen, connects, not_stock}}"""
    T, e = d.get("takes_search") or {}, []
    for s in d.get("shots") or []:
        if not is_bank(s): continue
        i = s.get("id"); q = T.get(i) or T.get(s.get("take_of")) or {}; c = [x for x in q.get("candidates") or [] if isinstance(x, dict) and x.get("page")]
        if not q: e.append(f"{i}:takes_search_missing(a second use of the same take: take_of)"); continue
        if len(set(q.get("sites") or [])) < MIN_SITES: e.append(f"{i}:searched_on_{len(set(q.get('sites') or []))}_sites(min {MIN_SITES}; list in topics/REALISMO.md)")
        if len(c) < MIN_CANDIDATES: e.append(f"{i}:{len(c)}_candidates_looked_at(min {MIN_CANDIDATES})")
        if any(len(str(x.get("why_not") or "")) < 8 for x in c if x["page"] != q.get("chosen")): e.append(f"{i}:candidate_without_the_reason_it_lost")
        for k in ("connects", "not_stock"):
            if len(str(q.get(k) or "")) < 25: e.append(f"{i}:{k}_missing({'the gesture, look or light that ties it to the shots around it' if k == 'connects' else 'why nobody would say it comes from a bank'})")
    return e
def wow(d):
    """what stays with a stranger after the last frame; judged on the exported file by the blind viewer"""
    e = []; f, a = d.get("first_3s") or {}, d.get("after_the_end") or {}
    if len(str(f.get("sees") or "")) < 20 or len(str(f.get("never_seen_because") or "")) < 20: e.append("first_3s_not_described(what is on screen, and what is impossible or never seen in it)")
    if not isinstance(f.get("score"), (int, float)) or f["score"] < MIN_FIRST3: e.append(f"first_3s_do_not_stop_the_scroll:{f.get('score')}(min {MIN_FIRST3})")
    for k, n in (("learned", 25), ("would_tell_a_friend", 20), ("image_that_stays", 15)):
        if len(str(a.get(k) or "")) < n: e.append(f"after_the_end_{k}_missing")
    if a.get("knew_it_before") is True: e.append("nothing_new_learned")
    if not isinstance(a.get("score"), (int, float)) or a["score"] < MIN_AFTER: e.append(f"does_not_leave_you_amazed:{a.get('score')}(min {MIN_AFTER})")
    if "looks_like_stock" not in d: e.append("looks_like_stock_not_judged([] if none)")
    elif d["looks_like_stock"]: e.append(f"looks_like_stock_footage_at:{d['looks_like_stock']}")
    return e
MAX_SOUND_AT, MIN_OPEN_DB = .3, 0.0   # s until the first sound; the first 1.5 s are at least as strong as the whole video on average
def num(v): m = re.match(r"xr(\d+)", v); return int(m[1]) if m else 0
def applies(v): return num(v) >= FROM
def load(v, f):
    p = f"{ROOT}/videos/{v}/{f}"; return json.load(open(p)) if os.path.exists(p) else None
def is_bank(s): return s.get("kind") in ("real", "augmented") or float(s.get("bank_area") or 0) >= AREA
def bank(S):
    d = sum(float(s["t1"]) - float(s["t0"]) for s in S)
    return 100 * sum(float(s["t1"]) - float(s["t0"]) for s in S if is_bank(s)) / d if d > 0 else 100.0
def plain(S): return share(S, "real")
def share(S, kind):
    d = sum(float(s["t1"]) - float(s["t0"]) for s in S)
    return 100 * sum(float(s["t1"]) - float(s["t0"]) for s in S if s.get("kind") == kind) / d if d > 0 else 0.0
def plan(v, d=None):
    d = d or load(v, "treatment.json") or {}; S = d.get("shots") or []; e = []
    if not S: return ["story_shots_missing"]
    p, b = plain(S), bank(S)
    if p > MAX_PLAIN + .05: e.append(f"plain_bank_footage_{p:.0f}%_of_the_video(max {MAX_PLAIN:.0f})")
    o = share(S, "ours")   # owner 25/12 10:32: "enteramente nuestro mínimo 50 %"; takes with our X-ray do not count (10:29)
    if o < MIN_OURS - .05: e.append(f"entirely_ours_{o:.0f}%_of_the_video(min {MIN_OURS:.0f}, takes with our X-ray do not count)")
    if b <= 0: e.append("no_bank_footage(owner 25/12 10:42: there is always some, plain or with our animation; under 18 % is fine)")
    for s in S:
        if is_bank(s) and len(str(s.get("earns_place") or "")) < 15: e.append(f"{s.get('id')}:earns_place_missing(what this real take helps to feel or understand that we could not build)")
        if s.get("kind") == "ours" and "bank_area" not in s: e.append(f"{s.get('id')}:bank_area_missing(0 if nothing from a bank is on screen)")
        if s.get("role") not in ROLES: e.append(f"{s.get('id')}:role_invalid({'|'.join(sorted(ROLES))})")
        if len(str(s.get("because") or "")) < 15: e.append(f"{s.get('id')}:because_missing(what the previous shot left open and this one moves forward)")
    op = d.get("opening") or {}   # owner 25/12, third message: "arrancar con algo de banco muy perfecto... música, efectos y qué decimos en los primeros segundos"
    for k in OPENING:
        if len(str(op.get(k) or "")) < 12: e.append(f"opening_{k}_missing")
    if S[0].get("kind") == "real" and len(op.get("takes_compared") or []) < 4: e.append("opening_bank_take_needs_4_takes_compared(page + why it lost or won)")
    vi = d.get("visual_idea") or {}
    for k in ("image", "why_it_explains", "stages"):
        if not vi.get(k): e.append(f"visual_idea_{k}_missing")
    st = vi.get("stages") if isinstance(vi.get("stages"), list) else []
    if len(st) < 3: e.append("visual_idea_does_not_grow(needs 3+ stages: how it starts, changes and pays off)")
    ids = {s.get("id") for s in S}
    if any(not isinstance(x, dict) or x.get("shot") not in ids or len(str(x.get("state") or "")) < 8 for x in st): e.append("visual_idea_stage_without_a_real_shot")
    if num(v) >= TAKES_FROM: e += takes(v, d)
    return e
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
    return h.hexdigest()
def opening_sound(mp4):
    """(seconds until the first audible sound, dB of the first 1.5 s against the whole file). Measures level only: nobody here can hear if it is good"""
    import subprocess, numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    w = 320; n = len(x) // w
    if n < 100: return 99.0, -99.0
    r = np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1) + 1e-12); full = np.sqrt((x ** 2).mean()); hit = np.flatnonzero(r > full * .1)
    return (float(hit[0]) * w / 16000 if len(hit) else 99.0), float(20 * np.log10(np.sqrt((x[:24000] ** 2).mean()) / full + 1e-9))
def film(v, mp4=None):
    mp4 = mp4 or f"{ROOT}/out/{v}/{v}.mp4"; d = load(v, "story.json"); e = []
    if d is None: return ["story_missing(python3 tools/story.py blind <id>, then template)"]
    if not os.path.exists(mp4) or d.get("sha256") != sha(mp4): e.append("story_was_judged_on_another_file")
    if os.path.exists(mp4):
        at, db = opening_sound(mp4)
        if at > MAX_SOUND_AT: e.append(f"opening_silent_until_{at:.2f}s(max {MAX_SOUND_AT})")
        if db < MIN_OPEN_DB: e.append(f"opening_sounds_weak:{db:.1f}dB_against_the_whole_video(min {MIN_OPEN_DB:.0f})")
    if not str(d.get("viewer") or "").strip(): e.append("no_blind_viewer")
    if len(str(d.get("told_back") or "")) < 80: e.append("viewer_did_not_tell_the_topic_back")
    t = d.get("tells_the_topic")
    if not isinstance(t, (int, float)) or t < MIN_TELL: e.append(f"topic_not_understood:{t}(min {MIN_TELL}; scored by comparing told_back with the script)")
    if d.get("got_lost_at"): e.append(f"viewer_got_lost_at:{d['got_lost_at']}")
    if wow_applies(v): e += wow(d)
    e += five(v, d, mp4)
    J = {j.get("id"): j for j in d.get("shots") or []}
    want = [s["id"] for s in (load(v, "treatment.json") or {}).get("shots") or []]
    if not want: e.append("story_shots_missing")
    for i in want:
        j = J.get(i)
        if not j: e.append(f"{i}:not_judged"); continue
        if not isinstance(j.get("explains"), (int, float)) or j["explains"] < MIN_SHOT: e.append(f"{i}:does_not_explain_its_phrase:{j.get('explains')}(min {MIN_SHOT})")
        if j.get("belongs") is not True: e.append(f"{i}:has_nothing_to_do_with_the_rest")
    return e
BLIND = """You are a stranger scrolling on your phone. Watch ONE file: {MP4}
Do not open anything else in this repository: no script, no plan, no notes. You cannot hear it: go by the picture and the captions.
Extract frames (every 0.25 s for the first 3 s, every 0.5 s after that) and look at them in order, at phone size and then full size.
Return only JSON:
 told_back      what this video explained, in your own words, cause and effect, 3 to 6 sentences. If you cannot, say so.
 got_lost_at    list of seconds where you no longer knew what you were looking at or why ([] if never)
 would_swipe_at the first second where you would have left, and why (null if you would stay)
 slow_stretches list of [from, to, why] where nothing new happens ([] if none)
 shots          for each time range in {RANGES}: id, sees (what is on screen), explains 0-10 (does the picture SHOW what its caption says, or just decorate it?),
                belongs true/false (does it follow from the shot before, in the same story and world?)
 first_3s       sees, never_seen_because (what in it is impossible, surreal or never seen; empty if it is an ordinary shot), score 0-10 (10 = your thumb stops for sure; an ordinary person, phone, door or street, however pretty, gets at most 6)
 first_5s       at_1s, at_3s, at_5s (what you understand seeing ONLY up to that second), understood_at (the second when the topic became clear, or null), question_in_my_head (the exact question you want answered at 5 s; empty if none),
                score_understood 0-10, score_want_to_keep_watching 0-10, change (the one change that would help most)
 after_the_end  learned (the one new thing you know now, one sentence), knew_it_before true/false, would_tell_a_friend (the exact words you would say), image_that_stays (the one picture you will remember),
                score 0-10 (10 = you cannot believe how good it was and you send it to somebody now)
 looks_like_stock  list of seconds where a shot looks like it comes from a footage bank: posed actor, generic smile, empty beauty shot, light or lens unlike its neighbours ([] if none)
Do not know the pass marks and do not ask for them. Be hard. A pretty shot that could sit in any other video gets at most 4."""
if __name__ == "__main__":
    c, v = sys.argv[1:3]; S = (load(v, "treatment.json") or {}).get("shots") or []
    if c == "bank":
        for s in S: print(f"{s['id']:>6} {float(s['t0']):6.2f}-{float(s['t1']):6.2f} {'PLAIN' if s.get('kind') == 'real' else 'real + our animation' if is_bank(s) else 'ours'}")
        print(f"plain bank footage: {plain(S):.1f} % (max {MAX_PLAIN:.0f}) | entirely ours: {share(S, 'ours'):.1f} % (min {MIN_OURS:.0f}) | real presence, plain + with our animation: {bank(S):.1f} % (always some)")
    elif c == "blind": print(BLIND.replace("{MP4}", f"{ROOT}/out/{v}/{v}.mp4").replace("{RANGES}", json.dumps([[s["id"], s["t0"], s["t1"]] for s in S])))
    elif c == "template":
        p = f"{ROOT}/videos/{v}/story.json"
        if os.path.exists(p): sys.exit("exists")
        json.dump({"sha256": sha(f"{ROOT}/out/{v}/{v}.mp4"), "viewer": "", "told_back": "", "tells_the_topic": None, "got_lost_at": [], "would_swipe_at": "", "slow_stretches": "not judged", "first_3s": {"sees": "", "never_seen_because": "", "score": None}, "first_5s": {"at_1s": "", "at_3s": "", "at_5s": "", "understood_at": None, "question_in_my_head": "", "score_understood": None, "score_want_to_keep_watching": None, "change": ""}, "after_the_end": {"learned": "", "knew_it_before": None, "would_tell_a_friend": "", "image_that_stays": "", "score": None}, "looks_like_stock": None, "shots": [{"id": s["id"], "sees": "", "explains": None, "belongs": None} for s in S]}, open(p, "w"), indent=1); print(p)
    elif c in ("plan", "film"): e = (plan if c == "plan" else film)(v); print("\n".join(e) if e else "PASS"); sys.exit(2 if e else 0)
    else: sys.exit(__doc__)
