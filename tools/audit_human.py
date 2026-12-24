#!/usr/bin/env python3
"""Auditoría de "canal humano" (HUMAN.md).

Mira los últimos N videos de publish/ (y su carpeta videos/) y marca lo que
YouTube puede leer como contenido en serie / plantilla (política "inauthentic
content"): miniaturas casi iguales, títulos y comentarios fijados con la misma
fórmula, guiones que arrancan o cierran igual, poca variedad de narrador,
gancho o duración, horarios idénticos, datos de personas reales y la marca de
contenido sintético.

Uso:
  python tools/audit_human.py            # últimos 10, informe en out/human_audit.md + .json
  python tools/audit_human.py -n 15
  python tools/audit_human.py --context         # cómo viene el canal: forma de títulos, largo y forma de
                                                # descripciones y tipo de fijado de los últimos 8 (leer ANTES de escribir)
  python tools/audit_human.py --id xr014-algo   # chequea un video nuevo contra los anteriores
                                                # (sale con código 2 si hay un ROJO)
Solo lee archivos del repo; no toca YouTube ni Make.
"""
import argparse, glob, json, os, re, sys
from collections import Counter
from itertools import combinations

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")

def load(p):
    try:
        with open(p) as f:
            return json.load(f)
    except Exception:
        return None

def dhash(path, size=16):
    from PIL import Image
    im = Image.open(path).convert("L").resize((size + 1, size))
    px = list(im.tobytes())
    bits = []
    for y in range(size):
        row = px[y * (size + 1):(y + 1) * (size + 1)]
        bits += [row[x] > row[x + 1] for x in range(size)]
    return bits

def colorsig(path):
    from PIL import Image
    im = Image.open(path).convert("RGB").resize((8, 14))
    b = im.tobytes(); return [tuple(b[i:i+3]) for i in range(0, len(b), 3)]

def thumb_text_zone(path):
    """Zona del texto grande de la miniatura ('arriba'/'medio'/'abajo', o None si no se distingue).
    Busca píxeles claros pegados a borde negro grueso (letra de thumbnail.py con stroke 18 px)."""
    from PIL import Image, ImageChops, ImageFilter
    im = Image.open(path).convert("L").resize((270, 480))
    thick = im.point(lambda v: 255 if v < 30 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5))
    txt = ImageChops.multiply(thick, im.point(lambda v: 255 if v > 200 else 0))
    def band(a, b):
        c = txt.crop((0, int(480 * a), 270, int(480 * b)))
        return c.histogram()[255] / (c.size[0] * c.size[1])
    vals = [band(0.05, 0.38), band(0.38, 0.6), band(0.6, 0.78)]
    if max(vals) < 0.002:
        return None
    return ("arriba", "medio", "abajo")[vals.index(max(vals))]

def ham(a, b):
    return sum(x != y for x, y in zip(a, b)) / len(a)

def colordist(a, b):
    d = sum(abs(p[i] - q[i]) for p, q in zip(a, b) for i in range(3))
    return d / (len(a) * 3 * 255)

def opener(text, n=2):
    t = re.sub(r"^(honest(ly)?( question)?|be honest|real talk|quick question)\b", "be honest", (text or "").strip().lower())
    text = t
    w = re.findall(r"[a-z0-9']+", re.sub(r"\[[^\]]*\]", "", (text or "").lower()))
    return " ".join(w[:n])

