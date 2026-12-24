"""Second cut (owner 24/12: clearer, slower, voice = picture, many takes): one table writes treatment.json shots, xr3.json seconds and the mix in footage.json. python plan.py"""
import json, os
V = os.path.dirname(os.path.abspath(__file__))
R = """p01|0|1.30|They saw your message.|augmented|real hands put her phone on a night desk; our chat: her message to Jamie and, on 'saw', the word Seen|dread|seen, and nothing?
p02|1.30|2.70|They didn't reply.|augmented|closer on the same phone: the typing dots appear and stop|sting|why did they stop?
s03|2.70|3.38|Okay.|real|her face lit by the phone in bed|worry|is it fine?
busy|3.38|4.80|They're busy.|real|a man working late at a computer: what she tells herself|hope|are they?
s04|4.80|6.05|Or they hate me.|real|her face goes flat|fear|do they?
clock|6.05|7.60|Minutes pass.|real|the hands of a watch run in fast motion|impatience|how long?
s06|7.60|10.00|And your brain starts writing the ending.|augmented|the mint line crosses her profile and her brain lights up inside|recognition|what does it write?
p05|10.00|11.42|What did I SAY?!|augmented|her own message, reread word by word: Are, we, okay|panic|what was wrong with it?
s08|11.42|13.40|Here's the strange part.|real|lying awake, she turns her head|curiosity|what is strange?
p06|13.40|14.88|A clear no|augmented|the same chat: this time a reply lands, No.|sting|would that be better?
calm|14.88|16.32|might stress you less.|real|a woman sleeping calmly|doubt|less?
s11|16.32|17.80|No way.|real|her disbelieving smile|disbelief|prove it
face|17.80|19.20|In one study, people|real|a volunteer watches, face lit by a screen|curiosity|watching what?
screen|19.20|21.50|watched rocks on a screen.|augmented|from behind: six rocks on a monitor, one selected after another|curiosity|what is in the rocks?
s14|21.50|24.35|Under some rocks, there was a snake.|ours|the mint line opens a rock: a coiled snake inside|surprise|and if there is one?
s10|24.35|26.95|And every snake meant a real electric|ours|closer on the snake; a current climbs its spine|tension|a real one?
hand|26.95|28.75|shock, on the hand.|augmented|a real hand becomes its X-ray and the current runs through the bones|shock|did they know it was coming?
s11k|28.75|31.45|Sometimes, the shock was almost certain.|ours|a rock the line opens completely: the snake is there|certainty|and the other times?
s15|31.45|34.15|And sometimes, it was 50-50.|ours|a rock the line cannot open: snake or nothing|doubt|which is worse?
s16|34.15|36.85|Guess what stressed them more.|ours|both rocks side by side|suspense|which one?
s17|36.85|38.25|Knowing it was coming?|ours|the snake's open mouth|expectation|is it this one?
s18|38.25|40.55|No. The 50-50.|ours|the closed rock, the line fails again|surprise|really?
anx|40.55|42.85|Not knowing was more stressful|real|the volunteer waits, hands clasped to his mouth|stress|than what?
s19|42.85|45.10|than being almost sure it would hurt.|ours|the closed rock and the open one: the line moves until the doubt fills the screen|reversal|why?
s05|45.10|46.50|But why?|real|her profile at the night window|curiosity|why?
alarm|46.50|50.80|One idea: stress is an alarm. It stays on|augmented|the volunteer's head seen through: his brain pulses like an alarm|understanding|until when?
puzzle|50.80|53.25|while there's still something to figure out.|real|hundreds of loose puzzle pieces, nothing solved yet|restlessness|does it help?
graph|53.25|56.55|And the people whose stress rose and fell with the doubt|augmented|over the volunteer, two lines rise and fall together: doubt and stress|insight|and then?
screen2|56.55|58.60|made better guesses.|augmented|on the monitor he picks two rocks and both hide a snake|satisfaction|and my phone?
back|58.60|61.47|This is Stories X-Ray.|augmented|the channel name over her, looking at her phone|anticipation|what will I see now?
p17|61.47|63.50|Now, back to your phone.|augmented|her phone on the desk: the same message, still only Seen|anticipation|what changed?
home|63.50|64.87|They saw it.|real|the other side: a man at home at night reads his phone|suspense|what is he thinking?
p16|64.87|67.25|Maybe it's fine. Maybe it's over.|augmented|where the reply should be, two dotted guesses: All good! / It's over.|doubt|which one?
half|67.25|69.67|That's your 50-50.|augmented|the screen in halves, like the two rocks: All good! / It's over.|click|so that is the shock?
alarm2|69.67|71.45|So the alarm stays on,|augmented|her head seen through, the same alarm in her brain|recognition|what does it do?
s23|71.45|74.90|and your brain fills the silence with guesses.|ours|her message on a wall; stones fall into the gap under it: too much? wrong person? it's over|sting|are they true?
s27|74.90|77.10|So they DON'T hate me?!|real|her face, close|relief|do they?
p20|77.10|78.73|You don't know yet.|augmented|the typing dots come back and stop|suspense|will they answer?
s29|78.73|80.48|And that's what hurts.|real|she covers her face at the window|ache|what hurts?
s30|80.48|83.83|Not the answer. The blank.|ours|the stone No falls out; slow push into the empty gap|stillness|and yours?"""
S = [dict(zip(("id", "t0", "t1", "words", "kind", "see", "emotion", "q"), l.split("|"))) for l in R.split("\n")]
for s in S: s["t0"], s["t1"] = float(s["t0"]), float(s["t1"])
sec = {k: sum(s["t1"] - s["t0"] for s in S if s["kind"] == k) for k in ("real", "augmented", "ours")}; T = sum(sec.values()); mix = {k: round(100 * v / T, 1) for k, v in sec.items()}; print(mix)
t = json.load(open(f"{V}/treatment.json")); t["mix"] = mix; t["shots"] = [dict(id=s["id"], t0=s["t0"], t1=s["t1"], words=s["words"], kind=s["kind"], see=s["see"], sound="see sound.py at %.2f s" % s["t0"], music="slow open question in minor; it resolves on 'You don't know yet'", transition="straight cut on the first word of the phrase", search="done: see footage.json", fallback="another part of the same series") for s in S]
t["adaptation"] = "24/12, after the owner watched the first cut ('que se entienda mucho mejor... a veces las voces no coinciden con lo que se ve'): one phone and one point of view (hers), the experiment told step by step, the reason why it happens, and every phrase shows literally what it says. Wording checked against the paper: the most extreme odds were 90/10, so the script says 'almost certain'."
json.dump(t, open(f"{V}/treatment.json", "w"), indent=1, ensure_ascii=False)
x = json.load(open(f"{V}/xr3.json")); W = []
def add(s, a, b): W.append(dict(t0=round(a, 2), t1=round(b, 2), sees=s["see"], hears=s["words"], understands=s["see"].split(":")[0], open_question=s["q"], new_info=s["words"], emotion=s["emotion"], visual_aid=s["see"], device={"real": "real footage", "augmented": "real footage + X-ray / our screen", "ours": "our own place"}[s["kind"]], exit_risk="low", reward=s["see"].split(";")[0]))
for s in S:
    L = s["t1"] - s["t0"]; n = 1 if L <= 3.5 else 2
    for k in range(n): add(s, s["t0"] + L * k / n, s["t0"] + L * (k + 1) / n)
