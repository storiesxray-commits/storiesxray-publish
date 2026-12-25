# xr073 · Every year feels shorter (H22) · HOLD

Finished 82.1 s film, second full render (25/12/2026 18:18). Not scheduled: it does not pass the opening gate or the shot-by-shot blind test. Scores are the reviewers' own; do not raise them by hand.

| Check | Result |
|---|---|
| Plain bank / entirely ours | 19.7 % / 63.3 % |
| Visual review (CRAFT, without sound) | 8.4, nothing below 8, no blocking defect |
| Joins / one film | all >= 6 / 8.6 |
| Blind viewer tells the topic | 9 |
| Voice margin, loudness, true peak | 12.75 dB, -14.5, -2.8 (measured, nobody listened) |
| **Opening** | **6 (needs 9); earlier versions 5, 6, 6, 6.5** |
| **Shots that explain < 7** | s03 5, s04 4, s05 6, s06 4, s07 5, s10 6, s15 2 (logo), s16 5, s18 6, s19 4, s23 5 |
| **Dynamics** | 6.5 s without a cut (10.5 to 17.0) |

## Next round
1. Opening: her shocked face looking AT the calendar, twelve doors slam open JAN to DEC in under a second, last bang on "December?", X-ray kept for that hit. Test it as a loose clip BEFORE any full render.
2. s05: two close-ups inside the ten years (one tower = one year), numbers in front of the doors.
3. s10: say what the moon is before it leaves the TV. s19: dashed shelf enters later (72.5).
4. s22: shelf already in place at 77.85. Captions "open" (47.0) must end at the cut. Cap the light on swinging doors (15.1, 61.5). s17.0 must start on another pose. Crop the boy's head at 48.0 and 67.5.

## How to rebuild
`engine/tower/`: `shots.js` (scenes), `seq.py`/`run2.sh` (frames, resumable, ~45 per minute with 2 processes), `takes.py` (real takes), `enc2.py` (frames to clips). Then `python3 tools/hf_build.py xr073-year-shorter --skip-voice` (36 min). Footage and clips are not in the repo.
