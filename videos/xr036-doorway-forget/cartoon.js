// xr036-doorway-forget (X-Ray Everyday, Brand Bible): you walk into the kitchen and forget why.
// Reality (Dana frozen in the kitchen, "?") -> Break (rewind: she knew it was scissors; she steps through the doorway and
// time stops) -> X-Ray (Reality Freeze: the doorway lights up as an "event boundary", the living room is closed like a
// finished scene with a clapperboard, the scissors thought is filed back there; lab test: doorway vs same walk in one room;
// busy head) -> Reveal (the page turns, X-01 lights his antenna) -> loop to the first framing ("how many doors today?").
// Facts: Radvansky, Krawietz & Tamplin 2011 (QJEP; virtual and real rooms, doorway vs same distance in one room);
// McFadyen et al. 2021 (BMC Psychology: effect only showed up under heavy working-memory load).
// X-01 (assets/x01) is drawn as an SVG overlay anchored to a world point (projected with this frame's camera in ui()).
// Times come from the real ElevenLabs narration: st(i) = sentence i start, wd(i, j) = word j (0-based) of sentence i.
import { props, room } from '../../engine/cartoon/sets.js';

// ---- brand assets: Space Grotesk for titles/keywords, X-01 SVG kit, calm captions ----
const F = new FontFace('Space Grotesk', 'url(../../assets/fonts/SpaceGrotesk-700.ttf)', { weight: '700' });
try { await F.load(); document.fonts.add(F); } catch (e) { console.warn('font', e); }
const X01 = {};
for (const n of ['curioso', 'sorprendido', 'pensando', 'avergonzado', 'empatico', 'riendose', 'contento']) X01[n] = await (await fetch(`../../assets/x01/completo/x01-${n}.svg`)).text();
X01.descubre = await (await fetch('../../assets/x01/poses/x01-pose-descubrimiento-antena.svg')).text();
const css = document.createElement('style');
css.textContent = `
#title{font-family:'Space Grotesk',Inter,sans-serif;font-weight:700;letter-spacing:-2px;-webkit-text-stroke:16px #101820}
#title .big{color:#86E8DB} #title .y{color:#86E8DB} #title .w{color:#D7A968}
#cap{text-transform:lowercase;font-weight:800;font-size:72px;letter-spacing:0;-webkit-text-stroke:12px #101820;text-shadow:0 8px 18px rgba(16,24,32,.55)}
#cap .y{color:#86E8DB}
#x01{position:absolute;left:0;top:0;width:400px;height:420px;transform-origin:50% 100%;pointer-events:none;z-index:1;filter:drop-shadow(0 10px 8px rgba(16,24,32,.35))}
#x01 svg{width:100%;height:100%;overflow:visible}
#think{position:absolute;left:0;top:0;pointer-events:none;opacity:0;z-index:2;transform-origin:30% 100%}
#think .b{display:flex;align-items:center;gap:14px;padding:16px 34px 16px 22px;background:#F3F5F2;border:9px solid #101820;border-radius:70px;box-shadow:0 10px 0 rgba(16,24,32,.25);font:700 64px 'Space Grotesk',Inter,sans-serif;color:#101820;white-space:nowrap}
#think.f .b{border-style:dashed;background:rgba(243,245,242,.86);color:#7a8088}
#think .d{position:absolute;border:8px solid #101820;background:#F3F5F2;border-radius:50%}
#scan{position:absolute;left:0;width:1080px;height:14px;background:linear-gradient(#86E8DB00,#86E8DB,#F3F5F2,#86E8DB,#86E8DB00);box-shadow:0 0 40px 12px rgba(134,232,219,.55);opacity:0;z-index:2}`;
document.head.appendChild(css);
const stage = document.getElementById('stage');
const x01El = document.createElement('div'); x01El.id = 'x01'; stage.insertBefore(x01El, document.getElementById('title'));
const thinkEl = document.createElement('div'); thinkEl.id = 'think'; stage.insertBefore(thinkEl, document.getElementById('title'));
const scanEl = document.createElement('div'); scanEl.id = 'scan'; stage.insertBefore(scanEl, document.getElementById('title'));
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

  // ================= icons (canvas) =================
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  const scissors = (g, cx, cy, s, col = '#e2574c') => { g.save(); g.translate(cx, cy); g.scale(s, s); g.lineJoin = g.lineCap = 'round';
    for (const sd of [-1, 1]) { g.save(); g.rotate(sd * 0.32); g.fillStyle = '#d9dee4'; g.strokeStyle = INK; g.lineWidth = 9; g.beginPath(); g.moveTo(-7, 0); g.lineTo(0, -150); g.lineTo(9, 0); g.closePath(); g.fill(); g.stroke(); g.restore(); }
    for (const sd of [-1, 1]) { g.save(); g.rotate(sd * 0.32); g.strokeStyle = INK; g.lineWidth = 9; g.fillStyle = col; g.beginPath(); g.ellipse(0, 62, 30, 40, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#fff8ec'; g.beginPath(); g.ellipse(0, 62, 14, 22, 0, 0, 7); g.fill(); g.stroke(); g.restore(); }
    g.fillStyle = INK; g.beginPath(); g.arc(0, 0, 9, 0, 7); g.fill(); g.restore(); };
  const thought = (g, w, h, faded) => { g.clearRect(0, 0, w, h); g.lineWidth = 12; g.strokeStyle = INK; g.fillStyle = faded ? 'rgba(243,245,242,.82)' : SOFT; if (faded) g.setLineDash([26, 18]);
    rr(g, 20, 20, w - 40, h - 110, 70); g.fill(); g.stroke(); g.setLineDash([]);
    for (const [x, y, r] of [[w * 0.36, h - 70, 22], [w * 0.28, h - 30, 13]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke(); }
    g.globalAlpha = faded ? 0.45 : 1; scissors(g, w * 0.32, (h - 90) / 2 + 8, 0.95); g.globalAlpha = 1;
    g.fillStyle = faded ? '#8a9096' : INK; g.font = '700 64px "Space Grotesk", Inter'; g.textAlign = 'left'; g.fillText(faded ? '...?' : 'scissors', w * 0.47, (h - 90) / 2 + 30); };
  const iconCard = (draw, bg = SOFT) => canvasTex(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.lineWidth = 10; g.strokeStyle = INK; g.fillStyle = bg; rr(g, 14, 14, w - 28, h - 28, 54); g.fill(); g.stroke(); g.lineJoin = 'round'; draw(g, w, h); });
  const ICONS = [
    iconCard((g) => { g.fillStyle = '#ffffff'; g.lineWidth = 9; g.fillRect(58, 78, 140, 100); g.strokeRect(58, 78, 140, 100); g.beginPath(); g.moveTo(58, 80); g.lineTo(128, 136); g.lineTo(198, 80); g.stroke(); g.fillStyle = '#e2574c'; g.beginPath(); g.arc(196, 76, 22, 0, 7); g.fill(); g.stroke(); }),
    iconCard((g) => { g.fillStyle = WARM; g.lineWidth = 9; g.beginPath(); g.moveTo(128, 50); g.quadraticCurveTo(70, 60, 74, 140); g.lineTo(58, 176); g.lineTo(198, 176); g.lineTo(182, 140); g.quadraticCurveTo(186, 60, 128, 50); g.fill(); g.stroke(); g.beginPath(); g.arc(128, 194, 16, 0, 7); g.fill(); g.stroke(); }),
    iconCard((g) => { g.fillStyle = '#5b6b7a'; g.lineWidth = 9; g.fillRect(60, 110, 136, 78); g.strokeRect(60, 110, 136, 78); g.fillRect(48, 96, 160, 20); g.strokeRect(48, 96, 160, 20); g.strokeStyle = '#cfd8e0'; g.lineWidth = 7;
      for (const x of [96, 128, 160]) { g.beginPath(); g.moveTo(x, 84); g.quadraticCurveTo(x + 12, 64, x, 44); g.stroke(); } }),
    iconCard((g) => { g.fillStyle = '#ffffff'; g.lineWidth = 9; g.fillRect(56, 66, 144, 128); g.strokeRect(56, 66, 144, 128); g.fillStyle = '#e2574c'; g.fillRect(56, 66, 144, 36); g.strokeRect(56, 66, 144, 36);
      g.fillStyle = INK; g.font = '700 74px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText('5', 128, 176); }),
  ];
  // memory card for the lab participants (the object they must remember: a red cube)
  const memC = (lost) => canvasTex(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.lineWidth = 12; g.strokeStyle = INK; if (lost) g.setLineDash([24, 16]);
    g.fillStyle = lost ? 'rgba(243,245,242,.55)' : MINT; rr(g, 18, 18, w - 36, h - 36, 50); g.fill(); g.stroke(); g.setLineDash([]); g.lineJoin = 'round';
    if (!lost) { g.lineWidth = 8; g.fillStyle = '#e2574c'; g.beginPath(); g.moveTo(128, 62); g.lineTo(190, 94); g.lineTo(128, 126); g.lineTo(66, 94); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#b8352c'; g.beginPath(); g.moveTo(66, 94); g.lineTo(128, 126); g.lineTo(128, 196); g.lineTo(66, 164); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#8a241e'; g.beginPath(); g.moveTo(190, 94); g.lineTo(128, 126); g.lineTo(128, 196); g.lineTo(190, 164); g.closePath(); g.fill(); g.stroke(); }
    else { g.fillStyle = '#7a8088'; g.font = '700 150px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText('?', 128, 182); } });
  const MEM = memC(false), MEMX = memC(true);
  const MEMOK = canvasTex(256, 256, (g, w, h) => { g.drawImage(MEM.c, 0, 0); g.lineWidth = 10; g.strokeStyle = INK; g.fillStyle = '#4fbf7a'; g.beginPath(); g.arc(206, 206, 40, 0, 7); g.fill(); g.stroke();
    g.strokeStyle = '#fff'; g.lineWidth = 12; g.lineCap = 'round'; g.beginPath(); g.moveTo(188, 206); g.lineTo(202, 222); g.lineTo(226, 192); g.stroke(); });
  const bb = (tex, w, h, o = {}) => { const m = add(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex.t || tex, transparent: true, fog: false, depthTest: o.depthTest ?? true }), 0, -9, 0, E.scene, { cast: false, noink: true, ndSkip: true }); m.renderOrder = o.order ?? 6; m.visible = false; return m; };

  // ================= THE APARTMENT (open cutaway toward +z) =================
  // living room x -4.4..0 (plum, wood floor, warm lamp), kitchen x 0..5 (butter yellow, checker floor), doorway in the wall at x = 0
  const H = 2.8, ZB = -2.5, ZF = 2.5, DZ0 = -0.62, DZ1 = 0.38, DH = 2.12, XL = -4.4, XR = 5.0;
  const R = room(E, E.scene, (XL + XR) / 2, 0, { w: XR - XL, d: ZF - ZB, h: H, floor: mat({ map: P.planks(3601), rep: [4, 3], color: '#c98f5a' }),
    wallTop: mat({ map: P.wallpaper(3602, '#8f5a74', '#98637d', 'rgba(255,220,200,.16)'), rep: [6, 2] }), wainH: 0, ceil: '#efe4d6' });
  const KIT = mat({ map: P.wallpaper(3603, '#f0cf6e', '#f3d67c', 'rgba(255,255,255,.18)'), rep: [3, 2] });
  add(tbox(XR - 0.02, 0.012, ZF - ZB, 1), mat({ map: P.checker(3604, '#f3ede2', '#5f8fa8', 6), rep: [3, 3] }), (XR - 0.02) / 2 + 0.01, 0.006, 0, E.scene, { cast: false });
  add(tbox(XR, H, 0.02, 1), KIT, XR / 2, H / 2, ZB + 0.075, E.scene, { cast: false });           // kitchen part of the back wall
  add(tbox(0.02, H, ZF - ZB, 1), KIT, XR - 0.075, H / 2, 0, E.scene, { cast: false });          // kitchen right wall
  // the partition with the doorway (living side plum, kitchen side yellow, white trim)
  const PL = mat({ map: P.wallpaper(3602, '#8f5a74', '#98637d', 'rgba(255,220,200,.16)'), rep: [2, 2] });
  const part = (z0, z1, y0, y1) => { add(tbox(0.07, y1 - y0, z1 - z0, 1), PL, -0.035, (y0 + y1) / 2, (z0 + z1) / 2, E.scene, { cast: false }); add(tbox(0.07, y1 - y0, z1 - z0, 1), KIT, 0.035, (y0 + y1) / 2, (z0 + z1) / 2, E.scene, { cast: false }); };
  const PZ = ZF; part(ZB, DZ0, 0, H); part(DZ1, PZ, 0, H); part(DZ0, DZ1, DH, H);
  add(tbox(0.15, H, 0.02, 1), '#2a2230', 0, H / 2, PZ + 0.01, E.scene, { cast: false }); // cut edge of the wall (dollhouse section)
  const trimM = toonC('#f6efe0'), trimX = new THREE.MeshBasicMaterial({ color: new THREE.Color(MINT).multiplyScalar(1.25), fog: false });
  function toonC(c) { return E.toon({ color: c }); }
  const trims = [add(tbox(0.2, DH + 0.08, 0.07, 1), trimM, 0, (DH + 0.08) / 2, DZ0 - 0.035, E.scene), add(tbox(0.2, DH + 0.08, 0.07, 1), trimM, 0, (DH + 0.08) / 2, DZ1 + 0.035, E.scene),
    add(tbox(0.2, 0.08, DZ1 - DZ0 + 0.14, 1), trimM, 0, DH + 0.03, (DZ0 + DZ1) / 2, E.scene)];
  // threshold strip on the floor (lights up too)
  trims.push(add(tbox(0.16, 0.02, DZ1 - DZ0, 1), trimM, 0, 0.012, (DZ0 + DZ1) / 2, E.scene, { cast: false }));
  // the door leaf, swung open against the kitchen side of the wall
  const leaf = group(0.06, 0, DZ1, E.scene); add(tbox(0.045, DH - 0.03, DZ1 - DZ0 - 0.04, 1), '#f6efe0', 0.0, (DH - 0.03) / 2, -(DZ1 - DZ0) / 2, leaf); leaf.position.set(-0.11, 0, DZ0 + (DZ1 - DZ0) - 0.02); leaf.rotation.y = 0.0; leaf.position.z = DZ0 - 0.02; leaf.children.forEach((m) => m.position.z += 0); leaf.rotation.y = 0.12;
  add(new THREE.SphereGeometry(0.03, 10, 8), '#c9a24a', 0.05, 1.0, -(DZ1 - DZ0) + 0.1, leaf);
  // ground + dark roof line in front of the cutaway (no void under low shots)
  add(tbox(30, 0.1, 14, 1), mat({ map: P.planks(3601), rep: [10, 6], color: '#a8774c' }), 0, -0.07, ZF + 7, E.scene, { cast: false });
  add(tbox(30, 0.3, 14, 1), '#2a2230', 0, H + 0.25, ZF + 7, E.scene, { cast: false });

  // ---- living room: sofa, coffee table + taped box, floor lamp, window at dusk, picture, plant ----
  const sofa = group(-2.55, 0, ZB + 0.55, E.scene), SOF = mat({ map: P.fabric(3605, '#3f6f7a'), rep: [2, 1] });
  add(tbox(2.1, 0.42, 0.85, 1), SOF, 0, 0.21, 0, sofa); add(tbox(2.1, 0.55, 0.2, 1), SOF, 0, 0.62, -0.33, sofa);
  for (const s of [-1, 1]) add(tbox(0.2, 0.62, 0.85, 1), SOF, s * 1.0, 0.31, 0, sofa);
  add(tbox(0.42, 0.34, 0.14, 1), '#e8b04a', -0.55, 0.6, -0.2, sofa).rotation.z = 0.15; add(tbox(0.4, 0.32, 0.14, 1), '#e86e4a', 0.6, 0.6, -0.2, sofa).rotation.z = -0.12;
  const CT = { x: -2.25, z: 0.15 };
  add(tbox(1.1, 0.06, 0.6, 1), mat({ map: P.planks(3606), color: '#8a5a34' }), CT.x, 0.42, CT.z, E.scene); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(box(0.05, 0.39, 0.05), '#5a3a22', CT.x + a * 0.48, 0.195, CT.z + b * 0.24, E.scene);
  const pkg = X.boxPkg(E.scene, CT.x + 0.12, 0.45, CT.z, 0.5, 0.3, 0.36, '#c99a5a');
  const flamp = group(-3.85, 0, ZB + 0.45, E.scene); add(cyl(0.16, 0.18, 0.03, 18), '#2a2230', 0, 0.015, 0, flamp); add(cyl(0.02, 0.02, 1.5, 8), '#2a2230', 0, 0.76, 0, flamp);
  add(new THREE.ConeGeometry(0.26, 0.3, 20, 1, true), mat('#f2d08a', { side: THREE.DoubleSide }), 0, 1.55, 0, flamp, { cast: false });
  lamp(-3.7, 1.35, ZB + 0.8, '#ffc27a', 2.4, 5.5, 'living');
  const duskC = canvasTex(400, 300, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2c3566'); gr.addColorStop(0.7, '#c9708a'); gr.addColorStop(1, '#f2b07a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#3a2f4a'; for (const [x, ww, hh] of [[0, 90, 120], [100, 70, 170], [180, 110, 90], [300, 100, 150]]) g.fillRect(x, h - hh, ww, hh); g.fillStyle = '#ffd98a'; for (let i = 0; i < 14; i++) g.fillRect(12 + (i * 37) % 380, h - 20 - (i * 23) % 80, 10, 12); });
  X.window(E.scene, -2.55, 1.75, ZB + 0.06, 0, 1.3, 0.85, duskC.c);
  X.frame(E.scene, -1.1, 1.55, ZB + 0.05, 0, 0.42, 0.56, 3607);
  X.plant(E.scene, -0.55, ZB + 0.4, 0.95);
  const rug = add(tbox(2.0, 0.01, 1.4, 1), mat({ map: P.fabric(3608, '#c9a25a', '#e8d2a0'), rep: [2, 1] }), CT.x, 0.012, CT.z + 0.05, E.scene, { cast: false });
  // the "closed scene" veil over the living room (seen through the doorway in s06/s07)
  const veil = add(new THREE.PlaneGeometry(-XL - 0.12, H), new THREE.MeshBasicMaterial({ color: '#101820', transparent: true, opacity: 0, fog: false, depthWrite: false }), (XL - 0.12) / 2, H / 2, 1.3, E.scene, { cast: false, noink: true, ndSkip: true });
  veil.renderOrder = 4;

  // ---- kitchen: counter + upper cabinets + stove, fridge, backsplash, pendant ----
  const CX0 = 1.55, CX1 = 4.2, CZ = ZB + 0.38, CH = 0.95;
  add(tbox(CX1 - CX0, CH - 0.05, 0.6, 1), '#4f7a8c', (CX0 + CX1) / 2, (CH - 0.05) / 2, CZ, E.scene);
  add(tbox(CX1 - CX0 + 0.04, 0.05, 0.64, 1), mat({ map: P.marble(3609), color: '#f4efe6' }), (CX0 + CX1) / 2, CH - 0.025, CZ + 0.01, E.scene);
  for (let i = 0; i < 5; i++) { const x = CX0 + 0.27 + i * 0.53; add(box(0.47, 0.72, 0.012), '#5a8a9c', x, 0.42, CZ + 0.306, E.scene, { cast: false }); add(box(0.16, 0.025, 0.03), '#d9b45a', x, 0.7, CZ + 0.32, E.scene, { cast: false }); }
  add(tbox(CX1 - CX0, 0.62, 0.02, 1), mat({ map: P.checker(3610, '#f7f3ea', '#cfe3ea', 10), rep: [3, 1] }), (CX0 + CX1) / 2, CH + 0.31, ZB + 0.09, E.scene, { cast: false });
  add(tbox(CX1 - CX0, 0.7, 0.34, 1), '#4f7a8c', (CX0 + CX1) / 2, CH + 1.0, ZB + 0.25, E.scene);
  for (let i = 0; i < 5; i++) add(box(0.47, 0.6, 0.012), '#5a8a9c', CX0 + 0.27 + i * 0.53, CH + 1.0, ZB + 0.425, E.scene, { cast: false });
  for (const dx of [-0.16, 0.16]) for (const dz of [-0.13, 0.13]) { const b = add(new THREE.TorusGeometry(0.08, 0.014, 6, 20), '#2a2230', 3.2 + dx, CH + 0.005, CZ + dz, E.scene, { cast: false }); b.rotation.x = Math.PI / 2; }
  const pot = group(3.04, CH, CZ - 0.13, E.scene); add(cyl(0.12, 0.11, 0.16, 18), '#c9ccd2', 0, 0.08, 0, pot); add(cyl(0.125, 0.125, 0.02, 18), '#9aa0a8', 0, 0.17, 0, pot);
  X.glass(E.scene, 2.05, CH, CZ + 0.05, '#e8b04a'); X.plate(E.scene, 2.45, CH, CZ + 0.05, null);
  const fr = group(1.02, 0, ZB + 0.45, E.scene); add(tbox(0.85, 1.9, 0.75, 1), '#eef2f4', 0, 0.95, 0, fr); add(box(0.86, 0.02, 0.01), '#9aa4ac', 0, 1.25, 0.378, fr, { cast: false });
  add(box(0.04, 0.42, 0.05), '#9aa4ac', -0.34, 1.55, 0.4, fr); add(box(0.04, 0.5, 0.05), '#9aa4ac', -0.34, 0.85, 0.4, fr);
  add(box(0.14, 0.18, 0.01), '#e86e4a', 0.12, 1.5, 0.38, fr, { cast: false }); add(box(0.12, 0.12, 0.01), '#86b8e8', -0.1, 1.62, 0.38, fr, { cast: false });
  X.pendant(E.scene, 2.7, 2.2, -0.9, { col: '#2f5d4a', light: '#ffe2b0', i: 2.6, dist: 6 }); for (const l of E.scene.children) if (l.isPointLight && l.userData.group === 'warm') l.userData.group = 'kitchen';
  X.wallClock(E.scene, 4.92, 1.95, -0.4, -Math.PI / 2, 0.22).set(18 * 60 + 40, 0);
  X.plant(E.scene, 4.55, ZB + 0.45, 0.85);

  // ================= THE LAB (x = 40): two rooms joined by a doorway, and one long room (z = +7) =================
  const LX = 40, LBZ = -2.2;
  const LW = mat({ map: P.plaster(3611, 200), color: '#e9eef0' });
  const lab = room(E, E.scene, LX, 0.8, { w: 8.6, d: 6.0, h: 2.6, floor: mat({ map: P.checker(3612, '#e4e9ec', '#cdd6dc', 8), rep: [3, 2] }), wallTop: LW, wainH: 0.9, wallLow: mat('#c3ccd3'), ceil: '#d8dde0' });
  // two rooms joined by a doorway: left room cool mint-grey, right room warm sand (so the doorway clearly links two rooms)
  const LD0 = -1.55, LD1 = -0.45, LDH = 2.1;
  const LMINT = mat({ map: P.plaster(3613, 170), color: '#cfe6e1' }), LSAND = mat({ map: P.plaster(3614, 40), color: '#f1e3c6' });
  add(tbox(4.3, 2.6, 0.02, 1), LMINT, LX - 2.15, 1.3, LBZ + 0.075, E.scene, { cast: false }); add(tbox(4.3, 2.6, 0.02, 1), LSAND, LX + 2.15, 1.3, LBZ + 0.075, E.scene, { cast: false });
  add(tbox(0.02, 2.6, 6.0, 1), LMINT, LX - 4.225, 1.3, 0.8, E.scene, { cast: false });
  const lpart = (z0, z1, y0, y1) => { add(tbox(0.07, y1 - y0, z1 - z0, 1), LMINT, LX - 0.035, (y0 + y1) / 2, (z0 + z1) / 2, E.scene, { cast: false }); add(tbox(0.07, y1 - y0, z1 - z0, 1), LSAND, LX + 0.035, (y0 + y1) / 2, (z0 + z1) / 2, E.scene, { cast: false }); };
  lpart(LBZ, LD0, 0, 2.6); lpart(LD1, 3.7, 0, 2.6); lpart(LD0, LD1, LDH, 2.6);
  const labTrim = [add(tbox(0.2, LDH + 0.06, 0.07, 1), toonC('#f6efe0'), LX, (LDH + 0.06) / 2, LD0 - 0.035, E.scene), add(tbox(0.2, LDH + 0.06, 0.07, 1), toonC('#f6efe0'), LX, (LDH + 0.06) / 2, LD1 + 0.035, E.scene),
    add(tbox(0.2, 0.08, LD1 - LD0 + 0.14, 1), toonC('#f6efe0'), LX, LDH + 0.03, (LD0 + LD1) / 2, E.scene), add(tbox(0.16, 0.02, LD1 - LD0, 1), toonC('#f6efe0'), LX, 0.012, (LD0 + LD1) / 2, E.scene, { cast: false })];
  const lleaf = group(LX - 0.1, 0, LD0 - 0.02, E.scene); add(tbox(0.045, LDH - 0.03, LD1 - LD0 - 0.04, 1), '#f6efe0', 0, (LDH - 0.03) / 2, -(LD1 - LD0) / 2 + 0.02, lleaf); lleaf.visible = false;
  // tables at both ends of each walk
  const labT = (x, z, c, parent = E.scene) => { const gg = group(0, 0, 0, parent); add(tbox(0.7, 0.05, 0.5, 1), '#f4f6f7', x, 0.74, z, gg); for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) add(box(0.04, 0.72, 0.04), '#8a949c', x + a * 0.3, 0.36, z + b * 0.2, gg);
    add(tbox(0.16, 0.16, 0.16, 1), c, x, 0.845, z, gg); return gg; };
  labT(LX - 3.4, -1.0, '#e2574c'); labT(LX + 2.6, -1.75, '#e2574c');
  for (const x of [-2.6, 0, 2.6]) for (const z of [-1.0, 1.4]) add(box(1.1, 0.03, 0.5), glow('#f4fbff', 1.2), LX + x, 2.58, z, E.scene, { cast: false, noink: true });
  lamp(LX - 2, 2.2, -1.0, '#f4fbff', 1.6, 6, 'lab'); lamp(LX + 2, 2.2, -1.0, '#f4fbff', 1.6, 6, 'lab'); lamp(LX + 2, 2.2, 1.4, '#f4fbff', 1.4, 6, 'lab');
  add(tbox(10, 0.1, 12, 1), mat({ map: P.checker(3612, '#e4e9ec', '#cdd6dc', 8), rep: [3, 4] }), LX, -0.06, 3.8 + 6, E.scene, { cast: false });
  // the ONE long room (x = 60): same walk, no doorway
  const OX = 60, OZ = -0.4;
  room(E, E.scene, OX, OZ, { w: 7.6, d: 4.4, h: 2.6, floor: mat({ map: P.checker(3615, '#e4e9ec', '#cdd6dc', 8), rep: [3, 2] }), wallTop: LSAND, wainH: 0.9, wallLow: mat('#d9c9a6'), ceil: '#d8dde0' });
  labT(OX - 3.1, OZ - 1.2, '#e2574c'); labT(OX + 2.7, OZ - 1.2, '#e2574c');
  for (const x of [-2.4, 0, 2.4]) add(box(1.1, 0.03, 0.5), glow('#f4fbff', 1.2), OX + x, 2.58, OZ, E.scene, { cast: false, noink: true });
  lamp(OX - 2, 2.2, OZ, '#f4fbff', 1.6, 6, 'lab'); lamp(OX + 2, 2.2, OZ, '#f4fbff', 1.6, 6, 'lab');
  add(tbox(10, 0.1, 12, 1), mat({ map: P.checker(3615, '#e4e9ec', '#cdd6dc', 8), rep: [3, 4] }), OX, -0.06, OZ + 2.2 + 6, E.scene, { cast: false });
  add(tbox(10, 0.3, 12, 1), '#c3ccd3', OX, 2.75, OZ + 2.2 + 6, E.scene, { cast: false });

  // ================= clapperboard + page (X-ray props) =================
  const clapper = group(0, -9, 0, E.scene);
  const slateC = canvasTex(512, 360, (g, w, h) => { g.fillStyle = INK; g.fillRect(0, 0, w, h); g.strokeStyle = SOFT; g.lineWidth = 6; g.strokeRect(14, 14, w - 28, h - 28);
    g.beginPath(); g.moveTo(14, 150); g.lineTo(w - 14, 150); g.moveTo(w / 2, 150); g.lineTo(w / 2, h - 14); g.stroke();
    g.fillStyle = MINT; g.font = '700 74px "Space Grotesk", Inter'; g.textAlign = 'center'; g.fillText('LIVING ROOM', w / 2, 112);
    g.fillStyle = SOFT; g.font = '700 46px "Space Grotesk", Inter'; g.fillText('SCENE', w / 4, 225); g.fillText('TAKE', w * 3 / 4, 225); g.font = '700 84px "Space Grotesk", Inter'; g.fillText('1', w / 4, 318); g.fillText('1', w * 3 / 4, 318); });
  const stripes = canvasTex(512, 64, (g, w, h) => { g.fillStyle = SOFT; g.fillRect(0, 0, w, h); g.fillStyle = INK; for (let i = -1; i < 9; i++) { g.beginPath(); g.moveTo(i * 64, h); g.lineTo(i * 64 + 32, h); g.lineTo(i * 64 + 64, 0); g.lineTo(i * 64 + 32, 0); g.closePath(); g.fill(); } });
  const slate = new THREE.Mesh(box(0.9, 0.63, 0.04), [toonC(INK), toonC(INK), toonC(INK), toonC(INK), new THREE.MeshToonMaterial({ map: slateC.t }), toonC(INK)]); slate.castShadow = true; clapper.add(slate);
  const armG = group(-0.45, 0.33, 0, clapper); const arm = new THREE.Mesh(box(0.9, 0.11, 0.045), [toonC(INK), toonC(INK), toonC(INK), toonC(INK), new THREE.MeshToonMaterial({ map: stripes.t }), toonC(INK)]); arm.position.set(0.45, 0.055, 0); armG.add(arm);
  const base = new THREE.Mesh(box(0.9, 0.09, 0.045), [toonC(INK), toonC(INK), toonC(INK), toonC(INK), new THREE.MeshToonMaterial({ map: stripes.t }), toonC(INK)]); base.position.set(0, 0.36, 0); clapper.add(base);
  // the page that turns over the doorway (hinge on the doorway's near edge)
  const pageC = canvasTex(400, 840, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a8d8e8'; g.lineWidth = 4; for (let y = 120; y < h; y += 52) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.strokeStyle = '#e8a0a0'; g.beginPath(); g.moveTo(60, 0); g.lineTo(60, h); g.stroke(); g.strokeStyle = INK; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14);
    g.fillStyle = INK; g.font = '700 54px "Space Grotesk", Inter'; g.fillText('living room', 80, 100); g.strokeStyle = '#7a8088'; g.lineWidth = 5; g.beginPath(); g.moveTo(80, 160); g.lineTo(330, 160); g.moveTo(80, 212); g.lineTo(290, 212); g.stroke(); scissors(g, 210, 470, 0.9); });
  const pageG = group(0.1, 0.01, DZ1, E.scene); const pgW = DZ1 - DZ0, pageGeo = new THREE.PlaneGeometry(pgW, DH); pageGeo.rotateY(Math.PI); pageGeo.translate(-pgW / 2, DH / 2, 0);
  const page = new THREE.Mesh(pageGeo, new THREE.MeshToonMaterial({ map: pageC.t, side: THREE.FrontSide })); pageG.add(page); pageG.visible = false;
  const blankC = canvasTex(400, 840, (g, w, h) => { g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a8d8e8'; g.lineWidth = 4; for (let y = 120; y < h; y += 52) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } g.strokeStyle = INK; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14); });
  pageG.add(new THREE.Mesh(pageGeo, new THREE.MeshToonMaterial({ map: blankC.t, side: THREE.BackSide })));

  // thought cards (3D billboards): the scissors plan
  const thoughtC = canvasTex(640, 330, (g, w, h) => thought(g, w, h, false)), thoughtF = canvasTex(640, 330, (g, w, h) => thought(g, w, h, true));
  const plan = bb(thoughtC, 0.95, 0.49), planF = bb(thoughtF, 0.95, 0.49);
  const busy = ICONS.map((c) => bb(c, 0.34, 0.34));
  const mem1 = bb(MEM, 0.42, 0.42, { depthTest: false, order: 9 }), mem2 = bb(MEM, 0.42, 0.42, { depthTest: false, order: 9 }), mem2x = bb(MEMX, 0.42, 0.42, { depthTest: false, order: 9 });

  // ================= shots =================
  const T = {}; for (let i = 1; i <= 13; i++) { T['s' + String(i).padStart(2, '0')] = i === 1 ? 0 : st(i) + 0.03; if (i === 4) T.s04b = wd(4, 3) - 0.05; }
  const shots = Object.entries(T).map(([id, start]) => ({ id, start }));
  const shotAt = (t) => { let id = 's01'; for (const [k, v] of Object.entries(T)) if (t >= v) id = k; return id; };
  const aim = (tg, Wd, yaw = 0, pitch = 8, fov = 36) => { const hf = 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 0.5625), d = Wd / (2 * Math.tan(hf / 2));
    const y = yaw * Math.PI / 180, p = pitch * Math.PI / 180; return { pos: [tg[0] + Math.sin(y) * Math.cos(p) * d, tg[1] + Math.sin(p) * d, tg[2] + Math.cos(y) * Math.cos(p) * d], look: [...tg], fov }; };
  const k = (t, tg, Wd, yaw, pitch, fov, o = {}) => ({ t, ...aim(tg, Wd, yaw, pitch, fov), ...o });
  const D0 = { x: 0.72, z: -0.02 }, D1 = { x: 1.4, z: -0.35 };                 // Dana, just inside the kitchen (frame 0 / loop)
  const FREEZE = wd(4, 5) + 0.18;                   // "doorway": she is on the threshold, time stops
  const walkX = (t) => lerp(-1.75, -0.02, EASE.smooth(ramp(t, T.s04 + 0.1, FREEZE)));
  const FZ = -0.3; const walkZ = (t) => lerp(-0.45, FZ, EASE.smooth(ramp(t, T.s04 + 0.1, FREEZE)));
  const LAB8 = { a: LX - 2.6, b: LX + 1.2, z: -1.0 }, LAB9 = { a: OX - 2.6, b: OX + 2.1, z: OZ - 0.5 };
  const lab8x = (t) => lerp(LAB8.a, LAB8.b, EASE.smooth(ramp(t, T.s08 + 0.25, we(8, 10) + 0.1)));
  const lab9x = (t) => lerp(LAB9.a, LAB9.b, EASE.smooth(ramp(t, T.s09 + 0.1, we(9, 7))));
  const F0 = [k(0, [D0.x + 0.3, 1.2, D0.z - 0.2], 2.3, 40, 3, 52), k(T.s02, [D0.x + 0.3, 1.22, D0.z - 0.2], 2.15, 37, 3, 52)];
  EASE.lin = EASE.lin || ((x) => clamp(x));
  const track = (a, b, f, Wd, pitch) => { const ks = []; for (let t = a; t < b + 0.3; t += 0.3) ks.push(k(Math.min(t, b), f(Math.min(t, b)), Wd, lerp(8, -6, ramp(t, a, b)), pitch, 50, { ease: 'lin' })); return ks; };
  const K = {
    s01: F0,
    s02: [k(T.s02, [D0.x + 0.05, 1.62, D0.z], 1.3, 8, 0, 44), k(T.s03, [D0.x + 0.05, 1.64, D0.z], 1.15, 4, 0, 44)],
    s03: [k(T.s03, [-2.0, 1.15, -0.2], 2.6, -24, 10, 46), k(wd(3, 4), [-2.0, 1.2, -0.25], 2.3, -18, 10, 46), k(T.s04, [-2.0, 1.22, -0.25], 2.15, -14, 10, 46)],
    s04: [k(T.s04, [-1.1, 1.15, -0.3], 3.2, -44, 0, 52), k(T.s04b, [-0.7, 1.15, -0.3], 3.0, -38, 0, 52)],
    s04b: [k(T.s04b, [-0.05, 1.2, -0.12], 2.7, 58, 4, 50), k(T.s05, [-0.05, 1.22, -0.12], 2.4, 62, 4, 50)],
    s05: [k(T.s05, [0.1, 1.35, -0.12], 2.0, 30, -6, 52), k(T.s06, [0.1, 1.37, -0.12], 1.8, 34, -6, 52)],
    s06: [k(T.s06, [-1.05, 1.3, 0.0], 3.0, -58, 4, 56), k(T.s07, [-1.05, 1.3, 0.0], 2.8, -54, 4, 56)],
    s07: [k(T.s07, [-1.2, 1.05, -0.15], 2.7, -50, 10, 50), k(T.s08, [-1.3, 1.0, -0.1], 2.5, -46, 12, 50)],
    s08: [k(T.s08, [LX - 0.4, 1.2, -1.0], 3.3, 80, 4, 52), k(T.s09, [LX - 0.1, 1.2, -1.0], 3.0, 76, 4, 52)],
    s09: track(T.s09, T.s10, (t) => [Math.min(OX + 1.7, lab9x(t) + 0.3), 1.25, LAB9.z], 3.3, 6),
    s10: [k(T.s10, [1.5, 1.45, 0.3], 2.2, 14, 3, 48), k(T.s11, [1.5, 1.5, 0.3], 1.95, 6, 3, 48)],
    s11: [k(T.s11, [1.55, 1.2, -0.5], 2.7, 24, 5, 48), k(T.s12, [1.55, 1.2, -0.5], 2.5, 20, 5, 48)],
    s12: [k(T.s12, [0.7, 1.2, -0.2], 3.0, 66, 3, 52), k(T.s13, [0.7, 1.2, -0.2], 2.7, 62, 3, 52)],
    s13: [k(T.s13, [D0.x + 0.1, 1.22, D0.z - 0.1], 2.15, 43, 3, 50), F0[0]].map((x, i) => i ? { ...x, t: total } : x),
  };
  const shake = [{ t: FREEZE, a: 0.25 }, { t: wd(6, 9) + 0.05, a: 0.35 }];
  const cam = (t) => { const s = shotAt(t), lab = s === 's08' || s === 's09';
    const c = camKeys(K[s], t, { shake, hand: 0.004, creep: 0.02 });
    return lab ? (s === 's08' ? E.keepInside(c, [LX - 4.2, 0.2, -2.1], [LX + 4.2, 2.45, 3.6]) : E.keepInside(c, [OX - 3.7, 0.2, OZ - 2.1], [OX + 3.7, 2.45, 12])) : E.keepInside(c, [XL + 0.15, 0.2, ZB + 0.15], [XR - 0.15, H - 0.12, ZF - 0.12]); };
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const dof = (t) => { const s = shotAt(t), c = cam(t); return { focus: dist(c.pos, K[s][0].look), cinf: s === 's02' || s === 's10' ? 1.6 : s === 's08' || s === 's09' ? 0.4 : 0.9 }; };
  const frozen = (t) => t >= FREEZE && t < T.s11;       // Reality Freeze: from the doorway until "Your memory didn't fail."

  // ================= light =================
  const EVE = { sky: '#ffe6cc', ground: '#4a3040', hemi: 1.05, sun: '#ffd9b0', sunI: 0.5, az: 200, el: 30, fog: '#3a3050', fogNear: 30, fogFar: 90, skyTop: '#2c3566', skyHor: '#c9708a',
    sat: 1.12, vig: 0.26, card: '#ffffff', gain: '#fff6ec', lift: '#000000', grain: 0.02, shadowExt: 7, lamps: { living: 1, kitchen: 1, lab: 0 } };
  const XRAY = { ...EVE, hemi: 0.85, sunI: 0.15, card: '#fff2e6', gain: '#dcefee', lift: '#050c12', sat: 0.88, vig: 0.5, grain: 0.03, lamps: { living: 0.55, kitchen: 0.6, lab: 0 } };
  const XRAY_CLOSED = { ...XRAY, lamps: { living: 0.08, kitchen: 0.6, lab: 0 } };
  const LAB = { sky: '#f4fbff', ground: '#9aa4ac', hemi: 1.15, sun: '#ffffff', sunI: 0.4, az: 200, el: 50, fog: '#e9eef0', fogNear: 30, fogFar: 90, skyTop: '#cfe3f5', skyHor: '#e9eef0',
    sat: 0.92, vig: 0.3, card: '#eef8f8', gain: '#eaf6f6', lift: '#04080c', grain: 0.02, shadowExt: 8, lamps: { living: 0, kitchen: 0, lab: 1 } };
  const REVEAL = { ...EVE, gain: '#fff4e6', sat: 1.16, vig: 0.22 };
  const light = (t) => { const s = shotAt(t);
    if (s === 's08' || s === 's09') return LAB;
    if (s === 's06' && t > wd(6, 9)) return XRAY_CLOSED; if (s === 's07') return XRAY_CLOSED;
    if (s === 's10') return { ...XRAY, lamps: { living: 0.4, kitchen: 0.8, lab: 0 }, sat: 0.92 };
    if (frozen(t)) return XRAY; if (s === 's11' || s === 's12' || s === 's13') return REVEAL; return EVE; };

  // ================= world animation =================
  const bill = (m, p, c) => { m.position.set(...p); m.lookAt(c.pos[0], c.pos[1], c.pos[2]); m.visible = true; };
  const update = (t) => {
    const s = shotAt(t), c = cam(t);
    const xr = frozen(t) && s !== 's08' && s !== 's09';
    const glowOn = xr ? 0.55 + 0.45 * Math.sin(t * 5) : 0;
    for (const m of trims) m.material = xr ? trimX : trimM;
    trimX.color.set(MINT).multiplyScalar(0.9 + glowOn * 0.5);
    for (const m of labTrim) m.material = s === 's08' ? trimX : trimM;
    // veil over the living room: the scene closes on "scene"
    veil.material.opacity = 0;
    // clapperboard: rises in the doorway (living side) during s06 and snaps on "scene"
    clapper.visible = s === 's06';
    if (s === 's06') { const up = EASE.back(ramp(t, T.s06 + 0.1, T.s06 + 0.6)); clapper.position.set(-1.3, 1.2 + 0.2 * up, -0.72); clapper.scale.setScalar(0.5 + 0.5 * up); clapper.rotation.y = -1.0;
      const snap = ramp(t, wd(6, 9) - 0.18, wd(6, 9) + 0.02); armG.rotation.z = (1 - EASE.easeIn(snap)) * 0.55; }
    // the page turns over the doorway (s12)
    pageG.visible = (s === 's12' && t > wd(12, 2) - 0.3) || (s === 's13' && t < T.s13 + 0.7); pageG.children.forEach((m) => { m.material.transparent = true; m.material.opacity = s === 's13' ? 1 - ramp(t, T.s13 + 0.05, T.s13 + 0.6) : ramp(t, wd(12, 2) - 0.3, wd(12, 2) - 0.1); });
    if (s === 's13') pageG.rotation.y = Math.PI * 1.5;
    if (s === 's12') { const q = EASE.smooth(ramp(t, wd(12, 2) - 0.25, we(12, 4))); pageG.rotation.y = Math.PI * 0.5 + q * Math.PI; }
    // the plan (scissors thought)
    plan.visible = planF.visible = false;
    if (false) {
    if (s === 's03') bill(plan, [-1.25, 2.02 + Math.sin(t * 3) * 0.02, -0.3], c);
    if (s === 's04' || s === 's04b') bill(plan, [walkX(t) - 0.42, 1.98 + (frozen(t) ? 0 : Math.sin(t * 3) * 0.02), walkZ(t)], c);
    if (s === 's05') { bill(plan, [-0.55, 1.62, DZ0 + 0.12], c); plan.scale.setScalar(0.75); } else plan.scale.setScalar(1);
    if (s === 's06') bill(plan, [-0.44, 1.98, (DZ0 + DZ1) / 2], c);
    if (s === 's07') { const q = EASE.smooth(ramp(t, wd(7, 3) - 0.2, we(7, 5))); bill(planF, [lerp(-0.44, -2.0, q), lerp(1.98, 0.85, q), lerp((DZ0 + DZ1) / 2, 0.15, q)], c); planF.scale.setScalar(lerp(1, 0.75, q)); }
    if (s === 's02') { const q = ramp(t, wd(2, 3) - 0.15, wd(2, 3) + 0.25); if (q < 1) { bill(planF, [D0.x + 0.15, 2.17, D0.z + 0.1], c); planF.material.opacity = 1 - q; planF.scale.setScalar(0.7 + q * 0.25); } }
    else planF.material.opacity = 1;
    }
    // busy head icons orbiting Dana (s10)
    const SLOT = [[-0.42, 2.06], [0.42, 2.1], [-0.52, 1.62], [0.52, 1.66]];
    busy.forEach((m, i) => { m.visible = false; if (true) return; const pop = EASE.back(ramp(t, T.s10 + 0.15 + i * 0.3, T.s10 + 0.45 + i * 0.3));
      if (pop <= 0) return; bill(m, [1.5 + SLOT[i][0] + Math.sin(t * 2 + i) * 0.03, SLOT[i][1] + Math.sin(t * 2.6 + i * 2) * 0.03, 0.42], c); m.scale.setScalar(pop); });
    // lab memory cards
    mem1.visible = mem2.visible = mem2x.visible = false;
    if (false) { const x = lab8x(t), lost = x > LX + 0.25; if (!lost) { bill(mem2, [x, 2.02, LAB8.z], c); mem2.scale.setScalar(1); } else { const q = ramp(x, LX + 0.25, LX + 1.0); bill(mem2x, [x, 2.02, LAB8.z], c); mem2x.scale.setScalar(1 - 0.15 * q); } }
    if (false) { bill(mem1, [lab9x(t), 2.05 + Math.sin(t * 4) * 0.02, LAB9.z], c); mem1.scale.setScalar(1 + 0.08 * Math.sin(t * 6)); }
  };

  // ================= cast =================
  const LK = {
    dana: { skin: E.SKINS[2], hair: '#5a2a1c', style: 'bun', top: '#3d6fa8', topKind: 'sweater', pants: '#2e2a3a', shoes: '#f0ece4' },
    p1: { skin: E.SKINS[4], hair: '#1e1512', style: 'short', top: '#4f8a6a', topKind: 'hoodie', pants: '#3a3a44', shoes: '#2a2a2a' },
    p2: { skin: E.SKINS[0], hair: '#c7642e', style: 'curly', top: '#c0476a', topKind: 'shirt', pants: '#2e3446', shoes: '#4a2f22' },
  };
  const tF = (t) => frozen(t) ? FREEZE : t;      // frozen pose time
  const actors = (t) => {
    const s = shotAt(t), A = [], tt = tF(t);
    const dana = (x, z, pose, o = {}) => A.push(actor({ id: 'dana', look: LK.dana, seed: 36, x, y: 0, z, main: true, ...o, pose: alive(o.tl ?? t, 36, { ...pose, back: !!o.back }) }));
    if (s === 's01' || s === 's02' || s === 's13') {
      const blank = s === 's02' && t > wd(2, 3) - 0.1, back = s === 's13' ? EASE.smooth(ramp(t, T.s13, T.s13 + 1.3)) : 1, walking = s === 's13' && back < 1;
      dana(lerp(D1.x, D0.x, back), lerp(D1.z, D0.z, back), s === 's13' ? { expr: walking ? 'smile' : 'think', L: walking ? 'hang' : 'temple', R: 'hang', facing: walking ? -1 : 0, look: -0.4, mode: walking ? 'walk' : 'stand', step: (t * 1.4) % 1 } : { expr: blank ? 'bored' : 'think', L: s === 's02' ? 'chin' : 'temple', R: 'hang', facing: 0, look: s === 's02' ? 0.6 : -0.4 });
      if (s === 's01' || s === 's13' && back >= 1) A.push(fxCard({ id: 'q', kind: 'question', args: [], x: D0.x + 0.48, y: 1.42 + Math.sin(t * 4) * 0.03, z: D0.z + 0.1, s: 0.26 }));
    }
    if (s === 's03') dana(-1.75, -0.45, { expr: t < wd(3, 4) ? 'think' : 'happy', L: 'hip', R: t < wd(3, 4) ? 'chin' : 'point', facing: -1, look: -0.6 });
    if (s === 's04' || s === 's04b') { const walking = t < FREEZE; dana(walkX(t), walkZ(t), { expr: 'smile', L: walking ? 'hang' : 'hang', R: 'hang', facing: 1, look: 0.5, mode: walking ? 'walk' : 'walk', step: (tt * 1.4) % 1 }, { tl: tt }); }
    if (s === 's05' || s === 's06' || s === 's07') dana(0.0, FZ, { expr: 'smile', L: 'hang', R: 'hang', facing: 1, look: 0.5, mode: 'walk', step: (FREEZE * 1.4) % 1 }, { tl: FREEZE, back: s !== 's05' });
    if (s === 's08') { const x = lab8x(t), lost = x > LX + 0.25; A.push(actor({ id: 'p2', look: LK.p2, seed: 82, x, y: 0, z: LAB8.z, main: true, pose: alive(t, 82, { expr: lost ? 'sideeye' : 'neutral', L: 'hang', R: 'hang', facing: 1, look: 0.4, mode: t < we(8, 10) ? 'walk' : 'stand', step: (t * 1.4) % 1 }) }));
      if (lost && t > we(8, 10)) A.push(fxCard({ id: 'q8', kind: 'question', args: [], x: x + 0.1, y: 1.6, z: LAB8.z - 0.35, s: 0.22 })); }
    if (s === 's09') A.push(actor({ id: 'p1', look: LK.p1, seed: 91, x: lab9x(t), y: 0, z: LAB9.z, main: true, pose: alive(t, 91, { expr: t > we(9, 7) ? 'happy' : 'smile', L: 'hang', R: t > we(9, 7) ? 'point' : 'hang', facing: 1, look: 0.4, mode: t < we(9, 7) ? 'walk' : 'stand', step: (t * 1.4) % 1 }) }));
    if (s === 's10') { dana(1.5, 0.3, { expr: 'nervous', L: 'temple', R: 'hold', hold: { R: 'phone' }, facing: 0, look: Math.sin(t * 2.2) * 0.8 });
      A.push(fxCard({ id: 'sw', kind: 'sweat', args: [], x: 1.72, y: 1.66, z: 0.4, s: 0.14 })); }
    if (s === 's11' || s === 's12') { const sm = s === 's12' && t > wd(12, 3); dana(D1.x, D1.z, { expr: sm ? 'laugh' : 'smile', L: sm ? 'shrug' : 'hang', R: sm ? 'shrug' : 'hang', facing: s === 's12' ? 0 : 1, look: 0.5 }); }
    return A;
  };

  // ================= X-01 overlay =================
  let x01Key = '';
  const X01P = (t) => null; const X01P_old = (t) => { const s = shotAt(t);  // { at: world point at his feet, h: metres tall, face, alpha }
    if (s === 's05') return { at: [0.62, 1.0, -0.5], h: 0.48, face: t < wd(5, 4) ? 'sorprendido' : 'curioso', enter: T.s05 + 0.15, from: [1, 0] };
    if (s === 's06') return { at: [-0.65, 0.85, 1.0], h: 0.5, face: t < wd(6, 9) ? 'pensando' : 'sorprendido' };
    if (s === 's07') return { at: [CT.x + 0.75, 0.48, CT.z + 0.1], h: 0.42, face: 'avergonzado', reach: true };
    if (s === 's11') return { at: [1.95, CH + 0.02, CZ + 0.12], h: 0.6, face: 'empatico', enter: T.s11 + 0.05, from: [0, -1] };
    if (s === 's12') return { at: [1.0, 0.03, 0.75], h: 0.42, face: t > wd(12, 3) ? 'descubre' : 'contento', antenna: t > wd(12, 3) };
    return null; };
  const v3 = new THREE.Vector3();
  const projPx = (p) => { v3.set(...p).project(E.camera); return [(v3.x + 1) / 2 * 1080, (1 - v3.y) / 2 * 1920]; };
  const drawX01 = (t) => {
    const o = X01P(t); if (!o) { x01El.style.opacity = 0; return; }
    if (o.face !== x01Key) { x01Key = o.face; x01El.innerHTML = X01[o.face]; const ln = x01El.querySelector('#antena line'); if (ln) { const h = ln.cloneNode(); h.setAttribute('stroke', '#F3F5F2'); h.setAttribute('stroke-width', '11'); ln.parentNode.insertBefore(h, ln); } }
    const [fx, fy] = projPx(o.at), [, hy] = projPx([o.at[0], o.at[1] + o.h, o.at[2]]); const hpx = Math.max(60, fy - hy), sc = hpx / 380;
    const bob = Math.sin(t * Math.PI) * 6 * sc, tilt = o.face === 'curioso' ? -8 : o.face === 'pensando' ? 6 : Math.sin(t * 1.3) * 3;
    let ent = 1, dx = 0, dy = 0; if (o.enter !== undefined) { const q = ramp(t, o.enter, o.enter + 0.32); ent = q < 1 ? 0.6 + 0.45 * EASE.back(q) : 1; dx = (1 - EASE.easeOut(q)) * (o.from ? o.from[0] : 0) * 220; dy = (1 - EASE.easeOut(q)) * (o.from ? o.from[1] : 0) * 220; x01El.style.opacity = Math.min(1, q * 3); } else x01El.style.opacity = 1;
    const fxc = Math.max(150 + 200 * sc, Math.min(880 - 200 * sc, fx)); x01El.style.transform = `translate(${fxc - 200 + dx}px, ${fy - 400 + dy - bob}px) scale(${sc * ent}) rotate(${tilt}deg)`;
    const cara = x01El.querySelector('#cara'); if (cara) { const bl = (t * 30) % 110 < 4 || ((t * 30) % 110 > 9 && (t * 30) % 110 < 12); cara.style.transformOrigin = '200px 145px'; cara.style.transform = bl ? 'scaleY(0.12)' : ''; }
    const ant = x01El.querySelector('#luz-antena'); if (ant) { const on = o.antenna ? 1 : 0.35 + 0.15 * Math.sin(t * 4); ant.setAttribute('r', 11 * (1 + 0.45 * on * (0.8 + 0.2 * Math.sin(t * 9)))); ant.style.filter = o.antenna ? 'drop-shadow(0 0 14px #D7A968) drop-shadow(0 0 30px #D7A968)' : ''; }
  };

  // ================= the scissors thought (screen overlay anchored to a world point, drawn above the ink) =================
  const SCI = `<svg width="86" height="86" viewBox="-60 -170 120 260"><g stroke="#101820" stroke-width="10" stroke-linejoin="round">
    <g transform="rotate(-18)"><path d="M-7 0 L0 -150 L9 0Z" fill="#d9dee4"/><ellipse cx="0" cy="62" rx="30" ry="40" fill="#e2574c"/><ellipse cx="0" cy="62" rx="14" ry="22" fill="#fff8ec"/></g>
    <g transform="rotate(18)"><path d="M-7 0 L0 -150 L9 0Z" fill="#d9dee4"/><ellipse cx="0" cy="62" rx="30" ry="40" fill="#e2574c"/><ellipse cx="0" cy="62" rx="14" ry="22" fill="#fff8ec"/></g></g></svg>`;
  let thinkKey = '';
  const THINK = (t) => { const s = shotAt(t), head = (x, z, y = 1.98) => [x, y, z];
    if (s === 's02') { const q = ramp(t, wd(2, 3) - 0.1, wd(2, 3) + 0.3); return q < 1 ? { at: head(D0.x, D0.z, 2.02), sc: 1.0, faded: true, alpha: 1 - q, pop: 1 + q * 0.25 } : null; }
    if (s === 's03') { const q = ramp(t, T.s03 + 0.3, T.s03 + 0.6); return q > 0 ? { at: head(-1.75, -0.45, 2.0), sc: 0.9, pop: 0.6 + 0.4 * EASE.back(q) } : null; }
    if (s === 's04' || s === 's04b') return { at: head(walkX(t), walkZ(t), 2.0), sc: s === 's04' ? 0.8 : 0.85 };
    if (s === 's05' || s === 's06') return { at: head(0.0, FZ, 2.0), sc: s === 's05' ? 0.85 : 0.75 };
    if (s === 's07') { const q = EASE.smooth(ramp(t, wd(7, 3) - 0.25, we(7, 5))); return { at: [lerp(-0.2, CT.x + 0.12, q), lerp(2.0, 0.75, q), lerp((DZ0 + DZ1) / 2, CT.z, q)], sc: lerp(0.85, 0.7, q), faded: q > 0.55 }; }
    return null; };
  const drawThink = (t) => { const o = THINK(t); if (!o || CLEAN) { thinkEl.style.opacity = 0; return; }
    const key = o.faded ? 'f' : 'n'; if (key !== thinkKey) { thinkKey = key; thinkEl.className = o.faded ? 'f' : '';
      thinkEl.innerHTML = `<div class="b">${SCI}<span>${o.faded ? '...?' : 'scissors'}</span></div><div class="d" style="width:34px;height:34px;left:70px;bottom:-46px"></div><div class="d" style="width:20px;height:20px;left:42px;bottom:-80px"></div>`; }
    const [px, py] = projPx(o.at), w = thinkEl.firstChild.offsetWidth || 420, sc = o.sc * (o.pop ?? 1), W = w * sc;
    const x = Math.max(115, Math.min(900 - W, px - 0.25 * W)), y = Math.max(640, py) - 200 * sc;
    thinkEl.style.transform = `translate(${x}px, ${y}px) scale(${sc})`; thinkEl.style.transformOrigin = '0 0'; thinkEl.style.opacity = o.alpha ?? 1; };

  // ================= 2D overlays anchored to world points (icons, badges): drawn above the ink like X-01 =================
  const OV = {}, camR = new THREE.Vector3();
  const ovShow = (key, cv, p, wM, o = {}) => { let el = OV[key]; if (!el) { el = document.createElement('img'); el.src = cv.toDataURL(); el.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;z-index:1;filter:drop-shadow(0 6px 6px rgba(16,24,32,.3))'; stage.insertBefore(el, document.getElementById('title')); OV[key] = el; }
    camR.setFromMatrixColumn(E.camera.matrixWorld, 0); const [px, py] = projPx(p), [qx, qy] = projPx([p[0] + camR.x * wM, p[1] + camR.y * wM, p[2] + camR.z * wM]); const W = Math.hypot(qx - px, qy - py) * (o.s ?? 1);
    el.style.width = W + 'px'; el.style.transform = `translate(${px - W / 2}px, ${py - W / 2}px)`; el.style.opacity = o.alpha ?? 1; el.dataset.on = '1'; };
  const drawOv = (t) => { for (const el of Object.values(OV)) el.dataset.on = ''; const s = shotAt(t);
    if (s === 's10') { const SL = [[-0.42, 2.06], [0.42, 2.1], [-0.52, 1.62], [0.52, 1.66]];
      ICONS.forEach((ic, i) => { const pop = EASE.back(ramp(t, T.s10 + 0.15 + i * 0.3, T.s10 + 0.45 + i * 0.3)); if (pop > 0) ovShow('ic' + i, ic.c, [1.5 + SL[i][0] + Math.sin(t * 2 + i) * 0.03, SL[i][1] + Math.sin(t * 2.6 + i * 2) * 0.03, 0.42], 0.34, { s: pop }); }); }
    if (s === 's08') { const x = lab8x(t), lost = x > LX + 0.25, q = ramp(x, LX + 0.25, LX + 1.0); ovShow(lost ? 'mx' : 'm2', (lost ? MEMX : MEM).c, [x, 2.2, LAB8.z], 0.42, { s: lost ? 1 - 0.15 * q : 1 }); }
    if (s === 's09') ovShow(t > we(9, 7) - 0.2 ? 'mok' : 'm1', (t > we(9, 7) - 0.2 ? MEMOK : MEM).c, [lab9x(t), 2.12 + Math.sin(t * 4) * 0.02, LAB9.z], 0.42, { s: 1 + 0.06 * Math.sin(t * 6) });
    for (const el of Object.values(OV)) if (!el.dataset.on) el.style.opacity = 0; };

  // ================= text =================
  const M_ = (a, cls = '', fs = 112) => `<span class="mid ${cls}" style="font-size:${fs}px">${a}</span>`, B_ = (a, cls = '', fs = 200) => `<span class="big ${cls}" style="font-size:${fs}px">${a}</span>`;
  const SC = `<svg width="78" height="78" viewBox="-60 -170 120 260" style="vertical-align:-14px;margin-right:12px"><g stroke="#101820" stroke-width="9" stroke-linejoin="round">
    <g transform="rotate(-18)"><path d="M-7 0 L0 -150 L9 0Z" fill="#d9dee4"/><ellipse cx="0" cy="62" rx="30" ry="40" fill="#e2574c"/><ellipse cx="0" cy="62" rx="14" ry="22" fill="#fff8ec"/></g>
    <g transform="rotate(18)"><path d="M-7 0 L0 -150 L9 0Z" fill="#d9dee4"/><ellipse cx="0" cy="62" rx="30" ry="40" fill="#e2574c"/><ellipse cx="0" cy="62" rx="14" ry="22" fill="#fff8ec"/></g></g></svg>`;
  const ui = (t) => {
    const s = shotAt(t), o = { capY: s === 's02' ? 1430 : 1380 };
    if (s === 's01') { o.title = M_('YOU CAME IN', '', 118) + M_('FOR... WHAT?', 'y', 118); o.titleK = 1; }
    if (s === 's02' && t > wd(2, 3) - 0.1) { o.title = M_('GONE.', 'y', 150); o.titleK = (t - wd(2, 3) + 0.1) / 0.3; }
    if (s === 's03') { o.title = M_('10 SECONDS', 'y', 120) + M_('EARLIER', '', 100); o.titleK = (t - T.s03) / 0.3; }
    if (s === 's04b') { if (t > FREEZE - 0.05) { o.title = M_('THE DOORWAY', 'y', 118); o.titleK = (t - FREEZE + 0.05) / 0.3; o.flash = 0.45 * Math.max(0, 1 - (t - FREEZE) / 0.35); o.flashCol = MINT; } }
    if (s === 's05' && t > wd(5, 4) - 0.15) { o.title = M_('EVENT', 'y', 150) + M_('BOUNDARY', 'y', 150); o.titleK = (t - wd(5, 4) + 0.15) / 0.3; }
    if (s === 's06') { if (t > wd(6, 9) - 0.1) { o.title = M_('SCENE', '', 140) + M_('CLOSED', 'y', 140); o.titleK = (t - wd(6, 9) + 0.1) / 0.3; } }
    if (s === 's07') { if (t > wd(7, 4) - 0.1) { o.title = M_('FILED BACK', '', 120) + M_('THERE', 'y', 120); o.titleK = (t - wd(7, 4) + 0.1) / 0.3; } }
    if (s === 's08') { const lostT = lab8x(t) > LX + 0.25; o.title = lostT ? M_('DOORWAY:', '', 112) + M_('FORGOT MORE', 'w', 118) : M_('LAB TEST', '', 118); o.titleK = (t - T.s08) / 0.3; }
    if (s === 's09') { o.title = M_('SAME WALK,', '', 110) + M_('ONE ROOM', 'y', 118); o.titleK = (t - T.s09) / 0.3; }
    if (s === 's10' && t > wd(10, 1) - 0.1) { o.title = M_('BUSY HEAD', '', 120) + M_('FORGETS MORE', 'w', 120); o.titleK = (t - wd(10, 1) + 0.1) / 0.3; }
    if (s === 's12') { if (t > wd(12, 3) - 0.1) { o.title = M_('PAGE', '', 140) + M_('TURNED', 'y', 140); o.titleK = (t - wd(12, 3) + 0.1) / 0.3; } }
    if (s === 's13') { o.title = M_('HOW MANY DOORS', '', 104) + M_('TODAY?', 'y', 150); o.titleK = (t - T.s13) / 0.3; }
    // scan line on the freeze (top -> bottom) and when the room is closed
    const sc = (a) => ramp(t, a, a + 0.55);
    const q = s === 's04b' && t > FREEZE - 0.05 ? sc(FREEZE - 0.05) : s === 's11' ? sc(T.s11 - 0.02) : 1;
    scanEl.style.opacity = !CLEAN && q > 0 && q < 1 ? 1 : 0; scanEl.style.top = (q * 1920 - 7) + 'px';
    drawX01(t); drawThink(t); drawOv(t);
    return o;
  };
  const KEY = ['kitchen', 'gone', 'doorway', 'boundary', 'scene', 'filed', 'forgot', 'room', 'busy', 'page', 'doors'];
  // Exi 3D (engine/x01, CRAFT §6): 2 short entries only (~5 s, ~10 %): reacts to "event boundary" and lights his antenna on "page"
  const A0 = we(5, 5) + 0.2, A1 = wd(6, 9) + 0.45, B0 = wd(12, 3) + 0.2, B1 = T.s13 - 0.05;
  const x01 = [
    { t: 0, visible: 0, x: 2.6, y: -1.0, scale: 0.5, expr: 'neutral' },
    { t: A0 - 0.01, visible: 0, x: 2.6 },
    { t: A0, visible: 1, x: 2.6, y: -1.0, expr: 'curious', lookX: -1, yaw: -0.3 },
    { t: A0 + 0.35, x: 1.45, ease: 'backOut' },
    { t: A0 + 0.9, expr: 'surprised', antenna: 0.6, squash: 0.15, ease: 'out' },
    { t: A0 + 1.3, squash: 0 },
    { t: wd(6, 9) + 0.15, expr: 'amazed', lookX: -0.8 },
    { t: A1 - 0.3, x: 1.45 },
    { t: A1, x: 2.7, ease: 'backIn' },
    { t: A1 + 0.01, visible: 0 },
    { t: B0 - 0.01, visible: 0, x: -1.05, y: -2.6, expr: 'happy', antenna: 0, lookX: 0.6 },
    { t: B0, visible: 1, y: -3.6 },
    { t: B0 + 0.35, y: -2.2, ease: 'backOut' },
    { t: B0 + 0.6, expr: 'laughing', antenna: 1, armR: 1, waveR: 1 },
    { t: B1, y: -2.2 },
  ];
  return { shots, cam, dof, light, update, actors, ui, KEY, SPEAKERS: { dana: '#ffd08a' } };  // owner 4/12/2026: no Exi in any video
}
