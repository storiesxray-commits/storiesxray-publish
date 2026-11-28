// Chapter 9 — THE RULE + end screen
(function () {
  const { scene, T, Wd, sm, clamp, lerp, eo, eio, set, tf, op, txt, pop, big, mono, space, earth, earthLife, you, xbody, astro, OL } = LF;
  const SU = { suit: "#f2f4f8", suitD: "#c3cad6", visor: "#1b2a44" };

  // S1 — after Soyuz 11 everything changed; suits required for the trip home, still today
  scene([9, 1, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1d2a3a"/><rect x="-200" y="860" width="2400" height="500" fill="#121a24"/>
      <path d="M300 150 L1620 150" stroke="#8a979e" stroke-width="16"/>
      ${[0, 1, 2].map((i) => `<g transform="translate(${560 + i * 400} 620) scale(.8)"><path d="M0 -480 L0 -390" stroke="#8a979e" stroke-width="10"/>${astro(id + "a" + i, SU)}</g>`).join("")}
      <g transform="translate(960 470) rotate(-8)"><g id="${id}st" opacity="0"><rect x="-430" y="-70" width="860" height="140" rx="12" fill="none" stroke="#ff4d4d" stroke-width="12"/><text y="30" text-anchor="middle" font-family="Anton" font-size="84" fill="#ff4d4d">REQUIRED · STILL TODAY</text></g></g>
      ${big(id + "t", 960, 1010, "EVERYTHING CHANGED", 100, "w")}`,
    upd(lt, d, t) { pop(id + "t", t - Wd(9, 1, 3), 0); const s = Wd(9, 2, 2); const k = clamp((t - s) / 0.25); tf(id + "st", `scale(${(2 - eo(k)).toFixed(3)})`); op(id + "st", k); },
  }));

  // S2 — every launch in those bulky suits is a lesson written by those three men
  scene([9, 3, -0.05], { cam: [[1.0, 960, 560], [1.08, 1000, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gDusk)"/><rect x="-200" y="840" width="2400" height="500" fill="#2a2a34"/>
      <g transform="translate(1500 840)"><path d="M-60 0 L-60 -560 C-60 -660 0 -720 0 -720 C0 -720 60 -660 60 -560 L60 0Z" fill="#f2f4f8" stroke="${OL}" stroke-width="9"/><path d="M-60 -80 L-120 0 L-60 0Z M60 -80 L120 0 L60 0Z" fill="#c0392b" stroke="${OL}" stroke-width="7"/>
        <path d="M-160 0 L-160 -620 M-160 -500 L-60 -500 M-160 -300 L-60 -300" stroke="#596274" stroke-width="16"/></g>
      ${[0, 1, 2].map((i) => `<g transform="translate(0 ${840 - i * 4})"><g id="${id}w${i}"><g transform="scale(.42)">${astro(id + "a" + i, SU)}</g></g></g>`).join("")}
      ${big(id + "t", 760, 230, "A LESSON WRITTEN BY 3 MEN", 88, "w")}`,
    upd(lt, d, t) { for (let i = 0; i < 3; i++) { const x = 300 + i * 170 + lt * 60; tf(id + "w" + i, `translate(${x.toFixed(1)} ${(-110 - Math.abs(Math.sin(lt * 4 + i)) * 10).toFixed(1)})`); } pop(id + "t", t - Wd(9, 3, 13), 0); },
  }));

  // S3 — let's run it back one last time
  scene([9, 4, -0.05], { cam: [[1.0, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#05060d"/>
      <g id="${id}strip">${["#2a1630", "#10283a", "#2a0f18", "#0b1a24", "#3b2a1f", "#0a1626", "#14060a", "#1a1712"].map((c, i) => `<rect x="${i * 520}" y="340" width="480" height="400" rx="16" fill="${c}" stroke="#22d3ee" stroke-width="5"/>`).join("")}</g>
      <g transform="translate(960 540)"><path d="M40 -90 L-60 0 L40 90Z M150 -90 L50 0 L150 90Z" fill="#fff" stroke="${OL}" stroke-width="8" transform="translate(-50 0)"/></g>${big(id + "t", 960, 900, "REWIND", 120, "w")}`,
    upd(lt) { tf(id + "strip", `translate(${((lt * 1400) % 1040) - 1040} 0)`); pop(id + "t", lt, 0.1); },
  }));

  // S4 — you don't explode, blood doesn't boil, you don't freeze
  scene([9, 5, -0.05], { cam: [[1.0, 960, 540], [1.03, 960, 540]] }, (id) => {
    const it = [["EXPLODE", 2], ["BLOOD BOILS", 6], ["FREEZE SOLID", 9]];
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#140a14"/>${it.map((x, i) => `<g transform="translate(${360 + i * 600} 540)"><g id="${id}c${i}" opacity="0"><rect x="-260" y="-160" width="520" height="320" rx="24" fill="#2a1630" stroke="#ff4d4d" stroke-width="6"/>
        <text y="24" text-anchor="middle" font-family="Anton" font-size="74" fill="#fff">${x[0]}</text></g>${LF.X(id + "x" + i, 0, 0, 1.2)}</g>`).join("")}`,
      upd(lt, d, t) { it.forEach((x, i) => { const w = Wd(9, 5, x[1]); pop(id + "c" + i, t - (w - 0.25), 0, 0.3, 0.6); pop(id + "x" + i, t - (w + 0.15), 0, 0.25, 2); }); },
    };
  });

  // S5 — you swell, your tongue fizzes, your face goes numb
  scene([9, 6, -0.05], { cam: [[1.03, 960, 540], [1.0, 960, 540]] }, (id) => {
    const it = [["YOU SWELL", 1], ["TONGUE FIZZES", 4], ["FACE GOES NUMB", 8]];
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#081620"/>${it.map((x, i) => `<g transform="translate(${360 + i * 600} 540)"><g id="${id}c${i}" opacity="0"><rect x="-260" y="-160" width="520" height="320" rx="24" fill="#0b2f3f" stroke="#7dffa6" stroke-width="6"/>
        <text y="0" text-anchor="middle" font-family="Anton" font-size="64" fill="#fff">${x[0]}</text><path d="M-40 70 L-10 100 L44 40" stroke="#7dffa6" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></g>`).join("")}`,
      upd(lt, d, t) { it.forEach((x, i) => pop(id + "c" + i, t - (Wd(9, 6, x[1]) - 0.15), 0, 0.3, 0.6)); },
    };
  });

  // S6 — and in about fifteen seconds, the lights go out (eyelids close)
  scene([9, 7, -0.05], { cam: [[1.0, 960, 520], [1.35, 960, 470]] }, (id) => ({
    svg: `${space(191)}<g transform="translate(960 640) scale(1.4)">${window.XR ? XR.person(id + "p", 1, { hairStyle: "short", hair: "#3a2416", shirt: "#3a6fd6" }) : ""}</g>
      <rect id="${id}b" x="-200" y="-200" width="2400" height="1500" fill="#000" opacity="0"/>${big(id + "t", 960, 200, "~15 SECONDS", 120, "w")}`,
    upd(lt, d, t) { const k = sm(Wd(9, 7, 5), Wd(9, 7, 8) + 0.3, t); if (window.XR) XR.personLife(id + "p", lt, { lid: k, noBlink: true, brow: 0.4, smile: -0.2, open: 0.1 }); op(id + "b", sm(Wd(9, 7, 7), Wd(9, 7, 8) + 0.5, t) * 0.95); pop(id + "t", t - Wd(9, 7, 3), 0); op(id + "t", sm(Wd(9, 7, 3), Wd(9, 7, 3) + 0.2, t) * (1 - sm(Wd(9, 7, 7), Wd(9, 7, 8), t))); },
  }));

  // S7 — if you ever find yourself in an airlock and the door starts to open... (callback)
  scene([9, 8, -0.05], { cam: [[1.0, 960, 540], [1.2, 960, 540]] }, (id) => {
    const open = Wd(9, 8, 12);
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1c212c"/>
        <path d="M-200 -200 L560 240 L560 840 L-200 1300Z" fill="#2c3342" stroke="${OL}" stroke-width="8"/><path d="M2120 -200 L1360 240 L1360 840 L2120 1300Z" fill="#262c3a" stroke="${OL}" stroke-width="8"/>
        <path d="M-200 -200 L560 240 L1360 240 L2120 -200Z" fill="#323a4b"/><path d="M-200 1300 L560 840 L1360 840 L2120 1300Z" fill="#171b24"/>
        <rect x="560" y="240" width="800" height="600" fill="#05060d"/><g transform="translate(560 240)">${LF.stars(192, 90, 800, 600, 0)}</g>
        <g id="${id}dl"><rect x="560" y="240" width="400" height="600" fill="#4a5366" stroke="${OL}" stroke-width="8"/></g><g id="${id}dr"><rect x="960" y="240" width="400" height="600" fill="#465062" stroke="${OL}" stroke-width="8"/></g>
        <circle id="${id}glow" cx="960" cy="190" r="420" fill="url(#gGlowR)"/>`,
      upd(lt, d, t) { const k = eio(clamp((t - open) / 2.5)) * 0.5; tf(id + "dl", `translate(${-400 * k} 0)`); tf(id + "dr", `translate(${400 * k} 0)`); op(id + "glow", 0.3 + 0.7 * Math.max(0, Math.sin(lt * 5))); },
    };
  });

  // S8 — breathe out
  scene([9, 9, -0.05], { cam: [[1.15, 960, 540], [1.0, 960, 540]], ease: eo }, (id) => ({
    svg: `${space(193)}${[0, 1, 2, 3, 4, 5, 6, 7].map((i) => `<circle id="${id}v${i}" cx="960" cy="540" r="30" fill="#e8f7ff"/>`).join("")}${big(id + "t", 960, 600, "BREATHE OUT.", 220, "c")}`,
    upd(lt) { for (let i = 0; i < 8; i++) { const k = ((lt * 0.6 + i / 8) % 1); const a = i * 0.785; set(id + "v" + i, "cx", (960 + Math.cos(a) * k * 700).toFixed(1)); set(id + "v" + i, "cy", (540 + Math.sin(a) * k * 400).toFixed(1)); set(id + "v" + i, "r", (30 + k * 90).toFixed(1)); op(id + "v" + i, (1 - k) * 0.35); } pop(id + "t", lt, 0.05, 0.3, 1.5); },
  }));

  // S9 — then start counting
  scene([9, 10, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#05060d"/>
      <g transform="translate(960 520)"><circle r="300" fill="#f4f1e6" stroke="${OL}" stroke-width="14"/><rect x="-40" y="-360" width="80" height="60" rx="10" fill="#c9cfd8" stroke="${OL}" stroke-width="8"/>
        ${[...Array(60)].map((_, i) => `<line x1="0" y1="-270" x2="0" y2="${i % 5 ? -255 : -235}" stroke="${OL}" stroke-width="${i % 5 ? 3 : 7}" transform="rotate(${i * 6})"/>`).join("")}
        <g id="${id}h"><path d="M-8 30 L0 -250 L8 30Z" fill="#d92b2b" stroke="${OL}" stroke-width="4"/></g><circle r="20" fill="${OL}"/></g>`,
    upd(lt) { tf(id + "h", `rotate(${(Math.floor(lt * 2) / 2 * 6).toFixed(1)})`); },
  }));

  // S10 — fifteen seconds to do something smart; about ninety for someone to save you
  scene([9, 11, -0.05], { cam: [[1.0, 960, 540], [1.08, 960, 540]] }, (id) => ({
    svg: `${space(194)}${big(id + "a", 560, 520, "15", 360, "s")}${mono(id + "a2", 560, 640, "SECONDS TO ACT", 44, "#ffffff", "middle")}
      ${big(id + "b", 1360, 520, "~90", 360, "c")}${mono(id + "b2", 1360, 640, "FOR SOMEONE TO SAVE YOU", 44, "#ffffff", "middle")}`,
    upd(lt, d, t) { pop(id + "a", lt, 0.05); op(id + "a2", sm(0.4, 0.8, lt)); pop(id + "b", t - Wd(9, 12, 1), 0); op(id + "b2", sm(Wd(9, 12, 3), Wd(9, 12, 4), t)); },
  }));

  // END SCREEN — 18 s of space for YouTube end-screen elements (next video left, subscribe right)
  scene(LF_TIMING.narration_end - 0.2, { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `${space(195)}${earth(id + "e", 960, 1650, 900)}
      ${big(id + "t", 960, 190, "STORIES X-RAY", 110, "w")}${mono(id + "s", 960, 270, "A NEW X-RAY EVERY WEEK", 36, "#22d3ee", "middle")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.3); pop(id + "t", lt, 0.4); op(id + "s", sm(0.8, 1.4, lt)); },
  }));
})();
