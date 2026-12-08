# Proyecto pendiente: ULTRA CINEMATIC VIDEO ENGINE (pedido del dueño, 8/12/2026)

Estado: **pendiente, arranca después del 18/12/2026** (reset de uso de Claude). Decisión del dueño del 8/12: primero los videos con el motor actual (producción cada 2 días hasta el 18/12) y recién después este proyecto.

Resumen del pedido (el documento completo lo pegó el dueño en la conversación del 8/12):
- Subir radicalmente la calidad: mundos 3D inmersivos, materiales PBR, iluminación cinematográfica, cámaras con intención, personajes estilizados de nivel estudio. Referencia de exigencia (no de copia): Segment Zero (instagram.com/segmentzerostories, codedshorts.com/segment-zero).
- Repos base: github.com/EssouliAnas/claude-animated-shorts (operativo) y github.com/mromidev/claude-animated-shorts (investigación). Auditar licencias y scripts antes de ejecutar; rama de desarrollo aparte, sin tocar el proyecto actual.
- Stack sugerido: Three.js / R3F / GLSL / postprocessing, Blender (Eevee/Cycles) por Python, FFmpeg, Playwright, Whisper. Remotion solo si la licencia gratuita aplica. HyperFrames solo como herramienta, nunca como estética.
- Entregables: VISUAL_BIBLE.md, assets-manifest.json (licencias verificadas, fuentes gratuitas: Poly Haven, ambientCG, BlenderKit, Sketchfab, Kenney, Quaternius, Freesound), motores (world, materials, characters, camera, lighting, VFX, post, director, sound, subtítulos, render determinista renderFrame(n), quality engine con rúbrica de 100 pts, umbral 90).
- Primer benchmark obligatorio: secuencia original de 15 s (faro en una isla con tormenta, 4 planos), renderizada plano por plano, antes de cualquier video completo.
- No comprar nada. No publicar nada automáticamente con este motor: la aprobación final requiere revisar el resultado.

Limitaciones a tener en cuenta: la red del entorno solo deja pasar registros de paquetes y GitHub; Instagram, Poly Haven, ambientCG, etc. pueden no ser accesibles desde el shell (el dueño tendría que adjuntar referencias o assets).
