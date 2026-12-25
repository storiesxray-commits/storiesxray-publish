# STORIESXRAY — Extreme Viral Intelligence, Anti-Swipe & Hyperretention System 3.0 (dueño, 13/12/2026)

Prompt maestro del dueño del 13/12/2026, convertido en reglas operativas y código. **Complementa** el sistema: no reemplaza HyperFrames, ElevenLabs, Make, la programación 1,5/día, QUALITY, CRAFT, HUMAN, LAB ni BLINDAJE_YPP. Donde algo ya existía, este documento dice qué archivo lo hace y qué se le sumó.

Lema: **UNPREDICTABLE TOPICS · EXCEPTIONAL EXPLANATIONS · EXTREME RETENTION · VERIFIABLE KNOWLEDGE.** La sensación final del espectador: *"I never understood it this way."*

## 0. Qué es código y qué es criterio
| Pieza del prompt | Dónde vive | Estado |
|---|---|---|
| Infinite Idea Engine + Originality Memory (§4, §37) | `tools/ideas.py`, `topics/ideas/bank.jsonl` | **Activo.** Dedup textual + de recompensa, incremental (escala a 100k). Conteo real con `python tools/ideas.py stats` |
| Embudo y costos progresivos (§30, §38) | etapas de `ideas.py` (raw → filtered → hooked → finalist → researched → ready → produced / rejected) | **Activo.** No se puede saltar etapas: `advance` exige 20 hooks para `hooked`, puntaje para `finalist`, 2 fuentes para `researched` |
| Hook Lab, First Frame, ventanas anti-swipe, loops multinivel, close→open, microhooks, auditoría segundo a segundo, matriz de afirmaciones, clasificación epistemológica, payoff, rewatch, Viral Score 3.0, red team, 24 quality gates, formato de entrega (§7–§34) | `videos/<id>/xr3.json` + `tools/xr3.py check` | **Obligatorio desde xr052**: `qa.py` lo corre y cualquier error = hold (`handoff.py`). Referencia completa: `videos/xr051-spaghetti-snap/xr3.json` |
| Anti-Boredom, Explanation, Creepy, Emotional, Visual/Audio retention (§6, §17, §21–§25) | criterio, aplicado en el guion y registrado en `xr3.json` (red team, segundos) | Reglas abajo |
| Aprendizaje real y autopsia de retención (§35, §36) | optimizador / `topics/PLAYBOOK.md` + XR-06 | Se suma la biblioteca de errores reales (§10) |

Honestidad (§42 del prompt): **las 100.000 ideas no existen todavía.** Al 13/12/2026 el banco tiene 592 ideas distintas: 493 importadas de lo que el canal ya tenía (publicadas, colas, descartadas) y **99 originales del motor**. El objetivo se cuenta solo con `ideas.py stats`, nunca a ojo.

## 1. Identidad y temas (choque resuelto con la regla del 11/12)
- **El tema puede ser cualquiera** (las 70+ categorías del prompt: universo, conciencia, creepy neurológico, dinero, marcas, historia, escenarios imposibles, infancia, nostalgia…). Lo que se repite es la calidad de la explicación, no el rubro.
- Siguen vigentes, porque no chocan: **entrada universal** (CLAUDE.md, 11/12: cualquiera en cualquier país entiende el segundo 1), **filtro de novedad** (LAB §7: novelty 4–5), **rubro distinto del video anterior**, **cada video completo** (sin partes 2), inglés para EE. UU., una voz que explica y otra solo si suma (25/12/2026), solo HyperFrames, sin Exi, sin CTA de suscripción.
- La regla "algo MUY cotidiano" del prompt de las tareas queda ampliada por esta: lo cotidiano es una de las categorías, no la única. Cola: se sigue `LAB_QUEUE.json` en orden; las ideas del motor que llegan a `researched` se promueven a la cola (`ideas.py promote`) y se intercalan por puntaje.
- **YPP (BLINDAJE_YPP.md manda):** marcas y empresas sí, como historia documentada, **sin logos, envases reconocibles ni personajes con copyright**. Personas famosas: hechos documentados, sin imitar su cara ni su voz. Condiciones médicas o psicológicas: sin estigmatizar, sin consejos de tratamiento, nada que la política médica de YouTube marque como desinformación. Nada sobrenatural presentado como real.

