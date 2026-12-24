# Identidad para videos con IA generativa — PILOTO (dueño, 24/12/2026)

**Estado: DESCARTADO por ahora (24/12/2026): el dueño eligió seguir en HyperFrames. Se guarda como referencia.** Antes: El dueño pidió un short de ejemplo; hasta que lo apruebe, la producción sigue con las reglas de CLAUDE.md.
**Costo: $0, sin excepción** ("no puedo pagar por ningún modelo"). Higgsfield queda descartado: `open-higgsfield` es solo la pantalla (sin licencia
declarada) y genera con saldo pago; el plan gratis no trae créditos. Motor del piloto: Wan 2.2 TI2V-5B (Apache 2.0, uso comercial) en la GPU gratis de Kaggle.

## Lo que hace que un video sea nuestro (fijo)
1. **Dos mundos.** El *mundo real*: noche grafito y azul frío, una sola luz cálida, lente de 35 mm, gente común haciendo algo que hacemos todos.
   Y *lo de adentro*: en la revelación, la línea menta (#86E8DB) cruza el cuadro y se ve la radiografía.
2. **La línea menta la dibujamos nosotros** (HyperFrames), nunca el modelo: es exacta y se ve igual siempre. Lo mismo con textos, números y placa.
3. **El cuerpo cuenta la emoción antes que la voz:** cada plano empieza con un gesto (tragar, soltar el teléfono, morderse la uña).
4. **Cámara:** un solo movimiento lento y con motivo por plano. Nunca quieta, nunca sacudida.
5. **Voces, subtítulos blanco + celeste y placa X-RAY:** como hoy.

## Lo que cambia siempre (para no parecer de molde)
Personas, lugar, hora, estación, luz cálida (lámpara, heladera, auto, vela), tipo de gesto, forma en que la línea menta revela y cierre.

## Reglas de seguridad
- Escenas realistas generadas: declarar contenido sintético en YouTube. Nadie real ni famoso, ninguna marca.
- Se revisa cuadro por cuadro: manos, caras, objetos que cambian, física. El clip con error se rehace con otra semilla.
- Ningún texto dentro de la imagen generada.

## Cómo se arma
`python3 engine/wan/make_notebook.py` → `engine/wan/xr063_pilot.ipynb` → Kaggle → zip de clips → montaje con voz, música, subtítulos y placa.
El cuaderno todavía no se probó en una GPU real.
