"""Independent review gate (owner 22/12/2026, protocolo maestro §28-§30): 10 specialised reviewers, a 1000-point rubric,
critical defects with veto. Reviewers are subagents that never saw the work being made; each one inspects the EXPORTED file.

  python3 tools/review_gate.py prompt <id>    # prints the reviewer brief (tools/review_prompt.md filled in)
  python3 tools/review_gate.py check <id>     # reads videos/<id>/review.json, exit 2 unless approved

review.json: {"round": n, "reviewers": {"<role>": {"inspected": true, "evidence": ["frame 12.4s: ...", ...], "notes": "..."}},
              "scores": {"<dimension>": points, ...}, "critical": ["..."], "verdict": "PASS|FAIL"}
Honesty rule: scores are judgments by independent agents with evidence, not measurements; a role that did not inspect
its category cannot approve it (missing evidence = FAIL).
"""
import sys, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RUBRIC = {"animation": 120, "camera_direction": 100, "modeling": 80, "materials": 70, "lighting": 80, "composition": 80, "science": 100,
          "narrative_retention": 100, "av_sync": 70, "sound": 60, "temporal_consistency": 50, "render_quality": 40, "mobile_legibility": 30, "originality": 20}
ROLES = ["director", "animation", "technical", "art", "science", "retention", "mobile", "audio", "adversarial", "final"]
PASS_TOTAL, PASS_EACH = 980, 0.95

def check(vid):
    p = f"{ROOT}/videos/{vid}/review.json"
    if not os.path.exists(p): return ["review_missing (run the 10 reviewers: python tools/review_gate.py prompt <id>)"]
    r = json.load(open(p)); errs = []
    for role in ROLES:
        x = (r.get("reviewers") or {}).get(role)
        if not x or not x.get("inspected") or not x.get("evidence"): errs.append(f"reviewer_{role}_did_not_inspect")
    sc = r.get("scores") or {}; total = 0
    for k, mx in RUBRIC.items():
        v = sc.get(k)
        if v is None: errs.append(f"score_{k}_missing"); continue
        total += v
        if v < PASS_EACH * mx: errs.append(f"score_{k}_{v}/{mx}_below_95%")
    if total < PASS_TOTAL: errs.append(f"total_{total}/1000_below_{PASS_TOTAL}")
    errs += [f"critical: {c}" for c in r.get("critical") or []]
    return errs

if __name__ == "__main__":
    cmd, vid = sys.argv[1], sys.argv[2]
    if cmd == "prompt":
        print(open(f"{ROOT}/tools/review_prompt.md").read().replace("{ID}", vid).replace("{RUBRIC}", json.dumps(RUBRIC)).replace("{ROLES}", ", ".join(ROLES)))
    else:
        e = check(vid); print("\n".join(e) if e else "APPROVED"); sys.exit(2 if e else 0)
