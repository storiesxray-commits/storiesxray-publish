// xr039-orange-car-everywhere (X-Ray Everyday, Brand Bible season 1 #7): the frequency illusion.
// Reality (Marco on Main Street: another orange hatchback just like his rolls past) -> flashback (Monday: the bow on the roof)
// -> "one on every single block" (the street, orange cars down every block) -> Break ("Freeze": time stops, scan line)
// -> X-Ray (Invisible Layers: the orange cars light up mint = they were already here; they drain into gray "background";
// a filter switch flips in his head; every orange car gets an amber bracket; the 100 gray cars stay dark, never counted)
// -> Reveal (time restarts, FREQUENCY ILLUSION, Arnold Zwicky 2005) -> Marco laughs -> loop: the same framing as frame 0,
// another orange hatchback arriving where the first one was.
// Facts: Zwicky (Language Log 2005, OED 2019); selective attention / attentional set (Most et al. 2001, Psychological Science).
// No Exi (owner 4/12/2026). Times come from the real ElevenLabs narration: st(i) = sentence i start, wd(i, j) = word j.

const F = new FontFace('Space Grotesk', 'url(../../assets/fonts/SpaceGrotesk-700.ttf)', { weight: '700' });
try { await F.load(); document.fonts.add(F); } catch (e) { console.warn('font', e); }
const css = document.createElement('style');
css.textContent = `
#title{font-family:'Space Grotesk',Inter,sans-serif;font-weight:700;letter-spacing:-1px;-webkit-text-stroke:15px #101820;paint-order:stroke fill;top:305px}
#title .mid{display:block} #title .y{color:#86E8DB} #title .w{color:#D7A968} #title .s{font-size:64px;letter-spacing:1px;-webkit-text-stroke:10px #101820;color:#F3F5F2}
#cap{font-weight:900;font-size:76px;letter-spacing:0;-webkit-text-stroke:12px #101820;paint-order:stroke fill;text-shadow:0 8px 18px rgba(16,24,32,.55)}
#cap .y{color:#86E8DB}
#scan{position:absolute;left:0;width:1080px;height:14px;background:linear-gradient(#86E8DB00,#86E8DB,#F3F5F2,#86E8DB,#86E8DB00);box-shadow:0 0 40px 12px rgba(134,232,219,.55);opacity:0;z-index:2}`;
document.head.appendChild(css);
const stage = document.getElementById('stage');
const scanEl = document.createElement('div'); scanEl.id = 'scan'; stage.insertBefore(scanEl, document.getElementById('title'));
const CLEAN = new URLSearchParams(location.search).get('clean');

