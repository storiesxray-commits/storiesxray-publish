# xr071: state (2/1/2027 02:30)
- Cut: 70 s (69.8), 60.9 % ours, 8.9 % plain bank. Recorded voices, no credits spent. dynamics.py passes (longest gap 3.7 s).
- Order to rebuild: script_full.json over script.json -> tools/voice.py -> put script.json back -> recut.py -> records.py -> clips (below) -> clips.py -> hf_build.py --skip-voice.
- Clips, about 1 h in the session machine when it is free (faster than waiting for the cloud queue): engine/pool/shots.py (pool.yml in the cloud), engine/pool/real.py (Coverr takes in /tmp/cv), engine/house/house.py with PART=0/1 (house.yml in the cloud), then 30 to 60 fps with engine/flesh/smooth.py into /tmp/w65/out/<id>60.mp4.
- Opening: his name, letters of light, goes into his ear (s01e), then a look around the empty house (s02h). Do not repeat this picture in another topic.
- What both blind viewers asked for: he should REACT to the call (he stays calm), and the test should say why it is there.
- Lessons: real.py reads 1920x1080 only (a 1920x1012 take rolls like a broken TV); render locally when the cloud queue is long.
