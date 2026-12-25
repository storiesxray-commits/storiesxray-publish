# Identidad sin personaje + blindaje anti-plantilla (dueño, 14/12/2026)

> **Identidad visual fija desde el 24/12/2026 (dueño): "Mundo real + radiografía", ver `topics/REALISMO.md` y la primera regla de CLAUDE.md. Donde este archivo hable de dibujos, personajes o Blender, vale lo nuevo.**

Pedido: "Exi no quiero. El formato lo veo bien, pero quiero identidad… blindar lo más posible para que YouTube no baje nada… y automatizar todo esto." Gana sobre BRAND_BIBLE (sección Exi y "Motor de enganche" punto 5). HUMAN.md y BLINDAJE_YPP siguen ganando sobre todo.

Idea central: YouTube castiga que el **contenido** parezca de molde, no que la **marca** sea consistente. Lo fijo es la marca; todo lo demás cambia en cada video.

## 1. Lo que se repite siempre (la identidad)
- **Promesa:** "There's more to the story." Cada video revela algo que la gente no sabía de algo que vive todos los días.
- **El momento X-Ray:** la revelación siempre pasa por la capa X-Ray menta (#86E8DB sobre grafito #101820): escaneo, transparencia o corte que muestra "lo de adentro". Es la firma visual del canal; la técnica concreta cambia (BRAND_BIBLE: Reality Freeze, Invisible Layers, Cause Chain…).
- **Tipografía:** Space Grotesk gruesa en titulares y palabras clave; subtítulos tranquilos.
- **Elenco de voces:** el canal suena a un elenco reconocible (las voces propias de `tools/voices.json`), siempre una que explica con curiosidad y humor seco; otra que vive la situación solo cuando suma (dueño, 25/12/2026). Nunca un personaje visual.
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

## 5. Descripciones escritas por una persona (dueño, 14/12/2026: "re parecen hechas por IA… como si lo escribe una persona… algunas más largas, más cortas, diversas formas")
Escribir como alguien que le cuenta el dato a un amigo, no como un resumen de paper.
- **Rotar el largo** (sin contar fuentes ni hashtags): corta < 450 caracteres, media 450–900, larga 900+. Nunca 3 seguidas del mismo largo (`audit_human.py`: ROJO).
- **Rotar la forma**, nunca la misma 2 veces seguidas:
  (a) 2–3 frases y listo; (b) "probalo primero" y después la explicación; (c) arranca con una cifra o una comparación ("79,999 vs 80,000"); (d) explicación charlada en 2–4 párrafos; (e) pasos numerados en minúscula; (f) opinión o comentario del canal al final ("Funny how…").
- **Cómo suena una persona:** contracciones (it's, don't), palabras simples, frases de largo distinto, alguna sin verbo, un comentario propio de vez en cuando. La keyword va natural dentro de la primera línea (no tiene que abrirla).
- **Prohibido (lo marca `audit_human.py`; 2 = AMARILLO, 3 en el video nuevo = ROJO):** revista entre paréntesis ("(Current Biology)"), listas de 3+ autores (usar "a Brown University team", como mucho un apellido), el aviso de molde "X, Y and Z are illustrations… from the sources below", remates tipo "It isn't the mattress.", "The idea:" con dos puntos, muletillas ("Not quite", "Here's the thing", "Turns out", "In other words"), raya larga (—) y palabras de IA (delve, crucial, fascinating, remarkable, testament…).
- **Honestidad sin molde:** si algo del video puede confundirse con un dato real (una pantalla, una oferta, una cuenta), aclararlo con palabras normales y corto: "(The trade-in offer on screen is made up. The numbers aren't.)". Si son personajes animados obvios, no hace falta aclarar nada.
- Fuentes: bloque "Sources:" al final con todos los links (lo exige `handoff.py`). Hashtags: 3 a 5, que no sean siempre los mismos.

## 6. Títulos con forma variada (dueño, 14/12/2026: "lo mismo con los títulos, algunas partes en mayúscula, cosas más raras, evitar que parezca todo igual")
- **Rotar la forma:** todo en minúscula ("stop daydreaming about your dream house") / oración normal / una o dos palabras en MAYÚSCULA ("Your car loses $200 at EXACTLY 80,000 miles") / pregunta directa ("Did the clock just freeze when you looked at it?") / dos frases cortas ("Spaghetti NEVER snaps in two. MIT figured out how") / cita o frase de alguien. Title Case completo, rara vez.
- Nunca 3 seguidos con la misma forma (`audit_human.py`: ROJO en el video nuevo). Mayúsculas en 1–2 palabras como mucho, nunca el título entero.
- No 3 de los últimos 5 abriendo con la misma palabra ("Why…"), nada de "(aclaración entre paréntesis)" de molde (HUMAN.md §2).
- Cambios de título de videos ya públicos: máx. 1 cada 30 días por video (HUMAN.md §3). Los programados que todavía no salieron se pueden corregir.

## 7. Leer el canal antes de escribir (dueño, 14/12/2026: "ser ultra inteligente antes de publicar, ver cómo venía todo, para que parezca que lo sube un humano")
Obligatorio en cada video nuevo y en cada reescritura, ANTES de escribir título, descripción y fijado:
1. `python tools/audit_human.py --context`: tabla de los últimos 8 (forma de título, primera palabra y largo de descripción, tipo de fijado) y qué NO repetir.
2. Leer enteros los títulos y descripciones de los últimos 3–4 como los vería alguien que entra al canal: ¿el nuevo se siente escrito por la misma persona pero otro día, con otro humor? Si se parece a alguno, reescribir.
3. Elegir a propósito forma de título, forma y largo de descripción y tipo de fijado distintos de los últimos, y anotarlos en `meta.json` → `writing` (`{"title_form", "desc_form", "desc_len", "pinned_type"}`).
4. Recién después escribir, y al final `audit_human.py --id` sin ROJO.

## 8. Videos ya públicos: de a uno por semana
`topics/REWRITE_QUEUE.json`: una tarea programada por semana, en días y horas distintos, reescribe la descripción de UN video ya público con esta guía (título solo si suena a molde y no se tocó en 30 días). Nunca varios el mismo día.
