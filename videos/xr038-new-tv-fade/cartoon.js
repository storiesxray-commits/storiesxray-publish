// xr038-new-tv-fade (X-Ray Everyday / Life, Brand Bible season 1 #5): you bought it, you loved it, then the excitement disappeared.
// Reality (Rick hugs his giant new TV, joy meter maxed) -> Time Compression (day counter 1 -> 30, the meter drains, he is on the
// couch on his phone with the TV on) -> X-Ray (freeze, mint scan: "the TV didn't change, his brain did", HEDONIC ADAPTATION,
// the joy curve spikes and goes flat) -> 1978 (sepia: lottery winners interviewed; not happier than regular people; enjoy everyday
// things less) -> Reveal (Rick: "a BIGGER one?" -> no: switch it up and notice it: friend over, the meter climbs) -> loop to the hug.
// Facts: Brickman, Coates & Janoff-Bulman 1978 (JPSP 36(8):917-927): 22 major Illinois lottery winners vs 22 controls; winners
// not happier and took significantly less pleasure from mundane events. Sheldon & Lyubomirsky 2012 (PSPB): variety and
// appreciation slow hedonic adaptation. No Exi (owner 4/12/2026). Narrator xr2 + Rick xr8 (dialogue).
import { props, room, SEAT_H } from '../../engine/cartoon/sets.js';

