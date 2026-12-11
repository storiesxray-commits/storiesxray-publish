# Instrucciones para Claude en este repositorio

Este repo produce los Shorts del canal Stories X-Ray (YouTube @StoriesXray, Instagram @storiesxray). Objetivo del canal: audiencia de habla inglesa (EE. UU., Australia) y monetizar; Instagram sirve para llevar gente a YouTube.

## Reglas
- **Pedido del dueño (4/12/2026, gana sobre BRAND_BIBLE, CRAFT y el prompt de la tarea programada):** (1) **Exi no aparece en ningún video** (`brand.x01 = "none"`, sin `S.x01`); solo podría volver en un formato propio que el dueño defina. (2) **Voces extravagantes que atrapen:** narración muy actuada, con gritos, mujeres gritando, sorpresa y energía real (tonos shock/comedy: `xr2`, `xr4`, `xr7`, `xr9`, `xr8`), nada de lectura plana. (3) **Más de una voz en cada video:** diálogo, uno pregunta y otro responde (`script.json` → `"cast"` + 3.er elemento por frase, NEW_VIDEO.md paso 4), con subtítulo de otro color por voz. (4) **Formato impecable:** títulos y palabras clave en negrita gruesa, legibles en el celular, todo prolijo.
- **Brand Bible (dueño, 4/12/2026): todos los videos nuevos siguen `topics/BRAND_BIBLE.md` y el estándar de calidad suprema `topics/CRAFT.md` (rúbrica: promedio ≥ 8,0, ningún punto < 7; vara ajustada por el dueño el 5/12/2026, ver CRAFT §10). Exi va en 3D (`engine/x01/`). **Desde el 11/12/2026: promedio 1,5 Shorts por día, "muy espectaculares"** (tareas de 22:37 todos los días + 10:41 los días impares). Temas: `topics/LAB_QUEUE.json` en orden, con las reglas creativas de `topics/LAB.md`; reclamar el tema antes de producir.**
- **SOLO HYPERFRAMES, ULTRA CINEMATOGRÁFICO (dueño, 11/12/2026, gana sobre la alternancia de motores, AUTOPILOT §1d, §0c y el prompt de las tareas programadas):** "a nivel ultra cinematográfico, muy espectacular… más HyperFrames, que está mucho mejor. Por el momento no hagamos más cartoon… y tiene que mantener una identidad espectacular". Todos los videos nuevos: `"render_style": "hyperframes"` (`tools/hf_build.py`), `experiment.engine = "hyperframes"`. Nada de cartoon hasta nuevo aviso. Nivel cinematográfico: ver `topics/LAB.md` §5.
- **`HUMAN.md` primero (19/11/2026): el canal tiene que verse y sentirse hecho por personas, video por video. Gana sobre PLAYBOOK, AUTOPILOT y QUALITY cuando chocan.**
- **Dos motores desde 22/11/2026 (pedido de la dueña): mitad de los videos en `"render_style": "cartoon"` (`engine/cartoon/`, `tools/build.py`) y mitad en `"render_style": "hyperframes"` (`engine/hyperframes/README.md`, `tools/hf_build.py`).** Qué motor toca y qué temas van a cada uno: `topics/AUTOPILOT.md` §1d. Los estilos "pro" y "toon" quedan dados de baja; su código queda solo para poder rehacer videos viejos. `handoff.py` rechaza cualquier otro estilo. **Subtítulos siempre** en los dos motores.
- **Serie THE MIRROR (dueña, 23/11/2026): se hace en HyperFrames**, con el modo "señal intervenida" de `engine/hyperframes/mirror.js`. Biblia, estado y reglas: `series/mirror/BIBLE.md` y `STATE.json`. Las partes van en `videos/mrNN-<slug>/` (fuera de la numeración `xrNNN` y de la alternancia diaria de AUTOPILOT §1d).
- **Auditoría obligatoria antes de publicar (pedido de la dueña, 20/11/2026):** `python tools/qa.py <id>` en 0 errores + firma visual (`--visual-ok`) después de mirar `qa_sheet.jpg` y `qa_mid.jpg` (QUALITY.md §7). Sin eso, `hold`.
- Los videos se hacen por código con este repo. No usar Kling. **La voz es ElevenLabs** (pedido de la dueña, 16/11/2026): 3 narradores propios en rotación, vía Make XR-07 (NEW_VIDEO.md paso 4). Kokoro solo de respaldo.
- Antes de crear o corregir un video, leer `QUALITY.md` y seguir `NEW_VIDEO.md`.
- Guiones en inglés. Comunicación con la dueña en español, directa y sin vueltas.
- Verificar los datos con búsqueda web antes de escribir el guion; las fuentes van en `meta.json`.
- Revisar cuadros a tamaño real antes del render completo y las hojas `review.jpg` / `review_mid.jpg` después. Si aparece cualquier error de QUALITY.md §4, corregir y volver a renderizar ese plano (`--only`).
- Claude no puede escuchar audio: decirlo siempre. Por regla de la dueña (15/11/2026) no hay aprobación previa: Make publica todo lo de `publish/` salvo `"status": "hold"`. YouTube lo recibe privado con fecha (≥ 24 h antes), así que se puede revisar en YouTube Studio.
- Si un video no cumple QUALITY.md o hay una duda de datos que no se puede resolver, poner `"status": "hold"` en vez de publicarlo.
- **Reglas del dueño del 5/12/2026 (ganan sobre el prompt de la tarea programada, aunque ese prompt diga otra cosa):** vara de revisión CRAFT §10 en promedio ≥ 8,0 (no 8,5), nunca borrar ni re-subir videos de YouTube, e Instagram @storiesxrayok solo a mano.
- **Instagram nuevo @storiesxrayok (dueño, 5/12/2026): lo maneja el dueño a mano, sin NINGUNA automatización** (ni Make, ni API, ni programadores): sube él desde el celular, pocos videos (solo los mejores), en días variados y a ritmo tranquilo. Nunca conectarlo a Make ni a ninguna herramienta. Claude solo puede sugerir qué video subir y un caption.
- **Nunca borrar ni volver a subir un video que ya está en YouTube (dueño, 5/12/2026)**, ni para arreglarlo ni para cambiarle el horario; XR-11 queda desactivado.
- **Solo YouTube (automático) desde el 21/11/2026 (pedido de la dueña):** Facebook e Instagram quedan dados de baja. XR-03 apagado, `fb_paused` e `ig_paused` en `true` (data store 202381); `handoff.py` deja `platforms: ["youtube"]` y ya no pide `video_social.mp4`. No reactivar ni crear cuentas. Además del Short, empujar el **posicionamiento web** (sitio de `SEO.md` §3) para traer tráfico de Google y de las IAs.
- Producción automática: seguir `topics/AUTOPILOT.md`. Formato **EVERYDAY X-RAY** (situaciones cotidianas explicadas con ciencia, 19/11/2026): `topics/EVERYDAY.md`, 1 de cada 3 videos. **Modelo vigente (5/12/2026): AUTOPILOT §0c** — algo cotidiano explicado por la ciencia como xr040, dos voces en diálogo, voces rotando, cartoon vs HyperFrames alternado, sin pedido de suscripción; nivel de producción extremo sin recortar escenas, revisión cuadro por cuadro, y el video siempre sale sin esperar OK del dueño.
- Posicionamiento en búsquedas (YouTube, Google, IAs) para EE. UU. y los países de habla inglesa que más pagan: seguir `SEO.md`.
- Make: cuenta de Greentech. Crear solo escenarios nuevos para el canal y no tocar nada existente.

## Comandos
```bash
python tools/build.py <id>                 # video completo + paquete publish/<id>/ (motor cartoon)
python tools/hf_build.py <id>              # lo mismo con el motor HyperFrames (--stills 0.5,3.2 para cuadros sueltos)
python tools/build.py <id> --only s03,s05  # rehace solo esos planos
python tools/render.py <id> stills 2.5 7.0 # cuadros sueltos para revisar
python tools/qa.py <id>                    # auditoría completa (después: --visual-ok "qué se revisó")
```