def items(limit, only=None):
    out = []
    for d in sorted(glob.glob(os.path.join(ROOT, "publish", "xr*"))):
        vid = os.path.basename(d)
        m = load(os.path.join(d, "metadata.json")) or {}
        if m.get("status") == "hold" and vid != only:
            continue
        vm = load(os.path.join(ROOT, "videos", vid, "meta.json")) or {}
        sc = load(os.path.join(ROOT, "videos", vid, "script.json")) or {}
        sents = [s[0] if isinstance(s, list) else str(s) for s in sc.get("sentences", []) if not (isinstance(s, list) and len(s) > 3 and s[3] == "drop")]
        out.append({
            "id": vid, "title": m.get("title", ""), "pinned": m.get("pinned_comment", ""),
            "desc": m.get("description", ""), "tags": m.get("tags", []),
            "time": m.get("publish_time_local") or m.get("publish_at_local") or "",
            "dur": m.get("duration_s"), "exp": vm.get("experiment") or m.get("experiment") or {},
            "synthetic": m.get("altered_or_synthetic_realistic"),
            "thumb": os.path.join(d, "thumb.jpg") if os.path.exists(os.path.join(d, "thumb.jpg")) else None,
            "first": sents[0] if sents else "", "last": sents[-1] if sents else "",
            "sents": sents, "style": vm.get("render_style", "toon"),
            "thumbcfg": vm.get("thumbnail") or m.get("thumbnail") or {},
            "angle": m.get("human_angle") or vm.get("human_angle") or "",
            "sources": [x for x in m.get("sources", []) if str(x.get("url", "")).startswith("https://")], "mirror_fiction": m.get("series") == "THE MIRROR" and m.get("fiction") is True,
            "promise": m.get("promise_check") or "",
            "sensitive_review": m.get("sensitive_review") or "",
        })
    if only:
        target = [x for x in out if x["id"] == only]
        # compara contra los videos ANTERIORES al auditado (orden de producción), no contra los que vinieron después
        rest = [x for x in out if x["id"] < only][-limit:]
        return rest + target
    return out[-limit:]

