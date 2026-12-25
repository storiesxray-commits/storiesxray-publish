"""adds the story layer (role, because, earns_place, opening, visual idea) to treatment.json. Run after plan.py."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "treatment.json"); d = json.load(open(P))
Q, C, F, K, A, B = "opens_question", "shows_cause", "shows_proof", "shows_consequence", "answers", "brand"; L = "feeling"
R = {  # id: role, because, what the bank take gives that we could not build (None = entirely ours)
"s01": (Q, "it is the feeling itself: his double got here before him", "his real face caught doubting; without a person there is no feeling to explain"),
"s02": (Q, "the double said 'you were here'; now he is alone and nothing backs it up", "a real hall he visibly does not know, with him small inside it"),
"s03": (L, "alone in the place, his body reacts as if it knew it", "the involuntary snap of a real head: that gesture is the déjà vu"),
"s04": (Q, "he recognised something in a place with nothing in it: here the empty room gets an old one laid on it", "a truly empty new room, so the old furniture we draw is clearly not there"),
"s05": (Q, "if it feels already lived, he believes he knows the next second: his double moves first", "his real turn, needed for the double to be a step ahead of it"),
"s06": (C, "to test that belief the place has to be built on purpose: walls rise from a floor", None),
"s08": (F, "the built place needs somebody inside it: he puts it on", "a real person putting the headset on tells us this was done to people"),
"s08b": (F, "the headset is on, so now he looks around", "the real head turning is what lets us enter what he sees"),
"s09": (F, "what he sees when he turns: the first room", None),
"s10": (F, "the same headset changes world: blue goes out, a warm light comes in", "the real headset is the door between the two rooms"),
"s11": (F, "through the warm light: the second room, walked exactly like the first", None),
"s12": (Q, "with both rooms walked, we can put them one above the other and doubt", None),
"s13": (C, "they look different on the surface, so the surface is removed", None),
"s14": (C, "with only bones left, the tanks of the first room fall exactly over the couches of the second", None),
"s15": (C, "one fit could be chance: from above all five places stay put while the room changes", None),
"s16": (A, "so the thing both rooms share is a skeleton, and he is standing inside it", "Sam himself inside the shape: the experiment comes back to him"),
"s17a": (Q, "if they share a skeleton, do people notice? the volunteer searches his memory", "a real face failing to remember; no drawing gives that"),
"s17": (K, "what he is looking for goes out, tank by tank", None),
"s18": (F, "the aquarium is gone but its lines stay, and the waiting room grows on them", None),
"s19a": (F, "to know if that shape matters, two plans are compared in front of the same headset", "the volunteer keeps being the one who is measured"),
"s19": (F, "the two plans of the last shot become two tanks: same layout fills to 27, different to 17", None),
"s20": (Q, "if it fills higher, something in him kept it: the mint line looks inside his head", "his real head, so that the plan is found inside a person"),
"s21": (C, "the plan found in his head is walked around: it has shape and takes no colour, no name", None),
"s22": (K, "a shape with no place feels like an old frame whose picture has gone", None),
"s23": (Q, "he objects: he did know what was next, and the line runs ahead of him up the stairs", "a real foot landing on a step already drawn: that is what 'knowing' feels like"),
"s24": (B, "he goes on walking, the channel name passes over it and only the lines of the place are left", "the same walk goes on under the name"),
"s25": (F, "his objection was tested too: the headset again, with someone standing", "a real person moving blind in a tour we are about to see"),
"s26": (F, "what that person sees: a tour with a thread on every turn", None),
"s27": (F, "the thread is lifted off the first tour and laid on another place: it fits", None),
"s28": (Q, "we go down onto that path and stop just before the thread's last turn", None),
"s29a": (L, "at the stop, the feeling returns: his double beside him again", "the same face as at the start, now inside the test"),
"s29": (F, "like him, ten people wear the headset: half of them light up with a direction", None),
"s30": (Q, "they chose; he looks up for the result", "a real person waiting for an answer is the question"),
"s31": (A, "the result falls flat: knowing was worth the same as a coin, on the garden's own path", None),
"s32": (K, "if it is only a coin, the double that was ahead of him has to come back into him", "his real back, for the double to return to"),
"s33": (A, "if not the future, then the past: the line draws the shape of a room seen for the first time", "a real bedroom anybody has slept in, so the idea leaves the lab"),
"s34": (A, "that shape is looked for among all the rooms ever seen; the light passes over the match", None),
"s35": (Q, "one answer found, one doubt left: is it always this?", "his real gesture of trying to see"),
"s36": (K, "he raises his hand against the glare and still cannot see", "real sun in a real lens: nothing to make out"),
"s37": (A, "what we do know is one room, tested: it stands alone on the grid and turns into its lines", None),
"s38": (K, "with that he walks on, towards a new door", "his real walk: he leaves with something to do"),
"s39": (A, "behind the door, the new place draws its layout and his double is already there, as in the first frame", "a real room to test the advice on"),
}
S = {s["id"]: s for s in d["shots"]}; assert set(R) == set(S), set(R) ^ set(S)
for k, (r, b, e) in R.items():
    S[k].update(role=r, because=b)
    if e: S[k]["earns_place"] = e
    else: S[k]["bank_area"] = 0
d["opening"] = {"picture": "his face doubting and his own X-ray already standing one step ahead of him", "first_words": "You've been here before. Except you haven't.", "music": "one low note that begins backwards, then almost nothing", "effect": "a step and its echo, the echo sounds first", "together": "double, sentence and reversed echo all say the same thing: something arrived before him", "next_2_seconds": "the same hall wide: he is alone and the sentence is denied"}
d["visual_idea"] = {"image": "the skeleton of a place: what is left of a room when the X-ray takes its surface away", "why_it_explains": "déjà vu here is exactly that: the arrangement is recognised and the place is not; seeing two rooms share one skeleton is the explanation",
 "stages": [{"shot": "s04", "state": "old furniture lines appear in an empty room, unexplained"}, {"shot": "s13", "state": "the line strips the waiting room to its bones"}, {"shot": "s14", "state": "the tanks' bones land on the couches' bones"}, {"shot": "s20", "state": "the same plan is found inside his head"}, {"shot": "s27", "state": "the skeleton is now a path and fits another garden"}, {"shot": "s34", "state": "one skeleton lost among hundreds"}, {"shot": "s39", "state": "he uses it: the new room draws its own layout"}]}
json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
