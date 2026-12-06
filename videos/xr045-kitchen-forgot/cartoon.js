// xr045-kitchen-forgot (X-Ray Everyday): you walk into the kitchen and forget why. Clear remake of xr036 (owner 6/12/2026:
// "no se entiende bien"): ONE big, readable object (a ketchup bottle), ONE doorway, ONE idea.
// Reality (Gus in the kitchen, empty "?" bubble, "I came in here for... something?!") -> rewind 10 s (living room, fries on the
// coffee table, a BIG ketchup bubble) -> he walks through the door (the doorframe lights up) -> Break/X-ray: a doorway = end of a
// scene (two big scene cards: LIVING ROOM with the ketchup / KITCHEN with "?") -> the ketchup bubble stays floating in the
// living room while he stands in the kitchen -> Notre Dame tests (a volunteer carries a box through a door; chart: through a
// doorway = forgot more) -> "So the door stole my ketchup?" -> "Pretty much. Your memory's fine." -> he opens the fridge,
// sees the ketchup bottle and remembers: "KETCHUP! It was ketchup!"
// Facts: Radvansky, Krawietz & Tamplin 2011 (QJEP) and Radvansky & Copeland 2006 (Notre Dame); event-boundary account; 2021
// replication (McFadyen et al.) found the effect mainly under extra memory load -> noted in the description. No Exi.
import { props, TABLE_H, designY } from '../../engine/cartoon/sets.js';

const F = new FontFace('Space Grotesk', 'url(../../assets/fonts/SpaceGrotesk-700.ttf)', { weight: '700' });
try { await F.load(); document.fonts.add(F); } catch (e) { console.warn('font', e); }
const css = document.createElement('style');
css.textContent = `
#title{font-family:'Space Grotesk',Inter,sans-serif;font-weight:700;letter-spacing:-1px;-webkit-text-stroke:15px #101820;paint-order:stroke fill;top:300px}
#title .mid{display:block} #title .y{color:#86E8DB} #title .w{color:#D7A968} #title .r{color:#ff5a4a} #title .s{font-size:60px;letter-spacing:1px;-webkit-text-stroke:10px #101820;color:#F3F5F2}
#cap{text-transform:none;font-family:'Space Grotesk',Inter,sans-serif;font-weight:700;font-size:78px;letter-spacing:0;-webkit-text-stroke:12px #101820;paint-order:stroke fill;text-shadow:0 8px 18px rgba(16,24,32,.55)}
#cap .y{color:#86E8DB}
#board{position:absolute;left:130px;top:520px;width:820px;height:560px;z-index:2;opacity:0;pointer-events:none}
#scan{position:absolute;left:0;width:1080px;height:14px;background:linear-gradient(#86E8DB00,#86E8DB,#F3F5F2,#86E8DB,#86E8DB00);box-shadow:0 0 40px 12px rgba(134,232,219,.55);opacity:0;z-index:2}
#rew{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:2;opacity:0;pointer-events:none;background:repeating-linear-gradient(0deg,rgba(255,255,255,.07) 0 3px,rgba(0,0,0,0) 3px 9px)}`;
document.head.appendChild(css);
const stage = document.getElementById('stage');
const mk = (id, tag = 'div') => { const el = document.createElement(tag); el.id = id; stage.insertBefore(el, document.getElementById('title')); return el; };
const scanEl = mk('scan'), rewEl = mk('rew'), boardEl = mk('board', 'canvas'); boardEl.width = 820; boardEl.height = 560;
const CLEAN = new URLSearchParams(location.search).get('clean');

