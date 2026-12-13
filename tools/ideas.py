"""Infinite Idea Engine + Originality Memory (System 3.0, owner 13/12/2026). See topics/SYSTEM_3.md §2.

Persistent bank: topics/ideas/bank.jsonl (one idea per line). An idea is a *concept + intellectual reward*;
hook variants never count as separate ideas (they live inside idea["hooks"]).

  python tools/ideas.py seed                      # import every idea the repo already has (queues, banks, published videos)
  python tools/ideas.py add FILE.jsonl            # add new ideas (dedup textual + semantic); prints accepted / rejected
  python tools/ideas.py check "question" "reward" # would this be a duplicate? (exit 1 if yes)
  python tools/ideas.py stats                     # honest counts per stage and category
  python tools/ideas.py advance ID STAGE [k=v ...]# move an idea through the funnel (stage order enforced)
  python tools/ideas.py promote ID                # finalist -> new todo item in topics/LAB_QUEUE.json (needs researched data)

Idea fields: id, question (EN), angle (the StoriesXRay entry, EN), reward (what the viewer understands at the end),
category, mechanism, epistemic (see SYSTEM_3 §6), stage, score (viral_score_3, only from 'hooked' on), hooks[], sources[], origin, notes.
Stages (funnel, §2): raw -> filtered -> hooked -> finalist -> researched -> ready -> produced  |  rejected (with reason)."""
import sys, os, json, re, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = f"{ROOT}/topics/ideas/bank.jsonl"
STAGES = ["raw", "filtered", "hooked", "finalist", "researched", "ready", "produced"]
TEXT_DUP, REWARD_DUP = 0.62, 0.70   # char-ngram cosine thresholds (calibrated on the seeded bank, see SYSTEM_3 §2)

def load():
    if not os.path.exists(BANK): return []
    return [json.loads(l) for l in open(BANK, encoding="utf-8") if l.strip()]
def save(rows):
    os.makedirs(os.path.dirname(BANK), exist_ok=True)
    with open(BANK, "w", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
def norm(t): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9áéíóúñü ]", " ", (t or "").lower())).strip()

STOP = set("the a an of to in on and or is are was were be your you it its this that what why how when who does do did can could would will if for with as at by from not no into about than then they them their we our my me i his her he she there here just only more most".split())
def kw(t): return {w[:5] for w in norm(t).split() if len(w) > 2 and w not in STOP}

class Index:
    """Dedup that scales to 100k: hashed char 3-5-gram vectors (no refit, incremental) on question+angle and,
    separately, on reward+mechanism, plus a content-word overlap test. Same reward with another question = same idea.
    Returns auto-duplicates and 'near' neighbours that the producer must judge (semantic check, SYSTEM_3 §2)."""
    def __init__(self, rows):
        from sklearn.feature_extraction.text import HashingVectorizer
        import scipy.sparse as sp
        self.sp = sp; self.rows = list(rows)
        self.h = HashingVectorizer(analyzer="char_wb", ngram_range=(3, 5), n_features=2**20, alternate_sign=False, norm="l2")
        self.Mq = self.h.transform([norm(r.get("question", "") + " " + r.get("angle", "")) for r in self.rows] or ["x"])
        self.Mr = self.h.transform([norm(r.get("reward", "") + " " + r.get("mechanism", "")) for r in self.rows] or ["x"])
        self.K = [kw(r.get("question", "") + " " + r.get("angle", "")) for r in self.rows]
    def append(self, r):
        self.rows.append(r)
        self.Mq = self.sp.vstack([self.Mq[:len(self.rows) - 1], self.h.transform([norm(r.get("question", "") + " " + r.get("angle", ""))])]).tocsr()
        self.Mr = self.sp.vstack([self.Mr[:len(self.rows) - 1], self.h.transform([norm(r.get("reward", "") + " " + r.get("mechanism", ""))])]).tocsr()
        self.K.append(kw(r.get("question", "") + " " + r.get("angle", "")))
    def scores(self, idea):
        n = len(self.rows)
        if not n: return []
        sq = (self.Mq[:n] @ self.h.transform([norm(idea.get("question", "") + " " + idea.get("angle", ""))]).T).toarray().ravel()
        rr = norm(idea.get("reward", "") + " " + idea.get("mechanism", ""))
        sr = (self.Mr[:n] @ self.h.transform([rr]).T).toarray().ravel() if len(rr) > 25 else sq * 0
        k = kw(idea.get("question", "") + " " + idea.get("angle", ""))
        out = []
        for i in range(n):
            sh = len(k & self.K[i]); ov = sh / max(1, min(len(k), len(self.K[i])))
            out.append((max(sq[i], sr[i], ov * 0.9 if sh >= 2 else 0), i, float(sq[i]), float(sr[i]), ov, sh))
        return sorted(out, reverse=True)[:3]
    def nearest(self, idea):
        s = self.scores(idea)
        return (self.rows[s[0][1]], s[0][2], s[0][3]) if s else (None, 0.0, 0.0)
    def is_dup(self, idea):
        s = self.scores(idea)
        if not s: return False, None, 0.0, 0.0
        best, i, sq, sr, ov, sh = s[0]; r = self.rows[i]
        exact = norm(r.get("question")) == norm(idea.get("question"))
        dup = exact or sq >= TEXT_DUP or sr >= REWARD_DUP or (sh >= 2 and ov >= 0.75)
        idea["_near"] = [self.rows[j]["id"] for b, j, *_ in s if b >= 0.40 and self.rows[j].get("id")]
        return dup, r, sq, sr

