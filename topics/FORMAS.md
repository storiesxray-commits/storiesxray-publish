# Formas de contar (dueño, 2/1/2027)

> "Que mantenga identidad pero mueva muchísimo el sistema en masa que tenemos."

**Qué dice YouTube** (support.google.com/youtube/answer/1311392, leído el 2/1/2027): no monetiza lo que parece hecho con plantilla o se siente repetido al ver varios videos seguidos del canal. Sí acepta la misma intro o cierre si el grueso de cada video es distinto, y las series donde cada video tiene historia, foco o concepto propio. Lo que sigue (formas, franjas, topes) son reglas nuestras, no cifras de YouTube.

**El problema medido (xr063 a xr082):** cambiaban el mundo, la voz y el final, pero no el esqueleto: "a vos te pasa esto" → "¿entonces por qué?" → "unos científicos…" → porcentaje → frase suave.

## Las formas
| `form` | Cómo arranca | Qué lo sostiene | Dónde entra la ciencia | Largo |
|---|---|---|---|---|
| `pregunta_para_pensar` | una pregunta sin respuesta obvia, que obliga a elegir | el que mira ya eligió y quiere saber si eligió bien | después de dejarlo elegir | corto o medio |
| `historia_real` | una escena de una persona real, ya empezada | qué pasó después | tarde, en una o dos frases, o nunca | medio o largo |
| `probalo_vos` | una orden: hacelo ahora | le está pasando a él | explica lo que acaba de sentir | corto o medio |
| `sospechosos` | algo raro pasó; hay varios culpables | se descartan de a uno, con prueba | cada prueba es una pista | medio o largo |
| `viaje_en_el_tiempo` | un momento preciso con fecha o edad | el reloj avanza o retrocede | dentro del recorrido | medio o largo |
| `discusion` | alguien afirma algo; otro lo contradice | los dos tienen algo de razón | la usa uno contra el otro | corto o medio |
| `demostracion` | algo que pasa delante de la cámara | el resultado no es el que uno espera | después del resultado | corto o medio |
| `carta` | una frase íntima, como escrita para alguien | la emoción; sin cifras | casi al final o nunca | corto o medio |
| `pregunta_y_estudio` | la de siempre | la respuesta al final | temprano | cualquiera; 1 de cada 4 como máximo |

Corto: menos de 45 s. Medio: 45 a 75 s. Largo: 75 a 120 s (el archivo no puede pasar de 94 MB ni de 125 s).

## El inicio, siempre simple (dueño, 2/1/2027)
Primera frase de 10 palabras o menos, las dos primeras 18 o menos, una sola idea y palabras de todos los días. Se entiende de una lectura; lo difícil viene después. Mal: "Would you rather hurt for sixty seconds, or for ninety?" (hay que descifrar de qué habla). Bien: "Can one bad day ruin a whole trip?".

## Por video
`videos/<id>/form.json`: `{"form", "why_this_topic", "what_keeps_them", "ending", "cold_read": {"understood", "had_to_think_twice": false, "by"}}`. Después `python3 tools/variety.py check <id>`, antes de gastar voces.
No escribir el guion de siempre y cambiarle la primera frase: el control mide también dónde cae la pregunta, dónde entra el estudio, el largo, el final y las voces.

## Próximos (temas ya aprobados, en este orden; gana sobre el orden de LAB_QUEUE)
Los arranques son propuestas: los mejora el laboratorio de ganchos. Todo dato se verifica en la fuente antes del guion.
| Video | Tema | Forma | Arranque propuesto | Largo | Cuidado |
|---|---|---|---|---|---|
| xr083 | H39, el último día te arruinó el viaje | `pregunta_para_pensar` | "Can one bad day ruin a whole trip?" | medio | Kahneman 1993: mano en agua a 14 °C 60 s, contra 60 s más 30 s que suben a 15 °C; la mayoría repitió la larga. Cifra exacta: leer el paper |
| xr084 | H21, te estás olvidando de su voz | `historia_real` | "Her husband died. But his voice still played at the train station." | largo | Margaret McCollum y Oswald Laurence, "Mind the gap", estación Embankment, 2012 y 2013. Fuente principal: London Transport Museum. No mostrarla ni imitarla, no usar la grabación ni clonar la voz; no decir "todos los días" (las fuentes dicen "a menudo"). Fuentes distintas dan otro año de muerte: usar 2007 (museo) |
| xr085 | H23, sentiste vibrar el celular | `probalo_vos` | "Check your phone. Did it really buzz?" | corto | verificar el estudio |
| xr086 | H17, alguien se rió cuando pasaste | `sospechosos` | "You walk by. They laugh. Was it about you?" | medio | efecto foco: verificar en Gilovich 2000 |
| xr087 | H20, un día lo alzaste por última vez | `carta` | "One day, you carried your kid for the last time." | corto | sin cifras ni golpe bajo |
| xr088 | H38, tus mejores recuerdos, entre los 15 y los 25 | `viaje_en_el_tiempo` | "He's eighty. He still knows every song from high school." | largo | presentarlo como personaje, no como caso real |
| xr089 | H40, no te contesta | `discusion` | "He didn't text back. That's a GOOD sign." | medio | dos voces porque discuten |
| xr090 | P04, 23 personas | `demostracion` | "Twenty-three strangers walk in. Do two share a birthday?" | corto | matemática: 50,7 % |
H37 (corazón roto y un analgésico) queda al final: salud más voz sintética es la tercera categoría que YouTube no monetiza, y puede leerse como consejo médico.
