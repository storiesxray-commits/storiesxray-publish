"""Inspects the shot list (plan.json) before and after the film pass. Codes: GAP SHOT_TOO_SHORT JUMP_CUT TITLE_OVER_CUT SPEED_MISMATCH ACTION_RESTART RENDER_INCOMPLETE NO_PURPOSE CLAIM_WITHOUT_SOURCE"""
from collections import defaultdict
def audit(plan):
    F=[]; S=plan["shots"]; fps=plan["fps"]
    def add(c,s,q,m): F.append(dict(code=c,severity=s,shot=q["id"],t=round(q["start_f"]/fps,2),place=q["place"],msg=m))
    for a,b in zip(S,S[1:]):
        if a["end_f"]!=b["start_f"]: add("GAP","critical",b,f"{b['start_f']-a['end_f']} frames between shots")
        if a["place"]==b["place"] and b["transition"]=="cut": add("JUMP_CUT","major",b,"hard cut inside the same place")
    sp=defaultdict(set)
    for q in S:
        d=(q["end_f"]-q["start_f"])/fps
        if d<.8 and not q.get("beat"): add("SHOT_TOO_SHORT","major",q,f"{d:.2f} s")
        if not q.get("narration") and not q.get("purpose"): add("NO_PURPOSE","minor",q,"no words and no written purpose")
        if q.get("speed"): sp[q["place"]].add(round(q["speed"],2))
        r=q.get("render")
        if r and r["have"]<r["want"]: add("RENDER_INCOMPLETE","critical",q,f"{r['have']} of {r['want']} frames of {q['place']}")
        for t in q.get("restarts",[]): add("ACTION_RESTART","major",q,t)
    for p,v in sp.items():
        if max(v)-min(v)>.08: F.append(dict(code="SPEED_MISMATCH",severity="major",shot=None,t=0,place=p,msg=f"plays at speeds {sorted(v)}"))
    for t in plan["titles"]:
        for a,b in zip(S,S[1:]):
            c=b["start_f"]/fps
            if t["t0"]+.3<c<t["t1"]-.05 and a.get("region",a["place"])!=b.get("region",b["place"]) and t.get("card") : F.append(dict(code="TITLE_OVER_CUT",severity="critical",shot=b["id"],t=round(c,2),place=b["place"],msg=f"'{t['text']}' is still up {t['t1']-c:.2f} s into {b['place']}"))
    for c in plan.get("claims",[]):
        if not c.get("source"): F.append(dict(code="CLAIM_WITHOUT_SOURCE",severity="critical",shot=None,t=c.get("t",0),place=None,msg=c["text"][:80]))
    return dict(findings=F,stats=dict(shots=len(S),mean_shot_s=round(sum(q["end_f"]-q["start_f"] for q in S)/fps/len(S),2),titles=len(plan["titles"]),claims=len(plan.get("claims",[]))))
