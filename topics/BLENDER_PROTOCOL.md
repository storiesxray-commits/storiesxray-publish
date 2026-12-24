> **En pausa desde el 24/12/2026:** la producción volvió a HyperFrames (CLAUDE.md, primera regla). Esto rige solo para videos con planos de Blender.

# Protocolo maestro Blender — cómo se aplica de verdad (dueño, 22/12/2026)

El dueño pegó un protocolo de 35 puntos ("videos a nivel extremo de perfectos"). Esto es lo que el sistema hace con él: qué ya
está en código, qué queda en manos de revisores independientes y qué todavía no se puede hacer en esta máquina.

## Etapas y barreras (un video no avanza si una barrera falla)
1. **Guion + fuentes** (igual que antes: xr3.json, matriz de afirmaciones, `qa.py`). Voz ≤ 150 ppm, sin acelerar, pausas naturales.
2. **Plan de planos** `videos/<id>/shotplan.json` (`tools/shotplan.py template|check`): ficha técnica de cada plano (§4: duración, narración,
   objetivo, protagonista, fuente `anim:<módulo>:<plano>`, cámara inicio/fin/lente/diafragma/movimiento, luz, materiales, sonido,
   transiciones, riesgos, criterio de aprobación). Sin ficha completa, sin cobertura de toda la narración o con < 60 % de planos
   animados de verdad: falla.
3. **Escena Blender por plano** (`engine/blender/<tema>.py`, funciones `anim_*`), animación real con `engine/blender/anim.py`.
4. **Auditoría de escena** `tools/blend_audit.py` (§5, §6, §27): recorre TODOS los cuadros por el dependency graph: picos de aceleración de
   cámara, cambios bruscos de dirección, giros de vista, cámara dentro de objetos o a < 3 cm de una superficie, protagonista fuera del
   cuadro seguro, keys lineales, plano que no se mueve. Se corre en previa, antes de gastar horas de render.
5. **Render** por cuadros (reanuda solo), primero previa baja, después definitivo.
6. **Auditoría de cuadros** `tools/frame_audit.py` (§26): cuadros faltantes, negros, congelados, parpadeo, saltos de exposición, cuadros
   blandos; respeta los cortes. Corre sobre cada clip y sobre el mp4 final (`qa.py`).
7. **Composición** HyperFrames (capa X-Ray, subtítulos v2, placa 3D) + `qa.py` completo (dinamismo ajustado, audio, xr3).
8. **10 revisores independientes** (§28-§30) `tools/review_gate.py prompt|check`: director, animación, técnico, arte, ciencia, retención,
   móvil, audio, adversario y final, cada uno con evidencia (segundo + qué vio) sobre el archivo exportado. Rúbrica de 1000 puntos,
   aprobación ≥ 980 y cada dimensión ≥ 95 %, errores críticos con veto. Resultado en `videos/<id>/review.json`; `qa.py` lo exige desde xr061.
9. **Bucle de corrección** (§31): cada falla trae segundo + plano; se corrige solo ese plano, se re-renderizan solo sus cuadros, se
   vuelven a correr las barreras. Si no se resuelve en la corrida: hold con `hold_reason` (nunca se aprueba por cansancio).
10. **Mejora continua** (§32-§33): cada defecto encontrado va a `topics/DEFECTS.jsonl` con el test que lo atrapa; si no hay test, se escribe.

## Cuerpo y física (dueño, 24/12/2026; barrera desde xr065)
Se corre ANTES del render: `python3 tools/motion_audit.py <módulo>:<plano> --secs <s> --motion '<json>'` (segundos de cómputo, no horas).
- **Ficha `motion` por plano** (`shotplan.json`): `actors` (objetos que actúan), `bodies` (personas, manos, animales: tienen que deformarse o
  articularse), `action`, `physics`, `unit_m` (metros por unidad de Blender: hay escenas hechas a 0,1), `fall`, `contact`, `feet`. Declarar TODAS
  las caídas, contactos y apoyos que se ven: lo no declarado no se mide y el revisor de animación lo cuenta como falla.
- **Cuerpo:** anticipación → acción → arrastre → asentamiento. El movimiento nace en cadera o torso y llega después a hombro, codo, muñeca y
  dedos (2-4 cuadros de retraso por eslabón). Peso que pasa de un pie al otro, respiración, cabeza y ojos que llegan antes que el cuerpo, ropa y
  pelo que siguen. Arcos, nunca líneas rectas; izquierda y derecha nunca idénticas.
