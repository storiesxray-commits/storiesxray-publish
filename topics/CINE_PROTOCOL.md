# CINE GATE: protocolo de producción de las películas en Blender

> **DADO DE BAJA (dueño, 24/12/2026): era solo para los largos, que no se hacen más. Ver CLAUDE.md.**
Pedido del dueño, 22/12/2026. Vale para los largos (`lfNNN`), que no pasan por `qa.py`. Los Shorts usan `topics/BLENDER_PROTOCOL.md`. No reemplaza nada: se suma a CRAFT, SYSTEM_3, HUMAN, IDENTIDAD, BLINDAJE_YPP y `qa.py`.

## 1. Cómo se trabaja
PLANIFICAR → GENERAR → PREVISUALIZAR → INSPECCIONAR → CORREGIR → RENDERIZAR → AUDITAR → VALIDAR. Cada etapa tiene un comando y la siguiente no arranca con críticos abiertos.

| Etapa | Comando | Qué revisa |
|---|---|---|
| Plan | `python tools/cine/cine.py plan <dir>` | Ficha de cada plano (`plan.json`), huecos, planos de menos de 0,8 s, saltos dentro de un mismo lugar, títulos que pisan otro lugar, velocidades distintas en una misma acción, renders incompletos, datos sin fuente |
| Escenas | `... cine.py scenes <dir> <código>` | La escena real evaluada por Blender: transformaciones, texturas, materiales, superficies repetidas, cámara (saltos, horizonte, foco, lente tapada), pies en el aire |
| Película | `... cine.py film <dir> <mp4>` | Todos los cuadros del archivo exportado: faltantes, negros, congelados, duplicados, parpadeo, saltos de brillo, cortes no planeados, tirones de cámara, pérdida de nitidez. Sonido: volumen, picos, saturación, voz tapada, silencios, habla apurada. Títulos: se leen con OCR a tamaño de celular |
| Revisión | `qa/reviews/<rol>.json` | 9 roles independientes (nunca quien hizo el video), con evidencia por segundo, puntaje y derecho a veto |
| Compuerta | `... cine.py gate <dir> <mp4>` | Solo aprueba ese archivo exacto (SHA-256). Sale con 2 si hay bloqueo |

Un hallazgo no se borra: se corrige y se vuelve a auditar, o se descarta por escrito (`waive`) después de mirar el cuadro. `qa/findings.jpg` muestra el cuadro anterior, el del problema y el siguiente. Cada hallazgo trae cuadro, segundo, plano y lugar: se rehace solo ese plano (los planos se guardan en archivos separados).

## 2. Aprobación
- Bloquean siempre: críticos o importantes abiertos, veto de un revisor sin resolver, rol sin revisar, informe de otro archivo.
- Objetivo 980/1000 y ninguna categoría por debajo del 95 %. El puntaje lo ponen los revisores con evidencia; si no llega, el informe lo dice con ese nombre y nunca se redondea para arriba.
- Lo que no se puede comprobar se escribe como "No verificable".

## 3. Mejora continua
Cada defecto nuevo se anota en `tools/cine/registry.json` (`cine.py learn`), con causa, arreglo y la prueba que lo va a detectar. Leerlo antes de empezar una película.

## 4. Reglas de movimiento (las que más pesan)
- Dentro de un mismo lugar la cámara se mueve sin cortar (curva quíntica, sin arranques secos). Entre lugares, fundido de 0,3 s; corte seco solo para un susto o un impacto.
- Una sola velocidad de acción por lugar. Voces a velocidad 1,0 exacta, sin acelerar, estirar ni saturar, y con pausas.
- Ningún plano de menos de 0,8 s, salvo un golpe buscado.
- La cámara no se frena, no salta y no gira el horizonte.

## 5. Auditoría del sistema (22/12/2026)
**Ya existía y sigue igual:** `qa.py` (voz, audio, subtítulos, ortografía, cuadros negros o congelados en Shorts), `dynamics.py`, `xr3.py` (afirmaciones con fuente, ganchos), `audit_human.py`, `handoff.py`, tiempos reales de cada palabra desde ElevenLabs, licencias de MakeHuman (CC0).
**Faltaba y se agregó:** ficha técnica por plano, inspección de la escena de Blender, auditoría de todos los cuadros de un largo, tirones de cámara, cortes no planeados, lectura de títulos por OCR, compuerta atada al archivo, registro de errores.
**No se puede comprobar acá:** escuchar el sonido, telas o dedos que atraviesan objetos (solo revisión visual), reproducción en un teléfono real, retención antes de publicar.
**Límite de la máquina:** 2 núcleos sin placa de video. Las escenas con gente tardan 1 a 2 minutos por cuadro; por eso se renderizan a 12 cuadros y se completan a 24 con flujo óptico, revisando los cuadros intermedios.
