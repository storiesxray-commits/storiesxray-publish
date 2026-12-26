"""adds the story layer (role, because, earns_place, opening, visual idea) to treatment.json. Run after plan.py."""
import json, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "treatment.json"); d = json.load(open(P))
Q, C, F, K, A, B = "opens_question", "shows_cause", "shows_proof", "shows_consequence", "answers", "brand"; L = "feeling"
R = {  # id: role, because, what the bank take gives that we could not build (None = entirely ours)
"s01": (Q, "it is the feeling itself: his double got here before him", "his real face caught doubting; without a person there is no feeling to explain"),
"s02": (Q, "the double said 'you were here'; on 'haven't' it breaks up and nothing backs him", "a real hall he visibly does not know; the double needs a real person to leave"),
"s03": (L, "alone in the place, his head snaps round and the place lights up as if he knew it", "the involuntary snap of a real head: that gesture is the déjà vu"),
"s04": (L, "his head snapped towards something: this is the place he is looking at, and it is empty", "a truly empty new room and his real back: he has never been here"),
"s04b": (Q, "the room is new and it still feels old: the mint line lays an old one on it", "the same bare floor, so the old furniture we draw is clearly not there"),
"s05": (Q, "if it feels already lived, he believes he knows the next second: his double moves first", "his real turn, needed for the double to be a step ahead of it"),
"s06": (C, "the double was ahead of him: to find out why, a place is built around him on purpose, and when it is complete the double comes back", "the same man, so the experiment is about what he just felt"),
"s08": (F, "the built place needs somebody inside it: he puts it on", "a real person putting the headset on tells us this was done to people"),
"s08b": (F, "the headset is on: what he looks at passes over its glass", "a real head with a real glass in front: the only place where we can see him and what he sees"),
"s09": (F, "we went in through the last picture on the glass: the first room", 0),
"s10": (F, "out of the aquarium and into another place through the same glass", "the real headset is the door between the two rooms"),
"s11": (F, "through the warm light: the second room, walked exactly like the first", None),
"s12": (Q, "with both rooms walked, we can put them one above the other and doubt", None),
"s13": (C, "they look different on the surface, so one line takes the surface off both at once", 0),
"s14": (C, "with only bones left, the tanks of the first room fall exactly over the couches of the second", None),
"s15": (C, "one fit could be chance: from above all five places stay put while the room changes", None),
"s16": (A, "so the thing both rooms share is a skeleton, and he is standing inside it", "Sam himself inside the shape: the experiment comes back to him"),
"s17a": (Q, "if they share a skeleton, do people notice? on his glass the first room blurs and goes out", "the same volunteer, so forgetting happens to someone"),
"s17": (K, "what he is looking for goes out, tank by tank", None),
"s18": (F, "the aquarium is gone but its lines stay, and the waiting room grows on them", None),
"s19a": (F, "to know if that shape matters, two plans are put on the same glass", "the volunteer keeps being the one who is measured"),
"s19": (F, "the two plans slide off the glass and under two tanks: same layout fills to 27, different to 17", 0),
"s20": (Q, "if it fills higher, something in him kept it: the mint line looks inside his head", "his real head, so that the plan is found inside a person"),
"s21": (C, "we stay inside his head: the shape is there, the picture of the place will not hold on it", 0),
"s22": (K, "back outside: his head still holds the place, out of focus; then only its glow", "his real head going down as he tries to hold on to it"),
"s23": (Q, "he objects: he did know what was next, and his double is already up the stairs", "a real foot landing where the double has already been: that is what 'knowing' feels like"),
"s24": (B, "the double turns the corner before him while the channel name passes over the walk", "the same walk goes on under the name"),
"s25": (F, "that objection was tested too: left or right, on the same glass", "the same volunteer again, now asked to guess"),
"s26": (F, "in through the glass: a tour with a thread on every turn", 0),
"s27": (F, "the tour we just walked, from above: its line stays still while the place around it changes", 0),
"s28": (Q, "we go down onto that path and stop just before the thread's last turn", None),
"s29a": (L, "at the stop he is the one who has to choose, and the double already leans to one side", 0.35),
"s29": (F, "he is not the only one at that fork: nine people, about half sure of a way", 0),
"s30": (Q, "the double goes; he looks after it to see if it was right", 0.35),
"s31": (A, "on the same garden path the result falls flat: knowing was worth a coin", 0),
"s32": (K, "if it is only a coin, the double that was ahead of him has to come back into him", "his real back, for the double to return to"),
"s33": (A, "if not the future, then the past: he walks into a room for the first time and the line draws its shape", "a real bedroom anybody has slept in, so the idea leaves the lab"),
"s34": (A, "that shape is tried against places he has been in; one falls exactly on it and is gone", 0),
"s35": (Q, "one answer found, one doubt left: the same couches are tried in the first room of the film and do not fit", "the real empty room we already know: only there can we see that nothing matches"),
"s36": (K, "so the plan of that place starts and stops: that part is not known", "the same real wall, still empty"),
"s37": (A, "the only plan that was finished lights up, one room among many dark ones; we leave through its door", 0),
"s38": (K, "through the door he walks on; the double runs ahead and this time he lets it go", "his real walk: he leaves with something to do"),
"s39": (A, "behind the door, the new place draws its layout and his double is already there, as in the first frame", "a real room to test the advice on"),
}
S = {s["id"]: s for s in d["shots"]}; assert set(R) == set(S), set(R) ^ set(S)
for k, (r, b, e) in R.items():
    S[k].update(role=r, because=b)
    if isinstance(e, str): S[k]["earns_place"] = e
    else:
        S[k]["bank_area"] = e or 0
        if e: S[k]["earns_place"] = "his back, out of focus, so the place has somebody in it"
d["opening"] = {"picture": "his face doubting and his own X-ray already standing one step ahead of him", "first_words": "You've been here before. Except you haven't.", "music": "one low note that begins backwards, then almost nothing", "effect": "a step and its echo, the echo sounds first", "together": "double, sentence and reversed echo all say the same thing: something arrived before him", "next_2_seconds": "the same hall wide: he is alone and the sentence is denied"}
d["visual_idea"] = {"image": "the skeleton of a place: what is left of a room when the X-ray takes its surface away", "why_it_explains": "déjà vu here is exactly that: the arrangement is recognised and the place is not; seeing two rooms share one skeleton is the explanation",
 "stages": [{"shot": "s04b", "state": "old furniture lines appear in an empty room, unexplained"}, {"shot": "s13", "state": "the line strips the waiting room to its bones"}, {"shot": "s14", "state": "the tanks' bones land on the couches' bones"}, {"shot": "s20", "state": "the same plan is found inside his head"}, {"shot": "s27", "state": "the skeleton is now a path and fits another garden"}, {"shot": "s34", "state": "one skeleton lost among hundreds"}, {"shot": "s39", "state": "he uses it: the new room draws its own layout"}]}
json.dump(d, open(P, "w"), indent=1, ensure_ascii=False)