- **Fluido (dueño, 24/12: "hiper animado… se tiene que sentir fluido"):** mucha acción, pero cada movimiento nace del anterior y se funde con el
  siguiente. Acciones superpuestas (una parte arranca antes de que otra termine), aceleración y frenado suaves, nada de pose → pausa → pose,
  cortes en medio del movimiento con la misma dirección y velocidad. Solo un golpe real cambia la velocidad de repente: va en `impacts`.
  La auditoría frena tirones (`not_fluid`) y trabas de un cuadro (`stutter`).
- **Objetos:** caídas, choques, rebotes y pilas con rigid body; telas con cloth; cables y colgantes con péndulo o simulación. Hornear y
  revisar. A mano solo si la curva sale de la fórmula (caída, péndulo, rodadura = distancia / radio). Cada rebote pierde energía; lo pesado tarda en arrancar y en frenar.
- **Simulación:** escala real (o gravedad ajustada a `unit_m`), masa creíble, ≥ 10 subpasos, margen de colisión chico.
- **Elegir la puesta según lo que se puede animar perfecto:** el personaje 3D es prototipo. Si un cuerpo no llega al nivel, se resuelve con manos,
  siluetas o espaldas que igual actúan; nunca con una figura rígida ni bajando la barrera.
- **Lo que el código no mide:** si el gesto tiene peso, intención y emoción. Eso lo juzga el revisor de animación, cuadro por cuadro.

## Honestidad: lo que todavía NO se puede (y qué se hace mientras)
- **Puntajes de calidad subjetivos** (animación "natural", composición): los dan agentes revisores con evidencia; no son mediciones. La
  barra 980/1000 es la del dueño: va a producir más holds, a propósito.
- **Assets profesionales bajados de internet** (§8): la red de esta máquina solo deja paquetes (pip/npm/GitHub); sitios como Poly Haven
  o Sketchfab no responden. Todo se modela por código; si un objeto no llega al nivel, se cambia el plano en vez de mostrarlo mal.
- **Personajes humanos** (§9): el personaje 3D sigue en prototipo; se cuenta con objetos, manos, siluetas o personas de espaldas.
- **Simulación física horneada** (§13): rigid bodies/cloth funcionan en Blender, pero cuestan render; se usan cuando el plano lo pide.
- **Audio**: Claude no puede escuchar. Se mide (ppm, margen voz/música, LUFS, picos) y se avisa.
- **Sin GPU**: ~20–25 s por cuadro a 0,6 de escala → 6–9 h por video. Por eso ~3 videos por semana.

## Preflight antes del render largo (23/12/2026, después de xr061: revisión FAIL 728/1000 con todo ya renderizado)
El dueño pidió "hacer que pase siempre": la vara (980/1000) no se baja; lo que cambia es CUÁNDO se descubren las fallas. Antes de
lanzar las horas de render definitivo, en este orden:
1. **Primer plano de cada objeto protagonista** (`--stills` o un render suelto a 0,5 de escala, 16 spp, encuadre cerrado): si el
   código no llega a un objeto creíble (le pasó a la zapatilla: cordones flotando, forma de zapato de vestir), se cambia el
   objeto por uno que se modele impecable (xr061: el birrete de graduación), nunca se lo deja "para que no se note".
2. **La imagen dice lo que dice el dato** (rol ciencia): un porcentaje de personas se muestra como personas/muestras, no
   sobre un solo objeto (xr061: 63 % de 59 cerebros = estante de 59 frascos, se encienden 37).
3. **Marcas X-Ray atadas a pistas por cuadro** exportadas de Blender (`videos/xr061-piece-of-you/px.py`: posición y radio
   aparente en cada cuadro); una marca termina con su plano.
4. **Subtítulos**: siglas en mayúscula (`captions2` ya las respeta), números en cifras, línea centrada mientras entra.
5. **Revisor independiente de preflight** (un subagente nuevo) sobre 2-3 cuadros por plano de las previas: los mismos 10 roles y
   la misma rúbrica, puntaje proyectado. Recién con ≥ 980 proyectado se lanza el render definitivo; después, la revisión final
   sobre el mp4 exportado sigue siendo obligatoria.
- **Sonido (dueño, 23/12/2026: "no importa lo del sonido, eso seguro sale bien, lo importante es que selecciones y pongas perfectamente voces, sonidos, efectos, música de fondo"):** no hace falta escucha humana. El rol audio puntúa con evidencia: `mix_report.json` (cada efecto con momento, largo y pico), sincronía de cada efecto con su evento visual, margen de voz ≥ 10 dB, LUFS/pico, ppm. El trabajo es de diseño: cada evento visual con su sonido motivado, música que acompaña el arco (tensión → silencio antes del dato → resolución), nada que tape la voz.
