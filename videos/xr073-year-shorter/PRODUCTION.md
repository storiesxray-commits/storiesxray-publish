# xr073 · Every year feels shorter (H22) · HOLD

WAITING FOR THE OWNER 25/12/2026 23:00. Third cut finished: independent visual review 8.6, nothing blocks, topic told back 9.5, one film 8.6. Does not pass by its own rules: opening 7 (needs 9 and above every later shot; ties with s08); s04 6, s06 6, s07 5, s21 6 and the logo shot 2 explain below 7; 4 plain cuts (max 3). Schedule only if Kevin says so.

Idea: the top of her head IS a calendar of little doors with her brain behind it. It opens the film (s01), explains the family (s04), the question (s06) and the end (s23, the NEW door).

Measured: plain bank and ours in footage.json; voice margin 12.5 dB, loudness -14.5, true peak -2.7. Nobody has listened to it.

Small things left (none blocks): olive tint on her hair at 80.7-82; dark band under the calendar over her fringe; the tower at 5-6.6 s floats; doors flap fast at 8-10 s; captions over shelves at 62-67.

Fixed bug worth knowing: `takes.py` used `c.set(0, frame)`, which is milliseconds, so every take started at second 0. It is `c.set(1, frame)` now.

Rebuild: `engine/tower/` -> takes.py (takes), hairlock.py and famlock.py (head tracking), seq.py / run2.sh (frames), push.py (s01), enc2.py (clips), then `python3 tools/hf_build.py xr073-year-shorter --skip-voice`.
