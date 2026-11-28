"""LF001: subtitles (.srt from the real word timings) + YouTube metadata (chapters from the real chapter starts)."""
import json, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = f"{R}/out/lf001"; tm = json.load(open(f"{OUT}/timing.json"))
def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"
cues = []
for c in tm["chapters"]:
    for s in c["sentences"]:
        ws = s["words"]; grp = []; 
        for w in ws:
            grp.append(w)
            if len(" ".join(x["w"] for x in grp)) > 70 or (w["w"][-1] in ".?!" and len(" ".join(x["w"] for x in grp)) > 35):
                cues.append(grp); grp = []
        if grp: cues.append(grp)
lines = []
for i, g in enumerate(cues):
    a = g[0]["s"]; b = max(g[-1]["e"] + 0.25, a + 1.0)
    if i + 1 < len(cues): b = min(b, cues[i + 1][0]["s"] - 0.02)
    text = " ".join(x["w"] for x in g)
    if len(text) > 42:
        words = text.split(); half = len(text) / 2; acc = 0
        for k, w in enumerate(words):
            acc += len(w) + 1
            if acc >= half: text = " ".join(words[:k + 1]) + "\n" + " ".join(words[k + 1:]); break
    lines.append(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{text}\n")
open(f"{OUT}/lf001.en.srt", "w").write("\n".join(lines))
def mmss(x): x = int(x); return f"{x // 60}:{x % 60:02d}"
names = ["The 15-second clock", "Second zero: the mistake that kills you", "Why your body starts to boil", "Lights out: the 1966 NASA accident",
         "The 90-second clock", "Leonov: the suit that tried to kill him", "Parmitano: drowning in space", "Soyuz 11: the only three", "The rule"]
chap = "\n".join(f"{'0:00' if i == 0 else mmss(c['start'] - 1.75)} {names[i]}" for i, c in enumerate(tm["chapters"]))
src = [("Guinness World Records — Jim LeBlanc, 14 Dec 1966", "https://guinnessworldrecords.com/world-records/447311-highest-equivalent-altitude-exposure-survived"),
       ("Aerospaceweb — Human exposure to the vacuum of space", "https://aerospaceweb.org/question/atmosphere/q0291.shtml"),
       ("Oikofuge — Human exposure to vacuum (summary of NASA CR-1223)", "https://oikofuge.com/human-exposure-to-vacuum-part-2/"),
       ("Wikipedia — Space exposure", "https://en.wikipedia.org/wiki/Space_exposure"),
       ("Wikipedia — Armstrong limit", "https://en.wikipedia.org/wiki/Armstrong_limit"),
       ("Wikipedia — Joseph Kittinger", "https://en.wikipedia.org/wiki/Joseph_Kittinger"),
       ("Wikipedia — Voskhod 2", "https://en.wikipedia.org/wiki/Voskhod_2"),
       ("Wikipedia — Luca Parmitano", "https://en.wikipedia.org/wiki/Luca_Parmitano"),
       ("Wikipedia — Soyuz 11", "https://en.wikipedia.org/wiki/Soyuz_11")]
desc = ("Without a spacesuit you'd stay awake for about 15 seconds. You wouldn't explode and you wouldn't freeze solid — but the saliva on your tongue would boil, "
        "your body would swell, and after about 90 seconds your chances collapse.\n\n"
        "Second by second, with the real people it happened to: Jim LeBlanc's 1966 NASA vacuum-chamber accident, Joe Kittinger's swollen hand at 102,800 ft, "
        "Alexei Leonov stuck outside his spacecraft, Luca Parmitano nearly drowning inside his helmet, and Soyuz 11 — the only three people who ever died in space.\n\n"
        "Chapters\n" + chap + "\n\nSources\n" + "\n".join(f"- {t}: {u}" for t, u in src) +
        "\n\nAnimated reconstruction: people are stylized, not real likenesses.\n\n#space #spacesuit #science")
meta = {"id": "lf001-space-no-suit", "format": "longform", "title": "You Have 15 Seconds in Space Without a Suit",
  "title_variants": ["What Happens to Your Body in Space Without a Suit", "The Only 3 People Who Ever Died in Space"],
  "description": desc,
  "tags": ["space without a suit", "what happens in space without a spacesuit", "human body in space", "vacuum exposure", "ebullism", "armstrong line",
           "jim leblanc", "joe kittinger", "alexei leonov", "luca parmitano", "soyuz 11", "how long can you survive in space", "space science", "second by second"],
  "pinned_comment": "Jim LeBlanc got about 14 seconds before he blacked out. How long do you think YOU would last?",
  "playlist": "X-Ray Deep Dives", "made_for_kids": False, "altered_or_synthetic_realistic": False, "language": "en",
  "chapters": chap, "voice": "ElevenLabs xr10 Midnight Documentary (eleven_v3), 9 chapter takes", "render": "HyperFrames 2560x1440 30 fps",
  "status": "hold", "status_reason": "Long video: exceeds the 100 MB GitHub/Make path; owner uploads it in YouTube Studio."}
json.dump(meta, open(f"{R}/longform/lf001-space-no-suit/meta.json", "w"), indent=2, ensure_ascii=False)
print(chap); print(len(cues), "subtitle cues")
