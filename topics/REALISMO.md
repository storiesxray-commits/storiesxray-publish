# Realismo extremo en HyperFrames (dueño, 24/12/2026)

> "Blender no me gustó… elevar la calidad al extremo en los videos con hyperframes… nos estamos quedando muy muy cortos… necesito muchísimo más realismo."

## Diagnóstico (mirando xr055 a xr059 cuadro por cuadro)
Caricaturas planas con contorno negro, la misma cara de frente en casi todos, brazos de tubo, fondos con pocas formas, planos que son una placa con
un rótulo. Más detalle sobre ese dibujo no lo vuelve real: cambia la materia prima.

## La forma nueva: "Mundo real + radiografía"
1. **Mundo real:** filmaciones reales de personas (bancos con licencia comercial gratuita), elegidas gesto por gesto para el guion.
2. **Radiografía nuestra:** `tools/footage.py` genera el gemelo X-Ray de la MISMA toma: el esqueleto sigue el cuerpo de la persona cuadro por cuadro. La línea
   menta cruza el cuadro y lo revela (dos `<video>` apilados, `clip-path` del gemelo pegado a la línea). Es la firma del canal.
3. **HyperFrames:** luz y color unificados (`--look`), profundidad (texto o gráfico entre la persona y el fondo), gráficos con perspectiva y luz de la toma,
   pantallas de celular reemplazadas por las nuestras, grano, subtítulos v2, placa, sonido.
**Nada de personajes dibujados** (`XR.person`, `XR.arm`, `XR.hand`) en videos nuevos, ni un dibujo pegado sobre una filmación.

## La mezcla (dueño, 24/12/2026: "combinar escenas reales mucho mejor, porque la gente se va a enganchar más todavía")
Cada video alterna tres capas; nunca dos planos seguidos del mismo tipo salvo que la historia lo pida:
- **Escena real (≈ 50 %):** el gesto que todos reconocen. Abre el video (cuadro 0 = una persona real en pleno gesto) y lo cierra.
- **Escena real intervenida (≈ 30 %):** la misma toma con radiografía, pantalla de celular nuestra, dato o gráfico metido en el espacio, detrás de la persona.
- **Lo que no se puede filmar (≈ 20 %):** cerebro, células, el estudio, la escala; hecho en HyperFrames con volumen, luz y profundidad, y entrando
  desde la toma real (la cámara se mete en la persona, la línea menta lo abre), nunca como placa suelta.

## Armado
- 8 a 14 tomas por Short, 2 a 5 s cada una, con corte por movimiento. Mismo mundo: hora, temperatura de luz y vestuario compatibles.
- `bash tools/footage_setup.sh` una vez; después `/opt/fv/bin/python tools/footage.py <clip> videos/<id>/hyperframes <nombre> --start s --dur s --look night`.
- 2 a 4 momentos X-Ray por video, solo cuando la voz explica lo de adentro. El plano X-Ray necesita una sola persona, visible y sin nada delante.
- Original ≥ 1080 px de ancho útil (`soft_source` frena). Mirar todos los cuadros del gemelo: huesos fuera del cuerpo = toma descartada.
- `videos/<id>/footage.json`: `{"clips": [{"name", "page", "author", "license", "downloaded", "shows", "used_for", "xray": bool, "warnings": []}]}` y
  `experiment.footage: true` en `meta.json`. Nunca la misma toma en dos videos (`qa.py` lo frena).

## Licencia y monetización (no negociable)
- Solo bancos con uso comercial gratis (Pexels, Pixabay, Mixkit "Free License"). Leer la licencia de CADA toma. Nada bajado de YouTube, TikTok o películas.
- La licencia no alcanza para monetizar: YouTube mira si el video aporta algo propio. Por eso cada video lleva guion investigado, voces, radiografía
  y gráficos hechos para ese tema. **Nunca un pase de tomas de banco con voz encima:** como mínimo la mitad de los planos con trabajo nuestro visible.
- La persona filmada nunca queda mal: no decir ni insinuar que ELLA tiene un trastorno, una adicción, una enfermedad o hizo algo malo.
- Sin marcas visibles, sin chicos en temas de miedo o angustia, sin audio original.

## Si todavía no hay acceso a los bancos
Sin tomas reales no se finge: hold con `hold_reason: "falta acceso a filmaciones"` y aviso al dueño. No volver a caricaturas ni a Blender para llenar.

## Rehacer xr061 a xr064 (dueño, 24/12/2026: "reprogramar todos los otros que venías haciendo")
Orden: xr063 (el visto), xr064 (tiempo con tus padres), xr062 (la moto), xr061 (una parte de vos). Por cada uno:
1. Se conservan `script.json`, las tomas de voz de `tts/`, las fuentes y los datos. No se regeneran voces.
2. Se sacan `shotplan.json`, `render_queue.sh`, `encode_clips.sh`, `px.py`, los clips de Blender y `experiment.blender`; `experiment.footage: true`.
3. Plan de tomas nuevo frase por frase (qué gesto real cuenta esa frase), búsqueda, `footage.json`, `index.html` nuevo, `sound.py` con los eventos nuevos,
   `xr3.json` actualizado (primer cuadro, segundos, gates en `pass` solo si se verificaron).
4. `qa.py`, revisor independiente (CRAFT §10), `audit_human.py`, `handoff.py`, push y programación normal.