## 2. Motor de ideas (§4, §5, §6, §30, §37, §38)
- Unidad = **concepto + recompensa intelectual**. Los hooks alternativos van dentro de la idea (`hooks[]`) y nunca suman al conteo.
- `python tools/ideas.py add lote.jsonl idea_engine`: rechaza duplicados (texto ≥ 0,62, misma recompensa ≥ 0,70 o ≥ 75 % de palabras clave) y marca `near` las parecidas; una idea con `near` no avanza a `filtered` sin `near_ok=true` (juicio semántico del productor: ¿enseña lo mismo?).
- Filtro anti-aburrimiento antes de `filtered` (rechazar con `advance ID rejected reason=...`): parece título de clase, respuesta evidente, curiosidad ya conocida, mucho contexto previo, sin pregunta inmediata, sin explicación sorprendente, sin emoción, buen hook pero desarrollo débil, depende de exagerar, repetido, sin potencial visual, solo para especialistas. **Antes de descartar una idea educativa, probar reencuadrarla** (entropía → "¿por qué nunca viste un vaso roto armarse solo?").
- Diversidad: un lote no puede tener más del 20 % en una sola categoría ni más del 30 % entre psicología + hipotéticos + extraterrestres (§5 del prompt).
- Costos: generar y filtrar es barato; los 20+ hooks solo para `filtered` con potencial; la investigación con fuentes solo para `finalist`. Cuotas orientativas, nunca forzadas: si solo 20 son extraordinarias, se seleccionan 20.

## 3. Hook Lab y primer segundo (§7–§10)
- Por video: **≥ 20 hooks sustancialmente distintos** (hasta 50 en ideas excepcionales), de **≥ 8 arquitecturas** de la biblioteca (`xr3.py ARCH`, 40) o nuevas (`"new:nombre"`). Compiten entre sí; se elige por impacto, comprensión, curiosidad, originalidad, evidencia y capacidad narrativa, y se escribe el porqué.
- El hook elegido **es la primera frase dicha** y cumple el mismo estándar de evidencia que el resto (si tiene un dato, es una afirmación de la matriz).
- La arquitectura de apertura no se repite en los 2 videos anteriores (lo controla `xr3.py`).
- **Primer cuadro = 6 componentes que dicen una sola idea:** visual, verbal, auditivo, emocional, cognitivo y de movimiento. Tiene que funcionar **sin sonido**. Prohibido: logo, saludo, pantalla negra, intro de marca, "in today's video", imagen genérica. (La marca va recién antes del payoff: placa animada de la X, ver CLAUDE.md "LOGO ANTES DE LA MEJOR PARTE", 18/12/2026.)
- Ventanas (referencias a calibrar con métricas, no a forzar): 0–0,3 s destaca y se reconoce; 0,3–1 s crea la pregunta; 1–2 s se entiende de qué trata; 2–3 s la promesa es clara; **3–5 s primera recompensa concreta** (el gate exige ≤ 5 s).

