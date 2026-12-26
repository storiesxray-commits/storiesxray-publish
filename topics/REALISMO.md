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

## Primero el tema, después la forma (dueño, 24/12/2026: "diferentes tipos de temas… muchos videos no tienen personas, tienen objetos, otras cosas o escenas… tenés que ver muy bien cómo lo desarrollamos… iniciar perfecto")
Antes de buscar tomas o escribir código, anotar en `meta.json` → `experiment.subject` el tipo y en `experiment.why_this_form` por qué esa forma cuenta mejor ESTE tema.
| Tipo (`subject`) | Lo real | Lo nuestro | Entrada a lo de adentro |
|---|---|---|---|
| `body` cuerpo, sueño, miedo | una persona en el gesto exacto | esqueleto que sigue el cuerpo, cerebro, nervios | la línea menta la cruza |
| `object` cosas, comida, aparatos | el objeto en acción, muy de cerca | su interior pegado al objeto (`--object`), corte, calor, fuerzas | se abre y se ve cómo funciona |
| `place` lugar, viaje, espacio, historia | el lugar con vida (gente lejos, clima, luz) | reconstrucción, escala, mapa con relieve, línea de tiempo | la cámara baja o retrocede en el tiempo |
| `social` pareja, amigos, trabajo, celular | dos personas o las manos con la pantalla | chat propio, lo que piensa cada uno, el experimento | se entra a la pantalla o a la cabeza |
| `number` plata, azar, probabilidades | el objeto que representa el número (moneda, billete) | cientos de copias que se mueven y se cuentan solas | una se vuelve miles |
| `invisible` tiempo, universo, partículas | algo cotidiano que lo hace sentir | casi todo nuestro | el objeto cotidiano se transforma |
- El tope de video plano (26 %) vale para todos los tipos.
- **No poner una persona porque sí.** Si la historia es de un objeto, el protagonista es el objeto.
- Dos videos seguidos nunca con el mismo `subject` y la misma entrada a la vez.

## Inicio perfecto (los primeros 2 segundos)
- **Arranque de impacto (dueño, 25/12/2026: "arrancar con algo de banco muy perfecto… es todo: música, efectos y qué decimos en los primeros segundos"):** imagen + primera frase + música + efecto se diseñan juntos como un solo golpe (`opening` en `treatment.json`). Puede ser una toma de banco si es perfecta (≥ 4 comparadas) o algo nuestro. `tools/story.py` mide que haya sonido antes de 0,3 s y con fuerza.
- **Cuadro 0:** algo reconocible, ya en movimiento y con algo que no cierra. Se entiende sin sonido y en miniatura. Nada de negro, logo, título solo ni plano general.
- **0,0 a 0,3 s:** primer sonido real de lo que se ve + primera palabra. **≤ 1,5 s:** la contradicción completa. **≤ 2,5 s:** primer cambio de imagen, que sube la intriga.
- **La contradicción se VE en el cuadro 0, no solo se dice (dueño, 25/12/2026: "siempre los primeros segundos de cada video son importantísimos para frenar el scroll"):** taparle el sonido y mirar solo ese cuadro con el primer subtítulo. Si imagen y texto dicen lo mismo, o parece una escena linda más, se cambia la toma. Ejemplo: xr066 abría con un abrazo bajo "Best day of your life"; ahora abre con una cara llorando.
- **El arranque es lo MÁS atrapante de todo el video (dueño, 25/12/2026: "algo muy atrapante siempre, más aún que todo el video"; vale para TODOS):** un revisor que no hizo el video mira a 270 px, sin sonido, el cuadro 0 de 3 aperturas y el plano más fuerte del resto, y les pone nota de 0 a 10 a "¿dejaría de deslizar?". La apertura elegida necesita ≥ 9 y MÁS nota que cualquier otro plano. Si un plano de más adelante gana, se abre con esa imagen (sin revelar la respuesta) o se busca una mejor. Va en `xr3.json` → `opening_test`; `tools/xr3.py` frena desde xr066. No se infla la nota ni se debilita el resto para pasar. Atrapa con algo verdadero del tema: nada de engaño, sangre ni gente en peligro.
- **Mirar la toma antes de creerle al plan:** si el guion dice "llora", en la toma tiene que haber alguien llorando de verdad. Si no, se busca otra.
- Probar 3 aperturas distintas en cuadros sueltos, verlas a 270 px de ancho y elegir una; anotar en `xr3.json` por qué ganó.

