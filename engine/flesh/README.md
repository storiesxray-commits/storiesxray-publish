# engine/flesh: el cuerpo por dentro (trazador de rayos propio, sin GPU)

Hecho para xr061. Todo es nuestro y reutilizable. Compilar: `gcc -O3 -march=native -ffast-math -fopenmp blood.c -o <work>/blood -lm` (igual `organ.c`, `tubes.c`).

| Archivo | Qué da |
|---|---|
| `cells.py` + `blood.c` | vaso con glóbulos, célula que brilla, pared viva con hueco, célula de defensa que avanza y traga |
| `organ.py` + `organ.c` | corazón que late, cromosomas, cerebros de luz, fibras nerviosas |
| `organ.py` + `tubes.c` | tubos de laboratorio que se encienden |
| `bodies.py`, `lanterns.py` | bebé en el vientre, ratón, sala de 59 cerebros |
| `real.py` | tomas reales con luz DENTRO del cuerpo, línea menta, radiografía que sigue a la persona |
| `smooth.py` | cuadros intermedios por flujo óptico: 24/30 fps → 60 fps reales |

Uso: `python3 cells.py <work> s03 --stills 0.2,1.6 --w 360 --spp 3` para mirar; `--w 864 --spp 7` para el final.

## Trampas ya pagadas
- **Nada aparece ni desaparece dentro de un plano.** Lo que se quita por estar en el camino de la cámara se decide UNA vez para todo el plano (`KEEP` en `cells.py`, `Q(u)` en `nerve`). Decidirlo por cuadro hacía saltar una célula gigante 3 cuadros.
- **24 → 30 → 60 fps repite cuadros y se ve a tirones.** Leer las tomas con `real.read` (interpola desde los cps originales) y pasar TODA placa por `smooth.py` antes de montar.
- Buscar saltos: un cuadro cuyo cambio supera 1,6 veces la mediana de sus vecinos es sospechoso; mirarlo.
- Los clips de bancos no se suben al repo.
