// Chapter 3 — THE BOILING
(function () {
  const { scene, T, Wd, sm, clamp, lerp, eo, eio, set, tf, op, txt, pop, big, mono, space, earth, earthLife, you, xbody, astro, OL } = LF;
  const P = (id, o) => (window.XR ? XR.person(id, 1, o) : "");
  const PL = (id, t, o) => window.XR && XR.personLife(id, t, o);
  const pot = (id, x, y, s, label, col) => `<g transform="translate(${x} ${y}) scale(${s})">
      <path d="M-170 -120 L170 -120 L150 90 Q0 130 -150 90Z" fill="#9aa6b6" stroke="${OL}" stroke-width="9"/><rect x="-190" y="-140" width="380" height="34" rx="12" fill="#c3ccd8" stroke="${OL}" stroke-width="8"/>
      <path d="M-150 -100 L150 -100 L140 -60 L-140 -60Z" fill="#4fb3e0" opacity=".9"/>
      <g id="${id}b">${LF.bubbles(id + "q", 16, -130, -110, 260, 40, x, "#ffffff")}</g>
      <g id="${id}st" opacity=".8">${[0, 1, 2].map((i) => `<path id="${id}s${i}" d="M${-60 + i * 60} -160 q-30 -60 0 -120 q30 -60 0 -120" stroke="#e8f2ff" stroke-width="16" fill="none" stroke-linecap="round"/>`).join("")}</g>
      <rect x="-200" y="110" width="400" height="40" rx="10" fill="#2b2f3a" stroke="${OL}" stroke-width="7"/>
      ${[...Array(5)].map((_, i) => `<path d="M${-120 + i * 60} 110 q10 -30 0 -50 q-12 22 -14 50Z" fill="#ff8a3c" stroke="${OL}" stroke-width="4"/>`).join("")}
      <text x="0" y="250" text-anchor="middle" font-family="Anton" font-size="70" fill="${col}" stroke="${OL}" stroke-width="7" paint-order="stroke fill">${label}</text></g>`;
  const steam = (id, lt, n = 3) => { for (let i = 0; i < n; i++) { const k = (lt * 0.6 + i / n) % 1; tf(id + "s" + i, `translate(0 ${-k * 90}) scale(${(0.6 + k * 0.6).toFixed(2)})`); op(id + "s" + i, Math.sin(k * Math.PI) * 0.9); } };

  // S1 — water doesn't have one boiling point
  scene([3, 1, -0.05], { cam: [[1.05, 960, 560], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#22303a"/><rect x="-200" y="760" width="2400" height="600" fill="#5a4636"/>
      <path d="M-200 760 L2200 760" stroke="${OL}" stroke-width="10"/>${pot(id + "p", 760, 560, 1.4, "", "#fff")}
      ${big(id + "t", 1460, 480, "100°C", 190, "s")}${mono(id + "f", 1460, 560, "= 212°F AT SEA LEVEL", 36, "#ffffff", "middle")}
      ${big(id + "q", 1460, 760, "ALWAYS?", 110, "c")}`,
    upd(lt, d, t) { LF.bubLife(id + "pq", 16, lt, 1.4, 16, 760); steam(id + "p", lt); pop(id + "t", lt, 0.3); op(id + "f", sm(0.8, 1.2, lt)); pop(id + "q", t - Wd(3, 2, 3), 0); },
  }));

  // S2 — mountain vs beach
  scene([3, 3, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 520]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="1160" height="1500" fill="#9fd8ff"/><rect x="960" y="-200" width="1160" height="1500" fill="#bfe8ff"/>
      <path d="M-200 900 L200 300 L360 470 L520 220 L960 900Z" fill="#7a8aa6" stroke="${OL}" stroke-width="8"/><path d="M200 300 L250 370 L300 340 L360 470 L420 390 L520 220 L560 290 L470 330 L400 420 L350 380 L290 400 Z" fill="#fff"/>
      <rect x="960" y="760" width="1160" height="500" fill="#f2d79a"/><path d="M960 700 Q1500 660 2120 700 L2120 780 L960 780Z" fill="#3fa9d8"/>
      <path d="M960 -200 L960 1300" stroke="#fff" stroke-width="10"/>
      ${pot(id + "a", 480, 760, 0.8, "LOWER", "#22d3ee")}${pot(id + "b", 1440, 760, 0.8, "100°C", "#ffcf3a")}
      ${big(id + "l1", 480, 150, "MOUNTAIN", 90, "w")}${big(id + "l2", 1440, 150, "BEACH", 90, "w")}
      <g id="${id}air">${[...Array(18)].map((_, i) => `<path d="M${1060 + (i % 6) * 160} ${240 + Math.floor(i / 6) * 120} l0 70" stroke="#2b6cb0" stroke-width="10" marker-end=""/><path d="M${1046 + (i % 6) * 160} ${300 + Math.floor(i / 6) * 120} l14 22 l14 -22Z" fill="#2b6cb0"/>`).join("")}
        ${[...Array(6)].map((_, i) => `<path d="M${60 + (i % 3) * 260} ${380 + Math.floor(i / 3) * 140} l0 70" stroke="#2b6cb0" stroke-width="10"/><path d="M${46 + (i % 3) * 260} ${440 + Math.floor(i / 3) * 140} l14 22 l14 -22Z" fill="#2b6cb0"/>`).join("")}</g>`,
    upd(lt, d, t) { LF.bubLife(id + "aq", 16, lt, 1.6, 14, 480); LF.bubLife(id + "bq", 16, lt, 1.2, 14, 1440); steam(id + "a", lt); steam(id + "b", lt); pop(id + "l1", t - Wd(3, 3, 2), 0); pop(id + "l2", t - Wd(3, 3, 12), 0);
      op(id + "air", sm(Wd(3, 3, 14), Wd(3, 3, 14) + 0.5, t)); tf(id + "air", `translate(0 ${(lt * 40) % 40})`); },
  }));

  // S3 — go high enough: the boiling point drops to 37
  scene([3, 4, -0.05], { cam: [[1.0, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gSkyDay)"/>
      <g id="${id}clouds" opacity=".8">${[...Array(10)].map((_, i) => `<ellipse cx="${(i * 233) % 1920}" cy="${(i * 397) % 1500 - 200}" rx="160" ry="40" fill="#fff" opacity=".6"/>`).join("")}</g>
      <rect x="420" y="120" width="60" height="840" rx="30" fill="#1a2036" stroke="${OL}" stroke-width="7"/><rect id="${id}alt" x="430" y="950" width="40" height="0" rx="20" fill="#22d3ee"/>
      ${mono(id + "al", 520, 170, "ALTITUDE", 36, "#ffffff")}
      <g transform="translate(1300 540)"><rect x="-60" y="-380" width="120" height="640" rx="60" fill="#f4f1e6" stroke="${OL}" stroke-width="10"/><circle cy="300" r="110" fill="#ff4d4d" stroke="${OL}" stroke-width="10"/>
        <rect id="${id}mer" x="-30" y="-340" width="60" height="640" rx="30" fill="#ff4d4d"/>
        ${[...Array(9)].map((_, i) => `<path d="M60 ${-320 + i * 70} l40 0" stroke="${OL}" stroke-width="6"/>`).join("")}</g>
      ${mono(id + "bl", 1300, 120, "WATER BOILS AT", 36, "#ffffff", "middle")}
      ${big(id + "v", 1640, 600, "37°C", 200, "r")}`,
    upd(lt, d, t) { const k = eio(clamp(lt / (Wd(3, 4, 13) - T(3, 4, -0.05)))); set(id + "alt", "y", (950 - 820 * k).toFixed(1)); set(id + "alt", "height", (820 * k).toFixed(1));
      const mt = 1 - 0.63 * k; set(id + "mer", "y", (-340 + 640 * (1 - mt)).toFixed(1)); set(id + "mer", "height", (640 * mt).toFixed(1)); tf(id + "clouds", `translate(0 ${k * 900})`);
      pop(id + "v", t - Wd(3, 4, 13), 0); },
  }));

  // S4 — 98.6 °F, your body temperature
  scene([3, 5, -0.05], { cam: [[1.0, 960, 560], [1.08, 900, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1d1020"/><circle cx="640" cy="560" r="520" fill="url(#gGlowR)" opacity=".6"/>
      <g transform="translate(640 600) scale(.95)">${you(id + "y")}</g>
      <g transform="translate(760 430) rotate(30)"><rect x="-14" y="-120" width="28" height="160" rx="14" fill="#f4f1e6" stroke="${OL}" stroke-width="6"/><circle cy="44" r="24" fill="#ff4d4d" stroke="${OL}" stroke-width="6"/></g>
      ${big(id + "a", 1380, 470, "98.6°F", 170, "s")}${big(id + "b", 1380, 700, "YOUR BODY", 120, "w")}`,
    upd(lt, d, t) { pop(id + "a", lt, 0.05); pop(id + "b", t - T(3, 6), 0); },
  }));

  // S5 — the Armstrong line, ~63,000 ft, almost twice a jet's height
  scene([3, 7, -0.05], { cam: [[1.0, 960, 700], [1.0, 960, 380]] }, (id) => ({
    svg: `<rect x="-200" y="-500" width="2400" height="2000" fill="url(#gSkyDay)"/>
      <rect x="-200" y="1000" width="2400" height="400" fill="#3a6a3a"/>
      <g transform="translate(560 760)"><path d="M-120 0 L120 0 L150 -16 L120 -24 L-60 -24 L-100 -60 L-130 -60 L-110 -20Z" fill="#f2f4f8" stroke="${OL}" stroke-width="6"/><path d="M-20 -10 L40 40 L70 40 L30 -10Z" fill="#cfd6e0" stroke="${OL}" stroke-width="5"/></g>
      ${mono(id + "j", 760, 770, "PASSENGER JET  ~35,000 FT", 32, "#ffffff")}
      <path d="M-200 280 L2200 280" stroke="#ff4d4d" stroke-width="8" stroke-dasharray="30 18"/>
      ${big(id + "a", 960, 250, "THE ARMSTRONG LINE", 92, "r")}${mono(id + "b", 960, 340, "≈ 63,000 FT · 19 KM", 40, "#ffffff", "middle")}
      <path id="${id}m" d="M1500 760 L1500 290" stroke="#fff" stroke-width="6"/><path d="M1486 300 L1500 280 L1514 300Z" fill="#fff"/>${big(id + "x2", 1640, 540, "~2×", 110, "s")}`,
    upd(lt, d, t) { pop(id + "a", t - Wd(3, 7, 6), 0); op(id + "b", sm(Wd(3, 7, 9), Wd(3, 7, 9) + 0.4, t)); op(id + "j", sm(0.3, 0.7, lt)); pop(id + "x2", t - Wd(3, 7, 14), 0); op(id + "m", sm(Wd(3, 7, 13), Wd(3, 7, 14), t)); },
  }));

  // S6 — you don't even need to reach space
  scene([3, 8, -0.05], { cam: [[1.0, 960, 540], [1.1, 960, 600]] }, (id) => ({
    svg: `${space(71)}<circle cx="960" cy="2900" r="2000" fill="#1f5fae" stroke="#7fd6ff" stroke-width="10"/>
      <circle cx="960" cy="2900" r="2060" fill="none" stroke="#ff4d4d" stroke-width="6" stroke-dasharray="26 16"/>
      <circle cx="960" cy="2900" r="2300" fill="none" stroke="#ffffff" stroke-width="5" stroke-dasharray="8 14" opacity=".8"/>
      ${mono(id + "a", 960, 818, "ARMSTRONG LINE · 19 KM", 34, "#ff4d4d", "middle")}${mono(id + "b", 960, 580, "EDGE OF SPACE · ~100 KM", 34, "#ffffff", "middle")}
      ${big(id + "t", 960, 250, "NOT EVEN IN SPACE YET", 100, "s")}`,
    upd(lt, d, t) { op(id + "a", sm(0.1, 0.5, lt)); op(id + "b", sm(0.8, 1.2, lt)); pop(id + "t", t - Wd(3, 8, 7), 0); },
  }));

  // S7 — tongue bubbles, tears boil away (eye close-up)
  scene([3, 9, -0.05], { cam: [[1.0, 960, 540], [1.1, 960, 520]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#14080e"/>
      <g transform="translate(520 560)"><circle r="380" fill="#ffb38a" stroke="${OL}" stroke-width="10"/><path d="M-260 -20 Q0 -140 260 -20 Q220 220 0 240 Q-220 220 -260 -20Z" fill="#5a1220" stroke="${OL}" stroke-width="9"/>
        <path d="M-170 120 Q-170 30 0 30 Q170 30 170 120 Q100 190 0 190 Q-100 190 -170 120Z" fill="#e2656f" stroke="${OL}" stroke-width="7"/>${LF.bubbles(id + "q", 30, -150, 40, 300, 130, 8, "#ffffff")}</g>
      <g transform="translate(1400 560)"><circle r="380" fill="#ffb38a" stroke="${OL}" stroke-width="10"/>
        <path d="M-260 0 Q0 -200 260 0 Q0 200 -260 0Z" fill="#fff" stroke="${OL}" stroke-width="9"/><circle r="100" fill="#4a7a3a" stroke="${OL}" stroke-width="7"/><circle r="48" fill="#0b0705"/><circle cx="-26" cy="-30" r="16" fill="#fff"/>
        <path d="M-200 60 Q0 150 200 60" stroke="#9fe8ff" stroke-width="16" fill="none" opacity=".8"/>${LF.bubbles(id + "e", 18, -190, 60, 380, 70, 12, "#e8fbff")}</g>
      ${big(id + "a", 520, 1010, "TONGUE: BUBBLING", 72, "w")}${big(id + "b", 1400, 1010, "TEARS: BOILING OFF", 72, "c")}`,
    upd(lt, d, t) { LF.bubLife(id + "q", 30, lt, 1.6, 22, 8, sm(0.2, 1, lt)); LF.bubLife(id + "e", 18, lt, 1.8, 16, 12, sm(Wd(3, 9, 12) - 0.2, Wd(3, 9, 12) + 0.6, t)); pop(id + "a", t - Wd(3, 9, 7), 0); pop(id + "b", t - Wd(3, 9, 12), 0); },
  }));

  // S8 — EBULLISM (microscope view)
  scene([3, 10, -0.05], { cam: [[1.06, 900, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#04121a"/>
      <circle cx="620" cy="540" r="400" fill="#0b2f3f" stroke="#22d3ee" stroke-width="12"/>
      <clipPath id="${id}mc"><circle cx="620" cy="540" r="390"/></clipPath>
      <g clip-path="url(#${id}mc)">${[...Array(16)].map((_, i) => `<ellipse cx="${300 + (i * 97) % 640}" cy="${200 + (i * 173) % 680}" rx="60" ry="26" fill="#d94a5a" opacity=".55" transform="rotate(${i * 23} ${300 + (i * 97) % 640} ${200 + (i * 173) % 680})"/>`).join("")}
        ${LF.bubbles(id + "q", 40, 260, 180, 720, 720, 21, "#bff4ff")}</g>
      ${big(id + "t", 1400, 520, "EBULLISM", 130, "c")}${mono(id + "s", 1420, 600, "FLUIDS BUBBLE AS", 34, "#ffffff", "middle")}${mono(id + "s2", 1420, 650, "PRESSURE VANISHES", 34, "#ffffff", "middle")}`,
    upd(lt, d, t) { LF.bubLife(id + "q", 40, lt, 0.9, 40, 21, sm(Wd(3, 10, 4) - 0.5, Wd(3, 10, 5), t) * 0.8 + 0.2); pop(id + "t", t - Wd(3, 10, 3), 0); op(id + "s", sm(Wd(3, 10, 4), Wd(3, 10, 5), t)); op(id + "s2", sm(Wd(3, 10, 12), Wd(3, 10, 13), t)); },
  }));

  // S9 — water in your tissues turns to vapor: the body swells
  scene([3, 11, -0.05], { cam: [[1.0, 960, 560], [1.06, 960, 540]] }, (id) => ({
    svg: `${space(81, "#1a0a30")}<g transform="translate(960 600)"><g opacity=".7"><g transform="scale(1)"><path d="M-34 -120 C-80 -110 -96 -60 -96 -20 L-150 60 C-160 76 -140 90 -130 74 L-74 10 L-70 120 L-96 290 C-100 310 -70 316 -66 296 L-20 140 L20 140 L66 296 C70 316 100 310 96 290 L70 120 L74 10 L130 74 C140 90 160 76 150 60 L96 -20 C96 -60 80 -110 34 -120Z" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="14 12"/></g></g>
        <g id="${id}g">${you(id + "y")}</g></g>
      ${big(id + "t", 960, 150, "THE BODY SWELLS", 100, "s")}`,
    upd(lt, d, t) { const k = sm(Wd(3, 11, 16), Wd(3, 11, 20) + 0.8, t); tf(id + "g", `scale(${(1 + 0.22 * k).toFixed(3)} ${(1 + 0.1 * k).toFixed(3)})`); pop(id + "t", t - Wd(3, 11, 20), 0); },
  }));

  // S10 — 1960: a man rode straight up through that line, on purpose
  scene([3, 12, -0.05], { cam: [[1.0, 960, 700], [1.0, 960, 420]] }, (id) => ({
    svg: `<rect x="-200" y="-500" width="2400" height="2100" fill="url(#gSkyDay)"/>
      <rect x="-200" y="1000" width="2400" height="500" fill="url(#gDesert)"/>
      <path d="M-200 1000 L300 930 L520 990 L800 920 L1100 1000Z" fill="#a36a3a"/>
      <g transform="translate(960 760)"><g id="${id}bal"><path d="M0 -440 C-200 -440 -250 -230 -180 -60 C-130 50 -40 110 0 140 C40 110 130 50 180 -60 C250 -230 200 -440 0 -440Z" fill="#f2f4f8" stroke="${OL}" stroke-width="7"/>
        <path d="M0 -440 L0 140 M-120 -400 Q-60 -150 0 140 M120 -400 Q60 -150 0 140" stroke="#cfd6e0" stroke-width="4" fill="none"/>
        <path d="M0 140 L0 250" stroke="${OL}" stroke-width="5"/><rect x="-50" y="250" width="100" height="80" fill="#b9c0cc" stroke="${OL}" stroke-width="6"/></g></g>
      <path d="M-200 220 L2200 220" stroke="#ff4d4d" stroke-width="7" stroke-dasharray="30 18" id="${id}ln" opacity="0"/>
      ${big(id + "y", 360, 220, "1960", 140, "w")}${big(id + "t", 1500, 180, "ON PURPOSE", 110, "s")}`,
    upd(lt, d, t) { tf(id + "bal", `translate(0 ${(-lt * 60).toFixed(1)}) rotate(${Math.sin(lt) * 2})`); pop(id + "y", t - Wd(3, 12, 9), 0); op(id + "ln", sm(Wd(3, 12, 15), Wd(3, 12, 17), t)); pop(id + "t", t - Wd(3, 12, 19), 0); },
  }));

  // S11 — Aug 16, 1960: Kittinger in the open gondola over New Mexico
  scene([3, 13, -0.05], { cam: [[1.15, 1000, 420], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gSkyDay)"/>
      <path d="M-200 960 Q960 880 2200 960 L2200 1300 L-200 1300Z" fill="#c99a62"/><path d="M-200 1000 Q960 940 2200 1000" stroke="#e8c48a" stroke-width="8" fill="none"/>
      <g transform="translate(1000 0)"><path d="M0 -300 L0 260" stroke="${OL}" stroke-width="5"/><path d="M-180 -200 C-120 -300 120 -300 180 -200 L0 260Z" fill="#f2f4f8" stroke="${OL}" stroke-width="6" opacity=".9"/></g>
      <g transform="translate(1000 520)"><rect x="-190" y="-30" width="380" height="260" fill="#8e99a8" stroke="${OL}" stroke-width="9"/><path d="M-190 -30 L-190 -250 M190 -30 L190 -250 M-190 -250 L190 -250" stroke="${OL}" stroke-width="10"/><path d="M0 -250 L0 -500" stroke="${OL}" stroke-width="6"/>
        <g transform="translate(0 40) scale(.55)">${astro(id + "k", { suit: "#c7c9a2", suitD: "#9a9c78", visor: "#2a3a50" })}</g>
        <rect x="-190" y="120" width="380" height="110" fill="#6b7686" stroke="${OL}" stroke-width="8"/></g>`,
    over: LF.stamp(id + "s", "AUG 16, 1960", "NEW MEXICO"),
    upd(lt, d, t) { LF.stampLife(id + "s", lt, "AUG 16, 1960", "NEW MEXICO"); },
  }));

  // S12 — his suit pressurized, except one glove: the right glove failed
  scene([3, 14, -0.05], { cam: [[1.0, 960, 560], [1.12, 1040, 600]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/>
      <g opacity=".15">${[...Array(30)].map((_, i) => `<path d="M${i * 70} -100 L${i * 70} 1200" stroke="#22d3ee" stroke-width="2"/>`).join("")}</g>
      <g transform="translate(900 600) scale(1.25)"><g id="${id}s" opacity=".95">${astro(id + "k", { suit: "#2a8aa6", suitD: "#1f6a80", visor: "#06131c" })}</g>
        <circle id="${id}ring" cx="82" cy="12" r="60" fill="none" stroke="#ff4d4d" stroke-width="10" opacity="0"/></g>
      ${big(id + "a", 520, 230, "PRESSURIZED", 90, "c")}${big(id + "b", 1460, 900, "RIGHT GLOVE: FAILED", 84, "r")}`,
    upd(lt, d, t) { pop(id + "a", lt, 0.4); const f = Wd(3, 15, 2); op(id + "ring", sm(f - 0.3, f, t) * (0.6 + 0.4 * Math.sin(lt * 8))); pop(id + "b", t - Wd(3, 15, 4), 0);
      const e = LF.$(id + "kgloveA"); if (e) e.setAttribute("fill", t > f ? "#ff4d4d" : "#2a8aa6"); },
  }));

  // S13 — the hand swells; twice its size; pain
  scene([3, 16, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 540]] }, (id) => {
    const hand = (sid) => `<path d="M-90 220 L-80 40 C-120 20 -150 -60 -120 -80 C-100 -92 -70 -60 -60 -30 L-60 -170 C-60 -200 -20 -200 -20 -170 L-20 -60 L-10 -210 C-10 -240 30 -240 30 -210 L30 -60 L50 -190 C52 -220 90 -216 88 -186 L74 -50 L100 -150 C108 -178 140 -170 134 -140 L110 10 C100 80 80 120 70 220Z" fill="#ffb38a" stroke="${OL}" stroke-width="8"/>`;
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1a0d14"/>
        <g transform="translate(520 600)">${hand()}</g>${mono(id + "n", 520, 940, "NORMAL", 40, "#ffffff", "middle")}
        <g transform="translate(1320 640)"><g id="${id}h">${hand()}<g id="${id}pain" opacity="0" stroke="#ff4d4d" stroke-width="10" stroke-linecap="round"><path d="M-200 -200 l-40 -40 M200 -200 l40 -40 M-230 0 l-60 0 M230 0 l60 0"/></g></g></g>
        <path id="${id}bar" d="M1700 860 L1700 860" stroke="#ffcf3a" stroke-width="10"/>${big(id + "x", 1320, 200, "≈ 2× ITS SIZE", 110, "s")}`,
      upd(lt, d, t) { const k = sm(Wd(3, 16, 5), Wd(3, 16, 14), t); tf(id + "h", `scale(${(1 + 0.6 * k).toFixed(3)} ${(1 + 0.35 * k).toFixed(3)}) translate(${Math.sin(lt * 30) * 2 * k} 0)`);
        pop(id + "x", t - Wd(3, 16, 13), 0); op(id + "pain", sm(Wd(3, 16, 19), Wd(3, 16, 20), t) * (0.6 + 0.4 * Math.sin(lt * 10))); },
    };
  });

  // S14 — he doesn't tell anyone
  scene([3, 17, -0.05], { cam: [[1.08, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#11161f"/>
      <g transform="translate(700 560)"><rect x="-260" y="-170" width="520" height="340" rx="30" fill="#4a5366" stroke="${OL}" stroke-width="10"/><circle cx="-130" cy="0" r="100" fill="#2b2f3a" stroke="${OL}" stroke-width="8"/>
        ${[...Array(6)].map((_, i) => `<circle cx="-130" cy="0" r="${20 + i * 14}" fill="none" stroke="#596274" stroke-width="5"/>`).join("")}
        <rect x="20" y="-110" width="200" height="90" rx="10" fill="#0b2f3f" stroke="${OL}" stroke-width="6"/><path id="${id}w" d="" stroke="#22d3ee" stroke-width="6" fill="none"/>
        <path d="M200 -170 L260 -330" stroke="${OL}" stroke-width="12"/></g>
      ${big(id + "t", 1420, 470, "TOLD", 160, "w")}${big(id + "t2", 1420, 660, "NO ONE", 180, "r")}
      ${mono(id + "s", 1420, 760, "AFRAID THEY'D CALL IT OFF", 34, "#ffffff", "middle")}`,
    upd(lt, d, t) { let dd = "M30 -65"; for (let x = 0; x <= 180; x += 6) dd += ` L${30 + x} ${(-65 + Math.sin(x * 0.2 + lt * 10) * 2).toFixed(1)}`; set(id + "w", "d", dd); pop(id + "t", lt, 0.1); pop(id + "t2", t - Wd(3, 17, 3), 0); op(id + "s", sm(Wd(3, 17, 5), Wd(3, 17, 6), t)); },
  }));

  // S15 — 102,800 ft: he steps out and falls for four and a half minutes
  scene([3, 18, -0.05], { cam: [[1.0, 960, 540], [1.0, 960, 540]] }, (id) => {
    const step = Wd(3, 18, 10);
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gSkyDay)"/>
        <g id="${id}gr"><path d="M-200 1400 Q960 1300 2200 1400 L2200 2400 L-200 2400Z" fill="#c99a62"/></g>
        <g id="${id}gon" transform="translate(560 380)"><rect x="-120" y="-20" width="240" height="160" fill="#8e99a8" stroke="${OL}" stroke-width="8"/><path d="M-120 -20 L-120 -160 M120 -20 L120 -160 M-120 -160 L120 -160 L0 -400" stroke="${OL}" stroke-width="8" fill="none"/></g>
        <g transform="translate(560 420)"><g id="${id}f"><g transform="scale(.4)">${astro(id + "k", { suit: "#c7c9a2", suitD: "#9a9c78", visor: "#2a3a50" })}</g></g></g>
        <g transform="translate(1450 420)"><rect x="-250" y="-110" width="500" height="220" rx="20" fill="#0d0a12" opacity=".75"/>${big(id + "alt", 0, 40, "102,800 FT", 110, "s")}</g>
        ${big(id + "tm", 1450, 820, "4:36", 170, "w")}${mono(id + "tl", 1450, 900, "FREE FALL", 36, "#22d3ee", "middle")}`,
      upd(lt, d, t) { const k = clamp((t - step) / 4.5);
        tf(id + "f", `translate(${(k * 400).toFixed(1)} ${(eo(k) * 420).toFixed(1)}) rotate(${(k * 60).toFixed(1)})`); tf(id + "gon", `translate(560 ${(380 - k * 500).toFixed(1)})`);
        pop(id + "alt", lt, Wd(3, 18, 2) - T(3, 18, -0.05)); const s = Math.round(lerp(0, 276, clamp((t - Wd(3, 18, 16)) / 2.4))); txt(id + "tmT", `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`);
        op(id + "tm", sm(Wd(3, 18, 15), Wd(3, 18, 16), t)); op(id + "tl", sm(Wd(3, 18, 16), Wd(3, 18, 17), t)); },
    };
  });

  // S16 — three days later, his hand was back to normal
  scene([3, 19, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 560]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#f2e6cc"/>
      ${[0, 1, 2].map((i) => `<g transform="translate(${560 + i * 40} ${540 + i * 20})"><g id="${id}p${i}"><rect x="-220" y="-260" width="440" height="520" rx="16" fill="#fff" stroke="${OL}" stroke-width="9"/><rect x="-220" y="-260" width="440" height="120" rx="16" fill="#d94a4a" stroke="${OL}" stroke-width="9"/>
        <text y="-180" text-anchor="middle" font-family="PlexMono" font-weight="700" font-size="44" fill="#fff">AUG 1960</text><text y="120" text-anchor="middle" font-family="Anton" font-size="260" fill="${OL}">${17 + i}</text></g></g>`).join("")}
      <g transform="translate(1440 560)"><g id="${id}ok"><circle r="160" fill="#2bb673" stroke="${OL}" stroke-width="10"/><path d="M-70 0 L-20 56 L80 -56" stroke="#fff" stroke-width="30" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></g>
      ${big(id + "t", 1440, 860, "BACK TO NORMAL", 84, "k")}`,
    upd(lt, d, t) { for (let i = 0; i < 2; i++) { const k = clamp((lt - 0.3 - i * 0.5) / 0.4); tf(id + "p" + (2 - i), `translate(${k * -900} ${-k * 200}) rotate(${-k * 40})`); } pop(id + "ok", t - Wd(3, 19, 7), 0, 0.35, 0.2); pop(id + "t", t - Wd(3, 19, 8), 0); },
  }));

  // S17 — do you pop? No.
  scene([3, 20, -0.05], { cam: [[1.0, 960, 560], [1.08, 960, 540]] }, (id) => ({
    svg: `${space(91)}<g transform="translate(760 600)"><g id="${id}g">${you(id + "y")}</g></g>
      <g transform="translate(1240 360) rotate(-35)"><path d="M0 0 L220 0" stroke="#c9cfd8" stroke-width="10"/><circle cx="230" r="22" fill="#ff4d4d" stroke="${OL}" stroke-width="6"/></g>
      ${big(id + "q", 1350, 760, "POP?", 200, "s")}${big(id + "no", 960, 640, "NO.", 360, "c")}`,
    upd(lt, d, t) { const no = T(3, 21); tf(id + "g", `scale(${(1.25 + 0.05 * Math.sin(lt * 4)).toFixed(3)} ${(1.12).toFixed(3)})`); pop(id + "q", t - Wd(3, 20, 14), 0); op(id + "q", t < no ? 1 : 0); pop(id + "no", t - no, 0, 0.3, 2); },
  }));

  // S18 — skin stretches and holds you together
  scene([3, 22, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 520]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1b0f12"/>
      <g transform="translate(960 600)"><path id="${id}l1" d="" fill="#ffcfb0" stroke="${OL}" stroke-width="9"/><path id="${id}l2" d="" fill="#f29a8a" stroke="${OL}" stroke-width="7"/><path id="${id}l3" d="" fill="#ffe7a8" stroke="${OL}" stroke-width="7"/>
        ${LF.bubbles(id + "q", 24, -500, 30, 1000, 150, 33, "#ffffff")}</g>
      ${big(id + "t", 960, 220, "SKIN STRETCHES", 110, "w")}${big(id + "t2", 960, 960, "AND HOLDS", 110, "c")}`,
    upd(lt, d, t) { const k = sm(0.3, 3.5, lt); const b = (y0, amp) => { let p = `M-700 ${y0}`; for (let x = -700; x <= 700; x += 20) p += ` L${x} ${(y0 - amp * k * Math.cos(x / 700 * Math.PI / 2) ** 2).toFixed(1)}`; return p; };
      set(id + "l1", "d", b(-120, 160) + " L700 -60 L-700 -60Z"); set(id + "l2", "d", b(-60, 120) + " L700 60 L-700 60Z"); set(id + "l3", "d", b(60, 60) + " L700 220 L-700 220Z");
      LF.bubLife(id + "q", 24, lt, 1, 26, 33, k); pop(id + "t", t - Wd(3, 22, 8), 0); pop(id + "t2", t - Wd(3, 22, 11), 0); },
  }));

  // S19 — your blood doesn't boil: vessels keep it under pressure
  scene([3, 23, -0.05], { cam: [[1.0, 960, 540], [1.05, 980, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#120509"/>
      <path d="M-200 420 C400 380 900 470 2200 420 L2200 660 C900 710 400 620 -200 660Z" fill="#b8243a" stroke="#ff8fa3" stroke-width="12"/>
      <g id="${id}cells">${[...Array(22)].map((_, i) => `<ellipse id="${id}c${i}" cx="0" cy="${470 + (i * 37) % 150}" rx="34" ry="16" fill="#e8455a" stroke="#7a0f1f" stroke-width="5"/>`).join("")}</g>
      ${[...Array(7)].map((_, i) => `<g transform="translate(${180 + i * 260} 330)"><path d="M0 -60 L0 20" stroke="#ffcf3a" stroke-width="12"/><path d="M-20 10 L0 44 L20 10Z" fill="#ffcf3a"/></g><g transform="translate(${180 + i * 260} 760) rotate(180)"><path d="M0 -60 L0 20" stroke="#ffcf3a" stroke-width="12"/><path d="M-20 10 L0 44 L20 10Z" fill="#ffcf3a"/></g>`).join("")}
      ${big(id + "t", 960, 200, "BLOOD: STILL LIQUID", 104, "w")}${mono(id + "s", 960, 940, "YOUR VESSELS KEEP IT UNDER PRESSURE", 38, "#ffcf3a", "middle")}`,
    upd(lt, d, t) { for (let i = 0; i < 22; i++) set(id + "c" + i, "cx", (((i * 113 + lt * 260) % 2400) - 200).toFixed(1)); pop(id + "t", t - Wd(3, 23, 4), 0); op(id + "s", sm(Wd(3, 23, 9), Wd(3, 23, 10), t)); },
  }));

  // S20 — space is freezing, right?
  scene([3, 24, -0.05], { cam: [[1.1, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `${space(101, "#0a2a4a")}<g opacity=".5">${[...Array(12)].map((_, i) => `<path d="M${(i * 173) % 1920} ${(i * 311) % 1080} l20 0 m-10 -10 l0 20 m-7 -7 l14 14 m0 -14 l-14 14" stroke="#cfefff" stroke-width="4"/>`).join("")}</g>
      <g transform="translate(960 560) scale(1.1)"><g id="${id}g">${you(id + "y", "#cfe6ff")}</g></g>${big(id + "t", 960, 200, "FREEZING?", 150, "c")}`,
    upd(lt) { pop(id + "t", lt, 0.4); tf(id + "g", `rotate(${Math.sin(lt * 1.5) * 3})`); },
  }));

  // S21 — space is cold but empty: nothing to steal heat (thermos)
  scene([3, 25, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#10141d"/>
      <g transform="translate(560 560)"><rect x="-180" y="-360" width="360" height="720" rx="60" fill="#c9d1dc" stroke="${OL}" stroke-width="10"/><rect x="-130" y="-310" width="260" height="620" rx="40" fill="#05060d" stroke="${OL}" stroke-width="6"/>
        <rect x="-100" y="-280" width="200" height="560" rx="30" fill="#7a4a2a" stroke="${OL}" stroke-width="6"/>${[0, 1, 2].map((i) => `<path id="${id}s${i}" d="M${-40 + i * 40} -400 q-20 -40 0 -80 q20 -40 0 -80" stroke="#e8f2ff" stroke-width="12" fill="none" stroke-linecap="round"/>`).join("")}
        ${mono(id + "v", 0, 410, "VACUUM GAP", 32, "#22d3ee", "middle")}</g>
      <g transform="translate(1340 560)"><rect x="-360" y="-320" width="720" height="640" rx="20" fill="#05060d" stroke="#22d3ee" stroke-width="6"/>
        ${[...Array(5)].map((_, i) => `<circle id="${id}m${i}" r="12" fill="#ffcf3a"/>`).join("")}${mono(id + "e", 0, 380, "SPACE: ALMOST EMPTY", 32, "#ffffff", "middle")}</g>
      ${big(id + "t", 960, 140, "EMPTY = NO FAST COOLING", 92, "s")}`,
    upd(lt, d, t) { for (let i = 0; i < 3; i++) { const k = (lt * 0.5 + i / 3) % 1; tf(id + "s" + i, `translate(0 ${-k * 60})`); op(id + "s" + i, Math.sin(k * Math.PI) * 0.8); }
      for (let i = 0; i < 5; i++) { set(id + "m" + i, "cx", (Math.sin(lt * (0.7 + i * 0.13) + i * 2) * 300).toFixed(1)); set(id + "m" + i, "cy", (Math.cos(lt * (0.5 + i * 0.17) + i) * 260).toFixed(1)); }
      pop(id + "t", t - Wd(3, 25, 9), 0); op(id + "e", sm(Wd(3, 25, 8), Wd(3, 25, 9), t)); op(id + "v", sm(0.5, 1, lt)); },
  }));

  // S22 — fastest cooling where water evaporates: nose and mouth (thermal face)
  scene([3, 26, -0.05], { cam: [[1.0, 960, 560], [1.12, 960, 600]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0b0716"/>
      <g transform="translate(960 600) scale(1.4)">${P(id + "p", { hairStyle: "short", hair: "#3a2416", shirt: "#3a6fd6", skin: "#ff9a5a", skinD: "#e0703a" })}
        <ellipse id="${id}n" cx="0" cy="40" rx="60" ry="60" fill="#3a7bff" filter="url(#blur20)" opacity="0"/><ellipse id="${id}m" cx="0" cy="135" rx="100" ry="55" fill="#3a7bff" filter="url(#blur20)" opacity="0"/></g>
      ${mono(id + "h", 160, 140, "THERMAL VIEW", 34, "#ff9a5a")}${big(id + "t", 1560, 520, "NOSE", 120, "c")}${big(id + "t2", 1560, 700, "MOUTH", 120, "c")}${mono(id + "s", 1560, 790, "NEAR FREEZING", 38, "#ffffff", "middle")}`,
    upd(lt, d, t) { PL(id + "p", lt, { open: 0.15, smile: -0.2, brow: 0.4 }); op(id + "n", sm(Wd(3, 26, 9), Wd(3, 26, 9) + 0.5, t) * 0.9); op(id + "m", sm(Wd(3, 26, 11), Wd(3, 26, 11) + 0.5, t) * 0.9);
      pop(id + "t", t - Wd(3, 26, 9), 0); pop(id + "t2", t - Wd(3, 26, 11), 0); op(id + "s", sm(Wd(3, 26, 14), Wd(3, 26, 16), t)); },
  }));

  // S23 — so far: swollen, fizzing, numb... but none of that knocks you out
  scene([3, 27, -0.05], { cam: [[1.0, 960, 540], [1.0, 960, 540]] }, (id) => {
    const items = [["SWOLLEN", 3], ["TONGUE FIZZING", 7], ["FACE NUMB", 13]];
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0d1220"/>
        ${items.map((it, i) => `<g transform="translate(560 ${330 + i * 180})"><rect x="-60" y="-60" width="120" height="120" rx="16" fill="#0b2f3f" stroke="#22d3ee" stroke-width="6"/><g id="${id}c${i}" opacity="0"><path d="M-34 0 L-8 28 L40 -30" stroke="#7dffa6" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>
          <text x="110" y="26" font-family="Anton" font-size="80" fill="#fff">${it[0]}</text></g>`).join("")}
        <g id="${id}k" opacity="0"><rect x="-200" y="-200" width="2400" height="1500" fill="#05060d" opacity=".75"/>${big(id + "t", 960, 590, "NONE OF IT KNOCKS YOU OUT", 104, "r")}</g>`,
      upd(lt, d, t) { items.forEach((it, i) => op(id + "c" + i, sm(Wd(3, 27, it[1]), Wd(3, 27, it[1]) + 0.2, t))); const b = T(3, 28); op(id + "k", sm(b, b + 0.3, t)); pop(id + "t", t - Wd(3, 28, 1), 0); },
    };
  });
})();
