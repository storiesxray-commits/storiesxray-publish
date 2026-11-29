// xr034-gary-toilet-paper (USELESS FACTS, chain, dies, two voices): Gary upstairs buys a 48-pack of toilet paper every
// Saturday ("On sale!") and never opens one. One year = ~2,500 rolls (48 x 52), ~660 lb (Right Choice 96-roll case: 25.5 lb
// net = 0.27 lb a roll). All in the closet right above your bed. Bedroom floors are built for 30 lb per sq ft (IRC R502.3.1);
// his 4 x 5 ft closet is at ~33. 3 AM: "Just one more pack." You die under two thousand rolls. Extremely soft.
// One place, two floors, open cutaway: your bedroom below (bed under the closet), Gary's apartment above.
// Cartoon only: nobody is hurt on screen (a pile of rolls, two sneakers poking out). Generic packs, no brands.
// Times come from the real ElevenLabs narration (two voices): st(i) = sentence i start, wd(i, j) = word j (0-based) of sentence i.
import { props, room } from '../../engine/cartoon/sets.js';

export default function story(E, tm) {
  const { THREE, P, add, tbox, box, group, mat, glow, lamp, actor, fxCard, alive, camKeys, EASE, clamp, lerp } = E;
  const { st, wd, we, total } = tm;
  const X = props(E);
  const ramp = (t, a, b) => clamp((t - a) / (b - a));
  const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return { c, g, t }; };
  const cyl = (r0, r1, h, n = 20) => new THREE.CylinderGeometry(r0, r1, h, n);
  const R = P.rng(3401);

  // ================= THE BUILDING (open cutaway, camera in front, +z) =================
  const W = 6.4, D = 5.0, H1 = 2.7, SLAB = 0.32, F2 = H1 + SLAB, H2 = 2.6, BW = -D / 2;
  // your bedroom (below): mint walls, wood floor
  const low = room(E, E.scene, 0, 0, { w: W, d: D, h: H1, floor: mat({ map: P.planks(3402), rep: [3, 3], color: '#d9a86a' }),
    wallTop: mat({ map: P.wallpaper(3403, '#9fd6c2', '#a8dcc9', 'rgba(255,255,255,.2)'), rep: [5, 2] }), wainH: 0, ceil: '#f4ecd8' });
  low.g.children[1].visible = false; // its ceiling is replaced by the breakable slab below
  // Gary's apartment (above): mustard walls, grey carpet
  const up = group(0, F2, 0, E.scene);
  const top = room(E, up, 0, 0, { w: W, d: D, h: H2, floor: '#8a8a94', wallTop: mat({ map: P.wallpaper(3404, '#e8b84a', '#eec05a', 'rgba(120,60,20,.12)'), rep: [5, 2] }), wainH: 0, ceil: '#efe6d2' });
  top.g.children[0].visible = false; // its floor = the slab
  // the slab between floors, in pieces: the CHUNK under the closet breaks
  const CL = { x0: 0.0, x1: 1.6, z0: BW + 0.05, z1: BW + 1.45 };   // closet footprint above the bed (1.6 x 1.4 m ~ 4 x 5 ft... close enough on screen)
  const slabMat = mat({ map: P.planks(3405, 1), rep: [2, 1], color: '#c8a070' });
  const slab = (x0, x1, z0, z1) => add(tbox(x1 - x0, SLAB, z1 - z0, 1), slabMat, (x0 + x1) / 2, H1 + SLAB / 2, (z0 + z1) / 2, E.scene, { cast: true });
  slab(-W / 2, CL.x0, BW, D / 2); slab(CL.x1, W / 2, BW, D / 2); slab(CL.x0, CL.x1, CL.z1, D / 2);
  const chunk = group((CL.x0 + CL.x1) / 2, H1 + SLAB / 2, (CL.z0 + BW) / 2 + 0.7, E.scene);
  add(tbox(CL.x1 - CL.x0, SLAB, CL.z1 - BW, 1), slabMat, 0, 0, 0, chunk);
  add(tbox(CL.x1 - CL.x0 + 0.002, 0.06, CL.z1 - BW + 0.002, 1), '#f4ecd8', 0, -SLAB / 2 + 0.03, 0, chunk, { cast: false }); // its ceiling paint
  const chunkZ = (BW + CL.z1) / 2; chunk.position.z = chunkZ;
  // section face of the slab (joists drawn), seen from the front
  const joistC = canvasTex(1024, 64, (g, w, h) => { g.fillStyle = '#b88a5a'; g.fillRect(0, 0, w, h); g.fillStyle = '#7a5532'; for (let i = 0; i < 26; i++) g.fillRect(i * 40 + 8, 6, 16, h - 12); g.fillStyle = '#e8d6b8'; g.fillRect(0, 0, w, 6); g.fillRect(0, h - 6, w, 6); });
  add(new THREE.PlaneGeometry(W, SLAB), new THREE.MeshToonMaterial({ map: joistC.t }), 0, H1 + SLAB / 2, D / 2 + 0.002, E.scene, { cast: false });
  // cracks in your ceiling (appear on "thirty-three")
  const crackC = canvasTex(512, 448, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = '#2a1408'; g.lineWidth = 16; g.lineCap = 'round'; const r = P.rng(3406);
    for (let k = 0; k < 7; k++) { let x = w / 2, y = h / 2; g.beginPath(); g.moveTo(x, y); const a0 = k / 7 * 6.28; for (let s = 0; s < 6; s++) { x += Math.cos(a0 + (r() - 0.5)) * 42; y += Math.sin(a0 + (r() - 0.5)) * 42; g.lineTo(x, y); } g.stroke(); } });
  const cracks = add(new THREE.PlaneGeometry(1.6, 1.4), new THREE.MeshBasicMaterial({ map: crackC.t, transparent: true, fog: false }), 0, -SLAB / 2 - 0.002, 0, chunk, { cast: false, noink: true });
  cracks.rotation.x = Math.PI / 2;
  const holeC = canvasTex(512, 448, (g, w, h) => { g.clearRect(0, 0, w, h); const r = P.rng(3409); g.beginPath();
    for (let i = 0; i <= 22; i++) { const a = i / 22 * 6.283, rr = 0.36 + r() * 0.12; const x = w / 2 + Math.cos(a) * w * rr, y = h / 2 + Math.sin(a) * h * rr; i ? g.lineTo(x, y) : g.moveTo(x, y); }
    g.closePath(); g.fillStyle = '#0c0a10'; g.fill(); g.lineWidth = 22; g.strokeStyle = '#c8a070'; g.stroke(); g.lineWidth = 6; g.strokeStyle = '#2a1408'; g.stroke(); });
  const hole = add(new THREE.PlaneGeometry(1.75, 1.45), new THREE.MeshBasicMaterial({ map: holeC.t, transparent: true, fog: false }), (CL.x0 + CL.x1) / 2, H1 - 0.004, chunkZ, E.scene, { cast: false, noink: true, ndSkip: true });
  hole.rotation.x = Math.PI / 2; hole.visible = false;
  const crackF = add(new THREE.PlaneGeometry(1.9, 0.6), new THREE.MeshBasicMaterial({ map: crackC.t, transparent: true, fog: false }), (CL.x0 + CL.x1) / 2, H1 + SLAB / 2, D / 2 + 0.01, E.scene, { cast: false, noink: true });

  add(tbox(W + 6, 0.1, 12, 1), mat({ map: P.planks(3402), rep: [6, 8], color: '#c8955a' }), 0, -0.06, D / 2 + 6, E.scene, { cast: false }); // floor continues toward the camera (no void under low shots)
  add(tbox(W + 6, 0.3, 12, 1), '#2a2226', 0, F2 + H2 + 0.25, D / 2 + 6, E.scene, { cast: false }); // dark roof line above the cutaway (no sky past the set)
  // ---- your bedroom: bed under the closet, nightstand + lamp, window, poster ----
  const BED = { x0: -0.35, x1: 1.75, z0: BW + 0.05, z1: BW + 1.15, top: 0.52 };
  const bed = group(0, 0, 0, E.scene);
  add(tbox(BED.x1 - BED.x0, 0.3, BED.z1 - BED.z0, 1), '#6a4a3a', (BED.x0 + BED.x1) / 2, 0.15, (BED.z0 + BED.z1) / 2, bed);
  add(tbox(BED.x1 - BED.x0 - 0.04, 0.2, BED.z1 - BED.z0 - 0.04, 1), '#f4f1ea', (BED.x0 + BED.x1) / 2, 0.4, (BED.z0 + BED.z1) / 2, bed);
  add(tbox(0.1, 0.95, BED.z1 - BED.z0, 1), '#6a4a3a', BED.x1 + 0.03, 0.47, (BED.z0 + BED.z1) / 2, bed); // headboard (right)
  const pillow = add(tbox(0.36, 0.13, 0.62, 1), '#ffffff', BED.x1 - 0.25, BED.top + 0.03, (BED.z0 + BED.z1) / 2 - 0.25, bed);
  const blanket = add(tbox(1.38, 0.16, BED.z1 - BED.z0 + 0.06, 1), mat({ map: P.fabric(3407, '#3f6fb5', '#f2c14e'), rep: [2, 1] }), BED.x0 + 0.72, BED.top + 0.02, (BED.z0 + BED.z1) / 2 + 0.02, bed);
  add(tbox(0.45, 0.55, 0.42, 1), '#8a5a34', BED.x1 + 0.4, 0.275, BW + 0.3, E.scene);
  add(cyl(0.05, 0.07, 0.3, 12), '#c9ccd2', BED.x1 + 0.4, 0.7, BW + 0.3, E.scene); add(new THREE.ConeGeometry(0.16, 0.18, 16, 1, true), mat('#f2c14e', { side: THREE.DoubleSide }), BED.x1 + 0.4, 0.92, BW + 0.3, E.scene);
  lamp(BED.x1 + 0.4, 0.85, BW + 0.5, '#ffd08a', 1.6, 3, 'bedlamp');
  const outC = canvasTex(400, 300, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7fc0ee'); gr.addColorStop(1, '#d6ecf6'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#c86a4a'; g.fillRect(30, 120, 120, 180); g.fillStyle = '#e8a06a'; g.fillRect(200, 80, 150, 220); g.fillStyle = '#fff6d0'; for (let i = 0; i < 6; i++) g.fillRect(52 + (i % 2) * 50, 140 + Math.floor(i / 2) * 50, 26, 28); });
  X.window(E.scene, -1.9, 1.55, BW + 0.04, 0, 1.0, 0.9, outC.c); lamp(-1.9, 1.5, BW + 0.9, '#e8f4ff', 1.0, 4, 'window');
  X.frame(E.scene, -0.6, 1.8, BW + 0.03, 0, 0.42, 0.56, 3408);
  X.plant(E.scene, -2.8, BW + 0.45, 0.9);
  // ---- Gary's place: the closet (open front), a hallway lamp, his window with the moon at night ----
  const closet = group(0, F2, 0, E.scene);
  for (const x of [CL.x0 - 0.04, CL.x1 + 0.04]) add(tbox(0.08, H2, CL.z1 - BW, 1), '#f3ead6', x, H2 / 2, (BW + CL.z1) / 2, closet);
  add(tbox(CL.x1 - CL.x0 + 0.16, 0.12, 0.1, 1), '#f3ead6', (CL.x0 + CL.x1) / 2, H2 - 0.3, CL.z1, closet);
  const door = add(tbox(0.78, H2 - 0.42, 0.05, 1), '#f3ead6', CL.x1 + 0.45, (H2 - 0.42) / 2, CL.z1 + 0.35, closet); door.rotation.y = -1.1; // swung open
  const garyWin = canvasTex(400, 300, () => {});
  const drawGW = (night) => { const g = garyWin.g, w = 400, h = 300; const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, night ? '#0e1636' : '#7fc0ee'); gr.addColorStop(1, night ? '#26315a' : '#d6ecf6');
    g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = night ? '#fff4c8' : '#ffe36b'; g.beginPath(); g.arc(300, 80, 40, 0, 7); g.fill(); if (night) { g.fillStyle = '#0e1636'; g.beginPath(); g.arc(318, 70, 36, 0, 7); g.fill(); }
    g.fillStyle = night ? '#1a2244' : '#8ab07a'; g.fillRect(0, 220, w, 80); garyWin.t.needsUpdate = true; };
  drawGW(false); let gwNight = false;
  const GW = X.window(up, -1.9, 1.5, BW + 0.04, 0, 1.0, 0.85, garyWin.c);
  lamp(-1.0, 2.3, BW + 1.6, '#fff1dc', 1.3, 6, 'upstairs', up);
  lamp(0.8, 1.6, BW + 2.2, '#9fb2ff', 0.0, 5, 'moon', up);
  // a calendar on Gary's wall: SAT, flipping during the year
  const calC = canvasTex(256, 300, () => {}); let calKey = '';
  const drawCal = (txt, sub) => { if (txt + sub === calKey) return; calKey = txt + sub; const g = calC.g; g.fillStyle = '#fbf6ea'; g.fillRect(0, 0, 256, 300); g.fillStyle = '#d6273a'; g.fillRect(0, 0, 256, 90);
    g.fillStyle = '#fff'; g.font = '900 70px Inter, Arial Black'; g.textAlign = 'center'; g.fillText(txt, 128, 70); g.fillStyle = '#2a1c16'; g.font = '900 120px Inter, Arial Black'; g.fillText(sub, 128, 230); calC.t.needsUpdate = true; };
  drawCal('SAT', '6');
  const calM = add(box(0.36, 0.42, 0.012), new THREE.MeshBasicMaterial({ map: calC.t }), -1.75, F2 + 2.17, BW + 0.07, E.scene, { cast: false, noink: true });
  const calB = add(box(0.38, 0.44, 0.008), '#2a1c16', -1.75, F2 + 2.17, BW + 0.062, E.scene, { cast: false });

  // ================= THE PACKS (48 rolls, generic plastic wrap, no brand) =================
  const packC = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#dff1ff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const cx = 32 + i * 64, cy = 32 + j * 64;
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(cx, cy, 29, 0, 7); g.fill(); g.strokeStyle = '#b8c8d8'; g.lineWidth = 3; g.stroke(); g.fillStyle = '#c9b48a'; g.beginPath(); g.arc(cx, cy, 9, 0, 7); g.fill(); }
    g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(0, 0, w, 20); });
  // owner 30/11/2026: "rolls" alone reads as dinner rolls in the US -> the pack must SHOW toilet paper from frame 0:
  // roll ends through clear wrap on the faces the camera sees, white roll sides on the others, label band "48 ROLLS"
  const endC = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#cfe8ff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { const cx = 32 + i * 64, cy = 30 + j * 58;
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(cx, cy, 28, 0, 7); g.fill(); g.strokeStyle = '#9fb4c8'; g.lineWidth = 4; g.stroke(); g.fillStyle = '#b8935a'; g.beginPath(); g.arc(cx, cy, 10, 0, 7); g.fill(); }
    g.fillStyle = '#3f8fd6'; g.fillRect(0, 190, w, 66); g.fillStyle = '#fff'; g.font = '900 44px Inter, Arial Black'; g.textAlign = 'center'; g.fillText('48 ROLLS', w / 2, 238); });
  const sideC = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#cfe8ff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) { const x = 4 + i * 63, y = 4 + j * 93;
      g.fillStyle = '#ffffff'; g.fillRect(x, y, 55, 87); g.strokeStyle = '#9fb4c8'; g.lineWidth = 4; g.strokeRect(x, y, 55, 87); g.fillStyle = 'rgba(160,180,200,.35)'; g.fillRect(x + 40, y + 2, 13, 83); }
    g.fillStyle = '#3f8fd6'; g.fillRect(0, 190, w, 66); g.fillStyle = '#fff'; g.font = '900 56px Inter, Arial Black'; g.textAlign = 'center'; g.fillText('48', w / 2, 243); });
  const PW = 0.5, PH = 0.42, PD = 0.42;
  const packMats = [new THREE.MeshToonMaterial({ map: sideC.t }), new THREE.MeshToonMaterial({ map: sideC.t }), new THREE.MeshToonMaterial({ map: packC.t }), new THREE.MeshToonMaterial({ map: packC.t }), new THREE.MeshToonMaterial({ map: endC.t }), new THREE.MeshToonMaterial({ map: endC.t })];
  const pack = (parent) => { const m = new THREE.Mesh(box(PW, PH, PD), packMats); m.castShadow = m.receiveShadow = true; parent.add(m); return m; };
  // the stack: 3 across x 3 deep x 6 high = 54 slots, filled front-to-back, bottom-to-top
  const slots = []; for (let yy = 0; yy < 6; yy++) for (let zz = 0; zz < 3; zz++) for (let xx = 0; xx < 3; xx++) slots.push([CL.x0 + 0.29 + xx * 0.52, F2 + PH / 2 + yy * (PH + 0.004), CL.z1 - 0.24 - zz * 0.44]);
  slots.sort((a, b) => a[1] - b[1] || a[2] - b[2]);
  const stack = slots.map((s) => { const m = pack(E.scene); m.position.set(...s); m.rotation.y = (R() - 0.5) * 0.08; m.userData.home = [...s]; m.userData.v = [(R() - 0.5) * 1.2, R() * 0.6, 0.6 + R() * 1.2, (R() - 0.5) * 6, (R() - 0.5) * 6]; return m; });
  const held = pack(E.scene); held.visible = false; held.scale.set(1.3, 1, 1.1);                              // the pack in Gary's hands
  // loose rolls for the pile after the fall
  const rollM = new THREE.MeshToonMaterial({ color: '#fbfbfb' }), coreM = new THREE.MeshToonMaterial({ color: '#c9b48a' });
  const pile = []; for (let i = 0; i < 150; i++) { const g = group(0, -9, 0, E.scene); add(cyl(0.06, 0.06, 0.11, 14), rollM, 0, 0, 0, g); add(cyl(0.022, 0.022, 0.112, 10), coreM, 0, 0, 0, g, { cast: false });
    const a = R() * 6.28, r = Math.sqrt(R()), cx = (BED.x0 + BED.x1) / 2 - 0.1, cz = (BED.z0 + BED.z1) / 2 + 0.25, h = (1 - r * r) * 0.95;
    g.userData.home = [cx + 0.15 + Math.cos(a) * r * 1.05, BED.top + 0.06 + R() * h, cz + Math.sin(a) * r * 0.85]; g.userData.rot = [R() * 6, R() * 6, R() * 6]; g.userData.delay = R() * 0.5; pile.push(g); }
  // the sneakers poking out of the pile, toes up (cartoon)
  const shoes = group(0, 0, 0, E.scene); for (const sz of [-0.1, 0.1]) { const s = group(0, 0, sz, shoes); add(tbox(0.28, 0.12, 0.11, 1), '#f4f1ea', 0, 0, 0, s); add(tbox(0.1, 0.13, 0.115, 1), '#d81e2a', -0.06, 0.005, 0, s); add(tbox(0.31, 0.035, 0.12, 1), '#2a2a30', 0.01, -0.075, 0, s); add(cyl(0.05, 0.05, 0.16, 12), '#34425e', -0.2, 0.0, 0, s).rotation.z = Math.PI / 2; s.rotation.z = 1.25; }
  shoes.visible = false;
  // what reads at phone size: a 2D billboard of two sneaker soles sticking up out of the pile (classic cartoon)
  const solesC = canvasTex(400, 320, (g, w, h) => { g.clearRect(0, 0, w, h); g.lineJoin = 'round'; g.lineWidth = 10; g.strokeStyle = '#2a1c16';
    for (const cx of [130, 270]) { g.fillStyle = '#34425e'; g.fillRect(cx - 34, 200, 68, 120); g.strokeRect(cx - 34, 200, 68, 120);
      g.save(); g.translate(cx, 120); g.rotate(cx < 200 ? -0.18 : 0.18); g.fillStyle = '#f4f1ea'; g.beginPath(); g.ellipse(0, 0, 58, 105, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = '#d81e2a'; g.beginPath(); g.ellipse(0, -10, 40, 78, 0, 0, 7); g.fill(); g.strokeStyle = '#8a1018'; g.lineWidth = 6;
      for (let k = -3; k <= 3; k++) { g.beginPath(); g.moveTo(-28, k * 20 - 10); g.lineTo(28, k * 20 - 10); g.stroke(); } g.restore(); g.strokeStyle = '#2a1c16'; g.lineWidth = 10; } });
  const soles = add(new THREE.PlaneGeometry(0.62, 0.5), new THREE.MeshBasicMaterial({ map: solesC.t, transparent: true, fog: false }), 0, -9, 0, E.scene, { cast: false, noink: true, ndSkip: true }); soles.visible = false;
  // 3D speech bubble for Gary (billboard, faces the camera)
  const bubble = (txt, sub, w = 1.15, h = 0.5, ink = '#2a1c16', bg = '#e8fbff') => { const c = canvasTex(640, 300, (g, W2, H2) => { g.clearRect(0, 0, W2, H2); g.lineJoin = 'round'; g.lineWidth = 12; g.strokeStyle = '#2a1c16'; g.fillStyle = bg;
      g.beginPath(); g.moveTo(40, 20); g.lineTo(W2 - 40, 20); g.quadraticCurveTo(W2 - 10, 20, W2 - 10, 50); g.lineTo(W2 - 10, 190); g.quadraticCurveTo(W2 - 10, 220, W2 - 40, 220); g.lineTo(210, 220); g.lineTo(120, 290); g.lineTo(150, 220);
      g.lineTo(40, 220); g.quadraticCurveTo(10, 220, 10, 190); g.lineTo(10, 50); g.quadraticCurveTo(10, 20, 40, 20); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = ink; g.textAlign = 'center'; g.font = sub ? 'italic 900 70px Inter, Arial Black' : '900 74px Inter, Arial Black'; g.fillText(txt, W2 / 2, sub ? 108 : 145); if (sub) g.fillText(sub, W2 / 2, 182); });
    const m = add(new THREE.PlaneGeometry(w, w * 300 / 640), new THREE.MeshBasicMaterial({ map: c.t, transparent: true, fog: false, depthTest: false }), 0, -9, 0, E.scene, { cast: false, noink: true, ndSkip: true }); m.renderOrder = 10; m.visible = false; return m; };
  const bubSale = bubble('TOILET PAPER!', '48 ROLLS. ON SALE!', 1.2, 0, '#c4501a', '#fff2e0');
  const bubMore = bubble('just one', 'more pack...', 1.25, 0, '#3a4a7a', '#e8eeff');

  // ================= shots =================
  const T = {}; for (let i = 1; i <= 12; i++) T['s' + String(i).padStart(2, '0')] = i === 1 ? 0 : st(i) + 0.03;
  const shots = Object.entries(T).map(([id, start]) => ({ id, start }));
  const shotAt = (t) => { let id = 's01'; for (const [k, v] of Object.entries(T)) if (t >= v) id = k; return id; };
  const aim = (tg, Wd, yaw = 0, pitch = 8, fov = 36) => { const hf = 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 0.5625), d = Wd / (2 * Math.tan(hf / 2));
    const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180; return { pos: [tg[0] + Math.sin(y) * Math.cos(p) * d, tg[1] + Math.sin(p) * d, tg[2] + Math.cos(y) * Math.cos(p) * d], look: [...tg], fov }; };
  const k = (t, tg, Wd, yaw, pitch, fov, o = {}) => ({ t, ...aim(tg, Wd, yaw, pitch, fov), ...o });
  const GX = -1.05, GZ = BW + 1.6;            // Gary's spot upstairs, left of the closet
  const CX = (CL.x0 + CL.x1) / 2, CZ = (CL.z0 + CL.z1) / 2;
  const FALL = wd(10, 0) - 0.12, LAND = FALL + 0.75;
  const K = {
    s01: [k(0, [GX + 0.35, F2 + 1.0, GZ - 0.2], 2.5, 18, 4, 44), k(T.s02, [GX + 0.4, F2 + 1.0, GZ - 0.2], 2.3, 12, 4, 44)],
    s02: [k(T.s02, [0.2, 2.75, -1.0], 6.0, 0, 2, 48), k(T.s03, [0.25, 2.75, -1.0], 5.6, -4, 2, 48)],
    s03: [k(T.s03, [CX - 0.2, F2 + 0.9, CZ + 0.3], 2.6, -14, 6, 44), k(T.s04, [CX - 0.2, F2 + 0.95, CZ + 0.3], 2.4, -10, 6, 44)],
    s04: [k(T.s04, [CX, F2 + 1.2, CZ], 3.2, 8, 4, 46), k(T.s05, [CX, F2 + 1.25, CZ], 3.0, 2, 4, 46)],
    s05: [k(T.s05, [0.5, 2.9, -1.1], 5.0, 14, 4, 48), k(T.s06, [0.5, 2.9, -1.1], 4.6, 8, 4, 48)],
    s06: [k(T.s06, [0.7, 2.6, -1.3], 3.6, 0, 0, 46), k(T.s07, [0.7, 0.9, -1.3], 3.0, 0, 10, 46)],
    s07: [k(T.s07, [0.4, 2.85, -1.0], 5.4, -22, 3, 48), k(T.s08, [0.4, 2.85, -1.0], 5.0, -16, 3, 48)],
    s08: [k(T.s08, [0.75, 1.6, -1.3], 3.1, 6, -20, 48), k(T.s09, [0.75, 1.65, -1.3], 2.9, 3, -22, 48)],
    s09: [k(T.s09, [CX - 0.95, F2 + 1.05, CZ + 0.45], 3.3, 12, 6, 44), k(T.s10, [CX - 0.85, F2 + 1.1, CZ + 0.45], 3.1, 8, 6, 44)],
    s10: [k(T.s10, [0.7, 2.2, -1.2], 4.6, 6, 2, 50), k(LAND, [0.7, 1.6, -1.2], 4.2, 4, 6, 50), k(T.s11, [0.7, 1.2, -1.2], 3.8, 2, 10, 50)],
    s11: [k(T.s11, [0.4, 0.85, -1.35], 2.4, -8, 22, 44), k(T.s12, [0.4, 0.85, -1.35], 2.2, -4, 22, 44)],
    s12: [k(T.s12, [CX - 0.45, F2 + 0.75, CZ + 0.55], 3.2, 10, 24, 46), k(total, [CX - 0.4, F2 + 0.8, CZ + 0.55], 2.9, 6, 24, 46)],
  };
  const shake = [{ t: FALL, a: 0.5 }, { t: LAND, a: 0.35 }, { t: T.s08 + wd(8, 2) - T.s08, a: 0.15 }];
  const cam = (t) => { const s = shotAt(t); return E.keepInside(camKeys(K[s], t, { shake, hand: 0.004, creep: 0.02 }), [-3.0, 0.2, -2.3], [3.0, F2 + H2 - 0.15, 9]); };
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const dof = (t) => { const s = shotAt(t), c = cam(t); return { focus: dist(c.pos, K[s][0].look), cinf: s === 's01' || s === 's11' || s === 's03' ? 1.6 : 0.8 }; };

  // ================= light =================
  const DAY = { sky: '#fff6e8', ground: '#4a3a30', hemi: 1.15, sun: '#fff2dc', sunI: 0.8, az: 200, el: 45, fog: '#efe0c4', fogNear: 30, fogFar: 90, skyTop: '#7fc0ee', skyHor: '#d6ecf6',
    sat: 1.14, vig: 0.22, card: '#ffffff', gain: '#fff8f0', lift: '#000000', grain: 0.02, shadowExt: 7, lamps: { bedlamp: 0.6, window: 1, upstairs: 1, moon: 0 } };
  const WARN = { ...DAY, card: '#ffe6dc', gain: '#ffeae2', vig: 0.34, sat: 1.18 };
  const NIGHT = { ...DAY, sky: '#9fb2e8', hemi: 0.55, sunI: 0.12, card: '#cdd8ff', gain: '#d4defa', vig: 0.48, sat: 1.04, lamps: { bedlamp: 0.0, window: 0.4, upstairs: 0.15, moon: 1.6 } };
  const AFTER = { ...NIGHT, hemi: 0.7, card: '#dfe6ff', gain: '#e4ecff', vig: 0.42 };
  const light = (t) => { const s = shotAt(t); if (s === 's09' || s === 's10') return NIGHT; if (s === 's11' || s === 's12') return AFTER; if (s === 's07' || s === 's08') return WARN; return DAY; };

  // ================= world animation =================
  const garyX9 = (t) => lerp(GX, CL.x0 - 0.32, EASE.smooth(ramp(t, T.s09 + 0.2, T.s10 - 0.6)));
  const nPacks = (t) => { if (t < T.s04) return 6 + Math.floor(ramp(t, 0, T.s04) * 6); if (t < T.s05) return 12 + Math.floor(Math.pow(ramp(t, T.s04, wd(4, 4)), 1.3) * 40); return 52; };
  const bill = (m, camPos) => { m.lookAt(camPos[0], camPos[1], camPos[2]); };
  const update = (t) => {
    const s = shotAt(t), c = cam(t);
    const night = s === 's09' || s === 's10' || s === 's11' || s === 's12';
    if (night !== gwNight) { gwNight = night; drawGW(night); }
    // calendar: SAT 6 -> flips through the year in s04 -> SAT again
    if (s === 's04') { const q = ramp(t, T.s04, wd(4, 4)); const M = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']; drawCal(M[Math.min(11, Math.floor(q * 12))], 'SAT'); }
    else drawCal('SAT', night ? '3AM' : '6');
    // the stack
    const n = s === 's09' ? 52 : s >= 's10' ? 53 : nPacks(t);
    const fallen = s === 's10' || s === 's11' || s === 's12';
    stack.forEach((m, i) => { const [hx, hy, hz] = m.userData.home;
      if (!fallen) { m.visible = i < n; m.position.set(hx, hy, hz); m.rotation.set(0, m.rotation.y, 0);
        if (s === 's04' && i === n - 1) { const pop = ramp(t, T.s04 + (n - 12) * ((wd(4, 4) - T.s04) / 40), T.s04 + (n - 11) * ((wd(4, 4) - T.s04) / 40)); m.position.y = hy + (1 - EASE.back(pop)) * 0.25; }
        return; }
      // the fall: packs drop through the broken chunk onto the bed, bounce soft, then vanish into the pile
      const q = t - FALL; m.visible = i < 53 && (s === 's10' && q < 0.95); if (!m.visible) return;
      const [vx, vy, vz, rx, rz] = m.userData.v, dly = (i % 9) * 0.025, qq = Math.max(0, q - dly);
      m.position.set(hx + vx * qq * 0.6, Math.max(BED.top + 0.2, hy - 4.9 * qq * qq * 1.6 + vy * qq), hz + vz * qq * 0.4); m.rotation.set(rx * qq, m.rotation.y, rz * qq); });
    // Gary's extra pack at 3 AM goes on top (slot 53)
    held.visible = false;
    if (s === 's01') { held.visible = true; held.position.set(GX + 0.0, F2 + 1.41 + Math.sin(t * 7) * 0.02, GZ + 0.02); held.rotation.set(0, 0.3, Math.sin(t * 5) * 0.08); }
    if (s === 's09') { const q = ramp(t, T.s10 - 0.55, T.s10 - 0.15); const a = [garyX9(t), F2 + 1.41, GZ + 0.02], b = [stack[52].userData.home[0], stack[52].userData.home[1] + 0.12, stack[52].userData.home[2]];
      held.visible = true; held.position.set(lerp(a[0], b[0], EASE.smooth(q)), lerp(a[1], b[1], EASE.smooth(q)), lerp(a[2], b[2], EASE.smooth(q))); held.rotation.set(0, 0.1, 0); }
    if (s === 's09' && t > T.s10 - 0.12) { held.visible = false; stack[52].visible = true; }
    if (s === 's12') { held.visible = true; held.position.set(CX - 1.05, F2 + 1.55 + Math.sin(t * 6) * 0.02, CL.z1 + 0.17); held.rotation.set(0, 0.25, 0); }
    // the chunk of floor
    const cq = clamp((t - FALL) / 0.7);
    if (fallen) { chunk.position.set(CX + 0.1 * cq, H1 + SLAB / 2 - (s === 's10' ? 2.0 * cq * cq : 2.0), chunkZ + 0.25 * cq); chunk.rotation.set(0.5 * cq, 0, -0.35 * cq); chunk.visible = s === 's10' && cq < 1; }
    else { chunk.position.set(CX, H1 + SLAB / 2 - (s >= 's05' ? 0.03 + (s >= 's08' ? 0.03 : 0) : 0) + (s === 's09' ? Math.sin(t * 40) * 0.004 : 0), chunkZ); chunk.rotation.set(0, 0, 0); chunk.visible = true; }
    crackF.visible = s === 's08' || s === 's09'; crackF.material.opacity = s === 's08' ? clamp((t - wd(8, 2) + 0.1) / 0.3) : 1; crackF.scale.set(s === 's08' ? 0.3 + 0.7 * clamp((t - wd(8, 2) + 0.1) / 0.5) : 1, 1, 1);
    hole.visible = fallen && (s !== 's10' || t > FALL + 0.15);
    cracks.visible = s === 's08' || s === 's09'; cracks.material.opacity = s === 's08' ? 0.35 + 0.65 * clamp((t - T.s08) / 0.8) : 1; cracks.scale.setScalar(s === 's08' ? 0.45 + 0.6 * clamp((t - T.s08) / 1.6) : 1.05);
    // the pile of rolls and the sneakers
    const pq = s === 's10' ? clamp((t - FALL - 0.35) / 0.6) : fallen ? 1 : 0;
    pile.forEach((g) => { const [hx, hy, hz] = g.userData.home, d = clamp((pq - g.userData.delay * 0.5) / 0.5); g.visible = fallen && d > 0;
      g.position.set(hx, hy + (1 - EASE.smooth(d)) * 2.2, hz); g.rotation.set(...g.userData.rot); });
    if (false) { const g = pile[7]; const q = ramp(t, T.s11 + 0.3, T.s11 + 1.6); g.position.set(lerp(BED.x0 + 0.2, BED.x0 - 0.9, q), lerp(BED.top + 0.4, 0.06, Math.min(1, q * 1.3)), (BED.z0 + BED.z1) / 2 + 0.55); g.rotation.set(Math.PI / 2, 0, q * 12); }
    soles.visible = fallen && pq > 0.9; if (soles.visible) { soles.position.set(BED.x0 + 0.45, BED.top + 0.72, (BED.z0 + BED.z1) / 2 + 1.0); soles.lookAt(c.pos[0], soles.position.y, c.pos[2]); }
    shoes.visible = false; shoes.position.set(BED.x0 + 0.05, BED.top + 0.62, (BED.z0 + BED.z1) / 2 + 0.55); shoes.scale.setScalar(1.15);
    blanket.visible = !fallen || (s === 's10' && t < FALL + 0.62); pillow.visible = !fallen || s === 's12';
    // bubbles
    const CLEAN = new URLSearchParams(location.search).get('clean');
    calM.visible = calB.visible = s !== 's01' && s !== 's09' && s !== 's10' && s !== 's12';
    bubSale.visible = false; if (bubSale.visible) { bubSale.position.set(GX + 0.42, F2 + 2.05, GZ + 0.35); bill(bubSale, c.pos); }
    bubMore.visible = false; if (bubMore.visible) { bubMore.position.set(GX + 0.35, F2 + 2.02, GZ + 0.4); bill(bubMore, c.pos); }
  };

  // ================= cast =================
  const LK = {
    // Gary: very short, stout, big beard, backwards cap, sweatpants, slippers (weird on purpose)
    gary: { skin: E.SKINS[1], hair: '#6a4a2a', style: 'short', top: '#d6493a', topKind: 'tee', pants: '#7a7f8a', shoes: '#3a6ab0', beard: '#6a4a2a', kid: true, stout: true },
    you: { skin: E.SKINS[3], hair: '#1e1512', style: 'curly', top: '#f2c14e', topKind: 'tee', pants: '#34425e', shoes: '#d81e2a' },
  };
  const actors = (t) => {
    const s = shotAt(t), A = [];
    // you, asleep in bed (card lying down: head on the pillow, to the right)
    if (s === 's02' || s === 's05' || s === 's06' || s === 's07' || s === 's08' || s === 's10' && t < FALL + 0.62) {
      const scared = s === 's08' && t > wd(8, 2) || s === 's10';
      A.push(actor({ id: 'you', look: LK.you, seed: 51, x: BED.x0 + 0.2, y: BED.top + 0.12, z: (BED.z0 + BED.z1) / 2 - 0.02, roll: -Math.PI / 2, blob: false, main: s === 's06' || s === 's08',
        pose: alive(t, 51, scared ? { expr: 'shock', L: 'hang', R: 'hang', blink: 0 } : { expr: 'neutral', blink: 1, L: 'hang', R: 'hang' }) }));
      if (!scared && (s === 's06' || s === 's07')) A.push(fxCard({ id: 'zzz', kind: 'zzz', args: [t], x: BED.x1 - 0.05, y: BED.top + 0.55, z: (BED.z0 + BED.z1) / 2 + 0.2, s: 0.22 }));
      if (scared && s === 's08') A.push(fxCard({ id: 'ex', kind: 'exclaim', args: [t], x: BED.x1 - 0.5, y: BED.top + 0.7, z: (BED.z0 + BED.z1) / 2 + 0.3, s: 0.2 }));
    }
    // Gary upstairs
    if (s === 's01' || s === 's02' || s === 's03' || s === 's04' || s === 's05' || s === 's09' || s === 's12') {
      let gp = { expr: 'grin', L: 'up', R: 'up', facing: 1, look: 0.3, talk: s === 's01' && t < we(1, 3) ? Math.abs(Math.sin(t * 15)) : 0 };
      let gx = GX, gz = GZ, gy = F2;
      if (s === 's02' || s === 's05' || s === 's07') gp = { expr: 'smug', L: 'hip', R: 'hip', facing: 1, look: 0.6 };
      if (s === 's03') gp = { expr: 'happy', L: 'point', R: 'hip', facing: 1, look: 0.7, k: t };
      if (s === 's04') gp = { expr: 'grin', L: 'wave', R: 'hip', facing: 1, look: 0.5, k: t * 1.4 };
      if (s === 's09') { const walking = t < T.s10 - 0.6, pushed = t > T.s10 - 0.2; gp = { expr: pushed ? 'smug' : 'whisper', L: pushed ? 'hang' : 'up', R: pushed ? 'hang' : 'up', facing: 1, look: 0.6, mode: walking ? 'walk' : 'stand', step: (t * 1.3) % 1, talk: t < we(9, 3) ? Math.abs(Math.sin(t * 12)) * 0.6 : 0 }; gx = garyX9(t); }
      if (s === 's12') { gp = { expr: 'grin', L: 'up', R: 'up', facing: 1, look: 0.6 }; gx = CX - 1.05; gz = CL.z1 + 0.15; }
      A.push(actor({ id: 'gary', look: LK.gary, seed: 61, x: gx, y: gy, z: gz, main: true, pose: alive(t, 61, gp) }));
      
    }
    if (s === 's10') A.push(actor({ id: 'gary', look: LK.gary, seed: 61, x: CL.x0 - 0.32, y: F2, z: GZ, main: true, edgeOk: true, pose: alive(t, 61, t < FALL + 0.1 ? { expr: 'smug', L: 'hang', R: 'hang', facing: 1, look: 0.6 } : { expr: 'shock', L: 'cheek', R: 'cheek', facing: 0, look: 0.3 }) }));
    if (s === 's10' && t > FALL + 0.5) { const q = ramp(t, FALL + 0.5, FALL + 1.2); if (q < 1) A.push(fxCard({ id: 'puff', kind: 'puff', args: [q], x: 0.7, y: 0.9, z: (BED.z0 + BED.z1) / 2 + 0.6, s: 1.2 })); }
    return A;
  };

  // ================= text =================
  const M_ = (a, cls = '') => `<span class="mid ${cls}">${a}</span>`, B_ = (a, cls = '', fs = 230) => `<span class="big ${cls}" style="font-size:${fs}px">${a}</span>`;
  const ui = (t) => {
    const s = shotAt(t), o = { capY: 1500 };
    if (s === 's02') { o.title = M_('EVERY') + M_('SATURDAY', 'y'); o.titleK = (t - T.s02 - wd(2, 3) + T.s02 + 0.15) / 0.3; if (t < wd(2, 3) - 0.15) delete o.title; }
    if (s === 's03') { o.title = M_('OPENED:') + B_('0', 'r', 200); o.titleK = (t - T.s03) / 0.3; }
    if (s === 's04') { const q = ramp(t, wd(4, 2) - 0.2, we(4, 3)); o.title = B_((300 + Math.round(q * 44) * 50).toLocaleString('en-US'), 'y', 210) + M_('ROLLS'); o.titleK = (t - T.s04) / 0.3; }
    if (s === 's05') { const q = ramp(t, T.s05, we(5, 1)); o.title = B_(Math.round(q * 660) + ' LB', 'y', 210); o.titleK = (t - T.s05) / 0.3; }
    if (s === 's07' && t > wd(7, 5) - 0.15) { o.title = M_('BUILT FOR') + B_('30', 'y', 200) + M_('LB / SQ FT'); o.titleK = (t - wd(7, 5) + 0.15) / 0.3; }
    if (s === 's08' && t > wd(8, 2) - 0.15) { o.title = M_('HIS CLOSET') + B_('33', 'r', 220); o.titleK = (t - wd(8, 2) + 0.15) / 0.3; }
    if (s === 's09') { o.title = M_('SATURDAY,') + M_('3 AM', 'y'); o.titleK = (t - T.s09) / 0.3; }
    if (s === 's11') { o.title = M_('EXTREMELY') + M_('SOFT', 'y'); o.titleK = (t - wd(11, 0) + 0.1) / 0.3; if (t < wd(11, 0) - 0.1) delete o.title; }
    if (s === 's12') { o.title = M_('NEXT SALE:') + M_('SATURDAY', 'y'); o.titleK = (t - T.s12) / 0.3; }
    if (s === 's01') { o.capY = 1520; o.bubble = { at: [GX + 0.1, F2 + 1.7, GZ], l1: 'TOILET PAPER!', l2: '48 ROLLS. ON SALE!', ink: '#c4501a', bg: '#fff2e0', fs: 54, w: 560, italic: true, dx: 60 }; }
    if (s === 's09' && t > st(9) + 0.02 && t < we(9, 3) + 0.4) o.bubble = { at: [garyX9(t), F2 + 1.7, GZ], l1: 'just one', l2: 'more pack...', ink: '#3a4a7a', bg: '#e8eeff', fs: 62, w: 440, italic: true, dx: -100 };
    return o;
  };
  const KEY = ['saturday', 'twenty-five', 'sixty', 'thirty', 'thirty-three', 'soft'];
  const SPEAKERS = { gary: '#7fe0ff' };
  return { shots, cam, dof, light, update, actors, ui, KEY, SPEAKERS };
}
