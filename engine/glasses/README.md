# engine/glasses: two real glasses on a real table (xr074)
Own ray tracer in C, no GPU: wine glasses with refracting liquid, bubbles, slosh, a hidden tube, euro coins, paper cards, scanner rings, X-ray films, polished wood, all in front of a living plate (real footage). 0.5 s per 1080x1920 frame on 2 cores.
Build: `gcc -O3 -march=native -ffast-math -fopenmp glasses.c -o glasses -lm`. Driver and scenes: `videos/xr074-friend-got-rich/src/` (gl.py talks to it, scenes.py holds every shot, real.py the real takes and his X-ray).
`python3 scenes.py cuts | st W H spp shot@0.5 ... | r shot ...`. The picture (glasses joined by a tube) belongs to xr074: do not reuse it for another topic.
