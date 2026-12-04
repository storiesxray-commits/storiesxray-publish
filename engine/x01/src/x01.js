// X-01, the Stories X-Ray character, in real 3D (three.js). Built by code: free, identical in every video.
// Everything is a pure function of timeline time t (seconds): no Date, no unseeded random, no timers.
// Usage (classic script, after loading engine/x01/x01.bundle.js):
//   const rig = X01.create(canvas, { dist: 9 });
//   const track = X01.track([{ t: 0, x: 4 }, { t: 0.5, x: 0, ease: "backOut" }, { t: 1.2, expr: "curious", yaw: -0.3 }]);
//   XR.life((t) => rig.render(t, track));            // HyperFrames
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

export const COLORS = { graphite: "#101820", white: "#F3F5F2", mint: "#86E8DB", amber: "#D7A968" };
export const EXPRESSIONS = ["neutral", "curious", "thinking", "surprised", "happy", "laughing", "empathetic", "embarrassed", "amazed", "xray"];

// ---------- easing ----------
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const EASE = {
  linear: (x) => x,
  inOut: (x) => x * x * (3 - 2 * x),
  out: (x) => 1 - (1 - x) * (1 - x) * (1 - x),
  in: (x) => x * x * x,
  backOut: (x) => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); },
  backIn: (x) => { const c = 1.7; return (c + 1) * x * x * x - c * x * x; },
  elastic: (x) => (x === 0 || x === 1 ? x : Math.pow(2, -10 * x) * Math.sin((x * 10 - 0.75) * (2 * Math.PI / 3)) + 1),
};

// Seeded random, deterministic.
const rng = (seed) => { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };

// ---------- keyframe tracks ----------
// keys: [{t, prop: value, ..., ease}] ; every numeric prop is interpolated on its own keys, strings step.
export const DEFAULTS = { x: 0, y: 0, z: 0, scale: 1, yaw: 0, pitch: 0, roll: 0, bodyYaw: 0, lean: 0, squash: 0, armL: 0, armR: 0, waveL: 0, waveR: 0, expr: "neutral", lookX: 0, lookY: 0, antenna: 0, scan: 0, float: 1, camX: 0, camY: -0.2, camZoom: 1, visible: 1 };
// keys: rows [{t, prop: value, ..., ease}] = poses at time t. A prop not named in a row keeps its value;
// before its first row it holds its default and starts easing at the row before (so arms don't start raised).
export function track(keys) {
  const rows = keys.slice().sort((a, b) => a.t - b.t), props = {};
  rows.forEach((k, i) => { for (const p in k) if (p !== "t" && p !== "ease") {
    if (!props[p]) { props[p] = []; const t0 = i > 0 ? rows[i - 1].t : k.t; if (p in DEFAULTS && t0 < k.t) props[p].push({ t: t0, v: DEFAULTS[p], ease: "inOut" }); }
    props[p].push({ t: k.t, v: k[p], ease: k.ease || "inOut" }); } });
  return (t) => {
    const out = {};
    for (const p in props) {
      const ks = props[p];
      if (typeof ks[ks.length - 1].v !== "number") { let v = ks[0].v; for (const k of ks) if (t >= k.t) v = k.v; out[p] = v; continue; }
      if (t <= ks[0].t) { out[p] = ks[0].v; continue; }
      let i = ks.length - 1; while (i > 0 && ks[i].t > t) i--;
      const a = ks[i], b = ks[i + 1];
      if (!b) { out[p] = a.v; continue; }
      const x = clamp((t - a.t) / (b.t - a.t), 0, 1);
      out[p] = a.v + (b.v - a.v) * (EASE[b.ease] || EASE.inOut)(x);
    }
    return out;
  };
}

