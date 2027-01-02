"""VARIETY GATE (owner 2/1/2027: "videos más largos, que arranquen diferente, que arranque con una pregunta para pensar una cada tanto, que mantenga identidad pero mueva muchísimo el sistema en masa que tenemos").
The pictures already changed from video to video; the SCRIPTS did not (xr063-xr082: 20 of 20 rest on a study, 17 of 20 ask the question in the first 12 %).
This measures the skeleton of the script, not the topic, and compares it with the previous videos. Forms and plan: topics/FORMAS.md.
  python3 tools/variety.py table          # skeleton of every script from xr063
  python3 tools/variety.py check <id>     # exit 2 until the form is declared and differs (part of director.py from xr083)
  python3 tools/variety.py order <id> ... # planned publishing order: exit 2 if 3 classic ones go in a row
Run it on the script BEFORE recording voices. It compares shapes only: whether the video is good is judged by the reviewers."""
import json, os, re, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FROM, START = 83, 63
MAX_FIRST, MAX_TWO = 10, 18   # words: the opening is understood in one reading
# form: (openings allowed, lengths allowed, where the evidence may enter)
FORMS = {
 "pregunta_para_pensar": ({"question"}, {"short", "medium"}, {"early", "mid", "late", "none"}),
 "historia_real":        ({"scene", "voice", "number"}, {"medium", "long"}, {"mid", "late", "none"}),
 "probalo_vos":          ({"command", "question"}, {"short", "medium"}, {"mid", "late", "none"}),
 "sospechosos":          ({"scene", "voice", "you"}, {"medium", "long"}, {"early", "mid", "late"}),
 "viaje_en_el_tiempo":   ({"scene", "number", "voice"}, {"medium", "long"}, {"mid", "late", "none"}),
 "discusion":            ({"voice"}, {"short", "medium"}, {"early", "mid", "late"}),
 "demostracion":         ({"scene", "number", "command"}, {"short", "medium"}, {"early", "mid", "late", "none"}),
 "carta":                ({"scene", "you"}, {"short", "medium"}, {"late", "none"}),
 "pregunta_y_estudio":   ({"question", "you", "voice", "scene", "command", "number"}, {"short", "medium", "long"}, {"early", "mid"}),
}
TAG = re.compile(r"\[[^\]]*\]")
STUDY = re.compile(r"\b(scientists?|researchers?|stud(y|ies)|survey|experiment|psychologists?)\b|\bwere asked\b", re.I)
CMD = re.compile(r"^(please )?(imagine|check|think|look|pick|choose|try|listen|count|put|close|hold|picture|don'?t|touch|say|stop|watch|raise|read)\b", re.I)
NUM = re.compile(r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion)\b", re.I)
def num(v): m = re.match(r"xr(\d+)", v); return int(m[1]) if m else 0
def load(v, f):
    p = f"{ROOT}/videos/{v}/{f}"; return json.load(open(p)) if os.path.exists(p) else None
def lines(s): return [(TAG.sub(" ", x[0]).replace("’", "'").strip(), x[2] if len(x) > 2 and x[2] else "", x[0]) for x in s["sentences"] if not (len(x) > 3 and x[3] == "drop")]
def where(p): return "none" if p is None else "early" if p <= .35 else "mid" if p <= .65 else "late"
def shape(s):
    L = lines(s); n = sum(len(t.split()) for t, _, _ in L) or 1; at = 0; q = st = None; qt = ""
    for t, _, _ in L:
        if q is None and "?" in t: q, qt = at / n, t
        if st is None and STUDY.search(t): st = at / n
        at += len(t.split())
    f, who, _ = L[0]; who = "" if who.startswith("narrator") else who
    o = "voice" if who else "question" if "?" in f else "command" if CMD.match(f) else "you" if re.search(r"\b(you|your|you're|you've|you'd)\b", f, re.I) else "number" if NUM.search(f) else "scene"
    e, _, er = L[-1]
    return {"open": o, "ask": "none" if q is None else "start" if q <= .15 else "middle" if q <= .6 else "end", "evidence": where(st),
            "length": "short" if n < 107 else "medium" if n < 180 else "long",   # measured on finished videos: ~0.42 s per word, so 45 s and 75 s
            "end": "question" if "?" in e else "soft" if re.search(r"soft|whisper", er, re.I) else "plain", "logo_line": "Stories X-Ray" in " ".join(t for t, _, _ in L),
            "voices": len({re.sub(r"_[b-z]$", "", w) for _, w, _ in L if w and not w.startswith("narrator")}) + 1, "so_why": bool(re.match(r"(so|but|okay)\b.*\?", qt, re.I)), "_words": n}