## La mezcla (dueño, 24/12/2026: "escenas reales para generar mucho interés y la gente se quede, pero todo lo otro sea nuestro")
**Regla vigente (dueño, 25/12/2026 10:25: "solo plano video sin ninguna animación nuestra en esa escena puede máximo entre 30 a 35 %… si tiene radiografía ya es otra cosa"): video plano entre 18 y 26 %, según lo que necesite cada tema (última cifra, 10:41; arriba de 26 % no sale), solo como apoyo.** Medido en segundos de pantalla:
- **Video plano (`real`, máximo 26 %):** una toma de banco sin ninguna animación nuestra en esa escena. Color, grano, subtítulos o la placa no la sacan de esta categoría.
- **Toma con animación nuestra (`augmented`):** radiografía, pantalla nuestra o un gráfico que actúa y explica dentro de la escena. NO cuenta como video plano. Siempre tiene que haber algo de banco, plano o con animación nuestra; menos de 18 % de video plano está bien (dueño, 25/12/2026 10:42).
- **Todo nuestro (≥ 50 %, sin contar las tomas con radiografía; dueño, 25/12/2026):** mundos, objetos, cortes, experimentos y mecanismos hechos por código, con volumen, luz, materiales y movimiento. Nunca placa suelta, caricatura ni dibujo plano.
- **Una idea visual por video** (`visual_idea` en `treatment.json`): una imagen propia que explica el tema y crece en ≥ 3 etapas. Los demás planos salen de ella o vuelven a ella.
- Cada toma de banco lleva `earns_place`: qué ayuda a sentir o entender que nosotros no podríamos construir.
- Cada plano lleva `role` y `because` (qué dejó abierto el anterior y qué avanza este). Nunca más de 8 s lejos del protagonista de la historia, que puede ser un objeto o un mundo nuestro.
- `footage.json` lleva `"mix": {"real", "augmented", "ours"}` medido sobre el corte final; tiene que coincidir con los planos. Ver `python3 tools/story.py bank <id>`.

## Marca, sonido y terminación (dueño, mismo mensaje)
- **Animación del logo siempre**, breve (1,8 a 3,3 s), justo antes de lo más importante, con la frase de marca dicha y sonido propio. Nunca al principio.
- **Música compuesta para ese guion:** arranca en el gancho, crece con la intriga, se calla antes del dato clave y resuelve al final. Baja sola debajo de la voz.
- **Efectos de sonido en capas:** ambiente del lugar, gesto real (sábana, vidrio, pasos), barrido de la radiografía, golpe grave en la revelación.
  Cada uno en el cuadro exacto de lo que se ve; nada de efectos de relleno.
- **Efectos de imagen con motivo:** foco que cambia, entrada a través del cuerpo, partículas y luz del lugar, desenfoque real, transición por forma o movimiento.
- **Cero errores:** todos los controles en verde y revisor independiente sobre el archivo final, cuadro por cuadro. Con un solo defecto visible no sale.

## Armado
- Pocas tomas de banco (video plano: 26 % como máximo), 2 a 5 s cada una, con corte por movimiento. Mismo mundo: hora, temperatura de luz y vestuario compatibles.
- `bash tools/footage_setup.sh` una vez; después `/opt/fv/bin/python tools/footage.py <clip> videos/<id>/hyperframes <nombre> --start s --dur s --look night`.
- 2 a 4 momentos X-Ray por video, solo cuando la voz explica lo de adentro. El plano X-Ray necesita una sola persona, visible y sin nada delante.
- Original ≥ 1080 px de ancho útil (`soft_source` frena). Mirar todos los cuadros del gemelo: huesos fuera del cuerpo = toma descartada.
- `videos/<id>/footage.json`: `{"clips": [{"name", "page", "author", "license", "downloaded", "shows", "used_for", "xray": bool, "warnings": []}]}` y
  `experiment.footage: true` en `meta.json`. Nunca la misma toma en dos videos (`qa.py` lo frena).

## Licencia y monetización (no negociable)
- Solo bancos con uso comercial gratis (Coverr con `tools/coverr.py`, Mixkit "Free License", y los demás de CLAUDE.md "MÁS BANCOS"). Leer la licencia de CADA toma. Nada bajado de YouTube, TikTok o películas.
- La licencia no alcanza para monetizar: YouTube mira si el video aporta algo propio. Por eso cada video lleva guion investigado, voces, radiografía
  y gráficos hechos para ese tema. **Nunca un pase de tomas de banco con voz encima:** al menos 70 % del tiempo en pantalla con trabajo nuestro visible.
