# Blender-first production (dueño, 22/12/2026)

> "Quiero calidad cine… usar la mayoría Blender, que sea impecable, tremendo, y hay algunas cosas puedes hacer con HyperFrames, si necesitas, pero principalmente Blender… tomate el tiempo que sea."

Desde **xr060** todo video nuevo se hace así: **cada imagen del video es un render de Blender (Cycles)**. HyperFrames queda para animar esas imágenes en 2.5D, dibujar la capa X-Ray Mint, los subtítulos, la placa del logo y el armado/encode (que ya cumple QUALITY 2.0 y qa.py).

## Por qué así (medido el 22/12/2026 en la máquina de las corridas: 2 CPU, 7 GB, sin GPU)
| | segundos por cuadro 1080x1920 |
|---|---|
| Cycles 32–40 spp + denoise, escena completa | 200–800 |
| EEVEE (GL por software) | ~85 |
| Plano de Blender animado en 2.5D en HyperFrames | 0,3 |

Un video entero renderizado cuadro por cuadro en Blender serían días. Por eso: **las escenas se renderizan una vez, como placas de alta calidad, separadas en capas**, y el movimiento se hace en HyperFrames (cámara con `glide`, paralaje entre capas, capas que giran o se desplazan) más inserciones de cortes. Un video con 12–16 placas lleva 2–3 h de render en total: se lanza en segundo plano (`setsid nohup`, un solo Blender a la vez) y se espera con pausas largas.

## Archivos
- `xrb.py`: kit común (materiales procedurales: `mat`, `fabric`, `wood` (tablas), `wood_grain` (veta), `xray_mat`, `haze_mat`; geometría: `box`, `sphere`, `cyl`, `drape`; luces: `area`, `point`, `spot`, `haze`; `camera` con DOF; `only()` para capas; `render(out, samples, scale, transparent, exposure, region)`). Sin assets bajados: todo por código.
- `roulette.py` (xr060): ejemplo completo de un video. Rueda de ruleta por torno (`revolve`), mesas, fichas, monedas, zapato, auricular, salones de distintas épocas, cámara ortográfica cenital en capas (`bowl` / `rotor` / `ball`) para que HyperFrames haga girar el rotor y mover la bola en 2D sin perder el realismo.
- `room_door.py`: piloto del cuarto con la puerta (xr059).
- `Character` en `xrb.py`: prototipo de personaje 3D (cuerpo con skin modifier, cabeza con ojos reales). **Todavía no está a nivel de producción**: mientras tanto, elegir puestas en escena donde la historia se cuente con objetos, lugares, manos o siluetas, y si hace falta una persona, de espaldas, en contraluz o en plano detalle.

## Cómo se hace un video Blender-first
1. Guion, voz, `meta.json`, `xr3.json`, `sound.py` como siempre (NEW_VIDEO.md, SYSTEM_3). `meta.json → experiment.blender: true` y `engine_note`.
2. **Plan de planos pensado para 2.5D**: cámara cenital ortográfica cuando algo gira o se desplaza en el plano (ruedas, mesas, mapas); planos 3/4 con DOF para "retratos" de objetos con empuje de cámara; capas `fg` / `bg` cuando hay primer plano (paralaje real); un objeto que cambia de estado = dos placas iguales con el cambio (por ejemplo el cable sano y cortado) y corte o fundido en el momento exacto de la voz.
3. Escribir `engine/blender/<tema>.py` con una función por plano (copiar la estructura de `roulette.py`). Iterar con **previas a escala 0.4 y 12 spp** (10–40 s cada una), mirando cada una antes de la definitiva: luz motivada, exposición (AgX, empezar en −0.5), nada lavado, materiales que se lean (sin patrones repetidos de ladrillo en la madera), nada flotando (sombras de contacto, objetos apoyados).
4. Render definitivo a `videos/<id>/hyperframes/<placa>.png` (escala 1.0–1.5 según cuánto zoom de cámara lleve, 24–40 spp + OpenImageDenoise). `hf_build.py` copia las imágenes a `assets/`.
5. `index.html`: cada escena es `<image href="assets/<placa>.png">` dentro de `sNz` con `glide`; capas animadas con `transform`; la capa X-Ray Mint (mediciones, contornos, zonas) en SVG encima, alineada a la geometría conocida de la cámara (en cenital ortográfica: px por metro = 1920 / ortho_scale).
6. Igual que siempre: `--stills`, un render completo, `qa.py` (dinamismo incluido), revisor independiente, `--visual-ok`, `handoff.py`, push y programación.

## Trampas que ya pasaron
- Exposición: los primeros renders salieron lavados (luz de 1000 W + AgX). Bajar luces y usar `exposure` negativa; preferir un spot que haga una "pileta" de luz sobre la acción.
- `only()` tiene que ocultar también textos (`FONT`), metaballs y curvas, si no aparecen en las capas transparentes.
- Metaballs: `size_x/y/z` son relativos al radio; mejor deformar una malla (el zapato salió bien desde una esfera reformada).
- Objetos chicos sobre superficies (cordones, papeles): calcular la altura real de la superficie para que no floten.
- La capa que gira lleva sus brillos "pegados": funciona con giro rápido o lento; evitar luces muy puntuales sobre partes metálicas de la capa que gira.

## Placa de marca 3D (dueño, 22/12/2026)

