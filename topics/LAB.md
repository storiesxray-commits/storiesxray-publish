# WHAT?! Creative Lab — reglas creativas para la cola LAB (dueño, 11/12/2026)

Fuente: doc "Stories X-Ray — WHAT?! Creative Lab" (11/12/2026). Cola: `topics/LAB_QUEUE.json` (44 temas en orden de producción, con temporada y pares ya ordenados). Ritmo pedido por el dueño: **promedio 1,5 videos por día, muy espectaculares**. Estas reglas se suman a AUTOPILOT §0c (modelo xr040, una o dos voces según lo que sume, motor alternado, sin CTA, sin Exi); no lo reemplazan.

## 1. Los primeros 5 segundos
- **Fotograma 0 = la evidencia, no el escenario.** Lo cotidiano con UN elemento que no cierra (tres colectivos pegados, odómetro en 79,999 junto al precio, reloj 5:58 con ojos abiertos). Usar el `first_frame` del item.
- **Hook = el `hook` del item**, dicho en ≤ 1,5 s. Si se reescribe: contradicción o cifra en la primera frase, < 8 palabras. Prohibido repetir el molde "You did X. Why…?" en dos videos seguidos.
- **Primera recompensa antes del segundo 5**: un dato real que responde la mitad; después una pregunta nueva que nace de esa respuesta.

## 2. La revelación
- Escalera: nombre < mecanismo < **número medido en un estudio** < **probalo ahora**. Cada video llega al menos al número medido (en pantalla, con negrita).
- Un hecho nuevo cada 5–7 s. Si un tramo se puede borrar sin perder información, se borra.
- Precisión: respetar las notas del item (p. ej. T02 "more alert", no "awake"; P03 no hay lado ganador; T01 los 2 minutos son escena ilustrativa). Simulaciones presentadas como simulaciones.

## 3. Recursos visuales (Parte E del doc)
Number Glitch · Half-Light · Bird's-Eye Pull · Ghost Prediction · Network Bloom · Night Clock Ribbon · Price Tag Physics · Two Ledgers · Freeze & Measure · **Echo Frame**. El item sugiere uno (`visual`). La capa X-Ray tiene que dibujar la variable invisible, no decorar. Números y textos siempre como elementos editables.
- **Echo Frame como cierre preferido:** el último cuadro repite el primero con la capa invisible prendida, para que el bucle empalme. No en todos: alternar con otros cierres para no caer en plantilla (HUMAN.md).

## 4. Compartir y volver (sin pedir suscripción)
- Items con nota **"Try it now"**: incluir el momento en que el espectador lo prueba.
- ~~Items con nota "PAR"~~ **Sin efecto (dueño, 11/12/2026): cada video es único y completo**; ninguno termina con una pregunta que responde otro video ni anuncia "tomorrow"/"parte 2". Los items que eran par se hacen como videos independientes.
- Items **"TEMPORADA"**: respetar la ventana; si ya pasó, mover al final de la cola.

