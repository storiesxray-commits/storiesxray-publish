# xr078-biggest-regret
Script v2, 1/1/2027, after one cold reading. HOLD: voice, storyboard, director, film missing.
Facts: Davidai & Gilovich 2018, six studies, hundreds of people: single biggest regret 76 % ideal self, 24 % ought self. People with duty regrets took more steps to fix them (self-report). NOT about people of 80: the original hook of H34 was dropped because no source measured that.
Sources: https://www.sciencedaily.com/releases/2018/05/180529153106.htm https://bps.org.uk/research-digest/we-are-haunted-more-regrets-about-not-becoming-person-we-wanted-be-not-becoming

## RECLAMADO 1/1/2027 20:40 (Kevin en el chat "Seguir creando más videos dale y programar"): idea, historieta, mundo propio y película completa. No duplicar.

## Estado 2/1/2027 00:30 (Córdoba)
- Guion: se sacó "For most people, it's the thing they keep putting off" (ninguna fuente lo mide). Misma voz, sin regrabar. 58,7 s.
- Mundo propio: `engine/marble/` (Mitsuba): el mármol se estira sobre ella, rayo menta, estatua que se rompe y se repara. Esculturas: Three D Scans (Penelope; Zenobia in Chains).
- Render final 1080p60: run 53235904834 (marble.yml, 20 partes, ~3 h desde las 23:28). NO relanzar; si falla una parte, relanzar solo esa.
- Borradores juzgados por gente que no lo hizo (NO son notas del archivo final): corte 1: primeros 3 s 7, final 8, una sola película 6,5. Corte 2: primeros 3 s 7, final 7,5, una sola película 7. El corte 3 (abre con ella encerrada en la piedra, plano que le ganaba a la apertura con 8) todavía no lo vio nadie.
- Después: bajar las 20 partes a una carpeta W, `film.py comp W videos/<id>/hyperframes --take dust.mp4` (toma en footage.json), `hf_build.py --no-publish`, `dynamics.py`, espectador a ciegas y revisor nuevos sobre ese archivo, `review.json` + `joins.json` + `story.json` con sus notas reales, `plan.py`, `qa.py`, `handoff.py`. Programar solo si pasa todo; si no, mostrarle a Kevin el video con todas las fallas y esperar su sí.

## 2/1/2027: archivo final fae45969, EN HOLD, esperando el si del dueno
58,7 s. Notas reales (espectador a ciegas + revisor independiente, este archivo): primeros 3 s 7; entendido 8; ganas de seguir 7; final 7,5; una sola pelicula 8; cortes mas flojos 8,62 (4), 14,12 (5), 39,48 (5); fuga probable a los 9,5-11 s (el salon oscuro). Dinamismo: 7,9 s sin evento (max 4). Nadie lo vio como tomas de banco.
Lo que no pasa: story.json y joins.json. Falta tambien la ficha de 3 aperturas (xr3 opening_test) y los gates 04, 05 y 22.
Si se retoca: rehacer el salon (8,6-14,1) sin el vacio negro, en el mismo taller. Fecha propuesta si acepta: 9/1 (el 8/1 esta reservado para xr077).
NO subir ni poner en publish/ sin owner_ok.json escrito despues de su si.

PROGRAMADO 2/1: 9/1 23:13 Cordoba, zZ8FiN9D_bM.