const F = new FontFace('Space Grotesk', 'url(../../assets/fonts/SpaceGrotesk-700.ttf)', { weight: '700' });
try { await F.load(); document.fonts.add(F); } catch (e) { console.warn('font', e); }
const css = document.createElement('style');
css.textContent = `
#title{font-family:'Space Grotesk',Inter,sans-serif;font-weight:700;letter-spacing:-2px;-webkit-text-stroke:16px #101820}
#title .y{color:#86E8DB} #title .w{color:#D7A968}
#cap{text-transform:lowercase;font-weight:800;font-size:72px;letter-spacing:0;-webkit-text-stroke:12px #101820;text-shadow:0 8px 18px rgba(16,24,32,.55)}
#cap .y{color:#86E8DB}
#joy{position:absolute;left:190px;top:470px;width:700px;height:110px;z-index:2;opacity:0;pointer-events:none;transform-origin:50% 50%}
#joy .lab{position:absolute;left:0;top:18px;width:150px;text-align:left;font:700 64px 'Space Grotesk',Inter,sans-serif;color:#F3F5F2;-webkit-text-stroke:10px #101820;paint-order:stroke fill}
#joy .tube{position:absolute;left:150px;top:20px;width:420px;height:70px;border:10px solid #101820;border-radius:44px;background:#F3F5F2;overflow:hidden;box-shadow:0 10px 0 rgba(16,24,32,.25)}
#joy .fill{position:absolute;left:0;top:0;height:100%;background:linear-gradient(90deg,#86E8DB,#ffe27a)}
#joy .face{position:absolute;left:590px;top:5px;width:100px;height:100px}
#chart{position:absolute;left:90px;top:1010px;width:900px;height:520px;z-index:2;opacity:0;pointer-events:none;transform:scale(.8);transform-origin:50% 0}
#bars{position:absolute;left:120px;top:250px;width:840px;height:560px;z-index:2;opacity:0;pointer-events:none}
#scan{position:absolute;left:0;width:1080px;height:14px;background:linear-gradient(#86E8DB00,#86E8DB,#F3F5F2,#86E8DB,#86E8DB00);box-shadow:0 0 40px 12px rgba(134,232,219,.55);opacity:0;z-index:2}`;
document.head.appendChild(css);
const stage = document.getElementById('stage');
const mk = (id) => { const el = document.createElement('div'); el.id = id; stage.insertBefore(el, document.getElementById('title')); return el; };
const joyEl = mk('joy'), chartEl = mk('chart'), barsEl = mk('bars'), scanEl = mk('scan');
joyEl.innerHTML = `<div class="lab">JOY</div><div class="tube"><div class="fill"></div></div><svg class="face" viewBox="0 0 100 100"><circle cx="50" cy="50" r="42" fill="#ffe27a" stroke="#101820" stroke-width="9"/><circle cx="36" cy="42" r="6" fill="#101820"/><circle cx="64" cy="42" r="6" fill="#101820"/><path id="mouth" d="M30 62 Q50 80 70 62" fill="none" stroke="#101820" stroke-width="8" stroke-linecap="round"/></svg>`;
const fillEl = joyEl.querySelector('.fill'), mouthEl = joyEl.querySelector('#mouth');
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

  // ================= THE APARTMENT (night, teal walls, giant TV on the back wall) =================
  const H = 2.7, ZB = -2.4, ZF = 2.6, XL = -3.6, XR = 3.6;
  room(E, E.scene, 0, (ZB + ZF) / 2, { w: XR - XL, d: ZF - ZB, h: H, floor: mat({ map: P.planks(3801), rep: [4, 3], color: '#b98a5e' }),
    wallTop: mat({ map: P.wallpaper(3802, '#2f6f73', '#357a7e', 'rgba(255,255,255,.10)'), rep: [5, 2] }), wainH: 0, ceil: '#e9e2d6' });
  add(tbox(30, 0.1, 14, 1), mat({ map: P.planks(3801), rep: [10, 6], color: '#9a7048' }), 0, -0.07, ZF + 7, E.scene, { cast: false });
  add(tbox(30, 0.3, 14, 1), '#1d2a30', 0, H + 0.25, ZF + 7, E.scene, { cast: false });
  // the TV: thin black frame + glowing screen (canvas: sunrise over mountains), console underneath
  const TVX = -0.6, TVY = 1.28, TVZ = ZB + 0.12, TVW = 1.95, TVH = 1.1;
  const scr = canvasTex(780, 440, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#3b5bd6'); gr.addColorStop(0.55, '#f28ab0'); gr.addColorStop(1, '#ffd27a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff3b0'; g.beginPath(); g.arc(w * 0.62, h * 0.66, 70, 0, 7); g.fill();
    g.fillStyle = '#5a3f8a'; g.beginPath(); g.moveTo(0, h); g.lineTo(0, h * 0.62); g.lineTo(w * 0.2, h * 0.38); g.lineTo(w * 0.42, h * 0.7); g.lineTo(w * 0.62, h * 0.45); g.lineTo(w * 0.86, h * 0.72); g.lineTo(w, h * 0.55); g.lineTo(w, h); g.fill();
    g.fillStyle = '#2f2a5a'; g.beginPath(); g.moveTo(0, h); g.lineTo(0, h * 0.8); g.lineTo(w * 0.3, h * 0.66); g.lineTo(w * 0.55, h * 0.84); g.lineTo(w * 0.8, h * 0.7); g.lineTo(w, h * 0.82); g.lineTo(w, h); g.fill();
    g.fillStyle = 'rgba(255,255,255,.18)'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w * 0.3, 0); g.lineTo(0, h * 0.5); g.fill(); });
  add(tbox(TVW + 0.08, TVH + 0.08, 0.06, 1), '#14161a', TVX, TVY, TVZ, E.scene);
  const screen = add(new THREE.PlaneGeometry(TVW, TVH), new THREE.MeshBasicMaterial({ map: scr.t, fog: false }), TVX, TVY, TVZ + 0.035, E.scene, { cast: false, noink: true });
  lamp(TVX, TVY, TVZ + 0.9, '#9ab8ff', 2.2, 5, 'tv');
  add(tbox(2.3, 0.5, 0.45, 1), mat({ map: P.planks(3803), color: '#6b4a32' }), TVX, 0.25, ZB + 0.3, E.scene);
  for (const dx of [-0.75, 0, 0.75]) add(box(0.6, 0.38, 0.012), '#5a3d28', TVX + dx, 0.25, ZB + 0.53, E.scene, { cast: false });
  // the empty TV box leaning on the wall (day one) + plant + lamp + window with the city at night
  const tvBox = X.boxPkg(E.scene, 1.75, 0.0, ZB + 0.45, 0.35, 1.25, 1.9, '#c99a5a'); tvBox.rotation.z = 0.08;
  X.plant(E.scene, 2.95, ZB + 0.45, 1.0);
  const flamp = group(-3.1, 0, -1.9, E.scene); add(cyl(0.16, 0.18, 0.03, 18), '#2a2230', 0, 0.015, 0, flamp); add(cyl(0.02, 0.02, 1.5, 8), '#2a2230', 0, 0.76, 0, flamp);
  add(new THREE.ConeGeometry(0.26, 0.3, 20, 1, true), mat('#f2d08a', { side: THREE.DoubleSide }), 0, 1.55, 0, flamp, { cast: false });
  lamp(-3.0, 1.35, -1.6, '#ffc27a', 2.2, 5.5, 'living');
  const nightC = canvasTex(400, 300, (g, w, h) => { g.fillStyle = '#1b2348'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a3560'; for (const [x, ww, hh] of [[0, 90, 150], [100, 70, 200], [180, 110, 120], [300, 100, 180]]) g.fillRect(x, h - hh, ww, hh);
    g.fillStyle = '#ffd98a'; for (let i = 0; i < 18; i++) g.fillRect(12 + (i * 41) % 380, h - 24 - (i * 29) % 120, 10, 12); });
  X.window(E.scene, XL + 0.08, 1.6, -0.6, Math.PI / 2, 1.3, 1.0, nightC.c);
  X.frame(E.scene, 2.2, 1.6, ZB + 0.05, 0, 0.5, 0.62, 3804);
  const rug = add(tbox(2.6, 0.01, 1.8, 1), mat({ map: P.fabric(3805, '#d9714a', '#f2c69a'), rep: [2, 1] }), TVX, 0.012, -0.4, E.scene, { cast: false });
  // the couch (a booth turned to face the TV) + side table
  // the couch along the LEFT wall, facing +x (so the TV on the back wall and Rick are in the same frontal shot)
  const CX = -2.9, CZ = -0.35; { const CM = mat({ map: P.fabric(3809, '#d9a441', '#e8bc5a'), rep: [1, 2] });
    add(tbox(0.64, 0.36, 2.3, 1), CM, CX + 0.05, 0.18, CZ, E.scene); add(tbox(0.2, 0.78, 2.3, 1), CM, CX - 0.36, 0.36 + 0.39, CZ, E.scene);
    for (const dz of [-0.55, 0.55]) add(tbox(0.5, 0.08, 1.05, 1), '#e8bc5a', CX + 0.02, 0.4, CZ + dz, E.scene); }
  add(tbox(0.4, 0.5, 0.4, 1), '#6b4a32', CX + 0.05, 0.25, CZ + 1.45, E.scene); X.glass(E.scene, CX + 0.05, 0.5, CZ + 1.45, '#e8b04a');
  add(tbox(0.55, 0.05, 1.6, 1), mat({ map: P.planks(3810), color: '#8a5a34' }), CX + 0.85, 0.535, CZ, E.scene); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(box(0.05, 0.51, 0.05), '#5a3a22', CX + 0.85 + a * 0.22, 0.255, CZ + b * 0.74, E.scene);
  X.glass(E.scene, CX + 0.85, 0.56, CZ + 0.5, '#e86e4a');

  // ================= 1978 (x = 40): wood-panelled interview office, sepia =================
  const LX = 40, LZ = 0;
  room(E, E.scene, LX, LZ, { w: 7, d: 5.4, h: 2.7, floor: mat({ map: P.checker(3806, '#c9a46a', '#8a6a3a', 8), rep: [3, 2] }),
    wallTop: mat({ map: P.planks(3807), rep: [6, 2], color: '#9a6a3a' }), wainH: 0.9, wallLow: mat('#5a3a22'), ceil: '#d8c8a8' });
  add(tbox(12, 0.1, 12, 1), mat({ map: P.checker(3806, '#c9a46a', '#8a6a3a', 8), rep: [4, 4] }), LX, -0.07, LZ + 2.7 + 6, E.scene, { cast: false });
  add(tbox(12, 0.3, 12, 1), '#3a2a1c', LX, 2.95, LZ + 2.7 + 6, E.scene, { cast: false });
  X.table(E.scene, LX - 0.2, LZ - 0.9, { w: 1.6, d: 0.8, top: '#7a4a2a' });
  X.chair(E.scene, LX - 0.9, LZ - 1.55, 0, '#5a3a22'); X.chair(E.scene, LX + 0.55, LZ - 0.25, Math.PI, '#5a3a22');
  X.wallClock(E.scene, LX - 1.6, 2.0, LZ - 2.6, 0, 0.24).set(10 * 60 + 10, 0);
  X.frame(E.scene, LX - 2.1, 1.75, LZ - 2.62, 0, 0.6, 0.48, 3808);
  X.plant(E.scene, LX + 3.1, LZ - 2.3, 0.8);
  const tapeC = canvasTex(256, 160, (g, w, h) => { g.fillStyle = '#2a2a2e'; g.fillRect(0, 0, w, h); g.fillStyle = '#d9cfb8'; g.fillRect(16, 16, w - 32, 54);
    g.fillStyle = INK; g.font = '700 34px Inter'; g.fillText('1978', 30, 56); g.fillStyle = '#5a5a60'; for (const x of [70, 186]) { g.beginPath(); g.arc(x, 112, 30, 0, 7); g.fill(); } });
  add(tbox(0.36, 0.08, 0.24, 1), new THREE.MeshToonMaterial({ map: tapeC.t }), LX - 0.55, 0.58, LZ - 0.85, E.scene);
  lamp(LX - 1, 2.2, LZ - 0.5, '#ffe0a8', 2.0, 6, 'past'); lamp(LX + 1.5, 2.2, LZ + 0.8, '#ffe0a8', 1.4, 6, 'past');
  // the giant check (generic, no lottery brand)
  const chkC = canvasTex(720, 320, (g, w, h) => { g.fillStyle = '#f6f0d8'; g.fillRect(0, 0, w, h); g.strokeStyle = '#3f6a4a'; g.lineWidth = 16; g.strokeRect(8, 8, w - 16, h - 16);
    g.fillStyle = '#3f6a4a'; g.font = '700 46px "Space Grotesk", Inter'; g.fillText('PAY TO THE WINNER', 40, 84);
    g.fillStyle = INK; g.font = '700 120px "Space Grotesk", Inter'; g.fillText('$$$$$$', 40, 220); g.lineWidth = 5; g.strokeStyle = INK; g.beginPath(); g.moveTo(420, 280); g.lineTo(680, 280); g.stroke(); });
  const check = group(0, -9, 0, E.scene); add(tbox(1.1, 0.49, 0.03, 1), '#f6f0d8', 0, 0, 0, check); add(new THREE.PlaneGeometry(1.1, 0.49), new THREE.MeshToonMaterial({ map: chkC.t }), 0, 0, 0.017, check, { cast: false });

  // ================= shots =================
  const T = {}; for (let i = 1; i <= 13; i++) T['s' + String(i).padStart(2, '0')] = i === 1 ? 0 : st(i) + 0.03;
  const shots = Object.entries(T).map(([id, start]) => ({ id, start }));
  const shotAt = (t) => { let id = 's01'; for (const [kk, v] of Object.entries(T)) if (t >= v) id = kk; return id; };
  const aim = (tg, Wd, yaw = 0, pitch = 8, fov = 36) => { const hf = 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 0.5625), d = Wd / (2 * Math.tan(hf / 2));
    const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180; return { pos: [tg[0] + Math.sin(y) * Math.cos(p) * d, tg[1] + Math.sin(p) * d, tg[2] + Math.cos(y) * Math.cos(p) * d], look: [...tg], fov }; };
  const k = (t, tg, Wd, yaw, pitch, fov, o = {}) => ({ t, ...aim(tg, Wd, yaw, pitch, fov), ...o });
  const RK = { x: TVX - 0.15, z: ZB + 0.62 };          // Rick hugging the TV (left side of the screen)
  const SOF = { x: CX + 0.12, z: CZ - 0.35 };      // Rick on the couch
  const F0 = [k(0, [TVX - 0.1, 1.35, ZB + 0.4], 2.7, 14, 4, 50), k(T.s02, [TVX - 0.1, 1.35, ZB + 0.4], 2.5, 10, 4, 50)];
  const FREEZE = T.s05 + 0.05;
  const K = {
    s01: F0,
    s02: [k(T.s02, [RK.x - 0.5, 1.6, RK.z + 0.3], 1.45, 18, 2, 44), k(T.s03, [RK.x - 0.5, 1.62, RK.z + 0.3], 1.25, 12, 2, 44)],
    s03: [k(T.s03, [-1.7, 1.1, -0.95], 3.6, 30, 8, 80), k(T.s04, [-1.7, 1.1, -0.9], 3.4, 26, 8, 80)],
    s04: [k(T.s04, [SOF.x, 1.08, SOF.z], 1.5, 78, 3, 44), k(T.s05, [SOF.x, 1.1, SOF.z], 1.35, 82, 3, 44)],
    s05: [k(T.s05, [-1.7, 1.1, -0.95], 3.5, 32, 10, 80), k(T.s06, [-1.7, 1.1, -0.9], 3.35, 28, 10, 80)],
    s06: [k(T.s06, [SOF.x, 1.05, SOF.z], 2.4, 66, 6, 48), k(T.s07, [SOF.x, 1.05, SOF.z], 2.15, 70, 6, 48)],
    s07: [k(T.s07, [-2.0, 1.2, -0.95], 3.5, 24, 8, 80), k(T.s08, [-2.0, 1.2, -0.9], 3.3, 20, 8, 80)],
    s08: [k(T.s08, [LX - 0.1, 1.15, LZ - 0.9], 3.0, 14, 8, 50), k(T.s09, [LX - 0.1, 1.15, LZ - 0.9], 2.7, 10, 8, 50)],
    s09: [k(T.s09, [LX + 2.05, 1.25, LZ - 1.3], 3.0, -6, 4, 48), k(T.s10, [LX + 2.05, 1.25, LZ - 1.3], 2.8, -10, 4, 48)],
    s10: [k(T.s10, [LX + 2.05, 1.12, LZ - 1.3], 3.1, -2, 3, 46), k(T.s11, [LX + 2.05, 1.12, LZ - 1.3], 2.9, 2, 3, 46)],
    s11: [k(T.s11, [-0.1, 1.3, 0.0], 2.5, 8, 3, 50), k(T.s12, [-0.1, 1.32, 0.0], 2.25, 12, 3, 50)],
    s12: [k(T.s12, [-2.0, 1.05, -0.4], 2.9, 72, 6, 60), k(T.s13, [-2.0, 1.05, -0.4], 2.65, 76, 6, 60)],
    s13: [k(T.s13, [TVX - 0.1, 1.35, ZB + 0.4], 2.45, 18, 4, 50), { ...F0[0], t: total }],
  };
  const shake = [{ t: wd(2, 3) + 0.05, a: 0.3 }, { t: FREEZE, a: 0.2 }, { t: wd(11, 4) + 0.05, a: 0.3 }];
  const past = (s) => s === 's08' || s === 's09' || s === 's10';
  const cam = (t) => { const s = shotAt(t); const c = camKeys(K[s], t, { shake, hand: 0.004, creep: 0.02 });
    return past(s) ? E.keepInside(c, [LX - 3.4, 0.2, LZ - 2.6], [LX + 3.4, 2.5, LZ + 2.6]) : E.keepInside(c, [XL + 0.15, 0.2, ZB + 0.15], [XR - 0.15, H - 0.12, ZF - 0.12]); };
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const dof = (t) => { const s = shotAt(t), c = cam(t); return { focus: dist(c.pos, K[s][0].look), cinf: s === 's02' || s === 's04' ? 1.5 : 0.8 }; };
  const frozen = (t) => t >= FREEZE && t < T.s08;

  // ================= light =================
  const NIGHT = { sky: '#ffe6cc', ground: '#2a3040', hemi: 0.95, sun: '#ffd9b0', sunI: 0.35, az: 200, el: 30, fog: '#1d2a3a', fogNear: 30, fogFar: 90, skyTop: '#1b2348', skyHor: '#3a4a7a',
    sat: 1.14, vig: 0.26, card: '#ffffff', gain: '#fff6ec', lift: '#000000', grain: 0.02, shadowExt: 7, lamps: { living: 1, tv: 1, past: 0 } };
  const DULL = { ...NIGHT, sat: 0.9, hemi: 0.85, gain: '#e8ecf0', lamps: { living: 0.7, tv: 1, past: 0 } };
  const XRAY = { ...NIGHT, hemi: 0.8, sunI: 0.12, card: '#eef6f6', gain: '#d8eeee', lift: '#050c12', sat: 0.82, vig: 0.5, grain: 0.03, lamps: { living: 0.4, tv: 0.8, past: 0 } };
  const PAST = { sky: '#ffe8c0', ground: '#6a4a2a', hemi: 1.1, sun: '#ffe2b0', sunI: 0.45, az: 210, el: 40, fog: '#c9b08a', fogNear: 30, fogFar: 90, skyTop: '#c9a46a', skyHor: '#e8d2a0',
    sat: 0.9, vig: 0.42, card: '#fff4e0', gain: '#fff0d8', lift: '#100800', grain: 0.07, sepia: 0.75, shadowExt: 8, lamps: { living: 0, tv: 0, past: 1 } };
  const WARMUP = { ...NIGHT, sat: 1.2, gain: '#fff4e6', vig: 0.22 };
  const light = (t) => { const s = shotAt(t);
    if (past(s)) return PAST; if (frozen(t)) return XRAY; if (s === 's03' || s === 's04') return DULL; if (s === 's12' || s === 's13') return WARMUP; return NIGHT; };

  // ================= world animation =================
  const update = (t) => { const s = shotAt(t);
    screen.material.color.setScalar(frozen(t) ? 0.75 : 1);
    tvBox.visible = s === 's01' || s === 's02' || s === 's13';
    check.visible = s === 's08' || s === 's09' || s === 's10';
    if (s === 's08') { check.position.set(LX + 0.75, 1.75, LZ - 2.5); check.rotation.set(0, 0, 0.04); }
    if (s === 's09') { check.position.set(LX + 0.95, 0.27, LZ - 1.6); check.rotation.set(-0.25, 0.3, 0.0); }
    check.visible = s === 's08';
  };

  // ================= cast =================
  const LK = {
    rick: { skin: E.SKINS[1], hair: '#7a3a1c', style: 'short', top: '#d6493a', topKind: 'hoodie', pants: '#34425e', shoes: '#f0ece4', beard: '#7a3a1c', stout: true },
    pal: { skin: E.SKINS[4], hair: '#1e1512', style: 'curly', top: '#f2c14a', topKind: 'tee', pants: '#2e3446', shoes: '#2a2a2a' },
    res: { skin: E.SKINS[0], hair: '#6b4628', style: 'side', top: '#b9793a', topKind: 'shirt', tie: '#5a2a1c', pants: '#5a4630', shoes: '#3a2a1c', glasses: '#2a2430', moustache: '#6b4628', flare: true },
    win: { skin: E.SKINS[2], hair: '#e0c070', style: 'side', top: '#6a8a3a', topKind: 'shirt', pants: '#8a6a3a', shoes: '#2a1c14', flare: true, sideburns: true },
    reg: { skin: E.SKINS[3], hair: '#2a1c16', style: 'bob', top: '#c0476a', topKind: 'blouse', pants: '#3a3046', shoes: '#4a2f22' },
  };
  const tF = (t) => frozen(t) ? FREEZE : t;
  const actors = (t) => {
    const s = shotAt(t), A = [], tt = tF(t);
    const rick = (x, z, pose, o = {}) => A.push(actor({ id: 'rick', look: LK.rick, seed: 38, x, y: 0, z, main: true, ...o, pose: alive(o.tl ?? t, 38, { ...pose }) }));
    if (s === 's01' || s === 's02' || s === 's13') {
      const shout = s === 's02';
      rick(shout ? RK.x - 0.55 : RK.x, shout ? RK.z + 0.3 : RK.z, shout ? { expr: 'happy', L: 'up', R: 'up', facing: 0, look: 0.3, talk: 1 } : { expr: 'laugh', L: 'reach', R: 'reach', facing: 0, look: 0, back: true });
      A.push(fxCard({ id: 'sp1', kind: 'sparkle', args: [], x: RK.x + 0.55, y: 1.95 + Math.sin(t * 5) * 0.04, z: RK.z + 0.25, s: 0.2 }));
      A.push(fxCard({ id: 'sp2', kind: 'sparkle', args: [], x: TVX + 0.8, y: 1.95 + Math.sin(t * 4 + 1) * 0.04, z: ZB + 0.4, s: 0.16 }));
    }
    if (s === 's03' || s === 's04' || frozen(t)) {
      const sig = s === 's04';
      rick(SOF.x, SOF.z, { mode: 'sit', tableY: 726, expr: sig ? 'bored' : 'neutral', L: 'hang', R: 'hold', hold: { R: 'phone' }, facing: 0, look: sig ? 0.0 : 0.4, talk: 0 }, { tl: tt });
    }
    if (s === 's08') {
      A.push(actor({ id: 'res', look: LK.res, seed: 81, x: LX - 0.9, y: 0, z: LZ - 1.25, pose: alive(t, 81, { mode: 'sit', tableY: 726, expr: 'think', L: 'table', R: 'hold', hold: { R: 'receipt' }, facing: 1, look: 0.6 }) }));
      A.push(actor({ id: 'win', look: LK.win, seed: 82, x: LX + 0.55, y: 0, z: LZ - 0.35, main: true, pose: alive(t, 82, { mode: 'sit', tableY: 726, expr: 'grin', L: 'raise', R: 'table', facing: -1, look: -0.5 }) }));
    }
    if (s === 's09' || s === 's10') {
      const s10 = s === 's10';
      A.push(actor({ id: 'win', look: LK.win, seed: 82, x: LX + 1.55, y: 0, z: LZ - 1.3, main: true, pose: alive(t, 82, { expr: s10 ? 'bored' : 'smile', L: s10 ? 'hang' : 'hold', R: s10 ? 'hold' : 'hang', hold: s10 ? { R: 'glass' } : {}, facing: 1, look: 0.3 }) }));
      A.push(actor({ id: 'reg', look: LK.reg, seed: 83, x: LX + 2.55, y: 0, z: LZ - 1.3, main: true, pose: alive(t, 83, { expr: s10 ? 'happy' : 'smile', L: s10 ? 'hold' : 'hip', R: 'hang', hold: s10 ? { L: 'glass' } : {}, facing: -1, look: -0.3 }) }));
      if (s10 && t > T.s10 + 0.5) A.push(fxCard({ id: 'sp3', kind: 'sparkle', args: [], x: LX + 3.0, y: 1.9, z: LZ - 1.1, s: 0.16 }));
    }
    if (s === 's11') rick(0.0, 0.1, { expr: 'laugh', L: 'up', R: 'up', facing: 0, look: 0.2, talk: 1 });
    if (s === 's12') {
      const both = t > wd(12, 1) - 0.1;
      rick(SOF.x, SOF.z, { mode: 'sit', tableY: 726, expr: both ? 'laugh' : 'smile', L: 'hang', R: both ? 'point' : 'hang', facing: 1, look: 0.7 });
      if (both) { A.push(actor({ id: 'pal', look: LK.pal, seed: 84, x: SOF.x, y: 0, z: SOF.z + 0.8, pose: alive(t, 84, { mode: 'sit', tableY: 726, expr: 'laugh', L: 'hang', R: 'point', facing: 1, look: 0.7 }) }));
        A.push(fxCard({ id: 'sp4', kind: 'sparkle', args: [], x: SOF.x + 0.3, y: 1.65 + Math.sin(t * 5) * 0.04, z: SOF.z + 0.4, s: 0.16 })); }
    }
    return A;
  };

  // ================= overlays: joy meter, adaptation chart, 1978 bars =================
  const joyLevel = (t) => { const s = shotAt(t);
    if (s === 's01' || s === 's02') return 1;
    if (s === 's03') return lerp(0.8, 0.22, EASE.smooth(ramp(t, T.s03, wd(3, 3))));
    if (s === 's04' || frozen(t) || s === 's11') return 0.22;
    if (s === 's12') return lerp(0.22, 0.72, EASE.smooth(ramp(t, wd(12, 1), we(12, 7))));
    if (s === 's13') return lerp(0.72, 1, EASE.smooth(ramp(t, T.s13, T.s13 + 0.6)));
    return null; };
  const drawJoy = (t) => { const s = shotAt(t), j = joyLevel(t), show = j !== null && !CLEAN && s !== 's07';
    joyEl.style.opacity = show ? 1 : 0; if (!show) return;
    fillEl.style.width = (j * 100) + '%'; const m = lerp(-14, 18, j); mouthEl.setAttribute('d', `M30 ${66 - m * 0.3} Q50 ${66 + m} 70 ${66 - m * 0.3}`);
    const pop = 1; joyEl.style.transform = `scale(${0.4 + 0.6 * pop})`; };
  const drawChart = (t) => { const s = shotAt(t), on = s === 's07' && !CLEAN; chartEl.style.opacity = on ? 1 : 0; if (!on) return;
    const q = ramp(t, T.s07 + 0.1, we(7, 7)); const N = 60, pts = [];
    for (let i = 0; i <= N * q; i++) { const x = i / N, y = x < 0.12 ? 0.2 + 0.75 * EASE.easeOut(x / 0.12) : 0.2 + 0.75 * Math.exp(-(x - 0.12) * 7); pts.push(`${80 + x * 780},${440 - y * 360}`); }
    chartEl.innerHTML = `<svg width="900" height="520"><rect x="20" y="20" width="860" height="480" rx="40" fill="#101820" fill-opacity=".82" stroke="#86E8DB" stroke-width="8"/>
      <line x1="80" y1="440" x2="860" y2="440" stroke="#F3F5F2" stroke-width="6"/><line x1="80" y1="440" x2="80" y2="70" stroke="#F3F5F2" stroke-width="6"/>
      <text x="96" y="104" font-family="Space Grotesk" font-weight="700" font-size="62" fill="#86E8DB">JOY</text>
      <text x="860" y="492" text-anchor="end" font-family="Space Grotesk" font-weight="700" font-size="56" fill="#F3F5F2">DAYS →</text>
      <polyline points="${pts.join(' ')}" fill="none" stroke="#ffe27a" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/></svg>`; };
  const drawBars = (t) => { const s = shotAt(t), on = s === 's10' && !CLEAN && t > wd(10, 2) - 0.1; barsEl.style.opacity = on ? 1 : 0; if (!on) return;
    const q = EASE.easeOut(ramp(t, wd(10, 2) - 0.1, wd(10, 2) + 0.6)); const bar = (x, v, lab, col, val) => `<text x="${x + 120}" y="${318 - v * 200 * q}" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="64" fill="#F3F5F2" stroke="#101820" stroke-width="12" paint-order="stroke" opacity="${q}">${val}</text><rect x="${x}" y="${330 - v * 200 * q}" width="240" height="${v * 200 * q}" rx="18" fill="${col}" stroke="#101820" stroke-width="9"/>
      <text x="${x + 120}" y="400" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="66" fill="#F3F5F2" stroke="#101820" stroke-width="11" paint-order="stroke">${lab}</text>`;
    barsEl.innerHTML = `<svg width="840" height="420"><text x="420" y="54" text-anchor="middle" font-family="Space Grotesk" font-weight="700" font-size="82" fill="#F3F5F2" stroke="#101820" stroke-width="14" paint-order="stroke">EVERYDAY JOY</text>
      ${bar(110, 0.55, 'WINNERS', '#D7A968', '3.33')}${bar(490, 0.88, 'REGULAR', '#86E8DB', '3.82')}</svg>`; };

  // ================= text =================
  const M_ = (a, cls = '', fs = 112) => `<span class="mid ${cls}" style="font-size:${fs}px">${a}</span>`;
  const ui = (t) => {
    const s = shotAt(t), o = { capY: 1400 };
    if (s === 's01') { o.title = M_('DAY 1', 'y', 160); o.titleK = 1; }
    if (s === 's02') { o.title = M_('A WINDOW', '', 120) + M_('TO HEAVEN', 'y', 120); o.titleK = (t - T.s02) / 0.3; }
    if (s === 's03') { const d = Math.round(lerp(1, 30, EASE.smooth(ramp(t, T.s03 + 0.1, wd(3, 1) + 0.3)))); o.title = M_('DAY ' + d, d >= 30 ? 'w' : 'y', 160); o.titleK = 1; }
    if (s === 's04') { o.title = M_("IT'S... A TV.", '', 120); o.titleK = (t - wd(4, 1) + 0.1) / 0.3; if (t < wd(4, 1) - 0.1) o.title = null; }
    if (s === 's05' && t > wd(5, 4) - 0.1) { o.title = M_('YOUR BRAIN', '', 120) + M_('CHANGED', 'y', 130); o.titleK = (t - wd(5, 4) + 0.1) / 0.3; o.flash = 0.35 * Math.max(0, 1 - (t - FREEZE) / 0.35); o.flashCol = MINT; }
    if (s === 's06' && t > wd(6, 3) - 0.15) { o.title = M_('HEDONIC', 'y', 140) + M_('ADAPTATION', 'y', 120); o.titleK = (t - wd(6, 3) + 0.15) / 0.3; }
    if (s === 's07') { o.title = M_('SAME THING =', '', 104) + M_('NO PARTY', 'w', 118); o.titleK = (t - T.s07) / 0.3; o.capY = 1470; }
    if (s === 's08') { o.title = M_('1978', 'w', 140) + M_('22 LOTTERY', '', 100) + M_('WINNERS', 'y', 100); o.titleK = (t - T.s08) / 0.3; }
    if (s === 's09' && t > wd(9, 2) - 0.1) { o.title = M_('NOT', '', 120) + M_('HAPPIER', 'y', 130); o.titleK = (t - wd(9, 2) + 0.1) / 0.3; }
    if (s === 's10') { o.capY = 1440; }
    if (s === 's11' && t > wd(11, 4) - 0.1) { o.title = M_('BIGGER?', 'w', 160); o.titleK = (t - wd(11, 4) + 0.1) / 0.3; }
    if (s === 's12' && t > wd(12, 1) - 0.1) { const two = t > wd(12, 5) - 0.1; o.title = two ? M_('NOTICE IT', 'y', 140) : M_('SWITCH IT UP', 'y', 130); o.titleK = (t - (two ? wd(12, 5) - 0.1 : wd(12, 1) - 0.1)) / 0.3; }
    if (s === 's13') { o.title = M_('FOLLOW', 'y', 150); o.titleK = (t - T.s13) / 0.3; }
    const sc = (a) => ramp(t, a, a + 0.55); const q = s === 's05' ? sc(FREEZE) : 1;
    scanEl.style.opacity = !CLEAN && q > 0 && q < 1 ? 1 : 0; scanEl.style.top = (q * 1920 - 7) + 'px';
    drawJoy(t); drawChart(t); drawBars(t);
    return o;
  };
  const KEY = ['tv', 'heaven', 'thirty', 'brain', 'hedonic', 'adaptation', 'celebrating', 'lottery', 'happier', 'less', 'bigger', 'notice', 'follow'];
  return { shots, cam, dof, light, update, actors, ui, KEY, SPEAKERS: { rick: '#ffb38a' } };
}
