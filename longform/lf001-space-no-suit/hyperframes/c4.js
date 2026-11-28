// Chapter 4 — LIGHTS OUT
(function () {
  const { scene, T, Wd, sm, clamp, lerp, eo, eio, set, tf, op, txt, pop, big, mono, space, earth, earthLife, you, xbody, astro, OL } = LF;
  const P = (id, o) => (window.XR ? XR.person(id, 1, o) : "");
  const PL = (id, t, o) => window.XR && XR.personLife(id, t, o);
  const grid = `<g opacity=".14">${[...Array(30)].map((_, i) => `<path d="M${i * 70} -100 L${i * 70} 1200" stroke="#22d3ee" stroke-width="2"/>`).join("")}${[...Array(18)].map((_, i) => `<path d="M-100 ${i * 70} L2100 ${i * 70}" stroke="#22d3ee" stroke-width="2"/>`).join("")}</g>`;

  // S1 — remember the air you breathed out? lungs empty
  scene([4, 1, -0.05], { cam: [[1.0, 960, 540], [1.1, 960, 480]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/>${grid}
      <g transform="translate(960 620) scale(1.3)">${xbody(id + "x")}</g>${big(id + "t", 1500, 520, "EMPTY", 150, "c")}`,
    upd(lt, d, t) { const k = 1 - 0.35 * sm(T(4, 2), T(4, 2) + 1.5, t); tf(id + "xlungL", `translate(-58 -30) scale(${k.toFixed(3)})`); tf(id + "xlungR", `translate(58 -30) scale(${k.toFixed(3)})`); pop(id + "t", t - Wd(4, 2, 2), 0); },
  }));

  // alveolus diagram, dir = +1 (into blood) or -1 (out of blood)
  const alv = (id, dir, title, col) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="${dir > 0 ? "#0a1a24" : "#1a0a10"}"/>
      <circle cx="760" cy="540" r="300" fill="#ffd0d8" stroke="${OL}" stroke-width="10"/><circle cx="760" cy="540" r="250" fill="#fff3f5"/>
      <path d="M1000 160 C1100 360 1120 720 1000 920" stroke="#b8243a" stroke-width="90" fill="none"/><path d="M1000 160 C1100 360 1120 720 1000 920" stroke="#e8455a" stroke-width="70" fill="none"/>
      ${[...Array(10)].map((_, i) => `<g id="${id}o${i}"><circle r="22" fill="#22d3ee" stroke="${OL}" stroke-width="5"/><text y="9" text-anchor="middle" font-family="Anton" font-size="26" fill="${OL}">O₂</text></g>`).join("")}
      ${big(id + "t", 1500, 300, title, 96, col)}${mono(id + "a", 760, 940, "AIR SAC (ALVEOLUS)", 32, "#ffffff", "middle")}${mono(id + "b", 1060, 1040, "BLOOD", 32, "#ff8fa3", "middle")}`,
  });
  const alvLife = (id, lt, dir) => { for (let i = 0; i < 10; i++) { const k = (lt * 0.45 + i / 10) % 1; const kk = dir > 0 ? k : 1 - k; const x = lerp(620, 1080, kk), y = 380 + (i * 61) % 320 + Math.sin(kk * 6 + i) * 20;
      tf(id + "o" + i, `translate(${x.toFixed(1)} ${y.toFixed(1)})`); op(id + "o" + i, Math.sin(k * Math.PI) * 1.2); } };

  // S2 — normally lungs load oxygen into blood
  scene([4, 3, -0.05], { cam: [[1.0, 960, 540], [1.05, 940, 540]] }, (id) => {
    const r = alv(id, 1, "NORMAL", "c");
    return { svg: r.svg + `<path d="M1150 540 L1360 540" stroke="#22d3ee" stroke-width="16"/><path d="M1350 510 L1400 540 L1350 570Z" fill="#22d3ee"/>`, upd(lt, d, t) { alvLife(id, lt, 1); pop(id + "t", t - Wd(4, 3, 5), 0); } };
  });

  // S3 — in a vacuum it runs the other way
  scene([4, 4, -0.05], { cam: [[1.05, 940, 540], [1.0, 960, 540]] }, (id) => {
    const r = alv(id, -1, "IN A VACUUM", "r");
    return { svg: r.svg + `<path d="M1400 640 L1190 640" stroke="#ff4d4d" stroke-width="16"/><path d="M1200 610 L1150 640 L1200 670Z" fill="#ff4d4d"/>${mono(id + "x", 1500, 400, "OXYGEN IS PULLED OUT", 36, "#ffffff", "middle")}`,
      upd(lt, d, t) { alvLife(id, lt, -1); pop(id + "t", lt, 0.1); op(id + "x", sm(Wd(4, 4, 11), Wd(4, 4, 12), t)); } };
  });

  // S4 — lungs -> heart -> brain, 9 to 12 seconds
  scene([4, 5, -0.05], { cam: [[1.0, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/>${grid}
      <g transform="translate(700 640) scale(1.35)">${xbody(id + "x")}<path id="${id}path" d="M-58 -10 C-40 30 0 40 14 22 C30 0 10 -120 0 -180 C-4 -220 0 -250 0 -262" stroke="#4a5cff" stroke-width="8" fill="none" stroke-dasharray="10 10" opacity=".7"/>
        <circle id="${id}dot" r="16" fill="#3a4cff" stroke="#fff" stroke-width="4"/></g>
      <g transform="translate(1420 520)"><circle r="190" fill="#f4f1e6" stroke="${OL}" stroke-width="12"/><g id="${id}h"><path d="M-7 20 L0 -160 L7 20Z" fill="#d92b2b"/></g><circle r="14" fill="${OL}"/></g>
      ${big(id + "t", 1420, 890, "9–12 SECONDS", 110, "s")}`,
    upd(lt, d, t) { const p = LF.$(id + "path"); if (p) { const L0 = p.getTotalLength(); const k = (lt / 5) % 1; const q = p.getPointAtLength(k * L0); set(id + "dot", "cx", q.x.toFixed(1)); set(id + "dot", "cy", q.y.toFixed(1)); }
      tf(id + "h", `rotate(${(lt * 36) % 360})`); pop(id + "t", t - Wd(4, 6, 4), 0); const hb = 1 + 0.08 * Math.max(0, Math.sin(lt * 7)); tf(id + "xheart", `translate(14 22) scale(${hb.toFixed(3)})`); },
  }));

  // S5 — the brain runs out of fuel
  scene([4, 7, -0.05], { cam: [[1.0, 960, 540], [1.06, 920, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#05060d"/>
      <g transform="translate(760 540) scale(5)">${[0, 1, 2, 3].map((i) => `<path id="${id}z${i}" d="${["M-48 10 C-60 -30 -30 -58 0 -54 L0 10Z", "M0 -54 C30 -58 60 -30 48 10 L0 10Z", "M-48 10 C-40 34 -20 36 0 34 L0 10Z", "M0 10 L0 34 C20 36 40 34 48 10Z"][i]}" fill="#22d3ee" fill-opacity=".75" stroke="#bff4ff" stroke-width="1.5"/>`).join("")}
        <path d="M0 -50 L0 30 M-30 -30 Q-14 -18 -30 -4 M30 -30 Q14 -18 30 -4" stroke="#bff4ff" stroke-width=".8" fill="none"/></g>
      <g transform="translate(1440 560)"><path d="M-180 60 A190 190 0 0 1 180 60" stroke="#2b2f3a" stroke-width="40" fill="none" stroke-linecap="round"/><text x="-190" y="120" font-family="Anton" font-size="60" fill="#ff4d4d">E</text><text x="160" y="120" font-family="Anton" font-size="60" fill="#7dffa6">F</text>
        <g id="${id}n"><path d="M-8 0 L0 -170 L8 0Z" fill="#ffcf3a" stroke="${OL}" stroke-width="4"/></g><circle r="16" fill="#fff"/></g>${big(id + "t", 1440, 820, "OUT OF FUEL", 100, "r")}`,
    upd(lt, d, t) { for (let i = 0; i < 4; i++) op(id + "z" + i, 1 - sm(0.6 + i * 0.5, 1.2 + i * 0.5, lt) * 0.85); tf(id + "n", `rotate(${lerp(60, -72, sm(0.2, 2.6, lt)).toFixed(1)})`); pop(id + "t", t - Wd(4, 7, 5), 0); },
  }));

  // S6 — at roughly 14 seconds you're unconscious (vision closes)
  scene([4, 8, -0.05], { cam: [[1.0, 960, 540], [1.12, 960, 540]] }, (id) => ({
    svg: `${space(111)}${earth(id + "e", 960, 1500, 800)}
      <rect id="${id}g" x="-200" y="-200" width="2400" height="1500" fill="#000" opacity="0"/>
      <g id="${id}vig"><path id="${id}v" d="" fill="#000" fill-rule="evenodd"/></g>${big(id + "t", 960, 520, "~14 SECONDS", 150, "w")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.5); const k = sm(0.2, d - 0.3, lt); const rx = lerp(1400, 120, k), ry = lerp(900, 60, k);
      set(id + "v", "d", `M-300 -300 H2300 V1400 H-300Z M${960 - rx} 540 a${rx} ${ry} 0 1 0 ${2 * rx} 0 a${rx} ${ry} 0 1 0 ${-2 * rx} 0Z`);
      op(id + "g", k * 0.5); pop(id + "t", t - Wd(4, 8, 2), 0); op(id + "t", sm(Wd(4, 8, 2), Wd(4, 8, 2) + 0.2, t) * (1 - sm(d - 0.8, d - 0.2, lt))); },
  }));

  // S7 — we know because of one man
  scene([4, 9, -0.05], { cam: [[1.0, 960, 560], [1.08, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#05060d"/><path d="M760 -100 L1160 -100 L1400 980 L520 980Z" fill="#fff6d8" opacity=".12"/>
      <ellipse cx="960" cy="980" rx="380" ry="50" fill="#fff6d8" opacity=".2"/>
      <g transform="translate(960 700) scale(.95)"><g id="${id}s" opacity="0">${astro(id + "a", { suit: "#d7dce4", suitD: "#a8b0bc" })}</g></g>${big(id + "t", 960, 180, "ONE MAN", 120, "w")}`,
    upd(lt) { op(id + "s", sm(0.2, 1.0, lt)); pop(id + "t", lt, 1.0); },
  }));

  // S8 — Dec 14, 1966 — Houston, Texas
  scene([4, 10, -0.05], { cam: [[1.0, 960, 540], [1.08, 960, 560]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#f0b46a"/><rect x="-200" y="-200" width="2400" height="900" fill="#e88a5a" opacity=".6"/>
      <circle cx="1500" cy="300" r="110" fill="#fff2c8" opacity=".9"/>
      <rect x="-200" y="760" width="2400" height="600" fill="#6a7a4a"/>
      <g transform="translate(960 760)"><rect x="-520" y="-300" width="1040" height="300" fill="#d8d2c4" stroke="${OL}" stroke-width="9"/>
        ${[...Array(10)].map((_, i) => `<rect x="${-490 + i * 100}" y="-260" width="70" height="200" fill="#5a6a7a" stroke="${OL}" stroke-width="5"/>`).join("")}<rect x="-560" y="-330" width="1120" height="40" fill="#bdb5a4" stroke="${OL}" stroke-width="8"/></g>
      ${[...Array(4)].map((_, i) => `<g transform="translate(${200 + i * 480} 820)"><rect x="-8" y="0" width="16" height="70" fill="#4a3a2a"/><circle cy="-10" r="60" fill="#3a5a2a" stroke="${OL}" stroke-width="6"/></g>`).join("")}`,
    over: LF.stamp(id + "s", "DEC 14, 1966", "HOUSTON, TEXAS"),
    upd(lt) { LF.stampLife(id + "s", lt, "DEC 14, 1966", "HOUSTON, TEXAS", 0.05); },
  }));

  // vacuum chamber interior, reused by S9..S12 with different framing
  const chamber = (id) => `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gLab)"/>
      <rect x="-200" y="860" width="2400" height="500" fill="#1b2326"/>
      <g transform="translate(960 520)"><rect x="-560" y="-420" width="1120" height="840" rx="120" fill="#55636a" stroke="${OL}" stroke-width="12"/><rect x="-500" y="-360" width="1000" height="720" rx="90" fill="#26323a" stroke="${OL}" stroke-width="8"/>
        ${[...Array(9)].map((_, i) => `<circle cx="${-500 + i * 125}" cy="-390" r="10" fill="#8a979e"/><circle cx="${-500 + i * 125}" cy="390" r="10" fill="#8a979e"/>`).join("")}
        <path id="${id}hose" d="M480 -200 C300 -200 200 -40 60 -20" stroke="#2b2f3a" stroke-width="30" fill="none"/><path d="M480 -200 C300 -200 200 -40 60 -20" stroke="#596274" stroke-width="18" fill="none"/>
        <g transform="translate(0 110) scale(.85)"><g id="${id}m">${astro(id + "a", { suit: "#e7e9ee", suitD: "#b0b6c2" })}</g></g>
        <g id="${id}jet" opacity="0">${[0, 1, 2, 3, 4].map((i) => `<ellipse id="${id}j${i}" cx="60" cy="-20" rx="30" ry="20" fill="#e8f2ff"/>`).join("")}</g></g>`;

  // S9 — a NASA engineer tests a spacesuit prototype inside a giant vacuum chamber
  scene([4, 11, -0.05], { cam: [[1.0, 960, 540], [1.1, 960, 560]] }, (id) => ({
    svg: chamber(id) + `${big(id + "t", 960, 1010, "JIM LEBLANC · SUIT ENGINEER", 76, "w")}${mono(id + "c", 960, 70, "VACUUM CHAMBER", 34, "#22d3ee", "middle")}`,
    upd(lt, d, t) { tf(id + "m", `rotate(${Math.sin(lt * 1.2) * 2})`); pop(id + "t", t - Wd(4, 11, 4), 0); op(id + "c", sm(Wd(4, 11, 13), Wd(4, 11, 14), t)); },
  }));

  // S10 — mid-test, the hose comes loose (close-up)
  scene([4, 12, -0.05], { cam: [[1.5, 1060, 500], [1.9, 1020, 500]], textInCam: true, shake: [0, 0, 0] }, (id) => {
    const loose = Wd(4, 12, 8);
    return { svg: chamber(id) + `${big(id + "t", 1150, 420, "LOOSE", 70, "r")}`,
      upd(lt, d, t) { const k = sm(loose - 0.1, loose + 0.2, t); set(id + "hose", "d", `M480 -200 C300 -200 ${200 + 30 * k} ${-40 - 80 * k} ${60 + 120 * k} ${-20 - 140 * k}`);
        op(id + "jet", k); for (let i = 0; i < 5; i++) { const q = (lt * 1.6 + i / 5) % 1; tf(id + "j" + i, `translate(${-q * 120} ${-q * 30}) scale(${(0.6 + q * 1.6).toFixed(2)})`); op(id + "j" + i, (1 - q) * 0.9); }
        pop(id + "t", t - loose, 0); } };
  });

  // S11 — pressure crashes 3.8 -> 0.1 psi in under 10 s; = 120,000 ft
  scene([4, 13, -0.05], { cam: [[1.0, 960, 540], [1.04, 960, 540]] }, (id) => {
    const a = Wd(4, 13, 10);
    return { svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#11161f"/>${LF.gauge(id + "g", 620, 540, 330, ["0", "1", "2", "3", "4"], "SUIT PRESSURE · PSI")}
        ${big(id + "v", 1380, 430, "3.8 PSI", 150, "w")}${big(id + "e", 1380, 700, "= 120,000 FT", 110, "s")}${mono(id + "u", 1380, 790, "EQUIVALENT ALTITUDE", 34, "#ffffff", "middle")}`,
      upd(lt, d, t) { const k = eo(clamp((t - a) / 1.6)); const v = lerp(3.8, 0.1, k); LF.gaugeSet(id + "g", v / 4 + (k < 1 ? 0 : Math.sin(lt * 20) * 0.003)); txt(id + "vT", `${v.toFixed(1)} PSI`);
        pop(id + "v", lt, 0.1); op(id + "v", 1); LF.set(id + "vT", "fill", k > 0.9 ? "#ff4d4d" : "#ffffff"); pop(id + "e", t - Wd(4, 13, 15), 0); op(id + "u", sm(Wd(4, 13, 18), Wd(4, 13, 19), t)); } };
  });

  // S12 — he stays conscious for about 14 seconds
  scene([4, 14, -0.05], { cam: [[1.0, 960, 540], [1.12, 960, 520]] }, (id) => ({
    svg: chamber(id) + `<rect x="-200" y="-200" width="2400" height="1500" fill="#000" opacity=".35"/>${big(id + "c", 1620, 300, "0:00", 150, "w")}`,
    upd(lt, d, t) { const s = Math.min(14, Math.floor(lt * 14 / Math.max(1, d - 0.4))); txt(id + "cT", `0:${String(s).padStart(2, "0")}`); tf(id + "m", `translate(${-lt * 20} 0) rotate(${-lt * 4})`); op(id + "jet", 1);
      for (let i = 0; i < 5; i++) { const q = (lt * 1.6 + i / 5) % 1; tf(id + "j" + i, `translate(${-q * 120} ${-q * 30}) scale(${(0.6 + q * 1.6).toFixed(2)})`); op(id + "j" + i, (1 - q) * 0.9); } },
  }));

  // S13 — his last memory: the saliva on his tongue, starting to bubble
  scene([4, 15, -0.05], { cam: [[1.0, 960, 540], [1.2, 960, 600]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#2a1a12"/>
      <g filter="url(#blur6)" opacity=".9"><ellipse cx="960" cy="600" rx="700" ry="420" fill="#d89a6a"/><path d="M420 520 Q960 300 1500 520 Q1460 880 960 920 Q460 880 420 520Z" fill="#4a1018"/>
        <path d="M600 800 Q600 610 960 610 Q1320 610 1320 800 Q1160 900 960 900 Q760 900 600 800Z" fill="#c45a60"/></g>
      <g>${LF.bubbles(id + "q", 40, 640, 620, 640, 240, 55, "#ffffff")}</g>
      <rect x="-200" y="-200" width="2400" height="1500" fill="#ffb36b" opacity=".12"/>
      ${big(id + "t", 960, 200, "HIS LAST MEMORY", 110, "s")}`,
    upd(lt, d, t) { LF.bubLife(id + "q", 40, lt, 1.3, 26, 55, sm(Wd(4, 16, 5) - 0.5, Wd(4, 16, 7), t) * 0.9 + 0.1); pop(id + "t", lt, 0.3); },
  }));

  // S14 — the team brings the pressure back
  scene([4, 17, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gLab)"/><rect x="-200" y="800" width="2400" height="600" fill="#1b2326"/>
      <g transform="translate(560 620)"><rect x="-330" y="-200" width="660" height="300" rx="20" fill="#55636a" stroke="${OL}" stroke-width="10"/>${[...Array(6)].map((_, i) => `<circle cx="${-250 + i * 100}" cy="-120" r="26" fill="${["#ff4d4d", "#ffcf3a", "#7dffa6"][i % 3]}" stroke="${OL}" stroke-width="5"/>`).join("")}
        <g transform="translate(150 20)"><circle r="60" fill="#c9cfd8" stroke="${OL}" stroke-width="8"/><g id="${id}w"><path d="M-70 0 L70 0 M0 -70 L0 70" stroke="#c0392b" stroke-width="18" stroke-linecap="round"/></g></g></g>
      <g transform="translate(420 800) scale(.8)">${window.XR ? XR.fig(id + "f1", 1, { shirt: "#f2f4f8", pants: "#33405a", hairStyle: "short", hair: "#2a1a10", tie: "#1d3a6a" }) : ""}</g>
      <g transform="translate(740 800) scale(.8)">${window.XR ? XR.fig(id + "f2", 1, { shirt: "#f2f4f8", pants: "#33405a", hairStyle: "bald", glasses: true }) : ""}</g>
      ${LF.gauge(id + "g", 1420, 480, 260, ["0", "1", "2", "3", "4"], "SUIT PRESSURE · PSI")}
      <g id="${id}air">${[...Array(6)].map((_, i) => `<path id="${id}a${i}" d="M0 0 l80 0" stroke="#bfe8ff" stroke-width="10" stroke-linecap="round"/>`).join("")}</g>
      ${big(id + "t", 1420, 900, "PRESSURE BACK", 96, "g")}`,
    upd(lt, d, t) { tf(id + "w", `rotate(${-lt * 120})`); const k = eo(clamp((lt - 0.5) / 3)); LF.gaugeSet(id + "g", 0.03 + k * 0.6);
      if (window.XR) { XR.figLife(id + "f1", lt, { mode: "stand", arms: { A: [-110, -40], B: [20, -10] } }); XR.figLife(id + "f2", lt, { mode: "stand", flip: true, look: [-1, 0] }); }
      for (let i = 0; i < 6; i++) { const q = (lt * 0.8 + i / 6) % 1; tf(id + "a" + i, `translate(${(1000 + q * 200).toFixed(1)} ${(300 + i * 70).toFixed(1)})`); op(id + "a" + i, Math.sin(q * Math.PI) * k); }
      pop(id + "t", t - Wd(4, 17, 9), 0); },
  }));

  // S15 — he survived, no lasting damage
  scene([4, 18, -0.05], { cam: [[1.05, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1a2a2a"/><circle cx="800" cy="520" r="520" fill="url(#gGlowW)" opacity=".5"/>
      <g transform="translate(760 640) scale(1.1)">${P(id + "p", { hairStyle: "short", hair: "#2a1a10", shirt: "#e7e9ee" })}</g>
      ${big(id + "t", 1460, 470, "SURVIVED", 150, "g")}${mono(id + "s", 1460, 560, "NO LASTING DAMAGE", 40, "#ffffff", "middle")}`,
    upd(lt, d, t) { PL(id + "p", lt, { lid: lerp(0.9, 0.1, sm(0.1, 1.2, lt)), smile: 0.3, open: 0.1 }); pop(id + "t", t - Wd(4, 18, 1), 0); op(id + "s", sm(Wd(4, 18, 3), Wd(4, 18, 4), t)); },
  }));

  // S16 — the real question: how long do you actually have?
  scene([4, 19, -0.05], { cam: [[1.0, 960, 540], [1.15, 960, 540]] }, (id) => ({
    svg: `${space(121)}<g transform="translate(560 560)"><path d="M-150 -300 L150 -300 L20 0 L150 300 L-150 300 L-20 0Z" fill="#bfe8ff" fill-opacity=".25" stroke="#e8f6ff" stroke-width="10"/>
        <path id="${id}top" d="" fill="#ffcf3a"/><path id="${id}bot" d="" fill="#ffcf3a"/><path id="${id}str" d="M0 0 L0 280" stroke="#ffcf3a" stroke-width="6"/>
        <rect x="-190" y="-330" width="380" height="36" rx="10" fill="#8a6a3a" stroke="${OL}" stroke-width="6"/><rect x="-190" y="294" width="380" height="36" rx="10" fill="#8a6a3a" stroke="${OL}" stroke-width="6"/></g>
      ${big(id + "t", 1300, 520, "HOW LONG", 170, "w")}${big(id + "t2", 1300, 700, "DO YOU HAVE?", 130, "c")}`,
    upd(lt, d, t) { const k = clamp(lt / d); const h1 = 260 * (1 - k), h2 = 260 * k; set(id + "top", "d", `M${-130 * (h1 / 300)} ${-h1 * 0.1 - 20} L${130 * (h1 / 300)} ${-h1 * 0.1 - 20} L0 -10Z`);
      set(id + "bot", "d", `M-140 290 L140 290 L${140 - h2 * 0.4} ${290 - h2 * 0.6} L${-140 + h2 * 0.4} ${290 - h2 * 0.6}Z`); pop(id + "t", t - Wd(4, 20, 0), 0); pop(id + "t2", t - Wd(4, 20, 3), 0); },
  }));
})();
