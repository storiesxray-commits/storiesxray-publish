# xr073: estado (25/12/2026 11:15 Córdoba, sesión cortada por límite de uso; sigue después de las 13:30)
Hecho: guion (lectura en frío), voces (tts/, 82,1 s), treatment.json (creativo + director + viralización; el último control dio PASS), motor propio `engine/tower/` (three.js: torre-calendario, luna de papel). Trabajo en /home/claude/w73; clips de Coverr en /tmp/cv (tools/coverr.py get).
Correr: copiar engine/tower a w73, three.module.js + three.core.js + RoundedBoxGeometry (jsm/geometries) + HDRLoader (jsm/loaders) de node_modules, SpaceGrotesk-700.ttf, `python3 get.py`, `bg.py` (árbol desenfocado: `family-decorates-a-christmas-tree... 20 0 1000 0 6 bg/tree 15`). `CHROMIUM_WEBGL_RENDERER=swiftshader-llvm-fast python3 r.py <plano> <t,t> <ancho> <pasadas>`: ~0,65 s por pasada a 1080.
## Correcciones pendientes en shots.js / tower.js (NO aplicadas)
1. sky: que no reciba sombra de la luz principal (rectángulo pálido); radiografía menos lechosa (menos relleno, más borde).
2. s05: las torres se tapan: ponerlas en diagonal con números 10 a 1 arriba. s09: anillos mal cerrados (usar Math.PI*2), entran cortados y las chapas tapan los televisores.
3. Carrera: la puerta se cierra casi del todo cuando la luna se va (min .36): "stayed open longer" se tiene que ver. Primera puerta antes de 0,3 s.
4. Proporción de puertas (hoy 10 contra 3): NO verificada contra el paper (doi 10.1038/s42003-025-08792-4; nature.com no dejó leerlo). Buscar el dato; si no aparece, achicar la diferencia (p. ej. 9 contra 5) y aclarar en la descripción que las puertas son ilustrativas.
5. Apertura: ENE a MAR abiertas y ABR a medio abrir en el cuadro 0; borde derecho de la torre ≤ x 880. s16 arranca con el crujido a 57,6 s. s19: el divisor choca y rebota. Más pasadas (10) en s01 y s02 por el desenfoque.
6. Sin probar todavía: s11 a s23.
## Falta
Tomas reales (s01, s03, s04, s06, s08 radiografía, s13, s15, s18, s21, s23: slugs, segundos y encuadres en treatment.json; estabilizar y pasar a 60 cps), render, sound.py, index.html, meta.json, footage.json, xr3.json (opening_test), joins, prueba a ciegas, qa, revisor, miniatura, handoff, programación.
