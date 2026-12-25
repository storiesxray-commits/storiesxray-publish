# CRAFT: el estándar de calidad suprema de Stories X-Ray (dueño, 4/12/2026)

"Que no sea un canal más: calidad suprema en gráficos, viralización, escritura, tipografía y personaje, que alguien quiera suscribirse rapidísimo." Público: EE. UU. y países de habla inglesa.
Este archivo es obligatorio para cada video, junto con `topics/BRAND_BIBLE.md`. HUMAN.md y las reglas de honestidad siguen ganando sobre todo.

La pregunta de control en cada decisión: **¿lo publicaría así uno de los 10 mejores canales de Shorts de explicación de EE. UU.?** Si la respuesta es "casi", no está listo.

## 1. Gancho (0–1,5 s): el video se gana o se pierde acá
- El cuadro 0 ya se mueve y ya plantea la situación: nada de logo, intro, fundido desde negro ni Exi presentándose.
- Frase hablada de 4 a 9 palabras, en segunda persona, concreta y reconocible ("You walked in here for something. What was it?").
- Texto en pantalla de 2 a 5 palabras que **suma** a la voz, no la repite palabra por palabra.
- Tensión real: una contradicción, una pregunta que el espectador ya se hizo o un número que no cierra.
- Arquetipos para rotar (nunca 2 seguidos iguales, nunca la misma frase): "esto te pasó" · "el número que no cierra" · "lo que creés vs. lo que pasa" · "frenar el tiempo en el momento exacto" · "la pregunta que nadie hace" · "el objeto cotidiano bajo rayos X".
- Prohibido: "Did you know…", "In this video…", "Wait for it", "You won't believe…", "Here's why" como primera frase, y cualquier gancho que prometa algo que el video no entrega.

## 2. Arquitectura de retención (20–50 s)
- **Cambio visual cada 1,5–2,5 s:** corte, cambio de plano, capa X-Ray nueva o un gesto de Exi. Nunca más de 0,6 s de imagen quieta.
- **Cada 4–6 s pasa algo con significado** (no solo movimiento): un dato, un giro o una pregunta nueva.
- **Re-gancho al 35–45 %:** "But that's not the weird part." dicho cada vez con otras palabras, o un giro visual.
- **La revelación entre el 60 y el 75 %**, con un silencio de 0,3 s antes y la firma sonora.
- **Final:** una frase que se pueda citar y repetir (≤ 12 palabras), y un último plano que empalme con el primero para que el loop se sienta natural. Nunca terminar con "so yeah" ni con un fundido.

