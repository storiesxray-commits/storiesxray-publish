# Mundos propios de xr064 ("The Street of Years")
Trazadores de rayos en C, sin librerías ni GPU: imagen fotográfica con costo 0. Sirven para otros temas de lugares y números.
- `street.c`: avenida con torres de 365 ventanas (habitaciones con profundidad, ladrillo, calle mojada, niebla, faroles, mar y amanecer). Una toma real puede vivir dentro de una ventana (`tex`). Modos: 0 normal, 1 pulso, 2 apagado por pisos, 3 luces que vuelan (`SPR`), 4 radiografía, 5 calle sin fin → amanecer.
- `table.c`: 100 celulares sobre una mesa, uno por cada 1 % (para cualquier porcentaje de un estudio).
- `night.py`: pasa una toma de día a luz de velas o de lámpara sin recortes visibles. `people.py`: tomas reales, radiografía con cerebro y llamada en mano. `brain.py`: cerebro lateral.
- `plates.py` / `table.py`: cámaras y tiempos. ~3,5 s por cuadro a 1080x1920 en 2 núcleos.
Rehacer: bajar los clips de `videos/xr064-time-with-parents/footage.json` a `<work>/<id>.mp4`, compilar (primera línea de cada `.c`), `night.py`, `brain.py`, `plates.py all`, `table.py all`, `people.py all`, y copiar los mp4 a `videos/xr064-time-with-parents/hyperframes/` (no se suben al repo: contienen tomas de terceros).