## 4. Hiperretención (§11–§16)
- **Loops:** exactamente 1 macroloop (se cierra en el último 35 %), ≥ 2 loops más (micro, conceptual, visual, emocional, de consecuencia, de perspectiva), cada uno con pregunta, promesa y recompensa, abiertos y cerrados en orden, **nunca más de 3 abiertos a la vez**. Nada de incógnitas vacías ni suspenso falso.
- **Close → Open:** cada respuesta, si da para más, abre la pregunta siguiente desde lo que el espectador acaba de entender (vida extraterrestre → ¿por qué no la encontramos? → coincidir en el tiempo). Cadena de revelaciones, no de promesas.
- **Microhooks con información real**, no con frases de suspenso. Prohibidas (las detecta `xr3.py`): "but that's not all", "wait for it", "you won't believe", "what comes next", "keep watching", "it gets crazier", "science has the answer", "and here's why", "in today's video", saludos y pedidos de like/suscripción.
- **Auditoría segundo a segundo:** segmentos de ≤ 3,5 s que cubren todo el video sin huecos; en cada uno: qué ve, qué oye, qué entiende, qué pregunta sigue abierta, qué info nueva, qué emoción, qué ayuda visual, qué recurso, **qué riesgo de abandono** y qué recompensa. Un segmento sin info, emoción ni curiosidad se reescribe o se borra.
- **Duración la decide la explicación:** si se explica perfecto en 23 s, no se estira a 40; si el rigor pide más, no se mutila (franjas de HUMAN/AUTOPILOT siguen vigentes).
- **Densidad de curiosidad > saturación visual:** más revelaciones por segundo, no más cortes.
- **Anti-fatiga:** frases, estructuras, música, movimientos, transiciones, emociones y cierres no se repiten como fórmula (HUMAN.md + `audit_human.py` + el control de arquitectura de `xr3.py`).

## 5. Rigor (§17–§20)
- Explicación: situación reconocible → contradicción → mecanismo invisible → demostración → consecuencia → revelación → comprensión. Primero intuición, después fundamento, sin perder precisión.
- **Matriz de afirmaciones** en `xr3.json → claims`: cada frase del guion con un número, estudio o hecho tiene una afirmación con fuente (URL que también está en `meta.json → sources`), evidencia concreta, tipo de estudio, calidad, limitaciones, interpretación correcta, **clase epistemológica** (HECHO DEMOSTRADO, CONSENSO CIENTÍFICO, TEORÍA CIENTÍFICA, HIPÓTESIS, CORRELACIÓN, CAUSALIDAD, PREDICCIÓN, EXPERIMENTO MENTAL, ESCENARIO HIPOTÉTICO, ESPECULACIÓN, PREGUNTA FILOSÓFICA, INCÓGNITA ABIERTA), confianza y estado `verified`. Cada número dicho tiene que aparecer en su afirmación (lo cruza `xr3.py`).
- Fuentes: primarias primero (PubMed, Nature, Science, PNAS, Crossref, OpenAlex, Semantic Scholar, Cochrane, NASA, ESA, NBER, Banco Mundial, FMI, IEEE, ACM, universidades, archivos). **Un estudio no existe porque una IA lo nombró:** se abre y se comprueba autor, revista, fecha, DOI/URL y que diga lo que se afirma. Médico, psicológico o polémico: ≥ 2 fuentes independientes.
- Nunca inventar estudios, cifras ni porcentajes para fortalecer un hook. La incertidumbre se explica, no se tapa: "no sabemos, y esto es lo que sí".

## 6. Líneas creepy y emocional (§21, §22)
- Creepy: parálisis del sueño, sensación de presencia, Capgras, Cotard, falsos recuerdos, valle inquietante, espacios liminales, percepción del tiempo… con atmósfera cuando suma, **siempre resuelto con el mecanismo**: "esto parece imposible, pero ahora entiendo qué podría explicarlo". Sin terror convencional, sin paranormal, sin estigma.
- Emocional (infancia, nostalgia, arrepentimiento, identidad, muerte): cada emoción lleva a un mecanismo, estudio o perspectiva. Nada de motivación vacía; la emoción es puente, no manipulación.

## 7. Imagen y sonido (§23–§25)
LAB §5 manda (HyperFrames, cine). Se suma: cada elemento visual tiene función (comprender, anticipar, demostrar, comparar, descubrir); hiperretención no es hiperactividad; una imagen extraordinaria vale más que diez genéricas; subtítulos que nunca tapen lo importante. Voz: ElevenLabs según el tema (no siempre gritada), música que cambia con el descubrimiento, efectos que refuerzan revelaciones, silencio como contraste, sincronía voz-imagen-texto comprobada.

