// xr043-lane-switch (X-Ray Everyday, Brand Bible season 1 #6): you switched lanes, yours stopped.
// Reality (afternoon freeway, low sun: Dale's blue convertible swings into the right lane, blinker on, and rolls to a stop;
// "Third lane switch. Third time it stopped.") -> his old lane takes off (cars and the yellow minivan with a mattress on
// the roof whoosh past) -> Break ("Oh, come ON!", shake, X-ray scan) -> X-Ray (Time Compression, drone over the graphite
// freeway: when you pass, three cars stream behind you in a blink, mint 1-2-3; when they pass you, one amber car creeps
// alongside forever) -> "Same number of cars?" -> the chart builds: 3 = 3 cars, short mint bar vs long amber bar, while an
// attention cone shows the car ahead staying in his face -> the study (Toronto 1999: driving students watch a highway
// video; the next lane was actually slower; 7 of 10 hands go up: 70%) -> Reveal (back on the freeway: "So I switched for
// nothing." / "Worse. That minivan you passed? Back in front." The minivan merges in front of him; his blinker goes on
// again = loop to frame 0).
// Facts: Redelmeier & Tibshirani, Nature 401:35 (1999) and CHANCE 13(3):8-14 (2000): videotape filmed from a car, the next
// lane was actually slightly slower, 70% of 120 driving students judged it faster (65% would have switched); simulation:
// equal numbers of passes, but more seconds spent being overtaken than overtaking (43 vs 33 one-second epochs), because
// cars bunch up when slow and spread out when fast; drivers look ahead, so the cars they pass vanish from view.
// No Exi (owner 4/12/2026). Voices: narrator xr7 + Dale xr4. Times come from the real ElevenLabs narration.
import { props, room, TABLE_H, designY } from '../../engine/cartoon/sets.js';

const F = new FontFace('Space Grotesk', 'url(../../assets/fonts/SpaceGrotesk-700.ttf)', { weight: '700' });
try { await F.load(); document.fonts.add(F); } catch (e) { console.warn('font', e); }
const css = document.createElement('style');
css.textContent = `
#title{font-family:'Space Grotesk',Inter,sans-serif;font-weight:700;letter-spacing:-1px;-webkit-text-stroke:15px #101820;paint-order:stroke fill;top:300px}
#title .mid{display:block} #title .y{color:#86E8DB} #title .w{color:#D7A968} #title .s{font-size:60px;letter-spacing:1px;-webkit-text-stroke:10px #101820;color:#F3F5F2}
#cap{text-transform:none;font-weight:900;font-size:74px;letter-spacing:0;-webkit-text-stroke:12px #101820;paint-order:stroke fill;text-shadow:0 8px 18px rgba(16,24,32,.55)}
#cap .y{color:#86E8DB}
#chart{position:absolute;left:110px;top:330px;width:860px;height:430px;z-index:2;opacity:0;pointer-events:none}
#scan{position:absolute;left:0;width:1080px;height:14px;background:linear-gradient(#86E8DB00,#86E8DB,#F3F5F2,#86E8DB,#86E8DB00);box-shadow:0 0 40px 12px rgba(134,232,219,.55);opacity:0;z-index:2}`;
document.head.appendChild(css);
const stage = document.getElementById('stage');
const mk = (id, tag = 'div') => { const el = document.createElement(tag); el.id = id; stage.insertBefore(el, document.getElementById('title')); return el; };
const scanEl = mk('scan'), chartEl = mk('chart', 'canvas'); chartEl.width = 860; chartEl.height = 430;
const CLEAN = new URLSearchParams(location.search).get('clean');