## 3. Escritura: inglés estadounidense real, voz humana
- Conversacional y con contracciones (you're, it's, doesn't), como un amigo curioso y muy inteligente. Nivel de lectura de 6.º a 8.º grado.
- Oraciones de 12 palabras en promedio; mezclar cortas (3–5) con alguna más larga. Sustantivos concretos y verbos fuertes. Cero relleno ("basically", "actually" como muletilla, "it's important to note").
- Ejemplos y unidades de EE. UU. (Target, Walmart, freeway, Fahrenheit, dólares), sin depender de marcas en pantalla.
- Ciencia con honestidad: "researchers at… found", "one study suggests", "your brain is likely…". Nunca "science says" ni certezas que el estudio no da. Fuentes reales en `meta.json`.
- Un momento de humor liviano por video, idealmente la reacción de Exi y no un chiste dicho.
- Prueba en voz alta: cada línea se tiene que poder decir de un tirón. Si suena a artículo de Wikipedia, se reescribe.
- El ángulo humano (`human_angle`) es lo que el video aporta y no está en el primer resultado de Google: la consecuencia práctica, la comparación o la frase que lo cambia todo.

## 4. Viralización: por qué se comparte, se comenta y se guarda
- **Compartir:** el tema tiene que hacer pensar "this is literally you" o "I need to show this to someone". Se logra eligiendo bien el tema, no pidiéndolo.
- **Comentar:** cerrar a veces con una pregunta de dos bandos de verdad ("Do you open the fridge twice too, or is it just me?"). Variar la forma; nunca la misma pregunta molde.
- **Guardar:** cuando el tema lo permite, un consejo práctico de 1 línea al final ("Next time, walk back through the door. It works.").
- **Ver de nuevo:** loop de imagen y de frase (la última línea lleva a la primera).
- **Series:** el cierre abre la próxima pregunta del mismo universo ("…and that's also why you forget names"). El próximo video tiene que existir o estar en la cola.

## 5. Suscripción ("cada tanto")
- **1 de cada 3 videos**, nunca 2 seguidos, y **solo después de entregar la revelación** (último 15 % del video). Máx. 2 s.
- Siempre con un motivo concreto, nunca "like and subscribe": "Follow for the next X-ray: why you can't tickle yourself." (el tema siguiente real de la cola).
- Rotando formas: (a) botón pill blanco que dice "Subscribe" con una campanita ámbar (genérico, nunca el logo de YouTube) que aparece con un pop; (b) cartel "+1 X-ray" en Space Grotesk; (c) una flecha menta fina que señala hacia abajo, al botón real; (d) solo la frase de la voz. Exi participa solo si ya estaba en ese video; no se lo trae solo para pedir la suscripción.
- `meta.json` → `experiment.cta` = "a" / "b" / "c" / "d" / false, para medir cuál suma más suscriptores por 1.000 vistas.

> **4/12/2026, dueño: sin Exi en ningún video; en la rúbrica, el punto 7 se califica 10 si no aparece. Voces: actuadas; una o dos según lo que sume (dueño, 25/12/2026, CLAUDE.md).**

## 6. Exi: actuación de nivel estudio (`engine/x01/README.md`)
- Los 12 principios de la animación, aplicados: **anticipación** (0,1–0,15 s en sentido contrario antes de cada movimiento grande, `backIn`), **rebote** al llegar (`backOut`), **estirar y aplastar** en saltos y aterrizajes (máx. ±0,25), **inercia** (la antena es automática), **arcos** en los gestos y **timing** variado: nunca todos los movimientos de igual duración.
- **Mirada:** Exi siempre mira lo que importa (a la persona, al dato, a cámara en la revelación). El espectador mira hacia donde mira Exi.
- **Reaccionar, no explicar:** Exi no habla. Reacciona 0,2 s después del dato con la expresión justa (surprised → amazed en la revelación; empathetic en momentos tristes; embarrassed cuando se reconoce en el error humano). Una reacción por beat, no cambios cada medio segundo.
- **Presencia: por defecto, NO aparece (dueño, 4/12/2026: "no tiene que estar siempre, la gente lo saca; que no moleste").** La historia es la protagonista, no Exi. Entra solo si pasa este test, y hay que poder decir en una frase para qué está (`meta.json` → `brand.x01_why`):
    1. **Hace visible lo invisible:** el escaneo X-Ray muestra el mecanismo mejor que cualquier gráfico.
    2. **Su reacción es el remate:** la cara de Exi hace más gracioso o más emotivo el momento clave.
    3. **Continuidad:** el cierre de una serie, o un video que conecta con otro.
  Si duda, no va. **No va** cuando la escena ya tiene personas cargando la emoción, en temas tristes o serios, en videos cortos (15–22 s), con la pantalla cargada, ni si apareció de forma visible en los 2 videos anteriores.
- **Frecuencia y dosis:** como máximo en 1 de cada 2 videos (a lo sumo 1 de los 2 del día), y en general menos. Cuando aparece: 1 o 2 entradas cortas, en total ≤ 20 % del video (típico: 1,5–4 s). Nunca en los primeros 3 s, nunca encima del dato ni de una cara, nunca mientras se dice la palabra clave (entra después, a reaccionar). En los videos sin Exi, la marca se nota igual por la capa X-Ray menta y la firma sonora.
- **Medir si molesta:** anotar `brand.x01_in` (segundos en que entra). El análisis compara la retención con y sin Exi y si la curva cae cuando entra. Si cae, se usa menos o se cambia cómo entra. Los datos mandan.
- Cada vez que aparece, con al menos 1 gesto propio que no esté en sus 3 apariciones anteriores.
- Encuadre: Exi nunca tapa caras ni el dato; tamaño entre el 20 y el 45 % del alto en primeros planos y del 10 al 20 % cuando acompaña.

## 7. Dirección visual
- **Composición:** regla de tercios, profundidad con 3 planos (adelante, medio, fondo) y un solo punto de atención por plano.
- **Luz y color:** cada video tiene su propia paleta de escena (1 color dominante + 1 de acento) y la capa X-Ray siempre en Mint #86E8DB sobre Graphite. El ámbar solo para el dato clave o la revelación.
- **Cámara siempre viva:** push-in o drift lento en cada plano. Cortes en acción, match cuts y algún whip pan. Una sacudida solo en el impacto real.
- **Capa X-Ray:** líneas finas (2–4 px), etiquetas cortas con línea guía, barrido de escaneo, números que se cuentan solos. Diagramas de pocas variables. Nada de íconos genéricos ni clip-art.
- **Zona segura de Shorts:** todo texto importante entre x 90–930 y y 288–1500 (abajo están el título, el canal y los botones de YouTube).

## 8. Tipografía
- **Titulares y palabras clave:** Space Grotesk 700 en mayúsculas, 120–170 px, tracking 0 a +2, máx. 3 palabras por golpe, 1 palabra resaltada en Mint (o Ámbar si es un número). Entrada con escala 0,85→1 en `backOut` y 0,25 s.
- **Subtítulos:** siempre. Estilo tranquilo del motor (frase corta, blanca con borde oscuro y sombra suave), máx. 3 palabras o 12 letras, nunca sobre una cara ni sobre Exi. Palabra clave en Mint.
- Máx. 2 familias por video, sin sombras de colores ni degradados en el texto, y nunca más de 2 colores de texto en el mismo cuadro.

## 9. Sonido
- Voz al frente (−14 LUFS de mezcla final, margen de voz ≥ 6 dB). Música de fondo según la emoción, unos 18–22 dB por debajo de la voz.
- **Firma de la marca:** el sonido óptico corto en el modo X-Ray y en la revelación. Silencio de 0,3 s justo antes.
- Bips de Exi suaves y musicales en sus reacciones; nunca encima de una palabra importante de la voz.
- Whooshes solo en cortes con movimiento; risers cortos hacia la revelación. Nada de efectos de meme ni risas grabadas.

## 10. Rúbrica de calidad suprema (la usa el revisor visual independiente)
Puntaje de 1 a 10 en cada punto, mirando cuadros a tamaño real y la hoja de contacto completa:
| # | Punto | 10 = |
| --- | --- | --- |
| 1 | Gancho | El cuadro 0 y la primera frase frenan el scroll de cualquiera en EE. UU. |
| 2 | Claridad | Se entiende sin sonido y sin conocimientos previos |
| 3 | Revelación | Sorprende de verdad y es verificable |
| 4 | Escritura | Suena a una persona brillante hablando, no a un texto leído |
| 5 | Dirección visual | Cada plano tiene composición, profundidad y movimiento con sentido |
| 6 | Tipografía | Space Grotesk/subtítulos impecables, en zona segura, sin tapar nada |
| 7 | Exi | Si aparece: estaba justificado (test §6), es breve y su actuación suma. Si no aparece: 10 si el video no lo necesitaba. Aparecer sin motivo = máximo 5 |
| 8 | Sonido | Voz clara, firma en la revelación, música que acompaña |
| 9 | Final y loop | Frase citable y empalme con el inicio |
| 10 | Compartible | Da ganas de mandarlo o comentarlo |
**Vara de revisión ajustada (dueño, 5/12/2026: "bajá la exigencia si ves algo demasiado imposible; la idea es que salga en muy buena calidad en todo sentido"):** aprueba con promedio ≥ 8,0 y ningún punto < 7. El revisor solo marca FAIL por defectos que un espectador nota de verdad en el celular (texto tapado o ilegible, cara tapada o cortada, personaje flotando o hundido, cámara dentro de una pared, cuadro congelado, algo que no ilustra la frase, Exi). No cuentan como FAIL los límites del motor (contacto físico exacto entre tarjetas 2D y objetos 3D, manos que no agarran perfecto), los gustos de dirección ni los detalles nuevos que no marcó la ronda anterior si lo que sí marcó quedó corregido: esos van como nits. Hasta 5 rondas; después, `hold`. (Antes: promedio ≥ 8,5.) Si no, se corrige lo marcado y revisa un revisor nuevo (hasta 5 rondas, después `hold`). El puntaje va en `meta.json` → `brand.craft_score`.
