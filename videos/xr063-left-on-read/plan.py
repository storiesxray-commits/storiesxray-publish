"""Second cut (owner 24/12: clearer, slower, voice = picture, many takes): one table writes treatment.json shots, xr3.json seconds and the mix in footage.json. python plan.py"""
import json, os
V = os.path.dirname(os.path.abspath(__file__))
R = """p01|0.000|1.300|They saw your message.|augmented|real hands put her phone on a night desk; our chat: her message to Jamie and, on 'saw', the word Seen|dread|seen, and nothing?
p02|1.300|2.700|They didn't reply.|augmented|closer on the same phone: the typing dots appear and stop|sting|why did they stop?
s03|2.700|3.380|Okay.|real|her face lit by the phone in bed|worry|is it fine?
busy|3.380|4.800|They're busy.|real|a man working late at a computer: what she tells herself|hope|are they?
s04|4.800|6.050|Or they hate me.|real|her face goes flat|fear|do they?
clock|6.050|7.600|Minutes pass.|real|the hands of a watch run in fast motion|impatience|how long?
s06|7.600|10.000|And your brain starts writing the ending.|augmented|the mint line crosses her profile and her brain lights up inside|recognition|what does it write?
p05|10.000|11.420|What did I SAY?!|augmented|her own message, reread word by word: Are, we, okay|panic|what was wrong with it?
s08|11.420|13.400|Here's the strange part.|real|lying awake, she turns her head|curiosity|what is strange?
p06|13.400|14.880|A clear no|augmented|the same chat: this time a reply lands, No.|sting|would that be better?
calm|14.880|16.320|might stress you less.|real|a woman sleeping calmly|doubt|less?
s11|16.320|17.800|No way.|real|her serious face, not buying it|disbelief|prove it
face|17.800|19.200|In one study, people|real|a volunteer watches, face lit by a screen|curiosity|watching what?
screen|19.200|22.837|looked at rocks on a screen. Their job: guess|augmented|from behind: six rocks on a monitor; the volunteer moves from one to another, choosing|curiosity|what is in the rocks?
s14|22.837|25.687|which ones were hiding a snake.|ours|the mint line opens a rock: a coiled snake inside|surprise|and if there is one?
s10|25.687|28.287|And every snake meant a real electric|ours|closer on the snake; a current climbs its spine|tension|a real one?
hand|28.287|30.087|shock, on the hand.|augmented|a real hand becomes its X-ray and the current runs through the bones|shock|did they know it was coming?
s11k|30.087|32.787|Sometimes, the shock was almost certain.|ours|a rock the line opens completely: the snake is there|certainty|and the other times?
s15|32.787|35.487|And sometimes, it was 50-50.|ours|the line stops exactly halfway: half snake, half closed rock|doubt|which is worse?
two|35.487|38.187|Guess what stressed them more.|ours|the two options one above the other, named: almost certain and 50-50|suspense|which one?
s17|38.187|39.587|Knowing it was coming?|ours|the snake's open mouth|expectation|is it this one?
s18|39.587|41.887|No. The 50-50.|ours|closer on the half-open rock: the line trembles in the middle|surprise|really?
anx|41.887|44.290|Not knowing was more stressful|real|the volunteer waits, hands clasped to his mouth|stress|than what?
hand2|44.290|46.437|being almost sure it would hurt.|augmented|the hand seen through, waiting; the current arrives on 'hurt'|reversal|why?
s05|46.437|47.837|But why?|real|her profile at the night window|curiosity|why?
alarm|47.837|51.360|One idea: stress is an alarm.|augmented|the volunteer's head seen through: his brain pulses like an alarm|understanding|until when?
alarmb|51.360|52.160|It stays on|augmented|closer on the brain, still pulsing|understanding|until when?
puzzle|52.160|54.587|while there's still something to figure out.|real|hundreds of loose puzzle pieces, nothing solved yet|restlessness|does it help?
graph|54.587|57.887|And the people whose stress rose and fell with the doubt|augmented|over the volunteer, two lines rise and fall together: doubt and stress|insight|and then?
screen2|57.887|59.937|made better guesses.|augmented|on the monitor he picks two rocks and both hide a snake|satisfaction|and my phone?
back|59.937|62.807|This is Stories X-Ray.|augmented|the channel name over her, looking at her phone|anticipation|what will I see now?
p17|62.807|64.837|Now, back to your phone.|augmented|her phone on the desk: the same message, still only Seen|anticipation|what changed?
p18|64.837|66.207|They saw it.|augmented|closer on her phone: Seen|suspense|what does it mean?
p16|66.207|68.587|Maybe it's fine. Maybe it's over.|augmented|where the reply should be, two dotted guesses: All good! / It's over.|doubt|which one?
half|68.587|71.007|That's your 50-50.|augmented|the screen in halves, like the two rocks: All good! / It's over.|click|so that is the shock?
alarm2|71.007|73.037|So the alarm stays on,|augmented|her head seen through, the same alarm in her brain|recognition|what does it do?
s23|73.037|76.237|and your brain fills the silence with guesses.|ours|her message on a wall; stones fall into the gap under it: too much? wrong person? it's over|sting|are they true?
s27|76.237|78.437|So they DON'T hate me?!|real|her face, close|relief|do they?
p20|78.437|80.067|You don't know yet.|augmented|the typing dots come back and stop|suspense|will they answer?
s29|80.067|81.817|And that's what hurts.|real|she covers her face at the window|ache|what hurts?
s30|81.817|85.167|Not the answer. The blank.|ours|the stone No falls out; slow push into the empty gap|stillness|and yours?"""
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
x["seconds"] = W; x["duration_real_s"] = 85.17
x["first_frame"].update(visual="Real hands put down a phone; on it, big, her message: 'Are we okay?'", cognitive="that is a message I have sent", motion="the hands are lowering the phone"); x["windows"] = {"0-0.3": "the phone lands, her message is readable", "0.3-1": "'Seen' appears under it", "1-2": "the typing dots start", "2-3": "the dots stop: no reply", "3-5": "her face: 'They're busy', and the thought is shown", "first_reward_s": 2.1}
L = {l["id"]: l for l in x["loops"]}; L["L0"].update(close_s=84.2); L["L1"].update(open_s=13.5, close_s=46.2, reward="the 50-50 was more stressful than an almost certain shock"); L["L2"].update(open_s=35.6, close_s=41.8, promise="Guess what stressed them more"); L["L3"].update(open_s=76.5, close_s=81.7, reward="you don't know yet, and that is what hurts")
C = {c["id"]: c for c in x["claims"]}
C["C1"].update(line=[7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18], claim="In one study (rocks on a screen, a snake under some, every snake = a shock to the hand) a 50-50 chance was more stressful than an almost certain shock.", evidence="Paper: 'Each time a snake was presented, participants received a painful electric shock to the hand'; the odds changed in blocks (90/10, 70/30, 50/50); stress followed irreducible uncertainty, highest at 50 %. UCL: 50 % the most stressful, 0 % and 100 % the least", limitations="mild shocks, 45 healthy adults; the most extreme block was 90/10, so the script says 'almost certain', never 'certain'")
C["C2"].update(line=[5]); C["C3"].update(line=[0, 3, 24, 25, 26, 28], evidence=C["C3"]["evidence"].replace("The 50-50 in this line is", "The 50-50 in this line is"))
C["C4"] = dict(id="C4", line=[20, 26], claim="One idea is that stress works like an alarm that stays on while something is still uncertain.", source_url="https://pmc.ncbi.nlm.nih.gov/articles/PMC4820542", evidence="'consistent with an adaptive role for stress in learning under uncertain threat'", study_type="authors' interpretation", quality="medium", limitations="an interpretation, said as 'one idea'; the alarm is our image", interpretation="stress keeps us learning while the outcome is open", epistemic="HIPÓTESIS", confidence="medium", status="verified")
C["C5"] = dict(id="C5", line=[21, 22], claim="People whose stress tracked the uncertainty more closely predicted the snakes better.", source_url="https://pmc.ncbi.nlm.nih.gov/articles/PMC4820542", evidence="'uncertainty tuning of subjective and physiological stress predicted individual task performance' (r=0.37, P=0.012; pupils r=0.62)", study_type="correlation inside the experiment", quality="medium", limitations="correlational; the two lines on screen are a schematic", interpretation="stress that follows doubt goes with better learning", epistemic="CORRELACIÓN", confidence="medium", status="verified")
x["claims"] = list(C.values()); json.dump(x, open(f"{V}/xr3.json", "w"), indent=1, ensure_ascii=False)
f = json.load(open(f"{V}/footage.json")); f["mix"] = mix; LM = "Mixkit Stock Video Free License (read on the clip's own download button: commercial and monetised YouTube allowed)"; LC = "Coverr License (coverr.co/license: free for commercial use, no attribution; record read: isPremium false, isAiGenerated false)"
old = {c["name"]: c for c in f["clips"]}; K = {
 "100080": ("p01, p02, p05, p06, p17, p18, p16, half, p20: her phone (our chat on the screen)", "the hands land the phone in the first quarter second; afterwards the empty desk lets the chat act"),
 "51395": ("s03", "eyes open on the phone, before she rolls over"), "51396": ("s04, back, s27", "eyes open, phone in hand, no smile"), "51401": ("s05: 'But why?'", "looking out, mouth closed, before the yawn"),
 "51402": ("s06 and alarm2: her X-ray", "clean profile, almost still: the brain can be glued to her head"), "51398": ("s08", "she turns towards us"), "51391": ("s11", "the disbelieving smile"), "51393": ("screen, screen2 (from behind, our monitor in front) and s29", "the back of the head; later the hands go to the face")}
