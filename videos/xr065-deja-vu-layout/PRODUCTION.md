# xr065: estado (24/12/2026)
- Motor: `engine/rooms/` (copiar a `/tmp/w65`). Tomas reales: `real.py` (clips de Coverr en `/tmp/cv`, `tools/coverr.py get <slug> /tmp/cv`).
- Renders: `for n in A_K1 B_K3 B_K4 A_K4 A_TOP B_TOP C2E C1 H1 F1 W1 G1 C2H A_K2 B_K2 B_DOLL; do /opt/rt/bin/python -u shots.py $n; done` (retoma solo; B_K1 ya está completa).
- Montaje: `comp.py --sheet out/c <plano>` para revisar, `comp.py` para los clips; usa `out/<id>/timing.json` si existe y si no, tiempos estimados.
- Ajustes pendientes: s06 (el piso aparece muy tarde: arrancar con la grilla ya visible), s14 (sacar el techo de la radiografía), s16 (bajar brillo de los muebles cercanos). Sin revisar: s08, s10, s20, s23, s32, s33, s34, s39 y los que dependen de renders.
- Falta: voz de la narradora (XR-07 la permite el 25/12 desde las ~15:15 Córdoba), sonido, index.html, xr3.json, footage.json, meta.json, qa, revisor, handoff, programación.
