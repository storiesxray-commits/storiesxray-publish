# ALEX VS. EVERYTHING: humor absurdo cotidiano con elenco fijo (dueña, 28/11/2026)

Variante **F** de la rotación (AUTOPILOT §0b, `experiment.variant = "F_sitcom"`). Forma nueva para probar junto a A, B, D y E; el análisis del 4/12 decide cuál queda.
Documento de investigación completo de la dueña (referencia Supongamos3D, 30 reels): `topics/research/SUPONGAMOS3D_MASTER_2026-11-28.md`. Este archivo es la versión aplicada al repo: cuando chocan, ganan HUMAN.md, QUALITY.md y las reglas de este archivo.

## 1. La idea en una frase
Entretenimiento primero, dato después. Una situación cotidiana que todos vivieron (carrito con la rueda rota, cargador que solo anda en un ángulo, el amigo que nunca paga) contada por un narrador sarcástico, con escalada absurda y remate seco. Si hay un dato real, va metido adentro de la historia, nunca como clase.

Fórmula: **situación universal + frustración reconocible + reacción desproporcionada + escalada absurda + desenlace inesperado.**
Pregunta antes de escribir: "¿qué situación podemos transformar en una historia que nadie quiera dejar de mirar?", no "¿qué información explicamos?".

## 2. Lo que NO se copia de la referencia
Nada de guiones, personajes, voz, estética, modelos, logos ni desenlaces de Supongamos3D. Solo se toman mecanismos generales de humor. Todo lo de este archivo es propio de Stories X-Ray.

## 3. Elenco fijo (misma cara en todos los videos: es una serie)
Las series se permiten (HUMAN.md §7); lo que no se repite entre videos es el escenario, la paleta, los planos, la miniatura y el título. Looks del motor cartoon (`person(p, look)`); en HyperFrames, mismo color de ropa y peinado.

| Personaje | Rol | Look fijo (cartoon) | Rareza a propósito |
|---|---|---|---|
| **Alex** | protagonista = el espectador; impaciente, confiado de más, empeora todo | `{ skin: SKINS[2], hair: '#3a2618', style: 'side', top: '#2f8a8a', topKind: 'hoodie', pants: '#34425e', shoes: '#f4f1ea' }` | normal |
| **Brian** | el amigo problemático: nunca paga, llega tarde, sabe un atajo | `{ skin: SKINS[0], hair: '#e0a040', style: 'spiky', top: '#e3c13a', topKind: 'polo', pants: '#5a4a3a', shoes: '#d81e2a', beard: '#c08030', stout: true }`, actor `s: 0.86` | muy bajo y ancho |
| **Emily** | la racional; destruye un argumento con una mirada; da el remate | `{ skin: SKINS[4], hair: '#1e1512', style: 'pony', top: '#8a5ac8', topKind: 'blouse', pants: '#2e3446', shoes: '#1d1b22', glasses: '#2a2430' }` | normal |
| **Frank** | padre, jefe o vecino; reglas propias; odia la tecnología | `{ skin: SKINS[3], hair: '#d9d4c8', style: 'balding', moustache: '#d9d4c8', top: '#6a7a4a', topKind: 'cardigan', pants: '#3a3f52', shoes: '#3a2a22', stout: true }`, actor `s: 1.12` | muy alto |
| **The Brain** | el cerebro de Alex, personaje aparte que sabotea | objeto 3D propio: bola rosa con pliegues, 2 ojos grandes y brazos finos; flota sobre el hombro de Alex | — |
| **El narrador** | no aparece; comenta, anticipa y se burla | voz de `casting.comedy` (rotar) | — |

Un video usa 1 a 3 del elenco, nunca todos. No cambiarles la ropa ni el peinado (salvo pijama/abrigo pedido por la historia).

## 4. Narrador
- Inglés de EE. UU. conversacional, frases cortas, contracciones, ironía, pausa antes del remate. Una persona graciosa e impaciente con la estupidez humana, no un documental.
- Voz: ElevenLabs, `tone: "comedy"` (xr8, xr7, xr9, xr2), distinta del video anterior. 1–3 etiquetas ([sighs], [chuckles], [whispers]).
- 55–75 palabras para 20–30 s.
- Frases tipo: "Congratulations, genius." · "Of course it doesn't work." · "You had one job." · "Fantastic decision, Brian."

### Groserías (decisión por monetización, 28/11/2026)
El canal vive de anuncios: YouTube limita los anuncios con insultos fuertes al principio del video, en el título o en la miniatura, o repetidos.
- **Nunca** "f*ck" ni derivados, ni insultos fuertes. Nunca groserías en título, miniatura, descripción ni en los primeros 7 s.
- Después de los 7 s, como mucho 1–2 suaves ("hell", "damn", "screwed", "idiot") y solo si mejoran el chiste.
- El chiste tiene que funcionar igual sin la grosería. Nada escatológico explícito ni sexual.

## 5. Estructura de 25 s (orientativa, la historia manda)
| Tramo | Qué pasa |
|---|---|
| 0–2 s | Hook: frase ≤ 7 palabras + la imagen del conflicto ya en movimiento (AUTOPILOT §2b). Nada de intro. |
| 2–5 s | Quién, qué quiere, dónde. Se entiende por la imagen. |
| 5–9 s | Primer problema + primer chiste (recompensa antes de los 8 s). |
| 9–15 s | Escalada: cada intento lo empeora. Cambios de plano, comparaciones ridículas. |
| 15–21 s | Clímax: lo más absurdo (consecuencia imposible, personaje nuevo, contradicción). |
| 21–25 s | Remate seco, sin moraleja ni explicación. Puede ser una mirada a cámara y silencio. Corte rápido. |
8–12 planos por video.

