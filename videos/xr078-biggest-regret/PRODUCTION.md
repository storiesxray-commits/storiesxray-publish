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