## 8. Cierre, repetición y compartir (§26–§28)
Payoff que responde la pregunta del hook dentro de la evidencia (o explica por qué todavía no hay respuesta). Nunca frase motivacional ni final abrupto. Rewatch solo si es natural (Echo Frame, alternado). Motivo real para compartir anotado en `share_reason`; sin CTA que interrumpa.

## 9. Viral Score 3.0 y gates (§29, §31–§33, §41)
- Puntaje (solo para ideas que pasaron filtros): primer segundo visual 15 · hook verbal 15 · curiosidad 15 · identificación universal 10 · originalidad 10 · capacidad de microhooks 10 · payoff 10 · profundidad educativa 5 · potencial audiovisual 5 · emocional/compartible 5 = 100, **menos penalizaciones escritas** (repetición, superficial, conocimiento previo, exageración, hook engañoso, predecible, difícil de filmar, redundante, poca identificación, sin recompensa). Mínimo para producir: **80**. La evidencia no suma puntos: sin verificación no hay video. Un 98 no es "98 % de viralizarse". `xr3.py` avisa si casi todo está en el máximo.
- **Red team de 8 roles** (antiviral, investigador, antiaburrimiento, hooks, claridad, director audiovisual, identidad, originalidad): cada uno escribe una objeción real y qué se cambió. Aprobar sin objeción no vale.
- Simulación de audiencia: herramienta editorial, nunca se presenta como dato real.
- **24 gates** en `xr3.json → gates`; críticos (originalidad, primer cuadro, primer segundo, verificación, hook = evidencia, macroloop, segundo a segundo, payoff, sincronía, derechos, técnica, identidad) tienen que estar en `pass`. Renderizado no es aprobado.
- Preguntas finales del §41 del prompt: si alguna crítica da "no", se vuelve a trabajar.

## 10. Aprendizaje real (§35, §36)
- El optimizador sigue midiendo con XR-06 (YouTube Analytics: views, engagedViews, averageViewPercentage, averageViewDuration, likes, shares, comments, subscribersGained). "Viewed vs swiped away" y la curva de retención por segundo **no salen por esa API**: se piden al dueño desde YouTube Studio cuando hagan falta; nunca se inventan.
- **Autopsia por video publicado** (cuando haya ≥ 300 vistas y 48 h): cruzar los puntos de caída disponibles con `xr3.json → seconds` (frase, imagen, transición, concepto nuevo) y anotar en `topics/PLAYBOOK.md` → "Biblioteca de errores reales" el patrón, no la anécdota. No cambiar el sistema por un solo video; correlación ≠ causa.
- Cruces que se van llenando: rendimiento por arquitectura de hook, por tipo de primer cuadro, por categoría y por estructura narrativa (todos salen de `xr3.json` + XR-06).

## 11. Flujo de una corrida de producción (se suma a NEW_VIDEO.md)
1. Tema de `LAB_QUEUE.json` (o idea promovida). `python tools/ideas.py check "<pregunta>" "<recompensa>"`: si es duplicado de algo publicado, no va.
2. `python tools/xr3.py template <id>` apenas existe `script.json` + `meta.json`. Hook Lab (20+) **antes** de escribir el resto del guion: el primer segundo se diseña como pieza propia.
3. Matriz de afirmaciones con fuentes abiertas de verdad. Loops, segundos, red team y gates con los tiempos reales de `out/<id>/timing.json` después de la voz.
4. `python tools/xr3.py check <id>` en PASS (si un cambio de guion corre las frases, se actualizan los índices `line`). `qa.py` lo vuelve a correr y bloquea si falla.
5. Al publicar: `python tools/ideas.py advance <idea> produced video_id=<id>` (si la idea venía del banco).

## 12. Calidad de imagen y dinamismo 2.0 (dueño, 14/12/2026: "videos más dinámicos en todo sentido, mucho más virales, mucha mejor calidad de imagen")
Medición de partida (`tools/dynamics.py` sobre xr040–xr052): **entre 46 % y 69 % del tiempo la imagen está casi quieta**, hay tramos de **4 a 6,6 s sin ningún evento visual**, 4,5–5,9 eventos cada 10 s, ~4 Mbps y 30 fps (con bandas de compresión visibles en los fondos oscuros). Desde **xr053** `qa.py` corre el medidor y cualquier falla = hold.