export default function story(E, tm) {
  const { THREE, P, add, tbox, box, group, mat, glow, lamp, actor, fxCard, alive, camKeys, EASE, clamp, lerp } = E;
  const { st, wd, we, total } = tm;
  const X = props(E);
  const ramp = (t, a, b) => clamp((t - a) / (b - a));
  const sm = (t, a, b) => EASE.smooth(ramp(t, a, b));
  const INK = '#101820', MINT = '#86E8DB', SOFT = '#F3F5F2', WARM = '#D7A968';
  const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); return c; };
  const cyl = (r0, r1, h, n = 20) => new THREE.CylinderGeometry(r0, r1, h, n);
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };

  // ================= THE FREEWAY (traffic along +x; our two lanes z = -1.8 (left, "old") and z = +1.8 (right, "new")) =================
  const LZ = -1.8, RZ = 1.8, LEN = 900;
  const asph = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#585d63'; g.fillRect(0, 0, w, h); const r = P.rng(4391);
    for (let i = 0; i < 3200; i++) { const v = 60 + r() * 60; g.fillStyle = `rgba(${v},${v + 3},${v + 7},${0.12 + r() * 0.12})`; g.fillRect(r() * w, r() * h, 2 + r() * 3, 2 + r() * 3); }
    g.fillStyle = 'rgba(30,32,36,.18)'; for (let i = 0; i < 6; i++) g.fillRect(0, 60 + i * 80, w, 10); });
  add(tbox(LEN, 0.1, 7.4, 1), mat({ map: asph, rep: [180, 2] }), 0, -0.05, 0, E.scene, { cast: false });                    // our carriageway
  add(tbox(LEN, 0.1, 3.0, 1), mat({ map: asph, rep: [180, 1], color: '#c9c9c9' }), 0, -0.048, 5.2, E.scene, { cast: false }); // right shoulder
  add(tbox(LEN, 0.1, 7.4, 1), mat({ map: asph, rep: [180, 2] }), 0, -0.05, -9.2, E.scene, { cast: false });                 // other direction
  const line = (z, col, w = 0.13) => { const ln = add(new THREE.PlaneGeometry(LEN, w), col, 0, 0.004, z, E.scene, { cast: false, noink: true }); ln.rotation.x = -Math.PI / 2; };
  line(3.62, '#eeeae0'); line(-3.62, '#f2c230'); line(-5.48, '#f2c230'); line(-12.9, '#eeeae0');
  for (let x = -LEN / 2; x < LEN / 2; x += 12) for (const z of [0, -9.2]) { const d = add(new THREE.PlaneGeometry(3.0, 0.13), '#eeeae0', x, 0.005, z, E.scene, { cast: false, noink: true }); d.rotation.x = -Math.PI / 2; }
  // jersey barrier in the median
  const jers = add(tbox(LEN, 0.82, 0.55, 1), '#cfcac0', 0, 0.41, -4.55, E.scene); add(tbox(LEN, 0.2, 0.8, 1), '#bdb7ab', 0, 0.1, -4.55, E.scene, { cast: false });
  // grass verge, slope and the sound wall on the right; trees behind it
  add(tbox(LEN, 0.1, 5.0, 2), mat({ map: P.grass(4393), rep: [200, 2] }), 0, -0.06, 9.2, E.scene, { cast: false });
  const wallTex = canvasTex(512, 256, (g, w, h) => { g.fillStyle = '#c8b9a0'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(80,66,50,.35)'; g.lineWidth = 6;
    for (let x = 0; x <= w; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 32; y < h; y += 48) { g.globalAlpha = .25; g.fillStyle = '#7d6a52'; g.fillRect(0, y, w, 4); g.globalAlpha = 1; } });
  add(tbox(LEN, 3.6, 0.4, 1), mat({ map: wallTex, rep: [220, 1] }), 0, 1.8, 11.9, E.scene);
  add(tbox(LEN, 0.2, 0.5, 1), '#a89a84', 0, 3.7, 11.9, E.scene, { cast: false });
  add(tbox(LEN * 1.4, 0.1, 400, 2), mat({ map: P.grass(4394), rep: [120, 60] }), 0, -0.09, 0, E.scene, { cast: false });
  const tree = (x, z, s = 1, c = '#5f9a4a') => { const g = group(x, 0, z, E.scene); g.scale.setScalar(s); add(cyl(0.12, 0.17, 2.4, 8), '#6a4a2e', 0, 1.2, 0, g);
    const a = add(new THREE.SphereGeometry(1.25, 14, 10), c, 0, 3.2, 0, g); a.scale.set(1, 0.95, 1); add(new THREE.SphereGeometry(0.8, 12, 8), '#6fae58', 0.55, 3.75, 0.25, g); };
  { const r = P.rng(4395); for (let x = -LEN / 2; x < LEN / 2; x += 7 + r() * 6) { tree(x, 14.5 + r() * 3, 1.1 + r() * 0.5, r() > 0.5 ? '#5f9a4a' : '#4f8a44'); if (r() > 0.35) tree(x + 3, -15.5 - r() * 6, 1.0 + r() * 0.6, r() > 0.5 ? '#6aa04e' : '#4f8a44'); } }
  for (const [x, z, s] of [[-120, -70, 26], [-30, -85, 32], [70, -75, 24], [170, -90, 34], [260, -70, 22], [-220, -80, 28], [360, -85, 30]]) { const hl = add(new THREE.SphereGeometry(s, 18, 10), '#8db07a', x, -s * 0.62, z, E.scene, { cast: false, noink: true }); hl.scale.set(1.8, 1, 0.7); }
  // light poles in the median + overhead sign gantries (generic exit signs, no brands)
  for (let x = -LEN / 2 + 10; x < LEN / 2; x += 38) { const g = group(x, 0.82, -4.55, E.scene); add(cyl(0.07, 0.1, 8.2, 8), '#8d959b', 0, 4.1, 0, g);
    for (const s of [-1, 1]) { add(box(0.12, 0.1, 2.0), '#8d959b', 0, 8.1, s * 1.0, g, { cast: false }); add(box(0.5, 0.12, 0.3), '#8d959b', 0, 8.05, s * 2.0, g, { cast: false }); } }
  const gantry = (x, text, sub) => { const g = group(x, 0, 0, E.scene); for (const z of [-4.4, 4.6]) add(box(0.3, 7.0, 0.3), '#8d959b', 0, 3.5, z, g);
    add(box(0.35, 0.35, 9.4), '#8d959b', 0, 6.7, 0.1, g); add(box(0.35, 0.2, 9.4), '#8d959b', 0, 5.6, 0.1, g);
    const sg = add(new THREE.PlaneGeometry(4.6, 2.1), new THREE.MeshBasicMaterial({ map: P.tex(P.sign(text, { w: 560, h: 256, bg: '#1f6b46', fg: '#f3f5f2', font: '800 92px Inter, Arial', border: '#f3f5f2', sub })), fog: true, side: THREE.DoubleSide }), -0.2, 6.15, 1.2, g, { cast: false, noink: true }); sg.rotation.y = -Math.PI / 2;
    add(box(0.1, 2.2, 4.7), '#1f3a2c', -0.12, 6.15, 1.2, g, { cast: false }); };
  gantry(60, 'EXIT 14', 'Maple Ave  1 MILE'); gantry(-140, 'EXIT 13', 'Lake Rd  ½ MILE'); gantry(230, 'EXIT 15', 'Hill St  2 MILES');
  { const g = group(36, 0, 6.2, E.scene); add(cyl(0.05, 0.05, 2.4, 8), '#8d959b', 0, 1.2, 0, g);
    const sp = add(new THREE.PlaneGeometry(0.9, 1.15), new THREE.MeshBasicMaterial({ map: P.tex(canvasTex(300, 384, (q, w, h) => { q.fillStyle = '#f6f4ee'; q.fillRect(0, 0, w, h); q.strokeStyle = '#111'; q.lineWidth = 12; q.strokeRect(14, 14, w - 28, h - 28);
      q.fillStyle = '#111'; q.textAlign = 'center'; q.font = '800 50px Inter, Arial'; q.fillText('SPEED', w / 2, 92); q.fillText('LIMIT', w / 2, 148); q.font = '900 150px Inter, Arial'; q.fillText('55', w / 2, 310); })), side: THREE.DoubleSide }), 0, 2.2, 0, g, { cast: false, noink: true }); sp.rotation.y = -Math.PI / 2 + 0.5; }

  // ================= CARS (front toward local +x) =================
  const CARS = [], BODY = {};
  const bodyMat = (c) => (BODY[c] = BODY[c] || E.toon({ color: c }));
  const glassM = E.toon({ color: '#2c4152' }), glassDS = E.toon({ color: '#2c4152', side: THREE.DoubleSide }), darkM = mat('#2b2f35'), tyreM = mat('#22252a'), hubM = mat('#c9ccd2');
  const xAmber = glow('#f0b24a', 1.0), xMint = glow(MINT, 0.95), xDim = mat('#2a3640'), xGray = mat('#9aa3ab');
  const tailOn = glow('#ff3b2e', 1.6), tailOff = glow('#b8322e', 0.75), blinkOn = glow('#ffb12e', 1.7), blinkOff = mat('#8a6a3a');
  const PROF = { hatch: [[-1.75, 0.84], [0.88, 0.84], [0.25, 1.42], [-1.56, 1.45]], sedan: [[-1.3, 0.84], [0.85, 0.84], [0.25, 1.38], [-0.95, 1.4]],
    suv: [[-2.0, 0.98], [1.0, 0.98], [0.55, 1.72], [-1.95, 1.75]], van: [[-2.3, 0.92], [1.15, 0.92], [0.45, 1.78], [-2.25, 1.8]] };
  const LENS = { hatch: 3.92, sedan: 4.4, suv: 4.4, van: 4.9, conv: 4.3 };
  const shape = (pts) => new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
  const inset = (pts, k = 0.84, dy = 0.03) => { const cx = pts.reduce((a, p) => a + p[0], 0) / pts.length, cy = pts.reduce((a, p) => a + p[1], 0) / pts.length; return pts.map(([x, y]) => [cx + (x - cx) * k, cy + (y - cy) * k + dy]); };
  const mattTex = canvasTex(256, 128, (g, w, h) => { g.fillStyle = '#f6f2ea'; g.fillRect(0, 0, w, h); g.fillStyle = '#7fa6d9'; for (let x = 8; x < w; x += 28) g.fillRect(x, 0, 10, h); g.strokeStyle = 'rgba(60,70,90,.35)'; g.lineWidth = 3; for (let y = 20; y < h; y += 26) for (let x = 14; x < w; x += 26) { g.beginPath(); g.arc(x, y, 3, 0, 7); g.stroke(); } });
  const buildCar = (o) => {
    const kind = o.kind || 'hatch', L = LENS[kind], g = group(o.x, 0, o.z, E.scene); g.rotation.y = o.dir > 0 ? 0 : Math.PI; const inner = group(0, 0, 0, g); inner.scale.z = 0.92;
    const bm = bodyMat(o.color), paint = [], tails = [], blinkL = [], blinkR = [];
    const baseH = kind === 'suv' ? 0.72 : kind === 'van' ? 0.66 : 0.6, baseY = kind === 'suv' ? 0.66 : 0.56;
    paint.push(add(tbox(L, baseH, 1.76, 1), bm, 0, baseY, 0, inner));
    if (kind !== 'conv') {
      const geo = new THREE.ExtrudeGeometry(shape(PROF[kind]), { depth: 1.56, bevelEnabled: false }); geo.translate(0, 0, -0.78); paint.push(add(geo, bm, 0, 0, 0, inner));
      const wg = new THREE.ShapeGeometry(shape(inset(PROF[kind])));
      for (const sz of [-1, 1]) { add(wg, glassDS, 0, 0, sz * 0.786, inner, { cast: false }); }
      const p = PROF[kind], fx0 = (p[1][0] + p[2][0]) / 2, fy0 = (p[1][1] + p[2][1]) / 2, ang = Math.atan2(p[2][1] - p[1][1], p[2][0] - p[1][0]), fl = Math.hypot(p[2][1] - p[1][1], p[2][0] - p[1][0]);
      const ws = add(box(fl * 0.9, 0.02, 1.42), glassM, fx0 + 0.012, fy0 + 0.012, 0, inner, { cast: false }); ws.rotation.z = ang;
      const bx0 = (p[3][0] + p[0][0]) / 2, by0 = (p[3][1] + p[0][1]) / 2, ang2 = Math.atan2(p[3][1] - p[0][1], p[3][0] - p[0][0]), bl = Math.hypot(p[3][1] - p[0][1], p[3][0] - p[0][0]);
      const rw = add(box(bl * 0.8, 0.02, 1.32), glassM, bx0 - 0.014, by0, 0, inner, { cast: false }); rw.rotation.z = ang2;
      if (kind === 'van') { const mt = add(tbox(2.5, 0.26, 1.5, 1), mat({ map: mattTex, rep: [1, 1] }), -0.7, 1.95, 0, inner); mt.rotation.z = 0.02; paint.push(null);
        for (const sx of [-1.3, -0.1]) add(box(0.08, 0.3, 1.56), '#c0392b', sx, 1.95, 0, inner, { cast: false }); }
    } else {
      // convertible: open cockpit, low windshield (see-through), two seats, a steering wheel
      add(tbox(L - 0.4, 0.06, 1.5, 1), '#3a2f2a', -0.2, 0.87, 0, inner, { cast: false });
      for (const sz of [-0.42, 0.42]) { add(tbox(0.55, 0.3, 0.56, 1), '#c9a27a', -0.35, 0.92, sz, inner); add(tbox(0.14, 0.5, 0.52, 1), '#c9a27a', -0.66, 1.15, sz, inner); }
      paint.push(add(tbox(1.1, 0.2, 1.7, 1), bm, -1.55, 0.95, 0, inner));                // rear deck
      paint.push(add(tbox(0.7, 0.18, 1.72, 1), bm, 0.95, 0.92, 0, inner));               // dashboard cowl
      for (const sz of [-0.77, 0.77]) { const pl = add(box(0.05, 0.26, 0.05), darkM, 0.66, 1.08, sz, inner, { cast: false }); pl.rotation.z = -0.6; }
      add(box(0.05, 0.04, 1.56), darkM, 0.6, 1.17, 0, inner, { cast: false });
      const wh = add(new THREE.TorusGeometry(0.17, 0.03, 8, 22), darkM, 0.32, 1.08, -0.42, inner, { cast: false }); wh.rotation.y = Math.PI / 2; wh.rotation.x = 0.0; wh.rotateY(0); wh.rotation.z = 0;
      wh.rotation.set(0, Math.PI / 2, 0); wh.rotateX(0.5);
    }
    for (const sz of [-1, 1]) {
      for (const wx of [-L * 0.32, L * 0.32]) { const ty = add(cyl(0.35, 0.35, 0.26, 18), tyreM, wx, 0.35, sz * 0.8, inner); ty.rotation.x = Math.PI / 2; const hb = add(cyl(0.17, 0.17, 0.04, 14), hubM, wx, 0.35, sz * 0.94, inner, { cast: false }); hb.rotation.x = Math.PI / 2; }
      add(box(0.04, 0.13, 0.34), glow('#fff6d8', 1.0), L / 2 + 0.015, 0.74, sz * 0.58, inner, { cast: false, noink: true });
      tails.push(add(box(0.04, 0.17, 0.3), tailOff, -L / 2 - 0.015, 0.76, sz * 0.6, inner, { cast: false, noink: true }));
      const bl = [add(box(0.05, 0.09, 0.14), blinkOff, -L / 2 - 0.02, 0.93, sz * 0.72, inner, { cast: false, noink: true }), add(box(0.05, 0.08, 0.14), blinkOff, L / 2 + 0.02, 0.62, sz * 0.74, inner, { cast: false, noink: true })];
      (sz < 0 ? blinkL : blinkR).push(...bl);
    }
    for (const sx of [-1, 1]) add(tbox(0.14, 0.22, 1.8, 1), darkM, sx * (L / 2 + 0.04), 0.37, 0, inner);
    add(box(L - 0.4, 0.05, 1.775), darkM, 0, 0.43, 0, inner, { cast: false });
    const car = { ...o, kind, L, g, paint: paint.filter(Boolean), tails, blinkL, blinkR, mode: '', brake: null, bl: '' }; CARS.push(car); return car; };
  const setCar = (car, m) => { if (car.mode === m) return; car.mode = m;
    const M = m === 'amber' ? xAmber : m === 'mint' ? xMint : m === 'dim' ? xDim : m === 'gray' ? xGray : bodyMat(car.color); for (const p of car.paint) p.material = M; };
  const setBrake = (car, on) => { if (car.brake === on) return; car.brake = on; for (const p of car.tails) p.material = on ? tailOn : tailOff; };
  const setBlink = (car, side, on) => { const key = side + (on ? 1 : 0); if (car.bl === key) return; car.bl = key;
    for (const p of car.blinkL) p.material = side === 'L' && on ? blinkOn : blinkOff; for (const p of car.blinkR) p.material = side === 'R' && on ? blinkOn : blinkOff; };
  const place = (car, x, z, yaw = 0) => { car.g.position.set(x, 0, z); car.g.rotation.y = (car.dir > 0 ? 0 : Math.PI) + yaw; car.g.visible = true; };

  const GR = ['#8a9097', '#c3c8cc', '#eef0ee', '#2f343b', '#2f4566', '#cdbb98', '#5d636b', '#a7adb3', '#6f8a7a', '#8a3b3b'];
  const KINDS = ['sedan', 'hatch', 'suv', 'sedan', 'suv', 'hatch', 'sedan', 'suv', 'hatch', 'sedan'];
  const DALE = buildCar({ id: 'dale', x: 0, z: RZ, dir: 1, color: '#2f63d6', kind: 'conv' });
  const VAN = buildCar({ id: 'van', x: -6, z: LZ, dir: 1, color: '#f2c230', kind: 'van' });
  const LCARS = []; for (let i = 0; i < 14; i++) LCARS.push(buildCar({ id: 'L' + i, x: 0, z: LZ, dir: 1, color: GR[(i * 3) % GR.length], kind: KINDS[i % KINDS.length] }));
  const RCARS = []; for (let i = 0; i < 6; i++) RCARS.push(buildCar({ id: 'R' + i, x: 0, z: RZ, dir: 1, color: GR[(i * 7 + 2) % GR.length], kind: KINDS[(i + 3) % KINDS.length] }));
  const OCARS = []; for (let i = 0; i < 10; i++) OCARS.push(buildCar({ id: 'O' + i, x: 0, z: i % 2 ? -7.4 : -11.0, dir: -1, color: GR[(i * 5 + 1) % GR.length], kind: KINDS[(i + 5) % KINDS.length] }));

  // ================= TORONTO, 1999: a driving-school classroom (x = -700, far from the freeway) =================
  const CX = -700, CZ = 0;
  room(E, E.scene, CX, CZ, { w: 9, d: 8, h: 3.1, floor: mat({ map: P.planks(4301), rep: [5, 4], color: '#b98d62' }), wallTop: mat({ map: P.plaster(4302, 30), color: '#e8dcc0', rep: [3, 1] }), wainH: 1.0, wallLow: mat('#7f9a8a'), ceil: '#efe8da', front: true });
  const SCR = canvasTex(640, 360, () => {}), scrT = new THREE.CanvasTexture(SCR); scrT.colorSpace = THREE.SRGBColorSpace;
  add(tbox(3.7, 2.15, 0.06, 1), '#2a2a2e', CX, 1.85, CZ - 3.9, E.scene);
  add(new THREE.PlaneGeometry(3.5, 1.97), new THREE.MeshBasicMaterial({ map: scrT, fog: false }), CX, 1.85, CZ - 3.86, E.scene, { cast: false, noink: true });
  add(new THREE.PlaneGeometry(2.6, 0.5), new THREE.MeshBasicMaterial({ map: P.tex(P.sign('DRIVER ED', { w: 512, h: 100, bg: '#f3eee2', fg: '#2a2230', font: '900 70px Inter, Arial', border: '#2a2230' })), fog: false }), CX - 3.0, 2.55, CZ - 3.92, E.scene, { cast: false, noink: true });
  X.wallClock && X.wallClock(E.scene, CX + 3.0, 2.45, CZ - 3.92);
  for (const [px, py, c1] of [[CX - 4.45, 1.9, '#d9a27a'], [CX + 4.45, 1.9, '#8fb59a']]) { const pst = add(box(0.04, 0.9, 0.7), c1, px, py, CZ - 1.5, E.scene, { cast: false }); }
  { const pr = group(CX, 2.85, CZ + 1.2, E.scene); add(tbox(0.4, 0.18, 0.35, 1), '#3a3a40', 0, 0, 0, pr); add(cyl(0.02, 0.02, 0.25, 6), '#3a3a40', 0, 0.2, 0, pr); }
  lamp(CX - 2, 2.8, CZ - 1, '#fff2d8', 1.6, 9, 'class'); lamp(CX + 2, 2.8, CZ + 1.5, '#fff2d8', 1.4, 9, 'class'); lamp(CX, 2.0, CZ - 3.2, '#bfe0ff', 0.8, 5, 'class');
  const STU = []; const ROWZ = [CZ - 0.4, CZ + 1.6];
  const SLOOK = [
    { skin: E.SKINS[1], hair: '#c7642e', style: 'pony', top: '#c0476a', topKind: 'hoodie', pants: '#34425e', shoes: '#f0ece4' },
    { skin: E.SKINS[4], hair: '#1e1512', style: 'short', top: '#4f7fb8', topKind: 'tee', pants: '#3b3f52', shoes: '#3a2a22' },
    { skin: E.SKINS[0], hair: '#e0c068', style: 'bob', top: '#5d8a3a', topKind: 'sweater', pants: '#4a4030', shoes: '#3a2a22', glasses: '#2a2a30' },
    { skin: E.SKINS[3], hair: '#2a1c16', style: 'curly', top: '#e0a63a', topKind: 'shirt', pants: '#2e3446', shoes: '#4a2f22' },
    { skin: E.SKINS[2], hair: '#4a2e1e', style: 'spiky', top: '#8a5ab0', topKind: 'hoodie', pants: '#33363f', shoes: '#f0ece4' },
    { skin: E.SKINS[5], hair: '#1e1512', style: 'bun', top: '#2f8f8a', topKind: 'blouse', pants: '#34425e', shoes: '#3a2a22' },
    { skin: E.SKINS[1], hair: '#7a4a2a', style: 'side', top: '#d6573c', topKind: 'polo', pants: '#3b3f52', shoes: '#3a2a22' },
    { skin: E.SKINS[3], hair: '#1e1512', style: 'long', top: '#f0e3c0', topKind: 'cardigan', pants: '#4a4030', shoes: '#4a2f22' },
    { skin: E.SKINS[0], hair: '#b0623a', style: 'curly', top: '#3f6f9a', topKind: 'tee', pants: '#2e3446', shoes: '#f0ece4' },
    { skin: E.SKINS[4], hair: '#2a1c16', style: 'short', top: '#9a8f3a', topKind: 'sweater', pants: '#33363f', shoes: '#3a2a22', glasses: '#2a2a30' }];
  for (let i = 0; i < 10; i++) { const x = CX + (i % 2 ? 0.5 : -0.5), z = CZ - 0.95 + Math.floor(i / 2) * 1.06;
    X.table(E.scene, x, z - 0.52, { w: 0.82, d: 0.5, top: '#9a7a5a' }); X.chair(E.scene, x, z, Math.PI, '#5a6a7a'); STU.push({ i, x, z, look: SLOOK[i] }); }
  const RAISE = [0, 1, 3, 4, 6, 7, 9];   // 7 of 10 hands

  // ================= shots =================
  const T = {}; for (let i = 1; i <= 11; i++) T['s' + String(i).padStart(2, '0')] = i === 1 ? 0 : st(i) + 0.03;
  T.s11b = wd(11, 5) - 0.08;
  const shots = Object.entries(T).map(([id, start]) => ({ id, start }));
  const shotAt = (t) => { let id = 's01'; for (const [kk, v] of Object.entries(T)) if (t >= v) id = kk; return id; };
  const XR = ['s04', 's05', 's06', 's07'], CLASS = ['s08', 's09'];

  // ---- real-world traffic (s01-s03, s10-s11). World clock w stops during the X-ray + study (s04-s09) ----
  const FREEZE = T.s04, w_ = (t) => t < FREEZE ? t : t < T.s10 ? FREEZE : FREEZE + (t - T.s10);
  const integ = (vf, w) => { let x = 0; const n = Math.max(1, Math.ceil(w * 60)), dt = w / n; for (let i = 0; i < n; i++) x += vf((i + 0.5) * dt) * dt; return x; };
  const vD = (w) => w < 0.9 ? 7 : w < 2.6 ? 7 * (1 - EASE.smooth((w - 0.9) / 1.7)) : 0;
  const DSTOP = integ(vD, 3);
  const laneZ = (w) => lerp(LZ, RZ, EASE.smooth(clamp((w + 0.75) / 1.8)));             // 0.0 s: mid lane change (left -> right)
  const vL = (w) => w < 2.2 ? 0.7 : w < 3.4 ? lerp(0.7, 11, EASE.smooth((w - 2.2) / 1.2)) : 11;
  const L0 = [-118, -100, -84, -70, -58, -47, -38, -30, -22, -14, 2.5, 9.5, 16.5, 23.5];  // + the van at -6.5 (just passed by Dale)
  const RQ = [DSTOP + 13.5, DSTOP + 20, DSTOP + 26.5, DSTOP + 33, DSTOP + 39.5, DSTOP + 46];
  const oc = (i, w) => { const base = -60 + i * 26 + (i % 3) * 5; let x = base - 14 * w; x = ((x + 140) % 280 + 280) % 280 - 140; return x; };

  // ---- the X-ray demo (separate stretch of freeway, x = 120 / 240 / 330) ----
  const DEMO = {
    s04: { dx: (u) => 101.1 + 9.5 * u, lv: 0.6, lx: [96, 102.5, 109 /*van*/, 115.5, 122, 128.5, 135, 141.5, 148], van: 2 },
    s05: { dx: (u) => 240 + 0.9 * u, lv: 4.4, lx: [215, 234.6 /*amber*/, 251], amber: 1 },
  };
  const update = (t) => {
    const s = shotAt(t), w = w_(t), xr = XR.includes(s);
    for (const c of CARS) { c.g.visible = false; setCar(c, ''); setBrake(c, false); setBlink(c, 'L', false); }
    if (CLASS.includes(s)) { drawScreen(t); return; }
    if (!xr) {
      const end = s === 's10' || s === 's11' || s === 's11b';
      // Dale
      let dX = integ(vD, Math.min(w, 3)) + (w > 3 ? 0 : 0), dZ = laneZ(w), yaw = 0;
      if (!end) { const dzdw = (laneZ(w + 0.02) - laneZ(w - 0.02)) / 0.04, v = Math.max(1.5, vD(w)); yaw = -Math.atan2(dzdw, v) * 0.85; }
      if (end) { const u = t - T.s10, tail = ramp(t, total - 1.25, total); dX = DSTOP + 0.25 * u + 2.4 * tail * tail; dZ = RZ - 1.0 * EASE.smooth(tail); yaw = 0.16 * Math.sin(Math.PI * Math.min(1, tail * 1.1)); }
      place(DALE, dX, dZ, yaw); setBrake(DALE, end ? t < total - 1.3 : w > 1.0); setBlink(DALE, end ? 'L' : 'R', end ? (t > T.s11 + 2.0 && Math.floor(t * 2.6) % 2 === 0) : (w < 1.3 && Math.floor((t + 0.1) * 2.6) % 2 === 0));
      DALE.x = dX; DALE.z = dZ; DALE.yaw = yaw;
      // left (old) lane
      if (!end) { const lp = integ(vL, w); L0.forEach((x0, i) => { if (i < LCARS.length) { place(LCARS[i], x0 + lp, LZ); setBrake(LCARS[i], w < 2.4); } }); place(VAN, -6.5 + lp, LZ); setBrake(VAN, w < 2.4); }
      else { const u = t - T.s10, lp = 1.1 * u; [-26, -19, -12.5, 13, 20, 27, 34].forEach((o, i) => { place(LCARS[i], DSTOP + o + lp, LZ); setBrake(LCARS[i], true); });
        const m0 = wd(11, 0) + 0.15, m1 = wd(11, 4) + 0.05, k = EASE.smooth(ramp(t, m0, m1)), vx = DSTOP + 5.4 + 2.4 * k + 0.25 * u;
        place(VAN, vx, lerp(LZ, RZ, k), -0.22 * Math.sin(Math.PI * k)); setBrake(VAN, k > 0.85); setBlink(VAN, 'R', t > m0 - 1.0 && t < m1 + 0.3 && Math.floor(t * 2.6) % 2 === 0); }
      // right (new) lane queue ahead
      RCARS.forEach((c, i) => { place(c, RQ[i] + (end ? 4 + 0.25 * (t - T.s10) : 0), RZ); setBrake(c, true); });
      // the other direction
      OCARS.forEach((c, i) => place(c, DALE.x + oc(i, w), c.z));
      return;
    }
    // ---------------- X-ray demo ----------------
    const tint = (c, m) => setCar(c, m);
    if (s === 's04' || s === 's06' && false) { const D = DEMO.s04, u = t - T.s04, dX = D.dx(u); place(DALE, dX, RZ); DALE.x = dX; DALE.z = RZ; DALE.yaw = 0; tint(DALE, 'mint');
      D.lx.forEach((x0, i) => { const c = i === D.van ? VAN : LCARS[i]; place(c, x0 + D.lv * u, LZ); tint(c, dX > x0 + D.lv * u - 2 ? 'dim' : 'gray'); });
      RCARS.forEach((c, i) => { place(c, dX + 16 + i * 9 + 9.5 * u * 0, RZ); place(c, dX + 15 + i * 8, RZ); tint(c, 'dim'); }); }
    if (s === 's05' || s === 's06') { const D = DEMO.s05, u = s === 's05' ? t - T.s05 : T.s06 - T.s05, dX = D.dx(u); place(DALE, dX, RZ); DALE.x = dX; DALE.z = RZ; DALE.yaw = 0; tint(DALE, 'mint');
      D.lx.forEach((x0, i) => { const c = LCARS[i]; place(c, x0 + D.lv * u, LZ); tint(c, i === D.amber ? 'amber' : 'gray'); });
      RCARS.forEach((c, i) => { place(c, dX + 9 + i * 8, RZ); tint(c, 'dim'); }); }
    if (s === 's07') { const u = t - T.s07, dX = 330; place(DALE, dX, RZ); DALE.x = dX; DALE.z = RZ; DALE.yaw = 0; tint(DALE, 'mint');
      place(LCARS[0], dX + 1.2 + 0.55 * u, LZ); tint(LCARS[0], 'amber');                       // the car alongside, creeping ahead in his face
      place(LCARS[1], dX + 13 + 0.55 * u, LZ); tint(LCARS[1], 'dim');
      place(LCARS[2], dX - 14 - 0.4 * u, LZ); tint(LCARS[2], 'dim');                            // the one he passed: behind him, out of mind
      RCARS.forEach((c, i) => { place(c, dX + 8.5 + i * 8, RZ); tint(c, 'dim'); }); }
    OCARS.forEach((c, i) => { place(c, DALE.x + oc(i, 0), c.z); tint(c, 'dim'); });
  };
  // attention cone (s07): from Dale's eyes forward
  const coneM = new THREE.MeshBasicMaterial({ color: MINT, transparent: true, opacity: 0.0, depthWrite: false, side: THREE.DoubleSide });
  const cone = new THREE.Mesh(new THREE.ConeGeometry(3.2, 16, 28, 1, true), coneM); cone.rotation.z = Math.PI / 2; cone.userData.ndSkip = true; cone.castShadow = false; E.scene.add(cone);

  // ---- cameras ----
  const aim = (tg, Wd, yaw = 0, pitch = 8, fov = 36) => { const hf = 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 0.5625), d = Wd / (2 * Math.tan(hf / 2));
    const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180; return { pos: [tg[0] + Math.sin(y) * Math.cos(p) * d, tg[1] + Math.sin(p) * d, tg[2] + Math.cos(y) * Math.cos(p) * d], look: [...tg], fov }; };
  const k = (t, tg, Wd, yaw, pitch, fov, o = {}) => ({ t, ...aim(tg, Wd, yaw, pitch, fov), ...o });
  // relative keys (target relative to Dale's car); yaw 90 = camera on the right (+z) side
  const F0 = [k(0, [1.4, 1.0, 0.1], 6.4, 60, 17, 40), k(T.s02, [1.1, 1.0, 0.3], 5.9, 56, 16, 40)];
  const REL = {
    s01: F0,
    s02: [k(T.s02, [0.6, 1.15, -1.5], 6.6, 14, 6, 64), k(T.s03, [0.9, 1.15, -1.5], 6.1, 10, 6, 64)],
    s03: [k(T.s03, [-0.25, 1.48, -0.42], 1.9, 55, 2, 42), k(T.s04, [-0.25, 1.48, -0.42], 1.7, 50, 2, 42)],
    s04: [k(T.s04, [1.2, 1.2, -1.3], 6.0, -58, 20, 50), k(T.s05, [1.4, 1.2, -1.3], 5.6, -52, 21, 50)],
    s05: [k(T.s05, [0.0, 1.25, -1.5], 5.3, 22, 21, 46), k(T.s06, [0.2, 1.25, -1.5], 5.0, 16, 21, 46)],
    s06: [k(T.s06, [-0.25, 1.46, -0.42], 1.75, 38, 3, 42), k(T.s07, [-0.25, 1.46, -0.42], 1.6, 34, 3, 42)],
    s07: [k(T.s07, [5.0, 1.0, -1.0], 9.0, -95, 13, 50), k(T.s08, [5.2, 1.0, -1.0], 8.4, -100, 13, 50)],
    s10: [k(T.s10, [-0.25, 1.4, -0.42], 2.3, 62, 4, 42), k(T.s11, [-0.25, 1.42, -0.42], 2.05, 66, 4, 42)],
    s11: [k(T.s11, [2.9, 1.0, -0.5], 6.8, -70, 16, 44), k(T.s11b, [3.1, 1.0, -0.1], 6.5, -72, 15, 44)],
    s11b: [k(T.s11b, [3.6, 1.3, 0.0], 5.4, 78, 33, 40), k(total - 0.8, [3.4, 1.3, 0.0], 5.2, 75, 32, 40), { ...F0[0], t: total, ease: 'smooth' }],
  };
  const ABS = {
    s08: [{ t: T.s08, pos: [CX + 0.05, 2.6, CZ + 3.85], look: [CX, 1.55, CZ - 3.8], fov: 50 }, { t: T.s09, pos: [CX + 0.05, 2.55, CZ + 3.6], look: [CX, 1.6, CZ - 3.8], fov: 47 }],
    s09: [{ t: T.s09, pos: [CX, 2.75, CZ - 3.8], look: [CX, 0.8, CZ + 1.4], fov: 64 }, { t: T.s10, pos: [CX, 2.7, CZ - 3.65], look: [CX, 0.8, CZ + 1.4], fov: 61 }],
  };
  const shake = [{ t: wd(3, 2) + 0.02, a: 0.32 }, { t: T.s04, a: 0.18 }];
  const cam = (t) => { const s = shotAt(t);
    if (ABS[s]) return camKeys(ABS[s], t, { shake, hand: 0.003, creep: 0.02 });
    const c = camKeys(REL[s], t, { shake, hand: 0.004, creep: 0.02 }); update(t); const ox = DALE.x, oz = s === 's01' || s === 's11b' ? 0 : DALE.z;
    // s01/s11 keep the lane fixed (the car slides across the frame); other shots follow the car
    const fz = s === 's01' || s === 's11b' ? RZ : oz;
    c.pos[0] += ox; c.look[0] += ox; c.pos[2] += fz; c.look[2] += fz; return c; };
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const dof = (t) => { const s = shotAt(t), c = cam(t); return { focus: dist(c.pos, c.look), cinf: ['s03', 's06', 's10'].includes(s) ? 1.2 : ['s04', 's05', 's07'].includes(s) ? 0 : 0.6 }; };

  // ---- light ----
  const DAY = { sky: '#e6f4ef', ground: '#7d7a6a', hemi: 1.1, sun: '#ffd9a2', sunI: 1.75, az: 70, el: 19, fog: '#d4ece6', fogNear: 60, fogFar: 260, skyTop: '#3fa7b5', skyHor: '#eef4dd',
    sat: 1.1, vig: 0.2, card: '#fff6ea', gain: '#fff5e6', lift: '#030404', grain: 0.015, shadowExt: 22, lamps: { class: 0 } };
  const XRAY = { sky: '#b9d4d8', ground: '#22323c', hemi: 0.95, sun: '#cfe8ff', sunI: 0.6, az: 235, el: 40, fog: '#101820', fogNear: 24, fogFar: 95, skyTop: '#0b1218', skyHor: '#1c2b35',
    sat: 0.9, vig: 0.46, card: '#d9ecec', gain: '#e8f6f4', lift: '#060c10', grain: 0.03, shadowExt: 22, lamps: { class: 0 } };
  const CLASSL = { sky: '#f4ecd8', ground: '#8a7a62', hemi: 0.95, sun: '#fff0d6', sunI: 0.5, az: 200, el: 60, fog: '#e8dcc6', fogNear: 30, fogFar: 80, skyTop: '#d8c8a8', skyHor: '#efe4cc',
    sat: 0.92, vig: 0.32, card: '#fff2de', gain: '#fff1dc', lift: '#080604', grain: 0.05, sepia: 0.32, shadowExt: 10, lamps: { class: 1 } };
  const END = { ...DAY, gain: '#fff1de', sat: 1.14, el: 17 };
  const light = (t) => { const s = shotAt(t); if (XR.includes(s)) return XRAY; if (CLASS.includes(s)) return CLASSL; if (s === 's10' || s === 's11' || s === 's11b') return END; return DAY; };

  // ---- cast ----
  const LK = { dale: { skin: E.SKINS[1], hair: '#6b4a2e', style: 'balding', top: '#3f8f6a', topKind: 'polo', pants: '#34425e', shoes: '#3a2a22', glasses: '#2a2a30', beard: '#5a3e28', stout: true } };
  const seatPos = () => { const a = DALE.yaw || 0, lx = -0.3, lz = -0.42; return [DALE.x + lx * Math.cos(a) + lz * Math.sin(a), DALE.z - lx * Math.sin(a) + lz * Math.cos(a)]; };
  const SEATY = 0.38, WHEEL = designY(1.08 - SEATY);
  const actors = (t) => {
    const s = shotAt(t), A = []; update(t);
    if (CLASS.includes(s)) {
      for (const S of STU) { const back = s === 's08', up = s === 's09' && RAISE.includes(S.i), ta = wd(9, 0) - 0.15 + RAISE.indexOf(S.i) * 0.16, raised = up && t > ta;
        const ex = s === 's08' ? 'neutral' : raised ? (S.i % 2 ? 'grin' : 'smug') : up ? 'think' : (S.i === 1 ? 'sideeye' : 'think');
        A.push(actor({ id: 'st' + S.i, look: S.look, seed: 60 + S.i, x: S.x, y: 0, z: S.z, edgeOk: back, pose: alive(t, 60 + S.i, { mode: 'sit', tableY: designY(TABLE_H), expr: ex, L: raised ? (t > ta + 0.12 ? 'up' : 'raise') : 'table', k: raised ? 1 : 0, R: back ? 'table' : S.i === 4 ? 'chin' : 'table', back, facing: 0, look: s === 's08' ? 0 : -0.1 }) })); }
      return A; }
    { const [px, pz] = seatPos(); let pose;
      if (s === 's01') pose = { expr: t < wd(1, 3) ? 'annoyed' : 'furious', L: 'table', R: t > wd(1, 5) - 0.1 ? 'up' : 'table', facing: 1, look: 0.6, talk: t < we(1, 6) && Math.floor(t * 9) % 2 === 0 };
      if (s === 's02') pose = { expr: 'gasp', L: 'table', R: 'table', facing: -1, look: -1 };
      if (s === 's04') pose = { expr: 'grin', L: 'table', R: 'table', back: true, facing: 0 };
      if (s === 's05') pose = { expr: 'annoyed', L: 'table', R: 'table', facing: -1, look: -1 };
      if (s === 's03') pose = { expr: 'shout', L: 'up', R: 'up', facing: 0, look: 0, talk: t < we(3, 2) && Math.floor(t * 9) % 2 === 0 };
      if (s === 's06') pose = { expr: 'think', L: 'chin', R: 'table', facing: 0, look: 0.3, headTilt: 5, talk: t > wd(6, 0) && t < we(6, 3) && Math.floor(t * 9) % 2 === 0 };
      if (s === 's07') pose = { expr: 'neutral', L: 'table', R: 'table', back: true, facing: 0 };
      if (s === 's10') pose = { expr: 'sad', L: 'hang', R: 'table', facing: 0, look: -0.3, headTilt: -6, talk: t > wd(10, 0) && t < we(10, 4) && Math.floor(t * 8) % 2 === 0 };
      if (s === 's11') pose = { expr: 'shock', L: 'table', R: 'table', back: true, facing: 0 };
      if (s === 's11b') pose = { expr: t < total - 1.3 ? 'furious' : 'annoyed', L: 'table', R: t < total - 1.3 ? 'point' : 'table', facing: 1, look: 1 };
      A.push(actor({ id: 'dale', look: LK.dale, seed: 43, x: px, y: SEATY, z: pz, main: true, edgeOk: s === 's07', pose: alive(t, 43, { mode: 'sit', tableY: WHEEL, ...pose }) }));
      if (s === 's03' && t > wd(3, 2) - 0.1) A.push(fxCard({ id: 'vein', kind: 'vein', args: [], x: px + 0.2, y: SEATY + 1.02, z: pz + 0.15, s: 0.2 }));
      if (s === 's03') A.push(fxCard({ id: 'steam', kind: 'steam', args: [(t * 1.6) % 1], x: px, y: SEATY + 1.0, z: pz + 0.05, s: 0.5 }));
      if (s === 's06') A.push(fxCard({ id: 'q', kind: 'question', args: [], x: px + 0.42, y: SEATY + 1.45, z: pz + 0.15, s: 0.26 }));
      if (s === 's02') A.push(fxCard({ id: 'spd', kind: 'speed', args: [1], x: DALE.x + 2.5, y: 1.0, z: LZ - 0.2, s: 0.9 }));
    }
    // attention cone
    if (s === 's07') { const [px, pz] = seatPos(); cone.position.set(px + 8.2, SEATY + 1.3, pz - 0.6); coneM.opacity = 0.16 * sm(t, T.s07 + 0.2, T.s07 + 0.7); cone.visible = true; } else { cone.visible = false; coneM.opacity = 0; }
    return A;
  };

  // ---- the classroom screen: a highway video filmed from a car (our lane left, the next lane right) ----
  const drawScreen = (t) => { const g = SCR.getContext('2d'), w = 640, h = 360; const sky = g.createLinearGradient(0, 0, 0, h * 0.45); sky.addColorStop(0, '#7fb6d8'); sky.addColorStop(1, '#dfe8e4'); g.fillStyle = sky; g.fillRect(0, 0, w, h);
    g.fillStyle = '#7d9a6a'; g.fillRect(0, h * 0.42, w, h); g.fillStyle = '#5a5e64'; g.beginPath(); g.moveTo(w * 0.47, h * 0.42); g.lineTo(w * 0.53, h * 0.42); g.lineTo(w * 1.05, h); g.lineTo(-w * 0.05, h); g.closePath(); g.fill();
    // moving dashes in the centre line
    const u = (t * 1.4) % 1; g.fillStyle = '#f3f0e6'; for (let i = 0; i < 6; i++) { const a = (i + u) / 6, y0 = h * 0.42 + (h * 0.58) * a * a, y1 = h * 0.42 + (h * 0.58) * Math.min(1, (a + 0.07)) ** 2, x0 = w * 0.5 + (a * a) * 2, ww = 2 + a * a * 10; g.fillRect(x0 - ww / 2, y0, ww, y1 - y0); }
    // cars in the next (right) lane, slowly falling back
    for (let i = 0; i < 3; i++) { const a = ((i / 3 + t * 0.12) % 1), sc = 0.25 + a * a * 1.5, x = w * 0.5 + 40 * sc + a * a * 150, y = h * 0.42 + (h * 0.58) * a * a;
      g.fillStyle = ['#c3c8cc', '#8a3b3b', '#2f4566'][i]; rr(g, x - 50 * sc, y - 40 * sc, 100 * sc, 40 * sc, 8 * sc); g.fill(); g.fillStyle = '#2c4152'; rr(g, x - 38 * sc, y - 62 * sc, 76 * sc, 26 * sc, 6 * sc); g.fill(); g.fillStyle = '#ff4a3a'; g.fillRect(x - 46 * sc, y - 30 * sc, 14 * sc, 8 * sc); g.fillRect(x + 32 * sc, y - 30 * sc, 14 * sc, 8 * sc); }
    // dashboard
    g.fillStyle = '#2a2a2e'; g.fillRect(0, h * 0.86, w, h); g.fillStyle = '#3a3a40'; g.beginPath(); g.ellipse(w * 0.28, h * 0.98, 90, 40, 0, Math.PI, 0); g.fill();
    // label on the next lane
    const k2 = ramp(t, wd(8, 8) - 0.15, wd(8, 8) + 0.2); if (k2 > 0) { g.globalAlpha = k2; g.fillStyle = WARM; rr(g, w * 0.66, h * 0.5, 190, 58, 14); g.fill(); g.strokeStyle = INK; g.lineWidth = 5; g.stroke(); g.fillStyle = INK; g.font = '700 40px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText('SLOWER', w * 0.66 + 95, h * 0.5 + 43); g.globalAlpha = 1; }
    g.fillStyle = '#ff3b30'; g.beginPath(); g.arc(24, 22, 8, 0, 7); g.fill(); g.fillStyle = '#f3f5f2'; g.font = '700 22px Inter'; g.textAlign = 'left'; g.fillText('REC', 38, 30);
    scrT.needsUpdate = true; };

  // ---- 2D overlays anchored to world points (count chips) ----
  const v3 = new THREE.Vector3();
  const projPx = (p) => { v3.set(...p).project(E.camera); return [(v3.x + 1) / 2 * 1080, (1 - v3.y) / 2 * 1920, v3.z]; };
  const OV = {};
  const chip = (n, col) => canvasTex(150, 150, (g, w, h) => { g.fillStyle = col; g.strokeStyle = INK; g.lineWidth = 12; g.beginPath(); g.arc(75, 75, 62, 0, 7); g.fill(); g.stroke();
    g.fillStyle = INK; g.font = '700 86px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText(String(n), 75, 105); });
  const CHIP = { m1: chip(1, MINT), m2: chip(2, MINT), m3: chip(3, MINT), a1: chip(1, WARM) };
  const ovShow = (key, cv, p, px0, o = {}) => { let el = OV[key]; if (!el) { el = document.createElement('img'); el.src = cv.toDataURL(); el.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;z-index:1;filter:drop-shadow(0 6px 6px rgba(16,24,32,.35))'; stage.insertBefore(el, document.getElementById('title')); OV[key] = el; }
    const [x, y, z] = projPx(p); if (z > 1) return; const W = px0 * (o.s ?? 1); if (x - W / 2 < 30 || x + W / 2 > 1050 || y < 380 || y > 1560) return;
    el.style.width = W + 'px'; el.style.transform = `translate(${x - W / 2}px, ${y - W / 2}px)`; el.style.opacity = o.alpha ?? 1; el.dataset.on = '1'; };
  const ovFixed = (key, cv, x, y, W, s) => { let el = OV[key]; if (!el) { el = document.createElement('img'); el.src = cv.toDataURL(); el.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;z-index:1;filter:drop-shadow(0 6px 6px rgba(16,24,32,.35))'; stage.insertBefore(el, document.getElementById('title')); OV[key] = el; }
    const w = W * s; el.style.width = w + 'px'; el.style.transform = `translate(${x - w / 2}px, ${y - w / 2}px)`; el.style.opacity = 1; el.dataset.on = '1'; };
  const drawOv = (t) => { for (const el of Object.values(OV)) el.dataset.on = ''; const s = shotAt(t);
    if (!CLEAN && s === 's04') { const D = DEMO.s04;
      [D.van, 3, 4].forEach((ci, j) => { const tp = (D.lx[ci] - 2 - 101.1) / (9.5 - D.lv) + T.s04; if (t > tp) { const pop = EASE.back(ramp(t, tp, tp + 0.22)); ovFixed('m' + (j + 1), CHIP['m' + (j + 1)], 380 + j * 160, 640, 130, pop); } }); }
    if (!CLEAN && s === 's05') { const D = DEMO.s05, u = t - T.s05, x0 = D.lx[1] + D.lv * u; const pop = EASE.back(ramp(t, T.s05 + 0.3, T.s05 + 0.55)); if (pop > 0) ovShow('a1', CHIP.a1, [x0, 2.6, LZ], 108, { s: pop }); }
    for (const el of Object.values(OV)) if (!el.dataset.on) el.style.opacity = 0; };

  // ---- the chart (s07): same number of cars, different time ----
  const carIcon = (g, x, y, col, s = 1) => { g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = col; g.strokeStyle = INK; g.lineWidth = 6; g.beginPath(); g.moveTo(0, 30); g.lineTo(0, 16); g.lineTo(12, 13); g.lineTo(24, 2); g.lineTo(52, 2); g.lineTo(62, 13); g.lineTo(70, 16); g.lineTo(70, 30); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = INK; for (const cx of [15, 55]) { g.beginPath(); g.arc(cx, 31, 8, 0, 7); g.fill(); } g.restore(); };
  const drawChart = (t) => { const s = shotAt(t), on = !CLEAN && s === 's07'; chartEl.style.opacity = on ? 1 : 0; if (!on) return; const g = chartEl.getContext('2d'), W = 860, H = 430; g.clearRect(0, 0, W, H);
    const a = sm(t, T.s07, T.s07 + 0.3); g.globalAlpha = a; g.fillStyle = 'rgba(16,24,32,.86)'; rr(g, 6, 6, W - 12, H - 12, 34); g.fill(); g.strokeStyle = MINT; g.lineWidth = 5; g.stroke(); g.globalAlpha = 1;
    const rows = [{ y: 60, col: MINT, lab: 'YOU PASS', len: 0.36, t0: wd(7, 0) }, { y: 238, col: WARM, lab: 'THEY PASS YOU', len: 0.92, t0: wd(7, 2) }];
    for (const R of rows) { const k0 = ramp(t, R.t0 - 0.1, R.t0 + 0.25); g.globalAlpha = k0; g.fillStyle = R.col; g.font = '700 58px "Space Grotesk", Inter'; g.textAlign = 'left'; g.fillText(R.lab, 40, R.y + 44); g.globalAlpha = 1;
      for (let i = 0; i < 3; i++) { const p = EASE.back(ramp(t, R.t0 + 0.05 + i * 0.12, R.t0 + 0.3 + i * 0.12)); if (p > 0) carIcon(g, 560 + i * 96, R.y - 4, R.col, p * 1.15); }
      const kb = EASE.smooth(ramp(t, wd(7, 4) - 0.25 + (R.col === WARM ? 0.1 : 0), wd(7, 5) + (R.col === WARM ? 0.55 : 0.0))); const bw = (W - 80) * R.len * kb;
      g.fillStyle = 'rgba(243,245,242,.12)'; rr(g, 40, R.y + 64, W - 80, 54, 27); g.fill(); if (bw > 6) { g.fillStyle = R.col; rr(g, 40, R.y + 64, Math.max(54, bw), 54, 27); g.fill(); g.strokeStyle = INK; g.lineWidth = 5; g.stroke(); }
 }
    g.fillStyle = SOFT; g.font = '700 52px "Space Grotesk", Inter'; g.textAlign = 'right'; const eq = ramp(t, wd(7, 1) - 0.1, wd(7, 1) + 0.2); g.globalAlpha = eq; g.fillText('3 = 3', W - 40, 214); g.globalAlpha = 1; };

  // ---- text ----
  const M_ = (a, cls = '', fs = 120) => `<span class="mid ${cls}" style="font-size:${fs}px">${a}</span>`;
  const ui = (t) => {
    const s = shotAt(t), o = { capY: 1180, exterior: !CLASS.includes(s) };
    if (s === 's01') { if (t < wd(1, 6) - 0.1) { o.title = M_('LANE SWITCH', '', 128) + M_('#3', 'y', 160); o.titleK = 1; } else { o.title = M_('STOPPED.', 'w', 160); o.titleK = (t - wd(1, 6) + 0.1) / 0.3; } }
    if (s === 's02' && t > wd(2, 3) - 0.15) { o.title = M_('FLYING.', 'y', 160); o.titleK = (t - wd(2, 3) + 0.15) / 0.3; }
    if (s === 's04') { if (t > wd(4, 5) - 0.15) { o.title = M_('ZIP.', 'y', 170); o.titleK = (t - wd(4, 5) + 0.15) / 0.3; }
      o.flash = 0.5 * Math.max(0, 1 - (t - T.s04) / 0.35); o.flashCol = MINT; }
    if (s === 's05' && t > wd(5, 4) - 0.15) { o.title = M_('DRAAAG.', 'w', 160); o.titleK = (t - wd(5, 4) + 0.15) / 0.3; }
    if (s === 's08') { o.title = M_('TORONTO', '', 140) + '<span class="mid s" style="font-size:60px;margin-top:18px">1999 STUDY</span>'; o.titleK = (t - T.s08) / 0.3; }
    if (s === 's09' && t > wd(9, 0) - 0.15) { const n = Math.round(70 * EASE.smooth(ramp(t, wd(9, 0) - 0.15, wd(9, 1) + 0.25))); o.title = M_(n + '%', 'w', 190) + '<span class="mid s" style="font-size:60px;margin-top:10px">SAID "FASTER"</span>'; o.titleK = (t - wd(9, 0) + 0.15) / 0.3; }
    if (s === 's11b') { o.title = M_('BACK IN', '', 130) + M_('FRONT.', 'w', 150); o.titleK = (t - T.s11b) / 0.3; }
    // caption heights: away from faces and from the chart / title
    if (s === 's03' || s === 's06' || s === 's10' || s === 's04' || s === 's05') o.capY = 1420;
    if (s === 's07') o.capY = 1440;
    if (s === 's09') o.capY = 1450;
    if (s === 's08') o.capY = 1030;
    const q = s === 's04' ? ramp(t, T.s04 - 0.02, T.s04 + 0.45) : -1;
    scanEl.style.opacity = !CLEAN && q > 0 && q < 1 ? 1 : 0; scanEl.style.top = (q * 1920 - 7) + 'px';
    drawOv(t); drawChart(t);
    return o;
  };
  const KEY = ['flying', 'blink', 'forever', 'longer', 'toronto', 'slower', 'seventy', 'faster', 'minivan'];
  return { shots, cam, dof, light, update, actors, ui, KEY, SPEAKERS: { dale: '#FFC27A' } };
}
