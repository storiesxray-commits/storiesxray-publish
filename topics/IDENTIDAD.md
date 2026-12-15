# Identidad sin personaje + blindaje anti-plantilla (dueño, 14/12/2026)

Pedido: "Exi no quiero. El formato lo veo bien, pero quiero identidad… blindar lo más posible para que YouTube no baje nada… y automatizar todo esto." Gana sobre BRAND_BIBLE (sección Exi y "Motor de enganche" punto 5). HUMAN.md y BLINDAJE_YPP siguen ganando sobre todo.

Idea central: YouTube castiga que el **contenido** parezca de molde, no que la **marca** sea consistente. Lo fijo es la marca; todo lo demás cambia en cada video.

## 1. Lo que se repite siempre (la identidad)
- **Promesa:** "There's more to the story." Cada video revela algo que la gente no sabía de algo que vive todos los días.
- **El momento X-Ray:** la revelación siempre pasa por la capa X-Ray menta (#86E8DB sobre grafito #101820): escaneo, transparencia o corte que muestra "lo de adentro". Es la firma visual del canal; la técnica concreta cambia (BRAND_BIBLE: Reality Freeze, Invisible Layers, Cause Chain…).
- **Tipografía:** Space Grotesk gruesa en titulares y palabras clave; subtítulos tranquilos.
- **Elenco de voces:** el canal suena a un elenco reconocible (las voces propias de `tools/voices.json`), siempre una que explica con curiosidad y humor seco, y otra/s que viven la situación. Nunca un personaje visual.
- **Miniaturas:** familia fija (cuadro real del video, objeto grande, 2–4 palabras gruesas) + un elemento variable por tema (HUMAN.md §2).
- **Exi: no aparece nunca** (`brand.x01 = "none"`).

## 2. Lo que no se repite nunca (el blindaje)
Controlado por `tools/audit_human.py` (lo corre `handoff.py`; ROJO = hold):
- **Gancho y estructura:** 8+ arquitecturas de gancho (xr3.json), `hook_type` y `technique` distintos del video anterior.
- **Cierre y pedido de suscripción:** 1 de cada 3 como mucho, nunca con la misma frase ni en el mismo lugar.
- **Títulos:** sin moldes; no 3 de los últimos 5 abriendo con la misma palabra ("Why…").
- **Descripción:** texto escrito para ese video. Controles nuevos (14/12/2026):
  - no 3 de los últimos 5 con la misma primera palabra (ROJO). La keyword va en la primera línea, pero puede ir en el medio: abrir con la escena, una cifra, un dato o una frase corta.
  - parecido de texto con cualquiera de los últimos 30 videos: más de 0,12 de frases de 4 palabras en común = AMARILLO, más de 0,20 = ROJO. Las fuentes y hashtags no cuentan.
- **Comentario fijado:** rotar 4 tipos (pregunta al público / dato extra / reto "probalo ahora" / opinión del canal). Máx. 3 seguidos del mismo tipo (ROJO desde el 4.º). Parecido de texto > 0,25 con otro fijado = ROJO. Nunca el mismo pedido de temas siempre.
- **Nunca prometer otro video** ("tomorrow", "part 2", "next video") ni en el fijado ni en la descripción: cada video es completo.
- **Fuentes:** 2+ links https en la descripción (ya obligatorio).
- **Salud y dinero:** el narrador nunca da consejos; curiosidad y datos con fuente.
- **Contenido sintético:** `altered_or_synthetic_realistic` siempre definido.

## 3. Lo que hace el dueño a mano (no se automatiza a propósito)
Automatizar esto es justo lo que delataría al canal:
- Pegar y fijar el comentario fijado de cada video (está en `publish/<id>/metadata.json` → `pinned_comment`).
- Responder 3–5 comentarios de cada video en su primera hora.
- 1 post de Comunidad por semana.
- Mirar los programados en YouTube Studio y frenar el que no guste.

## 4. Videos ya subidos
No se editan en masa (HUMAN.md §3). Los controles nuevos aplican desde el próximo video. Al 14/12/2026: xr048 tiene en `pinned_comment` "Tomorrow: …" → no pegarlo / editarlo a mano si ya está fijado.
