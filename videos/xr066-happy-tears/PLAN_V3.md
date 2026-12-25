# xr066 V3: de cero (dueño, 25/12/2026 10:31: "tampoco me convence este video, parece de nuevo muchas partes de video y no se explica bien")
**No seguir editando V1 ni V2, ni rehacerlo con las voces viejas: el problema es el guion (tres ideas y ~15 personas).** Una familia, una casa, una pregunta, una respuesta. ~60 s. Historieta: `storyboard_v3.jpg`. **APROBADA por el dueño 25/12 10:38. Voces V3 grabadas (xr1 + xr9), guion final en `script.json`.**
## Serie única (Coverr, misma mamá e hija, mismo cuarto; leída y bajada con tools/coverr.py)
a-daughter-decorates-her-moms-room-with-balloons-xbh5flszqh · daughter-preparing-breakfast-for-her-mom-p3m3hrwipt · daughter-bringing-her-mom-breakfast-in-bed-3o4uulxvy6 · daughter-surprising-mom-on-mothers-day-mwvuvsfvy5 (15,9 s: se tapa los ojos, cuadro 0) · mother-and-daughter-hugging-each-other-ge49dshhap · mom-getting-breakfast-in-bed-from-her-daughter-hco8grntrt · mother-drinking-coffee-in-bed-on-mothers-day-ben4nkgamr · mom-holding-a-mothers-day-poster-o9crubhdr9 · mom-and-daughter-hugging-while-standing-on-a-balcony-xf9fzdpg2u
## Guion (borrador, falta lectura en frío)
1 Best morning of her life. So why is she crying? · 2 Her daughter set this up while she slept. · 3 MOM: I'm fine! I'm happy! · 4 We believe her. Look: above each eye, there's a tiny tear factory. · 5 Sadness can switch it on. So can huge joy. Same factory. · 6 MOM: But if I'm happy, why cry? · 7 Researchers showed people two photos of winners. One is yelling. One looks about to cry. · [marca] · 8 Which one wants the moment to stop, and stay? 91 percent picked the one about to cry. · 9 So maybe those tears don't say, I'm sad. Maybe they say, don't let this end. · 10 MOM: Then don't let go.
## Cuidado
- 91 % = 67 de 74 (Aragón y Bargh 2017); era una cara triste, no lágrimas: decir "about to cry". Mantener "maybe".
- La actriz no llora a la vista: no agregar lágrimas a su cara; la lágrima solo existe en la radiografía nuestra.
- Glándula lagrimal: arriba y afuera de cada ojo, nervio facial (NCBI NBK532914).
- El cuadro 0 tiene que pasar la prueba de apertura; si no llega, probar otra toma de la misma serie, nunca otra persona.

## Estado 25/12
- Lectura en frío hecha: se sacó la segunda idea y el logo dejó de partir el experimento. Idea madre: **lágrimas = botón de pausa** (pausa en "crying?", rebobinar a la noche anterior, pausa en "be still", pausa y play al final).
- El guion de arriba es el borrador; vale `script.json`. Era el mismo jugador en las dos fotos (Aragón y Bargh 2017, estudio 6).
- `v3cut.py` = primer corte completo a 30 cps, con `sound.py` nuevo. FALTA para la versión final: 60 cps reales, radiografía con más detalle, corazones y fotos con más materia, subtítulos del canal, prueba de apertura, `joins.json`, `treatment.json`, `footage.json`, `xr3.json`, `meta.json` y miniatura nuevos, `qa.py` y revisor. Los archivos de V1 y V2 no se usan.

## Versión de alta calidad, 25/12 tarde (`publish/xr066-happy-tears/video.mp4`, 1080x1920, 60 cps, 67,9 s, 88 MB, EN HOLD)
- Radiografía: `engine/head` + `xeye.py` (anatomía 3D encajada en la cara real, entra por el ojo hasta la glándula y vuelve). Experimento: `engine/bed` + `xbed.py` (68 de 73 y 67 de 74 corazones, forman play y pausa, el tiempo se congela en el aire). Pausa final: `xhang.py`. Armado: `v3final.py` (importa `v3cut.py`). Sonido: `sound.py`.
- Rehacer: compilar los dos motores, `lm.json` (468 puntos de la cara con mediapipe, cuadro 1,0 s de la toma mom-getting-breakfast), xeye, xbed, xhang, `v3final.py --part 0 2` y `--part 1 2`, codificar en 2 pasadas.
- Medido: sin saltos fuera de los cortes, ningún tramo quieto > 0,5 s, -14,9 LUFS.
- FALTA antes de programar: **video plano de banco ~35 % (24 s); el límite del dueño es 26 %**: sumar animación nuestra en 4,25-9,72 y 58,75-63,35. Prueba de apertura con revisor independiente, `joins.json`, `treatment.json`, `footage.json` (9 tomas Coverr de la misma serie), `xr3.json`, `meta.json`, miniatura, `qa.py`.
