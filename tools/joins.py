"""ONE FILM, NOT CLIPS IN A ROW (owner 25/12/2026: "muchísimo mejor editados y que no parezca una serie de videos de banco pegados uno atrás del otro").
  python3 tools/joins.py sheet <id> [mp4]   # out/<id>/joins.jpg: the 2 frames before and the 2 after EVERY cut, with the colour jump; joins_measure.json
  python3 tools/joins.py template <id>      # videos/<id>/joins.json with one entry per cut of shots.json
  python3 tools/joins.py check <id>         # exit 2 until it passes (part of qa.py for everything not yet scheduled)
joins.json = {"spine": {"person","place","series","share"}, "joins": [{"at","from","to","link","carries","score"}], "one_film": {"score","by","note"}}
link: what survives the cut, one of LINKS. share = part (0-1) of the real footage that is the SAME person in the SAME place. Scores come from an independent reviewer."""
import sys,os,json,subprocess
import numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
LINKS={"same_scene":"same place and moment, another angle or size","match_shape":"a shape sits in the same spot on both sides","match_motion":"a movement starts in one shot and ends in the next","eyeline":"somebody looks, we see what they look at","through":"the camera goes through or into something","thread":"our recurring object (light, line, steam...) keeps its position and direction across the cut","light":"a light change made inside the picture carries over","contrast":"deliberate hard break, on purpose, at a turn of the story"}
MIN_FILM,MIN_JOIN,MAX_BREAKS,MIN_SPINE=8.5,6,3,.6
def shots(v):
    for p in(f"{ROOT}/out/{v}/shots.json",f"{ROOT}/videos/{v}/hyperframes/shots.json"):
        if os.path.exists(p): return json.load(open(p))
    return []
def cuts(v): return [round(float(s["start"]),2) for s in shots(v)][1:]
def check(v):
    p=f"{ROOT}/videos/{v}/joins.json"
    if not os.path.exists(p): return ["joins_missing(python3 tools/joins.py template <id>; an independent reviewer scores it)"]
    d=json.load(open(p)); e=[]; J=d.get("joins") or []; C=cuts(v); sp=d.get("spine") or {}
    for k in("person","place","series"):
        if not str(sp.get(k) or "").strip(): e.append(f"spine_{k}_missing")
    if not isinstance(sp.get("share"),(int,float)) or sp["share"]<MIN_SPINE: e.append(f"spine_too_weak:{sp.get('share')}(min {MIN_SPINE}: same person, same place)")
    for c in C:
        if not any(abs(float(j.get("at",-9))-c)<.09 for j in J): e.append(f"cut_without_join@{c}")
    for j in J:
        if j.get("link") not in LINKS: e.append(f"join_link_invalid@{j.get('at')}")
        if len(str(j.get("carries") or ""))<8: e.append(f"join_says_nothing@{j.get('at')}")
        if not isinstance(j.get("score"),(int,float)) or j["score"]<MIN_JOIN: e.append(f"weak_join@{j.get('at')}:{j.get('score')}(min {MIN_JOIN})")
    b=sum(j.get("link")=="contrast" for j in J)
    if b>MAX_BREAKS: e.append(f"too_many_hard_breaks:{b}(max {MAX_BREAKS})")
    f=d.get("one_film") or {}
    if not isinstance(f.get("score"),(int,float)) or f["score"]<MIN_FILM: e.append(f"feels_like_stock_clips:{f.get('score')}(min {MIN_FILM})")
    if not str(f.get("by") or "").strip(): e.append("one_film_not_scored_by_independent_reviewer")
    return e
def sheet(v,mp4):
    import cv2
    rows=[];M=[];c=cv2.VideoCapture(mp4);fps=c.get(cv2.CAP_PROP_FPS)
    def fr(t):
        c.set(cv2.CAP_PROP_POS_FRAMES,max(0,int(round(t*fps)))); k,f=c.read(); return cv2.resize(f,(180,320),interpolation=cv2.INTER_AREA) if k else np.zeros((320,180,3),np.uint8)
    for t in cuts(v):
        F=[fr(t+o) for o in(-.25,-.04,.04,.25)]; L=[cv2.cvtColor(x,cv2.COLOR_BGR2LAB).reshape(-1,3).astype(float).mean(0) for x in F[1:3]]; de=float(np.linalg.norm(L[0]-L[1])); M.append(dict(at=t,colour_jump=round(de,1)))
        r=np.hstack(F[:2]+[np.full((320,6,3),(219,232,134),np.uint8)]+F[2:]); cv2.putText(r,f"{t:.2f}  dE {de:.0f}",(6,20),0,.55,(255,255,255),2); rows.append(cv2.copyMakeBorder(r,4,4,8,8,cv2.BORDER_CONSTANT))
    while len(rows)%3: rows.append(np.zeros_like(rows[0]))
    o=f"{ROOT}/out/{v}/joins.jpg"; cv2.imwrite(o,np.vstack([np.hstack(rows[i:i+3]) for i in range(0,len(rows),3)])); json.dump(M,open(f"{ROOT}/out/{v}/joins_measure.json","w")); print(o,len(M),"cuts; colour jump median",round(float(np.median([m['colour_jump'] for m in M])),1))
if __name__=="__main__":
    k,v=sys.argv[1:3]
    if k=="sheet": sheet(v,sys.argv[3] if len(sys.argv)>3 else f"{ROOT}/out/{v}/{v}.mp4")
    elif k=="template":
        p=f"{ROOT}/videos/{v}/joins.json"; S=shots(v)
        if os.path.exists(p): sys.exit("exists")
        json.dump({"spine":{"person":"","place":"","series":"","share":None},"joins":[{"at":round(b["start"],2),"from":a["id"],"to":b["id"],"link":"","carries":"","score":None} for a,b in zip(S,S[1:])],"one_film":{"score":None,"by":"","note":""}},open(p,"w"),indent=1); print(p)
    else: e=check(v); print("\n".join(e) if e else "PASS"); sys.exit(2 if e else 0)