def next_id(rows, prefix="I"):
    n = max([int(r["id"][1:]) for r in rows if re.match(rf"^{prefix}\d+$", r["id"])] + [0])
    return f"{prefix}{n + 1:06d}"

def add(new, origin=None, quiet=False):
    rows = load(); idx = Index(rows); acc, rej = [], []
    for it in new:
        if not it.get("question"): rej.append((it, "no question")); continue
        dup, r, sq, sr = idx.is_dup(it)
        if dup:
            it.pop("_near", None)
            rej.append((it, f"duplicate of {r['id']} (text {sq:.2f}, reward {sr:.2f}): {r['question'][:70]}"))
            # an alternative hook for an existing idea stays linked to it
            if it.get("hooks"): r.setdefault("hooks", []).extend(h for h in it["hooks"] if h not in r.get("hooks", []))
            continue
        it = {"id": next_id(rows), "stage": it.get("stage", "raw"), "origin": origin or it.get("origin", "manual"),
              "added": datetime.date.today().isoformat(), **{k: v for k, v in it.items() if k not in ("id",)}}
        near = it.pop("_near", [])
        if near: it["near"] = near  # semantic check pending: producer judges before 'filtered'
        rows.append(it); acc.append(it); idx.append(it)
    save(rows)
    if not quiet:
        print(f"accepted {len(acc)}, rejected {len(rej)}")
        for it, why in rej: print("  REJECT", it.get("question", "")[:70], "->", why)
    return acc, rej

def seed():
    """Originality memory: everything the channel already has or did becomes a bank row, so new ideas dedupe against it."""
    items = []
    for p in sorted(os.listdir(f"{ROOT}/videos")):
        if not p.startswith("xr"): continue
        try: m = json.load(open(f"{ROOT}/videos/{p}/meta.json"))
        except Exception: continue
        items.append({"question": m.get("title", p), "angle": m.get("human_angle", "") if isinstance(m.get("human_angle"), str) else "",
                      "reward": re.sub(r"https?://\\S+|#\\w+", " ", m.get("description", ""))[:300],
                      "category": m.get("category", ""), "stage": "produced", "video_id": p.split("-")[0], "origin": "published_video"})
    lab = json.load(open(f"{ROOT}/topics/LAB_QUEUE.json"))["items"]
    for x in lab:
        st = {"done": "produced", "dropped": "rejected", "claimed": "ready"}.get(x.get("status"), "researched" if x.get("verification") == "confirmada" else "finalist")
        items.append({"question": x.get("hook", ""), "angle": x.get("title_es", ""), "mechanism": x.get("mechanism", ""), "reward": x.get("mechanism", ""),
                      "stage": st, "lab_id": x.get("lab_id"), "sources": x.get("sources_checked", []), "origin": "LAB_QUEUE",
                      **({"reject_reason": x.get("drop_reason", "dropped in LAB")} if st == "rejected" else {})})
    q3 = json.load(open(f"{ROOT}/topics/queue_v3.json"))
    for x in q3["items"]:
        items.append({"question": x.get("hook", "") or x.get("title_es", ""), "angle": x.get("title_es", ""), "reward": x.get("reveal", ""),
                      "stage": "produced" if x.get("status") == "done" else "filtered", "origin": "queue_v3"})
    for x in q3.get("dropped_low_score", []):
        if isinstance(x, dict):
            items.append({"question": x.get("hook", "") or x.get("title_es", ""), "angle": x.get("title_es", ""), "reward": x.get("reveal", ""),
                          "stage": "rejected", "reject_reason": "queue_v3 below cut (boring/low viral)", "origin": "queue_v3_dropped"})
    for l in open(f"{ROOT}/topics/BANK_2.txt", encoding="utf-8"):
        mm = re.match(r"^\d+\s+\d\d/\d\d\s+(.*?)\s*[“\"](.+?)[”\"]", l)
        if mm: items.append({"question": mm.group(2), "angle": mm.group(1), "stage": "filtered", "origin": "BANK_2"})
    # seeding keeps the first of each duplicate cluster (published videos first), so later sources dedupe against them
    acc, rej = add(items, quiet=True)
    print(f"seeded {len(acc)} distinct ideas from {len(items)} rows ({len(rej)} duplicates merged)")

