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
