"""CINE GATE: quality control for the Blender films (owner's production protocol, 22/12/2026). Spec: topics/CINE_PROTOCOL.md
  cine.py plan   <dir>            plan.json -> plan findings (before spending hours on renders)
  cine.py scenes <dir> <code dir> audits every Blender scene listed in plan.json "scenes"
  cine.py film   <dir> <mp4>      plan + every frame + sound + titles of the EXPORTED file; writes qa/report.json and evidence pictures
  cine.py review <dir> <mp4>      checks qa/reviews/*.json (independent reviewers, never the maker) and adds the score
  cine.py waive  <dir> <n> "why"  a person looked at finding n and it is intended (needs a real reason; critical ones cannot be waived without evidence="frame checked")
  cine.py gate   <dir> <mp4>      exit 0 only when THIS file (sha-256) may be published
  cine.py learn  <film> "defect" "cause" "fix" "test"   adds a defect to registry.json
A finding never disappears by itself: it is fixed (new render, new audit) or waived in writing."""
import sys, os, json, hashlib, subprocess, time, glob
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
SCORE={"animation":120,"camera":100,"modeling":80,"materials":70,"lighting":80,"composition":80,"accuracy":100,"retention":100,"sync":70,"sound":60,"temporal":50,"render":40,"mobile":30,"originality":20}
ROLES={"director":["composition","retention"],"animation":["animation"],"technical":["modeling","materials","render"],"art":["lighting","originality"],"science":["accuracy"],"camera":["camera"],"mobile":["mobile"],"sound":["sound","sync"],"adversary":["temporal"]}
sha=lambda p:hashlib.sha256(open(p,"rb").read()).hexdigest()
def load(p,d=None): return json.load(open(p)) if os.path.exists(p) else d
def save(p,o): os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,"w"),indent=1,ensure_ascii=False)
def sheet(mp4,F,out,fps):
    """the frame before, at and after every finding, so it can be looked at"""
    import cv2,numpy as np; R=[]
    for i,f in enumerate(F[:24]):
        r=[]
        for k in(-2,0,2):
            t=max(0,f["t"]+k/fps); b=subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",mp4,"-frames:v","1","-vf","scale=480:-2","-f","image2pipe","-c:v","png","-"],capture_output=True).stdout; im=cv2.imdecode(np.frombuffer(b,np.uint8),1) if b else np.zeros((270,480,3),np.uint8); r.append(im)
        cv2.putText(r[0],f"#{f['n']} {f['code']} {f['t']}s",(6,18),0,.5,(0,255,255),1); R.append(np.hstack(r))
    if R: cv2.imwrite(out,np.vstack(R),[1,86])
def state(rep):
    w=rep.get("waived",{}); op=[f for f in rep["findings"] if str(f["n"]) not in w]; return [f for f in op if f["severity"]=="critical"],[f for f in op if f["severity"]=="major"],[f for f in op if f["severity"]=="minor"]
def show(rep):
    c,m,s=state(rep); print(f"open findings: {len(c)} critical, {len(m)} major, {len(s)} minor; waived {len(rep.get('waived',{}))}")
    for f in (c+m+s)[:60]: print(f"  #{f['n']:<3} {f['severity']:<8} {f['code']:<18} t={f.get('t')} {f.get('place') or ''} {f['msg'][:110]}")
