# The diner kit (xr075)
- `food.py <name> [w] [spp]`: burger layers, bacon, pizza, fries, kiosk, counter and retro phone, path-traced with Mitsuba 3 + OIDN as RGBA sprites (one sprite per process: memory). `. env.sh` first (LD_LIBRARY_PATH for OIDN).
- `post.py <hyperframes dir>`: clean alpha + X-ray twin `<name>_x.png` + `spr.js`.
- `skeleton/`: X-ray twin of a real person with the real-density skull of `engine/head/head.c`. `jaw.py` renders 8 jaw openings (head.c reading `OPEN` from the environment), `skull3.py` pastes it frame by frame on the eyes and chin (mediapipe), with eyeballs that look and pop out. `wom2.py`: a bank take moved into our own cafe (matte, grade, background). Paths are those of the xr075 machine.
- The graded bank films are not in the repo (licence): pages in `videos/xr075-no-cashier/footage.json`. In HyperFrames every film must be written statically in `<div id="films">`, or the renderer leaves it out.
- Do not reuse the picture (skeleton cashier + exploded burger, line with eyes seen from inside the screen) for another topic.
