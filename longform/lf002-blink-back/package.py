"""LF002: closed captions (.srt from the real word times) + YouTube metadata with chapters from the real cut."""
import json, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = f"{R}/out/lf002"; HERE = f"{R}/longform/lf002-blink-back"
tm = json.load(open(f"{OUT}/timing.json")); cut = json.load(open(f"{OUT}/cut.json"))
ts = lambda x: f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(round(x%1*1000))%1000:03d}"
cues = []
for c in tm["chapters"]:
    for s in c["sentences"]:
        g = []
        for w in s["words"]:
            g.append(w); n = len(" ".join(x["w"] for x in g))
            if n > 66 or (w["w"][-1] in ".?!" and n > 34): cues.append(g); g = []
        if g: cues.append(g)
L = []
for i, g in enumerate(cues):
    a = g[0]["s"]; b = max(g[-1]["e"] + 0.25, a + 0.9); b = min(b, cues[i+1][0]["s"] - 0.02) if i + 1 < len(cues) else b; t = " ".join(x["w"] for x in g)
    if len(t) > 42:
        ws = t.split(); k = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(t) / 2)); t = " ".join(ws[:k]) + "\n" + " ".join(ws[k:])
    L.append(f"{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n")
open(f"{HERE}/lf002.en.srt", "w").write("\n".join(L))
names = ["100 years: the blister", "London, 1349", "What Vikings carried on their belts", "Jerusalem, 2,000 years ago", "The white pyramid", "Ice age footprints", "The other humans", "66 million years: the last day", "300 million years: that's not a log", "700 million years: ice everywhere", "4.5 billion years: the Moon is huge", "13.8 billion years: the first light", "One more blink"]
mm = lambda x: f"{int(x)//60}:{int(x)%60:02d}"
chap = "0:00 The old TV\n" + "\n".join(f"{mm(b[0])} {n}" for b, n in zip(cut["blinks"], names)) + f"\n{mm(cut['eyes'][-2]['t'])} {names[-1]}"
SRC = json.load(open(f"{HERE}/sources.json"))
desc = ("You're in bed, an old TV is hissing in the corner, and every time you blink you go back in time. First a hundred years. Then two thousand. Then it stops being about people.\n\n"
  "Everything you see on the way is based on real finds, from a comb in a Viking grave to glass stuck in the gills of a fish. Where scientists disagree, we say so. The one thing we made up is you, blinking.\n\n"
  + chap + "\n\nSources:\n" + "\n".join(s["url"] for s in SRC) + "\n\n#history #science #earth #timetravel")
meta = {"id": "lf002-blink-back", "format": "longform", "title": "Every time you blink, you go further back in time", "title_variants": ["Blink and it's 1349. Blink again and it's the ice age.", "13 blinks back to the beginning of time"],
 "description": desc, "tags": ["going back in time", "history of earth", "what was earth like millions of years ago", "back in time simulation", "black death london 1349", "viking combs", "great pyramid white limestone", "mammoths and pyramids", "white sands footprints", "shanidar 1 neanderthal", "day the dinosaurs died", "arthropleura", "snowball earth", "cosmic microwave background tv static", "deep time"],
 "pinned_comment": "The fish with glass in their gills are real. They were dug up at a site called Tanis, in North Dakota, and they died within about half an hour of the impact.", "playlist": "X-Ray Deep Dives", "series": "X-Ray Deep Dives", "made_for_kids": False, "altered_or_synthetic_realistic": False, "language": "en", "chapters": chap,
 "voice": "xr10 Midnight Documentary (narrator) + xr2 (you), eleven_v3", "render": "canvas composition for HyperFrames, 2560x1440, 30 fps", "human_angle": "One first-person device (your eyelids) carries 13 real finds, each picked because it breaks what people expect, and the opening prop (TV static) turns out to be the oldest light in the universe.",
 "promise_check": "Title: 13 on-screen blinks, each further back. Thumbnail: the newborn Moon over molten ground seen through half-shut eyelids (chapter 4.5 billion years).", "sources": SRC, "experiment": {"brand_line": "This is Stories X-Ray, where we X-ray everything. Even time.", "brand_line_family": "promesa", "brand_position": "pre_key", "cta": "none"}, "seo": {"keyword": "go back in time", "playlist": "X-Ray Deep Dives"}, "writing": {"title_form": "oración", "desc_form": "escena + capítulos", "desc_len": "corta", "pinned_type": "dato"}}
json.dump(meta, open(f"{HERE}/meta.json", "w"), indent=2, ensure_ascii=False); print(chap); print(len(cues), "cues; description", len(desc), "chars")
