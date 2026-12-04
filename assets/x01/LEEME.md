# Kit X-01 para HyperFrames

Personaje oficial de Stories X-Ray. Todo es vectorial, editable y de costo cero para animar.

## Carpetas
- `completo/`: X-01 de cuerpo entero con cada una de las 8 expresiones (400x420).
- `visor/`: solo el visor con la cara (152x100), para cambiar de emoción durante la animación.
- `poses/`: inclinado curioso, festejo con brazos arriba, descubrimiento con antena encendida y risa inclinado.
- `x01-hoja-de-personaje.png/svg`: vista general.

## Capas (ids dentro de cada SVG)
`x01` > `sombra`, `brazos`, `cuerpo` (`luz-pecho`), `cabeza` (`antena` > `luz-antena`, `visor`, `cara`).
Para cambiar de emoción, reemplazá el contenido de `#cara` por el de otro archivo de `visor/` (mismas coordenadas).

## Animaciones base sugeridas
- Flotar: `#x01` sube y baja 6 px en 2 s, ease-in-out, en loop; la `#sombra` se achica al subir.
- Parpadeo: `#cara` scaleY 1 → 0.1 → 1 en 120 ms, cada 3 a 5 s (doble parpadeo como gag firma).
- Curiosidad: `#cabeza` rota -10° con pivote en (200, 240).
- Descubrimiento: `#luz-antena` escala 1 → 1.4 → 1 y la firma sonora suena a la vez.
- Entrada: aparece con scale 0.6 → 1.05 → 1 en 300 ms; variar la dirección de entrada en cada video.

## Paleta
Graphite #101820 · Soft White #F3F5F2 · X-Ray Mint #86E8DB · Warm Signal #D7A968