- `engine/blender/sting.py <A|B|C> [escala] [spp]`: la X del logo en Blender (dos cápsulas plateadas que chocan, la línea menta radiografía la mitad derecha, punto rojo, anillo del avatar, "STORIES" + "X-RAY" escaneados) y la cámara atraviesa la X. 78 cuadros a 30 fps en `out/sting/<v>/`.
- Medido: escala 0.75 y 16 spp, 35–100 s por cuadro (≈ 1 h la variante entera). Se renderiza una vez y queda para todos los videos.
- Codificar: renderizar también los intermedios con `--half` (f + 0,5) e intercalar 0008, 0008_5, 0009… en una secuencia a 60 fps (`ffmpeg -framerate 60 … -crf 12 -r 60 engine/blender/sting/sting_A.mp4`, v2: cuadros 6 a 104, 3,28 s; la placa queda ~1,7 s quieta y legible. Pasa `tools/frame_audit.py` sin fallas (sin anillo de impacto: aunque sea suave, se leía como destello)). A 30 fps tartamudea dentro del video de 60 fps y además sube el umbral de cortes de `dynamics.py`; poner `dur` = duración del clip (3,28 s) para que se reproduzca a velocidad 1.
- Uso: `meta.json` → `"brand_sting": {"blender": "A", "dur": 2.6}`. `hf_build.py` monta el clip como `<video>` a pantalla completa debajo de los subtítulos (z 31) y ajusta la velocidad a `dur`. Si el mp4 no existe, vuelve a la placa SVG. Durante la placa, los subtítulos van arriba (el logotipo ocupa el centro y abajo).
- Rotar variantes A/B/C entre videos (anotar `experiment.brand_sting_variant`). Hoy está renderizada la A.

## Trampas nuevas (22/12)
- **Hijos de un objeto que después se mueve:** crear el padre en el origen, emparentar los hijos con su `location` local y recién al final poner `location`/`rotation` del padre. Si el padre ya estaba rotado/ubicado, los hijos pueden quedar en el origen del mundo (pasó con la pantalla del teléfono).
- Cables: `xrb.tube(name, puntos, radio, material)` (curva bezier con bisel), nunca cilindros por tramos.
- `roulette.py` imprime `PX <objeto> x y` (coordenadas 1080x1920) después de cada render: usarlas para alinear la capa X-Ray de HyperFrames.
- Ruleta europea: el orden 0-32-15-19… va en sentido horario visto desde arriba (ángulos negativos en Blender).

## Animación real (dueño, 22/12/2026: "se sienten como imágenes cortadas… tiene que fluir como una película")
- `engine/blender/anim.py <módulo>:<plano> <carpeta> [fps] [segundos] [escala] [spp] [desde-hasta]`: la función del plano arma la escena y pone keyframes en los cuadros 1..n (cámara que se mueve dentro del set, objetos que se mueven). Ejemplo: `roulette.anim_hero`.
- Medido: 0,6 de escala + 8 spp + OIDN y `XRB_NOHAZE=1` (sin volumen) ≈ 21 s por cuadro; con niebla volumétrica ≈ 100 s (no usarla en animación: la atmósfera va en la composición).
- Codificar cada clip: `ffmpeg -framerate 30 -i <carpeta>/%04d.png -vf "scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -crf 12 <clip>.mp4` y montarlo en HyperFrames como `<video class="clip" muted data-start data-duration>` en la escena.
- Reanuda solo: si se corta, vuelve a correr el mismo comando y saltea los cuadros que ya existen.

## Terminar un video en cola (23/12/2026, xr062 y xr063)
Todo está hecho menos el render. En una sesión nueva:
1. `bash tools/setup.sh`. **MPFB** (solo si el video usa `look.py`: ojo humano): `git clone --depth 1 https://github.com/makehumancommunity/mpfb2 /tmp/mpfb2 && mkdir -p /root/.config/blender/5.3/extensions/user_default && cp -r /tmp/mpfb2/src/mpfb /root/.config/blender/5.3/extensions/user_default/mpfb`.
2. `python3 tools/voice.py <id>` (las tomas ya están en `tts/`, no regenerar voces).
3. `setsid nohup videos/<id>/render_queue.sh > /tmp/q.log 2>&1 < /dev/null &` y esperar con pausas de 9-10 minutos SIN salida larga (reanuda solo si se corta). Mirar 1 cuadro por plano cuando termina cada uno; si hay un defecto, arreglar la escena y borrar solo esos cuadros.
4. `videos/<id>/encode_clips.sh` (acepta nombres de planos), `python3 tools/hf_build.py <id> --skip-voice --stills ...` para revisar textos, después `python3 tools/hf_build.py <id> --skip-voice`.
5. (Desde xr065, antes del render: `tools/motion_audit.py` en verde en todos los planos.) `tools/shotplan.py audit <id>` + `check`, `tools/qa.py <id>`, revisión independiente (BLENDER_PROTOCOL §8), poner en `pass` los gates 18, 19, 22 y 24 de `xr3.json` solo cuando estén verificados de verdad, `--visual-ok`, `handoff.py`, push y programar.
- Render: `use_light_tree` apagado (con muchas luces chicas es ~2x más rápido, misma imagen después del denoiser); `use_persistent_data` prendido.
- `join()` de `crossing.py`: los materiales de una malla evaluada mueren con el depsgraph; usar siempre `bpy.data.materials[m.name]` (si no, segfault).
- Kits nuevos reutilizables: `crossing.py` (ciudad de noche, moto con motociclista, autos con ruedas que giran, semáforo, trampilla), `look.py` + `eye_kit.py` (ojo humano con reflejo nítido en la córnea), `seen.py` (celular con chat, máquina de escribir, sobre, sello, medidores, moneda que gira). No repetir las mismas escenas entre videos.