// ---------- face (drawn on a canvas, shown as a glowing texture on the visor) ----------
function drawFace(ctx, W, H, s) {
  ctx.clearRect(0, 0, W, H);
  const mint = COLORS.mint, cx = W / 2, cy = H / 2 - 6;
  const lx = s.lookX * 22, ly = s.lookY * 14;
  const open = clamp(1 - s.blink, 0.06, 1);
  const L = { x: cx - 92 + lx, y: cy + ly }, R = { x: cx + 92 + lx, y: cy + ly };
  ctx.save();
  ctx.shadowColor = mint; ctx.shadowBlur = 26; ctx.fillStyle = mint; ctx.strokeStyle = mint; ctx.lineCap = "round"; ctx.lineJoin = "round";
  const pill = (x, y, w, h) => { h = Math.max(h, 8); const r = Math.min(w, h) / 2; ctx.beginPath(); ctx.roundRect(x - w / 2, y - h / 2, w, h, r); ctx.fill(); };
  const arc = (x, y, w, up, lw) => { ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(x - w / 2, y); ctx.quadraticCurveTo(x, y + (up ? -w * 0.75 : w * 0.75), x + w / 2, y); ctx.stroke(); };
  const mouth = (kind, x = cx + lx * 0.5, y = cy + 92 + ly * 0.5) => {
    ctx.lineWidth = 11;
    if (kind === "smile") { ctx.beginPath(); ctx.moveTo(x - 34, y - 6); ctx.quadraticCurveTo(x, y + 22, x + 34, y - 6); ctx.stroke(); }
    if (kind === "big") { ctx.beginPath(); ctx.moveTo(x - 58, y - 14); ctx.quadraticCurveTo(x, y + 40, x + 58, y - 14); ctx.stroke(); }
    if (kind === "flat") { ctx.beginPath(); ctx.moveTo(x - 26, y); ctx.lineTo(x + 26, y); ctx.stroke(); }
    if (kind === "o") { ctx.beginPath(); ctx.ellipse(x, y, 15, 19, 0, 0, Math.PI * 2); ctx.fill(); }
    if (kind === "frown") { ctx.beginPath(); ctx.moveTo(x - 30, y + 8); ctx.quadraticCurveTo(x, y - 12, x + 30, y + 8); ctx.stroke(); }
    if (kind === "open") { ctx.beginPath(); ctx.moveTo(x - 50, y - 16); ctx.lineTo(x + 50, y - 16); ctx.quadraticCurveTo(x + 50, y + 42, x, y + 42); ctx.quadraticCurveTo(x - 50, y + 42, x - 50, y - 16); ctx.fill(); }
    if (kind === "wavy") { ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(x - 36, y); for (let i = 0; i < 6; i++) ctx.quadraticCurveTo(x - 30 + i * 12, y + (i % 2 ? 9 : -9), x - 24 + i * 12, y); ctx.stroke(); }
  };
  const cheeks = (a) => { ctx.save(); ctx.shadowBlur = 30; ctx.shadowColor = COLORS.amber; ctx.fillStyle = COLORS.amber; ctx.globalAlpha = a;
    for (const sx of [-1, 1]) { ctx.beginPath(); ctx.ellipse(cx + sx * 160, cy + 62, 26, 14, 0, 0, Math.PI * 2); ctx.fill(); } ctx.restore(); };
  const e = s.expr;
  if (e === "neutral") { pill(L.x, L.y, 58, 82 * open); pill(R.x, R.y, 58, 82 * open); mouth("smile"); }
  else if (e === "curious") { pill(L.x - 4, L.y - 4, 66, 96 * open); pill(R.x, R.y + 6, 46, 58 * open); mouth("smile", cx + 20 + lx * 0.5); }
  else if (e === "thinking") { pill(L.x + 14, L.y - 14, 52, 70 * open); pill(R.x + 14, R.y - 14, 52, 70 * open); mouth("flat", cx + 18); ctx.beginPath(); ctx.arc(cx + 190, cy - 92, 9, 0, 7); ctx.arc(cx + 214, cy - 116, 6, 0, 7); ctx.fill(); }
  else if (e === "surprised" || e === "amazed") {
    for (const P of [L, R]) {
      if (e === "amazed") { ctx.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 22 : 52, a = -Math.PI / 2 + i * Math.PI / 5; ctx.lineTo(P.x + Math.cos(a) * r, P.y + Math.sin(a) * r * Math.max(open, 0.2)); } ctx.closePath(); ctx.fill(); }
      else { ctx.beginPath(); ctx.ellipse(P.x, P.y, 50, 50 * open, 0, 0, 7); ctx.fill(); ctx.save(); ctx.shadowBlur = 0; ctx.fillStyle = "#0b1016"; ctx.beginPath(); ctx.ellipse(P.x + 6 + lx * 0.3, P.y - 8, 15, 15 * open, 0, 0, 7); ctx.fill(); ctx.restore(); }
    }
    mouth("o");
  }
  else if (e === "happy") { arc(L.x, L.y + 12, 76, true, 15); arc(R.x, R.y + 12, 76, true, 15); mouth("big"); cheeks(0.55); }
  else if (e === "laughing") { ctx.lineWidth = 15; for (const [P, d] of [[L, 1], [R, -1]]) { ctx.beginPath(); ctx.moveTo(P.x - d * 26, P.y - 28); ctx.lineTo(P.x + d * 22, P.y); ctx.lineTo(P.x - d * 26, P.y + 28); ctx.stroke(); } mouth("open"); cheeks(0.6); }
  else if (e === "empathetic") { ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(L.x - 40, L.y - 50); ctx.lineTo(L.x + 26, L.y - 66); ctx.moveTo(R.x + 40, R.y - 50); ctx.lineTo(R.x - 26, R.y - 66); ctx.stroke(); pill(L.x, L.y + 6, 50, 64 * open); pill(R.x, R.y + 6, 50, 64 * open); mouth("frown"); }
  else if (e === "embarrassed") { arc(L.x, L.y + 4, 66, false, 12); arc(R.x, R.y + 4, 66, false, 12); mouth("wavy"); cheeks(0.85); }
  else if (e === "xray") {
    const sweep = s.scan; // 0..1 vertical scan bar
    ctx.globalAlpha = 0.25; for (let y = 20; y < H - 20; y += 22) { ctx.fillRect(40, y, W - 80, 3); }
    ctx.globalAlpha = 1; ctx.shadowBlur = 40; pill(cx, 30 + sweep * (H - 60), W - 90, 16);
    pill(L.x, L.y, 70, 26); pill(R.x, R.y, 70, 26);
  }
  ctx.restore();
}

