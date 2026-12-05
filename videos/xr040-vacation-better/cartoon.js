// xr040-vacation-better (X-Ray Everyday, Brand Bible season 1 #8): your vacation looked better in your imagination.
// Reality (the dream beach: golden sun, palms, Brenda in shades, "Paradise, baby!") -> Break (same beach for real: grey,
// rain blowing sideways, she shouts) -> X-Ray (Reality Freeze: the rain stops mid-air, ROSY VIEW; the brain's highlight reel
// is a film strip with only sunny frames) -> the study (cyclists on a 3-week California tour: before / during in the rain /
// a month later, bars high-low-high) -> Reveal (Brenda home: "Best. Trip. EVER!"; the brain cuts the bad parts before AND
// after; push into the framed beach photo -> back to the dream beach = loop).
// Facts: Mitchell, Thompson, Peterson & Cronk 1997 (J. Exp. Soc. Psychol. 33(4):421-448), "rosy view": Europe trip,
// Thanksgiving vacation, 3-week California bicycle trip; anticipation and recollection more positive than the experience;
// cyclists' on-trip accounts: rain, unamusing companions, exhaustion; rosier a month later. No Exi. Narrator xr4 + Brenda xr9.
import { props, room } from '../../engine/cartoon/sets.js';

const F = new FontFace('Space Grotesk', 'url(../../assets/fonts/SpaceGrotesk-700.ttf)', { weight: '700' });
try { await F.load(); document.fonts.add(F); } catch (e) { console.warn('font', e); }
const css = document.createElement('style');
css.textContent = `
#title{font-family:'Space Grotesk',Inter,sans-serif;font-weight:700;letter-spacing:-2px;-webkit-text-stroke:16px #101820}
#title .y{color:#86E8DB} #title .w{color:#D7A968} #title .p{color:#ff9fc2}
#cap{text-transform:lowercase;font-weight:800;font-size:72px;letter-spacing:0;-webkit-text-stroke:12px #101820;text-shadow:0 8px 18px rgba(16,24,32,.55)}
#cap .y{color:#86E8DB}
#reel{position:absolute;left:0;top:1150px;width:1080px;height:420px;z-index:2;opacity:0;pointer-events:none;overflow:hidden;transform:scale(.8);transform-origin:50% 0}
#rate{position:absolute;left:110px;top:370px;width:860px;height:420px;transform:scale(.78);transform-origin:50% 0;z-index:2;opacity:0;pointer-events:none}
#scan{position:absolute;left:0;width:1080px;height:14px;background:linear-gradient(#86E8DB00,#86E8DB,#F3F5F2,#86E8DB,#86E8DB00);box-shadow:0 0 40px 12px rgba(134,232,219,.55);opacity:0;z-index:2}`;
document.head.appendChild(css);
const stage = document.getElementById('stage');
const mk = (id) => { const el = document.createElement('div'); el.id = id; stage.insertBefore(el, document.getElementById('title')); return el; };
const reelEl = mk('reel'), rateEl = mk('rate'), scanEl = mk('scan');
const CLEAN = new URLSearchParams(location.search).get('clean');

