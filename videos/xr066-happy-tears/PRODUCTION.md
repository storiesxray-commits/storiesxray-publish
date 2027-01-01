# ALTO (25/12 10:45): el dueño rechazó también el montaje 2. Seguir PLAN_V3.md; no rehacer con las voces viejas.

# xr066: re-edición "una película" (25/12/2026)
- EN CURSO desde el 25/12 10:15 Córdoba por la sesión nueva del chat "continuar". No duplicar.
- Motivo: regla UNA PELÍCULA; el armado anterior usa ~15 personas distintas.
- Plan: una sola protagonista (misma serie de tomas), se conservan la mesa de luz y las gotas, voces sin cambios.

## Versión de montaje 2, TERMINADA (25/12, sesión del chat "primeros segundos"): `publish/xr066-happy-tears/video.mp4`, en hold
- Se hizo en paralelo, antes de ver el aviso de arriba. Úsenla como base o como rival: gana la que mejor pase `tools/joins.py`; no hace falta rehacer lo que ya funciona.
- Qué cambia: cuadro 0 con la frase completa; el recuerdo sale de la luz del pecho de Mia y se encoge hasta quedar en la gota (9,3–13,05); grito y abrazo comparten un solo cuadro y pasan a ser las dos gotas (23,15–27,95); la tenista y los dos voluntarios viven en la luz de la mesa; el que señala lleva la cámara a la gota (67,1–69,5); la hija vuelve a los brazos (75,0; es la toma de la despedida al revés); la mujer de la apertura vuelve al final (92,7–97,72). Salieron 5 tomas: `remembering`, `mothers-day`, `door`, `campus`, `hold`.
- Herramientas: `reedit.py` (transiciones: `into()` mete una toma en la gota, `slide()`, `last()` saca viñeta y pie de un cuadro ya terminado) y `seg_render.py` (rinde subtítulos solo en los tramos cambiados y empalma). Imagen intacta fuera de los tramos, verificada.
- Verificado: 6104 cuadros a 60, audio completo, −14,5 LUFS, 89,3 MB. FALTA: `joins.json` con revisor independiente (la columna de una sola persona puede no llegar al 60 %: tramo 79,9–92,7 sigue siendo la pareja de la colina), actualizar `footage.json`, `treatment.json` y `shots.json` a los cortes nuevos, `qa.py`.

## Ronda 4 (25/12 22:45-23:50, tarea programada de las 22:37): NO PASA, sigue en hold
- Hecho: `xnight.py` (cama propia de noche, caen los corazones, entra la mañana, 4,25-9,72; vuelta a la foto triste y los corazones se levantan, 58,75-63,35), `xpatch.py` (empalma sobre el archivo V3: pausa en 2,5 s, esos dos tramos y un inserto a las manos en 'let go' desde 66,0; subtítulos redibujados igual que v3cut), `sound.py` ajustado. Archivo nuevo en `publish/xr066-happy-tears/video.mp4` (el V3 anterior es el del commit 76741c0). Los cuadros de A y B no están en el repo: `xnight.py` los rehace en ~35 min con 2 núcleos (fotos: `bedph.rgb` armado desde cuadros del video V3, ver mkph en el commit).
- Medido: banco plano 24,7 %, nuestro 56,4 %, `director.py check` PASS, `dynamics.py` PASS, `xr3.py` solo falla la apertura.
- Revisor independiente: 7,5 (gancho 6, claridad 6,5, tipografía 7). Apertura 5,5 contra el X-ray (7,5). Uniones: 4,25 y 19,55 puntúan 4; una película 6,5. Prueba a ciegas: cuenta el tema 9/10, pero s03 3, s07 2, s06/s08/s12 4; se perdió en 19,5 / 27,2 / 28,5 / 56.
- Causa de fondo: en esta serie nadie llora a la vista; la pregunta del gancho vive solo en el subtítulo. Sin una toma real de llanto feliz (o un gancho que diga lo que se ve) no va a llegar a 9 en la apertura. Ver `hold_reason`.

## RECLAMADO 26/12 16:12 (dueño dijo "Ok" en el chat): apertura nueva + arreglos de la ronda 4
- En curso: imagen imposible propia para 0-3 s. No duplicar.

## RECLAMADO 1/1/2027 11:05 (Kevin en el chat: "Vamos dale"): terminar la ronda 5 (engine/tearsea + xsea + xpatch5), controles y revisores. No duplicar.

## Rondas 5 y 6 (1/1/2027, Kevin en el chat): corte de 58,8 s
- El globo que ríe inunda el cuarto real (`engine/tearsea`, `xsea.py`), aguanta las lágrimas y explota en "happy!"; el experimento pasa en el fondo de esa agua (`xbed.py --deep`, `photos.png`); el final vuelve al cuadro 0. Salieron la decoración, el café, el abrazo oscuro y el logo. Montaje: `xcut.py`. Registros: `record.py`. Render repartido: `.github/workflows/sea.yml`.
- Ronda 5 (antes de sumergir el experimento): espectador a ciegas 3 s 8, al terminar 6, entiende el tema 9; realización 7,25; una película 7; apertura 8.
- Ronda 6: se arregló el cuadro suelto de 13,95 y el subtítulo de 46,25 que marcó el revisor. Notas en `story.json`, `joins.json`, `xr3.json` y `hold_reason`: no llega a los mínimos; espera el sí de Kevin. Falta handoff y programar.

## PROGRAMADO (1/1/2027 17:04): YouTube `7OyAHInkOn4`, 7/1 22:27 Córdoba; Instagram 8/1 cerca de las 14
- Después del sí de Kevin cambió solo: sonido de la última frase (margen 5,98 -> 11,16 dB, medido, no escuchado), título, primera línea de la descripción y portada de Instagram. Mismo máster de imagen. Movimiento medido: 6,4 s sin evento visual, 3,7 eventos cada 10 s.
