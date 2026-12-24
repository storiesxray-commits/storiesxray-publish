# Mundos fotográficos propios (xr065, déjà vu)
Trazado de caminos real en CPU (Mitsuba 3 + Open Image Denoise + modelos CC0 de Poly Haven). Sin Blender y sin costo.
- `lib.py`: materiales, modelos glTF, cámara, `Film` (luz a media resolución, denoise por cuadro y promedio en el tiempo sobre la superficie real, textura a 1080x1920) y `xray()` (radiografía verdadera: cada superficie que cruza el rayo suma su borde).
- `rooms.py`: UNA distribución, dos pieles: `aquarium()` y `waiting()`. `props.py`: pasillo con cuadros y laberinto de seto con el mismo recorrido, marco vacío, visores, moneda. `shots.py`: cámaras y cola (retoma donde quedó). `xr.py`: esqueletos. `real.py`: tomas reales (reencuadre, máscara, borrado de la estampa de la remera).
- Instalar: `python3 -m venv /opt/rt && /opt/rt/bin/pip install mitsuba numpy pillow trimesh scipy pyoidn opencv-python-headless`; `get.py m <modelos>` / `get.py t <texturas>` baja de Poly Haven. Trabajo en `/tmp/w65`.
- Costo: 6 a 12 s por cuadro en 2 núcleos; la primera imagen de cada toma tarda 2 a 4 min. No correr dos escenas a la vez (memoria).