export default function story(E, tm) {
  const { THREE, P, add, tbox, box, group, mat, glow, lamp, actor, fxCard, alive, camKeys, EASE, clamp, lerp } = E;
  const { st, wd, we, total } = tm;
  const X = props(E);
  const ramp = (t, a, b) => clamp((t - a) / (b - a));
  const sm = (t, a, b) => EASE.smooth(ramp(t, a, b));
  const INK = '#101820', MINT = '#86E8DB', SOFT = '#F3F5F2', WARM = '#D7A968', RED = '#e2332a';
  const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h); return c; };
  const cyl = (r0, r1, h, n = 20) => new THREE.CylinderGeometry(r0, r1, h, n);
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };

  // ================= THE APARTMENT: living room (x < 0) | wall with a doorway at x = 0 | kitchen (x > 0) =================
  const H = 2.8, ZB = -3.0, ZF = 3.2, DZ0 = 0.15, DZ1 = 1.25, DH = 2.15, DZ = (DZ0 + DZ1) / 2;
  const carpet = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#c9b48f'; g.fillRect(0, 0, w, h); const r = P.rng(4501); for (let i = 0; i < 1600; i++) { g.fillStyle = `rgba(120,96,64,${0.06 + r() * 0.08})`; g.fillRect(r() * w, r() * h, 2, 2); } });
  const tiles = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#e9ecef'; g.fillRect(0, 0, w, h); g.strokeStyle = '#b9c0c8'; g.lineWidth = 4; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, h); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke(); } });
  add(tbox(6.2, 0.1, ZF - ZB + 5, 1), mat({ map: carpet, rep: [5, 9] }), -3.1, -0.05, (ZB + ZF + 5) / 2, E.scene, { cast: false });
  add(tbox(6.2, 0.1, ZF - ZB + 5, 1), mat({ map: tiles, rep: [8, 13] }), 3.1, -0.05, (ZB + ZF + 5) / 2, E.scene, { cast: false });
  const CEIL = add(tbox(12.4, 0.1, ZF - ZB, 1), '#efe8dc', 0, H + 0.05, (ZB + ZF) / 2, E.scene, { cast: false });
  const LW = '#3e5b8c', KW = '#f3d6b8';
  add(tbox(6.2, H, 0.14, 1), LW, -3.1, H / 2, ZB, E.scene, { cast: false }); add(tbox(6.2, 0.9, 0.16, 1), '#2f4670', -3.1, 0.45, ZB + 0.01, E.scene, { cast: false });
  add(tbox(6.2, H, 0.14, 1), KW, 3.1, H / 2, ZB, E.scene, { cast: false });
  add(tbox(0.14, H, ZF - ZB, 1), LW, -6.2, H / 2, (ZB + ZF) / 2, E.scene, { cast: false }); add(tbox(0.14, H, ZF - ZB, 1), KW, 6.2, H / 2, (ZB + ZF) / 2, E.scene, { cast: false });
  // the shared wall with the doorway (two sides painted like their rooms)
  const wallSeg = (z0, z1, y0, y1) => { const zc = (z0 + z1) / 2, dz = z1 - z0, yc = (y0 + y1) / 2, dy = y1 - y0;
    add(tbox(0.09, dy, dz, 1), LW, -0.06, yc, zc, E.scene, { cast: false }); add(tbox(0.09, dy, dz, 1), KW, 0.06, yc, zc, E.scene, { cast: false }); };
  wallSeg(ZB, DZ0, 0, H); wallSeg(DZ1, ZF, 0, H); wallSeg(DZ0, DZ1, DH, H);
  const frameM = E.toon({ color: '#f6f1e6' }), FR = [];
  FR.push(add(tbox(0.26, DH + 0.1, 0.09, 1), frameM, 0, (DH + 0.1) / 2, DZ0 - 0.04, E.scene)); FR.push(add(tbox(0.26, DH + 0.1, 0.09, 1), frameM, 0, (DH + 0.1) / 2, DZ1 + 0.04, E.scene));
  FR.push(add(tbox(0.26, 0.09, DZ1 - DZ0 + 0.17, 1), frameM, 0, DH + 0.06, DZ, E.scene));
  const frameGlow = glow(MINT, 1.4);
  // living room: couch, coffee table with fries, TV, floor lamp, window, rug, plant, frame
  const couch = group(-3.4, 0, -2.25, E.scene); const CM = mat({ map: P.fabric(4502, '#c9653f', '#e07a52'), rep: [2, 1] });
  add(tbox(2.6, 0.42, 0.95, 1), CM, 0, 0.21, 0.05, couch); add(tbox(2.6, 0.75, 0.25, 1), CM, 0, 0.62, -0.42, couch);
  for (const s of [-1, 1]) add(tbox(0.25, 0.62, 0.95, 1), CM, s * 1.35, 0.31, 0.05, couch);
  for (const s of [-1, 0, 1]) add(tbox(0.8, 0.16, 0.8, 1), '#e8875e', s * 0.84, 0.48, 0.1, couch);
  add(tbox(3.2, 0.02, 2.0, 1), mat({ map: P.fabric(4503, '#7a3f5a', '#8f4c6a'), rep: [3, 2] }), -3.4, 0.01, -0.9, E.scene, { cast: false });
  const ctab = group(-3.4, 0, -1.0, E.scene); add(tbox(1.3, 0.06, 0.7, 1), '#7a5636', 0, 0.42, 0, ctab); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(box(0.06, 0.4, 0.06), '#5a3f28', a * 0.58, 0.2, b * 0.28, ctab);
  const plate = group(-3.25, 0.45, -1.0, E.scene); add(cyl(0.19, 0.16, 0.03, 28), '#f6f3ec', 0, 0.015, 0, plate, { cast: false });
  { const r = P.rng(4504); for (let i = 0; i < 16; i++) { const f = add(box(0.03, 0.03, 0.2), i % 3 ? '#f2c14e' : '#e8b03a', (r() - 0.5) * 0.2, 0.05 + r() * 0.04, (r() - 0.5) * 0.18, plate, { cast: false }); f.rotation.y = r() * 3; f.rotation.x = (r() - 0.5) * 0.6; } }
  add(cyl(0.05, 0.05, 0.1, 14), '#fbfbfb', -3.7, 0.5, -0.95, E.scene); // a glass of milk
  const tv = group(-5.95, 0, -0.9, E.scene); add(tbox(0.4, 0.55, 1.6, 1), '#5a3f28', 0.1, 0.27, 0, tv); add(box(0.08, 0.8, 1.4), '#1b1d22', 0.15, 1.05, 0, tv);
  add(new THREE.PlaneGeometry(1.3, 0.7), new THREE.MeshBasicMaterial({ color: '#4f86c6' }), 0.2, 1.05, 0, tv, { cast: false, noink: true }).rotation.y = Math.PI / 2;
  const flamp = group(-5.3, 0, -2.5, E.scene); add(cyl(0.02, 0.02, 1.6, 8), '#2a2a30', 0, 0.8, 0, flamp); add(cyl(0.18, 0.28, 0.3, 18, true), '#f3e0b8', 0, 1.7, 0, flamp);
  lamp(-5.3, 1.6, -2.3, '#ffcf8a', 2.2, 7, 'living'); lamp(-2.5, 2.4, -0.5, '#ffe2b8', 1.2, 7, 'living');
  X.window(E.scene, -1.4, 1.55, ZB + 0.08, 0, 1.3, 1.1); X.frame(E.scene, -4.6, 1.65, ZB + 0.09, 0, 0.6, 0.48, 4505); X.plant(E.scene, -1.0, -2.6, 0.9);
  // kitchen: fridge (door opens), counter + cabinets, window, a fruit bowl, a pendant
  const CAB = '#f7f4ee';
  add(tbox(3.2, 0.92, 0.65, 1), CAB, 2.4, 0.46, ZB + 0.36, E.scene); add(tbox(3.3, 0.06, 0.7, 1), '#3f4a55', 2.4, 0.95, ZB + 0.36, E.scene);
  for (let i = 0; i < 4; i++) { add(box(0.72, 0.8, 0.02), '#ece6da', 1.0 + i * 0.8, 0.46, ZB + 0.69, E.scene, { cast: false }); add(box(0.12, 0.03, 0.03), '#9aa0a8', 1.0 + i * 0.8, 0.8, ZB + 0.71, E.scene, { cast: false }); }
  add(tbox(3.2, 0.75, 0.4, 1), CAB, 2.4, 2.15, ZB + 0.22, E.scene); for (let i = 0; i < 4; i++) add(box(0.72, 0.66, 0.02), '#ece6da', 1.0 + i * 0.8, 2.15, ZB + 0.43, E.scene, { cast: false });
  X.window(E.scene, 2.4, 1.45, ZB + 0.08, 0, 1.0, 0.5, P.picture ? null : null);
  const bowl = group(3.3, 0.98, ZB + 0.4, E.scene); add(cyl(0.18, 0.1, 0.1, 18), '#4f86c6', 0, 0.05, 0, bowl); for (const [x, c] of [[-0.06, '#e2332a'], [0.07, '#f2c14e'], [0, '#6fae4a']]) add(new THREE.SphereGeometry(0.07, 12, 10), c, x, 0.13, 0, bowl);
  const FX = 5.15, FZ = ZB + 0.5;
  const fridge = group(FX, 0, FZ, E.scene); add(tbox(0.95, 2.0, 0.8, 1), '#dfe6ea', 0, 1.0, 0, fridge); add(box(0.9, 1.92, 0.02), '#cfd8de', 0, 1.0, 0.41, fridge, { cast: false });
  const inner = add(box(0.82, 1.84, 0.02), glow('#fffbe6', 0.9), 0, 1.0, 0.405, fridge, { cast: false, noink: true }); inner.visible = false;
  const shelfK = group(0, 0, 0, fridge);
  for (const y of [0.55, 1.0, 1.45]) add(box(0.8, 0.025, 0.24), '#ffffff', 0, y, 0.53, shelfK, { cast: false });
  for (const [x, y, c] of [[-0.25, 0.6, '#f2f2f2'], [-0.12, 0.6, '#f2f2f2'], [0.22, 1.5, '#6fae4a'], [-0.22, 1.5, '#f2c14e']]) add(box(0.1, 0.18, 0.1), c, x, y + 0.09, 0.55, shelfK, { cast: false });
  shelfK.visible = false;
  const door = group(-0.47, 0, 0.41, fridge); add(tbox(0.95, 2.0, 0.08, 1), '#e9eff2', 0.475, 1.0, 0.04, door); add(box(0.04, 0.6, 0.05), '#9aa0a8', 0.86, 1.25, 0.1, door);
  add(box(0.85, 0.04, 0.12), '#ffffff', 0.475, 1.05, -0.06, door, { cast: false }); add(box(0.85, 0.04, 0.12), '#ffffff', 0.475, 0.55, -0.06, door, { cast: false });
  // the ketchup bottle: same look as in the thought bubble (red squeeze bottle, white cap, white label with KETCHUP)
  const labelC = canvasTex(1024, 160, (g, w, h) => { g.fillStyle = '#f6f3ec'; g.fillRect(0, 0, w, h); g.fillStyle = RED; g.font = '700 96px "Space Grotesk", Inter'; g.textAlign = 'center';
    for (const x of [w * 0.25, w * 0.75]) g.fillText('KETCHUP', x, 118); });
  const bodyPts = [[0, 0], [0.085, 0.0], [0.095, 0.03], [0.095, 0.24], [0.085, 0.29], [0.055, 0.33], [0.045, 0.36], [0, 0.36]].map(([r, y]) => new THREE.Vector2(r, y));
  const bottle = (parent) => { const g = group(0, 0, 0, parent); add(new THREE.LatheGeometry(bodyPts, 28), E.toon({ color: RED }), 0, 0, 0, g);
    add(cyl(0.048, 0.044, 0.07, 20), '#f6f3ec', 0, 0.395, 0, g); add(cyl(0.018, 0.03, 0.04, 12), '#f6f3ec', 0, 0.45, 0, g);
    const lb = add(cyl(0.0975, 0.0975, 0.11, 32, true), mat({ map: labelC }), 0, 0.14, 0, g, { cast: false }); lb.rotation.y = -Math.PI / 2; return g; };
  const ketch = group(0.05, 1.012, 0.55, shelfK); ketch.add(bottle(E.scene));
  const handK = group(0, 0, 0, E.scene); handK.visible = false; handK.add(bottle(E.scene));
  X.pendant(E.scene, 2.6, 2.75, -0.8, { col: '#2f5d4a', light: '#ffe9c8', i: 2.6, dist: 6 });
  lamp(3.0, 2.4, 0.5, '#fff4e0', 1.6, 8, 'kitchen');
  // the Notre Dame lab (x = 60): two gray rooms joined by a door, a table with a box on each side
  const LX = 60;
  add(tbox(10, 0.1, 8, 1), '#c8ccd2', LX, -0.05, 0, E.scene, { cast: false }); add(tbox(10, 0.1, 8, 1), '#e6e8ea', LX, 3.05, 0, E.scene, { cast: false });
  add(tbox(10, 3, 0.14, 1), '#d9dde2', LX, 1.5, -2.5, E.scene, { cast: false });
  for (const [z0, z1] of [[-2.5, 0.0], [1.1, 3.5]]) add(tbox(0.14, 3, z1 - z0, 1), '#aeb6bf', LX, 1.5, (z0 + z1) / 2, E.scene, { cast: false });
  add(tbox(0.14, 0.9, 1.1, 1), '#aeb6bf', LX, 2.6, 0.55, E.scene, { cast: false });
  const labFrame = []; for (const z of [-0.04, 1.14]) labFrame.push(add(tbox(0.22, 2.2, 0.08, 1), '#ffffff', LX, 1.1, z, E.scene)); labFrame.push(add(tbox(0.22, 0.08, 1.26, 1), '#ffffff', LX, 2.16, 0.55, E.scene));
  for (const x of [LX - 3, LX + 3]) { add(tbox(1.0, 0.05, 0.6, 1), '#ffffff', x, 0.8, -1.6, E.scene); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(box(0.04, 0.8, 0.04), '#9aa0a8', x + a * 0.45, 0.4, -1.6 + b * 0.25, E.scene); }
  const labBox = group(LX - 3, 0.83, -1.6, E.scene); add(tbox(0.34, 0.26, 0.28, 1), '#c89a62', 0, 0.13, 0, labBox);
  lamp(LX - 2, 2.7, 0.5, '#f4f8ff', 2.0, 9, 'lab'); lamp(LX + 2, 2.7, 0.5, '#f4f8ff', 2.0, 9, 'lab');

  // ================= shots =================
  const T = {}; for (let i = 1; i <= 10; i++) T['s' + String(i).padStart(2, '0')] = i === 1 ? 0 : st(i) + 0.03;
  const shots = Object.entries(T).map(([id, start]) => ({ id, start }));
  const shotAt = (t) => { let id = 's01'; for (const [kk, v] of Object.entries(T)) if (t >= v) id = kk; return id; };
  // world clock for the walk (s04): couch -> doorway
  const WALK0 = T.s04 + 0.15, WALK1 = wd(4, 5) + 0.25;
  const walkP = (t) => sm(t, WALK0, WALK1);
  const path = [[-3.3, -1.5], [-2.2, -0.3], [-1.0, 0.55], [-0.15, DZ]];
  const along = (k) => { const n = path.length - 1, f = Math.min(n - 1e-6, k * n), i = Math.floor(f), u = f - i; return [lerp(path[i][0], path[i + 1][0], u), lerp(path[i][1], path[i + 1][1], u)]; };
  const update = (t) => {
    const s = shotAt(t), door_on = s === 's04' && t > wd(4, 4) - 0.15 || s === 's05';
    for (const m of FR) m.material = door_on ? frameGlow : frameM; CEIL.visible = s !== 's06';
    const op = s === 's10' ? 1 : s === 's09' ? EASE.back(ramp(t, wd(9, 3), wd(9, 4) + 0.1)) : 0;
    door.rotation.y = -1.75 * op; inner.visible = op > 0.05; shelfK.visible = op > 0.05;
    const grab = s === 's10' ? sm(t, wd(10, 0) - 0.1, wd(10, 0) + 0.3) : 0;
    const held = s === 's10' && t > wd(10, 0) - 0.12; ketch.visible = !held; handK.visible = held;
    if (held) { const b = EASE.back(ramp(t, wd(10, 0) - 0.12, wd(10, 0) + 0.2)); handK.position.set(4.05 + 0.52, 0.8 + 0.28 * b, -1.0 + 0.2); handK.scale.setScalar(1.6); handK.rotation.set(0, 0.2, -0.15 + 0.1 * Math.sin(t * 9)); }
    for (const m of labFrame) m.material = s === 's07' && t > wd(7, 4) - 0.15 && t < wd(7, 7) + 0.4 ? frameGlow : frameM;
  };

  // ---- cameras ----
  const aim = (tg, Wd, yaw = 0, pitch = 8, fov = 36) => { const hf = 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 0.5625), d = Wd / (2 * Math.tan(hf / 2));
    const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180; return { pos: [tg[0] + Math.sin(y) * Math.cos(p) * d, tg[1] + Math.sin(p) * d, tg[2] + Math.cos(y) * Math.cos(p) * d], look: [...tg], fov }; };
  const k = (t, tg, Wd, yaw, pitch, fov, o = {}) => ({ t, ...aim(tg, Wd, yaw, pitch, fov), ...o });
  const G1 = [1.05, DZ + 0.15];   // Gus in the kitchen, just past the door
  const K = {
    s01: [{ t: 0, pos: [0.3, 1.65, 5.3], look: [2.1, 1.3, -1.0], fov: 50 }, { t: T.s02, pos: [0.4, 1.65, 5.0], look: [2.1, 1.3, -1.0], fov: 48 }],
    s02: [k(T.s02, [G1[0], 1.68, G1[1]], 1.6, 22, 1, 44), k(T.s03, [G1[0], 1.68, G1[1]], 1.45, 16, 1, 44)],
    s03: [k(T.s03, [-3.1, 1.55, -1.4], 3.6, -8, 4, 50), k(T.s04, [-3.1, 1.55, -1.4], 3.3, -4, 4, 50)],
    s04: [{ t: T.s04, pos: [-2.3, 1.75, 4.6], look: [-2.6, 1.3, -1.2], fov: 52 }, { t: WALK1, pos: [-1.7, 1.75, 4.5], look: [-0.5, 1.4, 0.3], fov: 52 }, { t: T.s05, pos: [-1.65, 1.75, 4.45], look: [-0.45, 1.4, 0.35], fov: 50 }],
    s05: [k(T.s05, [-0.1, 1.85, DZ], 3.1, 88, 4, 52), k(T.s06, [-0.1, 1.85, DZ], 2.9, 84, 4, 52)],
    s06: [{ t: T.s06, pos: [-0.2, 9.4, 7.8], look: [-0.2, 0.5, -0.9], fov: 54 }, { t: T.s07, pos: [-0.2, 9.0, 7.5], look: [-0.2, 0.5, -0.9], fov: 52 }],
    s07: [k(T.s07, [LX - 2.0, 1.7, -0.5], 3.8, -16, 4, 52), k(wd(7, 7) + 0.6, [LX + 1.8, 1.7, -0.4], 3.8, 16, 4, 52), k(T.s08, [LX + 2.0, 1.7, -0.4], 3.6, 18, 4, 52)],
    s08: [k(T.s08, [G1[0] + 0.3, 1.65, G1[1] - 0.1], 1.8, 70, 1, 44), k(T.s09, [G1[0] + 0.3, 1.65, G1[1] - 0.1], 1.65, 64, 1, 44)],
    s09: [k(T.s09, [2.6, 1.45, -0.2], 4.2, -14, 4, 50), k(wd(9, 3), [3.9, 1.4, -1.0], 3.4, -18, 4, 50), k(T.s10, [4.6, 1.3, -1.6], 2.6, -20, 3, 48)],
    s10: [k(T.s10, [4.5, 1.5, -1.0], 3.0, -16, 3, 46), k(total, [4.5, 1.5, -1.0], 2.7, -20, 3, 46)],
  };
  const shake = [{ t: T.s05, a: 0.16 }, { t: wd(10, 0) + 0.02, a: 0.22 }];
  const cam = (t) => camKeys(K[shotAt(t)], t, { shake, hand: 0.004, creep: 0.02 });
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const dof = (t) => { const s = shotAt(t), c = cam(t); return { focus: dist(c.pos, c.look), cinf: ['s02', 's08'].includes(s) ? 1.3 : 0.5 }; };

  // ---- light ----
  const HOME = { sky: '#f3e6d6', ground: '#6a5a48', hemi: 1.0, sun: '#fff0d6', sunI: 1.1, az: 200, el: 50, fog: '#2a2420', fogNear: 20, fogFar: 70, skyTop: '#2a3a5a', skyHor: '#e8c9a0',
    sat: 1.1, vig: 0.24, card: '#fff6ec', gain: '#fff5e8', lift: '#040304', grain: 0.02, shadowExt: 8, lamps: { living: 1, kitchen: 1, lab: 0 } };
  const REW = { ...HOME, sat: 0.75, gain: '#ffe9cf', grain: 0.05, sepia: 0.25 };
  const XRAY = { sky: '#b9d4d8', ground: '#22323c', hemi: 0.95, sun: '#cfe8ff', sunI: 0.6, az: 200, el: 50, fog: '#101820', fogNear: 10, fogFar: 40, skyTop: '#0b1218', skyHor: '#1c2b35',
    sat: 0.85, vig: 0.46, card: '#d9ecec', gain: '#e8f6f4', lift: '#060c10', grain: 0.03, shadowExt: 8, lamps: { living: 0.3, kitchen: 0.3, lab: 0 } };
  const LAB = { ...HOME, sky: '#eef2f6', ground: '#9aa0a8', hemi: 1.2, sunI: 0.8, sat: 0.95, gain: '#f4f8ff', lamps: { living: 0, kitchen: 0, lab: 1 } };
  const light = (t) => { const s = shotAt(t); if (s === 's03' || (s === 's04' && t < WALK0 + 0.3)) return REW; if (s === 's05') return XRAY; if (s === 's07') return LAB; return HOME; };

  // ---- cast ----
  const LK = { gus: { skin: E.SKINS[2], hair: '#2a1c16', style: 'spiky', top: '#e0a63a', topKind: 'tee', pants: '#34425e', shoes: '#f0ece4' },
    vol: { skin: E.SKINS[4], hair: '#1e1512', style: 'bun', top: '#4f9a6a', topKind: 'shirt', pants: '#2e3446', shoes: '#3a2a22' } };
  const NW = { 2: 5, 8: 5, 10: 3 }; const talkOn = (t, i) => t > wd(i, 0) - 0.03 && t < we(i, NW[i]) + 0.03 && Math.floor(t * 9) % 2 === 0;
  let HEAD = null;   // world point above Gus's head (for the bubbles)
  const actors = (t) => {
    const s = shotAt(t), A = []; update(t); HEAD = null;
    const gus = (x, z, pose, o = {}) => { A.push(actor({ id: 'gus', look: LK.gus, seed: 45, x, y: o.y ?? 0, z, main: true, pose: alive(t, 45, pose) })); HEAD = [x, (o.y ?? 0) + (pose.mode === 'sit' ? 1.62 : 2.22), z]; };
    if (s === 's01') gus(G1[0], G1[1], { expr: 'think', L: 'temple', R: 'hang', facing: 1, look: Math.sin(t * 1.3) });
    if (s === 's02') gus(G1[0], G1[1], { expr: t < wd(2, 5) ? 'think' : 'shock', L: 'temple', R: t > wd(2, 5) - 0.1 ? 'shrug' : 'hang', facing: Math.sin(t * 2.2) > 0 ? 1 : -1, look: Math.sin(t * 3.1), talk: talkOn(t, 2) });
    if (s === 's03') gus(-3.4, -1.62, { mode: 'sit', tableY: designY(0.45 - 0.25), expr: t > wd(3, 5) - 0.1 ? 'grin' : 'chew', L: 'table', R: t > wd(3, 5) - 0.1 ? 'point' : 'fork', facing: 0, look: 0.3, k: (t * 1.5) % 1 }, { y: 0.25 });
    if (s === 's04') { const p = walkP(t), [x, z] = t < WALK0 ? [-3.4, -1.95] : along(p), walking = t > WALK0 && p < 0.999;
      if (t < WALK0) gus(-3.4, -1.62, { mode: 'sit', tableY: designY(0.2), expr: 'grin', L: 'table', R: 'point', facing: 1, look: 0.6 }, { y: 0.25 });
      else gus(x, z, { mode: walking ? 'walk' : 'stand', step: (t * 1.8) % 1, expr: 'grin', L: 'hang', R: 'hang', facing: 1, look: 0.8 }); }
    if (s === 's05') gus(-0.05, DZ, { expr: 'neutral', L: 'hang', R: 'hang', facing: 1, look: 0.6 });
    if (s === 's06') gus(1.5, 0.1, { expr: 'think', L: 'temple', R: 'hang', facing: 1, look: 0.5 });
    if (s === 's07') { const p = sm(t, T.s07 + 0.3, wd(7, 7) + 0.6), x = lerp(LX - 2.6, LX + 2.4, p), z = lerp(-1.0, 0.55, Math.min(1, p * 2.5)) * (p < 0.6 ? 1 : 1) + (p > 0.6 ? lerp(0, -1.0, (p - 0.6) / 0.4) : 0);
      A.push(actor({ id: 'vol', look: LK.vol, seed: 46, x, y: 0, z, main: true, pose: alive(t, 46, { mode: p > 0.01 && p < 0.99 ? 'walk' : 'stand', step: (t * 1.8) % 1, expr: p > 0.7 ? 'think' : 'neutral', L: 'hold', R: 'hold', hold: { L: 'receipt' }, facing: 1, look: 0.4 }) }));
      if (t > wd(7, 11) - 0.2) A.push(fxCard({ id: 'q7', kind: 'question', args: [], x: x + 0.35, y: 2.25, z: z + 0.1, s: 0.26 })); }
    if (s === 's08') gus(G1[0], G1[1], { expr: t < wd(8, 2) ? 'gasp' : 'angry', L: 'point', R: 'hip', facing: -1, look: -1, talk: talkOn(t, 8) });
    if (s === 's09') { const p = sm(t, T.s09 + 0.1, wd(9, 3)), x = lerp(2.2, 4.05, p), z = lerp(0.3, -1.0, p);
      gus(x, z, { mode: p > 0.02 && p < 0.98 ? 'walk' : 'stand', step: (t * 1.8) % 1, expr: t < wd(9, 3) ? 'bored' : 'think', L: 'hang', R: t > wd(9, 3) ? 'reach' : 'hang', facing: 1, look: 0.9 }); }
    if (s === 's10') { const yes = t > wd(10, 0) - 0.15; gus(4.05, -1.0, { expr: yes ? 'laugh' : 'gasp', L: yes ? 'up' : 'hang', R: yes ? 'reach' : 'point', k: 1, facing: 1, look: 1, talk: talkOn(t, 10) });
      if (yes) A.push(fxCard({ id: 'sp10', kind: 'sparkle', args: [], x: FX - 0.2, y: 1.7, z: FZ + 0.5, s: 0.32 })); }
    return A;
  };

  // ---- 2D overlays: thought bubbles anchored above Gus's head; bubble left behind in the living room ----
  const v3 = new THREE.Vector3(), camR = new THREE.Vector3();
  const projPx = (p) => { v3.set(...p).project(E.camera); return [(v3.x + 1) / 2 * 1080, (1 - v3.y) / 2 * 1920, v3.z]; };
  const OV = {};
  const bubble = (kind) => canvasTex(420, 380, (g, w, h) => {
    g.lineWidth = 12; g.strokeStyle = INK; g.fillStyle = '#ffffff';
    const cloud = () => { g.beginPath(); for (const [x, y, r] of [[140, 130, 95], [230, 105, 100], [310, 150, 85], [270, 225, 90], [160, 235, 90], [95, 185, 75]]) { g.moveTo(x + r, y); g.arc(x, y, r, 0, 7); } };
    cloud(); g.stroke(); cloud(); g.fill();
    for (const [x, y, r] of [[95, 330, 22], [60, 362, 13]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke(); }
    if (kind === 'k') {   // a big ketchup bottle
      g.save(); g.translate(210, 175); g.rotate(-0.12);
      g.fillStyle = RED; g.strokeStyle = INK; g.lineWidth = 9; g.beginPath(); g.moveTo(-48, 100); g.lineTo(-52, -20); g.quadraticCurveTo(-50, -60, -24, -76); g.lineTo(-24, -100); g.lineTo(24, -100); g.lineTo(24, -76); g.quadraticCurveTo(50, -60, 52, -20); g.lineTo(48, 100); g.quadraticCurveTo(0, 116, -48, 100); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#f6f3ec'; rr(g, -30, -126, 60, 30, 8); g.fill(); g.stroke();
      g.fillStyle = '#f6f3ec'; rr(g, -40, -6, 80, 58, 10); g.fill(); g.lineWidth = 5; g.stroke(); g.fillStyle = RED; g.font = '700 21px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText('KETCHUP', 0, 30);
      g.globalAlpha = 0.5; g.fillStyle = '#ffffff'; rr(g, -40, -50, 12, 60, 6); g.fill(); g.restore();
    } else { g.fillStyle = INK; g.font = '700 170px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText('?', 210, 235); }
  });
  const BK = bubble('k'), BQ = bubble('q');
  const ICK = canvasTex(220, 260, (g) => { g.translate(110, 140); g.fillStyle = RED; g.strokeStyle = INK; g.lineWidth = 9; g.beginPath(); g.moveTo(-58, 110); g.lineTo(-62, -20); g.quadraticCurveTo(-60, -66, -28, -84); g.lineTo(-28, -108); g.lineTo(28, -108); g.lineTo(28, -84); g.quadraticCurveTo(60, -66, 62, -20); g.lineTo(58, 110); g.quadraticCurveTo(0, 126, -58, 110); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = '#f6f3ec'; rr(g, -34, -134, 68, 30, 8); g.fill(); g.stroke(); rr(g, -50, -10, 100, 64, 10); g.fill(); g.lineWidth = 5; g.stroke(); g.fillStyle = RED; g.font = '700 26px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText('KETCHUP', 0, 31); });
  const ovShow = (key, cv, p, px0, o = {}) => { let el = OV[key]; if (!el) { el = document.createElement('img'); el.src = cv.toDataURL(); el.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;z-index:1;filter:drop-shadow(0 8px 8px rgba(16,24,32,.35))'; stage.insertBefore(el, document.getElementById('title')); OV[key] = el; }
    const [x, y, z] = projPx(p); if (z > 1) return; const W = px0 * (o.s ?? 1), Hh = W * cv.height / cv.width;
    let L = o.center ? x - W / 2 : x + 20, Tp = o.center ? y - Hh / 2 : y - Hh * 0.95; L = Math.max(60, Math.min(1020 - W, L)); Tp = Math.max(590, Tp);
    el.style.width = W + 'px'; el.style.transform = `translate(${L}px, ${Tp}px)`; el.style.opacity = o.alpha ?? 1; el.dataset.on = '1'; };
  const drawOv = (t) => { for (const el of Object.values(OV)) el.dataset.on = ''; const s = shotAt(t);
    if (!CLEAN && HEAD) {
      if (s === 's01') ovShow('q', BQ, HEAD, 330, { s: EASE.back(ramp(t, 0.0, 0.01)) * (1 + 0.04 * Math.sin(t * 5)) });
      if (s === 's02') ovShow('q', BQ, HEAD, 300, { s: 1 + 0.05 * Math.sin(t * 6) });
      if (s === 's03' && t > wd(3, 5) - 0.25) ovShow('k', BK, HEAD, 420, { s: EASE.back(ramp(t, wd(3, 5) - 0.25, wd(3, 5) + 0.1)) });
      if (s === 's04') ovShow('k', BK, HEAD, 380, { s: 1 + 0.03 * Math.sin(t * 5) });
      if (s === 's06') ovShow('q', BQ, HEAD, 280, { s: 1 });
    }
    if (!CLEAN && s === 's06') { const p = [-3.4, 1.6, -2.0]; ovShow('kL', BK, p, 330, { center: true, s: (1 + 0.04 * Math.sin(t * 3)) * EASE.back(ramp(t, T.s06, T.s06 + 0.3)) }); }
    for (const el of Object.values(OV)) if (!el.dataset.on) el.style.opacity = 0; };

  // ---- the scene board (s05) and the chart (s07) ----
  const drawBoard = (t) => { const s = shotAt(t), on = !CLEAN && (s === 's05' || s === 's07'); boardEl.style.opacity = on ? 1 : 0; if (!on) return;
    const g = boardEl.getContext('2d'), W = 820, Hh = 560; g.clearRect(0, 0, W, Hh);
    if (s === 's05') { boardEl.style.top = '330px';
      const a = sm(t, T.s05 + 0.05, T.s05 + 0.35); g.globalAlpha = a; g.fillStyle = 'rgba(16,24,32,.88)'; rr(g, 6, 6, W - 12, Hh - 12, 36); g.fill(); g.strokeStyle = MINT; g.lineWidth = 6; g.stroke(); g.globalAlpha = 1;
      const card = (x, k, lab, room, icon) => { if (k <= 0) return; g.save(); g.globalAlpha = Math.min(1, k * 2); g.translate(x, 300); g.scale(0.85 + 0.15 * EASE.back(k), 0.85 + 0.15 * EASE.back(k));
        g.fillStyle = SOFT; rr(g, -175, -220, 350, 420, 26); g.fill(); g.strokeStyle = INK; g.lineWidth = 9; g.stroke();
        g.fillStyle = INK; rr(g, -175, -220, 350, 80, 26); g.fill(); g.fillStyle = SOFT; g.font = '700 46px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText(lab, 0, -165);
        g.fillStyle = INK; g.font = '700 46px "Space Grotesk", Inter'; g.fillText(room, 0, 170); icon(); g.restore(); };
      const ketchIcon = () => { g.drawImage(ICK, -110, -130, 220, 260); };
      const qIcon = () => { g.fillStyle = INK; g.font = '700 200px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText('?', 0, 90); };
      card(205, ramp(t, T.s05 + 0.2, T.s05 + 0.5), 'SCENE 1', 'LIVING ROOM', ketchIcon);
      card(615, ramp(t, wd(5, 7) - 0.2, wd(5, 7) + 0.1), 'SCENE 2', 'KITCHEN', qIcon);
      if (t > wd(5, 7) - 0.2) { g.fillStyle = MINT; g.beginPath(); g.moveTo(395, 280); g.lineTo(425, 300); g.lineTo(395, 320); g.fill(); }
    }
    if (s === 's07') { boardEl.style.top = '480px';
      const a = sm(t, wd(7, 8) - 0.3, wd(7, 8)); if (a <= 0) { boardEl.style.opacity = 0; return; } g.globalAlpha = a; g.fillStyle = 'rgba(16,24,32,.86)'; rr(g, 6, 6, W - 12, 370, 36); g.fill(); g.strokeStyle = MINT; g.lineWidth = 6; g.stroke(); g.globalAlpha = 1;
      g.fillStyle = SOFT; g.font = '700 44px "Space Grotesk", Inter'; g.textAlign = 'left'; g.fillText('FORGOT MORE...', 40, 70);
      const rows = [{ y: 100, lab: 'THROUGH A DOOR', col: '#ff5a4a', len: 0.92, t0: wd(7, 8) }, { y: 222, lab: 'SAME WALK, ONE ROOM', col: MINT, len: 0.5, t0: wd(7, 8) }];
      for (const R of rows) { const kb = EASE.smooth(ramp(t, R.t0, R.t0 + 0.6)); g.fillStyle = R.col; g.font = '700 40px "Space Grotesk", Inter'; g.fillText(R.lab, 40, R.y + 34);
        g.fillStyle = 'rgba(243,245,242,.12)'; rr(g, 40, R.y + 52, W - 80, 50, 25); g.fill(); if (kb > 0.02) { g.fillStyle = R.col; rr(g, 40, R.y + 52, Math.max(50, (W - 80) * R.len * kb), 50, 25); g.fill(); g.strokeStyle = INK; g.lineWidth = 5; g.stroke(); } } }
  };

  // ---- text ----
  const M_ = (a, cls = '', fs = 120) => `<span class="mid ${cls}" style="font-size:${fs}px">${a}</span>`;
  const ui = (t) => {
    const s = shotAt(t), o = { capY: 1440 };
    if (s === 's01') { o.title = M_('WHY AM', '', 130) + M_('I HERE?', 'y', 140); o.titleK = 1; }
    if (s === 's03') { o.title = M_('10 SECONDS', 'w', 104) + M_('EARLIER', '', 104); o.titleK = (t - T.s03) / 0.3; }
        if (s === 's05') { o.flash = 0.45 * Math.max(0, 1 - (t - T.s05) / 0.35); o.flashCol = MINT; }
    if (s === 's06' && t > wd(6, 4) - 0.1) { o.title = M_('LEFT BEHIND', 'r', 124); o.titleK = (t - wd(6, 4) + 0.1) / 0.3; }
    if (s === 's07') { o.title = M_('NOTRE DAME', '', 116) + '<span class="mid s" style="font-size:56px;margin-top:14px">UNIVERSITY MEMORY TESTS</span>'; o.titleK = (t - T.s07) / 0.3; }
    if (s === 's10' && t > wd(10, 0) - 0.1) { o.title = M_('KETCHUP!', 'r', 160); o.titleK = (t - wd(10, 0) + 0.1) / 0.3; }
    if (s === 's05') o.capY = 1440;
    if (s === 's07') o.capY = 1450;
    rewEl.style.opacity = !CLEAN && s === 's03' && t < T.s03 + 0.6 ? 0.9 * (1 - ramp(t, T.s03 + 0.25, T.s03 + 0.6)) : 0;
    const q = s === 's05' ? ramp(t, T.s05 - 0.02, T.s05 + 0.45) : -1;
    scanEl.style.opacity = !CLEAN && q > 0 && q < 1 ? 1 : 0; scanEl.style.top = (q * 1920 - 7) + 'px';
    drawOv(t); drawBoard(t);
    return o;
  };
  const KEY = ['kitchen', 'ketchup', 'door', 'doorway', 'scene', 'living', 'forget', 'fine'];
  return { shots, cam, dof, light, update, actors, ui, KEY, SPEAKERS: { gus: '#FFC27A' } };
}
