# Blindaje YPP (regla de la dueña, 23/11/2026)

Pedido: que al canal nunca le llegue el mail "General or repetitive content… lacks sufficient creative, educational, or other value" (le llegó a otro canal). Gana sobre PLAYBOOK, AUTOPILOT y el optimizador; junto con HUMAN.md.

YouTube desmonetiza 3 cosas: (1) genérico/repetitivo/plantilla, (2) insatisfactorio u off-putting (clickbait que no cumple, shock), (3) personas de IA en temas sensibles. La revisión es humana y mira el canal entero.

## Automático (handoff.py → audit_human.py --id; ROJO = hold)
- `human_angle` ≥ 40 letras: el aporte propio del video.
- ≥ 2 fuentes https en `sources` y en la descripción.
- `promise_check`: dónde el video cumple lo que prometen título y miniatura.
- Consejos de salud/dinero/inversión en guion, título o descripción → ROJO salvo `sensitive_review`.
- Forma del guion distinta (2/1/2027): `tools/variety.py` compara el esqueleto con los videos anteriores (`topics/FORMAS.md`).
- Metadatos únicos (14/12/2026, `topics/IDENTIDAD.md`): parecido de texto de descripciones y fijados contra los últimos 30, primera palabra de la descripción, tipo de fijado rotando, nada de "tomorrow/part 2".
- Miniaturas casi iguales, fórmulas repetidas, misma combinación motor/voz/gancho que el anterior (AMARILLO/ROJO según HUMAN.md).

## Criterio (lo decide quien escribe el guion)
- Si el dato está igual en el primer resultado de Google, no alcanza: sumar comparación, consecuencia, conexión o giro.
- Exagerar no es viral: un "secreto" falso es contenido insatisfactorio. Clickbait sí, mentira no.
- Nada de angustia/sangre/animales o personas en peligro como gancho.
- Ritmo máximo (dueño, 4/12/2026): 2 Shorts/día + serie + 1 largo/semana, solo si cada uno pasa todos los controles por sí mismo. Nunca 3 por día y nunca bajar la vara para llenar el cupo.

## Antes de pedir el YPP (no automatizable)
- Primera postulación = la que importa (rechazo 1 → 30 días; rechazo 2 o suspensión → 90 días).
- Lista oficial de lo que mira el revisor (support.google.com/youtube/answer/1311392): tema principal, más vistos, más recientes, **mayor tiempo de visualización**, metadatos (títulos, miniaturas, descripciones) y **sección "Información"**. Revisar todo eso con este archivo; ocultar los videos que no pasen.
- Frase clave de la política: el contenido debe "entretener o informar", no existir "con el único propósito de conseguir visualizaciones". Viral sí, pero cada video tiene que enseñar o entretener de verdad.
- Sección "Información" (4/12/2026, Brand Bible): texto en `assets/channel/CANAL.md` ("There's more to the story."); sin afirmar nada falso sobre cómo se hacen los videos.
- La dueña: responder comentarios a mano, posts de Comunidad propios, "Acerca de" honesto.
- Nunca usar otro canal para esquivar una desmonetización.
