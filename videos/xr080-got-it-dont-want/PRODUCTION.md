# xr080-got-it-dont-want (H31)
Reclamado 1/1/2027 22:40 por la corrida programada. Script v3 after two cold readings. HOLD: storyboard, director, world, film missing.

Question: you finally got it, why does it feel like nothing? Answer (only at the end): the reward cells fire for the gap between what you expect and what you get; once it's yours the gap closes and they fire for the next thing.
Voices: her (xr11) lives it in the first two lines; narrator xr1 explains. Why two: she is the one who got it and feels nothing; the narrator can't say "I feel nothing" without turning into a lecture.

Facts (checked in the papers):
- Schultz, Dayan & Montague 1997, Science 275:1593 (monkeys, fruit juice): dopamine neurons fire to unpredicted juice; after learning they fire to the light that predicts it and "fail to be activated by the predicted reward"; if the reward is omitted they drop below basal firing (line cut from the script in v3, the cold reader found it off the story).
- Rutledge et al. 2014, PNAS (26 in the lab + 18,420 on a phone app): happiness tracked recent expectations and prediction errors, not earnings; earnings rose, happiness did not; "reflects not how well things are going but instead whether things are going better than expected". LIMIT: the script's "kept winning money" is the lab task; the app used points.
- Dopamine = "a few cells that fire when something good happens": simplification; the script never says "pleasure", it asks it as a false answer.
Sources: https://web.math.princeton.edu/~sswang/fundamental-readings-for-Wang-lab-members/schultz_montague97_science.pdf https://pmc.ncbi.nlm.nih.gov/articles/PMC4143018

Cold readings: v1 lost at "it dropped below normal", "spark" unannounced, swipe at the monkeys; v2 "spark" vague, the light→prediction leap missing. v3 names the cells, says "once the light meant juice was coming", bridges "Like her". Length ~56 s: long_reason needed (a turn every ~5 s: her, question, cells, juice, light, shift, like her, people, gap, closes, next).

## 1/1/2027 22:50, corrida programada: estado y cómo seguir
- Voz: "her" (xr11) generada (tts/xr080-...-her-xr11-eb42a9280d). Narrador xr1 NO: XR-07 paró en su chequeo de plan (ElevenLabs starter 43.815/46.645 caracteres; hacen falta 710). No se reintentó ni se tocó el tope. Se renueva el 16/1 21:56 Córdoba, o antes si el dueño suma créditos. Después: correr XR-07 con el item "narrator" de `tts.py request`, `voice.py xr080-got-it-dont-want`.
- Director creativo (agente independiente): `creative.json` (técnica "light that lives in the gap": oro solo en el hueco entre querer y tener, gris-azul lo que ya se tiene; pruebas: clics de electrodo, la misma toma de ella estirando la mano 3 veces, color) y la historieta en texto `STORY10.md`. Falta: storyboard.jpg, director (`director.py prompt`, necesita out/<id>/timing.json), director de viralización, mundo propio, tomas, película.
- Sin logo propuesto (como xr077/xr078): decidirlo en el plan.

## 2/1/2027 10:11: narrator voice recorded (tts/xr080-got-it-dont-want-narrator-xr1-3812259440). Nothing is blocked now; free to continue.

## 2/1/2027 10:30 (Kevin recargó créditos): voz y plan
- Voces listas: narrador xr1 + ella xr11, 59,33 s (`out/<id>/timing.json` se rehace con `voice.py`). Pausas de apertura recortadas (max_gap 0.4, max_pause 0.5): la pregunta entra a 5,58 s; el plan recorta 0,1 s en el montaje para que quede en 5,48.
- Tres agentes distintos: creativo (creative.json), director (treatment.json, "Light in the Gap", 15 planos) y viralización (5 fugas con arreglo aplicado). `director.py check`, `creative.py check` y `story.py plan` en PASS. Mezcla planeada: banco plano 4,5 % (solo el mono), aumentado 34,5 %, nuestro 61 %. Sin logo (regla 5 del 1/1).
- Tomas: hace falta UNA mujer en UNA cama en tres tomas de la misma serie (acostada estirando la mano arriba; sentada con la caja abierta y una zapatilla; primer plano de cara quieta) + un macaco tomando una gota. Coverr: los dos candidatos de cama/caja (`cozy-unboxing-smiling-young-woman-opening-a-package`, `unboxing-a-minimalist-white-gift-box-on-cozy-bedroom-bed`) son IA: descartados. Mixkit respondió 429 el 2/1 10:35: esperar ≥ 1 h. Falta buscar en los otros sitios de REALISMO.md y completar `takes_search` con candidatas reales (hoy son marcadores "not yet compared").
- Después: storyboard.jpg, mundo propio (mesa de luz en radiografía, neuronas, gota, lámpara, acolchado con monedas, caja fantasma), calce 3D de la caja sobre la toma real, primer corte con bocetos, render, controles.