def classic(h): return h["ask"] == "start" and h["evidence"] == "early"
def all_ids(): return sorted((v for v in os.listdir(f"{ROOT}/videos") if num(v) >= START and load(v, "script.json")), key=num)
def check(v):
    if num(v) < FROM: return []
    s = load(v, "script.json")
    if not s: return ["variety:script_missing"]
    h, f, e = shape(s), load(v, "form.json") or {}, []
    F = f.get("form")
    if F not in FORMS: return [f"variety:form.json_missing_or_unknown_form({'|'.join(FORMS)}; topics/FORMAS.md)"]
    for k, m in (("why_this_topic", 25), ("what_keeps_them", 25), ("ending", 10)):
        if len(str(f.get(k) or "").strip()) < m: e.append(f"variety:{k}_missing")
    for k, ok in zip(("open", "length", "evidence"), FORMS[F]):
        if h[k] not in ok: e.append(f"variety:{F}_cannot_have_{k}={h[k]}(allowed: {'|'.join(sorted(ok))})")
    # owner 2/1/2027 10:45: "que se entienda, no sea tan complicado el inicio... si es ultra complicado la gente se va"
    T = [t for t, _, _ in lines(s)[:2]]; W = [re.findall(r"[A-Za-z0-9'-]+", t) for t in T]
    if len(W[0]) > MAX_FIRST: e.append(f"opening:first_sentence_{len(W[0])}_words(max {MAX_FIRST})")
    if sum(map(len, W)) > MAX_TWO: e.append(f"opening:first_two_sentences_{sum(map(len, W))}_words(max {MAX_TWO})")
    e += [f"opening:hard_word:{w}" for t in W for w in t if len(w) >= 11 and "-" not in w]
    c = f.get("cold_read") or {}   # somebody who knows nothing reads ONLY the first two sentences
    if len(str(c.get("understood") or "")) < 15 or not c.get("by") or c.get("had_to_think_twice") is not False: e.append("opening:cold_read_missing_or_not_clear(form.json cold_read: understood, had_to_think_twice=false, by)")
    P = [x for x in all_ids() if num(x) < num(v)][-4:]; H = [(x, shape(load(x, "script.json"))) for x in P]
    e += [f"variety:form_already_used_in_{x}" for x in P[-3:] if (load(x, "form.json") or {}).get("form", "pregunta_y_estudio") == F]
    if classic(h) and any(classic(y) for _, y in H[-3:]): e.append("variety:question_first_then_a_study_again(max 1 in 4)")
    if H and h["open"] == H[-1][1]["open"]: e.append(f"variety:opens_like_{H[-1][0]}({h['open']})")
    if h["open"] == "question" and any(y["open"] == "question" for _, y in H[-3:]): e.append("variety:opening_question_again(one every 4 or more)")
    if len(H) > 1 and all(y["length"] == h["length"] for _, y in H[-2:]): e.append(f"variety:third_{h['length']}_video_in_a_row")
    K = [k for k in h if not k.startswith("_")]
    for x, y in H[-3:]:
        eq = [k for k in K if h[k] == y[k]]
        if len(eq) >= 6: e.append(f"variety:same_skeleton_as_{x}:{','.join(eq)}")
    return e
def order(ids):
    r, e = [], []
    for v in ids:
        v = next((x for x in all_ids() if x.startswith(v)), v); s = load(v, "script.json")
        r = r + [v] if s and classic(shape(s)) else []
        if len(r) >= 3: e.append("classic_in_a_row:" + ",".join(r))
    return e
if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "table":
        for v in all_ids():
            h = shape(load(v, "script.json")); print(f"{v[:28]:28} {'CLASSIC' if classic(h) else '':8}" + " ".join(f"{k}={x}" for k, x in h.items()))
    elif c in ("check", "order") and len(sys.argv) > 2:
        e = check(sys.argv[2]) if c == "check" else order(sys.argv[2:]); print("\n".join(e) if e else "PASS"); sys.exit(2 if e else 0)
    else: sys.exit(__doc__)
