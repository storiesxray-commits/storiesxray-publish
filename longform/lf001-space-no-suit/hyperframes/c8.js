// Chapter 8 — THE ONLY THREE (Soyuz 11, June 1971). Respectful: no bodies, no faces of the real crew.
(function () {
  const { scene, T, Wd, sm, clamp, lerp, eo, eio, set, tf, op, txt, pop, big, mono, space, earth, earthLife, you, xbody, astro, OL } = LF;
  const FIG = (id, o) => (window.XR ? XR.fig(id, 1, o) : "");
  // Soyuz stack: orbital module (sphere), descent module (bell), service module (cylinder) — horizontal, nose left
  const stack = (id) => `<g id="${id}">
      <g id="${id}om"><circle cx="-260" cy="0" r="110" fill="#5a7a4a" stroke="${OL}" stroke-width="8"/><circle cx="-300" cy="-30" r="20" fill="#1b2a44" stroke="${OL}" stroke-width="5"/></g>
      <g id="${id}dm"><g transform="translate(-60 0) rotate(90) scale(.75)">${LF.soyuz(id + "b")}</g></g>
      <g id="${id}sm"><rect x="90" y="-100" width="300" height="200" rx="20" fill="#5a7a4a" stroke="${OL}" stroke-width="8"/><path d="M390 -100 L520 -380 L540 -380 L410 -100Z M390 100 L520 380 L540 380 L410 100Z" fill="#2a4a8a" stroke="${OL}" stroke-width="6"/></g></g>`;
  const salyut = `<g><rect x="-420" y="-90" width="460" height="180" rx="30" fill="#c9cfd8" stroke="${OL}" stroke-width="8"/><rect x="40" y="-130" width="360" height="260" rx="40" fill="#b3bac6" stroke="${OL}" stroke-width="8"/>
      <path d="M-300 -90 L-300 -330 L-180 -330 L-180 -90Z M-300 90 L-300 330 L-180 330 L-180 90Z M200 -130 L200 -360 L320 -360 L320 -130Z M200 130 L200 360 L320 360 L320 130Z" fill="#2a4a8a" stroke="${OL}" stroke-width="6"/></g>`;

  // S1 — of everyone who ever flew to space, only three died up there
  scene([8, 1, -0.05], { cam: [[1.0, 960, 540], [1.04, 960, 540]] }, (id) => {
    let g = ""; let n = 0;
    for (let r = 0; r < 8; r++) for (let c = 0; c < 22; c++) { const red = n === 70 || n === 71 || n === 72; g += `<g transform="translate(${170 + c * 75} ${200 + r * 90})"><g id="${id}i${n}" opacity="0"><circle cy="-18" r="14" fill="${red ? "#ff4d4d" : "#8fb8d8"}"/><path d="M-18 30 C-18 0 18 0 18 30Z" fill="${red ? "#ff4d4d" : "#8fb8d8"}"/></g></g>`; n++; }
    return { svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#05060d"/>${g}${big(id + "t", 960, 1000, "ONLY THREE DIED IN SPACE", 90, "r")}`,
      upd(lt, d, t) { for (let i = 0; i < 176; i++) { const red = i >= 70 && i <= 72; const a = sm(i * 0.012, i * 0.012 + 0.3, lt); op(id + "i" + i, red ? a : a * (1 - 0.7 * sm(Wd(8, 1, 10), Wd(8, 1, 11), t))); } pop(id + "t", t - Wd(8, 1, 10), 0); } };
  });

  // S2 — not on a spacewalk: inside their own capsule, minutes from home
  scene([8, 2, -0.05], { cam: [[1.0, 960, 540], [1.1, 960, 560]] }, (id) => ({
    svg: `${space(181)}${earth(id + "e", 960, 1700, 1100)}<g transform="translate(960 470) rotate(-4)"><g transform="scale(1.1)">${stack(id + "s")}</g></g>
      ${big(id + "a", 960, 160, "INSIDE THEIR CAPSULE", 96, "w")}${big(id + "b", 960, 960, "MINUTES FROM HOME", 96, "s")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.5); pop(id + "a", t - Wd(8, 2, 4), 0); pop(id + "b", t - Wd(8, 2, 8), 0); },
  }));

  // S3 — June 1971: three cosmonauts return from 22 days aboard Salyut 1, the first space station
  scene([8, 3, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 520]] }, (id) => {
    const names = [["GEORGY", "DOBROVOLSKY", 6], ["VLADISLAV", "VOLKOV", 8], ["VIKTOR", "PATSAYEV", 11]];
    return {
      svg: `${space(182)}${earth(id + "e", 1600, 1700, 1000)}<g transform="translate(560 420) scale(.8)">${salyut}<g transform="translate(-700 0) scale(.6)">${stack(id + "s")}</g></g>
        ${names.map((nm, i) => `<g transform="translate(${1180 + i * 0} ${260 + i * 150})"><g id="${id}n${i}" opacity="0"><rect x="0" y="-60" width="560" height="120" rx="14" fill="#0d1220" stroke="#22d3ee" stroke-width="5"/>
          <text x="30" y="-12" font-family="PlexMono" font-weight="700" font-size="28" fill="#22d3ee">${nm[0]}</text><text x="30" y="40" font-family="Anton" font-size="52" fill="#fff">${nm[1]}</text></g></g>`).join("")}
        ${big(id + "d", 1460, 830, "22 DAYS · SALYUT 1", 84, "s")}${mono(id + "f", 1460, 900, "THE FIRST SPACE STATION", 36, "#ffffff", "middle")}`,
      over: LF.stamp(id + "st", "JUNE 1971", "SOYUZ 11"),
      upd(lt, d, t) { earthLife(id + "e", t, 0.4); LF.stampLife(id + "st", lt, "JUNE 1971", "SOYUZ 11", 0.05); names.forEach((nm, i) => op(id + "n" + i, sm(Wd(8, 3, nm[2]) - 0.1, Wd(8, 3, nm[2]) + 0.3, t)));
        pop(id + "d", t - Wd(8, 3, 17), 0); op(id + "f", sm(Wd(8, 3, 23), Wd(8, 3, 24), t)); },
    };
  });

  // S4 — the first crew ever to live on a space station (inside)
  scene([8, 4, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#2a3a3a"/><path d="M-200 -200 L400 200 L1520 200 L2120 -200Z" fill="#3a4a48"/><path d="M-200 1300 L400 880 L1520 880 L2120 1300Z" fill="#1e2a2a"/>
      <rect x="400" y="200" width="1120" height="680" fill="#324240" stroke="${OL}" stroke-width="8"/>${[...Array(6)].map((_, i) => `<rect x="${440 + i * 180}" y="240" width="140" height="90" rx="8" fill="#4a5a58" stroke="${OL}" stroke-width="5"/><circle cx="${470 + i * 180}" cy="285" r="10" fill="${["#ff4d4d", "#7dffa6", "#ffcf3a"][i % 3]}"/>`).join("")}
      ${[0, 1, 2].map((i) => `<g transform="translate(${620 + i * 340} ${740 - (i % 2) * 60})"><g id="${id}f${i}"><g transform="scale(.75)">${FIG(id + "p" + i, { shirt: ["#3a6a9a", "#5a7a4a", "#7a5a3a"][i], pants: "#33405a", hairStyle: ["short", "bald", "curly"][i], hair: "#3a2416" })}</g></g></g>`).join("")}
      ${big(id + "t", 960, 1010, "THE FIRST CREW TO LIVE ON ONE", 84, "w")}`,
    upd(lt, d, t) { for (let i = 0; i < 3; i++) { tf(id + "f" + i, `translate(0 ${Math.sin(lt * 0.9 + i) * 16}) rotate(${Math.sin(lt * 0.6 + i * 2) * 8})`); if (window.XR) XR.figLife(id + "p" + i, lt + i, { mode: "stand", arms: { A: [-60 + 20 * Math.sin(lt + i), -20], B: [50, -30] } }); } pop(id + "t", lt, 0.3); },
  }));

  // S5 — flying without pressure suits: no room for them
  scene([8, 5, -0.05], { cam: [[1.0, 960, 560], [1.08, 960, 560]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1a1712"/><path d="M360 980 C360 600 520 260 960 220 C1400 260 1560 600 1560 980Z" fill="#4a4030" stroke="${OL}" stroke-width="12"/>
      ${[0, 1, 2].map((i) => `<g transform="translate(${660 + i * 300} 720)"><path d="M-100 -160 L100 -160 L110 120 L-110 120Z" fill="#8a7a62" stroke="${OL}" stroke-width="8"/><rect x="-120" y="110" width="240" height="40" rx="10" fill="#6b5a44" stroke="${OL}" stroke-width="7"/></g>`).join("")}
      <g transform="translate(1600 420)"><g id="${id}x" opacity="0"><g transform="scale(.45)">${astro(id + "a", { suit: "#e7e9ee", suitD: "#b0b6c2" })}</g><path d="M-120 -200 L120 160 M120 -200 L-120 160" stroke="#ff3b3b" stroke-width="22" stroke-linecap="round"/></g></g>
      ${big(id + "t", 960, 160, "NO PRESSURE SUITS", 110, "r")}${mono(id + "s", 960, 240, "THREE SEATS · NO ROOM FOR SUITS", 38, "#ffffff", "middle")}`,
    upd(lt, d, t) { pop(id + "t", t - Wd(8, 5, 2), 0); op(id + "x", sm(Wd(8, 5, 3), Wd(8, 5, 4), t)); op(id + "s", sm(Wd(8, 5, 11), Wd(8, 5, 12), t)); },
  }));

  // S6 — on the way down, the capsule separates
  scene([8, 6, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `${space(183)}${earth(id + "e", 960, 1800, 1150)}<g transform="translate(960 460)">${stack(id + "s")}<circle id="${id}fl1" cx="-160" cy="0" r="80" fill="url(#gGlowW)" opacity="0"/><circle id="${id}fl2" cx="40" cy="0" r="80" fill="url(#gGlowW)" opacity="0"/></g>
      ${big(id + "t", 960, 170, "SEPARATION", 110, "w")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.5); const s = Wd(8, 6, 6); const k = eo(clamp((t - s) / 2.2)); tf(id + "som", `translate(${-k * 300} ${-k * 80}) rotate(${-k * 30})`); tf(id + "ssm", `translate(${k * 300} ${-k * 60}) rotate(${k * 20})`);
      const f = Math.max(0, 1 - Math.abs(t - s) / 0.35); op(id + "fl1", f); op(id + "fl2", f); pop(id + "t", t - s, 0); },
  }));

  // valve close-up (shared drawing)
  const valve = (id) => `<g transform="translate(760 560)"><rect x="-300" y="-90" width="600" height="180" rx="30" fill="#6b5a44" stroke="${OL}" stroke-width="10"/><circle r="140" fill="#8e99a8" stroke="${OL}" stroke-width="10"/><circle r="70" fill="#05060d"/>
      <g id="${id}flap"><rect x="-130" y="-16" width="260" height="32" rx="10" fill="#c0392b" stroke="${OL}" stroke-width="7"/></g></g>`;

  // S7 — a small valve jerks open
  scene([8, 7, -0.05], { cam: [[1.0, 960, 540], [1.12, 860, 560]], shake: [0, 0, 0] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#120e0a"/>${valve(id)}${big(id + "t", 1460, 560, "VALVE: OPEN", 120, "r")}`,
    upd(lt, d, t) { const o = Wd(8, 7, 7); const k = eo(clamp((t - o) / 0.25)); tf(id + "flap", `rotate(${(k * 90).toFixed(1)})`); pop(id + "t", t - o, 0); },
  }));

  // S8 — meant to open near the ground (~4 km), it opened in space
  scene([8, 8, -0.05], { cam: [[1.0, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gSkyDay)"/><rect x="-200" y="980" width="2400" height="400" fill="url(#gSteppe)"/>
      <rect x="300" y="120" width="40" height="860" fill="#0d1220" stroke="#fff" stroke-width="4"/>
      <g transform="translate(320 900)"><path d="M0 0 L80 0" stroke="#7dffa6" stroke-width="10"/></g>${mono(id + "a", 430, 912, "MEANT TO OPEN: ~4 KM", 38, "#0d1220")}
      <g transform="translate(320 150)"><path d="M0 0 L80 0" stroke="#ff4d4d" stroke-width="10"/></g>${mono(id + "b", 430, 162, "OPENED HERE: STILL IN SPACE", 38, "#ffffff")}
      <g transform="translate(1400 600)"><g id="${id}c"><g transform="scale(.6)">${LF.soyuz(id + "sz")}</g></g></g>`,
    upd(lt, d, t) { op(id + "a", sm(Wd(8, 8, 9), Wd(8, 8, 11), t)); op(id + "b", sm(T(8, 9), T(8, 9) + 0.4, t)); tf(id + "c", `translate(0 ${Math.sin(lt) * 10})`); },
  }));

  // S9 — the cabin air starts rushing out
  scene([8, 9, -0.05], { cam: [[1.0, 960, 540], [1.08, 900, 560]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1a1712"/><path d="M260 980 C260 560 460 220 960 180 C1460 220 1660 560 1660 980Z" fill="#4a4030" stroke="${OL}" stroke-width="12"/>
      <g transform="translate(1300 860)"><circle r="40" fill="#05060d" stroke="#8e99a8" stroke-width="10"/></g>
      ${[...Array(36)].map((_, i) => `<circle id="${id}p${i}" r="8" fill="#dfeaff"/>`).join("")}
      ${big(id + "t", 960, 120, "THE AIR RUSHES OUT", 100, "r")}`,
    upd(lt, d, t) { const r = LF.rand(5); for (let i = 0; i < 36; i++) { const x0 = 400 + r() * 1100, y0 = 300 + r() * 600, sp = 0.4 + r() * 0.6; const k = ((lt * sp + r()) % 1); const x = lerp(x0, 1300, eio(k)), y = lerp(y0, 860, eio(k)); set(id + "p" + i, "cx", x.toFixed(1)); set(id + "p" + i, "cy", y.toFixed(1)); op(id + "p" + i, (1 - k) * 0.9); }
      pop(id + "t", t - Wd(8, 9, 10), 0); },
  }));

  // S10 — the valve is under a seat: hard to reach, impossible to close in time
  scene([8, 10, -0.05], { cam: [[1.0, 960, 540], [1.06, 900, 580]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/>
      <g transform="translate(640 480)"><path d="M-260 -260 L260 -260 L280 160 L-280 160Z" fill="#22d3ee" fill-opacity=".08" stroke="#22d3ee" stroke-width="6"/><rect x="-300" y="150" width="600" height="60" rx="14" fill="#22d3ee" fill-opacity=".1" stroke="#22d3ee" stroke-width="6"/>
        <g transform="translate(0 330)"><circle r="56" fill="#ff4d4d" fill-opacity=".3" stroke="#ff4d4d" stroke-width="8"/><rect x="-50" y="-10" width="100" height="20" rx="6" fill="#ff4d4d"/></g></g>
      ${big(id + "a", 1420, 360, "UNDER A SEAT", 90, "w")}${big(id + "b", 1420, 520, "HARD TO REACH", 90, "s")}${big(id + "c", 1420, 680, "NO TIME", 110, "r")}`,
    upd(lt, d, t) { pop(id + "a", t - Wd(8, 10, 3), 0); pop(id + "b", t - Wd(8, 10, 6), 0); pop(id + "c", t - Wd(8, 10, 9), 0); },
  }));

  // S11 — according to some accounts, Patsayev got it partly closed before he passed out
  scene([8, 11, -0.05], { cam: [[1.0, 960, 540], [1.1, 860, 560]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#120e0a"/>${valve(id)}
      <g transform="translate(760 330)"><g id="${id}hand"><path d="M-40 -400 L-40 -60 C-70 -40 -70 10 -40 20 L40 20 C70 10 70 -40 40 -60 L40 -400Z" fill="#f2c29b" stroke="${OL}" stroke-width="8"/></g></g>
      ${mono(id + "a", 1480, 420, "ACCORDING TO SOME ACCOUNTS", 32, "#ffcf3a", "middle")}${big(id + "t", 1480, 560, "PARTLY CLOSED", 110, "w")}`,
    upd(lt, d, t) { const k = sm(Wd(8, 11, 5), Wd(8, 11, 10), t); tf(id + "hand", `translate(0 ${(-200 + k * 140).toFixed(1)})`); tf(id + "flap", `rotate(${(90 - k * 40).toFixed(1)})`); op(id + "a", sm(0.1, 0.5, lt)); pop(id + "t", t - Wd(8, 11, 9), 0);
      op(id + "hand", 1 - sm(Wd(8, 11, 12), Wd(8, 11, 14) + 0.5, t) * 0.7); },
  }));

  // S12 — you already know what the next fifteen seconds feel like
  scene([8, 12, -0.05], { cam: [[1.0, 960, 540], [1.15, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#020309"/>${big(id + "c", 960, 640, "0:15", 360, "w")}`,
    upd(lt) { const s = Math.max(0, 15 - Math.floor(lt * 3.2)); txt(id + "cT", `0:${String(s).padStart(2, "0")}`); op(id + "c", 0.9 - 0.6 * sm(0, 4.5, lt)); },
  }));

  // S13 — the capsule kept going: reentry, parachute, a perfect landing
  scene([8, 13, -0.05], { cam: [[1.0, 960, 540], [1.0, 960, 540]] }, (id) => {
    const P1 = Wd(8, 13, 8), P2 = Wd(8, 13, 11), P3 = Wd(8, 13, 13);
    return {
      svg: `<rect id="${id}sky" x="-200" y="-200" width="2400" height="1500" fill="url(#gSkyDay)"/><rect id="${id}gr" x="-200" y="1400" width="2400" height="400" fill="url(#gSteppe)"/>
        <g transform="translate(960 300)"><g id="${id}c"><g id="${id}ch" opacity="0"><path d="M-260 -380 C-260 -560 260 -560 260 -380Z" fill="#ff7a2a" stroke="${OL}" stroke-width="8"/><path d="M-130 -380 C-130 -540 130 -540 130 -380" fill="#fff" opacity=".6"/><path d="M-260 -380 L-60 -150 M260 -380 L60 -150 M0 -380 L0 -150" stroke="${OL}" stroke-width="4"/></g>
          <g id="${id}fire"><path d="M-170 0 C-200 -160 -100 -380 0 -460 C100 -380 200 -160 170 0Z" fill="url(#gFire)" opacity=".9" transform="translate(0 -60)"/><ellipse cx="0" cy="10" rx="150" ry="50" fill="#ffb347" opacity=".9" filter="url(#blur6)"/></g>
          <g transform="scale(.8)">${LF.soyuz(id + "sz")}</g></g></g>
        ${big(id + "t", 960, 1000, "LANDED EXACTLY AS PLANNED", 84, "w")}`,
      upd(lt, d, t) { op(id + "fire", sm(T(8, 13), T(8, 13) + 0.5, t) * (1 - sm(P2 - 0.5, P2, t))); op(id + "ch", sm(P2 - 0.2, P2 + 0.4, t));
        const y = lerp(-80, 820, sm(P2, P3 + 1.0, t)); tf(id + "c", `translate(0 ${y.toFixed(1)}) rotate(${(Math.sin(lt * 1.5) * 4 * (1 - sm(P3, P3 + 1, t))).toFixed(1)})`);
        set(id + "gr", "y", lerp(1400, 960, sm(P2, P3 + 1.0, t)).toFixed(1)); pop(id + "t", t - P3, 0); },
    };
  });

  // S14 — the recovery team ran up and knocked on the hatch
  scene([8, 14, -0.05], { cam: [[1.0, 960, 560], [1.08, 1100, 600]], textInCam: true }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gSkyDay)"/><rect x="-200" y="760" width="2400" height="600" fill="url(#gSteppe)"/>
      <g transform="translate(1300 800)"><g transform="scale(1.0)">${LF.soyuz(id + "sz")}</g><path d="M180 10 C360 -20 520 20 700 40" stroke="#ff7a2a" stroke-width="16" fill="none"/></g>
      ${[0, 1].map((i) => `<g transform="translate(0 ${880 + i * 30})"><g id="${id}r${i}"><g transform="scale(.7)">${FIG(id + "f" + i, { shirt: ["#4a5a3a", "#3a4a5a"][i], pants: "#2a2f3a", hairStyle: "short", hair: "#2a1a10", hat: "cap", hatC: "#3a4a2a" })}</g></g></g>`).join("")}
      <g id="${id}k" opacity="0">${big(id + "kk", 1160, 560, "KNOCK", 70, "w")}</g>`,
    upd(lt, d, t) { for (let i = 0; i < 2; i++) { const k = sm(0, Wd(8, 14, 4) - T(8, 14) + 0.4, lt); const x = lerp(-200 - i * 160, 1040 - i * 150, k); tf(id + "r" + i, `translate(${x.toFixed(1)} 0)`);
        if (window.XR) XR.figLife(id + "f" + i, lt + i * 0.3, k < 0.98 ? { mode: "run" } : { mode: "stand", arms: { A: i ? [10, -10] : [-100 + 30 * Math.max(0, Math.sin(lt * 14)), -60], B: [10, -10] } }); }
      op(id + "k", sm(Wd(8, 14, 6), Wd(8, 14, 6) + 0.1, t) * (1 - sm(d - 0.5, d, lt))); },
  }));

  // S15 — nobody answered
  scene([8, 15, -0.05], { cam: [[1.0, 960, 560], [1.12, 960, 600]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="url(#gDusk)"/><rect x="-200" y="760" width="2400" height="600" fill="#3e2c14"/>
      <g transform="translate(960 820) scale(1.4)">${LF.soyuz(id + "sz")}</g>
      <g id="${id}grass">${[...Array(44)].map((_, i) => `<path d="M${-120 + i * 50} 1090 q8 -80 ${4 + (i % 3) * 6} -140" stroke="#2a1c0a" stroke-width="7" fill="none"/>`).join("")}</g>
      ${big(id + "t", 960, 230, "NOBODY ANSWERED.", 110, "w")}`,
    upd(lt) { tf(id + "grass", `skewX(${(Math.sin(lt * 1.1) * 3).toFixed(2)})`); op(id + "t", sm(0.2, 0.9, lt)); },
  }));
})();
