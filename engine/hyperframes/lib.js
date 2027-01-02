// Stories X-Ray — HyperFrames engine (since 22/11/2026). Character rigs (mites + people) and the per-frame "life" driver.
// Everything is a pure function of timeline time t (seconds). No Date, no unseeded random.
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const L = (window.XR = {});
  L.lives = [];
  L.life = (fn) => L.lives.push(fn);
  L.tick = (t) => { for (const f of L.lives) f(t); };
  L.rand = (seed) => { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
  L.sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
  L.clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const $ = (id) => document.getElementById(id);
  L.$ = $;
  L.put = (parentId, svg) => { const p = $(parentId); p.insertAdjacentHTML("beforeend", svg); };
  L.attr = (id, k, v) => { const e = $(id); if (e) e.setAttribute(k, v); };
  L.tf = (id, v) => { const e = $(id); if (e) e.setAttribute("transform", v); };

  // keyed states: [[t, value], ...] -> value at time t (step)
  L.key = (keys, t) => { let v = keys[0][1]; for (const k of keys) if (t >= k[0]) v = k[1]; return v; };

  // ---------- shared defs ----------
  L.defs = () => `
  <defs>
    <radialGradient id="miteBody" cx="38%" cy="30%" r="80%">
      <stop offset="0" stop-color="#fff3e2"/><stop offset=".55" stop-color="#f1d2ad"/><stop offset="1" stop-color="#d9a77d"/>
    </radialGradient>
    <radialGradient id="eyeW" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#e6e9f2"/></radialGradient>
    <radialGradient id="oil" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#fffbd0"/><stop offset=".45" stop-color="#f7d34a"/><stop offset="1" stop-color="#c98f12"/></radialGradient>
    <radialGradient id="mel" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff"/><stop offset=".35" stop-color="#d9b8ff"/><stop offset="1" stop-color="#9a5cff" stop-opacity="0"/></radialGradient>
    <radialGradient id="blush" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ff6f8a" stop-opacity=".75"/><stop offset="1" stop-color="#ff6f8a" stop-opacity="0"/></radialGradient>
    <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="10"/></filter>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>`;

  // ---------- MITE ----------
  // Top view, head at +x. s = scale. Returns markup; parts get ids `${id}-*`.
  L.mite = (id, s = 1, o = {}) => {
    const len = 230, w = 34;
    const body = `M48 0 C48 -30 30 -${w} 0 -${w} C-60 -${w} -120 -${w * 0.82} -170 -${w * 0.6} C-205 -${w * 0.45} -${len} -14 -${len} 0 C-${len} 14 -205 ${w * 0.45} -170 ${w * 0.6} C-120 ${w * 0.82} -60 ${w} 0 ${w} C30 ${w} 48 30 48 0Z`;
    let rings = "";
    for (let i = 0; i < 9; i++) {
      const x = -70 - i * 17, hw = w * (0.86 - i * 0.055);
      rings += `<path d="M${x} -${hw} Q${x - 7} 0 ${x} ${hw}" fill="none" stroke="#c4936b" stroke-width="3" stroke-linecap="round" opacity=".7"/>`;
    }
    let legs = "";
    for (let i = 0; i < 4; i++) {
      const x = 22 - i * 22;
      for (const sd of [-1, 1]) {
        legs += `<g id="${id}-leg${i}${sd > 0 ? "b" : "a"}" transform="translate(${x} ${sd * (w - 6)})">
          <path d="M0 0 L${6} ${sd * 26} L${-2} ${sd * 40}" fill="none" stroke="#6b4430" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M0 0 L${6} ${sd * 26} L${-2} ${sd * 40}" fill="none" stroke="#efcaa2" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>`;
      }
    }
    const eyes = [-13, 13].map((y, k) => `
      <g transform="translate(18 ${y})"><circle r="15" fill="url(#eyeW)" stroke="#6b4430" stroke-width="3.5"/>
        <g id="${id}-pup${k}"><circle r="7.5" fill="#1c1410"/><circle cx="-2.5" cy="-3" r="2.6" fill="#fff"/></g>
        <clipPath id="${id}-ec${k}"><circle r="15"/></clipPath><g clip-path="url(#${id}-ec${k})"><rect id="${id}-lid${k}" x="-17" y="-17" width="34" height="0" fill="#efc9a0"/></g>
        <path id="${id}-lash${k}" d="M-15 0 Q0 8 15 0" fill="none" stroke="#6b4430" stroke-width="3.5" stroke-linecap="round" opacity="0"/>
        <circle r="15" fill="none" stroke="#6b4430" stroke-width="3.5"/></g>`).join("");
    const extra = o.glasses ? `<g id="${id}-shades" opacity="0"><rect x="4" y="-30" width="26" height="22" rx="8" fill="#111"/><rect x="4" y="8" width="26" height="22" rx="8" fill="#111"/><path d="M17 -8 L17 8" stroke="#111" stroke-width="5"/><path d="M10 -26 L20 -20" stroke="#6af" stroke-width="3" opacity=".8"/></g>` : "";
    return `<g id="${id}" transform="scale(${s})"><g id="${id}-bob">
      <ellipse cx="-90" cy="10" rx="150" ry="40" fill="#000" opacity=".16" filter="url(#soft)"/>
      ${legs}
      <path d="${body}" fill="url(#miteBody)" stroke="#6b4430" stroke-width="5" stroke-linejoin="round"/>
      <path d="M30 -18 C10 -28 -40 -26 -120 -20" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".55"/>
      ${rings}
      <ellipse id="${id}-blush" cx="8" cy="0" rx="20" ry="30" fill="url(#blush)" opacity="0"/>
      ${eyes}
      <path id="${id}-mouth" d="M42 -9 Q50 0 42 9" fill="#7a2a2a" stroke="#6b4430" stroke-width="3.5" stroke-linejoin="round"/>
      ${extra}
    </g></g>`;
  };
  // per-frame mite life: legs wiggle, breathe, blink, mouth chew/talk
  L.miteLife = (id, t, o = {}) => {
    const sp = o.walk ? 9 : 3.2, amp = o.walk ? 26 : 10, ph = o.phase || 0;
    for (let i = 0; i < 4; i++) for (const sd of ["a", "b"]) {
      const a = Math.sin(t * sp + i * 1.3 + (sd === "b" ? Math.PI : 0) + ph) * amp;
      const e = document.getElementById(`${id}-leg${i}${sd}`);
      if (e) { const tr = e.getAttribute("transform").replace(/ rotate\([^)]*\)/, ""); e.setAttribute("transform", `${tr} rotate(${a.toFixed(2)})`); }
    }
    const br = 1 + Math.sin(t * 2.4 + ph) * 0.025 + (o.bounce ? Math.abs(Math.sin(t * o.bounce)) * 0.08 : 0);
    const wob = Math.sin(t * 1.7 + ph) * (o.walk ? 4 : 2);
    L.tf(`${id}-bob`, `rotate(${wob.toFixed(2)}) scale(${br.toFixed(3)} ${(2 - br).toFixed(3)})`);
    // blink every ~2.6 s (seeded by phase)
    const bt = (t + ph * 0.7) % 2.6, bl = bt < 0.14 ? Math.sin((bt / 0.14) * Math.PI) : 0;
    const lid = Math.max(bl, o.lid || 0);
    for (const k of [0, 1]) { L.attr(`${id}-lid${k}`, "height", (34 * lid).toFixed(2)); const y = -17 + 34 * lid; L.attr(`${id}-lash${k}`, "d", `M-14 ${(y - 1).toFixed(1)} Q0 ${(y + 5).toFixed(1)} 14 ${(y - 1).toFixed(1)}`); L.attr(`${id}-lash${k}`, "opacity", lid > 0.08 ? 1 : 0); }
    const gx = o.gaze ? o.gaze[0] : Math.sin(t * 0.9 + ph) * 3, gy = o.gaze ? o.gaze[1] : Math.cos(t * 0.7 + ph) * 3;
    const ps = o.pupil || 1;
    L.attr(`${id}-pup0`, "transform", `translate(${gx} ${gy}) scale(${ps})`); L.attr(`${id}-pup1`, "transform", `translate(${gx} ${gy}) scale(${ps})`);
    // mouth: open amount 0..1
    const m = o.mouth != null ? o.mouth : 0.15;
    const mw = 9 + m * 12, mx = 42 + m * 16;
    L.attr(`${id}-mouth`, "d", `M42 -${mw} Q${mx} 0 42 ${mw}`);
    if (o.blush != null) L.attr(`${id}-blush`, "opacity", o.blush);
  };

  // ---------- PERSON (front face) ----------
  // Head centred at 0,0, ~ 300 wide. o: skin, hair, hairStyle, shirt, glasses, brow
  L.person = (id, s = 1, o = {}) => {
    const sk = o.skin || "#f2c29b", skd = o.skinD || "#d99a72", hair = o.hair || "#3a2416", shirt = o.shirt || "#2f6fd6";
    const hairSvg = {
      short: `<path d="M-150 -60 C-160 -190 -40 -230 20 -215 C120 -205 170 -140 152 -50 C140 -95 100 -130 40 -135 C-20 -110 -100 -120 -150 -60Z" fill="${hair}" stroke="#1d120b" stroke-width="6" stroke-linejoin="round"/>`,
      curly: [...Array(9)].map((_, i) => { const a = Math.PI * (1.05 + i * 0.11); return `<circle cx="${Math.cos(a) * 140}" cy="${Math.sin(a) * 150 - 40}" r="52" fill="${hair}" stroke="#1d120b" stroke-width="6"/>`; }).join(""),
      long: `<path d="M-160 120 C-190 -120 -110 -225 10 -220 C140 -215 195 -110 165 120 C140 60 140 -60 120 -100 C60 -130 -60 -140 -120 -90 C-140 -40 -140 60 -160 120Z" fill="${hair}" stroke="#1d120b" stroke-width="6" stroke-linejoin="round"/>`,
      bald: `<path d="M-120 -150 C-60 -200 60 -200 120 -150" fill="none" stroke="#fff" stroke-width="10" opacity=".35" stroke-linecap="round"/>`,
      bun: `<circle cx="0" cy="-215" r="62" fill="${hair}" stroke="#1d120b" stroke-width="6"/><path d="M-150 -40 C-160 -190 -40 -215 10 -210 C120 -205 170 -140 152 -40 C130 -110 60 -140 0 -140 C-70 -140 -130 -110 -150 -40Z" fill="${hair}" stroke="#1d120b" stroke-width="6"/>`,
    }[o.hairStyle || "short"];
    const eye = (k, x) => `<g transform="translate(${x} -10)">
        <ellipse rx="34" ry="38" fill="url(#eyeW)"/>
        <g id="${id}-pup${k}"><circle r="17" fill="${o.iris || "#4a2d1a"}"/><circle r="9" fill="#0b0705"/><circle cx="-6" cy="-7" r="5" fill="#fff"/></g>
        <clipPath id="${id}-ec${k}"><ellipse rx="34" ry="38"/></clipPath>
        <g clip-path="url(#${id}-ec${k})"><path id="${id}-lid${k}" d="M-40 -44 L40 -44 L40 -44 L-40 -44Z" fill="${sk}"/></g>
        <path id="${id}-lash${k}" d="M-34 -40 Q0 -36 34 -40" fill="none" stroke="#1d120b" stroke-width="6" stroke-linecap="round" opacity="0"/>
        <ellipse id="${id}-eo${k}" rx="34" ry="38" fill="none" stroke="#1d120b" stroke-width="5"/></g>`;
    return `<g id="${id}" transform="scale(${s})"><g id="${id}-body">
      <path d="M-230 520 C-220 330 -120 270 0 270 C120 270 220 330 230 520Z" fill="${shirt}" stroke="#1d120b" stroke-width="6"/>
      <path d="M-55 230 L-60 300 Q0 340 60 300 L55 230Z" fill="${skd}" stroke="#1d120b" stroke-width="6"/>
      <g id="${id}-head">
      ${o.hairStyle === "long" ? hairSvg : ""}
      <ellipse cx="-158" cy="20" rx="26" ry="40" fill="${sk}" stroke="#1d120b" stroke-width="6"/>
      <ellipse cx="158" cy="20" rx="26" ry="40" fill="${sk}" stroke="#1d120b" stroke-width="6"/>
      <path d="M-155 -40 C-160 -170 -80 -205 0 -205 C80 -205 160 -170 155 -40 C152 90 100 230 0 238 C-100 230 -152 90 -155 -40Z" fill="${sk}" stroke="#1d120b" stroke-width="6"/>
      <ellipse cx="-95" cy="85" rx="38" ry="22" fill="url(#blush)" opacity=".55"/><ellipse cx="95" cy="85" rx="38" ry="22" fill="url(#blush)" opacity=".55"/>
      ${o.hairStyle === "long" ? `<path d="M-156 -30 C-165 -175 -60 -215 10 -212 C120 -208 168 -150 158 -30 C140 -110 90 -150 30 -150 C-10 -120 -90 -110 -156 -30Z" fill="${hair}" stroke="#1d120b" stroke-width="6" stroke-linejoin="round"/>` : hairSvg}
      ${eye(0, -62)}${eye(1, 62)}
      ${o.bags ? `<path d="M-100 34 Q-62 60 -24 34 M24 34 Q62 60 100 34" fill="none" stroke="#8a5a9a" stroke-width="9" stroke-linecap="round" opacity=".75"/>` : ""}
      ${o.veins ? `<g id="${id}-veins" stroke="#e23a3a" stroke-width="2.5" fill="none" opacity=".8"><path d="M-92 -14 l14 4 l6 -6 M-36 2 l-12 -2 M32 -20 l14 6 l8 -4 M96 4 l-14 -2"/></g>` : ""}
      <path id="${id}-brow0" d="M-100 -72 Q-62 -92 -28 -76" fill="none" stroke="#1d120b" stroke-width="13" stroke-linecap="round"/>
      <path id="${id}-brow1" d="M28 -76 Q62 -92 100 -72" fill="none" stroke="#1d120b" stroke-width="13" stroke-linecap="round"/>
      <path d="M0 0 C-10 30 -26 52 -14 62 C-6 68 8 68 16 62" fill="none" stroke="${skd}" stroke-width="7" stroke-linecap="round"/>
      <g id="${id}-mouthG" transform="translate(0 130)">
        <path id="${id}-mouth" d="M-50 0 Q0 30 50 0 Q0 40 -50 0Z" fill="#6e1f24" stroke="#1d120b" stroke-width="6" stroke-linejoin="round"/>
        <path id="${id}-teeth" d="M-40 4 Q0 14 40 4 L36 12 Q0 20 -36 12Z" fill="#fff" opacity="0"/>
        <path id="${id}-tongue" d="M-22 26 Q0 10 22 26 Q0 36 -22 26Z" fill="#e2656f" opacity="0"/>
      </g>
      ${o.glasses ? `<g fill="none" stroke="#1d120b" stroke-width="8"><circle cx="-62" cy="-10" r="50"/><circle cx="62" cy="-10" r="50"/><path d="M-12 -14 Q0 -24 12 -14"/></g>` : ""}
      ${o.beard ? `<path d="M-140 60 C-120 200 -60 250 0 252 C60 250 120 200 140 60 C110 150 60 175 0 178 C-60 175 -110 150 -140 60Z" fill="${hair}" stroke="#1d120b" stroke-width="6"/>` : ""}
      </g></g></g>`;
  };
  // mouth shapes: open 0..1, smile -1..1, width
  L.mouthD = (open, smile = 0.4, w = 50) => {
    const top = -smile * 10 + open * -4, low = 10 + open * 70 + smile * 14;
    return `M-${w} ${-smile * 6} Q0 ${top + smile * 18} ${w} ${-smile * 6} Q0 ${low} -${w} ${-smile * 6}Z`;
  };
  // ---------- DYNAMICS 2.0 (owner 14/12/2026: "videos más dinámicos en todo sentido") ----------
  // All pure functions of t. Word times come from window.TIMING (tools/hf_build.py): TIMING[sentence] = [word start s, ...].
  L.words = (si) => ((window.TIMING || {})[si] || []);
  L.wordsOf = (list) => [].concat(...[].concat(list).map((i) => L.words(i)));
  // decaying pulse after each event time: 1 at the event, ~0 after 4*decay. Use it to hit things on the beat of speech.
  L.pulse = (t, times, decay = 0.16) => { let m = 0, k = -1; times.forEach((x, i) => { if (t >= x) { const v = Math.exp(-(t - x) / decay); if (v > m) { m = v; k = i; } } }); return [m, k]; };
  // smooth pulse (owner 15/12/2026: "no se ven fluidos los movimientos"): eases in over `attack` s instead of jumping, then decays.
  L.pulseS = (t, times, decay = 0.16, attack = 0.07) => { let m = 0, k = -1; times.forEach((x, i) => { const u = t - x + attack; if (u >= 0) { const a = Math.min(1, u / attack), v = a * a * (3 - 2 * a) * Math.exp(-Math.max(0, u - attack) / decay); if (v > m) { m = v; k = i; } } }); return [m, k]; };
  // impact shake: decaying, seeded, deterministic. Returns [dx, dy, rotDeg].
  L.shake = (t, t0, dur = 0.35, amp = 14, seed = 7) => {
    if (t < t0 || t > t0 + dur) return [0, 0, 0];
    const u = (t - t0) / dur, e = (1 - u) * (1 - u), w = 2 * Math.PI * 11;
    return [amp * e * Math.sin(w * (t - t0) + seed), amp * 0.7 * e * Math.sin(w * 1.31 * (t - t0) + seed * 2.1), amp * 0.08 * e * Math.sin(w * 0.9 * (t - t0) + seed)];
  };
  // PUNCH-INS: hard reframes inside a scene on the stressed word ("hard cuts belong inside a scene").
  // Apply to an OUTER wrapper (never the GSAP-animated camera): <g id="sNpunch"><g id="sNcam">...</g></g>
  // keys: [[t, scale, cx, cy], ...] step changes; each lands 4% large and settles in 0.18 s (spring, no fade).
  L.punch = (id, t, keys, opt = {}) => {
    let cur = [1, 540, 960], t0 = -9;
    for (const k of keys) if (t >= k[0]) { cur = [k[1], k[2] ?? 540, k[3] ?? 960]; t0 = k[0]; }
    const u = t - t0, settle = u < 0.18 ? 1 + 0.04 * Math.exp(-u / 0.06) * Math.cos(u * 40) : 1;
    const sc = cur[0] * settle, [dx, dy, r] = opt.shake ? L.shake(t, t0, 0.25, opt.shake) : [0, 0, 0];
    L.tf(id, `translate(${(540 - cur[1] * sc + dx).toFixed(2)} ${(960 - cur[2] * sc + dy).toFixed(2)}) rotate(${r.toFixed(3)} 540 960) scale(${sc.toFixed(4)})`);
  };
  // camera that never sits dead: slow travel between framings + a faint handheld drift (off for "locked" shots).
  // keys: [[t, scale, cx, cy], ...] interpolated with power2.inOut; drift px (default 6). Apply to an outer wrapper too.
  L.travel = (id, t, keys, drift = 6, seed = 3) => {
    let a = keys[0], b = keys[keys.length - 1];
    for (let i = 0; i < keys.length - 1; i++) if (t >= keys[i][0] && t <= keys[i + 1][0]) { a = keys[i]; b = keys[i + 1]; }
    const x = L.clamp((t - a[0]) / Math.max(1e-3, b[0] - a[0]), 0, 1), e = x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
    const sc = a[1] + (b[1] - a[1]) * e, cx = a[2] + (b[2] - a[2]) * e, cy = a[3] + (b[3] - a[3]) * e;
    const dx = drift * (Math.sin(t * 0.83 + seed) + 0.5 * Math.sin(t * 2.1 + seed * 3)), dy = drift * 0.8 * (Math.cos(t * 0.71 + seed * 2) + 0.4 * Math.sin(t * 1.7 + seed));
    L.tf(id, `translate(${(540 - cx * sc + dx).toFixed(2)} ${(960 - cy * sc + dy).toFixed(2)}) scale(${sc.toFixed(4)})`);
  };

  L.personLife = (id, t, o = {}) => {
    const ph = o.phase || 0;
    // ACTING (Dynamics 2.0): o.speak = sentence index(es) this person says -> a nod / head accent on every word,
    // alternating sides, plus a bigger beat on stressed words (o.stress = [times]). o.act scales it (default 1).
    let actY = 0, actR = 0, actS = 1;
    if (o.speak != null) {
      const A = o.act ?? 1, [pw, k] = L.pulseS(t, L.wordsOf(o.speak), 0.18, 0.06), [ps] = L.pulseS(t, o.stress || [], 0.26, 0.09);
      actY = (pw * 7 + ps * 16) * A; actR = (pw * (k % 2 ? 3 : -3.5) + ps * 5) * A; actS = 1 + ps * 0.035 * A;
    }
    const bt = (t + ph) % 3.1, bl = !o.noBlink && bt < 0.16 ? Math.sin((bt / 0.16) * Math.PI) : 0;
    const lid = Math.max(bl, o.lid || 0);
    const ly = -42 + lid * 84;
    for (const k of [0, 1]) {
      L.attr(`${id}-lid${k}`, "d", `M-40 -44 L40 -44 L40 ${ly} Q0 ${ly + 10} -40 ${ly}Z`);
      L.attr(`${id}-lash${k}`, "d", `M-36 ${ly} Q0 ${ly + 10} 36 ${ly}`);
      L.attr(`${id}-lash${k}`, "opacity", lid > 0.05 ? 1 : 0);
      L.attr(`${id}-eo${k}`, "opacity", lid > 0.9 ? 0 : 1);
    }
    const g = o.gaze || [Math.sin(t * 0.8 + ph) * 4, Math.cos(t * 0.6 + ph) * 3];
    const ps = o.pupil || 1;
    for (const k of [0, 1]) L.attr(`${id}-pup${k}`, "transform", `translate(${g[0]} ${g[1]}) scale(${ps})`);
    const open = o.open != null ? o.open : 0, smile = o.smile != null ? o.smile : 0.4;
    L.attr(`${id}-mouth`, "d", L.mouthD(open, smile, o.mw || 50));
    L.attr(`${id}-teeth`, "opacity", open > 0.15 && smile > 0 ? 1 : 0);
    L.attr(`${id}-tongue`, "opacity", open > 0.35 ? 1 : 0);
    L.attr(`${id}-tongue`, "transform", `translate(0 ${open * 40})`);
    const br = o.brow || 0; // -1 angry, +1 raised
    L.attr(`${id}-brow0`, "transform", `translate(0 ${-br * 22}) rotate(${-br * 6} -64 -80)`);
    L.attr(`${id}-brow1`, "transform", `translate(0 ${-br * 22}) rotate(${br * 6} 64 -80)`);
    const breathe = Math.sin(t * 2 + ph) * 3 + actY;
    const tilt = (o.tilt || 0) + Math.sin(t * 0.9 + ph) * 1.5 + actR;
    L.tf(`${id}-head`, `translate(0 ${breathe.toFixed(2)}) rotate(${tilt.toFixed(2)} 0 200) scale(${actS.toFixed(4)})`);
  };

  // ---------- FULL-BODY FIGURE (USELESS FACTS, 27/11/2026) ----------
  // Side-ish cartoon person facing +x, feet at y = 0. Limbs swing in the screen plane so runs/walks read instantly.
  // o: skin, skinD, hair, hairStyle (short|curly|long|bald|bun|spiky|mohawk), shirt, pants, shoes, h (leg length k), torso (k),
  //    headS (head size k), arm (arm length k), belly 0..1, glasses, beard, moustache, hat (cap|cowboy|beanie), hatC, apron, tie, stripe
  // Weird bodies on purpose (owner: "some walk badly, very short, things that make no sense; others perfect").
  L.fig = (id, s = 1, o = {}) => {
    const sk = o.skin || "#f2c29b", skd = o.skinD || "#d99a72", hair = o.hair || "#3a2416", sh = o.shirt || "#2f6fd6", pa = o.pants || "#33405a", so = o.shoes || "#1d1b22";
    const HL = 150 * (o.h || 1), TL = 135 * (o.torso || 1), HR = 62 * (o.headS || 1), AR = o.arm || 1, bel = o.belly || 0;
    const OL = "#1d120b", ow = 7;
    const limb = (len, col, w) => `<path d="M0 0 L0 ${len}" stroke="${OL}" stroke-width="${w + 2 * ow}" stroke-linecap="round"/><path d="M0 0 L0 ${len}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
    const leg = (k, back) => `<g id="${id}-leg${k}" transform="translate(${back ? -6 : 6} ${-HL})">${limb(HL * 0.5, back ? L.dim(pa) : pa, 34)}
        <g id="${id}-knee${k}" transform="translate(0 ${HL * 0.5})">${limb(HL * 0.5 - 8, back ? L.dim(pa) : pa, 30)}
          <path d="M-14 ${HL * 0.5 - 22} Q-16 ${HL * 0.5 + 6} 8 ${HL * 0.5 + 6} L40 ${HL * 0.5 + 6} Q48 ${HL * 0.5 - 14} 24 ${HL * 0.5 - 22}Z" fill="${back ? L.dim(so) : so}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/></g></g>`;
    const shY = -HL - TL + 22;
    const arm = (k, back) => `<g id="${id}-arm${k}" transform="translate(${back ? -4 : 4} ${shY})">${limb(72 * AR, back ? L.dim(sh) : sh, 30)}
        <g id="${id}-elb${k}" transform="translate(0 ${72 * AR})">${limb(64 * AR, back ? L.dim(sk) : sk, 22)}
          <g id="${id}-hand${k}" transform="translate(0 ${64 * AR + 6})"><circle r="17" fill="${back ? L.dim(sk) : sk}" stroke="${OL}" stroke-width="${ow}"/></g></g></g>`;
    const tw = 54 + bel * 30, ty0 = -HL - 6, ty1 = -HL - TL;
    const torso = `<path d="M${-tw} ${ty0} C${-tw - bel * 40} ${ty0 - TL * 0.45} ${-tw + 4} ${ty1 + 10} ${-tw + 16} ${ty1} L${tw - 16} ${ty1} C${tw - 4} ${ty1 + 10} ${tw + bel * 60} ${ty0 - TL * 0.5} ${tw} ${ty0} Z" fill="${sh}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/>
      ${o.stripe ? `<path d="M${-tw + 6} ${ty0 - TL * 0.45} L${tw + bel * 30} ${ty0 - TL * 0.45}" stroke="${o.stripe}" stroke-width="18"/>` : ""}
      ${o.apron ? `<path d="M${-tw + 14} ${ty1 + 40} L${tw - 6} ${ty1 + 40} L${tw + bel * 20} ${ty0 + 4} L${-tw + 8} ${ty0 + 4}Z" fill="${o.apron}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/>` : ""}
      ${o.tie ? `<path d="M6 ${ty1 + 4} L18 ${ty1 + 4} L22 ${ty1 + 80} L12 ${ty1 + 96} L2 ${ty1 + 80}Z" fill="${o.tie}" stroke="${OL}" stroke-width="5"/>` : ""}
      <path d="M${-tw + 4} ${ty0 + 2} L${tw - 2} ${ty0 + 2} L${tw - 2} ${ty0 + 22} L${-tw + 4} ${ty0 + 22}Z" fill="${pa}" stroke="${OL}" stroke-width="${ow}"/>`;
    const hx = 10, hy = ty1 - HR + 14;
    const hairSvg = {
      short: `<path d="M${-HR} ${-6} C${-HR - 4} ${-HR * 1.2} ${HR * 0.9} ${-HR * 1.35} ${HR * 0.98} ${-HR * 0.35} C${HR * 0.5} ${-HR * 0.75} ${-HR * 0.2} ${-HR * 0.6} ${-HR * 0.55} ${-HR * 0.2} Z" fill="${hair}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/>`,
      spiky: `<path d="M${-HR} ${-8} L${-HR * 0.9} ${-HR * 1.3} L${-HR * 0.5} ${-HR * 0.95} L${-HR * 0.2} ${-HR * 1.55} L${HR * 0.15} ${-HR * 1.0} L${HR * 0.55} ${-HR * 1.5} L${HR * 0.7} ${-HR * 0.85} L${HR * 1.05} ${-HR * 1.05} L${HR * 0.95} ${-HR * 0.4} C${HR * 0.4} ${-HR * 0.7} ${-HR * 0.3} ${-HR * 0.55} ${-HR * 0.6} ${-HR * 0.15}Z" fill="${hair}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/>`,
      mohawk: `<path d="M${-HR * 0.35} ${-HR * 0.9} L${-HR * 0.1} ${-HR * 1.9} L${HR * 0.15} ${-HR * 1.0} L${HR * 0.35} ${-HR * 1.85} L${HR * 0.5} ${-HR * 0.9}Z" fill="${hair}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/>`,
      curly: [...Array(8)].map((_, i) => { const a = Math.PI * (1.0 + i * 0.13); return `<circle cx="${(Math.cos(a) * HR * 0.92).toFixed(1)}" cy="${(Math.sin(a) * HR * 0.95 - 6).toFixed(1)}" r="${HR * 0.36}" fill="${hair}" stroke="${OL}" stroke-width="${ow}"/>`; }).join(""),
      long: `<path d="M${-HR * 1.05} ${HR * 0.9} C${-HR * 1.25} ${-HR * 0.6} ${-HR * 0.6} ${-HR * 1.25} ${HR * 0.1} ${-HR * 1.15} C${HR * 0.8} ${-HR * 1.1} ${HR * 1.05} ${-HR * 0.6} ${HR * 0.95} ${-HR * 0.3} C${HR * 0.4} ${-HR * 0.75} ${-HR * 0.3} ${-HR * 0.6} ${-HR * 0.55} ${0} C${-HR * 0.6} ${HR * 0.4} ${-HR * 0.75} ${HR * 0.7} ${-HR * 1.05} ${HR * 0.9}Z" fill="${hair}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/>`,
      bun: `<circle cx="${-HR * 0.55}" cy="${-HR * 1.05}" r="${HR * 0.42}" fill="${hair}" stroke="${OL}" stroke-width="${ow}"/><path d="M${-HR} ${-4} C${-HR - 4} ${-HR * 1.15} ${HR * 0.9} ${-HR * 1.3} ${HR * 0.98} ${-HR * 0.35} C${HR * 0.5} ${-HR * 0.7} ${-HR * 0.2} ${-HR * 0.55} ${-HR * 0.55} ${-HR * 0.1} Z" fill="${hair}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/>`,
      bald: `<path d="M${-HR * 0.5} ${-HR * 0.75} Q0 ${-HR * 0.95} ${HR * 0.5} ${-HR * 0.75}" fill="none" stroke="#fff" stroke-width="8" opacity=".4" stroke-linecap="round"/>`,
    }[o.hairStyle || "short"];
    const hat = o.hat === "cap" ? `<path d="M${-HR * 0.95} ${-HR * 0.35} C${-HR} ${-HR * 1.25} ${HR} ${-HR * 1.25} ${HR * 0.95} ${-HR * 0.35}Z" fill="${o.hatC || "#c0392b"}" stroke="${OL}" stroke-width="${ow}"/><path d="M${HR * 0.6} ${-HR * 0.42} L${HR * 1.75} ${-HR * 0.3} Q${HR * 1.6} ${-HR * 0.1} ${HR * 0.6} ${-HR * 0.2}Z" fill="${o.hatC || "#c0392b"}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/>`
      : o.hat === "cowboy" ? `<path d="M${-HR * 1.7} ${-HR * 0.45} Q0 ${-HR * 0.2} ${HR * 1.7} ${-HR * 0.45} Q${HR * 1.9} ${-HR * 0.75} ${HR * 1.55} ${-HR * 0.7} Q0 ${-HR * 0.55} ${-HR * 1.55} ${-HR * 0.7} Q${-HR * 1.9} ${-HR * 0.75} ${-HR * 1.7} ${-HR * 0.45}Z" fill="${o.hatC || "#a8743e"}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/><path d="M${-HR * 0.8} ${-HR * 0.6} C${-HR * 0.9} ${-HR * 1.6} ${-HR * 0.2} ${-HR * 1.2} 0 ${-HR * 1.45} C${HR * 0.2} ${-HR * 1.2} ${HR * 0.9} ${-HR * 1.6} ${HR * 0.8} ${-HR * 0.6}Z" fill="${o.hatC || "#a8743e"}" stroke="${OL}" stroke-width="${ow}" stroke-linejoin="round"/>`
      : o.hat === "beanie" ? `<path d="M${-HR * 0.98} ${-HR * 0.3} C${-HR} ${-HR * 1.35} ${HR} ${-HR * 1.35} ${HR * 0.98} ${-HR * 0.3}Z" fill="${o.hatC || "#2f8a5a"}" stroke="${OL}" stroke-width="${ow}"/><circle cy="${-HR * 1.2}" r="${HR * 0.22}" fill="#fff" stroke="${OL}" stroke-width="${ow}"/>` : "";
    const eyeX = [HR * 0.18, HR * 0.62];
    const eyes = eyeX.map((ex, k) => `<g transform="translate(${ex.toFixed(1)} ${-HR * 0.12})"><ellipse rx="${HR * 0.2}" ry="${HR * 0.25}" fill="#fff" stroke="${OL}" stroke-width="5"/>
        <g id="${id}-pup${k}"><circle r="${HR * 0.1}" fill="#120a06"/><circle cx="-3" cy="-4" r="${HR * 0.035}" fill="#fff"/></g>
        <clipPath id="${id}-ec${k}"><ellipse rx="${HR * 0.2}" ry="${HR * 0.25}"/></clipPath>
        <g clip-path="url(#${id}-ec${k})"><g transform="scale(${(HR / 62).toFixed(3)})"><path id="${id}-lid${k}" d="M0 0" fill="${sk}"/></g></g>
        <ellipse rx="${HR * 0.2}" ry="${HR * 0.25}" fill="none" stroke="${OL}" stroke-width="5"/></g>`).join("");
    const head = `<g id="${id}-head" transform="translate(${hx} ${hy})">
        ${o.hairStyle === "long" ? hairSvg : ""}
        <ellipse cx="${-HR * 0.72}" cy="${HR * 0.05}" rx="${HR * 0.2}" ry="${HR * 0.27}" fill="${sk}" stroke="${OL}" stroke-width="${ow}"/>
        <ellipse rx="${HR}" ry="${HR * 1.04}" fill="${sk}" stroke="${OL}" stroke-width="${ow}"/>
        <ellipse cx="${HR * 0.15}" cy="${HR * 0.35}" rx="${HR * 0.22}" ry="${HR * 0.13}" fill="url(#blush)" opacity=".6"/>
        ${o.hairStyle === "long" ? "" : hairSvg}${hat}
        ${eyes}
        <path id="${id}-brow0" d="M${HR * 0.02} ${-HR * 0.5} L${HR * 0.34} ${-HR * 0.54}" stroke="${OL}" stroke-width="9" stroke-linecap="round"/>
        <path id="${id}-brow1" d="M${HR * 0.48} ${-HR * 0.55} L${HR * 0.8} ${-HR * 0.5}" stroke="${OL}" stroke-width="9" stroke-linecap="round"/>
        <path d="M${HR * 0.42} ${HR * 0.05} Q${HR * 0.62} ${HR * 0.28} ${HR * 0.4} ${HR * 0.32}" fill="none" stroke="${skd}" stroke-width="6" stroke-linecap="round"/>
        ${o.moustache ? `<path d="M${HR * 0.12} ${HR * 0.48} Q${HR * 0.42} ${HR * 0.32} ${HR * 0.78} ${HR * 0.48} Q${HR * 0.45} ${HR * 0.6} ${HR * 0.12} ${HR * 0.48}Z" fill="${hair}" stroke="${OL}" stroke-width="4"/>` : ""}
        <g transform="translate(${HR * 0.42} ${HR * 0.62})"><path id="${id}-mouth" d="M-20 0 Q0 10 20 0 Q0 16 -20 0Z" fill="#6e1f24" stroke="${OL}" stroke-width="5" stroke-linejoin="round"/></g>
        ${o.beard ? `<path d="M${-HR * 0.65} ${HR * 0.35} C${-HR * 0.5} ${HR * 1.2} ${HR * 0.6} ${HR * 1.25} ${HR * 0.95} ${HR * 0.4} C${HR * 0.6} ${HR * 0.85} ${HR * 0.2} ${HR * 0.8} ${-HR * 0.65} ${HR * 0.35}Z" fill="${hair}" stroke="${OL}" stroke-width="5"/>` : ""}
        ${o.glasses ? `<g fill="none" stroke="${OL}" stroke-width="6"><circle cx="${eyeX[0]}" cy="${-HR * 0.12}" r="${HR * 0.27}"/><circle cx="${eyeX[1]}" cy="${-HR * 0.12}" r="${HR * 0.27}"/></g>` : ""}
      </g>`;
    return `<g id="${id}" transform="scale(${s})"><g id="${id}-flip"><g id="${id}-root">
      <ellipse id="${id}-shadow" cx="0" cy="4" rx="${70 + bel * 30}" ry="14" fill="#000" opacity=".22"/>
      <g id="${id}-body">${arm("B", true)}${leg("B", true)}${torso}${leg("A", false)}${head}${arm("A", false)}</g>
      </g></g></g>`;
  };
  L.dim = (hex) => { const n = parseInt(hex.slice(1), 16), f = 0.78; return `rgb(${Math.round((n >> 16) * f)},${Math.round(((n >> 8) & 255) * f)},${Math.round((n & 255) * f)})`; };
  // per-frame figure life. o.mode: run | walk | weird (knees bend backwards) | flail (arms up, panicked run) | stand | sprint-in-place
  //   speed (cycles/s), phase, lean (deg), flip (face -x), mouth 0..1, smile -1..1, eyes 1 (pupil scale), look [x,y], brow -1..1, lid 0..1
  //   arms: override {A:[sh, el], B:[sh, el]}; legs override likewise; hop (extra bounce), squash
  L.figLife = (id, t, o = {}) => {
    const mode = o.mode || "stand", sp = o.speed || (mode === "run" || mode === "flail" ? 2.2 : mode === "stand" ? 0.5 : 1.3), p = t * sp * Math.PI * 2 + (o.phase || 0);
    const S = Math.sin(p), C = Math.cos(p);
    let thA = 0, thB = 0, knA = 4, knB = 4, shA = 6, shB = -6, elA = -12, elB = -12, bob = 0, lean = o.lean || 0;
    if (mode === "run" || mode === "flail") {
      thA = -48 * S; thB = 48 * S; knA = 12 + 70 * Math.max(0, Math.sin(p + 1.7)); knB = 12 + 70 * Math.max(0, Math.sin(p + 1.7 + Math.PI));
      shA = 55 * S; shB = -55 * S; elA = -85; elB = -85; bob = -Math.abs(C) * 18; lean = o.lean ?? 10;
      if (mode === "flail") { shA = 160 + 25 * Math.sin(t * 19); shB = -160 + 25 * Math.sin(t * 17 + 1); elA = 30 * Math.sin(t * 23); elB = -30 * Math.sin(t * 21); lean = o.lean ?? -4; }
    } else if (mode === "walk") {
      thA = -26 * S; thB = 26 * S; knA = 6 + 28 * Math.max(0, Math.sin(p + 1.7)); knB = 6 + 28 * Math.max(0, Math.sin(p + 1.7 + Math.PI));
      shA = 24 * S; shB = -24 * S; elA = -18; elB = -18; bob = -Math.abs(C) * 6;
    } else if (mode === "weird") { // knees bend the wrong way, stiff arms, big lurch
      thA = -30 * S; thB = 30 * S; knA = -(8 + 55 * Math.max(0, Math.sin(p + 1.2))); knB = -(8 + 55 * Math.max(0, Math.sin(p + 1.2 + Math.PI)));
      shA = -70 + 10 * S; shB = -70 - 10 * S; elA = 0; elB = 0; bob = -Math.abs(S) * 26; lean = (o.lean ?? 0) + 9 * Math.sin(p);
    } else { bob = -Math.sin(t * 2.2 + (o.phase || 0)) * 2; shA = 6 + Math.sin(t * 1.7) * 2; shB = -6; }
    if (o.arms?.A) [shA, elA] = o.arms.A; if (o.arms?.B) [shB, elB] = o.arms.B;
    if (o.legs?.A) [thA, knA] = o.legs.A; if (o.legs?.B) [thB, knB] = o.legs.B;
    const rot = (sfx, a) => { const e = document.getElementById(`${id}-${sfx}`); if (!e) return; const tr = e.getAttribute("transform").replace(/ rotate\([^)]*\)/, ""); e.setAttribute("transform", `${tr} rotate(${a.toFixed(2)})`); };
    rot("legA", thA); rot("legB", thB); rot("kneeA", knA); rot("kneeB", knB); rot("armA", shA); rot("armB", shB); rot("elbA", elA); rot("elbB", elB);
    const hop = o.hop ? -Math.abs(Math.sin(t * o.hop * Math.PI)) * 60 : 0, sq = o.squash || 1;
    L.tf(`${id}-body`, `translate(0 ${(bob + hop).toFixed(2)}) rotate(${lean.toFixed(2)} 0 ${-60}) scale(${(2 - sq).toFixed(3)} ${sq.toFixed(3)})`);
    L.tf(`${id}-flip`, o.flip ? "scale(-1 1)" : "");
    // face
    const lk = o.look || [Math.sin(t * 0.8) * 2, 0], ps = o.eyes || 1;
    for (const k of [0, 1]) L.attr(`${id}-pup${k}`, "transform", `translate(${lk[0]} ${lk[1]}) scale(${ps})`);
    const bt = (t + (o.phase || 0)) % 2.9, bl = !o.noBlink && bt < 0.13 ? Math.sin((bt / 0.13) * Math.PI) : 0, lid = Math.max(bl, o.lid || 0);
    for (const k of [0, 1]) { const e = document.getElementById(`${id}-lid${k}`); if (!e) continue; const r = 16; e.setAttribute("d", lid > 0.02 ? `M${-r} ${-r} L${r} ${-r} L${r} ${(-r + lid * r * 2.1).toFixed(1)} L${-r} ${(-r + lid * r * 2.1).toFixed(1)}Z` : "M0 0"); }
    const br = o.brow || 0;
    L.attr(`${id}-brow0`, "transform", `translate(0 ${-br * 10}) rotate(${br * 10})`); L.attr(`${id}-brow1`, "transform", `translate(0 ${-br * 10}) rotate(${-br * 10})`);
    const op = o.mouth || 0, sm = o.smile ?? 0.3, w = 20 + op * 6;
    L.attr(`${id}-mouth`, "d", `M${-w} ${(-sm * 5).toFixed(1)} Q0 ${(-sm * 5 + sm * 12 - op * 6).toFixed(1)} ${w} ${(-sm * 5).toFixed(1)} Q0 ${(8 + op * 44 + sm * 10).toFixed(1)} ${-w} ${(-sm * 5).toFixed(1)}Z`);
  };

  // ---------- NIVEL CINE (owner 15/12/2026: "ir a otro nivel… todo impecable") ----------
  // HAND: origin at the wrist, fingers pointing +y. pose: open | point | fist | grip | relaxed. o: skin, skinD, s (scale), nails.
  // Shaded palm (gradient skin->skinD), jointed fingers with knuckle creases and nails, a real thumb. Ids: `${id}`, `${id}-f0..3`, `${id}-th`.
  L.hand = (id, o = {}) => {
    const sk = o.skin || "#f2c29b", sd = o.skinD || "#c98a64", ol = o.ol || "#1d120b", pose = o.pose || "relaxed", s = o.s || 1, side = o.left ? -1 : 1;
    const gid = `${id}-hg`;
    const grad = `<linearGradient id="${gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${sk}"/><stop offset="1" stop-color="${sd}"/></linearGradient>`;
    const ext = { open: [1, 1, 1, 1], relaxed: [0.88, 0.84, 0.78, 0.72], point: [1, 0.3, 0.28, 0.26], fist: [0.3, 0.3, 0.3, 0.3], grip: [0.6, 0.62, 0.58, 0.52] }[pose] || [0.88, 0.84, 0.78, 0.72];
    const fan = { open: 7, relaxed: 3.5, point: 2, fist: 0, grip: 1.5 }[pose] ?? 3.5;
    const base = [-25, -8.5, 8.5, 24], lens = [60, 68, 62, 48], wds = [25, 26, 25, 21];
    // tapered finger with rounded tip, two knuckle creases and a nail
    const finger = (L, w) => { const t = w * 0.9, d = `M${-w / 2} 0 L${-t / 2} ${L - t / 2} A${t / 2} ${t / 2} 0 0 0 ${t / 2} ${L - t / 2} L${w / 2} 0`; return `<path d="${d}Z" fill="url(#${gid})"/><path d="${d}" fill="none" stroke="${ol}" stroke-width="4.5" stroke-linejoin="round" stroke-linecap="round"/>
        <path d="M${-w * 0.32} ${(L * 0.38).toFixed(1)} q${w * 0.32} 3 ${w * 0.64} 0 M${-w * 0.3} ${(L * 0.68).toFixed(1)} q${w * 0.3} 3 ${w * 0.6} 0" stroke="${sd}" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".7"/>
        <path d="M${-t * 0.26} ${(L - t * 0.95).toFixed(1)} q${t * 0.26} -4 ${t * 0.52} 0 v${(t * 0.45).toFixed(1)} q${-t * 0.26} 4 ${-t * 0.52} 0Z" fill="#fff" opacity=".28"/>`; };
    const knuckle = (w) => `<path d="M${-w / 2} 0 C${-w / 2} ${w * 1.1} ${w / 2} ${w * 1.1} ${w / 2} 0Z" fill="url(#${gid})"/><path d="M${-w / 2} 0 C${-w / 2} ${w * 1.1} ${w / 2} ${w * 1.1} ${w / 2} 0" fill="none" stroke="${ol}" stroke-width="4.5"/>`;
    let f = "";
    for (let i = 0; i < 4; i++) { const a = (i - 1.5) * fan * side, x = base[i] * side, L1 = lens[i] * ext[i];
      f += `<g id="${id}-f${i}" transform="translate(${x} 40) rotate(${a})">${ext[i] < 0.5 ? knuckle(wds[i]) : finger(L1 + 10, wds[i])}</g>`; }
    const thA = { open: 52, relaxed: 36, point: 26, fist: 12, grip: 20 }[pose] ?? 32, thL = pose === "fist" ? 34 : 50;
    const th = `<g id="${id}-th" transform="translate(${30 * side} 4) rotate(${-thA * side})">${finger(thL, 23)}</g>`;
    // palm: wide at the knuckles, narrower at the wrist, soft side curves
    const palm = `<path d="M-30 -14 C-40 2 -44 26 -38 54 C-24 62 24 62 38 54 C44 26 40 2 30 -14 C12 -20 -12 -20 -30 -14Z" fill="url(#${gid})" stroke="${ol}" stroke-width="5" stroke-linejoin="round"/>
        <path d="M${-22 * side} 18 C${-6 * side} 28 ${10 * side} 28 ${20 * side} 20" stroke="${sd}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".55"/>`;
    // order: thumb (its base hides under the palm), fingers (bases under the palm edge), palm on top
    return `<g id="${id}" transform="scale(${s})"><defs>${grad}</defs>${th}${palm}${f}</g>`;
  };
  // ARM: shoulder at (0,0), hangs along +y. Upper arm (sleeve) + forearm (skin) + hand, tapered, shaded, with an elbow.
  // Pose it every frame with XR.armPose(id, shoulderDeg, elbowDeg, wristDeg). o: sleeve, sleeveD, skin, skinD, up (len), lo (len), w (width), pose (hand), cuff
  L.arm = (id, o = {}) => {
    const sl = o.sleeve || "#2f6fd6", sld = o.sleeveD || L.dim(o.sleeve || "#2f6fd6"), sk = o.skin || "#f2c29b", skd = o.skinD || "#c98a64", ol = o.ol || "#1d120b";
    const U = o.up || 170, F = o.lo || 160, W = o.w || 70, g1 = `${id}-sg`, g2 = `${id}-kg`;
    const defs = `<defs><linearGradient id="${g1}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${sld}"/><stop offset=".45" stop-color="${sl}"/><stop offset="1" stop-color="${sld}"/></linearGradient>
      <linearGradient id="${g2}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${skd}"/><stop offset=".5" stop-color="${sk}"/><stop offset="1" stop-color="${skd}"/></linearGradient></defs>`;
    const seg = (len, w0, w1, fill) => `<path d="M${-w0 / 2} 0 C${-w0 / 2} ${len * 0.5} ${-w1 / 2} ${len * 0.7} ${-w1 / 2} ${len} L${w1 / 2} ${len} C${w1 / 2} ${len * 0.7} ${w0 / 2} ${len * 0.5} ${w0 / 2} 0Z" fill="${fill}" stroke="${ol}" stroke-width="6" stroke-linejoin="round"/>`;
    return `<g id="${id}">${defs}<g id="${id}-up">
        ${seg(U + 14, W, W * 0.86, `url(#${g1})`)}<path d="M${-W * 0.18} 12 C${-W * 0.2} ${U * 0.5} ${-W * 0.16} ${U * 0.8} ${-W * 0.12} ${U}" stroke="#fff" stroke-width="7" opacity=".14" fill="none" stroke-linecap="round"/>
        <g id="${id}-lo" transform="translate(0 ${U})">${seg(F, W * 0.74, W * 0.56, `url(#${g2})`)}
          ${o.cuff === false ? "" : `<rect x="${-W * 0.5}" y="-8" width="${W}" height="30" rx="14" fill="url(#${g1})" stroke="${ol}" stroke-width="6"/>`}
          <g id="${id}-wr" transform="translate(0 ${F - 4})">${L.hand(id + "-h", { skin: sk, skinD: skd, ol, pose: o.pose, s: (o.handS || W / 82), left: o.left })}</g>
        </g></g></g>`;
  };
  L.armPose = (id, sh = 0, el = 0, wr = 0) => {
    L.tf(`${id}-up`, `rotate(${sh.toFixed(2)})`);
    const lo = document.getElementById(`${id}-lo`); if (lo) { const tr = lo.getAttribute("transform").replace(/ rotate\([^)]*\)/, ""); lo.setAttribute("transform", `${tr} rotate(${el.toFixed(2)})`); }
    const w = document.getElementById(`${id}-wr`); if (w) { const tr = w.getAttribute("transform").replace(/ rotate\([^)]*\)/, ""); w.setAttribute("transform", `${tr} rotate(${wr.toFixed(2)})`); }
  };
  // LIGHT: motivated volumetric beams from a practical source (window, lamp). Static by design (no pulsing: CERO DESTELLOS).
  // x,y source; ang direction (deg, 90 = down); spread (deg); len px; n beams; color; op (0.05-0.14 looks real)
  L.lightRays = (x, y, o = {}) => {
    const ang = o.ang ?? 90, sp = o.spread ?? 30, len = o.len ?? 1600, n = o.n ?? 5, col = o.color || "#dff6ff", op = o.op ?? 0.09, rnd = L.rand(o.seed || 11);
    let g = "";
    for (let i = 0; i < n; i++) { const a = (ang - sp / 2 + sp * (i + 0.5) / n + (rnd() - 0.5) * sp / n) * Math.PI / 180, w = (0.03 + rnd() * 0.05);
      const a0 = a - w, a1 = a + w; g += `<path d="M${x} ${y} L${(x + Math.cos(a0) * len).toFixed(0)} ${(y + Math.sin(a0) * len).toFixed(0)} L${(x + Math.cos(a1) * len).toFixed(0)} ${(y + Math.sin(a1) * len).toFixed(0)}Z" fill="${col}" opacity="${(op * (0.6 + rnd() * 0.8)).toFixed(3)}"/>`; }
    return `<g filter="url(#b16)" style="mix-blend-mode:screen">${g}</g>`;
  };
  // CONTACT SHADOW: soft ellipse under anything that touches a surface (objects never float)
  L.contact = (x, y, w, op = 0.45) => `<ellipse cx="${x}" cy="${y}" rx="${w / 2}" ry="${Math.max(6, w * 0.07).toFixed(1)}" fill="#000" opacity="${op}" filter="url(#b8)"/>`;

  // ---------- CAPTIONS (owner 22/11/2026: always subtitles, calm style) ----------
  // Same chunking as engine/cartoon/core.js and tools/qa.py: max 3 words / 12 letters, a chunk ends on , . ! ?
  // Style: sentence case, Archivo Black, white, thin black outline + soft drop shadow (no caps, no bounce).
  // Big animated key words/phrases are separate titles in Anton (class .cap .ln in the scene file).
  // window.TIMING_FULL = timing.json (written by tools/hf_build.py); window.SHOTS = [{id,start,end}].
  // ---------- CAPTIONS v2/v3 (owner 20/12/2026): white + celeste only, always centered, top OR bottom per shot.
  // No halo, no data cards, no on-screen sources (sources live in the description). Legibility the way editors do it:
  // a thin dark outline + a short tight shadow on the letters. Numbers live inside the sentence as hero words.
  // ANTI-TEMPLATE (owner 20/12: "me gustó la versión C, pero tener muchísimas alternativas para no cansar"):
  // a large repertoire of motion presets; each video gets its own weighted mix (opt.seed = video id). Version C
  // (scale + pop + grow + count) is the favourite, so its presets weigh more, but every video still differs.
  //   line:  scale* | focus | rise | mask | cascade | slide | split | drop     (ordinary words, on the exact voice timing)
  //   key:   pop* | settle | underline | sweep | ink | tracking | lift | flip  (celeste key words)
  //   key2:  a second key gesture that alternates with key, or "none"
  //   big:   grow* | stack | slam | letters | wipe | zoomblur                   (1-2 very important words per video)
  //   num:   count* | growcount | roll | tick | drop                          (numbers, first time they are said)
  //   exit:  fade | up | blur | left                                           (how a phrase leaves)
  // opt: pos:(t)=>"top"|"bottom", keys:[], big:[], show:{word:display}, seed:"xr059-...", look:{...}, fx:{word:{key|big|num|line:preset}},
  //      prev:{...} = previous video's experiment.caption_look (the mix is re-rolled until it differs in at least 2 of line/key/big/num)
  const C2 = { line: [["scale", 4], ["focus", 2], ["rise", 1.5], ["mask", 1], ["cascade", 1], ["slide", 1], ["split", 1], ["drop", 1]],
    key: [["pop", 4], ["settle", 2], ["underline", 2], ["sweep", 1], ["ink", 1], ["tracking", 1], ["lift", 1], ["flip", 1]],
    big: [["grow", 4], ["stack", 2], ["slam", 1], ["letters", 1], ["wipe", 1], ["zoomblur", 1]],
    num: [["count", 4], ["growcount", 2], ["roll", 1], ["tick", 1], ["drop", 1]], exit: [["fade", 2], ["up", 2], ["blur", 1], ["left", 1]] };
  L.C2PRESETS = C2;
  L.captions2 = (opt = {}) => {
    const tm = window.TIMING_FULL; if (!tm) return; const host = document.getElementById("subs"); if (!host) return;
    host.removeAttribute("style"); host.style.cssText = "position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:32;pointer-events:none";
    let h = 0; for (const ch of String(opt.seed || "x")) h = (h * 31 + ch.charCodeAt(0)) >>> 0; const R = L.rand(h || 7);
    const wp = (a) => { const tot = a.reduce((s, x) => s + x[1], 0); let r = R() * tot; for (const [n, w] of a) { r -= w; if (r <= 0) return n; } return a[a.length - 1][0]; };
    const roll = () => { const k = wp(C2.key), k2 = R() < 0.45 ? "none" : wp(C2.key.filter((x) => x[0] !== k && x[0] !== "sweep" && x[0] !== "ink"));
      return { line: wp(C2.line), key: k, key2: k2, big: wp(C2.big), num: wp(C2.num), exit: wp(C2.exit) }; };
    const prev = opt.prev || null, same = (a) => prev ? ["line", "key", "big", "num"].filter((f) => a[f] === prev[f]).length : 0;
    let base = roll(); for (let i = 0; i < 24 && same(base) > 2; i++) base = roll();
    const look = Object.assign(base, opt.look || {});
    L.CAPLOOK = look;
    { const st = document.createElement("style"); st.textContent = `@font-face{font-family:"C2";src:url("assets/fonts/SpaceGrotesk-500.ttf");font-weight:500}@font-face{font-family:"C2";src:url("assets/fonts/SpaceGrotesk-700.ttf");font-weight:700}
      .c2l{position:absolute;left:90px;width:900px;text-align:center;font-family:"C2";font-weight:500;font-size:${opt.size || 76}px;line-height:1.1;letter-spacing:-1.2px;color:#fff;opacity:0}
      .c2l .w,.c2l .ch{display:inline-block;white-space:pre;-webkit-text-stroke:3px rgba(8,12,20,.55);paint-order:stroke fill;text-shadow:0 3px 5px rgba(0,0,0,.45),0 1px 1px rgba(0,0,0,.5)}
      .c2l .k,.c2l .k .ch{font-weight:700}.c2l .kc{color:#86E8DB}.c2l .b{font-weight:700;font-size:1.45em;letter-spacing:-3px}
      .c2l .mk{display:inline-block;overflow:hidden;vertical-align:bottom;padding:0 4px 8px;margin:0 -4px -8px}
      .c2l .sw{position:relative}.c2l .sw .ov{position:absolute;left:0;top:0;color:#86E8DB;white-space:pre}
      .c2l .ul{position:relative}.c2l .ul .ln{position:absolute;left:2%;right:2%;bottom:-.02em;height:.075em;border-radius:.04em;background:#86E8DB;transform-origin:0 50%;box-shadow:0 2px 3px rgba(0,0,0,.45)}
      .c2l .dg{display:inline-block;height:1.1em;overflow:hidden;vertical-align:top}.c2l .dg>span{display:block;line-height:1.1em}.c2l .dg .ch{display:block;height:1.1em;line-height:1.1em;-webkit-text-stroke:3px rgba(8,12,20,.55);paint-order:stroke fill;text-shadow:0 3px 5px rgba(0,0,0,.45)}
      .c2l .fl{display:inline-block;transform-origin:50% 50%;backface-visibility:hidden}`; document.head.appendChild(st); }
    const cl = (x) => Math.min(1, Math.max(0, x)), eo = (x) => 1 - Math.pow(1 - cl(x), 3), ex = (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * cl(x)));
    const eb = (x) => { x = cl(x); const c1 = 1.2, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };   // soft back-out (tiny overshoot, no bounce)
    const W = [255, 255, 255], CE = [134, 232, 219], mix = (q) => `rgb(${W.map((v, i) => Math.round(v + (CE[i] - v) * cl(q))).join(",")})`;
    const nset = (a) => new Set((a || []).map((w) => w.toLowerCase().replace(/[.,!?]/g, "")));
    const keys = nset(opt.keys), big = nset(opt.big), show = opt.show || {}, fx = opt.fx || {};
    const norm = (w) => w.toLowerCase().replace(/[.,!?…:"]/g, "");
    const ACR = new Set(["DNA", "RNA", "CEO", "USA", "NASA", "ADHD", "UV", "TV", "AI", "MIT", "NYU", "UCLA", "FDA", "CDC", "WHO", "MRI", "CT", "ER", "IQ", "GPS", "PNAS", ...(opt.acronyms || [])]);
    const chunks = [], seenNum = new Set(); let kIdx = 0;
    for (const S of tm.sentences) S.words.forEach((w, i) => { const p = S.words[i - 1]; if (p && w.s >= 0 && w.s < p.e && p.e < w.e) w.s = Math.max(p.e + .02, w.e - .42); });   // the aligner gives a word after a full stop the whole pause: its caption came early and wiped the end of the phrase before ("healthy people.", "in a while?"). A negative start is on purpose: that word must be readable in frame 0
    for (const S of tm.sentences) { let cur = [];
      const flush = () => { if (cur.length) chunks.push({ sp: S.speaker || "narrator", sent: S.i, ws: cur }); cur = []; };
      for (const w of S.words) { let d = show[w.w] ?? show[norm(w.w)] ?? w.w; if (d === "") { if (cur.length) cur[cur.length - 1].e = w.e; continue; }
        const caps = /[A-Z]{2,}/.test(d) && d === d.toUpperCase(); if (caps && !ACR.has(d.replace(/[^A-Z0-9]/g, ""))) d = d.toLowerCase();   // shouted words go lower case in celeste; acronyms (DNA, CEO...) keep their capitals
        const n = norm(d), num = /\d/.test(d), isBig = big.has(n) || big.has(norm(w.w)), isKey = isBig || num || keys.has(n) || keys.has(norm(w.w)) || caps;
        const len = cur.map((x) => x.d).join(" ").length + d.length;
        if (cur.length && ((opt.split || []).some((k) => k > cur[cur.length - 1].s && k <= w.s + .05) || len > (opt.chars || 26) || cur.length >= (opt.words || 4) || isBig || (opt.words && opt.cuts && opt.cuts.some((k) => k > cur[cur.length - 1].s + .05 && k <= w.s + .15)))) flush();   // opt.split: [seconds] a new phrase starts there (a cut in the middle of one). opt.words: longer phrases, and a phrase never starts on one shot to end on the next
        const f = fx[w.w] || fx[n] || {};
        const nd = num ? d.replace(/[^\d]/g, "") : null, again = num && seenNum.has(nd); if (num) seenNum.add(nd);   // a number animates only the first time it is said
        let kf = f.key || look.key; if (isKey && !isBig && !num && !f.key && look.key2 && look.key2 !== "none") { kf = kIdx % 2 ? look.key2 : look.key; } if (isKey && !isBig && !num) kIdx++;
        cur.push({ d, s: w.s, e: w.e, k: isKey, b: isBig, num: num && !again, kfx: again ? "pop" : kf, bfx: f.big || look.big, nfx: f.num || look.num, lfx: f.line || look.line }); if (/[.,!?]$/.test(d) || isBig) flush(); }
      flush(); }
    // build: every word is a span; the preset decides its inner structure
    const mk = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; };
    const ovK = (w) => w.k && !w.b && !w.num && (w.kfx === "sweep" || w.kfx === "ink"), fadeK = (w) => w.k && !w.b && !w.num && (w.kfx === "underline" || w.kfx === "settle");
    chunks.forEach((c, i) => { c.i = i; c.s = c.ws[0].s; c.next = chunks[i + 1] ? chunks[i + 1].ws[0].s : tm.total + 0.2;
      const d = mk("div", "c2l"); c.ws.forEach((w, j) => { if (j) d.appendChild(document.createTextNode(" "));
        let el = mk("span", "w" + (w.k ? " k" : "") + (w.b ? " b" : "") + (w.k && !ovK(w) && !fadeK(w) ? " kc" : ""));
        if (w.num && (w.nfx === "roll" || w.nfx === "drop" || w.nfx === "tick")) { el.style.webkitTextStroke = "0"; el.style.textShadow = "none";   // digits built from per-character cells
          w.cells = []; for (const ch of w.d) { if (/\d/.test(ch) && w.nfx === "roll") { const col = mk("span", "dg"); const inner = mk("span"); inner.style.display = "block";
              for (let k = 0; k <= 9; k++) inner.appendChild(mk("span", "ch", String(k))); col.appendChild(inner); el.appendChild(col); w.cells.push({ inner, target: +ch }); }
            else if (/\d/.test(ch) && w.nfx === "tick") { const c1 = mk("span", "ch fl", ch); el.appendChild(c1); w.cells.push({ el: c1, flap: +ch }); }
            else { const c1 = mk("span", "ch", ch); el.appendChild(c1); w.cells.push({ el: c1 }); } } }
        else if (w.b && w.bfx === "letters" || (w.lfx === "cascade" && !w.k)) { w.chars = [...w.d].map((ch) => { const c1 = mk("span", "ch", ch); el.appendChild(c1); return c1; }); el.style.webkitTextStroke = "0"; el.style.textShadow = "none"; }
        else el.textContent = w.d;
        if (ovK(w)) { el.classList.add("sw"); const ov = mk("span", "ov", w.d); el.appendChild(ov); w.ov = ov; }
        if (w.k && !w.b && !w.num && w.kfx === "underline") { el.classList.add("ul"); const ln = mk("span", "ln"); el.appendChild(ln); w.ln = ln; }
        if ((w.lfx === "mask" && !w.b) || (w.b && w.bfx === "wipe")) { const m = mk("span", "mk"); m.appendChild(el); d.appendChild(m); } else d.appendChild(el);
        w.el = el; });
      host.appendChild(d); c.el = d; });
    // "stack": the phrase right before a hero word (same sentence) stays on screen, smaller, above it
    chunks.forEach((c, i) => { const b = chunks[i + 1]; if (b && b.ws.length === 1 && b.ws[0].b && b.ws[0].bfx === "stack" && b.sent === c.sent && b.s - c.ws[c.ws.length - 1].e < 0.9) { c.stackOn = b; b.stackUnder = c; } });
    chunks.forEach((c) => { c.z = (c.stackOn ? c.stackOn.next : c.next) - 0.08; if (opt.maxHold) c.z = Math.min(c.z, Math.max(...c.ws.map((w) => w.e)) + opt.maxHold); });   // opt.maxHold: a finished phrase leaves after that many seconds of silence
    // over the brand sting the logo already says the name: those words are not repeated, and the rest of the brand line sits under the logo
    const BS = window.XR_STING; if (BS) for (const c of chunks) { if (c.s < BS.at - 0.3 || c.s > BS.at + BS.dur) continue; const S = tm.sentences.find((x) => x.i === c.sent); if (!S || !/stories\W*x\W*ray/i.test(S.text || S.words.map((w) => w.w).join(" "))) continue;
      const nm = S.words.find((w) => /x\W*ray/i.test(w.w)); c.brand = nm && c.s <= nm.s + 0.01 ? "hide" : "under"; }
    // opt.cuts: a phrase that would fade over a cut leaves just before it (reviewer 24/12: old words flashed on the next face)
    if (opt.cuts) chunks.forEach((c) => { const l = c.ws[c.ws.length - 1].s; for (const k of opt.cuts) if (k > l + 0.2 && k < c.z + 0.05) { c.z = k - 0.02; break; } });
    const place = (el, pos, ht) => { el.style.top = (pos === "bottom" ? 1470 - ht : typeof pos === "number" ? pos : 300) + "px"; };
    L.CHUNKS = chunks;
    L.life((t) => {
      if (window.XR_REAL_T != null) t = window.XR_REAL_T;
      if (window.XR_CLEAN) { host.style.opacity = 0; return; }
      let pos = opt.pos ? opt.pos(t) : "bottom";
      for (const c of chunks) { const z = c.z, vis = t >= c.s - 0.1 && t < z;
        if (!vis || c.brand === "hide") { c.el.style.opacity = 0; continue; }
        if (opt.lockPos && opt.pos) pos = opt.pos(c.s + 0.02); if (c.brand === "under") pos = "bottom";   // a phrase never changes side, not even while it fades over a cut
        const ht = c.el.offsetHeight || 90; let top = pos === "bottom" ? 1470 - ht : typeof pos === "number" ? pos : 300, sc = 1;
        if (c.stackOn && t >= c.stackOn.s - 0.1) { const b = c.stackOn, bh = b.el.offsetHeight || 120, k = eo((t - (b.s - 0.1)) / 0.3); sc = 1 - 0.2 * k;   // move up/shrink to make room
          if (pos === "bottom") top = (1470 - ht) * (1 - k) + (1470 - bh - ht * 0.8 - 2) * k; }
        if (c.stackUnder) { const u = c.stackUnder, uh = (u.el.offsetHeight || 90) * 0.8; top = pos === "bottom" ? 1470 - ht : top + uh + 4; }
        c.el.style.top = top.toFixed(1) + "px";
        const out = t >= z - 0.1 ? cl((z - t) / 0.1) : 1, o1 = 1 - out; let ctf = "", cfl = "none";
        if (look.exit === "up") ctf = `translateY(${(-10 * o1).toFixed(1)}px)`;
        if (look.exit === "left") ctf = `translateX(${(-24 * o1).toFixed(1)}px)`;
        if (look.exit === "blur" && o1 > 0.01) cfl = `blur(${(7 * o1).toFixed(2)}px)`;
        if (opt.centerBuild !== false) {   // keep the visible words centred while the line builds (owner 20/12: "siempre centrado")
          const fs = parseFloat(getComputedStyle(c.el).fontSize) || 76, oneLine = (c.el.offsetHeight || 0) < fs * 1.75;
          if (oneLine) { let hid = 0; for (const w of c.ws) { const k = eo(cl((t - (w.s - 0.08)) / 0.25)); hid += ((w.el.offsetWidth || 0) + fs * 0.27) * (1 - k); }
            if (hid > 0.5) ctf += ` translateX(${(hid / 2).toFixed(1)}px)`; } }
        if (sc !== 1) ctf += ` scale(${sc.toFixed(4)})`;
        c.el.style.transformOrigin = "50% 0%";
        c.el.style.opacity = (out * (c.stackOn && t >= c.stackOn.s ? 1 - 0.3 * eo((t - c.stackOn.s) / 0.3) : 1)).toFixed(3); c.el.style.transform = ctf || "none"; c.el.style.filter = cfl;
        const bigOn = c.ws.find((w) => w.b && w.bfx === "slam" && t >= w.s - 0.06 && t < w.s + 0.5);
        const dir = c.i % 2 ? -1 : 1;
        for (const w of c.ws) { const a = t - (w.s - 0.08), el = w.el; let tf = "none", op = 1, bl = 0;
          // ordinary entrance
          if (w.lfx === "rise") { const k = eo(a / 0.26); tf = `translateY(${(16 * (1 - k)).toFixed(1)}px)`; op = cl(a / 0.16); bl = 4 * (1 - k); }
          if (w.lfx === "mask") { const k = eo(a / 0.32); tf = `translateY(${(105 * (1 - k)).toFixed(1)}%)`; op = a > -0.02 ? 1 : 0; }
          if (w.lfx === "scale") { const k = eo(a / 0.3); tf = `scale(${(1.18 - 0.18 * k).toFixed(4)})`; op = cl(a / 0.18); }
          if (w.lfx === "focus") { const k = eo(a / 0.34); op = cl(a / 0.2); bl = 9 * (1 - k); }
          if (w.lfx === "slide") { const k = eo(a / 0.3); tf = `translateX(${(34 * dir * (1 - k)).toFixed(1)}px)`; op = cl(a / 0.18); }
          if (w.lfx === "split") { const k = eo(a / 0.34); op = cl(a / 0.18); if (!w.k) el.style.letterSpacing = (0.32 * (1 - k) - 0.016).toFixed(3) + "em"; }
          if (w.lfx === "drop") { const k = eo(a / 0.28); tf = `translateY(${(-20 * (1 - k)).toFixed(1)}px)`; op = cl(a / 0.16); }
          if (w.lfx === "cascade" && !w.chars) { const k = eo(a / 0.26); tf = `translateY(${(14 * (1 - k)).toFixed(1)}px)`; op = cl(a / 0.16); }
          if (w.lfx === "cascade" && w.chars) { op = a > -0.02 ? 1 : 0; w.chars.forEach((ch, q) => { const kk = eo((a - q * 0.028) / 0.2); ch.style.opacity = cl((a - q * 0.028) / 0.12).toFixed(3); ch.style.transform = `translateY(${(14 * (1 - kk)).toFixed(1)}px)`; }); }
          // celeste key words
          if (w.k && !w.b && !w.num) { const q = ex((a - 0.02) / 0.5);
            if (w.kfx === "sweep" && w.ov) { const sq = eo((a - 0.06) / 0.35); w.ov.style.clipPath = `inset(0 ${(100 * (1 - sq)).toFixed(1)}% 0 0)`; }
            if (w.kfx === "ink" && w.ov) { const sq = eo((a - 0.05) / 0.38); w.ov.style.clipPath = `inset(${(100 * (1 - sq)).toFixed(1)}% 0 0 0)`; }
            if (w.kfx === "tracking") el.style.letterSpacing = (0.25 * (1 - q) - 0.02).toFixed(3) + "em";
            if (w.kfx === "lift") { tf = `translateY(${(-6 * Math.sin(Math.PI * cl(a / 0.45))).toFixed(1)}px)`; }
            if (w.kfx === "pop") { tf = `scale(${(0.88 + 0.12 * q).toFixed(4)})`; op = cl(q * 2); }
            if (w.kfx === "underline" && w.ln) { const sq = eo((a - 0.1) / 0.32); w.ln.style.transform = `scaleX(${sq.toFixed(4)})`; el.style.color = mix(eo((a - 0.04) / 0.3)); }
            if (w.kfx === "settle") { const sq = eo(a / 0.42); tf = `scale(${(1.22 - 0.22 * sq).toFixed(4)})`; op = cl(a / 0.14); el.style.color = mix(eo((a - 0.1) / 0.3)); }
            if (w.kfx === "flip") { const sq = eb(a / 0.36); tf = `perspective(500px) rotateX(${(-75 * (1 - sq)).toFixed(2)}deg)`; op = cl(a / 0.14); } }
          // the hero word
          if (w.b && !w.num) { const q = ex((a - 0.02) / 0.6);
            if (w.bfx === "grow") { tf = `scale(${(0.72 + 0.28 * q).toFixed(4)})`; op = cl(q * 2.2); bl = 8 * (1 - q); el.style.letterSpacing = (0.1 * (1 - q) - 0.03).toFixed(3) + "em"; }
            if (w.bfx === "stack") { const k = eb(a / 0.42); tf = `translateY(${(30 * (1 - k)).toFixed(1)}px) scale(${(0.9 + 0.1 * k).toFixed(4)})`; op = cl(a / 0.16); }
            if (w.bfx === "slam") { const k = ex((a - 0.02) / 0.4); tf = `scale(${(1.7 - 0.7 * k).toFixed(4)})`; op = cl(a / 0.1); bl = 10 * (1 - k); }
            if (w.bfx === "wipe") { const k = eo(a / 0.42); tf = `translateY(${(70 * (1 - k)).toFixed(1)}%)`; op = a > -0.02 ? 1 : 0; el.style.letterSpacing = (0.06 * (1 - k) - 0.03).toFixed(3) + "em"; }
            if (w.bfx === "zoomblur") { const k = ex(a / 0.5); tf = `scale(${(1.38 - 0.38 * k).toFixed(4)})`; op = cl(a / 0.14); bl = 14 * (1 - k); }
            if (w.bfx === "letters" && w.chars) { op = a > -0.02 ? 1 : 0; w.chars.forEach((ch, q2) => { const kk = ex((a - q2 * 0.045) / 0.4); ch.style.opacity = cl((a - q2 * 0.045) / 0.12).toFixed(3); ch.style.transform = `translateY(${(-60 * (1 - kk)).toFixed(1)}px)`; }); } }
          // numbers
          if (w.num) { const big2 = w.b; if (big2 && !el.style.fontSize) el.style.fontSize = "1.45em";
            if (w.nfx === "roll" && w.cells) { op = cl(a / 0.12); let di = 0; w.cells.forEach((cc) => { if (cc.inner) { const k = eo((a - di * 0.08) / 0.7); cc.inner.style.transform = `translateY(${(-cc.target * 1.1 * k).toFixed(3)}em)`; di++; } else cc.el.style.opacity = cl((a - 0.3) / 0.2).toFixed(3); }); }
            if (w.nfx === "drop" && w.cells) { op = 1; w.cells.forEach((cc, q2) => { const kk = ex((a - q2 * 0.07) / 0.4), e2 = cc.el; e2.style.opacity = cl((a - q2 * 0.07) / 0.1).toFixed(3); e2.style.transform = `translateY(${(-50 * (1 - kk)).toFixed(1)}px)`; }); }
            if (w.nfx === "tick" && w.cells) { op = cl(a / 0.1); let di = 0; w.cells.forEach((cc) => { if (cc.flap == null) { cc.el.style.opacity = cl((a - 0.35) / 0.15).toFixed(3); return; }
                const flips = 4, per = 0.085, a2 = a - di * 0.06, n = Math.min(flips, Math.floor(Math.max(0, a2) / per)), ph = n >= flips ? 1 : cl((a2 - n * per) / per);
                const dv = (cc.flap - (flips - n) + 20) % 10; if (cc.el.textContent !== String(dv)) cc.el.textContent = String(dv);
                cc.el.style.transform = `perspective(400px) rotateX(${(-80 * (1 - eo(ph))).toFixed(2)}deg)`; cc.el.style.opacity = a2 > -0.02 ? "1" : "0"; di++; }); }
            if (w.nfx === "count" || w.nfx === "growcount") { op = cl(a / 0.12); const m = w.d.match(/^([^\d]*)([\d,]+)(.*)$/); if (m) { const n = +m[2].replace(/,/g, ""), k = eo(a / (n > 100 ? 0.9 : 0.6)); el.firstChild.nodeValue = m[1] + Math.round(n * k).toLocaleString("en-US") + m[3]; }
              tf = w.nfx === "count" ? `scale(${(0.9 + 0.1 * eo(a / 0.4)).toFixed(4)})` : `scale(${(0.62 + 0.38 * eb(a / 0.8)).toFixed(4)})`; } }
          if (bigOn && !w.b) op *= 0.55;   // while a hero word slams in, the rest of the line steps back
          el.style.opacity = op.toFixed(3); el.style.transform = tf; el.style.filter = bl > 0.05 ? `blur(${bl.toFixed(2)}px)` : "none"; } }
    });
  };
  L.captions = (opt = {}) => {
    const tm = window.TIMING_FULL; if (!tm) return;
    const el = document.getElementById("subs"); if (!el) return;
    const chunks = [];
    for (const s of tm.sentences) { let cur = [];
      const flush = () => { if (cur.length) { chunks.push({ s: cur[0].s, e: cur[cur.length - 1].e, words: cur.map((w) => w.w) }); cur = []; } };
      const sp = s.speaker || "narrator";
      for (const w of s.words) { if (cur.length && (cur.map((x) => x.w).join(" ") + " " + w.w).replace(/[.,!?…]/g, "").length > 12) flush(); cur.push(w); if (cur.length >= 3 || /[,.!?]$/.test(w.w)) flush(); }
      for (let k = chunks.length - 1; k >= 0 && chunks[k].sp == null; k--) chunks[k].sp = sp;
      flush(); }
    for (let i = 0; i < chunks.length - 1; i++) if (chunks[i + 1].s - chunks[i].e < 0.4) chunks[i].e = chunks[i + 1].s;
    const shots = window.SHOTS || [];
    for (const c of chunks) { const cut = shots.find((sh) => sh.start > c.e - 0.4 && sh.start < c.e && sh.start > c.s + 0.25); if (cut) c.e = cut.start; }
    const last = chunks[chunks.length - 1]; if (last) last.e = Math.max(last.e, tm.total + 0.1);
    L.CHUNKS = chunks;
    const capY = opt.capY || (() => 1290);
    L.life((t) => {
      if (window.XR_REAL_T != null) t = window.XR_REAL_T;   // a scene authored on another clock (time warp) still subtitles on the real voice
      if (window.XR_CLEAN) { el.style.opacity = 0; return; }
      const ch = chunks.find((c) => t >= c.s - 0.03 && t < c.e - 0.03) || (chunks.length && t < chunks[0].s ? chunks[0] : null);
      if (!ch) { el.style.opacity = 0; return; }
      const txt = ch.words.join(" ").replace(/\.\.\.$/, "…");
      if (el.textContent !== txt) el.textContent = txt;
      const k = Math.min(1, Math.max(0, (t - ch.s + 0.03) / 0.1));
      if (opt.colors) el.style.color = opt.colors[ch.sp] || opt.colors.narrator || "";   // one caption colour per speaker (owner 29/11/2026)
      el.style.opacity = 1;   // always fully opaque (reviewer 22/11: faded subtitles read as ghosted)
      el.style.top = capY(t) + "px";
      el.style.transform = `scale(${(0.94 + 0.06 * k).toFixed(3)})`;
    });
  };

  // ---------- GFX: designer-grade on-screen graphics (owner 20/12/2026: "que nada delate plantilla de IA… ultra perfecto… identidad de canal") ----------
  // Broadcast / documentary language: no neon-outlined pills, no glow boxes, no bouncing pop-ins, no centered-everything.
  // Hierarchy: figure (Space Grotesk 700) + unit/label (Space Grotesk 500) + kicker/source (IBM Plex Mono, tracked caps).
  // Channel signature on every graphic: the X-Ray Mint rule ending in the logo's red dot. Callouts point at the real object.
  // Text is measured after the fonts load, so wipes and panels always fit the real text (nothing gets clipped).
  const G = (L.gfx = {});
  G.INK = "#0b1426"; G.PAPER = "#F5F6F2"; G.MUTED = "#B4BFCC"; G.MINT = "#86E8DB"; G.RED = "#ff3434"; G.AMBER = "#ffb84d";
  { const st = document.createElement("style"); st.textContent = `@font-face{font-family:"GSG";src:url("assets/fonts/SpaceGrotesk-700.ttf");font-weight:700}@font-face{font-family:"GSM";src:url("assets/fonts/SpaceGrotesk-500.ttf");font-weight:500}@font-face{font-family:"GPX";src:url("assets/fonts/IBMPlexMono-Bold.woff2")}`; document.head.appendChild(st); }
  const eo = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
  G.defs = () => `<filter id="gfxDrop" x="-20%" y="-40%" width="140%" height="190%"><feDropShadow dx="0" dy="3" stdDeviation="2.5" flood-color="#02060c" flood-opacity=".8" result="a"/><feDropShadow in="SourceGraphic" dx="0" dy="6" stdDeviation="14" flood-color="#02060c" flood-opacity=".55" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="a"/></feMerge></filter>`;
  { const _d = L.defs; L.defs = () => _d().replace("</defs>", G.defs() + "</defs>"); }
  const T = (x, y, txt, o) => `<text x="${x}" y="${y}" text-anchor="${o.anchor || "start"}" font-family="${o.f || "GSG"}" font-weight="${o.w || 700}" font-size="${o.s}" fill="${o.c || G.PAPER}" letter-spacing="${o.ls ?? 0}" ${o.id ? `id="${o.id}"` : ""} ${o.panel ? "" : 'filter="url(#gfxDrop)"'}>${txt}</text>`;
  // signature: mint rule + the logo's red dot
  const sig = (id, x, y, a) => `<g id="${id}-sig" transform="translate(${a === "end" ? x - 92 : a === "middle" ? x - 46 : x} ${y})"><rect id="${id}-rule" width="0" height="6" fill="${G.MINT}"/><circle id="${id}-rd" cx="86" cy="3" r="0" fill="${G.RED}"/></g>`;
  // every graphic: <g id> > [panel] + clip(wipe) > content(#id-c); G.life measures #id-c once the fonts are loaded
  const wrap = (id, kind, o, inner, extra = "") => { G._reg[id] = Object.assign({ kind }, o);
    return `<g id="${id}" opacity="0">${o.panel ? `<rect id="${id}-pn" x="0" y="0" width="0" height="0" rx="6" fill="${G.INK}" opacity="${o.panelOp ?? 0.9}"/>` : ""}${extra}
      <clipPath id="${id}-cp"><rect id="${id}-cr" x="-2000" y="-2000" width="0" height="0"/></clipPath><g clip-path="url(#${id}-cp)"><g id="${id}-c">${inner}</g></g></g>`; };
  G._reg = {};
  // CALLOUT: ring+red dot on the object, hairline leader with one elbow, kicker + label. o: x,y (object), tx,ty (label baseline), kicker, text, s
  G.callout = (id, o) => { const s = o.s || 54, right = o.tx >= o.x, a = right ? "start" : "end", ex = o.tx + (right ? -20 : 20), ly = o.ty - s * 0.36;
    const len = Math.hypot(ex - o.x, ly - o.y) + Math.abs(o.tx - ex) + 10;
    return wrap(id, "callout", { len, from: right ? "left" : "right", panel: o.panel, pad: 30 },
      (o.kicker ? T(o.tx, o.ty - s * 1.02, o.kicker, { f: "GPX", s: 30, c: G.MINT, ls: 4, anchor: a, panel: o.panel }) : "") + T(o.tx, o.ty, o.text, { s, anchor: a, panel: o.panel }),
      `<path id="${id}-ln" d="M${o.x} ${o.y} L${ex} ${ly} L${o.tx + (right ? -6 : 6)} ${ly}" fill="none" stroke="${G.PAPER}" stroke-width="3" stroke-linecap="round" stroke-dasharray="${len.toFixed(0)}" stroke-dashoffset="${len.toFixed(0)}" filter="url(#gfxDrop)"/>
       <circle id="${id}-ring" cx="${o.x}" cy="${o.y}" r="0" fill="none" stroke="${G.PAPER}" stroke-width="3" filter="url(#gfxDrop)"/><circle id="${id}-dot" cx="${o.x}" cy="${o.y}" r="0" fill="${G.RED}"/>`); };
  // STAT: signature rule, big figure + unit on one baseline, label, source. o: x,y (figure baseline), value, unit, label, source, s, anchor, panel
  G.stat = (id, o) => { const s = o.s || 160, a = o.anchor || "start";
    return wrap(id, "stat", { from: a === "end" ? "right" : "left", panel: o.panel, pad: 40, a, x: o.x },
      `<text x="${o.x}" y="${o.y}" text-anchor="${a}" ${o.panel ? "" : 'filter="url(#gfxDrop)"'}><tspan id="${id}-v" font-family="GSG" font-weight="700" font-size="${s}" fill="${G.PAPER}" letter-spacing="-3">${o.value}</tspan>${o.unit ? `<tspan font-family="GSM" font-weight="500" font-size="${Math.round(s * 0.34)}" fill="${o.uc || G.MINT}" dx="14" letter-spacing="0">${o.unit}</tspan>` : ""}</text>` +
      (o.label ? T(o.x, o.y + 62, o.label, { f: "GSM", w: 500, s: 48, anchor: a, panel: o.panel }) : "") +
      (o.source ? T(o.x, o.y + (o.label ? 112 : 60), o.source, { f: "GPX", s: 27, c: G.MUTED, ls: 3, anchor: a, panel: o.panel }) : ""),
      sig(id, o.x, o.y - s * 0.86 - 24, a)); };
  // TAG: lower-third kicker on a flat ink bar with a mint edge (or o.c for a compared value). o: x,y (baseline), text, s, anchor
  G.tag = (id, o) => { const s = o.s || 44;
    return wrap(id, "tag", { from: "left", panel: true, panelOp: 0.92, pad: 26, padL: 40, edge: o.c || G.MINT },
      T(o.x, o.y, o.text, { s, anchor: o.anchor || "start", panel: true, ls: 0.5 })); };
  // BARS: flat horizontal bars, hairline tracks, label above, value riding the bar end, source below. o: x,y,w,gap,bh,items[{label,v,text,c}],src,panel
  G.bars = (id, o) => { const w = o.w || 760, gap = o.gap || 150, bh = o.bh || 42; let s = "";
    o.items.forEach((it, i) => { const y = o.y + i * gap;
      s += T(o.x, y - 20, it.label, { f: "GSM", w: 500, s: 42, panel: o.panel }) + `<rect x="${o.x}" y="${y}" width="${w}" height="${bh}" fill="#ffffff" opacity=".12"/>` +
        `<rect id="${id}-b${i}" x="${o.x}" y="${y}" width="0" data-w="${(w * it.v).toFixed(1)}" height="${bh}" fill="${it.c || G.MINT}"/>` +
        `<text id="${id}-t${i}" x="${o.x}" y="${y + bh - 7}" dx="16" font-family="GSG" font-weight="700" font-size="48" fill="${it.c || G.MINT}" opacity="0">${it.text}</text>`; });
    if (o.src) s += T(o.x, o.y + gap * (o.items.length - 1) + bh + 58, o.src, { f: "GPX", s: 27, c: G.MUTED, ls: 3, panel: o.panel });
    return wrap(id, "bars", { from: "left", panel: o.panel, pad: 44, n: o.items.length, x: o.x, w }, s, sig(id, o.x, o.y - 120, "start")); };
  // BRACKETS: viewfinder corners around an object (replaces glowing rectangles and rings). o: x,y,w,h,k
  G.brackets = (id, o) => { const k = o.k || 36, { x, y, w, h } = o; G._reg[id] = { kind: "brackets", cx: x + w / 2, cy: y + h / 2 };
    return `<g id="${id}" opacity="0"><g id="${id}-in" stroke="${G.PAPER}" stroke-width="4" fill="none" stroke-linecap="square" filter="url(#gfxDrop)">
      <path d="M${x} ${y + k} V${y} H${x + k}"/><path d="M${x + w - k} ${y} H${x + w} V${y + k}"/><path d="M${x + w} ${y + h - k} V${y + h} H${x + w - k}"/><path d="M${x + k} ${y + h} H${x} V${y + h - k}"/></g>
      <circle cx="${x + w}" cy="${y}" r="7" fill="${G.RED}"/></g>`; };
  // LIFE: reveal from t0 (0.45 s, ease-out, no overshoot); optional exit at t1 (0.2 s). Measures the real text once fonts are ready.
  G.life = (id, t, t0, t1 = null, o = {}) => { const r = G._reg[id]; if (!r) return; const el = document.getElementById(id); if (!el) return;
    const u = (t - t0) / (o.dur || 0.45), out = t1 == null ? 1 : 1 - Math.min(1, Math.max(0, (t - t1) / 0.2));
    L.attr(id, "opacity", (t < t0 - 0.01 ? 0 : out).toFixed(3));
    if (r.kind === "brackets") { const k = 1 + 0.1 * (1 - eo(u)); L.attr(`${id}-in`, "transform", `translate(${r.cx} ${r.cy}) scale(${k.toFixed(4)}) translate(${-r.cx} ${-r.cy})`); return; }
    if (!document.fonts || document.fonts.status === "loaded") { const c = document.getElementById(`${id}-c`); if (c) { const bx = c.getBBox(); if (bx.width > 0) {   // re-measured every frame (counters grow): keep the widest box
      let nb = { x: bx.x - 8, y: bx.y - 12, w: bx.width + 16, h: bx.height + 24 }; if (r.kind === "bars") nb.w = Math.max(nb.w, r.w + 190);
      if (r.bb) { const x0 = Math.min(r.bb.x, nb.x), x1 = Math.max(r.bb.x + r.bb.w, nb.x + nb.w), y0 = Math.min(r.bb.y, nb.y), y1 = Math.max(r.bb.y + r.bb.h, nb.y + nb.h); nb = { x: x0, y: y0, w: x1 - x0, h: y1 - y0 }; }
      r.bb = nb; } } }
    const bb = r.bb; if (!bb) return;
    const k = eo(r.kind === "callout" ? (u - 0.4) / 0.6 : u), cr = document.getElementById(`${id}-cr`);
    cr.setAttribute("y", bb.y); cr.setAttribute("height", bb.h); cr.setAttribute("width", (bb.w * k).toFixed(1)); cr.setAttribute("x", (r.from === "right" ? bb.x + bb.w * (1 - k) : bb.x).toFixed(1));
    if (r.panel) { const p = r.pad, pl = r.padL || p, pn = document.getElementById(`${id}-pn`), kp = eo(u / 0.8);
      pn.setAttribute("x", (bb.x - pl).toFixed(1)); pn.setAttribute("y", (bb.y - p * 0.6).toFixed(1)); pn.setAttribute("height", (bb.h + p * 1.2).toFixed(1)); pn.setAttribute("width", ((bb.w + pl + p) * kp).toFixed(1));
      if (r.edge && !document.getElementById(`${id}-edge`)) pn.insertAdjacentHTML("afterend", `<rect id="${id}-edge" width="8" fill="${r.edge}"/>`);
      if (r.edge) { const e = document.getElementById(`${id}-edge`); e.setAttribute("x", bb.x - pl); e.setAttribute("y", bb.y - p * 0.6); e.setAttribute("height", ((bb.h + p * 1.2) * eo(u / 0.3)).toFixed(1)); } }
    const ru = document.getElementById(`${id}-rule`); if (ru) { ru.setAttribute("width", (72 * eo(u / 0.5)).toFixed(1)); L.attr(`${id}-rd`, "r", (7 * eo((u - 0.35) / 0.3)).toFixed(2)); }
    if (r.kind === "callout") { L.attr(`${id}-ln`, "stroke-dashoffset", (r.len * (1 - eo(u / 0.5))).toFixed(1)); L.attr(`${id}-ring`, "r", (16 * eo(u / 0.3)).toFixed(2)); L.attr(`${id}-dot`, "r", (7 * eo((u - 0.1) / 0.3)).toFixed(2)); }
    if (r.kind === "bars") for (let i = 0; i < r.n; i++) { const b = document.getElementById(`${id}-b${i}`), kk = eo((t - t0 - 0.2 - i * (o.stagger ?? 0.35)) / 0.6); const Wd = +b.dataset.w * kk;
      b.setAttribute("width", Wd.toFixed(1)); L.attr(`${id}-t${i}`, "x", (r.x + Wd).toFixed(1)); L.attr(`${id}-t${i}`, "opacity", Math.min(1, Math.max(0, kk * 3 - 2)).toFixed(2)); }
  };
  L.CAP_CSS = `#subs{position:absolute;left:90px;width:900px;top:1290px;z-index:32;text-align:center;font-family:"Archivo Black",sans-serif;font-size:72px;line-height:1.1;color:#fff;
    -webkit-text-stroke:9px #000;paint-order:stroke fill;text-shadow:0 6px 0 rgba(0,0,0,.55),0 0 18px rgba(0,0,0,.35);letter-spacing:.5px;white-space:nowrap}`;
})();