## 6. Arquitecturas (rotar; anotar en `experiment.architecture`)
`object_enemy` (el objeto gana) · `bad_friend` (Brian) · `absurd_sim` (qué pasaría si, con dato real) · `universal_frustration` · `expectation_reality` · `brain_vs_alex` · `nature_doc` (documental serio sobre una estupidez humana) · `consequence_chain` · `wrong_world` (anacronismo) · `awkward_truth`.

## 7. Mecanismos de humor (usar 2–4 por video, anotar en `experiment.humor`)
Enojo desproporcionado · identificación · literalización ("my brain is fried" se fríe de verdad) · escalada absurda · objeto con voluntad · narrador antagonista · exceso de confianza y fracaso · anticlímax · anacronismo · exageración de escala · ironía visual (la imagen contradice al narrador) · comparación ridícula · seriedad aplicada a estupideces · vergüenza social · inversión de expectativa · consecuencia visual imposible · humor científico · remate silencioso · indicadores en pantalla (paciencia %, dinero perdido, vergüenza social: si es inventado, que se note).

## 8. Puntaje antes de escribir (mínimo 80/100; si no llega, otra idea)
Hook 15 · identificación universal 15 · originalidad 15 · humor 15 · desenlace 15 · potencial visual 10 · ganas de compartir 10 · viabilidad técnica 5. Anotar en `meta.json` → `experiment.score`. Escribir 3 hooks y 3 remates y quedarse con el más gracioso y claro, no el más exagerado.

## 9. Datos
Si el video afirma algo real (ciencia, cuerpo, cifras), 2 fuentes en `meta.json` como siempre. Si el chiste es inventado (ángulo de 47°, "the only cart possessed"), que se entienda como exageración. `human_angle` y `promise_check` obligatorios.

## 10. Guiones de arranque (adaptados del documento, limpios para anuncios)

### F01 · The cart · cartoon · object_enemy · todo
"Out of two hundred carts, you picked the cursed one. Three wheels work perfectly. This little guy has other plans. You want milk. Your cart wants to go to Canada. So you abandon it, and carry forty pounds of groceries like a medieval peasant. [sighs] Then a stranger takes your cart. It rolls perfectly."
- Alex + desconocido. Plano a ras del piso de la rueda que tiembla; indicador "PATIENCE 100% → 3%"; remate: Alex cargando todo mira a cámara, música se corta.

### F02 · The 47-degree charger · cartoon · expectation_reality · todo
"It's midnight. Your phone is at two percent. And you finally found the perfect position. But the cable only charges at forty-seven degrees. So you build a bridge out of a pillow and three books. Your phone is charging. Your spine is not. Then you sneeze. [pause]"
- Alex en la cama; esquema técnico con cotas sobre la estructura; remate silencioso: todo se desarma, pantalla negra, Alex mira a cámara. El ángulo es chiste (dejarlo claro con el diagrama "approved by nobody").

### F03 · Brian never pays · cartoon · bad_friend · CTA · todo
"Meet Brian. Brian has never paid for a meal. When the check arrives, his banking app stops working. Every time. But somehow, it works for a nine-hundred-dollar gaming monitor. You remind him about the money. Brian goes temporarily blind. Three years later, he still owes you twelve dollars. Send this to your Brian."
- Brian (bajo y ancho) + Alex + Emily que lo mira de costado. Contador "BRIAN OWES YOU: $12" que nunca baja. Cierre pidiendo compartir: solo si los últimos 5 no lo usaron (HUMAN.md §1).

## 11. Ideas (60 del documento; puntuar antes de usar)
Objetos enemigos (impresora apurada, microondas lava/hielo, auriculares que se enredan solos, control remoto que desaparece, silla de oficina que baja, bolsa de papas de aire, puerta automática que no te ve) · Vergüenza social (el mozo pregunta con la boca llena, saludar al que saludaba a otro, despedirse y caminar para el mismo lado, sostener la puerta demasiado lejos, olvidar el nombre en 5 s, el baile de la vereda) · El cerebro (la conversación de hace 12 años a las 3 AM, las ideas de la ducha, entrar a una habitación y olvidar para qué, 5 minutos más = 45, mirar la hora y no saberla) · Amigos (el que "ya llega" desde la ducha, el del atajo, el que desaparece con pareja, el que "no tiene hambre", el de las inversiones sin plata) · Trabajo y tecnología (la reunión que era un mail, la actualización antes de la presentación, el Wi-Fi en la videollamada, el CAPTCHA, la suscripción de 20 pasos, FINAL_FINAL_v7, el mail sin adjunto) · Cuerpo y mundo (la ducha hielo/lava, el mosquito a las 3 AM, la fila del súper, el carril de al lado, el repartidor cuando entrás al baño, el botón de cerrar del ascensor, el asiento reclinado del avión, la almohada a mil grados).

## 12. Producción (sin tocar nada de lo que ya anda)
Mismo flujo de siempre: NEW_VIDEO.md, voz por Make XR-07, `build.py` o `hf_build.py`, `qa.py`, `audit_human.py`, revisor visual independiente hasta PASS, `handoff.py`. No se toca publicación, Make, cuentas ni ElevenLabs. Blender: no está en el repo; no sumarlo sin pedido de la dueña. Motor según AUTOPILOT §1d (personas en lugares → cartoon; The Brain, simulaciones e indicadores → HyperFrames).
`meta.json` → `series: "Alex vs. Everything"`, `experiment.variant: "F_sitcom"`, `experiment.architecture`, `experiment.humor`, `experiment.score`.