export default function story(E, tm) {
  const { THREE, P, add, tbox, box, group, mat, glow, lamp, actor, fxCard, alive, camKeys, EASE, clamp, lerp } = E;
  const { st, wd, we, total } = tm;
  const X = props(E);
  const ramp = (t, a, b) => clamp((t - a) / (b - a));
  const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); draw(g, w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return { c, g, t }; };
  const cyl = (r0, r1, h, n = 20) => new THREE.CylinderGeometry(r0, r1, h, n);
  const INK = '#101820', MINT = '#86E8DB', SOFT = '#F3F5F2', WARM = '#D7A968';

  // ================= THE BEACH (origin): sand, sea, palms, a lounger + parasol =================
  const sand = add(tbox(40, 0.1, 30, 1), mat({ map: P.plaster(4001, 40), color: '#f2d79a', rep: [8, 6] }), 0, -0.05, 4, E.scene, { cast: false });
  const seaM = new THREE.MeshToonMaterial({ color: '#2fc1c9' });
  const sea = add(tbox(80, 0.05, 40, 1), seaM, 0, 0.0, -24, E.scene, { cast: false });
  const foam = add(tbox(80, 0.02, 0.35, 1), '#f3fbff', 0, 0.03, -4.05, E.scene, { cast: false });
  const palm = (x, z, h, lean, s = 1) => { const g = group(x, 0, z, E.scene); const tr = group(0, 0, 0, g); tr.rotation.z = lean;
    for (let i = 0; i < 6; i++) add(cyl(0.11 * s - i * 0.008, 0.13 * s - i * 0.008, h / 6, 10), i % 2 ? '#8a6a3a' : '#a07a44', 0, h / 12 + i * h / 6, 0, tr);
    for (let i = 0; i < 6; i++) { const lf = group(0, h, 0, tr); lf.rotation.y = i * Math.PI / 3; const l = add(new THREE.ConeGeometry(0.16 * s, 1.5 * s, 4), '#3f9a4a', 0, 0, 0.7 * s, lf); l.rotation.x = Math.PI / 2 + 0.45; l.scale.set(1, 1, 0.25); }
    add(new THREE.SphereGeometry(0.1 * s, 10, 8), '#6b4a22', 0.12, h - 0.12, 0.05, tr); return g; };
  palm(-2.6, -1.8, 3.2, 0.18); palm(2.9, -2.4, 3.6, -0.22); palm(-4.4, 0.6, 2.9, 0.1, 0.9); palm(4.6, 0.4, 3.0, -0.12, 0.9);
  const lounger = group(1.3, 0, 0.3, E.scene); add(tbox(0.6, 0.06, 1.7, 1), '#f3f5f2', 0, 0.32, 0, lounger); const lb = add(tbox(0.6, 0.06, 0.7, 1), '#f3f5f2', 0, 0.55, -0.92, lounger); lb.rotation.x = 0.7;
  for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(box(0.04, 0.3, 0.04), '#c9ccd2', a * 0.26, 0.15, b * 0.75, lounger);
  const towel = add(tbox(0.55, 0.012, 1.4, 1), mat({ map: P.fabric(4002, '#ff7aa8', '#fff3f8'), rep: [1, 2] }), 1.3, 0.36, 0.45, E.scene, { cast: false });
  const parasol = group(2.15, 0, -0.1, E.scene); add(cyl(0.025, 0.025, 2.2, 8), '#f3f5f2', 0, 1.1, 0, parasol);
  const canopy = add(new THREE.ConeGeometry(1.0, 0.45, 12, 1, true), mat('#ff7aa8', { side: THREE.DoubleSide }), 0, 2.15, 0, parasol, { cast: false });
  const drink = group(0.7, 0, 0.85, E.scene); add(tbox(0.3, 0.42, 0.3, 1), '#c9a46a', 0, 0.21, 0, drink); X.glass(drink, 0, 0.42, 0, '#ff9a3a');
  const sunDisk = add(new THREE.SphereGeometry(3.2, 24, 16), glow('#fff0a8', 1.6), 6, 7, -60, E.scene, { cast: false, noink: true });
  lamp(0, 3, 3, '#ffe2b0', 1.2, 12, 'beach');
  // rain: thin streaks around the action, blown sideways (beach + road)
  const RN = 220, rainM = new THREE.MeshBasicMaterial({ color: '#d8e8f4', transparent: true, opacity: 0.75, fog: false });
  const rain = []; for (let i = 0; i < RN; i++) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.34, 0.012), rainM); m.rotation.z = 0.55; m.visible = false; m.userData.ndSkip = true; m.castShadow = false; E.scene.add(m);
    rain.push({ m, x: (Math.sin(i * 12.9898) * 43758.5453 % 1 + 1) % 1, y: (Math.sin(i * 78.233) * 12345.678 % 1 + 1) % 1, z: (Math.sin(i * 37.719) * 9876.54 % 1 + 1) % 1 }); }

  // ================= THE ROAD (x = 40): coastal highway, guard rail, three cyclists =================
  const RX = 40;
  add(tbox(30, 0.1, 30, 1), mat({ map: P.plaster(4003, 80), color: '#c9b47a', rep: [6, 6] }), RX, -0.06, 2, E.scene, { cast: false });
  add(tbox(30, 0.02, 3.2, 1), '#4a4e56', RX, 0.0, -0.2, E.scene, { cast: false });
  for (let i = -6; i <= 6; i++) add(tbox(0.9, 0.012, 0.1, 1), '#f2d07a', RX + i * 1.8, 0.015, -0.2, E.scene, { cast: false });
  for (let i = -8; i <= 8; i++) add(box(0.08, 0.5, 0.08), '#9aa0a8', RX + i * 1.2, 0.25, -2.0, E.scene);
  add(tbox(20, 0.12, 0.05, 1), '#c9ccd2', RX, 0.45, -2.0, E.scene);
  add(tbox(80, 0.05, 40, 1), seaM, RX, -0.4, -24, E.scene, { cast: false });
  for (const [dx, h] of [[-6, 2.4], [-2.5, 1.6], [3, 2.9], [7, 1.9]]) { const hill = add(new THREE.SphereGeometry(h * 1.6, 16, 10), '#7a9a5a', RX + dx, -h * 0.6, -9, E.scene, { cast: false }); hill.scale.set(1.6, 1, 0.8); }
  const BK = [{ x: RX - 1.3, c: '#d6273a' }, { x: RX + 0.1, c: '#2f6fd6' }, { x: RX + 1.5, c: '#e8a030' }];
  for (const b of BK) X.bike(E.scene, b.x + 0.35, 0, -0.05, 0.0, b.c, 0.95);
  lamp(RX, 3, 2, '#ffe2b0', 1.0, 12, 'road');

  // ================= HOME (x = 80): living room, framed beach photo =================
  const HX = 80, HZ = 0;
  room(E, E.scene, HX, HZ, { w: 6.4, d: 5, h: 2.7, floor: mat({ map: P.planks(4004), rep: [4, 3], color: '#c89868' }),
    wallTop: mat({ map: P.wallpaper(4005, '#e9b8a0', '#efc2ac', 'rgba(255,255,255,.18)'), rep: [5, 2] }), wainH: 0.9, wallLow: mat('#7a5a8a'), ceil: '#f2e8dc' });
  add(tbox(14, 0.1, 12, 1), mat({ map: P.planks(4004), rep: [6, 6], color: '#a8784c' }), HX, -0.07, HZ + 2.5 + 6, E.scene, { cast: false });
  add(tbox(14, 0.3, 12, 1), '#3a2a30', HX, 2.95, HZ + 2.5 + 6, E.scene, { cast: false });
  const photoC = canvasTex(600, 420, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#ff9a5a'); gr.addColorStop(0.5, '#ffd27a'); gr.addColorStop(0.56, '#2fc1c9'); gr.addColorStop(0.75, '#2fc1c9'); gr.addColorStop(0.76, '#f2d79a'); gr.addColorStop(1, '#f2d79a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff0a8'; g.beginPath(); g.arc(w * 0.66, h * 0.44, 46, 0, 7); g.fill();
    g.strokeStyle = '#6b4a22'; g.lineWidth = 16; g.beginPath(); g.moveTo(110, h); g.quadraticCurveTo(140, 220, 110, 120); g.stroke(); g.fillStyle = '#3f9a4a';
    for (let i = 0; i < 6; i++) { g.save(); g.translate(110, 120); g.rotate(i * 1.05); g.beginPath(); g.ellipse(48, 0, 56, 12, 0, 0, 7); g.fill(); g.restore(); }
    g.fillStyle = '#ff7aa8'; g.beginPath(); g.arc(w * 0.42, h * 0.82, 26, 0, 7); g.fill(); g.fillRect(w * 0.42 - 20, h * 0.86, 40, 50); });
  const PH = { x: HX - 0.2, y: 1.65, z: HZ - 2.42 };
  add(tbox(1.32, 0.98, 0.05, 1), '#f3f5f2', PH.x, PH.y, PH.z, E.scene); add(new THREE.PlaneGeometry(1.2, 0.84), new THREE.MeshBasicMaterial({ map: photoC.t, fog: false }), PH.x, PH.y, PH.z + 0.03, E.scene, { cast: false, noink: true });
  X.booth(E.scene, HX - 0.2, HZ - 1.75, 0, { w: 2.0, col: '#3f6f7a' });
  X.plant(E.scene, HX + 2.5, HZ - 2.0, 1.0); X.frame(E.scene, HX + 1.6, 1.7, HZ - 2.42, 0, 0.42, 0.52, 4006);
  const suitcase = group(HX + 1.25, 0, HZ - 1.2, E.scene); add(tbox(0.5, 0.66, 0.24, 1), '#e86e4a', 0, 0.36, 0, suitcase); add(box(0.2, 0.1, 0.04), '#3a2a22', 0, 0.74, 0, suitcase);
  for (const [cx, cy, cc] of [[-0.12, 0.45, '#f2c14a'], [0.1, 0.3, MINT]]) add(box(0.14, 0.1, 0.01), cc, cx, cy, 0.125, suitcase, { cast: false });
  lamp(HX - 1.6, 2.2, HZ - 0.5, '#ffd9a8', 2.0, 6, 'home'); lamp(HX + 1.5, 2.2, HZ + 0.8, '#ffd9a8', 1.4, 6, 'home');

  // ================= shots =================
  const T = {}; for (let i = 1; i <= 11; i++) T['s' + String(i).padStart(2, '0')] = i === 1 ? 0 : st(i) + 0.03;
  T.s11b = wd(11, 6) - 0.05;                                        // "Before AND after": back to the dream (loop)
  const shots = Object.entries(T).map(([id, start]) => ({ id, start }));
  const shotAt = (t) => { let id = 's01'; for (const [kk, v] of Object.entries(T)) if (t >= v) id = kk; return id; };
  const aim = (tg, Wd, yaw = 0, pitch = 8, fov = 36) => { const hf = 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 0.5625), d = Wd / (2 * Math.tan(hf / 2));
    const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180; return { pos: [tg[0] + Math.sin(y) * Math.cos(p) * d, tg[1] + Math.sin(p) * d, tg[2] + Math.cos(y) * Math.cos(p) * d], look: [...tg], fov }; };
  const k = (t, tg, Wd, yaw, pitch, fov, o = {}) => ({ t, ...aim(tg, Wd, yaw, pitch, fov), ...o });
  const BR = { x: 0.15, z: 0.9 };
  const F0 = [k(0, [0.45, 1.35, 0.45], 2.8, 12, 3, 52), k(T.s02, [0.4, 1.38, 0.5], 2.6, 9, 3, 52)];
  const FREEZE = T.s05 + 0.05;
  const K = {
    s01: F0,
    s02: [k(T.s02, [BR.x, 1.62, BR.z], 1.45, -10, 2, 44), k(T.s03, [BR.x, 1.64, BR.z], 1.28, -6, 2, 44)],
    s03: [k(T.s03, [0.4, 1.35, 0.3], 3.6, 12, 3, 52), k(T.s04, [0.4, 1.35, 0.4], 3.3, 14, 3, 52)],
    s04: [k(T.s04, [BR.x, 1.55, BR.z], 1.8, 16, 2, 46), k(T.s05, [BR.x, 1.57, BR.z], 1.6, 20, 2, 46)],
    s05: [k(T.s05, [0.6, 1.5, 0.3], 4.2, -18, 8, 52), k(T.s06, [0.6, 1.5, 0.4], 3.9, -22, 8, 52)],
    s06: [k(T.s06, [BR.x, 1.25, BR.z], 2.4, 30, 4, 50), k(T.s07, [BR.x, 1.27, BR.z], 2.2, 34, 4, 50)],
    s07: [k(T.s07, [RX + 0.2, 1.1, 0.3], 5.4, 8, 6, 52), k(T.s08, [RX + 0.2, 1.1, 0.3], 5.0, 4, 6, 52)],
    s08: [k(T.s08, [RX + 0.15, 1.35, 0.3], 4.6, -10, 5, 50), k(T.s09, [RX + 0.15, 1.35, 0.3], 4.3, -14, 5, 50)],
    s09: [k(T.s09, [RX + 0.15, 1.35, 0.3], 4.8, 14, 6, 50), k(T.s10, [RX + 0.15, 1.35, 0.3], 4.5, 18, 6, 50)],
    s10: [k(T.s10, [HX + 0.3, 1.45, HZ - 0.6], 2.3, -12, 3, 46), k(T.s11, [HX + 0.3, 1.47, HZ - 0.6], 2.05, -8, 3, 46)],
    s11: [k(T.s11, [PH.x, 1.5, HZ - 1.0], 3.0, 8, 4, 50), k(T.s11b, [PH.x, PH.y, PH.z], 1.5, 2, 0, 44)],
    s11b: [k(T.s11b, [0.45, 1.38, 0.5], 2.65, 10, 3, 52), { ...F0[0], t: total }],
  };
  const shake = [{ t: wd(4, 3) + 0.05, a: 0.35 }, { t: FREEZE, a: 0.2 }, { t: wd(10, 2) + 0.05, a: 0.25 }];
  const where = (s) => (s === 's07' || s === 's08' || s === 's09') ? 'road' : (s === 's10' || s === 's11') ? 'home' : 'beach';
  const cam = (t) => { const s = shotAt(t); const c = camKeys(K[s], t, { shake, hand: 0.004, creep: 0.02 });
    return where(s) === 'home' ? E.keepInside(c, [HX - 3.0, 0.2, HZ - 2.3], [HX + 3.0, 2.5, HZ + 2.4]) : c; };
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const dof = (t) => { const s = shotAt(t), c = cam(t); return { focus: dist(c.pos, K[s][0].look), cinf: s === 's02' || s === 's04' || s === 's10' ? 1.5 : 0.7 }; };
  const frozen = (t) => t >= FREEZE && t < T.s07;
  const rainy = (t) => { const s = shotAt(t); return s === 's03' || s === 's04' || s === 's05' || s === 's06' || s === 's08'; };

  // ================= light =================
  const DREAM = { sky: '#fff2d8', ground: '#e8c890', hemi: 1.25, sun: '#ffe2a8', sunI: 1.0, az: 210, el: 34, fog: '#ffd2a8', fogNear: 25, fogFar: 90, skyTop: '#ff9a6a', skyHor: '#ffe2a0',
    sat: 1.25, vig: 0.2, card: '#fff8ee', gain: '#fff0dc', lift: '#000000', grain: 0.015, shadowExt: 9, lamps: { beach: 1, road: 0, home: 0 } };
  const STORM = { sky: '#c9d2da', ground: '#6a6e70', hemi: 1.0, sun: '#d8e0e8', sunI: 0.25, az: 200, el: 50, fog: '#8a96a2', fogNear: 10, fogFar: 45, skyTop: '#5a6672', skyHor: '#9aa6b2',
    sat: 0.7, vig: 0.38, card: '#e4eaee', gain: '#dfe8ee', lift: '#05080c', grain: 0.035, shadowExt: 8, lamps: { beach: 0.2, road: 0.2, home: 0 } };
  const XRAY = { ...STORM, hemi: 0.85, card: '#eef6f6', gain: '#d4ecec', lift: '#06101a', sat: 0.62, vig: 0.52, grain: 0.03 };
  const ROAD = { ...DREAM, skyTop: '#6aaee0', skyHor: '#d8ecf8', fog: '#cfe3f0', sat: 1.08, card: '#ffffff', gain: '#fffaf2', lamps: { beach: 0, road: 1, home: 0 } };
  const GOLD = { ...DREAM, skyTop: '#ffb07a', skyHor: '#ffe6b0', sat: 1.2, gain: '#fff0d8', lamps: { beach: 0, road: 1, home: 0 } };
  const HOME = { sky: '#ffe6cc', ground: '#5a4040', hemi: 1.05, sun: '#ffd9b0', sunI: 0.5, az: 200, el: 30, fog: '#5a4a5a', fogNear: 30, fogFar: 90, skyTop: '#ffb07a', skyHor: '#ffe6b0',
    sat: 1.12, vig: 0.26, card: '#ffffff', gain: '#fff6ec', lift: '#000000', grain: 0.02, shadowExt: 7, lamps: { beach: 0, road: 0, home: 1 } };
  const light = (t) => { const s = shotAt(t);
    if (frozen(t)) return XRAY; if (s === 's03' || s === 's04') return STORM; if (s === 's07') return ROAD; if (s === 's08') return { ...STORM, lamps: { beach: 0, road: 0.3, home: 0 } };
    if (s === 's09') return GOLD; if (s === 's10' || s === 's11') return HOME; return DREAM; };

  // ================= world animation =================
  const update = (t) => { const s = shotAt(t), w = where(s), on = rainy(t), tt = frozen(t) ? FREEZE : t;
    const c0 = w === 'road' ? [RX + 0.1, 0, 0.3] : [0.5, 0, 0.5];
    for (const r of rain) { r.m.visible = on; if (!on) continue; const y = 3.2 - ((r.y * 3.2 + tt * 7.5) % 3.2), wind = (tt * 4.2 + r.x * 6) % 6;
      r.m.position.set(c0[0] - 3 + wind, y, c0[2] - 1.5 + r.z * 3.6); }
    rainM.color.set(frozen(t) ? MINT : '#d8e8f4');
    seaM.color.set(w === 'beach' && !(s === 's01' || s === 's02' || s === 's11b') ? '#4a6a78' : '#2fc1c9');
    sunDisk.visible = s === 's01' || s === 's02' || s === 's11b';
    canopy.rotation.z = rainy(t) && w === 'beach' ? (frozen(t) ? 0.9 : 0.8 + 0.15 * Math.sin(t * 9)) : 0;
    canopy.position.y = rainy(t) && w === 'beach' ? 2.25 : 2.15;
  };

  // ================= cast =================
  const LK = {
    beach: { skin: E.SKINS[3], hair: '#3a2216', style: 'pony', top: '#ff7aa8', topKind: 'blouse', pants: '#2fa8b0', shoes: '#f2d07a', shades: true },
    wet: { skin: E.SKINS[3], hair: '#3a2216', style: 'long', top: '#c9628a', topKind: 'blouse', pants: '#2a7a82', shoes: '#c9a04a' },
    home: { skin: E.SKINS[3], hair: '#3a2216', style: 'pony', top: '#f2c14a', topKind: 'sweater', pants: '#34425e', shoes: '#f0ece4' },
    c1: { skin: E.SKINS[1], hair: '#c7642e', style: 'short', top: '#d6273a', topKind: 'tee', pants: '#2a2a32', shoes: '#f0ece4', beard: '#c7642e' },
    c2: { skin: E.SKINS[5], hair: '#1e1512', style: 'bun', top: '#2f6fd6', topKind: 'tee', pants: '#2a2a32', shoes: '#f0ece4' },
    c3: { skin: E.SKINS[0], hair: '#e0c070', style: 'side', top: '#e8a030', topKind: 'tee', pants: '#2a2a32', shoes: '#f0ece4', glasses: '#2a2430' },
  };
  const actors = (t) => {
    const s = shotAt(t), A = [], tl = frozen(t) ? FREEZE : t;
    const brenda = (look, x, z, pose) => A.push(actor({ id: 'brenda', look, seed: 40, x, y: 0, z, main: true, pose: alive(tl, 40, { ...pose }) }));
    if (s === 's01' || s === 's02' || s === 's11b') {
      const sq = s === 's02';
      brenda(LK.beach, BR.x, BR.z, { expr: sq ? 'laugh' : 'happy', L: 'up', R: sq ? 'up' : 'hold', hold: sq ? {} : { R: 'glass' }, facing: 0, look: 0.2, talk: sq ? 1 : 0 });
      A.push(fxCard({ id: 'sp1', kind: 'sparkle', args: [], x: BR.x + 0.55, y: 2.0 + Math.sin(t * 5) * 0.04, z: BR.z + 0.2, s: 0.18 }));
    }
    if (s === 's03' || s === 's04' || (frozen(t) && s !== 's07')) {
      const sh = s === 's04' || frozen(t);
      brenda(LK.wet, BR.x, BR.z, { expr: sh ? 'shout' : 'shock', L: sh ? 'up' : 'cheek', R: sh ? 'up' : 'cheek', facing: 0, look: -0.3, talk: s === 's04' ? 1 : 0 });
      if (sh) A.push(fxCard({ id: 'ex', kind: 'exclaim', args: [], x: BR.x + 0.5, y: 2.05, z: BR.z + 0.2, s: 0.2 }));
    }
    if (s === 's07' || s === 's08' || s === 's09') {
      const wet = s === 's08', gold = s === 's09';
      const ex = wet ? 'annoyed' : gold ? 'laugh' : 'smile';
      ['c1', 'c2', 'c3'].forEach((id, i) => { A.push(actor({ id, look: LK[id], seed: 70 + i, x: BK[i].x, y: 0, z: 0.25, main: i === 1, pose: alive(t, 70 + i, { expr: wet ? ['annoyed', 'furious', 'sad'][i] : ex, L: 'hold', R: gold && i === 1 ? 'up' : 'hang', facing: i === 0 ? 1 : i === 2 ? -1 : 0, look: 0 }) }));
        if (wet) A.push(fxCard({ id: 'sw' + i, kind: 'sweat', args: [], x: BK[i].x + 0.25, y: 1.72, z: 0.4, s: 0.13 })); });
      if (wet) A.push(fxCard({ id: 'vein', kind: 'vein', args: [], x: BK[1].x + 0.28, y: 1.95, z: 0.4, s: 0.15 }));
    }
    if (s === 's10') {
      const yell = s === 's10' && t > wd(10, 2) - 0.1;
      brenda(LK.home, HX + 0.3, HZ - 0.6, { expr: s === 's10' ? 'laugh' : 'smile', L: yell ? 'up' : 'hip', R: 'hold', hold: { R: 'phone' }, facing: 0, look: 0.1, talk: s === 's10' ? 1 : 0 });
    }
    return A;
  };

  // ================= overlays: highlight reel, before / during / after bars =================
  const sunF = (x, y) => `<rect x="${x}" y="${y}" width="230" height="170" rx="14" fill="#ffd27a"/><rect x="${x}" y="${y + 105}" width="230" height="65" rx="0" fill="#2fc1c9"/><circle cx="${x + 150}" cy="${y + 70}" r="30" fill="#fff6c8"/>`;
  const drinkF = (x, y) => `<rect x="${x}" y="${y}" width="230" height="170" rx="14" fill="#ff9fc2"/><path d="M${x + 80} ${y + 40} L${x + 150} ${y + 40} L${x + 125} ${y + 120} L${x + 105} ${y + 120} Z" fill="#ff9a3a" stroke="#101820" stroke-width="7"/><line x1="${x + 135}" y1="${y + 20}" x2="${x + 120}" y2="${y + 60}" stroke="#101820" stroke-width="7"/>`;
  const palmF = (x, y) => `<rect x="${x}" y="${y}" width="230" height="170" rx="14" fill="#86E8DB"/><path d="M${x + 110} ${y + 170} Q${x + 125} ${y + 100} ${x + 110} ${y + 60}" stroke="#6b4a22" stroke-width="14" fill="none"/><ellipse cx="${x + 80}" cy="${y + 55}" rx="45" ry="12" fill="#3f9a4a"/><ellipse cx="${x + 145}" cy="${y + 52}" rx="45" ry="12" fill="#3f9a4a"/>`;
  const rainF = (x, y) => `<rect x="${x}" y="${y}" width="230" height="170" rx="14" fill="#5a6672"/>${[0, 1, 2, 3, 4].map((i) => `<line x1="${x + 30 + i * 42}" y1="${y + 30}" x2="${x + 10 + i * 42}" y2="${y + 130}" stroke="#d8e8f4" stroke-width="6"/>`).join('')}<line x1="${x + 20}" y1="${y + 20}" x2="${x + 210}" y2="${y + 150}" stroke="#e2574c" stroke-width="16" stroke-linecap="round"/><line x1="${x + 210}" y1="${y + 20}" x2="${x + 20}" y2="${y + 150}" stroke="#e2574c" stroke-width="16" stroke-linecap="round"/>`;
  const drawReel = (t) => { const s = shotAt(t), on = s === 's06' && !CLEAN; reelEl.style.opacity = on ? 1 : 0; if (!on) return;
    const q = ramp(t, T.s06 + 0.1, we(6, 9)), off = -q * 520, cut = t > wd(6, 7) - 0.1;
    const frames = [sunF, drinkF, palmF, cut ? null : rainF, sunF, drinkF, palmF];
    let body = ''; frames.forEach((f, i) => { const x = 40 + i * 270 + off; if (f) body += f(x, 120); else body += `<text x="${x + 115}" y="230" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="44" fill="#e2574c">CUT</text>`; });
    let holes = ''; for (let i = 0; i < 26; i++) { holes += `<rect x="${i * 44 + 8 + (off % 44)}" y="64" width="24" height="30" rx="6" fill="#F3F5F2"/><rect x="${i * 44 + 8 + (off % 44)}" y="318" width="24" height="30" rx="6" fill="#F3F5F2"/>`; }
    reelEl.innerHTML = `<svg width="1080" height="420"><rect x="0" y="50" width="1080" height="312" fill="#101820"/>${holes}${body}</svg>`; };
  const drawRate = (t) => { const s = shotAt(t), on = (s === 's08' || s === 's09') && !CLEAN; rateEl.style.opacity = on ? 1 : 0; if (!on) return;
    const v = [0.86, s === 's08' ? 0.36 * EASE.easeOut(ramp(t, wd(8, 2), wd(8, 2) + 0.5)) : 0.36, s === 's09' ? 0.9 * EASE.easeOut(ramp(t, wd(9, 3), wd(9, 3) + 0.5)) : 0];
    const bar = (i, lab, col) => `<rect x="${60 + i * 270}" y="${330 - v[i] * 260}" width="200" height="${v[i] * 260}" rx="18" fill="${col}" stroke="#101820" stroke-width="9"/>
      <text x="${160 + i * 270}" y="395" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="52" fill="#F3F5F2" stroke="#101820" stroke-width="11" paint-order="stroke">${lab}</text>`;
    rateEl.innerHTML = `<svg width="860" height="420"><rect x="0" y="0" width="860" height="420" rx="40" fill="#101820" fill-opacity=".55"/>${bar(0, 'BEFORE', '#ffd27a')}${bar(1, 'DURING', '#9aa6b2')}${bar(2, 'AFTER', '#86E8DB')}</svg>`; };

  // ================= text =================
  const M_ = (a, cls = '', fs = 112) => `<span class="mid ${cls}" style="font-size:${fs}px">${a}</span>`;
  const ui = (t) => {
    const s = shotAt(t), o = { capY: 1400 };
    if (s === 's01') { o.title = M_('THE DREAM', 'p', 150); o.titleK = 1; }
    if (s === 's02') { o.title = M_('PARADISE!', 'p', 150); o.titleK = (t - T.s02) / 0.3; }
    if (s === 's03' && t > wd(3, 2) - 0.1) { o.title = M_('THE REAL ONE', '', 130); o.titleK = (t - wd(3, 2) + 0.1) / 0.3; }
    if (s === 's04' && t > wd(4, 4) - 0.1) { o.title = M_('SIDEWAYS?!', 'w', 150); o.titleK = (t - wd(4, 4) + 0.1) / 0.3; }
    if (s === 's05' && t > wd(5, 4) - 0.1) { o.title = M_('THE ROSY', 'y', 140) + M_('VIEW', 'y', 160); o.titleK = (t - wd(5, 4) + 0.1) / 0.3; o.flash = 0.35 * Math.max(0, 1 - (t - FREEZE) / 0.35); o.flashCol = MINT; }
    if (s === 's06') { o.title = M_('HIGHLIGHT', 'y', 140) + M_('REEL ONLY', '', 120); o.titleK = (t - T.s06) / 0.3; o.capY = 1530; }
    if (s === 's07') { o.title = M_('3 WEEKS', 'w', 140) + M_('BY BIKE', '', 120); o.titleK = (t - T.s07) / 0.3; }
    if (s === 's08') { o.title = M_('DURING:', '', 130) + M_('MISERY', 'w', 140); o.titleK = (t - T.s08) / 0.3; o.capY = 1460; }
    if (s === 's09') { o.title = M_('A MONTH', '', 120) + M_('LATER', 'y', 140); o.titleK = (t - T.s09) / 0.3; o.capY = 1460; }
    if (s === 's10' && t > wd(10, 2) - 0.1) { o.title = M_('BEST. TRIP.', '', 120) + M_('EVER!', 'p', 160); o.titleK = (t - wd(10, 2) + 0.1) / 0.3; }
    if (s === 's11' && t > wd(11, 2) - 0.1) { o.title = M_('BAD PARTS:', '', 120) + M_('CUT', 'w', 160); o.titleK = (t - wd(11, 2) + 0.1) / 0.3; }
    if (s === 's11b') { o.title = M_('BEFORE', 'p', 130) + M_('& AFTER', 'p', 130); o.titleK = (t - T.s11b) / 0.3; }
    const q = s === 's05' ? ramp(t, FREEZE, FREEZE + 0.55) : 1;
    scanEl.style.opacity = !CLEAN && q > 0 && q < 1 ? 1 : 0; scanEl.style.top = (q * 1920 - 7) + 'px';
    drawReel(t); drawRate(t);
    return o;
  };
  const KEY = ['this', 'paradise', 'sideways', 'rosy', 'highlight', 'reel', 'california', 'rain', 'exhaustion', 'great', 'ever', 'after'];
  return { shots, cam, dof, light, update, actors, ui, KEY, SPEAKERS: { brenda: '#ff9fc2' } };
}