x["seconds"] = W; x["duration_real_s"] = 83.83
x["first_frame"].update(visual="Real hands put down a phone; on it, big, her message: 'Are we okay?'", cognitive="that is a message I have sent", motion="the hands are lowering the phone"); x["windows"] = {"0-0.3": "the phone lands, her message is readable", "0.3-1": "'Seen' appears under it", "1-2": "the typing dots start", "2-3": "the dots stop: no reply", "3-5": "her face: 'They're busy', and the thought is shown", "first_reward_s": 2.1}
L = {l["id"]: l for l in x["loops"]}; L["L0"].update(close_s=82.9); L["L1"].update(open_s=13.5, close_s=44.9, reward="the 50-50 was more stressful than an almost certain shock"); L["L2"].update(open_s=34.3, close_s=40.5, promise="Guess what stressed them more"); L["L3"].update(open_s=75.2, close_s=80.4, reward="you don't know yet, and that is what hurts")
C = {c["id"]: c for c in x["claims"]}
C["C1"].update(line=[7, 8, 9, 10, 11, 12, 13, 14, 15, 16], claim="In one study (rocks on a screen, a snake under some, every snake = a shock to the hand) a 50-50 chance was more stressful than an almost certain shock.", evidence="Paper: 'Each time a snake was presented, participants received a painful electric shock to the hand'; the odds changed in blocks (90/10, 70/30, 50/50); stress followed irreducible uncertainty, highest at 50 %. UCL: 50 % the most stressful, 0 % and 100 % the least", limitations="mild shocks, 45 healthy adults; the most extreme block was 90/10, so the script says 'almost certain', never 'certain'")
C["C2"].update(line=[5]); C["C3"].update(line=[0, 3, 22, 23, 24, 26], evidence=C["C3"]["evidence"].replace("The 50-50 in this line is", "The 50-50 in this line is"))
C["C4"] = dict(id="C4", line=[18, 24], claim="One idea is that stress works like an alarm that stays on while something is still uncertain.", source_url="https://pmc.ncbi.nlm.nih.gov/articles/PMC4820542", evidence="'consistent with an adaptive role for stress in learning under uncertain threat'", study_type="authors' interpretation", quality="medium", limitations="an interpretation, said as 'one idea'; the alarm is our image", interpretation="stress keeps us learning while the outcome is open", epistemic="HIPÓTESIS", confidence="medium", status="verified")
C["C5"] = dict(id="C5", line=[19, 20], claim="People whose stress tracked the uncertainty more closely predicted the snakes better.", source_url="https://pmc.ncbi.nlm.nih.gov/articles/PMC4820542", evidence="'uncertainty tuning of subjective and physiological stress predicted individual task performance' (r=0.37, P=0.012; pupils r=0.62)", study_type="correlation inside the experiment", quality="medium", limitations="correlational; the two lines on screen are a schematic", interpretation="stress that follows doubt goes with better learning", epistemic="CORRELACIÓN", confidence="medium", status="verified")
x["claims"] = list(C.values()); json.dump(x, open(f"{V}/xr3.json", "w"), indent=1, ensure_ascii=False)
f = json.load(open(f"{V}/footage.json")); f["mix"] = mix; LM = "Mixkit Stock Video Free License (read on the clip's own download button: commercial and monetised YouTube allowed)"; LC = "Coverr License (coverr.co/license: free for commercial use, no attribution; record read: isPremium false, isAiGenerated false)"
old = {c["name"]: c for c in f["clips"]}; K = {
 "100080": ("p01, p02, p05, p06, p17, p16, half, p20: her phone (our chat on the screen)", "the hands land the phone in the first quarter second; afterwards the empty desk lets the chat act"),
 "51395": ("s03", "eyes open on the phone, before she rolls over"), "51396": ("s04, back, s27", "eyes open, phone in hand, no smile"), "51401": ("s05: 'But why?'", "looking out, mouth closed, before the yawn"),
 "51402": ("s06 and alarm2: her X-ray", "clean profile, almost still: the brain can be glued to her head"), "51398": ("s08", "she turns towards us"), "51391": ("s11", "the disbelieving smile"), "51393": ("screen, screen2 (from behind, our monitor in front) and s29", "the back of the head; later the hands go to the face")}
