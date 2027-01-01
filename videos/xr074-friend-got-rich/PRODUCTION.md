# xr074 · You're happy for your friend. Just not THAT happy. · made 26/12/2026 with Kevin in chat (his topic)
Idea: two glasses, HIM and YOU, joined by a tube nobody sees. One man, one table (Coverr).
Order: voice.py -> tighten.py (long silences of the take become natural pauses; then always `hf_build.py --skip-voice`) -> src/plates.py, mkhead.py, scenes.py r, real.py -> copy clips to hyperframes/ -> hf_build.py.
Mix: plain bank 13 %, bank with our animation 36 %, all ours 51 %. Nobody has listened to the audio.
Facts: Fliessbach 2007 (38 men in pairs; 60 against 120 euros), Tesser & Smith 1980 (men; checked in Garcia 2006 and others, original paper not read). WAVES / BLUE are our example.
Missing before scheduling: treatment.json, xr3.json (opening test), joins.json, story.json, full qa.py.

Owner, 26/12/2026 12:24, on the first cut: "está buenísimo pero en un momento se vuelve poco dinámico, siempre la misma escena… la gente se cansa, ejemplo de ganar plata". Answer: no framing lasts more than ~5 s; each phrase has its own shot (scanner tunnel, screen of dots, nose to nose, tower of coins, inside the brain, giant coin...). Moving the camera around the same scene was not enough.


## v3, 1/1/2027 (owner: first 5 s understood, viral retention targets)
96 s -> 39 s with `recut.py` (read its header; the 96 s master is in git at 4d5046b). Order: rich / nobody took a drop, why does it sting / experiment / because it compares the two / you just wanted yours full. Out: smile, clues study, billionaire, pride, logo. `script_full.json` = the recorded takes, for voice.py + tighten.py.
Known: 6.2 s without a counted visual event at the end (limit 4; the wine levels do move), frozen frames at 17.8 s (the still coin table), nobody heard the audio, no blind viewer on this exact file yet.

## v4, 1/1/2027 17:17 (owner: "Dale dale"; replaces v3 on 3/1)
Same voice and order as v3. The wine flies from YOUR glass to HIS from frame 0 (`glasses.c`: `strm`, `gl.py`: `tube(strm=1)`), returns in m10 and goes the other way at the end; "nobody took a drop" puts the level back; the man is behind the coins, the €60 and the big coin.
Build: src/scenes.py r <shots> (needs the LONG timing.json) -> hf_patch.py -> recut.py.
Blind scores on this file: first 3 s 8, keep watching 8, end 7.5, one film 7.5, weakest cut 5. Weak: 7-12 s without a person, skull slightly pasted, flat tube, still frames at 17.8 s. Nobody heard the audio.
