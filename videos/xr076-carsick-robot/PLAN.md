# xr076: el auto se maneja solo y te dan ganas de vomitar (dueño, 26/12/2026)
Estado: ciencia, guion v1 y plan. HOLD. Falta: toma del Tesla, lectura en frío, director.py, voz (no gastar créditos antes), producción.

**Obligatorio (dueño):** una toma real de Tesla. Elegida: https://www.pexels.com/video/tesla-self-driving-car-interior-view-32024439/ (mygiguser, licencia Pexels, 3840x2160, 0:40, 29,97 cps) y, si suma, https://www.pexels.com/video/driving-an-electric-tesla-through-urban-streets-32024438/. Pexels frena robots: la baja él. Todavía no la vimos: revisar logos, caras y patentes.
Coverr, 26/12: sin Tesla; los pasajeros son jeeps viejos, no combinan. Solo sirve `looking-out-a-car-window-hjjkwdxul0` (paisaje corrido) para el final. Mixkit y Commons: 429, reintentar.

**Pregunta:** ¿por qué te mareás si el auto maneja bien? **Respuesta:** porque pasaste de conductor a pasajero: los ojos no ven el giro y nadie te avisa que viene.

## Idea visual: dos horizontes
Línea blanca = lo que dicen los ojos. Línea menta = lo que dice el oído. Dentro del auto, la blanca queda clavada al celular y la menta se inclina en cada curva. Cuanto más se abre el ángulo, peor el estómago. Al final él mira afuera y las dos se vuelven una: el horizonte real.

## Historieta
1. Tesla real por dentro, el volante gira solo; las dos líneas ya se están separando.
2. Celular en manos de un PASAJERO; el líquido del vaso se inclina.
3. Las dos líneas sobre la misma cabina, abiertas en ángulo.
4. Zoom al ojo: pantalla quieta, línea blanca plana.
5. Entramos al oído: tres aros con líquido; el aro gira, el líquido llega tarde y dobla la cúpula.
6. Dos informes con sellos opuestos caen sobre el mismo escritorio.
7. Placa de la X sobre la ruta real.
8. El conductor: su línea menta se inclina ANTES de la curva.
9. La cabina cerrada que va y viene: ritmo fijo contra ritmo al azar.
10. Línea de emergencia del cerebro a la panza; después mira afuera, las líneas se unen, todo se calma.

## Ciencia y cambios al guion original
- "Maneja demasiado suave": SACADO, no hay respaldo. Con freno regenerativo fuerte hay más mareo (Xie 2025, 16 personas).
- Veneno: es hipótesis (Treisman, Science 1977, doi 10.1126/science.301659). Golding 2006 la ve favorecida pero sin resolver; Oman 2012: evidencia equívoca y en contra. Por eso "one famous idea" y "still argue". "Hongo": sacado.
- Canales semicirculares = giros. Aceleración recta = otolitos. No decir que los aros sienten los dos.
- Cabina: Kuiper 2019, 17 personas, 15 min por condición, malestar 2,36 predecible contra 3,58 impredecible (escala de 11 puntos). https://researchonline.rca.ac.uk/4127/
- Mirar afuera ayuda (Griffin y Newman 2004, citado por Golding); "fix" es para muchos, no cura garantizada: aclararlo en la descripción.
- Michigan 2015 (Sivak y Schoettle): 6 a 12 % de adultos de EE. UU. con mareo moderado o severo alguna vez; es estimación. Para la descripción. https://deepblue.lib.umich.edu/items/e40cd64c-f4ef-4317-9905-64e096185f6c
- Nunca mostrar a alguien con celular en el asiento del conductor: los Tesla particulares con FSD (Supervised) exigen conductor atento. El del celular es pasajero o va en robotaxi.
- No es un video contra Tesla: el auto no falla. No usar el logo en miniatura ni nombrar la marca en el título.

# V2 (26/12, 13:30): PRIMER CORTE COMPLETO, 1:55,7
Idea final (gana sobre "dos horizontes"): el volante es un aro de vidrio lleno de líquido que se atrasa; ese mismo aro está en el oído. Aro blanco quieto = ojos, aro menta = oído. Toma del dueño (Pexels), voz xr10 ya grabada.
Rehacer: `track.py` (giro y vibración), `film.py s01 ... s18` (planos, 30 cps, ~2 h en 2 núcleos), copiar los mp4 a `hyperframes/`, `hf_build.py --skip-voice`.
Mezcla medida: nuestro 48,6 % (FALTA llegar a 50), real con animación 26,8 %, real plano 24,6 %.
Falta: OK o cambios del dueño, subir lo nuestro a >= 50 %, treatment.json / xr3.json / director, revisión independiente, maquetas a 1080 nativo y 60 cps, qa.py, miniatura, programar.
Trampa: en las maquetas, el disco gira con ángulo CRECIENTE; al revés el auto va marcha atrás.

# V3 (1/1/2027): CORTE FINAL A 1080p60, 1:44 (el dueño ve "xr076-version-2.mp4")
Cambios: dos frases fuera (`cutvoice.py`), tinta coral que se atrasa, mareo en el gancho, ojo y oreja dentro de los aros, rótulos en la cabina, subtítulos arriba. Mezcla: 62 % nuestro, 15 % real plano, resto real con animación.
Espectador a ciegas (1/1): primeros 3 s 7 · primeros 5 s 7 · final 7 · una sola película 7 · claridad 8. El primero (26/12) dio 6 / - / 6,5 / 7.
Lo que pide: celular y mareo desde el segundo 1; logo más corto y respuesta antes (se iría en 44,5); rótulos "wheel" y "liquid" en 10-13,5 y sin bloque crema; cambiar 38-44 (volante solo); parches beige del estómago; recortar 72-88.
No programar sin un sí del dueño a esos números.

# PROGRAMADO: 5/1/2027 20:05 Córdoba, `-P7vqQ4yJaA`. Instagram: 6/1 entre 14:47 y 15:47 Córdoba. Aceptado por el dueño el 1/1/2027 15:33 con sus notas reales.
