# chatpit: a chat as a landscape (xr063 opening, 26/12/2026)
Own renderer in C (signed distances, soft shadows, reflections, light in the air, motion blur). No Blender, no GPU: ~15-25 s per 1080x1920 frame on 2 cores, 45 min for 162 frames.
1. `python tex.py` (letters) 2. `gcc -O3 -march=native -ffast-math -fopenmp chatpit.c -o r -lm` 3. `./r 1080 0 162 1 9` writes h0000.f32... (first frame, last, step, samples) 4. `comp.py` grades, adds grain and captions 5. `snd.py` the sub drop, falling tones and rush of air.
Test cheap: `./r 360 0 162 14 4`. The camera and the timing live in `state()`.
Do NOT repeat this image in another video. Reusable: the method, the lighting, the crane that ends in a fall, the light that carries over the cut (`videos/xr063-left-on-read/v3/land.py`).
Lessons: a slow first 1.6 s cost 2 points with the reviewer (start low, already rising); bright edges need tone compression per sample; swap only the changed GOPs of a finished file (`v3/fin.py`) and the rest stays identical bit by bit.