for n, (u, w) in K.items(): old[n]["used_for"] = u; old[n]["why_this_part"] = w
def new(name, page, shows, used, why, lic, xray=False): old[name] = dict(name=name, page=page, author="Mixkit" if "mixkit" in page else "Coverr", license=lic, downloaded="2026-12-24", shows=shows, used_for=used, why_this_part=why, xray=xray, warnings=[])
new("39838", "https://mixkit.co/free-stock-video/man-working-in-an-office-at-night-39838/", "a man sits down and works at a computer at night", "busy", "he is already typing: 'busy' reads without sound", LM)
c = lambda s: f"https://coverr.co/videos/{s}"
new("watch-timelapse", c("watch-timelapse-pwia6ge0zd"), "the hands of a watch in fast motion", "clock", "the hands visibly move", LC)
new("girl-waking-up", c("girl-waking-up-and-using-phone-rpv1qpabdn"), "a woman asleep under a blanket", "calm", "before she wakes: calm breathing", LC)
new("guy-anxiously-watching", c("a-guy-anxiously-watching-football-dvjijpbein"), "a young man watches a screen, tense, hands to his mouth (screen cropped out)", "face, anx, alarm, graph", "first still and attentive, then hands clasped: the gesture of waiting", LC)
new("raindrops-hand", c("raindrops-falling-on-a-hand-mzihag1en5"), "an open hand", "hand, hand2: cut out, X-ray bones follow its joints", "the hand is open and complete", LC)
new("puzzle-pieces", c("puzzle-pieces-on-a-table-gkyqmuine8"), "loose puzzle pieces on a dark table", "puzzle", "the camera travels over many loose pieces", LC)
0 and new("man-home-night", c("a-man-looking-at-his-phone-in-his-home-late-at-night-d7asxhulmu"), "a man reads his phone at home at night", "home", "eyes on the phone, unreadable face", LC)
old.pop("man-home-night", None); f["clips"] = list(old.values()); json.dump(f, open(f"{V}/footage.json", "w"), indent=1, ensure_ascii=False)
