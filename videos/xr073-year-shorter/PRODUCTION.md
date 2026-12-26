# xr073 · Every year feels shorter (H22) · 30/12/2026

Scheduled: YouTube nYgFeuH37eA, 30/12/2026 15:52 Cordoba (18:52Z, private until then). Instagram the same night, 21:28 to 22:28. Next free day: 2/1/2027.

Third cut. Visual review 8.6, nothing blocks, topic told back 9.5, one film 8.6. The opening scored 7 (the rule asks 9) and four shots plus the logo explain below 7: Kevin accepted it on 25/12/2026 23:06 (owner_ok.json). The scores were not changed.

Idea: the top of her head IS a calendar of little doors with her brain behind it. It opens the film (s01), explains the family (s04), the question (s06) and the end (s23, the NEW door).

Measured: plain bank and ours in footage.json; voice margin 12.5 dB, loudness -14.5, true peak -2.7. Nobody has listened to it.

Small things left (none blocks): olive tint on her hair at 80.7-82; dark band under the calendar over her fringe; the tower at 5-6.6 s floats; doors flap fast at 8-10 s; captions over shelves at 62-67.

Fixed bug worth knowing: `takes.py` used `c.set(0, frame)`, which is milliseconds, so every take started at second 0. It is `c.set(1, frame)` now.

Rebuild: `engine/tower/` -> takes.py (takes), hairlock.py and famlock.py (head tracking), seq.py / run2.sh (frames), push.py (s01), enc2.py (clips), then `python3 tools/hf_build.py xr073-year-shorter --skip-voice`.
