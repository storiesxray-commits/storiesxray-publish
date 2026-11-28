// Chapter 1 — COLD OPEN
(function () {
  const { scene, T, Wd, sm, clamp, lerp, eo, eio, set, tf, op, txt, pop, big, mono, space, earth, earthLife, you, xbody, astro, OL } = LF;
  const X = (id, x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><g id="${id}" opacity="0"><path d="M-90 -90 L90 90 M90 -90 L-90 90" stroke="${OL}" stroke-width="54" stroke-linecap="round"/><path d="M-90 -90 L90 90 M90 -90 L-90 90" stroke="#ff3b3b" stroke-width="34" stroke-linecap="round"/></g></g>`;
  LF.X = X;

  // S1 — the hook: you, no suit, Earth below, the 15-second clock
  scene([1, 1, -0.15], { cam: [[1.0, 960, 540], [1.1, 900, 560]] }, (id, d) => ({
    svg: `${space(11)}${earth(id + "e", 1500, 1240, 620)}
      <circle cx="260" cy="170" r="160" fill="url(#gSun)" opacity=".5"/>
      <g transform="translate(760 540)"><g id="${id}f">${you(id + "y")}
        <clipPath id="${id}scan"><rect id="${id}band" x="-400" y="-400" width="230" height="900"/></clipPath>
        <g clip-path="url(#${id}scan)"><rect x="-260" y="-320" width="520" height="700" fill="#03121a" opacity=".85"/><g transform="translate(0 -20) scale(.58)">${xbody(id + "x")}</g></g>
        <g id="${id}puff" opacity="0"><circle cx="40" cy="-170" r="18" fill="#e8f7ff"/><circle cx="70" cy="-180" r="26" fill="#e8f7ff" opacity=".7"/><circle cx="110" cy="-195" r="34" fill="#e8f7ff" opacity=".4"/></g></g></g>
      ${big(id + "clk", 1510, 300, "0:15", 230, "w")}
      ${mono(id + "lab", 1510, 360, "UNTIL YOU BLACK OUT", 30, "#22d3ee", "middle")}`,
    upd(lt, d, t) {
      earthLife(id + "e", t);
      tf(id + "f", `translate(${Math.sin(lt * 0.4) * 30} ${Math.cos(lt * 0.5) * 18}) rotate(${-12 + lt * 4})`);
      const s = Math.max(0, 15 - Math.floor(lt)); txt(id + "clkT", `0:${String(s).padStart(2, "0")}`);
      pop(id + "clk", lt, 0.0, 0.4, 1.4);
      op(id + "lab", sm(0.6, 1.0, lt));
      set(id + "band", "x", (-420 + ((lt - 1.2) * 260) % 1000).toFixed(1));
      op(id + "puff", sm(2.4, 2.8, lt) * (1 - sm(4.6, 5.4, lt)));
      tf(id + "puff", `translate(${(lt - 2.4) * 30} ${-(lt - 2.4) * 14})`);
    },
  }));

  // S2 — myths: explode? freeze?
  scene([1, 3, -0.1], { cam: [[1.04, 960, 540], [1.0, 960, 540]] }, (id) => {
    const xA = Wd(1, 3, 5) + 0.25, xB = Wd(1, 3, 8) + 0.35;
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0b0f22"/>
        <rect x="120" y="150" width="780" height="760" rx="26" fill="#2a1630" stroke="${OL}" stroke-width="8"/>
        <rect x="1020" y="150" width="780" height="760" rx="26" fill="#10283a" stroke="${OL}" stroke-width="8"/>
        <g transform="translate(510 540)"><g id="${id}boom">${[...Array(12)].map((_, i) => `<path d="M0 0 L${Math.cos(i * 0.52) * 330} ${Math.sin(i * 0.52) * 330}" stroke="#ffcf3a" stroke-width="22" stroke-linecap="round" opacity=".8"/>`).join("")}
          <circle r="150" fill="#ff8a3c" stroke="${OL}" stroke-width="8"/><circle r="95" fill="#ffd23a"/></g>
          <g transform="translate(0 40) scale(.7)">${you(id + "ya")}</g></g>
        <g transform="translate(1410 560)"><g transform="scale(.7)">${you(id + "yb", "#bfe8ff")}</g>
          <rect x="-170" y="-250" width="340" height="470" rx="20" fill="#bdf0ff" opacity=".55" stroke="#e9fbff" stroke-width="8"/>
          <path d="M-130 -200 L-60 -230 M90 -180 L140 -120 M-140 120 L-90 170" stroke="#fff" stroke-width="8" opacity=".8" stroke-linecap="round"/></g>
        ${big(id + "t1", 510, 250, "EXPLODE?", 92, "s")}${big(id + "t2", 1410, 250, "FREEZE SOLID?", 92, "c")}
        ${X(id + "x1", 510, 560, 1.5)}${X(id + "x2", 1410, 560, 1.5)}`,
      upd(lt, d, t) {
        tf(id + "boom", `scale(${(0.9 + 0.1 * Math.sin(lt * 9)).toFixed(3)}) rotate(${lt * 8})`);
        pop(id + "t1", lt, 0.05); pop(id + "t2", t - (Wd(1, 3, 6) - 0.1), 0);
        pop(id + "x1", t - xA, 0, 0.3, 2); pop(id + "x2", t - xB, 0, 0.3, 2);
      },
    };
  });

  // S3 — real people: five case files land on a desk
  scene([1, 4, -0.1], { cam: [[1.0, 960, 560], [1.12, 960, 540]] }, (id) => {
    const files = [["1966", "HOUSTON", "#d9c08a"], ["1960", "NEW MEXICO", "#cfae7a"], ["1965", "ORBIT", "#d6b98c"], ["2013", "ISS", "#c7a978"], ["1971", "SOYUZ 11", "#c9a06a"]];
    const svgF = files.map((f, i) => `<g transform="translate(${260 + i * 350} ${560 + (i % 2) * 40}) rotate(${-6 + i * 3})"><g id="${id}f${i}">
        <path d="M-150 -200 L-40 -200 L-20 -224 L150 -224 L150 200 L-150 200Z" fill="${f[2]}" stroke="${OL}" stroke-width="7"/>
        <rect x="-118" y="-150" width="236" height="150" fill="#f5efe0" stroke="${OL}" stroke-width="4"/>
        <text x="0" y="-60" text-anchor="middle" font-family="Anton" font-size="78" fill="${OL}">${f[0]}</text>
        <text x="0" y="60" text-anchor="middle" font-family="PlexMono" font-weight="700" font-size="${f[1].length > 8 ? 26 : 32}" fill="${OL}">${f[1]}</text>
        <rect x="-110" y="100" width="220" height="56" fill="none" stroke="#c0392b" stroke-width="5" transform="rotate(-8)"/><text x="0" y="140" text-anchor="middle" font-family="PlexMono" font-weight="700" font-size="30" fill="#c0392b" transform="rotate(-8)">REAL</text></g></g>`).join("");
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#3b2a1f"/><rect x="-200" y="-200" width="2400" height="1500" fill="url(#gGlowW)" opacity=".5"/>
        <g opacity=".25">${[...Array(14)].map((_, i) => `<path d="M-200 ${i * 90} L2200 ${i * 90 + 40}" stroke="#1d130c" stroke-width="5"/>`).join("")}</g>${svgF}`,
      upd(lt) { for (let i = 0; i < 5; i++) { const k = clamp((lt - 0.3 - i * 0.55) / 0.45); tf(id + "f" + i, `translate(0 ${(-900 * (1 - eo(k))).toFixed(1)}) rotate(${(20 * (1 - k)).toFixed(1)})`); } },
    };
  });

  // S4 — saliva boils on the tongue
  scene([1, 5, -0.1], { cam: [[1.0, 960, 560], [1.1, 960, 580]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#2a0f18"/>
      <ellipse cx="960" cy="560" rx="760" ry="430" fill="#ffb38a" stroke="${OL}" stroke-width="10"/>
      <path d="M380 470 Q960 250 1540 470 Q1500 860 960 900 Q420 860 380 470Z" fill="#5a1220" stroke="${OL}" stroke-width="10"/>
      <path d="M460 470 Q960 330 1460 470 L1440 500 Q960 380 480 500Z" fill="#fff" stroke="${OL}" stroke-width="5"/>
      <path d="M560 760 Q560 560 960 560 Q1360 560 1360 760 Q1200 880 960 880 Q720 880 560 760Z" fill="#e2656f" stroke="${OL}" stroke-width="8"/>
      <path d="M960 600 L960 820" stroke="#b8434e" stroke-width="8" stroke-linecap="round"/>
      <g id="${id}bb">${LF.bubbles(id + "b", 55, 600, 590, 720, 220, 5, "#ffffff")}</g>
      ${big(id + "t", 960, 200, "SALIVA BOILS", 110, "c")}`,
    upd(lt) { LF.bubLife(id + "b", 55, lt, 1.6, 30, 5, sm(0.2, 1.2, lt)); pop(id + "t", lt, Wd(1, 5, 4) - T(1, 5, -0.1)); },
  }));

  // S5 — the hand that swelled to twice its size (Kittinger)
  scene([1, 6, -0.1], { cam: [[1.0, 960, 540], [1.06, 1000, 520]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gSkyDay)"/>
      <path d="M-200 1000 Q960 900 2200 1000 L2200 1300 L-200 1300Z" fill="#7aa7c9" opacity=".6"/>
      <g transform="translate(420 300)"><g id="${id}bal"><path d="M0 -240 C-120 -240 -150 -120 -110 -20 C-80 50 -30 90 0 120 C30 90 80 50 110 -20 C150 -120 120 -240 0 -240Z" fill="#f2f4f8" stroke="${OL}" stroke-width="6"/>
        <path d="M0 120 L0 260" stroke="${OL}" stroke-width="4"/><rect x="-40" y="260" width="80" height="60" fill="#c9cfd8" stroke="${OL}" stroke-width="5"/></g></g>
      <circle cx="1240" cy="540" r="380" fill="#03121a" stroke="#22d3ee" stroke-width="10"/>
      <g transform="translate(1240 600)"><g id="${id}hand">
        <path d="M-90 220 L-80 40 C-120 20 -150 -60 -120 -80 C-100 -92 -70 -60 -60 -30 L-60 -170 C-60 -200 -20 -200 -20 -170 L-20 -60 L-10 -210 C-10 -240 30 -240 30 -210 L30 -60 L50 -190 C52 -220 90 -216 88 -186 L74 -50 L100 -150 C108 -178 140 -170 134 -140 L110 10 C100 80 80 120 70 220Z" fill="#22d3ee" fill-opacity=".25" stroke="#22d3ee" stroke-width="7"/>
        <path d="M-40 200 L-40 40 M10 200 L10 -150 M50 200 L60 -130 M90 200 L110 -100" stroke="#22d3ee" stroke-width="5" opacity=".6"/></g></g>
      ${big(id + "t", 1240, 1010, "2× ITS SIZE", 96, "w")}`,
    upd(lt) { const k = sm(0.8, 4.0, lt); tf(id + "hand", `scale(${(1 + k * 0.75).toFixed(3)} ${(1 + k * 0.5).toFixed(3)})`); tf(id + "bal", `translate(0 ${-lt * 14})`); pop(id + "t", lt, 3.2); },
  }));

  // S6 — first spacewalker stuck outside
  scene([1, 7, -0.1], { cam: [[1.08, 900, 560], [1.0, 960, 540]] }, (id) => ({
    svg: `${space(12)}${earth(id + "e", 260, 1500, 760)}
      <g transform="translate(1260 500) rotate(-12)">
        <rect x="-60" y="-120" width="520" height="240" rx="110" fill="url(#gMetal)" stroke="${OL}" stroke-width="9"/>
        <path d="M-60 -70 L-300 -60 L-300 60 L-60 70Z" fill="#cdbf9a" stroke="${OL}" stroke-width="8"/>
        ${[0, 1, 2, 3].map((i) => `<path d="M${-90 - i * 55} -66 L${-90 - i * 55} 66" stroke="#9d8e68" stroke-width="6"/>`).join("")}
        <ellipse cx="-300" cy="0" rx="22" ry="62" fill="#0d0a12" stroke="${OL}" stroke-width="6"/></g>
      <g transform="translate(700 610)"><g id="${id}a"><g transform="scale(.82)">${astro(id + "s", { suit: "#e9e4d8", suitD: "#bdb39c" })}</g></g></g>
      ${big(id + "t", 700, 200, "STUCK OUTSIDE", 100, "s")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.6); const p = Math.sin(lt * 5) * (0.5 + 0.5 * sm(0.5, 1.5, lt)); tf(id + "a", `translate(${p * 14} 0) rotate(${-8 + p * 5}) scale(${(1.08 + 0.04 * Math.sin(lt * 3)).toFixed(3)} ${(1.05).toFixed(3)})`); pop(id + "t", lt, Wd(1, 7, 9) - T(1, 7, -0.1)); },
  }));

  // S7 — drowning... in space
  scene([1, 8, -0.1], { cam: [[1.0, 960, 540], [1.22, 960, 520]] }, (id) => ({
    svg: `${space(13)}
      <g transform="translate(960 560)"><circle r="360" fill="#eef1f6" stroke="${OL}" stroke-width="12"/>
        <clipPath id="${id}vc"><ellipse rx="270" ry="230"/></clipPath><ellipse rx="270" ry="230" fill="#14223a" stroke="${OL}" stroke-width="10"/>
        <g clip-path="url(#${id}vc)"><g transform="translate(0 60) scale(.72)">${(window.XR && XR.person) ? XR.person(id + "p", 1, { hairStyle: "short", hair: "#2a1a10", shirt: "#e9eef5" }) : ""}</g>
          <path id="${id}w" d="" fill="url(#gWater)"/></g>
        <path d="M-200 -160 C-120 -220 60 -230 160 -180" stroke="#cfe9ff" stroke-width="14" fill="none" opacity=".45" stroke-linecap="round"/></g>
`,
    over: big(id + "t", 960, 1010, "IN SPACE", 110, "c"),
    upd(lt) {
      if (window.XR && XR.personLife) XR.personLife(id + "p", lt, { lid: sm(1.5, 3.0, lt) * 0.6, brow: 0.8, open: 0, smile: -0.5 });
      const lvl = 260 - sm(0.2, 3.6, lt) * 330; let dd = `M-300 300 L-300 ${lvl}`;
      for (let x = -300; x <= 300; x += 20) dd += ` L${x} ${(lvl + Math.sin(x * 0.03 + lt * 3) * 14).toFixed(1)}`;
      set(id + "w", "d", dd + " L300 300Z"); pop(id + "t", lt, Wd(1, 8, 4) - T(1, 8, -0.1));
    },
  }));

  // S8 — three men never made it home: a capsule on the steppe at dusk
  scene([1, 9, -0.1], { cam: [[1.0, 960, 560], [1.08, 1060, 600]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gDusk)"/>
      <circle cx="1460" cy="640" r="120" fill="#ffd9a0" opacity=".85"/>
      <path d="M-200 700 Q600 660 1200 690 T2200 700 L2200 1300 L-200 1300Z" fill="#5e4520"/>
      <path d="M-200 760 Q700 730 2200 770 L2200 1300 L-200 1300Z" fill="#3e2c14"/>
      <g transform="translate(1100 726) scale(.8)">${LF.soyuz(id + "sz")}
        <path d="M150 10 C260 -30 400 0 520 40" stroke="#e86a3a" stroke-width="14" fill="none" opacity=".85"/></g>
      <g id="${id}grass">${[...Array(40)].map((_, i) => `<path d="M${-100 + i * 55} 1080 q8 -70 ${4 + (i % 3) * 6} -120" stroke="#2a1c0a" stroke-width="6" fill="none"/>`).join("")}</g>
      ${big(id + "t", 960, 220, "NEVER MADE IT HOME", 96, "w")}`,
    upd(lt) { tf(id + "grass", `skewX(${(Math.sin(lt * 1.3) * 3).toFixed(2)})`); op(id + "t", sm(0.6, 1.2, lt)); },
  }));

  // S9 — we X-ray all of it
  scene([1, 10, -0.1], { cam: [[1.0, 960, 540], [1.06, 960, 520]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/>
      <g opacity=".18">${[...Array(30)].map((_, i) => `<path d="M${i * 70} -100 L${i * 70} 1200" stroke="#22d3ee" stroke-width="2"/>`).join("")}${[...Array(18)].map((_, i) => `<path d="M-100 ${i * 70} L2100 ${i * 70}" stroke="#22d3ee" stroke-width="2"/>`).join("")}</g>
      <g transform="translate(560 560) scale(.82)"><g id="${id}b">${xbody(id + "x")}</g></g>
      <rect id="${id}scan" x="200" y="0" width="720" height="10" fill="#22d3ee" filter="url(#glow)"/>
      ${big(id + "t", 1340, 470, "SPACE WITHOUT", 120, "w")}${big(id + "t2", 1340, 610, "A SUIT", 150, "c")}
      ${mono(id + "s", 1340, 690, "SECOND BY SECOND", 40, "#ffffff", "middle")}`,
    upd(lt) { const y = 60 + ((lt * 380) % 1000); set(id + "scan", "y", y.toFixed(1)); pop(id + "t", lt, 0.3); pop(id + "t2", lt, 0.6); op(id + "s", sm(Wd(1, 10, 9) - T(1, 10, -0.1), Wd(1, 10, 9) - T(1, 10, -0.1) + 0.4, lt));
      const hb = 1 + 0.08 * Math.max(0, Math.sin(lt * 7.5)); tf(id + "xheart", `translate(14 22) scale(${hb.toFixed(3)})`); },
  }));

  // S10 — the mistake before second one: the airlock alarm
  scene([1, 11, -0.1], { cam: [[1.0, 960, 540], [1.15, 960, 500]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1a1d26"/>
      <rect x="560" y="140" width="800" height="800" rx="40" fill="#2a2f3c" stroke="${OL}" stroke-width="12"/>
      <rect x="640" y="220" width="640" height="640" rx="320" fill="#3a4152" stroke="${OL}" stroke-width="10"/>
      <circle cx="960" cy="540" r="250" fill="#0b0f1e" stroke="${OL}" stroke-width="10"/><clipPath id="${id}pc"><circle cx="960" cy="540" r="250"/></clipPath><g clip-path="url(#${id}pc)"><g transform="translate(710 290)">${LF.stars(4, 70, 500, 500, 0)}</g></g>
      <g fill="#ffcf3a">${[...Array(8)].map((_, i) => `<path d="M${560 + i * 100} 950 l50 0 l-40 60 l-50 0Z"/>`).join("")}</g>
      <circle id="${id}lamp" cx="960" cy="90" r="60" fill="#ff3b3b" stroke="${OL}" stroke-width="8"/>
      <circle id="${id}glow" cx="960" cy="90" r="500" fill="url(#gGlowR)"/>
      ${big(id + "t", 1600, 560, "0:00", 150, "r")}`,
    upd(lt) { const a = 0.35 + 0.65 * Math.max(0, Math.sin(lt * 6)); op(id + "glow", a); op(id + "lamp", 0.5 + a * 0.5); pop(id + "t", lt, 1.2); },
  }));
})();
