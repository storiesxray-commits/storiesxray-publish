"""CREATIVE + VIRALITY DIRECTORS (owner 25/12/2026: "probar dentro de los parámetros diversas cosas... meter un director creativo y de viralización, pero no quiero que uses siempre la misma técnica, sé muy creativo").
Two agents besides the director, neither of them writes the shot list: the creative one makes this video different from the last ones, the virality one attacks the plan as a viewer would.
  python3 tools/creative.py used <id>    # techniques and trials of the last 8 videos: what is NOT available now
  python3 tools/creative.py check <id>   # exit 2 until both parts of treatment.json are complete (part of director.py from xr073)
It checks that the work was done and that names do not repeat; whether it is good is judged by the reviewers and, once public, by the real numbers."""
import json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FROM, BACK = 73, 8
DIMS = {"structure", "point_of_view", "picture_technique", "camera", "editing", "sound", "light_colour", "text"}
STOP = {"a", "an", "the", "of", "in", "on", "and", "with", "that", "to", "one", "shot", "video"}
def num(v): m = re.match(r"xr(\d+)", v); return int(m[1]) if m else 0
def words(s): return {w for w in re.findall(r"[a-z0-9]+", str(s).lower()) if w not in STOP}
def same(a, b): a, b = words(a), words(b); return bool(a and b) and len(a & b) / min(len(a), len(b)) >= .67
def load(v):
    p = f"{ROOT}/videos/{v}/treatment.json"; return json.load(open(p)) if os.path.exists(p) else {}
def before(v): return sorted((x for x in os.listdir(f"{ROOT}/videos") if 0 < num(x) < num(v)), key=num)[-BACK:]
def full(x, n=15): return len(str(x or "").strip()) >= n
def check(v, d=None):
    d = d or load(v); c = d.get("creative") or {}; r = d.get("virality") or {}; e = []
    W = c.get("wild_ideas") or []
    if len(W) < 6 or any(not full(x) for x in W): e.append("creative:needs_6_wild_ideas")
    if any(same(a, b) for i, a in enumerate(W) for b in W[:i]): e.append("creative:wild_ideas_repeat_each_other")
    if not full(c.get("technique"), 4): e.append("creative:technique_missing")
    if not full(c.get("why_this_topic_needs_it")): e.append("creative:why_this_topic_needs_it_missing")
    T = c.get("trials") or []
    if not 2 <= len(T) <= 3: e.append(f"creative:{len(T)}_trials(2 or 3: enough to learn, few enough to know what worked)")
    for t in T:
        if t.get("dimension") not in DIMS: e.append(f"creative:trial_dimension_invalid({'|'.join(sorted(DIMS))})")
        if not full(t.get("what"), 8) or not full(t.get("expect")): e.append("creative:trial_without_what_or_expect")
    if len({t.get("dimension") for t in T}) < len(T): e.append("creative:trials_in_the_same_dimension")
    for x in before(v):
        o = load(x).get("creative") or {}
        if o.get("technique") and same(c.get("technique"), o["technique"]): e.append(f"creative:technique_already_used_in_{x}")
        e += [f"creative:trial_already_done_in_{x}:{t.get('what')}" for t in T for u in o.get("trials") or [] if t.get("dimension") == u.get("dimension") and same(t.get("what"), u.get("what"))]
    for k in ("who_shares_it", "what_they_write_when_sharing", "what_people_argue_about", "moment_they_rewatch", "opening_verdict"):
        if not full(r.get(k)): e.append(f"virality:{k}_missing")
    R = r.get("swipe_risks") or []
    if len(R) < 3 or any(not isinstance(x.get("at"), (int, float)) or not full(x.get("why")) or not full(x.get("fix")) for x in R): e.append("virality:needs_3_swipe_risks(at + why + fix applied to the plan)")
    if R and not any(isinstance(x.get("at"), (int, float)) and x["at"] <= 3 for x in R): e.append("virality:first_3_seconds_not_attacked")
    by = [str(x or "").strip().lower() for x in (d.get("directed_by"), c.get("by"), r.get("by"))]
    if not all(by) or len(set(by)) < 3: e.append("director_creative_and_virality_must_be_3_different_agents(directed_by, creative.by, virality.by)")
    return e
if __name__ == "__main__":
    k, v = sys.argv[1:3]
    if k == "used":
        for x in before(v):
            d = load(x); c = d.get("creative") or {}
            print(f"{x}: chosen={d.get('chosen')} | technique={c.get('technique')} | trials={[(t.get('dimension'), t.get('what')) for t in c.get('trials') or []]} | devices={[y.get('device') for y in d.get('devices') or []]}")
    else: e = check(v); print("\n".join(e) if e else "PASS"); sys.exit(2 if e else 0)