def stats():
    rows = load(); from collections import Counter
    st = Counter(r["stage"] if r["stage"] in STAGES else r["stage"] for r in rows)
    orig = Counter(r.get("origin") for r in rows); cat = Counter(r.get("category") or "?" for r in rows if r.get("origin") == "idea_engine")
    print(f"TOTAL distinct ideas in bank: {len(rows)}  (target 100,000 conceptually different; hooks are NOT counted)")
    print("by stage:", dict(st)); print("by origin:", dict(orig))
    if cat: print("idea_engine categories:", dict(cat.most_common()))
    print("original ideas generated by the engine (excl. imported):", sum(v for k, v in orig.items() if k == "idea_engine"))

def advance(iid, stage, kv):
    rows = load(); r = next((x for x in rows if x["id"] == iid), None)
    if not r: sys.exit(f"{iid} not found")
    if stage != "rejected":
        if stage not in STAGES: sys.exit(f"stage must be one of {STAGES} or rejected")
        if r["stage"] in STAGES and STAGES.index(stage) < STAGES.index(r["stage"]): sys.exit("cannot move backwards")
        need = {"hooked": ["hooks"], "finalist": ["score"], "researched": ["sources"], "ready": ["xr3_ready"]}.get(stage, [])
        for k, v in kv.items():
            try: r[k] = json.loads(v)
            except Exception: r[k] = v
        miss = [k for k in need if not r.get(k)]
        if stage == "hooked" and len(r.get("hooks", [])) < 20: miss.append("hooks>=20")
        if stage == "filtered" and r.get("near") and not r.get("near_ok"): miss.append("near_ok (judge the near neighbours " + ",".join(r["near"]) + " first)")
        if stage == "researched" and len(r.get("sources", [])) < 2: miss.append("sources>=2")
        if miss: sys.exit(f"cannot advance to {stage}: missing {miss}")
    else:
        r["reject_reason"] = kv.get("reason") or sys.exit("reject needs reason=...")
    r["stage"] = stage; r.setdefault("history", []).append([datetime.datetime.utcnow().isoformat(timespec="minutes") + "Z", stage])
    save(rows); print(iid, "->", stage)

def promote(iid):
    rows = load(); r = next((x for x in rows if x["id"] == iid), None)
    if not r or r["stage"] not in ("finalist", "researched"): sys.exit("only finalist/researched ideas can be promoted")
    if len(r.get("sources", [])) < 2: sys.exit("needs >= 2 verified sources first (SYSTEM_3 §5)")
    p = f"{ROOT}/topics/LAB_QUEUE.json"; q = json.load(open(p))
    rank = max(x.get("rank", 0) for x in q["items"]) + 1
    q["items"].append({"rank": rank, "lab_id": iid, "title_es": r.get("angle", ""), "hook": r.get("hooks", [r["question"]])[0],
                       "first_frame": r.get("first_frame", ""), "mechanism": r.get("mechanism", r.get("reward", "")), "visual": r.get("visual", ""),
                       "score": r.get("score"), "novelty": r.get("novelty"), "verification": "confirmada", "sources_checked": r["sources"],
                       "note": f"System 3.0 idea {iid}; xr3.json required", "status": "todo"})
    json.dump(q, open(p, "w"), ensure_ascii=False, indent=1); advance(iid, "researched", {}) if r["stage"] == "finalist" else None
    print(f"{iid} promoted to LAB_QUEUE rank {rank}")

if __name__ == "__main__":
    a = sys.argv[1:] or ["stats"]
    if a[0] == "seed": seed()
    elif a[0] == "add": add([json.loads(l) for l in open(a[1], encoding="utf-8") if l.strip()], origin=(a[2] if len(a) > 2 else None))
    elif a[0] == "check":
        ix = Index(load()); idea = {"question": a[1], "reward": a[2] if len(a) > 2 else ""}
        dup, r, sq, sr = ix.is_dup(idea)
        print(("DUPLICATE of " + r["id"] + ": " + r["question"]) if dup else "original", f"(text {sq:.2f}, reward {sr:.2f})")
        for b, j, q_, r_, ov, sh in ix.scores(idea): print(f"  near {ix.rows[j]['id']} score {b:.2f} (text {q_:.2f}, reward {r_:.2f}, words {sh}/{ov:.2f}): {ix.rows[j]['question'][:80]}")
        sys.exit(1 if dup else 0)
    elif a[0] == "stats": stats()
    elif a[0] == "advance": advance(a[1], a[2], dict(x.split("=", 1) for x in a[3:]))
    elif a[0] == "promote": promote(a[1])
    else: print(__doc__)