def audit(vs, focus=None):
    F = []  # (nivel, regla, detalle, ids)
    def flag(level, rule, detail, ids):
        if focus and focus not in ids:
            return
        F.append({"level": level, "rule": rule, "detail": detail, "ids": ids})

    # 1. Miniaturas casi iguales (estructura y color)
    th = [(v["id"], dhash(v["thumb"]), colorsig(v["thumb"])) for v in vs if v["thumb"]]
    near = []
    for (a, ha, ca), (b, hb, cb) in combinations(th, 2):
        hd, cd = ham(ha, hb), colordist(ca, cb)
        if hd < 0.30 and cd < 0.12:
            near.append((a, b, round(hd, 2), round(cd, 2)))
    for a, b, hd, cd in near:
        flag("ROJO" if hd < 0.2 else "AMARILLO", "miniaturas casi iguales",
             f"estructura {hd} / color {cd} (0 = idénticas)", [a, b])
    # misma receta de miniatura (círculo + rayos + sello) en todos
    recipe = Counter(tuple(k for k in ("circle", "rays", "badge") if v["thumbcfg"].get(k)) for v in vs if v["thumbcfg"])
    if recipe and recipe.most_common(1)[0][1] >= max(4, int(0.8 * len(vs))):
        flag("AMARILLO", "misma receta de miniatura",
             f"{recipe.most_common(1)[0][1]}/{len(vs)} usan {'+'.join(recipe.most_common(1)[0][0]) or 'nada'}: rotar diseños (HUMAN.md §2)",
             [v["id"] for v in vs])
    # mismas posiciones de texto/sello
    pos = Counter((v["thumbcfg"].get("text_y", 0) // 300, v["thumbcfg"].get("badge_x", 0) // 300) for v in vs if v["thumbcfg"])
    if pos and len(vs) >= 5 and pos.most_common(1)[0][1] >= 0.6 * len(vs):
        flag("AMARILLO", "texto y sello siempre en el mismo lugar", str(pos.most_common(1)[0]), [v["id"] for v in vs])
    # posición REAL del texto, medida en la imagen (auditoría 4/12/2026: `text_y` no sirve, thumbnail.py lo
    # mueve por `protect`; texto ARRIBA en 12 de 13 miniaturas xr024–xr036, cuarta auditoría seguida).
    # 3 seguidos con el texto en la misma zona = ROJO (HUMAN.md §2: variar lado del texto).
    zoned = [(v["id"], thumb_text_zone(v["thumb"])) for v in vs if v["thumb"]]
    runs, run = [], []
    for vid, z in zoned:
        if run and z and run[-1][1] == z:
            run.append((vid, z))
        else:
            runs.append(run); run = [(vid, z)] if z else []
    runs.append(run)
    for run in runs:
        if len(run) >= 3:
            flag("ROJO", "texto de miniatura en la misma zona 3 seguidos",
                 f"texto {run[-1][1]} en {len(run)} seguidas (HUMAN.md §2: máx. 2)", [x[0] for x in run])

    # tipografía (HUMAN.md §2, 5/12/2026): desde xr038, al menos 1 de cada 3 miniaturas con Space Grotesk.
    # Auditoría 5/12: Anton en xr036, xr037, xr040 y xr042 (la única Space Grotesk, xr039, quedó en hold).
    ft = [v for v in vs if v["thumb"] and v["id"] >= "xr038"]
    for i in range(len(ft) - 2):
        win = ft[i:i + 3]
        if not any(str(x["thumbcfg"].get("font", "")).lower() == "space-grotesk" for x in win):
            flag("ROJO", "tipografía de miniatura repetida",
                 "3 seguidas sin Space Grotesk (HUMAN.md §2: 1 de cada 3): poner \"font\": \"space-grotesk\" en thumbnail",
                 [x["id"] for x in win])

    # 2. Fórmulas repetidas en textos
    def repeated(field, label, n=2, k=3, level="AMARILLO"):
        c = Counter(opener(v[field], n) for v in vs if v[field])
        for op, cnt in c.items():
            if op and cnt >= k:
                flag(level, f"{label} arrancan igual", f"\"{op}…\" en {cnt} videos",
                     [v["id"] for v in vs if opener(v[field], n) == op])
    repeated("pinned", "comentarios fijados", 2, 3)
    repeated("title", "títulos", 2, 3)
    # molde de título: "Dato (aclaración entre paréntesis)" en 3+ de los últimos 5 (auditoría 24/11/2026)
    last5 = vs[-5:]
    par = [v["id"] for v in last5 if re.search(r"\([^)]{3,}\)\s*\S{0,3}\s*$", v["title"].strip())]
    if len(par) >= 3:
        flag("AMARILLO", "títulos con el mismo molde",
             f"{len(par)} de los últimos 5 terminan con '(…)': escribir el próximo sin paréntesis (HUMAN.md §2)", par)
    # mayúsculas de título (dueña, 27/11/2026): todos en Title Case perfecto se ve automático. Mezclar con oraciones normales y minúsculas.
    def title_case(t):
        w = [x for x in re.findall(r"[A-Za-z][A-Za-z']*", t) if len(x) > 3]
        return len(w) >= 3 and sum(x[0].isupper() for x in w) / len(w) > 0.85
    tc = [v["id"] for v in last5 if title_case(v["title"])]
    if len(tc) >= 3:
        flag("AMARILLO", "títulos todos en Title Case",
             f"{len(tc)} de los últimos 5 con Mayúscula En Cada Palabra: escribir el próximo como oración normal o en minúsculas (HUMAN.md §2)", tc)
    won = [v["id"] for v in last5 if re.search(r"won'?t save you", v["title"], re.I)]
    if len(won) >= 2:
        flag("AMARILLO", "títulos con el mismo molde", f"{len(won)} de los últimos 5 con \"won't save you\"", won)
    repeated("first", "guiones", 2, 3)
    repeated("last", "cierres de guion", 2, 3)
    repeated("desc", "descripciones", 3, 3)
    # Moldes que no se ven en las 2 primeras palabras (auditoría 28/11/2026: "X won't save you." abrió 5 seguidos,
    # "[whispers] …" cerró 6 seguidos, fijados "The <animal> has asked us…" 7 seguidos). HUMAN.md §1: no repetir
    # la fórmula de apertura ni de cierre de los últimos 5 -> 3+ de los últimos 5 con la misma = ROJO.
    def strip_tags(s):
        return re.sub(r"\[[^\]]*\]", "", s or "").strip()
    def open_tail(v):
        w = re.findall(r"[a-z0-9']+", strip_tags(v["first"]).lower())
        return " ".join(w[-3:]) if len(w) >= 4 else ""
    def close_tag(v):
        m = re.match(r"\s*\[([^\]]+)\]", v["last"] or "")
        return m.group(1).lower() if m else ""
    def pinned_mold(v):
        p = (v["pinned"] or "").lower()
        if re.search(r"\b(has|have) asked (us|me)\b|would like (you )?to know|wants you to know|would like to remind", p):
            return "personaje que 'pide' algo (has asked us / would like to know)"
        # auditoría 5/12/2026: pedido de temas "tell us / we'll X-ray the next…" en xr036, xr038, xr040, xr042
        if re.search(r"x-?ray (it|the next|this)|under the x-?ray|tell us the situation|we'?ll x-?ray", p):
            return "pedido de temas para 'ponerlo bajo el X-ray'"
        if re.search(r"^(be honest|honest(ly)?( question)?|real talk)\b", p.strip()):
            return "arranque 'Be honest' (prohibido desde 19/11)"
        if re.search(r"\b(did not|didn't)\.?\s*$", p.strip()) or re.search(r"\byou didn't\b|\byour friend did not\b", p):
            return "'X did. You didn't.'"
        return ""
    def desc_mold(v):
        d = (v["desc"] or "").split("\n")[0].lower()
        m = re.search(r"\b(settled|tested) by (physics|the [a-z]+)", d) or re.search(r"advice nobody (asked for|needed)", d)
        return m.group(0) if m else ""
    for sig, label in ((open_tail, "aperturas con el mismo final"), (close_tag, "cierres con la misma etiqueta"),
                       (pinned_mold, "comentarios fijados con el mismo molde"), (desc_mold, "descripciones con el mismo molde")):
        c = Counter(sig(v) for v in last5)
        for s, cnt in c.items():
            if s and cnt >= 3:
                flag("ROJO", label, f"\"{s}\" en {cnt} de los últimos 5 (HUMAN.md §1–2: máx. 2)",
                     [v["id"] for v in last5 if sig(v) == s])
    # cierres pidiendo lo mismo (send/share/comment/follow)
    cta = Counter(next((w for w in ("send", "share", "comment", "follow", "subscribe", "tag") if w in v["last"].lower()), "") for v in vs)
    for w, cnt in cta.items():
        if w and cnt >= 4:
            flag("AMARILLO", "mismo llamado al final", f"\"{w}\" en {cnt} de {len(vs)} cierres", [v["id"] for v in vs if w in v["last"].lower()])
    # exceso de signos y etiquetas de actuación (suena a plantilla gritada)
    for v in vs:
        if v["sents"]:
            ex = sum(s.count("!") for s in v["sents"]) / len(v["sents"])
            tags = sum(len(re.findall(r"\[[^\]]+\]", s)) for s in v["sents"])
            if ex > 0.7:
                flag("AMARILLO", "guion gritado", f"{ex:.1f} '!' por frase (máx. 0,5)", [v["id"]])
            if tags > 4:
                flag("AMARILLO", "demasiadas etiquetas de actuación", f"{tags} (máx. 4)", [v["id"]])
    # tags casi iguales
    for a, b in combinations(vs, 2):
        A, B = set(map(str.lower, a["tags"])), set(map(str.lower, b["tags"]))
        if A and B and len(A & B) / len(A | B) > 0.5:
            flag("AMARILLO", "tags casi iguales", f"{len(A & B)} en común", [a["id"], b["id"]])

    # 3. Variedad de producción
    def variety(key, label, minimum):
        vals = [str(v["exp"].get(key)) for v in vs if v["exp"].get(key)]
        if len(vals) >= 5 and len(set(vals)) < minimum:
            flag("AMARILLO", f"poca variedad de {label}", f"{dict(Counter(vals))}", [v["id"] for v in vs])
    variety("voice", "narrador", 3)
    variety("hook_type", "tipo de gancho", 3)
    durs = [v["dur"] for v in vs if v["dur"]]
    if len(durs) >= 5 and max(durs) - min(durs) < 8:
        flag("AMARILLO", "duraciones casi iguales", f"{min(durs):.0f}–{max(durs):.0f} s", [v["id"] for v in vs])
    times = Counter(v["time"][:5] for v in vs if v["time"])
    if times and times.most_common(1)[0][1] >= 4:
        flag("AMARILLO", "misma hora de publicación", str(times.most_common(1)[0]), [v["id"] for v in vs])

    # 4. Personas reales y contenido sintético
    for v in vs:
        if v["synthetic"] is None:
            flag("ROJO", "falta altered_or_synthetic_realistic", "definirlo (HUMAN.md §5)", [v["id"]])
        if v["style"] == "pro" and v["synthetic"] is False and re.search(r"\b(real|footage|photo|cctv|news)\b", v["desc"].lower()):
            flag("AMARILLO", "revisar etiqueta de contenido sintético",
                 "estilo realista + descripción que sugiere imágenes reales", [v["id"]])
    # 5. Valor propio (YPP "inauthentic content": falta de valor creativo/educativo). Owner 23/11/2026.
    #    Para el video nuevo (--id) es ROJO; en la auditoría general del canal, AMARILLO.
    lvl = "ROJO" if focus else "AMARILLO"
    ADVICE = re.compile(r"\b(you should (take|buy|invest|stop taking|try)|cure[sd]?|treat(ment|s)? for|dosage|"
                        r"guaranteed (profit|returns)|buy (this|now)|invest in|financial advice|lose \d+ (lb|pounds|kg))\b")
    SENS = re.compile(r"\b(cancer|diabetes|depress\w*|suicid\w*|vaccin\w*|medication|pill|drug|stock|crypto|bitcoin|"
                      r"invest\w*|loan|debt|election|shooting|war|terror\w*|lawsuit)\b")
    for v in vs:
        if len(v["angle"].strip()) < 40:
            flag(lvl, "sin ángulo propio", "human_angle vacío o corto: ¿qué aporta que no esté en Wikipedia?", [v["id"]])
        if len(v["sources"]) < 2 and not v.get("mirror_fiction"):   # owner 28/11/2026: THE MIRROR is fiction, nothing to source
            flag(lvl, "menos de 2 fuentes https", "datos verificados con 2+ fuentes (BLINDAJE_YPP)", [v["id"]])
        if focus and len(v["promise"].strip()) < 20:
            flag("ROJO", "falta promise_check",
                 "anotar en qué segundo el video cumple lo que prometen título y miniatura", [v["id"]])
        text = " ".join([v["title"], v["desc"][:400]] + v["sents"]).lower()
        if ADVICE.search(text) and not v["sensitive_review"]:
            flag(lvl, "consejo en tema sensible", f"\"{ADVICE.search(text).group(0)}\": un narrador IA no da consejos de salud/dinero; reescribir o sensitive_review", [v["id"]])
        elif focus and SENS.search(text) and not v["sensitive_review"]:
            flag("AMARILLO", "tema sensible", f"\"{SENS.search(text).group(0)}\": tono de curiosidad, fuentes serias, nada de 'experto'", [v["id"]])
    # 7. Metadatos únicos de verdad (dueño, 14/12/2026: "todos los videos con diversos tipos de comentarios,
    #    descripciones y cosas así; no quiero que YouTube me baje nada"). Las reglas de arriba miran las primeras
    #    palabras; esto mira el texto entero y la forma.
    def body(d):  # descripción sin bloque de fuentes, links ni hashtags
        d = re.split(r"\n\s*sources?\s*:", d or "", flags=re.I)[0]
        return re.sub(r"https?://\S+|#\w+", "", d).lower()
    def shingles(t, k):
        w = re.findall(r"[a-z0-9']+", t or "")
        return {" ".join(w[i:i + k]) for i in range(len(w) - k + 1)}
    def jac(a, b):
        return len(a & b) / len(a | b) if a and b else 0.0
    pool = items(30, focus) if focus else vs
    tgt = {focus} if focus else {v["id"] for v in pool}
    for a, b in combinations(pool, 2):
        if not ({a["id"], b["id"]} & tgt):
            continue
        dj = jac(shingles(body(a["desc"]), 4), shingles(body(b["desc"]), 4))
        if dj > 0.12:
            flag("ROJO" if dj > 0.2 else "AMARILLO", "descripciones parecidas en el texto",
                 f"{dj:.2f} de frases de 4 palabras en común (máx. 0,12): reescribir con otras palabras y otra forma", [a["id"], b["id"]])
        pj = jac(shingles(a["pinned"].lower(), 3), shingles(b["pinned"].lower(), 3))
        if pj > 0.25:
            flag("ROJO", "comentarios fijados parecidos", f"{pj:.2f} en común (máx. 0,25)", [a["id"], b["id"]])
    # forma de la primera línea de la descripción: no 3 de los últimos 5 con la misma primera palabra
    # (14/12/2026: xr047–xr052 arrancan casi todas con "Why …?"). La keyword puede ir en la primera línea sin abrirla.
    fw = lambda v: (re.findall(r"[a-z']+", (v["desc"] or "").split("\n")[0].lower()) or [""])[0]
    c = Counter(fw(v) for v in last5)
    for w, cnt in c.items():
        if w and cnt >= 3:
            flag("ROJO", "descripciones que abren con la misma palabra",
                 f"\"{w.capitalize()} …\" en {cnt} de los últimos 5 (máx. 2): abrir con la escena, un dato, una cifra o una frase corta, y meter la keyword después",
                 [v["id"] for v in last5 if fw(v) == w])
    tw = lambda v: (re.findall(r"[a-z']+", (v["title"] or "").lower()) or [""])[0]
    c = Counter(tw(v) for v in last5)
    for w, cnt in c.items():
        if w in ("why", "how", "what", "this", "your", "you", "the") and cnt >= 3:
            flag("AMARILLO", "títulos que abren con la misma palabra", f"\"{w}\" en {cnt} de los últimos 5", [v["id"] for v in last5 if tw(v) == w])
    # tipo de comentario fijado: rotar pregunta / dato extra / reto "probalo" / opinión. Máx. 3 seguidos del mismo tipo.
    def ptype(p):
        p = (p or "").strip().lower()
        if not p: return ""
        if re.search(r"\b(try (it|this)|next time you|right now|go (check|look))\b", p): return "reto"
        if p.endswith("?"): return "pregunta"
        if re.search(r"\b(i think|honestly|my take|unpopular)\b", p): return "opinión"
        return "dato"
    seq = [(v["id"], ptype(v["pinned"])) for v in vs if v["pinned"]]
    runs4 = [seq[i:i + 4] for i in range(len(seq) - 3) if seq[i][1] and all(t == seq[i][1] for _, t in seq[i:i + 4])]
    for win in runs4[-1:]:  # solo la racha más reciente
        if True:
            flag("ROJO" if focus else "AMARILLO", "comentarios fijados del mismo tipo",
                 f"4 seguidos de tipo '{win[0][1]}' (HUMAN.md §2: máx. 3): rotar pregunta / dato extra / reto / opinión", [x[0] for x in win])
    # 8. Descripciones que suenan a IA y títulos todos con la misma forma (dueño, 14/12/2026: "las descripciones
    #    re parecen hechas por IA… como si lo escribe una persona… algunas más largas, más cortas, diversas formas";
    #    "lo mismo con los títulos, algunas partes en mayúscula, cosas más raras"). Guía: topics/IDENTIDAD.md §5–6.
    AI_TELLS = [
        (r"\((?:[A-Z][a-z]+ )*(?:Journal|Review|Nature|Science|PNAS|Current Biology|Psychological)[^)]*\)", "revista entre paréntesis"),
        (r"\b[A-Z][a-z]+(?: [A-Z][a-z]+)?, [A-Z][a-z]+(?: [A-Z][a-z]+)?,? and [A-Z][a-z]+", "lista de 3+ autores"),
        (r"\bare (?:illustrations|an illustration)\b|\bis an illustration\b|from the sources below", "aviso de ilustración de molde"),
        (r"(?:^|\. )(?:It isn't|It's not|That's not) (?:the |a )?\w+\.", "remate 'It isn't the X.'"),
        (r"(?:^|\n)(?:The idea|The catch|The twist|The result|The answer):", "'The idea:' con dos puntos"),
        (r"\b(?:Not quite|That's the problem|Here's the thing|Here's why|In other words|Turns out)\b", "muletilla de IA"),
        (r"—", "raya larga (—)"),
        (r"\b(?:delve|crucial|fascinating|intriguing|remarkable|showcas\w+|testament|realm|unveil\w*)\b", "palabra típica de IA"),
    ]
    def tells(d):
        b = re.split(r"\n\s*sources?\s*:", d or "", flags=re.I)[0]
        return [lab for rx, lab in AI_TELLS if re.search(rx, b)]
    for v in vs:
        t = tells(v["desc"])
        if len(t) >= 2:
            flag("ROJO" if (focus and len(t) >= 3) else "AMARILLO", "descripción que suena a IA", ", ".join(t), [v["id"]])
    def dlen(d):
        n = len(re.split(r"\n\s*sources?\s*:", d or "", flags=re.I)[0])
        return "corta" if n < 450 else ("media" if n < 900 else "larga")
    lens = [(v["id"], dlen(v["desc"])) for v in last5 if v["desc"]]
    if len(lens) >= 3 and lens[-1][1] == lens[-2][1] == lens[-3][1]:
        flag("ROJO" if focus else "AMARILLO", "descripciones del mismo largo",
             f"3 seguidas '{lens[-1][1]}' (corta < 450, media < 900, larga ≥ 900 caracteres sin fuentes): alternar", [x[0] for x in lens[-3:]])
    def tshape(t):
        w = re.findall(r"[A-Za-z][A-Za-z']*", t or "")
        if not w: return ""
        if any(len(x) >= 3 and x.isupper() for x in w) and not all(x.isupper() for x in w): return "palabra en MAYÚSCULA"
        if all(x.islower() for x in w): return "todo minúscula"
        big = [x for x in w if len(x) > 3]
        if big and sum(x[0].isupper() for x in big) / len(big) > 0.85: return "Title Case"
        return "oración normal"
    shp = [(v["id"], tshape(v["title"])) for v in last5 if v["title"]]
    if len(shp) >= 3 and shp[-1][1] and shp[-1][1] == shp[-2][1] == shp[-3][1]:
        flag("ROJO" if focus else "AMARILLO", "títulos con la misma forma",
             f"3 seguidos en '{shp[-1][1]}': rotar minúscula / oración / una palabra en MAYÚSCULA / pregunta / cita", [x[0] for x in shp[-3:]])
    # nunca prometer otro video (dueño, 11/12/2026: cada video es completo)
    for v in vs:
        if re.search(r"\b(tomorrow|part (2|two)|next video|next episode|coming soon|stay tuned)\b", (v["pinned"] + " " + v["desc"]).lower()):
            flag(lvl, "promete otro video", "fijado o descripción con 'tomorrow / part 2 / next video': cada video es completo", [v["id"]])
    # 6. Plantilla en producción: el video nuevo no puede repetir motor+voz+gancho del anterior.
    if focus and len(vs) >= 2:
        key = lambda v: (v["style"], str(v["exp"].get("voice")), str(v["exp"].get("hook_type")))
        if key(vs[-1]) == key(vs[-2]) and all(key(vs[-1])):
            flag("AMARILLO", "misma combinación que el anterior", f"motor/voz/gancho {key(vs[-1])}", [vs[-1]["id"]])
    return F

def context(vs):
    """Lectura del canal antes de escribir (dueño, 14/12/2026: "ser ultra inteligente antes de publicar, ver cómo
    venía todo, para que parezca que lo sube un humano"). Muestra lo reciente y lo que NO conviene repetir."""
    def shape(t):
        w = re.findall(r"[A-Za-z][A-Za-z']*", t or "")
        if not w: return "-"
        if any(len(x) >= 3 and x.isupper() for x in w) and not all(x.isupper() for x in w): return "MAYÚSCULA"
        if all(x.islower() for x in w): return "minúscula"
        big = [x for x in w if len(x) > 3]
        if big and sum(x[0].isupper() for x in big) / len(big) > 0.85: return "Title Case"
        return "pregunta" if (t or "").strip().endswith("?") else "oración"
    def dlen(d):
        n = len(re.split(r"\n\s*sources?\s*:", d or "", flags=re.I)[0])
        return f"{'corta' if n < 450 else 'media' if n < 900 else 'larga'} ({n})"
    def ptype(p):
        p = (p or "").strip().lower()
        if not p: return "-"
        if re.search(r"\b(try (it|this)|next time you|right now|go (check|look))\b", p): return "reto"
        if p.endswith("?"): return "pregunta"
        if re.search(r"\b(i think|honestly|my take|unpopular)\b", p): return "opinión"
        return "dato"
    print("# Cómo viene el canal (últimos 8, del más viejo al más nuevo)\n")
    print("| id | título | forma | 1.ª palabra desc. | largo desc. | fijado |")
    print("|---|---|---|---|---|---|")
    for v in vs:
        fw = ((v["desc"] or "").split() or ["-"])[0]
        print(f"| {v['id']} | {v['title']} | {shape(v['title'])} | {fw} | {dlen(v['desc'])} | {ptype(v['pinned'])} |")
    last3 = vs[-3:]
    print("\nPara el próximo:")
    print("- título: NO en forma", ", ".join(sorted({shape(v['title']) for v in last3[-2:]})), "(elegir otra: minúscula / oración / MAYÚSCULA / pregunta / cita)")
    print("- descripción: NO abrir con", ", ".join(sorted({(re.findall(r"[A-Za-z']+", (v['desc'] or '').split('\n')[0]) or ['-'])[0] for v in vs[-4:]})),
          "| largo distinto de", ", ".join(sorted({dlen(v['desc']).split()[0] for v in last3[-2:]})))
    pt = [ptype(v['pinned']) for v in last3]
    print("- fijado: un tipo distinto de", pt[-1], "(pregunta / dato / reto / opinión)" + (f"; ojo, 3 seguidos de '{pt[-1]}'" if len(set(pt)) == 1 else ""))
    print("- forma de descripción: elegir una de IDENTIDAD.md §5 distinta de las 2 últimas; escribir como persona, sin muletillas de IA.")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=10)
    ap.add_argument("--id")
    ap.add_argument("--context", action="store_true")
    a = ap.parse_args()
    if a.context:
        context(items(8))
        return
    vs = items(a.n, a.id)
    F = audit(vs, a.id)
    os.makedirs(OUT, exist_ok=True)
    red = [f for f in F if f["level"] == "ROJO"]
    lines = [f"# Auditoría de canal humano — {len(vs)} videos ({vs[0]['id'] if vs else '-'} … {vs[-1]['id'] if vs else '-'})", "",
             f"ROJO: {len(red)} · AMARILLO: {len(F) - len(red)}", ""]
    for f in sorted(F, key=lambda x: x["level"] != "ROJO"):
        lines.append(f"- **{f['level']}** {f['rule']}: {f['detail']} → {', '.join(f['ids'][:6])}{'…' if len(f['ids']) > 6 else ''}")
    if not F:
        lines.append("Sin hallazgos.")
    name = f"human_audit_{a.id}" if a.id else "human_audit"
    open(os.path.join(OUT, name + ".md"), "w").write("\n".join(lines) + "\n")
    json.dump({"videos": [v["id"] for v in vs], "findings": F}, open(os.path.join(OUT, name + ".json"), "w"), indent=1, ensure_ascii=False)
    print("\n".join(lines))
    sys.exit(2 if (a.id and red) else 0)

if __name__ == "__main__":
    main()