- La persona filmada nunca queda mal: no decir ni insinuar que ELLA tiene un trastorno, una adicción, una enfermedad o hizo algo malo.
- **Blindaje de monetización (dueño, 24/12/2026: "que un gran porcentaje sea nuestro, creado y con la identidad del sistema"; lo frena `qa.py` desde xr065, `shotplan.rights_check`):**
  (1) **≥ 50 % del tiempo TODO nuestro, sin contar las tomas con radiografía,** en cualquier tipo de tema; video plano de banco ≤ 26 % (dueño, 25/12/2026); la toma con radiografía no cuenta como plana.
  (2) **Descripción:** una o dos frases, escritas distinto cada vez, que digan qué hicimos nosotros para ESE video y nombren cada banco usado. No pegar la lista de 10 a 15 links (los créditos no dan derechos y parece un compilado): la lista completa con página y licencia es `footage.json`. Excepción: CC BY exige autor y link.
  (3) Solo bancos conocidos; nada "Restricted", NC, ND, SA ni editorial. No afirmar en la descripción nada que no sea cierto (las voces son sintéticas: no decir "nuestras voces").
  (4) Si llega un reclamo de Content ID: mirar `footage.json`, y disputar solo si la licencia de ese clip lo respalda.
- **Trampa de Mixkit (24/12):** muchas tomas son "Restricted License" (solo uso personal; prohíbe YouTube monetizado) aunque el código de la página diga Free. Verificar SIEMPRE con `python3 tools/mixkit.py info <toma>`, que lee el botón de descarga. La serie 51385–51406 (una misma actriz, de noche, 4K) es Free. Consultas espaciadas: ~30 seguidas activan su 429; no se saltea.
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

## Filmaciones: qué funciona (24/12/2026)
- **Mixkit** (Stock Video Free License: uso comercial y YouTube, sin atribución obligatoria). Pexels y Pixabay frenan con control anti-bots: no se saltea.
- Bajar solo los clips que usa cada video, nunca en masa. Los clips crudos o graduados **no se suben a este repo público**: en `footage.json` van página, autor, licencia y tiempos, y se vuelven a bajar.
- Abrir el archivo de mayor tamaño y medirlo: varias páginas anuncian 4K y solo entregan 720.
- Marcas, logos o personajes de terceros dentro de la toma son responsabilidad nuestra: sacarlos de cuadro.
- **Celular con pantalla verde:** `tools/screen.py` pone nuestra pantalla y deja los dedos adelante. Ejemplo completo: `videos/xr063-left-on-read/hyperframes/make_plates.py`.

## Dónde buscar (dueño, 26/12/2026: "todas las páginas que están disponibles"; probado ese día a las 09:20)
Buscar en ≥ 4 por toma y anotar en `treatment.json` → `takes_search`. La licencia se lee en la página de CADA clip.
- **Personas, casas, gestos:** Coverr (`tools/coverr.py`), Mixkit (`tools/mixkit.py`; responde 429 si se piden varias páginas seguidas: esperar, no insistir), Videezy y Vecteezy (solo si la licencia gratis de ese clip deja uso comercial), Beachfront B-roll (CC BY 3.0: autor y link en la descripción).
- **Cine viejo, laboratorios, animales, familias de otra época:** archive.org (solo ítems con dominio público o CC0/CC BY declarado). Es lo que menos parece banco.
- **Cosas que nadie filmó con un actor:** NASA (images-api.nasa.gov), NOAA Ocean Exploration, CDC PHIL, DVIDS (leer su página de uso: pide aviso de no respaldo y tapar insignias), Wikimedia Commons (CC0 o CC BY; mandar un User-Agent propio).
- **Paisaje y texturas:** Dareful (CC BY 4.0), Free Stock Footage Archive (CC BY 4.0: granos, partículas, luces).
- **No usar:** Motion Places (gratis solo para evaluar; publicar exige licencia paga). Frenan robots y no se saltea: Pexels, Pixabay, Videvo, Mazwai, ISO Republic, Pond5, Europeana, Library of Congress, StockSnap. Vidsplay no deja leer sus términos: no usar hasta poder leerlos.
- **Señales de toma de banco (descartar):** actor que posa o sonríe a nada, oficina blanca, cámara lenta sin motivo, luz pareja sin origen, gesto que empieza cuando empieza el clip, belleza sin acción. **Señales buenas:** un gesto a medio hacer, algo sale un poco mal, luz de un lugar real, la persona no sabe que la miran.
- Una segunda aparición de la misma toma no se vuelve a buscar: `"take_of": "<id del primer plano>"`.
