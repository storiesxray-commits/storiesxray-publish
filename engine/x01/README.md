# X-01 en 3D (dueño, 4/12/2026)

X-01 es un personaje 3D real hecho por código con three.js: gratis, sin IA generativa y idéntico en cada video. Se renderiza en los dos motores. Fuente: `src/x01.js`. Bundle para usar: `x01.bundle.js`; lo regenera `node_modules/.bin/esbuild engine/x01/src/x01.js --bundle --format=iife --global-name=X01 --minify --outfile=engine/x01/x01.bundle.js`.

- **Estilo "studio"** (por defecto, HyperFrames): plástico blanco satinado, visor de vidrio oscuro con brillo, luces menta y ámbar reales, sombra de contacto suave.
- **Estilo "toon"** (motor cartoon): `{ style: "toon" }`, con sombreado plano de 3 pasos y contorno de tinta del mismo grosor que el resto del dibujo.
- El kit SVG de `assets/x01/` queda para miniaturas, avatar y gráficos chicos.

## API
```js
const rig = X01.create(canvas, { dist: 16, seed: 7, style: "studio" });  // canvas 1080x1920 transparente
const tr = X01.track([                                                  // filas = poses en el tiempo t (s)
  { t: 0,   x: 1.1, y: 1.4, scale: 0.55, expr: "curious", yaw: -0.4, roll: 0.15 },
  { t: 1.0, expr: "surprised", antenna: 1, y: 1.8, ease: "out" },      // salto de sorpresa con la antena encendida
  { t: 1.4, y: 1.4, ease: "in" },
  { t: 2.2, expr: "happy", armR: 1, waveR: 1, ease: "backOut" },
]);
rig.render(t, tr);   // función pura del tiempo
```
Propiedades: `x y z scale` (lugar; con `dist` 16 el cuadro visible es de unas ±2,1 × ±3,7 unidades), `yaw pitch roll` (cabeza), `bodyYaw lean`, `squash` (+ estira, − aplasta; máximo ±0,3), `armL armR` (0 abajo, 1 arriba), `waveL waveR` (saludo), `lookX lookY` (mirada, −1…1), `antenna` (0…1, luz de descubrimiento), `scan` (0…1, barrido del modo xray), `camX camY camZoom`, `float` (flotación), `visible`.
Una propiedad que no aparece en una fila mantiene su valor. Antes de su primera fila vale lo de fábrica y empieza a moverse desde la fila anterior.
Easing: `inOut` (por defecto), `out`, `in`, `backOut` (rebote final), `backIn` (anticipación), `elastic`, `linear`.
Expresiones: `neutral curious thinking surprised happy laughing empathetic embarrassed amazed xray`.
Automático: parpadeo con doble parpadeo a veces, microdesvíos de la mirada, respiración, flotación y antena con inercia (rebota sola cuando X-01 se mueve).

## En HyperFrames
`hf_build.py` copia `x01.bundle.js` a `assets/`. En el `index.html`: `<script src="assets/x01.bundle.js"></script>`, un `<canvas id="x01c" width="1080" height="1920">` dentro de la escena (arriba del SVG, abajo de los subtítulos) y `XR.life((t) => rig.render(t, tr))`. Render: unos 14 s por cada segundo de video. Crear un solo rig por video y moverlo entre escenas con `visible`.

## En el motor cartoon
En `videos/<id>/cartoon.js`, devolver `S.x01 = [ ...filas de track... ]` y `S.x01Opts = { style: "toon" }`. El motor lo dibuja en su propia capa, arriba de la escena y abajo de títulos y subtítulos.

## Dirección de actuación
Está en `topics/CRAFT.md` §6. Lo mínimo: anticipación antes de cada movimiento grande, rebote al final, reaccionar 0,2 s después de la revelación, mirar siempre lo que importa y nunca quedarse quieto más de 0,6 s.