for n, (u, w) in K.items(): old[n]["used_for"] = u; old[n]["why_this_part"] = w
def new(name, page, shows, used, why, lic, xray=False): old[name] = dict(name=name, page=page, author="Mixkit" if "mixkit" in page else "Coverr", license=lic, downloaded="2026-12-24", shows=shows, used_for=used, why_this_part=why, xray=xray, warnings=[])
new("39838", "https://mixkit.co/free-stock-video/man-working-in-an-office-at-night-39838/", "a man sits down and works at a computer at night", "busy", "he is already typing: 'busy' reads without sound", LM)
c = lambda s: f"https://coverr.co/videos/{s}"
new("watch-timelapse", c("watch-timelapse-pwia6ge0zd"), "the hands of a watch in fast motion", "clock", "the hands visibly move", LC)
new("girl-waking-up", c("girl-waking-up-and-using-phone-rpv1qpabdn"), "a woman asleep under a blanket", "calm", "before she wakes: calm breathing", LC)
new("guy-anxiously-watching", c("a-guy-anxiously-watching-football-dvjijpbein"), "a young man watches a screen, tense, hands to his mouth (screen cropped out)", "face, anx, alarm, graph", "first still and attentive, then hands clasped: the gesture of waiting", LC)
new("raindrops-hand", c("raindrops-falling-on-a-hand-mzihag1en5"), "an open hand", "hand: cut out, X-ray bones follow its joints", "the hand is open and complete", LC)
new("puzzle-pieces", c("puzzle-pieces-on-a-table-gkyqmuine8"), "loose puzzle pieces on a dark table", "puzzle", "the camera travels over many loose pieces", LC)
new("man-home-night", c("a-man-looking-at-his-phone-in-his-home-late-at-night-d7asxhulmu"), "a man reads his phone at home at night", "home", "eyes on the phone, unreadable face", LC)
f["clips"] = list(old.values()); json.dump(f, open(f"{V}/footage.json", "w"), indent=1, ensure_ascii=False)