**Calidad de imagen (automática, `tools/hf_build.py`):** render a **60 fps** con intermedio casi sin pérdida (CRF 10), **desenfoque de movimiento real** (`data-motion-blur="on"`, obturador de 180°, se puede apagar por subárbol con `data-motion-blur="off"`), codificación final para YouTube: x264 slow, CRF 16, pico 12 Mbps, GOP cerrado de medio segundo, BT.709. Tope duro de 85 MB por archivo (Make Core acepta 100 MB). Costo medido: ~+40 % de tiempo de render.

**Gates de dinamismo (medidos sobre el mp4 final, más estrictos que todos los videos anteriores):** nunca más de 1,5 s de imagen quieta · como máximo 40 % del video quieto · nunca más de 3 s sin un evento visual (corte, golpe, reencuadre, revelación) · al menos 6,5 eventos cada 10 s · ≥ 6 Mbps · ≥ 50 fps.

**Cómo se consigue (sin caer en hiperactividad, que también delata "generado"):**
- **Planos de 1,8–3 s con acción adentro.** Un plano de diálogo de más de 3 s se parte con un reencuadre (`XR.punch`) en la palabra fuerte o con un contraplano.
- **Los personajes actúan cuando hablan:** `personLife(..., { speak: <índice de frase>, stress: [tiempos de palabras clave], act: 1–1.4 })` da cabeceo y acento en cada palabra, más grande en las palabras clave (en xr052 bajó el tramo quieto máximo de 1,33 s a 0,6 s).
- **Cámara viva, nunca muerta:** `XR.travel(wrapper, t, [[t, escala, cx, cy], ...], deriva)` en un envoltorio exterior (`<g id="sNlive"><g id="sNcam">`), con viaje entre encuadres y una deriva de mano sutil. `XR.punch` para cortes duros dentro de la escena; `XR.shake` en los impactos. Nunca animar con dos sistemas la misma capa.
- **Movimientos rápidos de 0,3–0,6 s** con su propia curva (llegadas `expo.out`, cámara `power2.inOut`, salidas `power3.in`); cortar en el cuadro más rápido del movimiento; 3–5 tipos de transición por video, cada una causada por algo en pantalla (zoom a través de un objeto, el objeto se vuelve el mundo, whip, inundación de color). Máximo un tercio de las uniones entre bloques son cortes secos.
- **Títulos que entran distinto en cada video** (palabra por palabra con blur, tragamonedas, detrás del sujeto…) y quedan quietos al aterrizar: el movimiento pasa al siguiente elemento o a la cámara.
- **Prohibido como relleno:** flotar, respirar o pulsar en bucle, zoom lento eterno, todo entrando con fade y deslizamiento hacia arriba.
- **Movimiento con sentido (dueño, 15/12/2026 noche, después de xr054):** "no exagerar con movimientos que no tengan sentido… a veces molesta también a la visual". Cada movimiento tiene un motivo en pantalla o en la voz; nada de saltos de personaje, zooms de ida y vuelta o sacudidas de adorno. Ante la duda, menos movimiento y mejor encuadre; el ritmo sale de cortes y planos nuevos con información.
- **Cero destellos (dueño, 15/12/2026, xr053):** nada de flashes, destellos ni golpes de luz de pantalla completa (blancos, menta o de color) para sumar eventos: se ven como errores. xr053 los usó para pasar el gate y el dueño lo rechazó. Lo que sí funciona y pasa el gate (medido en xr053 corregido): **insertos** = reencuadre seco de la capa de imagen (`<g id="sNlive"><g id="sNz">`, escala 1,25–1,8 sobre el objeto que nombra la voz, sin rebote ni temblor), con la interfaz (chips, barras) fuera de ese envoltorio y oculta si se superpone; volver al plano abierto en la palabra siguiente. Antes de cada inserto, comprobar que ningún texto ni objeto clave quede cortado a medias por el borde: o entra entero o sale entero.
- **Movimiento fluido, nunca a saltos (dueño, 15/12/2026, xr053: "no se ven fluidos los movimientos"):** dentro de un plano la cámara nunca salta: cada reencuadre o inserto es un movimiento continuo de 0,4–0,6 s con aceleración y frenado (`glide` con ease-in-out, ver `videos/xr053-ice-water-choice/hyperframes/index.html`); nada de `XR.punch` con rebote ni pasos instantáneos. Los únicos cortes secos son los cambios de plano. La actuación de los personajes usa `XR.pulseS` (sube en 0,06–0,09 s y baja suave; `personLife` ya lo usa por defecto), nunca golpes instantáneos. Control antes de entregar: contar saltos dentro de los planos (cuadro con cambio > 25 entre cuadros quietos, fuera de los cortes de `shots.json`); tiene que dar 0, salvo una acción física real (un tirón, un impacto).
- Referencia del motor: `node_modules/hyperframes/dist/skills/hyperframes/references/motion.md` y `film.md`.