// ---------- the rig ----------
export function create(canvas, opt = {}) {
  const W = canvas.width, H = canvas.height;
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = opt.exposure || 1.0;
  renderer.setClearColor(0x000000, 0);

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;

  const cam = new THREE.PerspectiveCamera(opt.fov || 26, W / H, 0.1, 100);
  const camDist = opt.dist || 14;

  const key = new THREE.DirectionalLight(0xfff4e8, 2.4); key.position.set(3.5, 5, 6); scene.add(key);
  const rim = new THREE.DirectionalLight(new THREE.Color(COLORS.mint), opt.rim ?? 2.6); rim.position.set(-5, 3, -4); scene.add(rim);
  const rim2 = new THREE.DirectionalLight(0xffe2b8, 1.1); rim2.position.set(5, 1, -4); scene.add(rim2);
  scene.add(new THREE.HemisphereLight(0xe6eeff, 0x1a222a, 0.55));

  const white = new THREE.Color(COLORS.white).convertSRGBToLinear();
  const shell = new THREE.MeshPhysicalMaterial({ color: 0xf3f5f2, roughness: 0.42, clearcoat: 0.7, clearcoatRoughness: 0.28, sheen: 0.3, sheenColor: new THREE.Color(0xffffff) });
  const trim = new THREE.MeshPhysicalMaterial({ color: 0x9aa6ad, roughness: 0.35, metalness: 0.55, clearcoat: 0.4 });
  const visorMat = new THREE.MeshStandardMaterial({ color: 0x05080b, roughness: 0.3, metalness: 0, envMapIntensity: 0.06 });
  const glow = (hex) => new THREE.MeshBasicMaterial({ color: new THREE.Color(hex), toneMapped: false });

  const root = new THREE.Group(); scene.add(root);
  const bodyG = new THREE.Group(); root.add(bodyG);

  // body
  const body = new THREE.Mesh(new RoundedBoxGeometry(1.28, 1.3, 1.02, 7, 0.46), shell); body.position.y = -1.42; bodyG.add(body);
  const belt = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.035, 12, 48), trim); belt.rotation.x = Math.PI / 2; belt.scale.set(1.18, 0.95, 1); belt.position.y = -1.86; bodyG.add(belt);
  const chest = new THREE.Mesh(new THREE.CircleGeometry(0.12, 40), glow(COLORS.mint)); chest.position.set(0, -1.3, 0.515); bodyG.add(chest);
  const chestRing = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.025, 10, 40), trim); chestRing.position.copy(chest.position); chestRing.position.z += 0.005; bodyG.add(chestRing);
  // neck
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.26, 0.36, 28), trim); neck.position.y = -0.68; bodyG.add(neck);

  // arms (pivot at shoulder)
  const mkArm = (sx) => {
    const pivot = new THREE.Group(); pivot.position.set(sx * 0.6, -1.02, 0.02); bodyG.add(pivot);
    const arm = new THREE.Mesh(new THREE.CapsuleGeometry(0.15, 0.42, 8, 20), shell); arm.position.y = -0.3; arm.position.x = sx * 0.06; pivot.add(arm);
    const cuff = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.03, 8, 28), trim); cuff.rotation.x = Math.PI / 2; cuff.position.y = -0.12; pivot.add(cuff);
    return pivot;
  };
  const armL = mkArm(-1), armR = mkArm(1);

  // head (pivot at neck)
  const headPivot = new THREE.Group(); headPivot.position.y = -0.62; bodyG.add(headPivot);
  const head = new THREE.Group(); head.position.y = 0.98; headPivot.add(head);
  head.add(new THREE.Mesh(new RoundedBoxGeometry(2.15, 1.68, 1.62, 8, 0.62), shell));
  const visor = new THREE.Mesh(new RoundedBoxGeometry(1.7, 1.12, 0.3, 8, 0.14), visorMat); visor.position.z = 0.7; head.add(visor);
  const visorRim = new THREE.Mesh(new RoundedBoxGeometry(1.8, 1.22, 0.2, 8, 0.12), trim); visorRim.position.z = 0.66; head.add(visorRim);
  for (const sx of [-1, 1]) {
    const ear = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.16, 32), trim); ear.rotation.z = Math.PI / 2; ear.position.x = sx * 1.1; head.add(ear);
    const earLight = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.18, 24), glow(COLORS.mint)); earLight.rotation.z = Math.PI / 2; earLight.position.x = sx * 1.13; head.add(earLight);
  }
  const fc = document.createElement("canvas"); fc.width = 640; fc.height = 420;
  const fctx = fc.getContext("2d");
  const faceTex = new THREE.CanvasTexture(fc); faceTex.colorSpace = THREE.SRGBColorSpace; faceTex.anisotropy = 4;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(1.56, 1.02), new THREE.MeshBasicMaterial({ map: faceTex, transparent: true, toneMapped: false, depthWrite: false }));
  face.position.z = 0.858; head.add(face);
  // gloss: a soft diagonal highlight across the visor glass (fixed, so it reads as a glass surface at any angle)
  const gc = document.createElement("canvas"); gc.width = 512; gc.height = 340; const gx = gc.getContext("2d");
  const gg = gx.createLinearGradient(0, 0, 512, 340); gg.addColorStop(0, "rgba(255,255,255,0.20)"); gg.addColorStop(0.32, "rgba(255,255,255,0.06)"); gg.addColorStop(0.33, "rgba(255,255,255,0)"); gg.addColorStop(1, "rgba(255,255,255,0)");
  gx.fillStyle = gg; gx.beginPath(); gx.roundRect(0, 0, 512, 340, 60); gx.fill();
  gx.strokeStyle = "rgba(255,255,255,0.35)"; gx.lineWidth = 7; gx.lineCap = "round"; gx.beginPath(); gx.moveTo(70, 52); gx.quadraticCurveTo(110, 30, 190, 28); gx.stroke();
  const gloss = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.06), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(gc), transparent: true, depthWrite: false, toneMapped: false }));
  gloss.position.z = 0.862; head.add(gloss);
  // antenna (pivot on top of the head)
  const antPivot = new THREE.Group(); antPivot.position.set(-0.28, 0.82, 0); head.add(antPivot);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.045, 0.5, 14), trim); stem.position.y = 0.25; antPivot.add(stem);
  const bulbMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(COLORS.amber), toneMapped: false });
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.12, 28, 20), bulbMat); bulb.position.y = 0.55; antPivot.add(bulb);
  const hc = document.createElement("canvas"); hc.width = hc.height = 128; const hx = hc.getContext("2d");
  const hg = hx.createRadialGradient(64, 64, 0, 64, 64, 64); hg.addColorStop(0, "rgba(255,214,150,1)"); hg.addColorStop(0.35, "rgba(215,169,104,0.55)"); hg.addColorStop(1, "rgba(215,169,104,0)"); hx.fillStyle = hg; hx.fillRect(0, 0, 128, 128);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(hc), transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); halo.scale.setScalar(0.9); halo.position.copy(bulb.position); antPivot.add(halo);

  // soft contact shadow
  const sc = document.createElement("canvas"); sc.width = sc.height = 256; const sx = sc.getContext("2d");
  const g = sx.createRadialGradient(128, 128, 0, 128, 128, 128); g.addColorStop(0, "rgba(0,0,0,0.55)"); g.addColorStop(1, "rgba(0,0,0,0)"); sx.fillStyle = g; sx.fillRect(0, 0, 256, 256);
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 2.6), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2; shadow.position.y = -2.75; scene.add(shadow);
  shadow.visible = opt.shadow !== false;

  // Toon mode (cartoon engine, ink style): flat 3-step shading + ink outline (inverted hull), same character.
  if (opt.style === "toon") {
    const gm = new THREE.DataTexture(new Uint8Array([90, 90, 90, 255, 175, 175, 175, 255, 255, 255, 255, 255]), 3, 1); gm.minFilter = gm.magFilter = THREE.NearestFilter; gm.needsUpdate = true;
    const toon = { [shell.uuid]: new THREE.MeshToonMaterial({ color: 0xf3f5f2, gradientMap: gm }), [trim.uuid]: new THREE.MeshToonMaterial({ color: 0xa9b3b9, gradientMap: gm }), [visorMat.uuid]: new THREE.MeshToonMaterial({ color: 0x0b1016, gradientMap: gm }) };
    const ink = new THREE.MeshBasicMaterial({ color: new THREE.Color(opt.ink || "#1d1b22"), side: THREE.BackSide });
    const list = []; root.traverse((o) => { if (o.isMesh && toon[o.material.uuid]) list.push(o); });
    for (const m of list) { m.material = toon[m.material.uuid]; m.geometry.computeBoundingSphere();
      const ol = new THREE.Mesh(m.geometry, ink); ol.scale.setScalar(1 + (opt.inkWidth || 0.055) / Math.max(m.geometry.boundingSphere.radius, 0.08)); m.add(ol); }
    scene.environment = null; rim.intensity = 0.8; key.intensity = 2.0;
    gloss.material.opacity = 0.6;
  }

  // deterministic idle: blinks and eye darts
  const r = rng(opt.seed || 7), blinks = [], darts = [];
  for (let t = 0.8 + r() * 1.5; t < 600; t += 2.2 + r() * 2.6) { blinks.push(t); if (r() < 0.25) blinks.push(t + 0.22); }
  for (let t = 0.5; t < 600; t += 0.9 + r() * 1.8) darts.push([t, (r() - 0.5) * 0.5, (r() - 0.5) * 0.35]);
  const blinkAt = (t) => { let b = 0; for (const bt of blinks) { if (bt > t + 0.2) break; const d = t - bt; if (d >= 0 && d < 0.16) b = Math.max(b, Math.sin((d / 0.16) * Math.PI)); } return b; };
  const dartAt = (t) => { let v = [0, 0]; for (const d of darts) { if (d[0] > t) break; v = [d[1], d[2]]; } return v; };

  const DEF = DEFAULTS;
  let lastFace = "";

  function pose(t, s) {
    root.visible = s.visible > 0.01;
    const bob = Math.sin(t * 2.2) * 0.07 * s.float, breathe = Math.sin(t * 2.2 + 0.6) * 0.012;
    root.position.set(s.x, s.y + bob, s.z);
    const sq = s.squash; // + = stretch tall, - = squash
    root.scale.set(s.scale * (1 - sq * 0.3), s.scale * (1 + sq * 0.55 + breathe), s.scale * (1 - sq * 0.3));
    bodyG.rotation.set(0, s.bodyYaw, s.lean);
    headPivot.rotation.set(s.pitch, s.yaw, s.roll);
    armL.rotation.z = -0.18 - s.armL * 2.5 + Math.sin(t * 14) * 0.35 * s.waveL; armL.rotation.x = Math.sin(t * 2.2) * 0.04;
    armR.rotation.z = 0.18 + s.armR * 2.5 - Math.sin(t * 14 + 1) * 0.35 * s.waveR; armR.rotation.x = Math.sin(t * 2.2 + 1) * 0.04;
    shadow.position.x = s.x; shadow.material.opacity = clamp(1 - (s.y + bob) * 0.25, 0.2, 1) * s.visible; shadow.scale.setScalar(s.scale * (1 - bob * 0.6));
    bulbMat.color.set(COLORS.amber).lerp(new THREE.Color(0xfff1c9), s.antenna * 0.7); halo.material.opacity = 0.25 + s.antenna * 0.75; halo.scale.setScalar(0.7 + s.antenna * 0.9);
    cam.position.set(s.camX, s.camY, camDist / s.camZoom); cam.lookAt(s.camX, s.camY, 0);
  }

  function render(t, trackFn) {
    const get = (tt) => Object.assign({}, DEF, trackFn ? trackFn(tt) : {});
    const s = get(t), p1 = get(t - 0.07), p2 = get(t - 0.14);
    pose(t, s);
    // secondary motion: antenna lags behind head and body movement, then settles (spring look)
    const vYaw = (s.yaw - p1.yaw) + (s.bodyYaw - p1.bodyYaw), vRoll = (s.roll - p1.roll) + (s.lean - p1.lean), vY = (s.y - p1.y), aY = (s.y - 2 * p1.y + p2.y);
    antPivot.rotation.z = clamp(-vRoll * 3.5 - (s.x - p1.x) * 1.2 + Math.sin(t * 3.1) * 0.04, -0.7, 0.7);
    antPivot.rotation.x = clamp(vY * 2.5 + aY * 6 + vYaw * 0.8, -0.6, 0.6);
    const [dx, dy] = dartAt(t);
    const fs = { expr: s.expr, blink: s.expr === "happy" || s.expr === "laughing" || s.expr === "embarrassed" || s.expr === "xray" ? 0 : blinkAt(t), lookX: clamp(s.lookX + dx * 0.4, -1.2, 1.2), lookY: clamp(s.lookY + dy * 0.4, -1.2, 1.2), scan: s.scan };
    const k = JSON.stringify([fs.expr, fs.blink.toFixed(2), fs.lookX.toFixed(2), fs.lookY.toFixed(2), fs.scan.toFixed(3)]);
    if (k !== lastFace) { drawFace(fctx, fc.width, fc.height, fs); faceTex.needsUpdate = true; lastFace = k; }
    renderer.render(scene, cam);
  }
  // Warm-up: the first frames of a fresh page can come out with the visor unlit (shaders/env still compiling).
  // Render a few throwaway frames so frame 0 of every render worker is already correct.
  renderer.compile(scene, cam); for (let i = 0; i < 3; i++) render(0, null);
  lastFace = "";
  return { render, renderer, scene, camera: cam };
}