## 5. Solo HyperFrames, ultra cinematográfico (dueño, 11/12/2026)
"A nivel ultra cinematográfico, muy espectacular… más HyperFrames… no hagamos más cartoon… identidad espectacular."
- **Motor único: HyperFrames** (`tools/hf_build.py`). Se termina la alternancia con cartoon hasta nuevo aviso.
- **Cine, no diapositiva:** cada plano con movimiento de cámara con intención (push-in lento al detalle clave, dolly lateral, caída vertical al Bird's-Eye, rack focus entre capas), profundidad en 3+ planos (primer plano, sujeto, fondo) con parallax y desenfoque, y luz motivada (contraluz, haces, viñeta suave, grano fino).
- **Transiciones con sentido narrativo:** match cut (la forma de un plano se vuelve la del siguiente), Reality Freeze → capa X-Ray, whip pan solo para cambio de lugar. Nada de fundidos genéricos.
- **Sonido de cine:** golpe en el cuadro 0, ambiente de cada lugar, risers hacia la revelación, un silencio de 0,3–0,6 s antes del número clave.
- **Identidad espectacular y reconocible:** paleta de marca (Graphite, Soft White, X-Ray Mint, Warm Signal) como firma; la capa X-Ray siempre en X-Ray Mint con líneas finas y brillo suave; números del estudio en tipografía gruesa grande. La firma es el lenguaje (Echo Frame, la capa Mint), no repetir la misma animación: cada video con escenas, paleta de apoyo y planos distintos (HUMAN.md).
- Vara: si un plano podría estar en una presentación de PowerPoint, no pasa. Revisión cuadro por cuadro igual que siempre.

## 6. Temas universales y retención total (dueño, 11/12/2026, después de xr048)
"Es algo súper puntual de Estados Unidos… diversos temas ultra comunes de la vida cotidiana… súper creativo… desde el segundo 1 la persona no puede salir del video… atraparlo muy fuerte."
- **Filtro de universalidad antes de reclamar un item:** ¿lo entiende sin explicación alguien de cualquier país? Si depende de una ciudad, un sistema de transporte, una ley, una marca o una costumbre local, se reencuadra a lo universal o se salta (nota en el item). Estudios de EE. UU. sí; escenarios atados a un lugar, no (nada de "Queens", rutas, barrios o cadenas reales como núcleo).
- **Diversidad:** el rubro (tránsito, autos, compras, sueño, cuerpo, comida, casa, relaciones, celular, plata) no se repite en 2 videos seguidos.
- **Retención del segundo 1 al final:** cuadro 0 con la contradicción; un estímulo nuevo cada 2–3 s; ninguna escena "de transición" sin información; una pregunta abierta que se paga al final; cierre que empalma o deja una pregunta fuerte. Educativo y claro siempre, con la identidad del canal.
- **Cada video es único (dueño, 11/12/2026):** toda la información se da en ese video; nada queda para otro.
- **Intriga creciente hasta el final (dueño, 11/12/2026):** desde el primer cuadro frena el scroll; cada ~2 s suma intriga (una pista, un dato que no cierra, una reacción, una pregunta más fuerte) y la explicación completa y clara llega recién al final. Primero se tensa, al último se resuelve.
- **Voces:** una que explica; se suma otra solo si aporta (dueño, 25/12/2026). Las otras viven la situación, preguntan, dudan o reaccionan.

## 7. Filtro NOVEDAD: "esto no lo sabía" (dueño, 12/12/2026, después de xr049)
"El del gimnasio no está malo. El tema es que no tiene que ser algo que la gente ya lo tome como obvio y que ya lo sepa. Tiene que ser algo realmente que no sepa y que le genere mucha intriga… cosas que no sean fáciles de darse cuenta y que realmente aprendas algo totalmente nuevo."
- **Prueba antes de reclamar:** leer el hook y preguntarse "¿una persona común adivinaría la explicación sola, o ya la escuchó?". Si la respuesta es sí o quizás, el tema no va. xr049 (el gimnasio lleno porque todos van a la misma hora) es el ejemplo de lo que ya NO alcanza: se entiende solo.
- **Lo que sí va:** un mecanismo contraintuitivo o un dato medido que casi nadie conoce y que no se deduce (la moneda cae 50,8 % del lado de arriba; el fideo nunca se parte en dos; el cuerpo sube hormonas una hora antes de la alarma). Al terminar, el espectador tiene que haber aprendido algo totalmente nuevo, no confirmado una sospecha.
- **Puntaje `novelty` (1–5) en cada item de `topics/LAB_QUEUE.json` y en `meta.json` → `brand.score_detail.novelty`:** 5 = nadie lo adivina; 4 = la explicación sorprende a casi todos; 3 = el fenómeno es conocido pero el mecanismo no (solo si el guion encuentra el dato que casi nadie sabe); ≤ 2 = obvio → `dropped`. Se producen primero los 5 y 4.
- **La intriga sale de lo que no se sabe:** el gancho plantea algo que parece imposible o equivocado, cada bloque suma una pista que no cierra, y la explicación (nueva de verdad) llega al final. Si a mitad de video el espectador ya adivinó el final, el tema era obvio.
- Lo mismo vale para el banco EVERYDAY si la cola LAB se termina.