## 13. Nivel cine 3.0 (dueño, 15/12/2026, después de xr053)
"Sigue con baja calidad, no se ven fluidos los movimientos, no hace que la persona realmente se meta y le genere interés. Tiene que ir a otro nivel mejor todavía, todo impecable." El dueño aceptó que cada video tarde más en salir. Obligatorio desde xr055 (xr054 ya estaba en producción):
1. **Fluidez total (§12):** cámara con `glide` (ease-in-out, cada movimiento parte de donde está la cámara), actuación con `XR.pulseS`, nada que aparezca o desaparezca en un cuadro (fundidos de 0,1–0,2 s como mínimo), cero destellos. Control: 0 saltos dentro de los planos.
2. **Cuadro 0 en movimiento:** la cámara ya se mueve y algo se dibuja o entra desde el primer cuadro, sin perder la lectura del gancho (movimiento medio de 0–1,2 s ≥ 1,5 en `dynamics.py`; xr053 tenía 0,3 y el revisor lo marcó como el mayor riesgo de abandono).
3. **Personajes con cuerpo:** si un personaje hace algo (meter la mano, señalar, agarrar, reaccionar), se ve con brazos y manos del motor: `XR.arm(id, {sleeve, skin, skinD, pose})` + `XR.armPose(id, hombro, codo, muñeca)` cada cuadro, manos `XR.hand(id, {pose: open|relaxed|point|fist|grip})`. Prohibido el brazo-tubo sin hombro y la mano-bola. Gestos al hablar (no solo cabeceo).
4. **Profundidad y luz:** cada plano con 3+ capas (primer plano desenfocado, sujeto nítido, fondo con desenfoque), luz motivada de una fuente que se ve o se entiende (`XR.lightRays(x, y, {ang, spread, len})`, estática), sombra de contacto bajo todo lo que toca una superficie (`XR.contact(x, y, ancho)`), paleta con contraste de temperatura (frío/cálido) que cuenta la historia.
5. **Contexto concreto:** cada plano muestra dónde y con quién pasa lo que se dice (en xr053 el plano de la colonoscopía era solo un monitor: tenía que verse la sala, la camilla, el médico, sin nada gráfico). Nunca un objeto solo en el vacío ni un tramo de 2 s con un contador como única novedad.
6. **Más cobertura:** un plano, contraplano o inserto nuevo cada ~2 s, con 3–5 tipos de transición con causa (match cut, el objeto se vuelve el mundo, barrido de cámara, X-Ray).
7. **Revisión:** el revisor independiente pone "Dirección visual" ≥ 8 (no 7) y contesta explícitamente "¿se ve como cine o como presentación vectorial?" mirando cuadros a tamaño real; si la respuesta es presentación, FAIL. Revisar también 10 cuadros seguidos a 60 fps en cada movimiento de cámara.
8. **Tiempo:** si la corrida no alcanza, hold con `hold_reason` detallado y la siguiente corrida lo termina primero. Nunca recortar escenas ni bajar el nivel para que salga.