def main():
    c=sys.argv[1]; 
    if c=="learn": p=f"{H}/registry.json"; r=load(p); r["errors"].append(dict(id=f"E{len(r['errors'])+1:03d}",film=sys.argv[2],defect=sys.argv[3],cause=sys.argv[4],fix=sys.argv[5],test=sys.argv[6])); save(p,r); return print(r["errors"][-1])
    D=sys.argv[2]; Q=f"{D}/qa"; plan=load(f"{D}/plan.json"); rp=f"{Q}/report.json"
    if c=="plan":
        import plan_audit; r=plan_audit.audit(plan); print(r["stats"]); [f.update(n=i) for i,f in enumerate(r["findings"])]; show(r); sys.exit(1 if state(r)[0] else 0)
    if c=="scenes":
        out=[]
        for s in plan["scenes"]:
            o=f"{Q}/scene_{s['name']}.json"; p=subprocess.run([sys.executable,f"{H}/scene_audit.py",sys.argv[3],s["fn"],str(s.get("seconds",0)),o,*map(str,s.get("args",[]))],capture_output=True,text=True); print("\n".join(l for l in p.stdout.splitlines() if "findings" in l or l.startswith("   ")) or f"{s['name']}: FAILED {p.stderr[-300:]}",flush=True)
        return
    mp4=sys.argv[3] if len(sys.argv)>3 else None
    if c=="film":
        import plan_audit,film_audit,audio_audit,text_audit; old=load(rp,{}); t0=time.time(); S=plan["shots"]; a=plan_audit.audit(plan); b=film_audit.audit(mp4,S,plan.get("black_ok",[])); d=audio_audit.audit(mp4,plan["sentences"],plan.get("voice"),plan.get("bed"),b["probe"]["dur"],plan.get("silence_ok",[])); e=text_audit.audit(mp4,plan["titles"],S,plan["fps"]); g=[]
        for s in plan.get("scenes",[]):
            r=load(f"{Q}/scene_{s['name']}.json")
            if r is None: g.append(dict(code="SCENE_NOT_INSPECTED",severity="critical",t=0,place=s["name"],msg="no Blender audit for this scene"))
            else: g+=[dict(f,place=s["name"],t=0) for f in r["findings"]]
        F=[]
        for src,L in(("plan",a["findings"]),("frames",b["findings"]),("sound",d["findings"]),("titles",e["findings"]),("scene",g)): F+=[dict(f,source=src,n=len(F)+i) for i,f in enumerate(L)]
        rep=dict(file=os.path.basename(mp4),sha256=sha(mp4),when=time.strftime("%Y-%m-%d %H:%M"),seconds=round(time.time()-t0),frames_inspected=b["frames_inspected"],stats=dict(plan=a["stats"],frames=b["stats"],probe=b["probe"],sound=d["stats"],titles=e["stats"]),findings=F,waived={})
        key=lambda f:(f["code"],f.get("place"),round(f.get("t",0),1)); W={key(f):old["waived"][str(f["n"])] for f in old.get("findings",[]) if str(f["n"]) in old.get("waived",{})}   # the same finding in the same spot keeps its written reason
        for f in F:
            if key(f) in W: rep["waived"][str(f["n"])]=W[key(f)]
        rep["fixed_since_last"]=[f for f in old.get("findings",[]) if key(f) not in {key(x) for x in F}]; save(rp,rep); sheet(mp4,[f for f in F if f["source"] in("frames","titles")],f"{Q}/findings.jpg",plan["fps"]); print(json.dumps(rep["stats"])[:900]); show(rep); return
    rep=load(rp) or sys.exit("run cine.py film first")
    if c=="waive":
        why=sys.argv[4]; f=next(f for f in rep["findings"] if str(f["n"])==sys.argv[3])
        if len(why)<25: sys.exit("write what you looked at and why it is intended (25+ characters)")
        rep["waived"][sys.argv[3]]=why; save(rp,rep); return print("waived",f["code"],f["t"])
    bad=[]; pend=[]
    if rep["sha256"]!=sha(mp4): bad.append("the report belongs to another file: run cine.py film again")
    cr,ma,mi=state(rep)
    if cr: bad.append(f"{len(cr)} critical findings open")
    if ma: bad.append(f"{len(ma)} major findings open")
    pts={}; seen=set()
    for p in glob.glob(f"{Q}/reviews/*.json"):
        r=load(p); 
        if r.get("sha256")!=rep["sha256"]: pend.append(f"{os.path.basename(p)} is for another file"); continue
        seen.add(r["role"])
        if len(r.get("evidence",[]))<5: bad.append(f"{r['role']}: fewer than 5 pieces of evidence (time + what was seen)")
        for v in r.get("vetoes",[]):
            if not v.get("resolved"): bad.append(f"{r['role']} veto at {v.get('t')} s: {v['what'][:90]}")
        for k,x in r.get("scores",{}).items():
            if k in SCORE and x is not None: pts.setdefault(k,[]).append(min(x,SCORE[k]))
    miss=[r for r in ROLES if r not in seen]
    if miss: bad.append("not reviewed by: "+", ".join(miss))
    sc={k:round(sum(v)/len(v),1) for k,v in pts.items()}; tot=round(sum(sc.values()),1); un=[k for k in SCORE if k not in sc]; low=[f"{k} {v}/{SCORE[k]}" for k,v in sc.items() if v<.95*SCORE[k]]
    st="RECHAZADO" if bad else "APROBADO" if tot>=980 and not low and not un else "SIN DEFECTOS CRITICOS, POR DEBAJO DEL OBJETIVO 980"
    rep["gate"]=dict(status=st,blockers=bad,pending=pend,score=tot,of=sum(SCORE[k] for k in sc),scores=sc,below_95=low,not_verifiable=un); save(rp,rep); L=[f"# Informe de calidad: {rep['file']}",f"**{st}** · {tot}/{rep['gate']['of']} puntos medidos · {rep['frames_inspected']} cuadros revisados · {rep['when']}","","## Bloqueos",*([f"- {x}" for x in bad] or ["- ninguno"]),"","## Puntaje",*[f"- {k}: {v}/{SCORE[k]}"+(" (debajo del 95 %)" if v<.95*SCORE[k] else "") for k,v in sc.items()],"","## No verificable",*[f"- {k}" for k in un],*[f"- {x}" for x in plan.get("not_verifiable",[])],"","## Hallazgos",*[f"- {'DESCARTADO CON MOTIVO' if str(f['n']) in rep['waived'] else 'ABIERTO'} · {f['code']} · {f.get('t')} s · {f['msg']}"+(f" → {rep['waived'][str(f['n'])]}" if str(f['n']) in rep['waived'] else "") for f in rep["findings"]],"","## Corregido desde la revisión anterior",*([f"- {f['code']} · {f.get('t')} s · {f['msg']}" for f in rep.get("fixed_since_last",[])] or ["- nada"])]
    open(f"{Q}/INFORME.md","w").write("\n".join(L)+"\n"); print(st,tot,"/",rep["gate"]["of"]); [print("  BLOCK",x) for x in bad]; [print("  low",x) for x in low]; sys.exit(2 if bad else 0)
main()
