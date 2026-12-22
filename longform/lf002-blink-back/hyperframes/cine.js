// LF002 cine engine: layered 2.5D canvas scenes, first-person eyelids, X-ray layer. Every frame is a pure function of t.
// Author space 1920x1080. Static art is painted once per layer (K.cache) and then moved by the camera with parallax.
(function () {
  const K = (window.K = {});
  const W = (K.W = 1920), H = (K.H = 1080);
  K.MINT = "#86E8DB"; K.MINT2 = "#c9fff6"; K.INK = "#101820";
  const clamp = (K.clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)));
  const sm = (K.sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); });
  const lerp = (K.lerp = (a, b, k) => a + (b - a) * k);
  K.eio = (k) => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
  K.eo = (k) => 1 - Math.pow(1 - clamp(k), 3);
  K.rand = (seed) => { let s = (seed * 2654435761) >>> 0 || 1; return () => ((s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296); };
  const h1 = (K.h1 = (n) => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); });
  const vn = (K.vn = (x, s = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(h1(i + s * 57), h1(i + 1 + s * 57), u); });
  K.fbm = (x, s = 0) => vn(x, s) * 0.55 + vn(x * 2.1, s + 3) * 0.28 + vn(x * 4.3, s + 7) * 0.17;

  // ---- render scale + layer cache ----
  K.RS = 1; // output px per author px, set by the page
  const store = new Map();
  K.cv = (w, h) => { const c = document.createElement("canvas"); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; };
  // K.cache(key, w, h, paint, q): art layer w x h author px, painted once at q x output scale
  K.cache = (key, w, h, paint, q = 1) => {
    let e = store.get(key);
    if (!e) { const s = K.RS * q, c = K.cv(w * s, h * s), g = c.getContext("2d"); g.scale(s, s); paint(g, w, h); e = { c, w, h }; store.set(key, e); }
    e.used = K.frame; return e;
  };
  K.evict = () => { for (const [k, e] of store) if (K.frame - e.used > 900 && !k.startsWith("tx:")) { e.c.width = 0; store.delete(k); } };
  K.img = (g, e, x, y, w = e.w, h = e.h, a = 1) => { if (a <= 0.003) return; const o = g.globalAlpha; g.globalAlpha = o * a; g.drawImage(e.c, x, y, w, h); g.globalAlpha = o; };

  // ---- textures ----
  const noise2 = (n, oct, seed, map) => {
    const c = K.cv(n, n), g = c.getContext("2d"), im = g.createImageData(n, n), d = im.data;
    const G = []; for (let o = 0; o < oct; o++) { const m = 4 << o, r = K.rand(seed + o * 31), a = new Float32Array(m * m); for (let i = 0; i < m * m; i++) a[i] = r(); G.push([m, a]); }
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      let v = 0, amp = 0.5, tot = 0;
      for (const [m, a] of G) { const fx = (x / n) * m, fy = (y / n) * m, ix = fx | 0, iy = fy | 0, ux = fx - ix, uy = fy - iy, sx = ux * ux * (3 - 2 * ux), sy = uy * uy * (3 - 2 * uy), j = (iy + 1) % m, i1 = (ix + 1) % m;
        v += amp * lerp(lerp(a[iy * m + ix], a[iy * m + i1], sx), lerp(a[j * m + ix], a[j * m + i1], sx), sy); tot += amp; amp *= 0.55; }
      const q = map(v / tot), k = (y * n + x) * 4; d[k] = q[0]; d[k + 1] = q[1]; d[k + 2] = q[2]; d[k + 3] = q[3];
    }
    g.putImageData(im, 0, 0); return c;
  };
  K.tx = (name) => {
    let e = store.get("tx:" + name); if (e) return e.c; let c;
    if (name === "fog") c = noise2(512, 6, 5, (v) => [255, 255, 255, 255 * sm(0.42, 0.78, v)]);
    if (name === "smoke") c = noise2(512, 7, 9, (v) => [255, 255, 255, 255 * Math.pow(sm(0.35, 0.8, v), 1.4)]);
    if (name === "grit") c = noise2(512, 8, 21, (v) => { const q = v > 0.5 ? 255 : 0; return [q, q, q, Math.min(255, Math.abs(v - 0.5) * 620)]; });
    if (name === "static") { c = K.cv(256, 256); const g = c.getContext("2d"), im = g.createImageData(256, 256), r = K.rand(77); for (let i = 0; i < 65536; i++) { const v = 30 + r() * 225; im.data.set([v * 0.92, v * 0.98, v, 255], i * 4); } g.putImageData(im, 0, 0); }
    store.set("tx:" + name, { c, used: 1e12 }); return c;
  };
  // rough up whatever was already painted (source-atop keeps the silhouette)
  K.grit = (g, w, h, a = 0.16, sc = 1, mode = "source-atop") => { g.save(); g.globalCompositeOperation = mode; g.globalAlpha = a; const t = K.tx("grit"), s = 512 * sc; for (let y = 0; y < h; y += s) for (let x = 0; x < w; x += s) g.drawImage(t, x, y, s + 1, s + 1); g.restore(); };
  const tinted = new Map();
  K.tint = (name, col) => { const k = name + col; if (!tinted.has(k)) { const s = K.tx(name), c = K.cv(s.width, s.height), g = c.getContext("2d"); g.drawImage(s, 0, 0); g.globalCompositeOperation = "source-in"; g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); tinted.set(k, c); } return tinted.get(k); };
  // fog tile feathered at the top and bottom so a bank never shows a hard edge
  const ftile = new Map();
  K.fogTile = (col) => { if (!ftile.has(col)) { const c = K.cv(512, 512), g = c.getContext("2d"); g.drawImage(K.tint("fog", col), 0, 0); g.globalCompositeOperation = "destination-in"; const q = g.createLinearGradient(0, 0, 0, 512); [[0, 0], [0.12, 0.12], [0.32, 0.8], [0.5, 1], [0.68, 0.8], [0.88, 0.12], [1, 0]].forEach((e) => q.addColorStop(e[0], `rgba(0,0,0,${e[1]})`)); g.fillStyle = q; g.fillRect(0, 0, 512, 512); ftile.set(col, c); } return ftile.get(col); };
  // round smoke puff (no square edges)
  const puffs = new Map();
  K.puff = (col) => { if (!puffs.has(col)) { const c = K.cv(512, 512), g = c.getContext("2d"); g.drawImage(K.tint("smoke", col), 0, 0); g.globalCompositeOperation = "destination-in"; const q = g.createRadialGradient(256, 256, 0, 256, 256, 256); q.addColorStop(0, "rgba(0,0,0,1)"); q.addColorStop(0.45, "rgba(0,0,0,.75)"); q.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = q; g.fillRect(0, 0, 512, 512); puffs.set(col, c); } return puffs.get(col); };
  // drifting fog bank
  K.fog = (g, t, y, h, col, a, sp = 12, seed = 0, sc = 1700) => {
    if (a <= 0.004) return; const c = K.fogTile(col); g.save(); g.globalAlpha *= a;
    for (let k = 0; k < 2; k++) { const s = sc * (1 + k * 0.45); let x = -(((t * sp * (1 + k * 0.6) + seed * 531 + k * 700) % s) + s) % s - 300; for (; x < W + 300; x += s) g.drawImage(c, x, y - h * 0.15 * k, s + 1, h * (1 + 0.3 * k)); }
    g.restore();
  };

  // ---- primitives ----
  K.lg = (g, x0, y0, x1, y1, ...st) => { const q = g.createLinearGradient(x0, y0, x1, y1); st.forEach((s, i) => (Array.isArray(s) ? q.addColorStop(s[0], s[1]) : q.addColorStop(i / (st.length - 1), s))); return q; };
  K.rg = (g, x, y, r0, r1, ...st) => { const q = g.createRadialGradient(x, y, r0, x, y, r1); st.forEach((s, i) => (Array.isArray(s) ? q.addColorStop(s[0], s[1]) : q.addColorStop(i / (st.length - 1), s))); return q; };
  K.sky = (g, ...st) => { g.fillStyle = K.lg(g, 0, 0, 0, H, ...st); g.fillRect(-W, -H, W * 3, H * 3); };
  K.rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
  K.mix = (a, b, k) => { const p = parseInt(a.slice(1), 16), q = parseInt(b.slice(1), 16), f = (s) => Math.round(lerp((p >> s) & 255, (q >> s) & 255, k)); return "#" + ((1 << 24) | (f(16) << 16) | (f(8) << 8) | f(0)).toString(16).slice(1); };
  K.glow = (g, x, y, r, col, a = 1, mode = "lighter") => { if (a <= 0.003) return; g.save(); g.globalCompositeOperation = mode; g.globalAlpha *= a; g.fillStyle = K.rg(g, x, y, 0, r, [0, K.rgba(col, 1)], [0.25, K.rgba(col, 0.45)], [0.6, K.rgba(col, 0.1)], [1, K.rgba(col, 0)]); g.fillRect(x - r, y - r, r * 2, r * 2); g.restore(); };
  K.rays = (g, x, y, ang, spread, len, n, col, a, t = 0) => { g.save(); g.globalCompositeOperation = "lighter"; for (let i = 0; i < n; i++) { const q = ang + (i / Math.max(1, n - 1) - 0.5) * spread + Math.sin(t * 0.13 + i * 2.1) * 0.012, w = 0.012 + h1(i + 3) * 0.035; g.globalAlpha = a * (0.4 + 0.6 * vn(t * 0.25 + i * 7.3, 2)); g.fillStyle = K.rg(g, x, y, 0, len, K.rgba(col, 0.9), K.rgba(col, 0)); g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(q - w) * len, y + Math.sin(q - w) * len); g.lineTo(x + Math.cos(q + w) * len, y + Math.sin(q + w) * len); g.fill(); } g.restore(); };
  K.P = (g, d, fill, stroke, lw = 3) => { const p = typeof d === "string" ? new Path2D(d) : d; if (fill) { g.fillStyle = fill; g.fill(p); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(p); } return p; };
  K.circ = (g, x, y, r, fill, stroke, lw = 3) => { g.beginPath(); g.arc(x, y, Math.max(0, r), 0, 6.2832); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); } };
  K.ell = (g, x, y, rx, ry, fill, rot = 0) => { g.beginPath(); g.ellipse(x, y, Math.max(0, rx), Math.max(0, ry), rot, 0, 6.2832); g.fillStyle = fill; g.fill(); };
  K.line = (g, pts, col, lw, cap = "round") => { g.strokeStyle = col; g.lineWidth = lw; g.lineCap = cap; g.lineJoin = "round"; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke(); };
  K.at = (g, x, y, s, r, fn, sx = s) => { g.save(); g.translate(x, y); if (r) g.rotate(r); g.scale(sx, s); fn(g); g.restore(); };
  // ridge: noisy skyline polygon
  K.ridge = (g, y, amp, f, seed, col, { x0 = -500, x1 = 2420, b = 1700, step = 8, fn = null } = {}) => { g.beginPath(); g.moveTo(x0, b); for (let x = x0; x <= x1; x += step) g.lineTo(x, y - amp * (K.fbm(x * f, seed) - 0.5) * 2 - (fn ? fn(x) : 0)); g.lineTo(x1, b); g.closePath(); g.fillStyle = col; g.fill(); };
  // field of drifting particles: dust, snow, ash, embers, rain
  K.dust = (g, t, n, { col = "#fff", a = 0.5, r = [1, 3], v = [6, -4], seed = 1, tw = 0, area = [-100, -100, 2120, 1280], streak = 0, sway = 0, mode = null } = {}) => {
    g.save(); if (mode) g.globalCompositeOperation = mode; g.fillStyle = g.strokeStyle = col; const [ax, ay, aw, ah] = area, base = g.globalAlpha;
    for (let i = 0; i < n; i++) { const p = h1(i * 1.7 + seed), q = h1(i * 2.3 + seed * 3.1), z = h1(i * 3.9 + seed * 5.7), k = 0.4 + z * 0.9;
      const x = ax + ((((p * aw + t * v[0] * k + Math.sin(t * 0.7 + i) * sway) % aw) + aw) % aw), y = ay + ((((q * ah + t * v[1] * k) % ah) + ah) % ah), R = lerp(r[0], r[1], z * z);
      g.globalAlpha = base * a * (0.35 + 0.65 * z) * (tw ? 0.4 + 0.6 * Math.abs(Math.sin(t * tw * k + i * 2.4)) : 1);
      if (streak) { g.lineWidth = R; g.beginPath(); g.moveTo(x, y); g.lineTo(x - v[0] * k * streak, y - v[1] * k * streak); g.stroke(); } else { g.beginPath(); g.arc(x, y, R, 0, 6.2832); g.fill(); } }
    g.restore();
  };
  K.stars = (g, t, n, seed = 1, a = 1, h = 1100) => { g.save(); for (let i = 0; i < n; i++) { const z = h1(i * 3.1 + seed); g.globalAlpha = a * (0.25 + 0.75 * z * z) * (0.75 + 0.25 * Math.sin(t * (1 + z * 2) + i)); K.circ(g, -200 + h1(i * 1.3 + seed) * 2320, -100 + h1(i * 2.7 + seed) * h, 0.7 + z * z * z * 2.4, z > 0.93 ? "#cfe8ff" : z < 0.08 ? "#ffd9b0" : "#fff"); } g.restore(); };
  // fire, additive tongues
  K.fire = (g, t, x, y, s, seed = 0) => {
    K.glow(g, x, y - 40 * s, 420 * s * (0.94 + 0.06 * vn(t * 7, seed)), "#ff8a2b", 0.55); g.save(); g.globalCompositeOperation = "lighter";
    for (let i = 0; i < 26; i++) { const u = (t * (0.8 + h1(i + seed) * 0.7) + h1(i * 5 + seed)) % 1, w = (1 - u) * 46 * s * (0.6 + h1(i * 9) * 0.6), px = x + (h1(i * 3 + seed) - 0.5) * 90 * s * (1 - u * 0.7) + Math.sin(t * 5 + i) * 8 * s, py = y - u * 210 * s * (0.6 + h1(i * 7) * 0.6);
      g.globalAlpha = (1 - u) * 0.5 * Math.min(1, u * 8); K.ell(g, px, py, w * 0.55, w * 1.25, u < 0.25 ? "#ffd98a" : u < 0.6 ? "#ff9a3c" : "#d8431a"); }
    g.restore();
    for (let i = 0; i < 12; i++) { const u = (t * 0.35 * (0.7 + h1(i + 40)) + h1(i * 2 + seed)) % 1; g.save(); g.globalAlpha = (1 - u); K.circ(g, x + Math.sin(u * 7 + i * 2) * 60 * s, y - u * 520 * s, 2.4 * s, "#ffc27a"); g.restore(); }
  };

  // ---- people: jointed silhouettes with volume and rim light. origin = feet, height 200 ----
  // o: {walk phase|null, robe, cloth, skin, hair, rim, rimSide(-1|1), hood, cape, arms:[la,ra] (deg from down), back, beard, prop(g)}
  K.man = (g, x, y, s, o = {}) => {
    const f = o.face || 1, ph = o.walk == null ? null : o.walk, sw = ph == null ? 0 : Math.sin(ph), cl = o.cloth || "#3a3230", c2 = o.cloth2 || K.mix(cl, "#000000", 0.35), sk = o.skin || "#a97452", bob = ph == null ? Math.sin((o.t || 0) * 1.4 + x) * 0.6 : Math.abs(Math.cos(ph)) * 3;
    const limb = (ax, ay, a1, l1, a2, l2, w, col, hand) => { const bx = ax + Math.sin(a1) * l1, by = ay + Math.cos(a1) * l1, cx = bx + Math.sin(a2) * l2, cy = by + Math.cos(a2) * l2; K.line(g, [[ax, ay], [bx, by], [cx, cy]], col, w); if (hand) K.circ(g, cx, cy, w * 0.52, hand); return [cx, cy]; };
    g.save(); g.translate(x, y); g.scale(s * f, s); const D = Math.PI / 180;
    if (o.shadow !== false) K.ell(g, 0, 2, 46, 7, "rgba(0,0,0,.35)");
    g.translate(0, -bob);
    const A = o.arms || [ph == null ? 6 : -sw * 26, ph == null ? -6 : sw * 26], E = o.elbow || [10, 10];
    limb(-6, -148, A[0] * D, 32, (A[0] + E[0]) * D, 28, 13, c2, sk);
    if (!o.robe) { limb(-4, -92, -sw * 0.5, 46, -sw * 0.5 - Math.max(0, -sw) * 0.5, 44, 17, c2); K.line(g, [], c2, 1); limb(5, -92, sw * 0.5, 46, sw * 0.5 - Math.max(0, sw) * 0.0 - (sw < 0 ? 0.35 * -sw : 0), 44, 18, o.pants || c2); }
    else { const k = sw * 8; K.P(g, `M-20 -150 C-26 -100 ${-30 + k} -40 ${-30 + k} -2 Q0 6 ${30 + k * 0.6} -2 C${28 + k * 0.5} -50 26 -110 20 -150Z`, K.lg(g, -30, 0, 32, 0, c2, cl, K.mix(cl, "#ffffff", 0.08))); K.line(g, [[-6, -110], [-10 + k, -8]], K.rgba(c2, 0.9), 3); K.line(g, [[8, -112], [12 + k * 0.6, -6]], K.rgba(c2, 0.9), 3); }
    K.P(g, "M-19 -152 C-24 -130 -20 -100 -17 -84 L18 -84 C21 -104 23 -132 19 -152 C10 -162 -10 -162 -19 -152Z", K.lg(g, -24, 0, 24, 0, c2, cl, K.mix(cl, "#ffffff", 0.1)));
    if (o.belt) K.line(g, [[-18, -92], [19, -92]], o.belt, 6, "butt");
    if (o.cape) { const k = sw * 6; K.P(g, `M-20 -158 C-40 -110 ${-44 + k} -60 ${-40 + k} -22 L${14 + k} -26 C8 -70 10 -120 18 -156Z`, K.lg(g, -44, 0, 18, 0, K.mix(o.cape, "#000000", 0.4), o.cape)); }
    K.line(g, [[0, -156], [1, -166]], sk, 13);
    K.ell(g, 2, -179, 14.5, 18, sk);
    if (!o.back && o.shadow !== false && !o.noface) { K.P(g, "M14 -184 L21 -176 L14 -173Z", sk); K.ell(g, 10, -182, 1.7, 2.3 * (vn((o.t || 0) * 0.9 + x * 0.013, 6) > 0.93 ? 0.2 : 1), "#1a0f0a"); K.line(g, [[6, -187], [13, -187.5]], o.hair || "#2a1a12", 1.8); K.line(g, [[11, -169], [15, -169.5]], K.mix(sk, "#3a120a", 0.5), 1.4); }
    if (o.back) K.ell(g, 1, -181, 16, 19, o.hair || "#2a1a12"); else if (o.hair) K.P(g, "M-14 -176 C-18 -200 -4 -204 6 -201 C16 -199 18 -190 16 -184 C8 -192 -2 -190 -6 -184 C-8 -178 -10 -172 -12 -168Z", o.hair);
    if (o.long) K.P(g, "M-15 -186 C-22 -170 -20 -150 -16 -140 L4 -142 C-2 -156 -6 -170 -6 -184Z", o.hair || "#2a1a12");
    if (o.beard) K.P(g, "M-6 -174 C-6 -156 4 -150 11 -156 C17 -162 17 -170 16 -174 C10 -170 0 -169 -6 -174Z", o.hair || "#4a2d18");
    if (o.hood) K.P(g, "M-22 -150 C-28 -184 -14 -206 4 -206 C20 -206 22 -192 18 -184 C10 -196 0 -188 -2 -170 C-2 -160 4 -154 10 -150Z", o.hood);
    if (o.hat) K.P(g, "M-22 -190 L26 -190 L25 -186 L-23 -186Z M-13 -190 C-13 -208 16 -208 16 -190Z", o.hat);
    if (o.helm) K.P(g, "M-16 -180 C-18 -206 20 -206 18 -180 L14 -182 L2 -184 L0 -168 L-4 -184Z", o.helm);
    const hd = limb(6, -148, A[1] * D, 32, (A[1] + E[1]) * D, 28, 13.5, K.mix(cl, "#ffffff", 0.05), sk);
    if (o.prop) { g.save(); g.translate(hd[0], hd[1]); o.prop(g); g.restore(); }
    if (o.rim) { const q = o.rimSide || 1; g.save(); g.globalCompositeOperation = "lighter"; g.globalAlpha *= o.rimA || 0.55; g.scale(q, 1); K.line(g, [[15, -190], [17, -178], [13, -164]], o.rim, 2.6); K.line(g, [[17, -154], [21, -140], [19, -108], [18, -88]], o.rim, 3); if (o.robe) K.line(g, [[20, -84], [27, -40], [29, -6]], o.rim, 2.6); g.restore(); }
    g.restore();
  };
  // first-person hand, reaching in from the lower edge (origin = wrist)
  K.hand = (g, x, y, s, r, { skin = "#d49a72", curl = 0, flip = 1, sleeve = "#39424e", bare = 0 } = {}) => K.at(g, x, y, s, r, () => {
    const d = K.mix(skin, "#5a2a1a", 0.35), l = K.mix(skin, "#ffffff", 0.22);
    K.P(g, bare ? "M-50 50 L-56 120 L62 120 L54 50Z" : "M-62 40 L-96 900 L110 900 L66 40 C30 24 -30 24 -62 40Z", bare ? K.lg(g, -66, 0, 66, 0, d, skin, l) : K.lg(g, -70, 0, 80, 0, K.mix(sleeve, "#000000", 0.5), sleeve, K.mix(sleeve, "#ffffff", 0.12)));
    const fing = (fx, fy, a, L, w) => { const c = curl; const x1 = fx + Math.sin(a) * L * 0.5, y1 = fy - Math.cos(a) * L * 0.5 * (1 - c * 0.3), x2 = x1 + Math.sin(a + c * 0.6) * L * 0.5, y2 = y1 - Math.cos(a + c * 1.6) * L * 0.5; K.line(g, [[fx, fy], [x1, y1], [x2, y2]], d, w + 5); K.line(g, [[fx, fy], [x1, y1], [x2, y2]], skin, w); K.line(g, [[fx + 4, fy], [x1 + 4, y1], [x2 + 3, y2 + 4]], K.rgba(l, 0.5), w * 0.25); K.ell(g, x2, y2 - 1, w * 0.3, w * 0.4, K.rgba("#ffe6d8", 0.55), a); };
    fing(-44, -70, -0.16, 118, 27); fing(-15, -84, -0.05, 138, 29); fing(16, -82, 0.05, 130, 29); fing(44, -66, 0.17, 100, 25);
    K.P(g, "M-58 60 C-72 0 -66 -60 -56 -82 C-20 -100 30 -100 58 -76 C68 -40 62 10 58 60Z", K.lg(g, -66, 0, 66, 0, d, skin, l), d, 3);
    K.line(g, [[-50, 10], [-86, -34], [-98, -74]], d, 37); K.line(g, [[-50, 10], [-86, -34], [-98, -74]], skin, 32);
    K.P(g, "M-30 -20 C-10 0 20 0 40 -24 M-40 20 C-14 34 20 30 44 10", null, K.rgba(d, 0.7), 4);
  }, s * flip);

  // ---- type: white + mint, Space Grotesk, thin outline + short shadow, no boxes ----
  K.text = (g, s, x, y, size, { col = "#fff", w = 700, a = 1, al = "center", ls = 0, sh = 1 } = {}) => {
    if (a <= 0.004) return; g.save(); g.globalAlpha *= a; g.font = `${w} ${size}px SG`; g.textAlign = al; g.textBaseline = "alphabetic"; if ("letterSpacing" in g) g.letterSpacing = ls + "px";
    if (sh) { g.shadowColor = "rgba(0,0,0,.55)"; g.shadowBlur = size * 0.12 * K.RS; g.shadowOffsetY = size * 0.04 * K.RS; } g.lineJoin = "round"; g.strokeStyle = "rgba(6,12,16,.75)"; g.lineWidth = size * 0.045; g.strokeText(s, x, y); g.shadowColor = "transparent"; g.fillStyle = col; g.fillText(s, x, y); g.restore();
  };
  K.fmt = (n) => Math.round(n).toLocaleString("en-US");
  // words that rise into place one by one; [text, isKey]
  K.say = (g, lt, at, out, words, x, y, size) => {
    if (lt < at || lt > out + 0.35) return; g.save(); g.font = `700 ${size}px SG`; const sp = size * 0.28, ws = words.map((q) => g.measureText(q[0]).width), tot = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1); g.restore();
    let cx = x - tot / 2; words.forEach((q, i) => { const k = K.eo((lt - at - i * 0.13) / 0.5), o = 1 - sm(out, out + 0.35, lt); K.text(g, q[0], cx + ws[i] / 2, y + (1 - k) * size * 0.5, size, { col: q[1] ? K.MINT : "#fff", a: k * o }); cx += ws[i] + sp; });
  };

  // ---- X-ray world: graphite ground, mint line art, scan line ----
  K.xbg = (g, t, a = 1) => { g.save(); g.globalAlpha *= a; g.fillStyle = K.rg(g, 960, 540, 0, 1250, "#1d3138", "#101820", "#070c10"); g.fillRect(-W, -H, W * 3, H * 3); g.globalAlpha *= 0.35; g.strokeStyle = "rgba(134,232,219,.16)"; g.lineWidth = 1.2; g.beginPath(); for (let x = -480; x < 2400; x += 96) { g.moveTo(x, -400); g.lineTo(x, 1500); } for (let y = -384; y < 1500; y += 96) { g.moveTo(-500, y); g.lineTo(2420, y); } g.stroke(); g.restore(); K.dust(g, t, 40, { col: K.MINT, a: 0.35, r: [1, 2.6], v: [5, -7], seed: 9 }); };
  K.xl = (g, d, lw = 4, a = 1, fill = 0.1) => { const p = typeof d === "string" ? new Path2D(d) : d; g.save(); g.globalAlpha *= a; g.lineJoin = g.lineCap = "round"; if (fill) { g.fillStyle = `rgba(134,232,219,${fill})`; g.fill(p); } g.strokeStyle = "rgba(134,232,219,.18)"; g.lineWidth = lw * 4; g.stroke(p); g.strokeStyle = K.MINT; g.lineWidth = lw; g.stroke(p); g.restore(); };
  // reveal B over A through a moving mint scan line. dir 1 = left->right
  K.scan = (g, k, A, B, x0 = -20, x1 = W + 20) => {
    if (k <= 0) return A(); if (k >= 1) return B(); const x = lerp(x0, x1, K.eio(k));
    A(); g.save(); g.setTransform(K.base); g.beginPath(); g.rect(-10, -10, x + 10, H + 20); g.clip(); g.setTransform(K.camM || K.base); B(); g.restore();
    g.save(); g.setTransform(K.base); K.glow(g, x, H / 2, 90, K.MINT, 0.12); g.globalCompositeOperation = "lighter"; g.fillStyle = K.lg(g, x - 70, 0, x + 6, 0, K.rgba(K.MINT, 0), K.rgba(K.MINT, 0.22)); g.fillRect(x - 70, 0, 76, H); g.fillStyle = K.MINT2; g.fillRect(x - 2, 0, 4, H); g.restore();
  };

  // ---- camera and shots ----
  // sets: K.set[name] = (g, t, lt, L, p) with L(depth, fn): depth 0 = infinitely far, 1 = subject plane, >1 = foreground
  K.set = {}; K.shots = [];
  K.shot = (at, set, c0, c1, p = {}) => K.shots.push({ at, set, c0, c1: c1 || c0, p });
  K.eyes = []; // blinks: {t, hold}
  const lid = (g, k) => { // k 0 open .. 1 closed
    if (k <= 0.001) return; const c = k * k * (3 - 2 * k), up = lerp(-190, 640, c), dn = lerp(1270, 600, c), bow = lerp(120, 46, c);
    g.save(); for (let i = 5; i >= 0; i--) { g.globalAlpha = i ? 0.2 : 1; const q = i * 13; g.fillStyle = i ? "#120807" : K.lg(g, 0, up - 500, 0, up, "#050202", "#0c0504", "#1b0b08"); g.beginPath(); g.moveTo(-60, -400); g.lineTo(W + 60, -400); g.lineTo(W + 60, up - bow + q); g.quadraticCurveTo(W / 2, up + bow + q, -60, up - bow + q); g.fill(); g.fillStyle = i ? "#120807" : "#0a0403"; g.beginPath(); g.moveTo(-60, H + 400); g.lineTo(W + 60, H + 400); g.lineTo(W + 60, dn + bow * 0.7 - q); g.quadraticCurveTo(W / 2, dn - bow * 0.7 - q, -60, dn + bow * 0.7 - q); g.fill(); }
    g.globalAlpha = 1; g.strokeStyle = "#050202"; g.lineCap = "round"; for (let i = 0; i <= 46; i++) { const u = i / 46, x = -60 + u * (W + 120), y = up - bow + 2 * bow * 2 * u * (1 - u), l = 46 + 30 * h1(i); g.lineWidth = 5; g.beginPath(); g.moveTo(x, y - 6); g.quadraticCurveTo(x + (u - 0.5) * 30, y + l * 0.6, x + (u - 0.5) * 95, y + l * 0.75 * (1 - 0.3 * c)); g.stroke(); }
    g.restore();
  };
  K.lidAt = (t) => { let k = 0; for (const e of K.eyes) { const c = e.close ?? 0.26, o = e.open ?? 0.5; if (t > e.t - c && t < e.t + e.hold + o) k = Math.max(k, Math.min(sm(e.t - c, e.t, t), 1 - sm(e.t + e.hold, e.t + e.hold + o, t))); } return k; };
  K.draw = (g, t) => {
    let i = 0; while (i + 1 < K.shots.length && K.shots[i + 1].t0 <= t + 1e-4) i++; const s = K.shots[i], d = s.t1 - s.t0, lt = t - s.t0; K.cur = s;
    const S = K.RS, k = (s.p.ease || K.eio)(clamp(lt / d)); const [z0, x0, y0] = s.c0, [z1, x1, y1] = s.c1; let z = Math.exp(lerp(Math.log(z0), Math.log(z1), k)), cx = lerp(x0, x1, k), cy = lerp(y0, y1, k);
    const hh = s.p.hand ?? 1; cx += (vn(t * 0.45, 1) - 0.5) * 9 * hh; cy += (vn(t * 0.5, 5) - 0.5) * 8 * hh; const sk = s.p.shake ? s.p.shake(lt, t) : 0; if (sk) { cx += Math.sin(t * 47) * sk + Math.sin(t * 31) * sk * 0.6; cy += Math.cos(t * 53) * sk; }
    K.base = new DOMMatrix([S, 0, 0, S, 0, 0]); K.frame = Math.round(t * 30);
    const M = (dp) => { const zz = 1 + (z - 1) * (0.25 + 0.75 * dp), px = 960 + (cx - 960) * dp, py = 540 + (cy - 540) * dp; return new DOMMatrix([S * zz, 0, 0, S * zz, S * (W / 2 - px * zz), S * (H / 2 - py * zz)]); };
    const L = (dp, fn) => { g.save(); K.camM = M(dp); g.setTransform(K.camM); fn(g); g.restore(); };
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; g.fillStyle = "#000"; g.fillRect(0, 0, g.canvas.width, g.canvas.height);
    K.set[s.set](g, t, lt, L, { d, ...s.p });
    g.setTransform(K.base); g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; K.camM = K.base;
    if (!s.p.novig) K.img(g, K.cache("tx:vig", W, H, (q) => { q.fillStyle = K.rg(q, 960, 520, 520, 1220, "rgba(0,0,0,0)", "rgba(0,0,0,.18)", "rgba(0,0,4,.72)"); q.fillRect(0, 0, W, H); }, 0.25), 0, 0);
    lid(g, K.lidAt(t)); if (K.over) K.over(g, t); if (K.frame % 200 === 0) K.evict();
  };
})();
