// LF001 Space Without a Suit — long-form (16:9) scene engine on top of HyperFrames.
// Every visual is a pure function of timeline time t. Scenes are anchored to narration sentences, so a
// re-recorded chapter re-times the picture automatically. viewBox 1920x1080, rendered at 2560x1440.
(function () {
  const L = (window.LF = {});
  const W = 1920, H = 1080;
  L.W = W; L.H = H;
  const TM = window.LF_TIMING; // {chapters:[{start, sentences:[{start,end,words:[{s,e}]}]}], total}
  L.T = (c, s, off = 0) => TM.chapters[c - 1].sentences[s - 1].start + off;
  L.TE = (c, s) => TM.chapters[c - 1].sentences[s - 1].end;
  L.Wd = (c, s, w) => { const ws = TM.chapters[c - 1].sentences[s - 1].words; return ws[Math.min(w, ws.length - 1)].s; };
  L.CH = (c) => TM.chapters[c - 1].start;
  L.TOTAL = TM.total;

  // ---------- math ----------
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
  const lin = (a, b, x) => clamp((x - a) / (b - a));
  const lerp = (a, b, k) => a + (b - a) * k;
  const eio = (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
  const eo = (k) => 1 - Math.pow(1 - k, 3);
  const back = (k) => { const c1 = 2.2, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
  const rand = (seed) => { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
  Object.assign(L, { clamp, sm, lin, lerp, eio, eo, back, rand });
  const $ = (id) => document.getElementById(id);
  L.$ = $;
  L.set = (id, k, v) => { const e = $(id); if (e) e.setAttribute(k, v); };
  L.tf = (id, v) => { const e = $(id); if (e) e.setAttribute("transform", v); };
  L.op = (id, v) => { const e = $(id); if (e) e.setAttribute("opacity", (+v).toFixed(3)); };
  L.txt = (id, v) => { const e = $(id); if (e && e.textContent !== String(v)) e.textContent = v; };
  // pop-in: scale with overshoot from time `at` (local), fade
  L.pop = (id, lt, at, d = 0.35, from = 0.3) => { const k = clamp((lt - at) / d); L.tf(id, `scale(${(from + (1 - from) * back(k)).toFixed(3)})`); L.op(id, clamp(k * 2.5)); };
  L.fadeIn = (id, lt, at, d = 0.4) => L.op(id, sm(at, at + d, lt));
  L.fadeInOut = (id, lt, a, b, d = 0.4) => L.op(id, sm(a, a + d, lt) * (1 - sm(b - d, b, lt)));

  // ---------- registry ----------
  L.scenes = [];
  // at: [chapter, sentence, offsetSec] or global seconds. cam: [[scale, cx, cy], [scale, cx, cy]] (look-at points), ease
  L.scene = (at, opt, build) => L.scenes.push({ at, opt: opt || {}, build });
  L.lives = [];
  L.life = (fn) => L.lives.push(fn);

  L.mount = () => {
    const root = $("root");
    const sc = L.scenes.map((s) => ({ ...s, start: Array.isArray(s.at) ? L.T(s.at[0], s.at[1], s.at[2] || 0) : s.at }));
    sc.sort((a, b) => a.start - b.start);
    sc.forEach((s, i) => { s.end = i + 1 < sc.length ? sc[i + 1].start : L.TOTAL; s.id = `k${i + 1}`; });
    L.mounted = sc;
    let html = "";
    for (const s of sc) {
      const r = s.build(s.id, s.end - s.start);
      s.upd = r.upd || (() => {});
      html += `<div id="${s.id}" class="clip scene" data-start="${s.start.toFixed(3)}" data-duration="${(s.end - s.start).toFixed(3)}" data-track-index="0">
        <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid slice"><g id="${s.id}cam">${r.svg}</g>${r.over || ""}</svg></div>`;
    }
    root.insertAdjacentHTML("afterbegin", html);
    // headline texts ride above the camera move so a push-in never crops them (opt.textInCam keeps them in the shot)
    for (const s of sc) { if (s.opt.textInCam) continue; const cam = $(`${s.id}cam`); if (!cam) continue;
      const svg = cam.ownerSVGElement; [...cam.querySelectorAll("g[data-big]")].forEach((g) => {
        const tr = []; for (let p = g.parentNode; p && p !== cam; p = p.parentNode) { const a = p.getAttribute && p.getAttribute("transform"); if (a) tr.unshift(a); }
        if (tr.length) { const w = document.createElementNS("http://www.w3.org/2000/svg", "g"); w.setAttribute("transform", tr.join(" ")); svg.appendChild(w); w.appendChild(g); } else svg.appendChild(g); }); }
    for (const s of sc) if (s.init) s.init();
  };

  L.tick = (t) => {
    for (const s of L.mounted) {
      const on = t >= s.start - 1e-4 && t < s.end;
      const el = $(s.id);
      if (el) el.style.visibility = on ? "visible" : "hidden";
      if (!on) continue;
      const lt = t - s.start, d = s.end - s.start;
      const cam = s.opt.cam;
      if (cam) {
        const k = (s.opt.ease || eio)(clamp(lt / Math.max(0.01, d)));
        const sc = lerp(cam[0][0], cam[1][0], k), cx = lerp(cam[0][1], cam[1][1], k), cy = lerp(cam[0][2], cam[1][2], k);
        let sx = 0, sy = 0;
        if (s.opt.shake) { const [a0, a1, amp] = s.opt.shake; const e = sm(a0, a0 + 0.05, lt) * (1 - sm(a1 - 0.3, a1, lt)); sx = Math.sin(lt * 53) * amp * e; sy = Math.cos(lt * 47) * amp * e; }
        L.tf(`${s.id}cam`, `translate(${(W / 2 + sx).toFixed(2)} ${(H / 2 + sy).toFixed(2)}) scale(${sc.toFixed(4)}) translate(${(-cx).toFixed(2)} ${(-cy).toFixed(2)})`);
      }
      s.upd(lt, d, t);
    }
    for (const f of L.lives) f(t);
  };

  // ---------- drawing kit ----------
  const OL = "#0d0a12";
  L.OL = OL;
  L.stars = (seed, n = 260, w = W, h = H, pad = 200) => {
    const r = rand(seed); let s = "";
    for (let i = 0; i < n; i++) {
      const x = -pad + r() * (w + 2 * pad), y = -pad + r() * (h + 2 * pad), z = r();
      s += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${(0.8 + z * 2.2).toFixed(2)}" fill="${z > 0.92 ? "#bfe9ff" : "#fff"}" opacity="${(0.35 + z * 0.65).toFixed(2)}"/>`;
    }
    return s;
  };
  L.space = (seed, tint = "#0a1030") => `<rect x="-600" y="-400" width="${W + 1200}" height="${H + 800}" fill="url(#gSpace)"/>
    <rect x="-600" y="-400" width="${W + 1200}" height="${H + 800}" fill="${tint}" opacity=".35"/>${L.stars(seed)}`;
  // Earth disc with day side, clouds, atmosphere rim. id prefix for animated clouds.
  L.earth = (id, cx, cy, r) => {
    const rr = rand(cx + cy);
    let land = "", cl = "";
    for (let i = 0; i < 9; i++) { const a = rr() * 6.28, d = rr() * r * 0.8, x = Math.cos(a) * d, y = Math.sin(a) * d, s = r * (0.12 + rr() * 0.22);
      land += `<path d="M${x - s} ${y} C${x - s} ${y - s * 0.8} ${x + s * 0.4} ${y - s} ${x + s} ${y - s * 0.3} C${x + s * 1.2} ${y + s * 0.4} ${x + s * 0.1} ${y + s * 0.9} ${x - s * 0.6} ${y + s * 0.6}Z" fill="#3e9a5a" opacity=".95"/>`; }
    for (let i = 0; i < 14; i++) { const a = rr() * 6.28, d = rr() * r * 0.95, x = Math.cos(a) * d, y = Math.sin(a) * d, s = r * (0.05 + rr() * 0.12);
      cl += `<ellipse cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" rx="${(s * 2.2).toFixed(1)}" ry="${s.toFixed(1)}" fill="#fff" opacity=".8"/>`; }
    return `<g transform="translate(${cx} ${cy})">
      <circle r="${r * 1.06}" fill="url(#gAtmo)"/>
      <clipPath id="${id}clip"><circle r="${r}"/></clipPath>
      <circle r="${r}" fill="#1f5fae"/>
      <g clip-path="url(#${id}clip)"><g id="${id}spin">${land}<g id="${id}cl">${cl}</g></g>
        <circle r="${r}" fill="url(#gNight)"/></g>
      <circle r="${r}" fill="none" stroke="#9fe6ff" stroke-width="${r * 0.02}" opacity=".7"/></g>`;
  };
  L.earthLife = (id, t, sp = 1) => L.tf(`${id}spin`, `translate(${((t * 6 * sp) % 400) - 200} 0)`);
  // Big title text (Anton). cls: white | cyan | red | sun
  const COL = { w: "#ffffff", c: "#22d3ee", r: "#ff4d4d", s: "#ffcf3a", g: "#7dffa6", k: "#0d0a12" };
  L.COL = COL;
  L.big = (id, x, y, str, size = 120, col = "w", anchor = "middle", extra = "") =>
    `<g data-big="1" transform="translate(${x} ${y})"><g id="${id}"><text id="${id}T" text-anchor="${anchor}" font-family="Anton" font-size="${size}" fill="${COL[col] || col}" stroke="${OL}" stroke-width="${size * 0.09}" paint-order="stroke fill" letter-spacing="1" ${extra}>${str}</text></g></g>`;
  L.mono = (id, x, y, str, size = 34, col = "#e8f6ff", anchor = "start") =>
    `<text id="${id}" x="${x}" y="${y}" text-anchor="${anchor}" font-family="PlexMono" font-weight="700" font-size="${size}" fill="${col}" letter-spacing="2">${str}</text>`;
  // archival date stamp (lower-left), typed on
  L.stamp = (id, line1, line2) => `<g id="${id}" transform="translate(120 920)">
      <rect x="-24" y="-64" width="${Math.max(line1.length, (line2 || "").length) * 25 + 48}" height="${line2 ? 120 : 82}" fill="#0d0a12" opacity=".72" rx="6"/>
      <rect x="-24" y="-64" width="8" height="${line2 ? 120 : 82}" fill="#22d3ee"/>
      ${L.mono(id + "a", 0, -10, "", 40, "#ffffff")}${line2 ? L.mono(id + "b", 0, 38, "", 30, "#22d3ee") : ""}</g>`;
  L.stampLife = (id, lt, line1, line2, at = 0.2) => {
    const n1 = Math.floor(clamp((lt - at) / 0.9) * line1.length), n2 = line2 ? Math.floor(clamp((lt - at - 0.9) / 0.8) * line2.length) : 0;
    L.txt(id + "a", line1.slice(0, n1) + (n1 < line1.length && Math.floor(lt * 6) % 2 ? "_" : ""));
    if (line2) L.txt(id + "b", line2.slice(0, n2));
  };
  // dial gauge: value 0..1 maps to -130..130 deg
  L.gauge = (id, cx, cy, r, labels, title, col = "#22d3ee") => {
    let ticks = "";
    for (let i = 0; i <= 20; i++) { const a = (-130 + i * 13) * Math.PI / 180, l = i % 5 ? 0.88 : 0.8;
      ticks += `<line x1="${Math.sin(a) * r * l}" y1="${-Math.cos(a) * r * l}" x2="${Math.sin(a) * r * 0.95}" y2="${-Math.cos(a) * r * 0.95}" stroke="#0d0a12" stroke-width="${i % 5 ? 3 : 6}"/>`; }
    const lab = labels.map((s, i) => { const a = (-130 + i * 260 / (labels.length - 1)) * Math.PI / 180; return `<text x="${Math.sin(a) * r * 0.64}" y="${-Math.cos(a) * r * 0.64 + 12}" text-anchor="middle" font-family="Anton" font-size="${r * 0.17}" fill="#0d0a12">${s}</text>`; }).join("");
    return `<g transform="translate(${cx} ${cy})"><circle r="${r * 1.12}" fill="#2b2f3a" stroke="${OL}" stroke-width="10"/><circle r="${r}" fill="#f4f1e6" stroke="${OL}" stroke-width="6"/>
      <path id="${id}zone" d="" fill="#ff4d4d" opacity=".35"/>${ticks}${lab}
      <text y="${r * 0.8}" text-anchor="middle" font-family="PlexMono" font-weight="700" font-size="${r * 0.09}" fill="#4a4a55">${title}</text>
      <g id="${id}n"><path d="M-10 0 L0 ${-r * 0.86} L10 0 Z" fill="#d92b2b" stroke="${OL}" stroke-width="4"/></g><circle r="${r * 0.09}" fill="#0d0a12"/></g>`;
  };
  L.gaugeSet = (id, v) => L.tf(`${id}n`, `rotate(${(-130 + clamp(v) * 260).toFixed(2)})`);
  // x-ray body (front, standing), center at (0,0) chest; organs ids: lungL lungR heart brain veins
  L.xbody = (id, o = {}) => {
    const c = o.col || "#22d3ee";
    return `<g id="${id}">
      <path d="M0 -330 C-62 -330 -78 -280 -76 -236 C-74 -196 -50 -170 -30 -160 L-32 -132 C-110 -122 -170 -96 -186 -20 L-214 210 C-218 236 -196 246 -186 222 L-150 30 L-140 120 L-140 300 L-118 600 C-116 630 -76 630 -74 600 L-30 300 L30 300 L74 600 C76 630 116 630 118 600 L140 300 L140 120 L150 30 L186 222 C196 246 218 236 214 210 L186 -20 C170 -96 110 -122 32 -132 L30 -160 C50 -170 74 -196 76 -236 C78 -280 62 -330 0 -330Z"
        fill="${c}" fill-opacity=".10" stroke="${c}" stroke-width="5" stroke-opacity=".9"/>
      <g id="${id}brain" transform="translate(0 -262)"><path d="M-48 10 C-60 -30 -30 -58 0 -54 C30 -58 60 -30 48 10 C40 34 -40 34 -48 10Z" fill="${c}" fill-opacity=".35" stroke="${c}" stroke-width="4"/>
        <path d="M0 -50 L0 26 M-30 -30 Q-14 -18 -30 -4 M30 -30 Q14 -18 30 -4" stroke="${c}" stroke-width="3" fill="none" opacity=".8"/></g>
      <path d="M-8 -150 L-8 -96 M8 -150 L8 -96" stroke="${c}" stroke-width="5" opacity=".7"/>
      <g id="${id}lungL" transform="translate(-58 -30)"><path d="M40 -64 C10 -76 -40 -60 -56 0 C-70 54 -56 96 -20 100 C10 102 34 84 40 50Z" fill="${c}" fill-opacity=".28" stroke="${c}" stroke-width="5"/>
        <path d="M30 -50 L10 -10 L-20 20 M10 -10 L-10 50" stroke="${c}" stroke-width="3" fill="none" opacity=".7"/></g>
      <g id="${id}lungR" transform="translate(58 -30)"><path d="M-40 -64 C-10 -76 40 -60 56 0 C70 54 56 96 20 100 C-10 102 -34 84 -40 50Z" fill="${c}" fill-opacity=".28" stroke="${c}" stroke-width="5"/>
        <path d="M-30 -50 L-10 -10 L20 20 M-10 -10 L10 50" stroke="${c}" stroke-width="3" fill="none" opacity=".7"/></g>
      <g id="${id}heart" transform="translate(14 22)"><path d="M0 34 C-40 6 -46 -24 -24 -34 C-10 -40 0 -30 0 -22 C0 -30 10 -40 24 -34 C46 -24 40 6 0 34Z" fill="#ff4d6d" fill-opacity=".7" stroke="#ff8fa3" stroke-width="4"/></g>
      ${o.bones === false ? "" : `<g stroke="${c}" stroke-width="3" opacity=".45" fill="none"><path d="M0 -100 L0 250"/><path d="M-90 -60 Q0 -30 90 -60 M-96 -20 Q0 10 96 -20 M-96 20 Q0 50 96 20 M-90 60 Q0 86 90 60"/><path d="M-110 260 Q0 320 110 260"/></g>`}
    </g>`;
  };
  // generic astronaut / cosmonaut, side-ish, centered at hips. o: suit, visor, flag, puff (0..1 inflation via scale on parts), noHelmet
  L.astro = (id, o = {}) => {
    const s = o.suit || "#eef1f6", sd = o.suitD || "#b9c0cc", v = o.visor || "#1b2a44";
    const helm = o.noHelmet ? "" : `<circle cx="0" cy="-232" r="78" fill="${s}" stroke="${OL}" stroke-width="8"/>
        <path id="${id}visor" d="M-50 -262 C-30 -296 46 -296 60 -250 C66 -214 40 -190 0 -192 C-40 -194 -64 -222 -50 -262Z" fill="${v}" stroke="${OL}" stroke-width="6"/>
        <path d="M-30 -270 C-14 -284 14 -286 30 -276" stroke="#9fd8ff" stroke-width="8" fill="none" opacity=".7" stroke-linecap="round"/>`;
    return `<g id="${id}"><g id="${id}body">
      <g id="${id}armB" transform="translate(-30 -130)"><path d="M0 0 C-30 40 -50 90 -44 140" stroke="${OL}" stroke-width="58" stroke-linecap="round" fill="none"/><path d="M0 0 C-30 40 -50 90 -44 140" stroke="${sd}" stroke-width="42" stroke-linecap="round" fill="none"/><circle id="${id}gloveB" cx="-44" cy="150" r="26" fill="${sd}" stroke="${OL}" stroke-width="7"/></g>
      <g id="${id}legB" transform="translate(-20 40)"><path d="M0 0 C-10 70 -6 130 -14 190" stroke="${OL}" stroke-width="64" stroke-linecap="round" fill="none"/><path d="M0 0 C-10 70 -6 130 -14 190" stroke="${sd}" stroke-width="48" stroke-linecap="round" fill="none"/><rect x="-46" y="180" width="70" height="40" rx="14" fill="#5a6070" stroke="${OL}" stroke-width="7"/></g>
      <rect x="-118" y="-180" width="70" height="170" rx="18" fill="${sd}" stroke="${OL}" stroke-width="8"/>
      <g id="${id}torso"><path d="M-70 -170 C-80 -120 -84 -20 -66 50 L66 50 C84 -20 80 -120 70 -170 C40 -186 -40 -186 -70 -170Z" fill="${s}" stroke="${OL}" stroke-width="8" stroke-linejoin="round"/>
        <rect x="-30" y="-120" width="60" height="44" rx="6" fill="#d9dde5" stroke="${OL}" stroke-width="5"/><circle cx="-14" cy="-98" r="7" fill="#ff4d4d"/><circle cx="8" cy="-98" r="7" fill="#22d3ee"/>
        ${o.flag ? `<g transform="translate(40 -150)">${o.flag}</g>` : ""}</g>
      <g id="${id}legA" transform="translate(24 40)"><path d="M0 0 C10 70 6 130 14 190" stroke="${OL}" stroke-width="64" stroke-linecap="round" fill="none"/><path d="M0 0 C10 70 6 130 14 190" stroke="${s}" stroke-width="48" stroke-linecap="round" fill="none"/><rect x="-16" y="180" width="70" height="40" rx="14" fill="#6a7080" stroke="${OL}" stroke-width="7"/></g>
      <g id="${id}head">${helm}</g>
      <g id="${id}armA" transform="translate(40 -130)"><path d="M0 0 C40 30 70 80 80 130" stroke="${OL}" stroke-width="58" stroke-linecap="round" fill="none"/><path d="M0 0 C40 30 70 80 80 130" stroke="${s}" stroke-width="42" stroke-linecap="round" fill="none"/><circle id="${id}gloveA" cx="82" cy="142" r="26" fill="${s}" stroke="${OL}" stroke-width="7"/></g>
    </g></g>`;
  };
  // unsuited person silhouette floating (flat, no face detail) — "you"
  L.you = (id, col = "#ffb38a") => `<g id="${id}"><g id="${id}b">
      <path d="M-34 -120 C-80 -110 -96 -60 -96 -20 L-150 60 C-160 76 -140 90 -130 74 L-74 10 L-70 120 L-96 290 C-100 310 -70 316 -66 296 L-20 140 L20 140 L66 296 C70 316 100 310 96 290 L70 120 L74 10 L130 74 C140 90 160 76 150 60 L96 -20 C96 -60 80 -110 34 -120Z" fill="#3a6fd6" stroke="${OL}" stroke-width="8" stroke-linejoin="round"/>
      <path d="M-24 -150 L-24 -112 Q0 -100 24 -112 L24 -150Z" fill="${col}" stroke="${OL}" stroke-width="7"/>
      <ellipse cx="0" cy="-200" rx="62" ry="70" fill="${col}" stroke="${OL}" stroke-width="8"/>
      <path d="M-62 -214 C-66 -270 -10 -290 30 -276 C60 -266 70 -236 62 -210 C44 -240 0 -250 -30 -236 C-46 -228 -56 -222 -62 -214Z" fill="#3a2416" stroke="${OL}" stroke-width="7"/>
      <circle cx="-22" cy="-200" r="8" fill="${OL}"/><circle cx="22" cy="-200" r="8" fill="${OL}"/>
      <path d="M-38 -226 L-10 -218 M38 -226 L10 -218" stroke="${OL}" stroke-width="6" stroke-linecap="round"/>
      <ellipse id="${id}m" cx="0" cy="-166" rx="11" ry="14" fill="#5a1220" stroke="${OL}" stroke-width="5"/></g></g>`;
  // Soyuz-style descent module (bell), base at y=0
  L.soyuz = (id, scorch = 1) => `<g id="${id}"><path d="M-150 0 C-150 -70 -112 -190 0 -200 C112 -190 150 -70 150 0Z" fill="#6b5a44" stroke="${OL}" stroke-width="9"/>
      <path d="M-150 0 C-150 -70 -112 -190 0 -200 C40 -196 70 -180 90 -160 C30 -170 -60 -150 -100 -60 C-114 -30 -120 0 -120 0Z" fill="#8a775c" opacity=".7"/>
      <path d="M-120 -120 C-60 -150 60 -150 120 -120" stroke="#2a2016" stroke-width="7" fill="none" opacity="${0.5 * scorch}"/>
      <circle cx="40" cy="-110" r="22" fill="#1b2a44" stroke="${OL}" stroke-width="6"/>
      <rect x="-40" y="-214" width="80" height="22" rx="6" fill="#4a3d2e" stroke="${OL}" stroke-width="6"/>
      <path d="M-160 0 L160 0 L150 18 L-150 18Z" fill="#2a1f16" stroke="${OL}" stroke-width="7"/></g>`;
  // simple panel / card
  L.card = (x, y, w, h, fill = "#141a2e", stroke = "#22d3ee") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="18" fill="${fill}" stroke="${stroke}" stroke-width="5"/>`;
  // bubbles field (ebullism); call bubLife each frame
  L.bubbles = (id, n, x, y, w, h, seed = 3, col = "#bff4ff") => {
    const r = rand(seed); let s = "";
    for (let i = 0; i < n; i++) s += `<circle id="${id}${i}" cx="${(x + r() * w).toFixed(1)}" cy="${(y + r() * h).toFixed(1)}" r="0" fill="${col}" fill-opacity=".18" stroke="${col}" stroke-width="4" opacity=".9"/>`;
    return s;
  };
  L.bubLife = (id, n, lt, rate = 1, rmax = 16, seed = 3, amt = 1) => {
    const r = rand(seed * 7 + 1);
    for (let i = 0; i < n; i++) { const ph = r(), sp = 0.6 + r() * 0.9; const k = ((lt * sp * rate + ph) % 1);
      const e = document.getElementById(id + i); if (!e) continue;
      e.setAttribute("r", (k * rmax * (0.5 + r() * 0.8) * amt).toFixed(2)); e.setAttribute("opacity", ((1 - k) * 0.9 * Math.min(1, amt * 2)).toFixed(2)); }
  };
  L.ecg = (lt, bpm, x0, w, y, amp, speed = 260) => { // returns path d for a scrolling ECG
    let d = ""; const per = 60 / bpm;
    for (let i = 0; i <= w; i += 4) { const tt = (lt * speed - (w - i)) / speed; const ph = ((tt % per) + per) % per / per;
      let v = 0; if (ph < 0.04) v = Math.sin(ph / 0.04 * Math.PI) * 0.15; else if (ph > 0.08 && ph < 0.1) v = -0.2; else if (ph >= 0.1 && ph < 0.13) v = 1; else if (ph >= 0.13 && ph < 0.16) v = -0.35; else if (ph > 0.25 && ph < 0.33) v = Math.sin((ph - 0.25) / 0.08 * Math.PI) * 0.25;
      d += `${i ? "L" : "M"}${(x0 + i).toFixed(1)} ${(y - v * amp).toFixed(1)}`; }
    return d;
  };
})();