export default function story(E, tm) {
  const { THREE, P, add, tbox, box, group, mat, glow, actor, fxCard, alive, camKeys, EASE, clamp, lerp } = E;
  const { st, wd, we, total } = tm;
  const ramp = (t, a, b) => clamp((t - a) / (b - a));
  const INK = '#101820', MINT = '#86E8DB', SOFT = '#F3F5F2', WARM = '#D7A968', ORANGE = '#ff7a1f';
  const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); return c; };
  const cyl = (r0, r1, h, n = 20) => new THREE.CylinderGeometry(r0, r1, h, n);
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };

  // ================= MAIN STREET (street along x; far side z < 0, near side z > 0; camera mostly on the near side) =================
  const ROAD = 3.3;
  const asph = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#4a4f55'; g.fillRect(0, 0, w, h); const r = P.rng(391);
    for (let i = 0; i < 3000; i++) { const v = 50 + r() * 60; g.fillStyle = `rgba(${v},${v + 4},${v + 8},${0.12 + r() * 0.12})`; g.fillRect(r() * w, r() * h, 2 + r() * 3, 2 + r() * 3); } });
  add(tbox(240, 0.1, ROAD * 2, 1), mat({ map: asph, rep: [48, 2] }), 0, -0.05, 0, E.scene, { cast: false });
  // dashed centre line (double yellow) and parking lines
  for (const dz of [-0.07, 0.07]) { const ln = add(new THREE.PlaneGeometry(240, 0.08), '#f2c230', 0, 0.004, dz, E.scene, { cast: false, noink: true }); ln.rotation.x = -Math.PI / 2; }
  const XW = [-13.7, 15.3], nearXW = (x, m) => XW.some((c) => Math.abs(x - c) < m);
  for (let x = -96; x < 98; x += 6.4) if (!nearXW(x, 1.6)) for (const sz of [-1, 1]) { const ln = add(new THREE.PlaneGeometry(0.1, 1.9), '#e9e6dc', x, 0.004, sz * 2.35, E.scene, { cast: false, noink: true }); ln.rotation.x = -Math.PI / 2; }
  // crosswalks every block (x = -16, +16): "every single block"
  for (const cx of XW) for (let z = -2.85; z <= 2.9; z += 0.71) { const s = add(new THREE.PlaneGeometry(1.4, 0.42), '#eeeae0', cx, 0.005, z, E.scene, { cast: false, noink: true }); s.rotation.x = -Math.PI / 2; }
  // sidewalks + curbs
  const walk = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#d6cfc1'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(90,80,70,.35)'; g.lineWidth = 3; g.strokeRect(1.5, 1.5, w - 3, h - 3);
    const r = P.rng(392); for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(120,110,95,${0.05 + r() * 0.08})`; g.fillRect(r() * w, r() * h, 2, 2); } });
  for (const sz of [-1, 1]) {
    add(tbox(240, 0.15, 4.2, 1), mat({ map: walk, rep: [120, 2] }), 0, 0.075, sz * (ROAD + 2.1), E.scene, { cast: false });
    add(tbox(240, 0.16, 0.14, 1), '#bdb5a6', 0, 0.08, sz * (ROAD + 0.07), E.scene, { cast: false });
  }
  add(tbox(240, 0.14, 8.6, 1), mat({ map: walk, rep: [120, 4] }), 0, 0.07, ROAD + 8.4, E.scene, { cast: false });   // paved plaza up to the near shop row
  add(tbox(160, 0.1, 160, 2), mat({ map: P.grass(393), rep: [40, 40] }), 0, -0.08, 0, E.scene, { cast: false });

  // storefront row (generic shop words only, no brands)
  const SHOPS = ['BAKERY', 'BOOKS', 'HARDWARE', 'CAFE', 'FLOWERS', 'BARBER', 'DINER', 'TOYS', 'PHARMACY', 'GROCERY', 'TAILOR', 'MUSIC'];
  const FAC = ['#8fb59a', '#efe2c4', '#7d9cc0', '#c46a4a', '#e8c9a0', '#9a8fb8', '#d9a27a', '#6f9a9a'];
  const awn = (c1, c2) => canvasTex(256, 64, (g, w, h) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? c1 : c2; g.fillRect(i * 32, 0, 32, h); } });
  const SIGNS = [];
  const shopRow = (zFront, face, seed) => { const r = P.rng(seed); let x = -100, i = 0;
    while (x < 100) { const w = 5 + Math.floor(r() * 3), h = 4.2 + r() * 2.6, col = FAC[(i + seed) % FAC.length], cx = x + w / 2, zc = zFront - face * 1.5;
      const g = group(cx, 0, zc, E.scene); if (face < 0) g.rotation.y = Math.PI;
      add(tbox(w - 0.08, h, 3, 1), col, 0, h / 2, 0, g);
      add(tbox(w + 0.1, 0.3, 3.2, 1), '#f3eee2', 0, h + 0.15, 0, g);                       // cornice
      add(box(w - 1.2, 1.7, 0.04), '#2c4152', 0, 1.35, 1.51, g, { cast: false, noink: true }); // shop window
      add(box(w - 1.2, 0.1, 0.08), '#f3eee2', 0, 2.24, 1.52, g, { cast: false });
      add(box(0.95, 2.1, 0.05), '#3a2a22', w / 2 - 0.9, 1.05, 1.52, g, { cast: false });
      const a = add(box(w - 0.9, 0.06, 1.0), mat({ map: awn(['#e86e4a', '#2f6f8a', '#4f8a6a', '#c0476a'][i % 4], '#f6efe0') }), 0, 2.62, 1.95, g); a.rotation.x = 0.32;
      const sg = SIGNS[SIGNS.length] = add(new THREE.PlaneGeometry(Math.min(3.4, w - 1.4), 0.62), new THREE.MeshBasicMaterial({ map: P.tex(P.sign(SHOPS[(i * 5 + seed) % SHOPS.length], { bg: '#f6efe0', fg: '#2a2230', font: '900 92px Inter, Arial Black, Arial', border: '#2a2230' })), fog: true }), 0, 3.25, 1.53, g, { cast: false, noink: true });
      for (let k = 0; k < Math.floor((w - 1) / 1.3); k++) for (let j = 0; j < (h > 5.6 ? 2 : 1); j++) add(box(0.7, 0.85, 0.04), '#cfe0e8', -w / 2 + 1.0 + k * 1.3, 4.2 + j * 1.15, 1.51, g, { cast: false });
      x += w; i++; } };
  shopRow(-(ROAD + 4.2), 1, 3901);
  shopRow(ROAD + 12.5, -1, 3902);
  { const r = P.rng(3990), ROOF = ['#b9b2a6', '#a59c90', '#c8c0b2', '#9aa3a8', '#b7a596', '#8f9a97'], WALL = ['#d8c9ae', '#b9c6c9', '#c9a98e', '#a9b8a6', '#d2b8a6', '#9fb0c4'];
    for (const side of [-1, 1]) for (let row = 0; row < 4; row++) { let x = -100 + r() * 4; const z0 = side < 0 ? -(ROAD + 7.6 + row * 8.5) : ROAD + 15.9 + row * 8.5;
      while (x < 100) { const w = 5 + r() * 5, d = 5 + r() * 2.5, h = 6 + row * 2.2 + r() * 7, i = Math.floor(r() * 6), g = group(x + w / 2, 0, z0 + side * d / 2, E.scene);
        add(tbox(w - 0.3, h, d, 1), WALL[i], 0, h / 2, 0, g); add(tbox(w - 0.1, 0.25, d + 0.2, 1), ROOF[i], 0, h + 0.12, 0, g, { cast: false });
        for (let k = 0; k < Math.floor(h / 1.6) - 1; k++) add(box(w - 1.4, 0.55, 0.04), '#cfdde4', 0, 1.6 + k * 1.6, -side * (d / 2 + 0.02), g, { cast: false, noink: true });
        x += w + 0.2 + r() * 0.8; } } }
  // trees + street lamps on the far sidewalk; a few on the near side, away from the hero spot
  const tree = (x, z, s = 1) => { const g = group(x, 0.15, z, E.scene); g.scale.setScalar(s); add(cyl(0.09, 0.13, 1.9, 8), '#6a4a2e', 0, 0.95, 0, g);
    const c = add(new THREE.SphereGeometry(0.95, 14, 10), '#5f9a4a', 0, 2.55, 0, g); c.scale.set(1, 0.92, 1); add(new THREE.SphereGeometry(0.6, 12, 8), '#6fae58', 0.45, 2.95, 0.2, g); };
  const slamp = (x, z) => { const g = group(x, 0.15, z, E.scene); add(cyl(0.05, 0.07, 3.6, 8), '#2f3a3a', 0, 1.8, 0, g); add(box(0.5, 0.12, 0.22), '#2f3a3a', 0.2, 3.6, 0, g); add(box(0.3, 0.05, 0.16), glow('#fff4d0', 1.1), 0.3, 3.53, 0, g, { noink: true, cast: false }); };
  for (let x = -55; x < 56; x += 8.5) { if (Math.abs(x) > 6) tree(x, -(ROAD + 1.3), 0.95 + ((x * 7) % 3) * 0.06); if (Math.abs(x + 4.2 - 1) > 4.5) slamp(x + 4.2, -(ROAD + 0.6)); }
  for (const x of [-26, 9.5]) tree(x, ROAD + 1.4, 1.0);
  for (const x of [-20]) slamp(x, ROAD + 0.55);   // near-side lamps kept out of the high s08 view

  // ================= THE CAR (generic hatchback, front toward local +x) =================
  const CARS = [], BODY = {}, xGlow = glow(MINT, 1.0), xDim = mat('#26323c'), xGray = mat('#a0a8b0'), xAmber = glow(ORANGE, 1.05), xGrayLit = glow('#a3abb3', 0.78);
  const bodyMat = (c) => (BODY[c] = BODY[c] || E.toon({ color: c }));
  const glassM = E.toon({ color: '#2c4152' }), darkM = mat('#2b2f35'), tyreM = mat('#22252a'), hubM = mat('#c9ccd2');
  const prof = new THREE.Shape([[-1.75, 0.84], [0.88, 0.84], [0.25, 1.42], [-1.56, 1.45]].map(([x, y]) => new THREE.Vector2(x, y)));
  const cabGeo = new THREE.ExtrudeGeometry(prof, { depth: 1.52, bevelEnabled: false }); cabGeo.translate(0, 0, -0.76);
  const winGeo = new THREE.ShapeGeometry(new THREE.Shape([[-1.5, 0.94], [0.66, 0.94], [0.2, 1.36], [-1.42, 1.38]].map(([x, y]) => new THREE.Vector2(x, y))));
  const glassDS = E.toon({ color: '#2c4152', side: THREE.DoubleSide });
  const buildCar = (o) => {
    const g = group(o.x, 0, o.z, E.scene); g.rotation.y = o.dir > 0 ? 0 : Math.PI; g.scale.z = 0.9; const bm = bodyMat(o.color), paint = [];
    paint.push(add(tbox(3.92, 0.6, 1.72, 1), bm, 0, 0.56, 0, g));
    paint.push(add(cabGeo, bm, 0, 0, 0, g));
    for (const sz of [-1, 1]) { const w = add(winGeo, glassDS, 0, 0, sz * 0.768, g, { cast: false }); w.userData.glass = 1;
      paint.push(add(box(0.09, 0.46, 1.56), bm, -0.42, 1.15, 0, g, { cast: false }));
      paint.push(add(box(0.14, 0.1, 0.18), bm, 0.62, 0.98, sz * 0.9, g, { cast: false }));
      for (const wx of [-1.25, 1.25]) { const ty = add(cyl(0.34, 0.34, 0.26, 18), tyreM, wx, 0.34, sz * 0.78, g); ty.rotation.x = Math.PI / 2; const hb = add(cyl(0.17, 0.17, 0.04, 14), hubM, wx, 0.34, sz * 0.92, g, { cast: false }); hb.rotation.x = Math.PI / 2; }
      add(box(0.04, 0.13, 0.34), glow('#fff6d8', 1.0), 1.965, 0.72, sz * 0.58, g, { cast: false, noink: true });
      add(box(0.04, 0.16, 0.3), glow('#d8322e', 0.95), -1.965, 0.74, sz * 0.6, g, { cast: false, noink: true }); }
    const ws = add(box(0.74, 0.02, 1.38), glassM, 0.57, 1.15, 0, g, { cast: false }); ws.rotation.z = -0.75; ws.position.x += 0.012; ws.position.y += 0.012;
    const rw = add(box(0.5, 0.02, 1.3), glassM, -1.67, 1.17, 0, g, { cast: false }); rw.rotation.z = 1.24; rw.position.x -= 0.014;
    for (const sx of [-1, 1]) add(tbox(0.13, 0.2, 1.76, 1), darkM, sx * 1.97, 0.36, 0, g);
    add(box(0.03, 0.13, 0.62), darkM, 1.96, 0.6, 0, g, { cast: false });
    add(box(3.5, 0.05, 1.735), darkM, 0, 0.42, 0, g, { cast: false });
    const car = { ...o, g, paint, mode: '' }; CARS.push(car); return car; };
  const setCar = (car, m) => { if (car.mode === m) return; car.mode = m;
    const M = m === 'grayLit' ? xGrayLit : m === 'glow' ? xGlow : m === 'dim' ? xDim : m === 'gray' ? xGray : m === 'amber' ? xAmber : bodyMat(car.color);
    for (const p of car.paint) p.material = M; };
  // parked cars: near curb (z = +2.4, facing +x) and far curb (z = -2.4, facing -x). orange = same model as Marco's
  const GR = ['#8a9097', '#c3c8cc', '#eef0ee', '#2f343b', '#2f4566', '#cdbb98', '#5d636b', '#a7adb3'];
  // no car within 3.4 m of a crosswalk (nothing parked on the stripes); the far-curb spots behind the hero framing stay gray
  const NEAR = [[-3.3, 'O'], [-10.0, 'O'], [5.0, 2], [-18.2, 'O'], [-24.6, 1], [11.4, 3], [-31.0, 4], [19.4, 5], [25.8, 'O'], [-37.4, 6], [32.2, 7], [38.6, 0], [45.0, 1], [51.4, 6], [-43.8, 0], [-50.2, 7], [57.8, 2], [64.2, 'O'], [70.6, 4], [-56.6, 3], [-63.0, 'O'], [-69.4, 5]];
  const FAR = [[2.4, 4], [-3.8, 1], [8.8, 5], [-9.8, 'O'], [-17.4, 3], [-24.0, 'O'], [21.8, 6], [-30.6, 2], [28.2, 'O'], [-37.0, 7], [34.6, 1], [41.0, 'O'], [47.4, 7], [53.8, 2], [-43.4, 1], [-49.8, 0], [60.2, 3], [66.6, 0], [-56.2, 'O'], [-62.6, 6]];
  const parked = [];
  NEAR.forEach(([x, c], i) => parked.push(buildCar({ id: 'n' + i, x, z: 2.5, dir: 1, color: c === 'O' ? ORANGE : GR[c], orange: c === 'O' })));
  FAR.forEach(([x, c], i) => parked.push(buildCar({ id: 'f' + i, x, z: -2.5, dir: -1, color: c === 'O' ? ORANGE : GR[c], orange: c === 'O' })));
  const MARCO_CAR = parked[0];
  // moving cars: O2 (far lane, frame 0) and O5 (far lane, the loop), a gray sedan in the near lane
  const O2 = buildCar({ id: 'm1', x: 5, z: -0.85, dir: -1, color: ORANGE, orange: true });
  const O5 = buildCar({ id: 'm2', x: 30, z: -0.85, dir: -1, color: ORANGE, orange: true });
  const G1 = buildCar({ id: 'm3', x: -30, z: 0.85, dir: 1, color: '#c3c8cc', orange: false });
  // the bow on Marco's roof (Monday)
  const bow = group(-3.45, 1.45, 2.5, E.scene); bow.rotation.y = -0.5; const BOWM = mat('#e2363c');
  add(box(0.18, 0.06, 1.56), BOWM, 0, 0.02, 0, bow, { cast: false }); add(box(2.0, 0.06, 0.18), BOWM, 0.1, 0.02, 0, bow, { cast: false });
  for (const s of [-1, 1]) { const lp = add(new THREE.TorusGeometry(0.26, 0.075, 8, 20), BOWM, s * 0.27, 0.3, 0, bow); lp.scale.set(1, 0.8, 1); lp.rotation.z = s * 0.45; }
  for (const s of [-1, 1]) { const tl = add(box(0.12, 0.34, 0.05), BOWM, s * 0.14, 0.12, 0.04, bow, { cast: false }); tl.rotation.z = s * 0.5; }
  add(new THREE.SphereGeometry(0.11, 12, 10), BOWM, 0, 0.3, 0, bow);

  // ================= shots =================
  const T = {}; for (let i = 1; i <= 12; i++) T['s' + String(i).padStart(2, '0')] = i === 1 ? 0 : st(i) + 0.03;
  const shots = Object.entries(T).map(([id, start]) => ({ id, start }));
  const shotAt = (t) => { let id = 's01'; for (const [k, v] of Object.entries(T)) if (t >= v) id = k; return id; };
  const FREEZE = wd(4, 0) + 0.08, UNFREEZE = T.s09 + 0.05;
  const frozen = (t) => t >= FREEZE && t < UNFREEZE;
  const tf = (t) => t < FREEZE ? t : t < UNFREEZE ? FREEZE : t - (UNFREEZE - FREEZE);   // world clock (stops during the freeze)
  const aim = (tg, Wd, yaw = 0, pitch = 8, fov = 36) => { const hf = 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 0.5625), d = Wd / (2 * Math.tan(hf / 2));
    const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180; return { pos: [tg[0] + Math.sin(y) * Math.cos(p) * d, tg[1] + Math.sin(p) * d, tg[2] + Math.cos(y) * Math.cos(p) * d], look: [...tg], fov }; };
  const k = (t, tg, Wd, yaw, pitch, fov, o = {}) => ({ t, ...aim(tg, Wd, yaw, pitch, fov), ...o });
  const M0 = { x: 0.95, z: 3.75 };                                    // Marco on the near sidewalk, his car right behind him
  const F0 = [k(0, [0.25, 2.1, 2.6], 3.5, 10, 2, 40), k(T.s02, [0.25, 2.1, 2.6], 3.25, 8, 2, 40)];
  const K = {
    s01: F0,
    s02: [k(T.s02, [-3.0, 2.3, 3.0], 4.0, -30, 4, 42), k(T.s03, [-2.9, 2.3, 3.0], 3.6, -24, 4, 42)],
    s03: [{ t: T.s03, pos: [-0.5, 2.6, 8.6], look: [-13, 1.7, 0.4], fov: 50 }, { t: T.s04, pos: [-1.0, 2.55, 8.5], look: [-13.5, 1.7, 0.4], fov: 47 }],
    s04: [k(T.s04, [-9, 0.6, -2.0], 12.5, 8, 54, 60), k(FREEZE, [-9, 0.6, -2.0], 12, 8, 56, 60), k(T.s05, [-9.2, 0.6, -2.0], 11.4, 5, 58, 60)],
    s05: [k(T.s05, [-11, 1.4, -2.4], 5.0, -27, 16, 48), k(T.s06, [-11.6, 1.4, -2.4], 4.6, -24, 16, 48)],
    s06: [k(T.s06, [M0.x, 2.0, M0.z], 1.5, 6, -9, 40), k(T.s07, [M0.x, 2.0, M0.z], 1.36, 2, -9, 40)],
    s07: [k(T.s07, [-9.5, 0.4, -0.6], 10.5, -8, 58, 44), k(T.s08, [-10, 0.4, -0.6], 9.8, -4, 60, 44)],
    s08: [{ t: T.s08, pos: [-1.5, 9.5, 7.5], look: [26, 0, -0.3], fov: 52 }, { t: T.s09, pos: [1.5, 9.0, 7.2], look: [29, 0, -0.3], fov: 50 }],
    s09: [k(T.s09, [-3.8, 2.0, 0.4], 6.2, 4, 3, 60), k(T.s10, [-3.4, 1.7, 1.6], 4.8, 6, 3, 60)],
    s10: [k(T.s10, [M0.x - 0.1, 1.85, M0.z - 0.4], 2.7, 8, 2, 42), k(T.s11, [M0.x - 0.1, 1.85, M0.z - 0.4], 2.45, 12, 2, 42)],
    s11: [k(T.s11, [M0.x + 0.05, 1.62, M0.z], 1.45, -10, 0, 40), k(T.s12, [M0.x + 0.05, 1.62, M0.z], 1.3, -14, 0, 40)],
    s12: [k(T.s12, [0.25, 2.1, 2.6], 3.1, 7, 2, 40), { ...F0[0], t: total }],
  };
  const shake = [{ t: FREEZE, a: 0.22 }];
  const cam = (t) => camKeys(K[shotAt(t)], t, { shake, hand: 0.004, creep: 0.02 });
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const dof = (t) => { const s = shotAt(t), c = cam(t); return { focus: dist(c.pos, K[s][0].look), cinf: ['s04', 's07', 's09'].includes(s) ? 0 : s === 's06' || s === 's11' ? 1.4 : 0.8 }; };

  // ================= light =================
  const DAY = { sky: '#eaf6f6', ground: '#8a8478', hemi: 1.12, sun: '#fff0d6', sunI: 1.65, az: 140, el: 36, fog: '#dcebea', fogNear: 30, fogFar: 130, skyTop: '#3f9fbe', skyHor: '#f4e9cf',
    sat: 1.1, vig: 0.2, card: '#fffaf2', gain: '#fff8ee', lift: '#030404', grain: 0.015, shadowExt: 16, lamps: {} };
  const MON = { ...DAY, sun: '#ffffff', sunI: 1.8, az: 70, el: 28, skyTop: '#6db7e0', skyHor: '#eef4f4', gain: '#f4fbff', sat: 1.04 };
  const XRAY = { sky: '#b9d4d8', ground: '#22323c', hemi: 0.95, sun: '#cfe8ff', sunI: 0.6, az: 140, el: 40, fog: '#101820', fogNear: 18, fogFar: 70, skyTop: '#0b1218', skyHor: '#1c2b35',
    sat: 0.9, vig: 0.46, card: '#d9ecec', gain: '#e8f6f4', lift: '#060c10', grain: 0.03, shadowExt: 16, lamps: {} };
  const REVEAL = { ...DAY, gain: '#fff4e4', sat: 1.16, vig: 0.18 };
  const light = (t) => { const s = shotAt(t); if (s === 's02') return MON; if (frozen(t)) return XRAY; if (s === 's09' || s === 's10' || s === 's11') return REVEAL; return DAY; };

  // ================= world animation =================
  const update = (t) => {
    const s = shotAt(t), w = tf(t);
    O2.g.position.x = -0.4 - 3.0 * w;
    O5.g.position.x = -0.4 + 3.0 * Math.max(0, total - t);
    O5.g.visible = s === 's12';
    G1.g.position.x = -40 + 3.0 * w; G1.g.visible = false;
    bow.visible = s === 's02';
    for (const m of SIGNS) m.material.color.set(frozen(t) ? '#3c4850' : '#ffffff');
    // car paint by beat (X-Ray Invisible Layers)
    const xr = frozen(t);
    for (const c of CARS) {
      let m = '';
      if (xr) {
        if (s === 's04') m = c.orange ? (t > wd(4, 1) - 0.1 ? 'glow' : '') : (t > FREEZE + 0.35 ? 'dim' : '');
        else if (s === 's05') m = c.orange ? (t > wd(5, 5) - 0.2 ? 'gray' : 'glow') : 'gray';
        else if (s === 's06') m = c.orange ? 'gray' : 'gray';
        else if (s === 's07') m = c.orange ? 'amber' : 'gray';
        else if (s === 's08') m = c.orange ? 'amber' : 'grayLit';
      }
      setCar(c, m);
    }
  };

  // ================= cast =================
  const LK = { marco: { skin: E.SKINS[3], hair: '#1e1512', style: 'curly', top: '#2f6f8a', topKind: 'hoodie', pants: '#33363f', shoes: '#f0ece4', moustache: true } };
  const actors = (t) => {
    const s = shotAt(t), A = [], tt = frozen(t) ? FREEZE : t;
    const marco = (x, z, pose, o = {}) => A.push(actor({ id: 'marco', look: LK.marco, seed: 39, x, y: 0.15, z, main: true, ...o, pose: alive(o.tl ?? t, 39, pose) }));
    if (s === 's01' || s === 's12') { const talk = s === 's01' ? t < we(1, 5) : t > wd(12, 0) && t < we(12, 5);
      marco(M0.x, M0.z, { expr: s === 's12' && t < wd(12, 1) ? 'sideeye' : 'shout', L: 'point', R: 'hip', facing: -1, look: -0.8, talk: talk && Math.floor(t * 9) % 2 === 0 }); }
    if (s === 's02') marco(-2.4, 4.05, { expr: 'grin', L: 'reach', R: 'up', facing: -1, look: -0.6 });
    if (s === 's03') { const talk = t > wd(3, 0) && t < we(3, 6); marco(-5.8, 6.2, { expr: 'shout', L: 'up', R: 'point', facing: -1, look: -1, talk: talk && Math.floor(t * 9) % 2 === 0 }); }
    if (s === 's06') marco(M0.x, M0.z, { expr: 'shock', L: 'point', R: 'hip', facing: -1, look: -0.8 }, { tl: tt });
    if (s === 's10') { const lg = t > wd(10, 0) - 0.4; marco(M0.x, M0.z, { expr: lg ? 'laugh' : 'smile', L: lg ? 'shrug' : 'hang', R: lg ? 'shrug' : 'hip', facing: 0, look: 0.3 }); }
    if (s === 's11') { const nod = t > wd(11, 1); marco(M0.x, M0.z, { expr: nod ? 'think' : 'sideeye', L: nod ? 'chin' : 'hang', R: 'hip', facing: 0, look: nod ? 0.5 : -0.4, headTilt: nod ? 4 : 0 }); }
    if (s === 's06' && t > wd(6, 2)) A.push(fxCard({ id: 'sp', kind: 'sparkle', args: [], x: M0.x + 0.42, y: 2.08, z: M0.z + 0.1, s: 0.22 }));
    return A;
  };

  // ================= 2D overlays anchored to world points =================
  const v3 = new THREE.Vector3(), camR = new THREE.Vector3();
  const projPx = (p) => { v3.set(...p).project(E.camera); return [(v3.x + 1) / 2 * 1080, (1 - v3.y) / 2 * 1920, v3.z]; };
  const OV = {};
  const ovShow = (key, cv, p, wM, o = {}) => { let el = OV[key]; if (!el) { el = document.createElement('img'); el.src = cv.toDataURL(); el.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;z-index:1;filter:drop-shadow(0 6px 6px rgba(16,24,32,.35))'; stage.insertBefore(el, document.getElementById('title')); OV[key] = el; }
    camR.setFromMatrixColumn(E.camera.matrixWorld, 0); const [px, py, pz] = projPx(p), [qx, qy] = projPx([p[0] + camR.x * wM, p[1] + camR.y * wM, p[2] + camR.z * wM]); const W = Math.hypot(qx - px, qy - py) * (o.s ?? 1);
    if (pz > 1) return; if (o.inside && (px - W / 2 < 24 || px + W / 2 > 1056 || py < 200 || py > 1700)) return; el.style.width = W + 'px'; el.style.transform = `translate(${px - W / 2}px, ${py - W * (cv.height / cv.width) / 2}px)`; el.style.opacity = o.alpha ?? 1; el.dataset.on = '1'; };
  // amber corner brackets (flagged)
  const BRK = canvasTex(400, 220, (g, w, h) => { g.strokeStyle = INK; g.lineWidth = 26; g.lineCap = 'round'; const L = 70, m = 18;
    const corners = () => { g.beginPath(); g.moveTo(m, m + L); g.lineTo(m, m); g.lineTo(m + L, m); g.moveTo(w - m - L, m); g.lineTo(w - m, m); g.lineTo(w - m, m + L);
      g.moveTo(m, h - m - L); g.lineTo(m, h - m); g.lineTo(m + L, h - m); g.moveTo(w - m - L, h - m); g.lineTo(w - m, h - m); g.lineTo(w - m, h - m - L); g.stroke(); };
    corners(); g.strokeStyle = WARM; g.lineWidth = 13; corners(); });
  // the filter switch in his head (off / on)
  const SW = (on) => canvasTex(560, 250, (g, w, h) => { g.lineWidth = 12; g.strokeStyle = INK; g.fillStyle = SOFT; rr(g, 8, 8, w - 16, h - 16, 60); g.fill(); g.stroke();
    g.fillStyle = INK; g.font = '700 66px "Space Grotesk", Inter'; g.textAlign = 'left'; g.fillText('FILTER', 40, 90);
    // tiny orange hatchback icon
    g.save(); g.translate(40, 120); g.fillStyle = on ? ORANGE : '#9aa0a6'; g.lineWidth = 7; g.beginPath(); g.moveTo(0, 60); g.lineTo(0, 34); g.lineTo(22, 30); g.lineTo(46, 6); g.lineTo(100, 6); g.lineTo(118, 30); g.lineTo(136, 34); g.lineTo(136, 60); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = '#2c4152'; g.beginPath(); g.moveTo(52, 14); g.lineTo(96, 14); g.lineTo(108, 30); g.lineTo(36, 30); g.closePath(); g.fill(); g.fillStyle = INK; for (const x of [28, 108]) { g.beginPath(); g.arc(x, 62, 15, 0, 7); g.fill(); } g.restore();
    // pill switch
    g.fillStyle = on ? MINT : '#5d636b'; rr(g, 300, 120, 220, 96, 48); g.fill(); g.stroke(); g.fillStyle = SOFT; g.beginPath(); g.arc(on ? 472 : 348, 168, 36, 0, 7); g.fill(); g.stroke();
    g.fillStyle = on ? '#1f6f64' : '#e9e6dc'; g.font = '700 50px "Space Grotesk", Inter'; g.fillText(on ? 'ON' : 'OFF', on ? 316 : 392, 186); });
  const SW0 = SW(false), SW1 = SW(true);
  const drawOv = (t) => { for (const el of Object.values(OV)) el.dataset.on = ''; const s = shotAt(t);
    if (!CLEAN && s === 's07') { const OR = CARS.filter((c) => c.orange && c.g.visible); const order = OR.map((c) => c).sort((a, b) => b.g.position.x - a.g.position.x);
      order.forEach((c, i) => { const a = wd(7, 1) - 0.1 + i * 0.16, pop = EASE.back(ramp(t, a, a + 0.25)); if (pop > 0) ovShow('b' + c.id, BRK, [c.g.position.x, 0.8, c.g.position.z], 4.6, { s: pop, inside: true }); }); }
    if (!CLEAN && s === 's06') { const on = t > wd(6, 2) + 0.05, pop = EASE.back(ramp(t, T.s06 + 0.1, T.s06 + 0.4)); if (pop > 0) ovShow(on ? 'sw1' : 'sw0', on ? SW1 : SW0, [M0.x - 0.12, 2.5, M0.z], 0.92, { s: pop * (on ? 1 + 0.08 * Math.max(0, 1 - (t - wd(6, 2)) / 0.25) : 1) }); }
    for (const el of Object.values(OV)) if (!el.dataset.on) el.style.opacity = 0; };

  // ================= text =================
  const M_ = (a, cls = '', fs = 120) => `<span class="mid ${cls}" style="font-size:${fs}px">${a}</span>`;
  const ui = (t) => {
    const s = shotAt(t), o = { capY: 1250, exterior: true };
    if (s === 's01') { o.title = M_('SAME CAR', '', 140) + M_('AS MINE?!', '', 140); o.titleK = 1; }
    if (s === 's02') { o.title = M_('DAY ONE', 'y', 140); o.titleK = (t - T.s02) / 0.3; }
    if (s === 's03' && t > wd(3, 4) - 0.1) { o.title = M_('NOT AGAIN!', '', 150); o.titleK = (t - wd(3, 4) + 0.1) / 0.3; }
    if (s === 's04') { if (t > FREEZE - 0.05 && t < wd(4, 1) - 0.1) { o.title = M_('PAUSE.', 'y', 150); o.titleK = (t - FREEZE + 0.05) / 0.3; }
      if (t >= wd(4, 1) - 0.1) { o.title = M_('SAME', '', 140) + M_('SPOTS', 'y', 150); o.titleK = (t - wd(4, 1) + 0.1) / 0.3; }
      o.flash = 0.45 * Math.max(0, 1 - (t - FREEZE) / 0.35) * (t > FREEZE ? 1 : 0); o.flashCol = MINT; }
    if (s === 's05' && t > wd(5, 5) - 0.2) { o.title = M_('TUNED', '', 140) + M_('OUT', 'y', 150); o.titleK = (t - wd(5, 5) + 0.2) / 0.3; }
    if (s === 's07' && t > wd(7, 5) - 0.2) { o.title = M_('SPOTTED', '', 150); o.titleK = (t - wd(7, 5) + 0.2) / 0.3; }
    if (s === 's08') { if (t > wd(8, 3) + 0.2) o.title = M_('IGNORED', 'y', 150); o.titleK = (t - T.s08) / 0.3; }
    if (s === 's09' && t > wd(9, 6) - 0.15) { o.title = M_('FREQUENCY', 'y', 128) + M_('ILLUSION', 'y', 150) + '<span class="mid s" style="font-size:64px;margin-top:22px">NAMED IN 2005</span>'; o.titleK = (t - wd(9, 6) + 0.15) / 0.3; if (t < we(9, 7) + 0.3) o.noCap = true; }
    if (s === 's11' && t > wd(11, 3) - 0.1) { o.title = M_('EYES', '', 140) + M_('OPEN', 'y', 150); o.titleK = (t - wd(11, 3) + 0.1) / 0.3; }
    if (s === 's12' && t > wd(12, 3) - 0.1) { o.title = M_('AGAIN.', '', 150); o.titleK = (t - wd(12, 3) + 0.1) / 0.3; }
    if (s === 's11') o.capY = 1330;
    if (s === 's06') o.capY = 1450;
    if (['s01', 's02', 's03', 's07', 's10', 's12'].includes(s)) o.capY = 1420;
    // scan line on the freeze (top -> bottom) and on the restart (bottom -> top)
    const q = s === 's04' && t > FREEZE - 0.05 ? ramp(t, FREEZE - 0.05, FREEZE + 0.5) : s === 's09' ? 1 - ramp(t, T.s09 - 0.02, T.s09 + 0.5) : -1;
    scanEl.style.opacity = !CLEAN && q > 0 && q < 1 ? 1 : 0; scanEl.style.top = (q * 1920 - 7) + 'px';
    drawOv(t);
    return o;
  };
  const KEY = ['orange', 'hatchback', 'monday', 'freeze', 'week', 'background', 'filter', 'gray', 'counted', 'attention'];
  return { shots, cam, dof, light, update, actors, ui, KEY, SPEAKERS: { marco: '#9FD4FF' } };
}
