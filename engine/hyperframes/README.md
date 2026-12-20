# Motor "hyperframes" de Stories X-Ray (desde 22/11/2026)

Pedido de la dueña (22/11/2026): **mitad de los videos en este motor y mitad en el motor cartoon** (reglas en `topics/AUTOPILOT.md` §1d). Este motor dibuja caricaturas 2D planas en SVG, animadas con GSAP, y [HyperFrames](https://github.com/heygen-com/hyperframes) (gratis, open source, versión fijada en `package.json`) las renderiza a MP4 en Chrome sin GPU. **Nunca** usar el render en la nube de HeyGen ni Lambda: todo se renderiza acá, costo 0.

Rinde mejor en temas que se **explican por dentro o con gráficos** (cuerpo, cerebro, parásitos, ilusiones, líneas de tiempo, día por día, números). Para personas en lugares (marcas, negocios, historia con escenarios) conviene el motor cartoon.

Videos de referencia (aprobados por la dueña): `videos/xr017-face-mites/` (primer video), `videos/xr018-false-memories/`, `videos/xr019-no-sleep/`. **No copiar escenas entre videos** (HUMAN.md §2): cada video con paleta, personajes, fondos y planos propios.

## Exi en 3D (4/12/2026)
El personaje de la marca va en 3D real con `assets/x01.bundle.js` (lo copia `hf_build.py`): canvas transparente dentro de la escena + `XR.life((t) => rig.render(t, tr))`. Guía completa: `engine/x01/README.md`. Tipografía de marca: `assets/fonts/SpaceGrotesk-700.ttf` (también la copia `hf_build.py`).

## Archivos
| Archivo | Qué hace |
|---|---|
| `lib.js` | `window.XR`: rigs de personajes y el motor de "vida" por cuadro. `XR.person(id, escala, look)` (cara de frente con ojos, párpados, pupilas, cejas, boca, pelo `short/curly/long/bald/bun`, `glasses`, `beard`, `bags`, `veins`), `XR.personLife(id, t, {lid, gaze, pupil, open, smile, brow, tilt})`; `XR.mite(id, escala, {glasses})` + `XR.miteLife(...)` (bicho con 8 patas); `XR.defs()` (degradados y filtros compartidos); `XR.captions({capY})` (subtítulos); `XR.life(fn)` registra una función del tiempo; `XR.sm(a,b,t)` suavizado; `XR.rand(seed)` aleatorio con semilla. |
| `grain.png`, `hyperframes.json` | Grano de película y config del proyecto que arma `tools/hf_build.py`. |

## Cómo se hace un video
1. Guion, voz, `meta.json` y `sound.py` igual que siempre (NEW_VIDEO.md pasos 1–4, 9–10). `meta.json`: `"render_style": "hyperframes"` y `experiment.engine: "hyperframes"`.
2. `videos/<id>/hyperframes/shots.json`: los cortes de escena en segundos, `[{"id": "s1", "start": 0}, ...]` (los usan `mix.py`, los subtítulos y `qa.py`).
3. `videos/<id>/hyperframes/index.html`: la composición. Copiar la estructura de un video de referencia:
   - `<head>` carga `assets/gsap.min.js`, `assets/timing.js` (tiempos reales de cada palabra: `TIMING[frase][palabra]`, lo escribe `hf_build.py`) y `assets/lib.js`.
   - Cada escena es un `<div class="clip scene" data-start data-duration>` con un `<svg viewBox="0 0 1080 1920">` y adentro un `<g id="sNcam">` para mover la cámara (`tl.fromTo("#s2cam", {scale, svgOrigin}, ...)`).
   - Los personajes y la utilería se generan por script al inicio (`XR.put("id", XR.person(...))`), y la animación de vida (parpadeo, mirada, boca, patas, olas) va en `XR.life((t) => {...})`: **todo tiene que ser función del tiempo `t`**, sin `Date`, sin `Math.random` sin semilla, sin timers.
   - Un solo `gsap.timeline({paused: true})` registrado en `window.__timelines["main"]`, con un tween reloj que llama `XR.tick(t)` en cada cuadro.
   - Títulos grandes y animados (palabras o frases clave) en Anton: `<div class="clip cap"><span class="ln">...`. **Subtítulos SIEMPRE** (dueña, 22/11/2026): `<div id="subs">` + `XR.captions({capY: (t) => ...})`, estilo tranquilo (frase corta en minúscula, Archivo Black blanca con borde y sombra, misma división en grupos de 3 palabras / 12 letras que el motor cartoon y `qa.py`).
   - `<audio id="mix" src="assets/mix.wav">` y, en el CSS, `html.clean .cap, html.clean #subs { opacity: 0 !important; }` (para la miniatura sin textos).
4. Cuadros sueltos mientras se arma: `python tools/hf_build.py <id> --stills 0.0,1.5,4.2,...` → `out/<id>/stills/contact-sheet*.jpg`. **Mirarlos** antes del render completo.
5. Render completo + miniatura + paquete: `python tools/hf_build.py <id>` (~3,5–5 min para 30 s). `--skip-voice` si `voice.py` ya corrió; `--reuse-render` rehace solo miniatura y paquete.
6. `python tools/qa.py <id>`, revisor visual nuevo (subagente) y `--visual-ok`, `audit_human.py`, `handoff.py`, commit y push (NEW_VIDEO.md 11b–13).

## Trampas que ya pasaron (revisión del 22/11/2026)
- **Subtítulos sobre una cara**: mover `capY` por escena (abajo del mentón, en el pecho o entre la burbuja y la cabeza). Un revisor lo rechaza.
- **Textos fuera de la zona segura**: todo texto importante entre x 90–930 (a la derecha están los botones de YouTube) y debajo de y 288. Ojo con el zoom de cámara: un rótulo que entra en x=262 sale del cuadro con `scale: 2.3`.
- **Título del gancho**: visible desde el cuadro 0 (no esperar a la palabra).
- **Cuadros quietos ≥ 0,6 s** (`qa.py` frozen_picture): siempre algo en movimiento (zoom lento, parpadeo, respiración).
- **Grupos SVG con `transform` en el atributo + tween GSAP**: GSAP pisa el `translate`. Envolver: `<g transform="translate(x y)"><g id="anim">…</g></g>` y animar el de adentro con `svgOrigin: "0 0"`. Nunca arrancar un grupo con `scale(0)` en el atributo.
- **`fromTo` repetidos sobre el mismo elemento**: `immediateRender: false` en todos menos el primero.
- **Degradados (`url(#id)`) dentro de una escena oculta** no se pintan en las otras: los `defs` compartidos van en el `<svg id="gdefs">` fuera de las escenas.
- **El margen de la voz** (`qa.py` voice_margin ≥ 6 dB) falla en escenas con susurro: bajar efectos y "whoosh" de corte ahí.
- Pelo largo: el rig dibuja el flequillo encima de la cabeza; si una cara "parece pelada", revisar el `hairStyle`.

## Dinamismo 2.0 (14/12/2026) — ver topics/SYSTEM_3.md §12
- `XR.personLife(id, t, { speak: 3, stress: [w(3, 2)], act: 1.2, ... })`: actuación en cada palabra de la frase 3, golpe más grande en las palabras clave.
- `XR.travel("sNlive", t, [[t0, 1, 540, 960], [t1, 1.06, 560, 930]], 6)`: cámara que viaja entre encuadres con deriva de mano. Va en un envoltorio exterior: `<g id="sNlive"><g id="sNcam">…</g></g>` (el `sNcam` sigue con su GSAP/cam()).
- `XR.punch("sNlive", t, [[t, 1.25, cx, cy], ...], { shake: 10 })`: reencuadres duros dentro de la escena que caen 4 % grandes y se asientan en 0,18 s.
- `XR.shake(t, t0, dur, amp)` → `[dx, dy, rot]` para impactos. `XR.pulse(t, tiempos)` para golpear cosas al ritmo de la voz (`XR.words(i)` = inicios de palabra de la frase i).
- `hf_build.py` pone `data-motion-blur="on"` (180°) en `#root` y renderiza a 60 fps: no escribir animaciones atadas a "cuadros", solo a segundos.

## Nivel cine 3.0 (15/12/2026) — ver topics/SYSTEM_3.md §13
- `XR.hand(id, {pose, skin, skinD, s, left})`: mano con palma sombreada, dedos con nudillos y uñas, pulgar; poses `open | relaxed | point | fist | grip`. Origen en la muñeca, dedos hacia +y.
- `XR.arm(id, {sleeve, skin, skinD, up, lo, w, pose, left})` + `XR.armPose(id, hombro°, codo°, muñeca°)` cada cuadro: brazo articulado (manga sombreada con brillo, puño, antebrazo, mano). Hombro en (0,0), cuelga hacia +y.
- `XR.lightRays(x, y, {ang, spread, len, n, color, op})`: haces de luz volumétricos estáticos desde una fuente (ventana, lámpara). Nunca animar su opacidad (CERO DESTELLOS).
- `XR.contact(x, y, ancho)`: sombra de contacto suave bajo lo que apoya en una superficie.
- `XR.pulseS(t, tiempos, decay, attack)`: pulso con subida suave; `personLife` ya lo usa para actuar al hablar.
- Cámara: usar un `glide` como el de `videos/xr053-ice-water-choice/hyperframes/index.html` (cada movimiento parte de la posición real de la cámara); no usar `XR.punch` (salta y rebota).


## Placa del logo antes del payoff (18/12/2026)
- `sting.js` (lo copia e inyecta `hf_build.py`; no hace falta tocar el `index.html`): `XR.sting({at, dur, entry, exit})`. Ritmo: la construcción se estira por `k = dur/1.3` (tope 1,45), la X queda viva mientras se dice la frase de marca y la salida dura `0.3*k`. Logotipo: "STORIES" Space Grotesk 700 con tracking ancho + líneas menta, "X-RAY" Anton 176 menta con borde oscuro. La X del canal entra (0: chocan desde arriba/abajo a la izquierda, 1: cruzadas desde abajo, 2: gira desde el centro), la línea menta radiografía la mitad derecha, late el punto rojo, aparece "STORIES X-RAY" arriba de la X, y sale (0: atraviesa la cámara, 1: gira y se aleja). z-index 31: debajo de `#subs` (32). No aparece en los cuadros limpios de la miniatura.
- Momento: si el guion tiene una frase con "Stories X-Ray", la placa va sobre esa frase (dur = largo de la frase + 0,55 s, mínimo 1,8). Si no, automático desde `xr3.json` (termina cuando arranca la frase donde cierra el macroloop) o `meta.json` `"brand_sting": {"at": 31.2}`; `false` la apaga. Plan escrito en `out/<id>/sting.json`; `mix.py` le suma whoosh, golpe, zap del escaneo y blip del punto rojo.
- Revisar con `--stills` en `at+0.25`, `at+0.7` y `at+1.1`.

## Subtítulos v2 (20/12/2026) — `X.captions2` en `lib.js` (obligatorio en videos nuevos)
Elegido y ajustado por el dueño el 20/12: solo blanco y celeste `#86E8DB`, Space Grotesk 500/700, siempre centrado, arriba o abajo según el plano. Sin halo, sin cajas, sin tarjetas de dato, sin fuentes en pantalla (van en la descripción). Legibilidad: contorno fino + sombra corta en la letra.
```js
X.captions2({
  seed: "xr059-mi-tema",                             // arma la combinación de animaciones de ESTE video (anti-plantilla)
  pos: (t) => (t < 7 ? "top" : "bottom"),            // por plano: arriba (y 300) o abajo (hasta y 1470), según lo que se vea
  show: { thirty: "30%", percent: "", seventeen: "17,000", thousand: "" },   // números en cifras ("" = se une a la palabra anterior)
  keys: ["salt", "weaker"],                          // en celeste (MAYÚSCULAS del guion y cifras ya van solas)
  big: ["WEIRD!", "30%"],                            // 1 a 3 por video: más grandes, con entrada propia
  prev: { line: "scale", key: "pop", big: "grow", num: "count" },        // caption_look del video anterior (para no repetir)
  look: { line: "focus", key: "underline", key2: "pop", big: "stack", num: "tick", exit: "up" },   // opcional: elegir a mano
  fx: { "30%": { num: "drop" } },                    // opcional: una palabra con otro gesto
});
```
- **Repertorio amplio (dueño, 20/12: "me gustó la versión C, pero tener muchísimas alternativas para no cansar"):** la semilla sortea con pesos; los gestos de la versión C (`scale`, `pop`, `grow`, `count`) pesan más, pero cada video sale distinto.
  - entrada de palabras `line`: **scale** · focus (desenfoque a foco) · rise · mask · cascade · slide (lateral, cambia de lado frase a frase) · split (letras que se juntan) · drop (caída suave)
  - palabra clave `key`: **pop** · settle (entra grande y se asienta en celeste) · underline (subrayado celeste que se dibuja) · sweep · ink (el celeste llena de abajo hacia arriba) · tracking · lift · flip (giro 3D corto)
  - segundo gesto `key2`: alterna con `key` palabra clave por palabra clave, o `"none"`
  - palabra grande `big`: **grow** · stack (la frase anterior queda arriba, más chica, y la palabra entra debajo) · slam · letters · wipe (revelado desde abajo) · zoomblur
  - números `num`: **count** · growcount (crece mientras cuenta) · roll (cuentakilómetros) · tick (cartel de aeropuerto) · drop
  - salida `exit`: fade · up · blur · left
  - `prev: <experiment.caption_look del video anterior>` vuelve a sortear hasta que cambien al menos 2 de line/key/big/num. Anotar `XR.CAPLOOK` en `meta.json` → `experiment.caption_look`.
- Las palabras entran al ritmo exacto de la voz; un número se anima solo la primera vez que se dice; mientras una palabra grande entra con "slam", el resto de la línea baja un poco.
- Revisar en cuadros sueltos que cada texto se lea sobre su fondo; si no, cambiar de lado en ese plano.
- Demo: `videos/zz-captions-v2/` (fragmentos de xr055–xr058). Versiones C (favorita), D, E y F aprobadas para mostrar el rango.

## Gráficos de estudio (20/12/2026, DESCARTADO por el dueño el mismo día; no usar) — `XR.gfx` en `lib.js`
Pedido del dueño: "que nada delate plantilla de IA… ultra perfecto… identidad de canal". Lenguaje de noticiero/documental de alta gama. Referencia completa: `videos/zz-gfx-demo/hyperframes/index.html` (bloque "GFX v2").
- **Jerarquía tipográfica:** cifra en Space Grotesk 700 (`GSG`), unidad y etiqueta en Space Grotesk 500 (`GSM`), kicker y fuente en IBM Plex Mono con espaciado (`GPX`). Una sola cifra protagonista por plano.
- **Firma del canal:** cada `stat` y `bars` lleva la regla X-Ray Mint de 72 px que termina en el punto rojo del logo (`#ff3434`); los `callout` marcan el objeto con anillo blanco y punto rojo; los `brackets` llevan el punto rojo en la esquina.
- **Piezas:** `X.gfx.stat(id, {x, y, value, unit, label, source, s, anchor, panel, uc})` · `X.gfx.callout(id, {x, y, tx, ty, kicker, text, s, panel})` · `X.gfx.tag(id, {x, y, text, c, s, anchor})` · `X.gfx.bars(id, {x, y, w, gap, items: [{label, v, text, c}], src, panel})` · `X.gfx.brackets(id, {x, y, w, h})`. Se meten con `X.put(...)` y se animan con `X.gfx.life(id, t, t0, t1?, {stagger})` dentro de `X.life`. Contadores: `setN(id + "-v", n)`.
- **Animación:** barrido con easing de salida y líneas que se dibujan; sin rebote ni escala con sobrepaso. El texto se mide de verdad (con las fuentes cargadas, cada cuadro), así que ni el barrido ni el panel cortan nada.
- **Prohibido:** píldoras con borde neón (`chip()` de videos viejos), recuadros o anillos con `mglow` para resaltar, `popAt` con rebote para textos, todo centrado en mayúsculas espaciadas, cifras sin fuente.
- **Legibilidad:** `panel: true` (panel plano tinta al 90 %) sobre fondos cargados; sobre fondos limpios, texto con la doble sombra del kit. Etiquetas ≥ 38 px, fuente ≥ 27 px. Nunca a la altura de los subtítulos (1440–1560).
