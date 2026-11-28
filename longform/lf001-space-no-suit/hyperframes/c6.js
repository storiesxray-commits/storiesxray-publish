// Chapter 6 — THE SUIT THAT TRIED TO KILL HIM (Leonov, 18 March 1965)
(function () {
  const { scene, T, Wd, sm, clamp, lerp, eo, eio, set, tf, op, txt, pop, big, mono, space, earth, earthLife, you, xbody, astro, OL } = LF;
  const LS = { suit: "#ece6d6", suitD: "#bfb59c", visor: "#d9a441" };
  // Voskhod-like capsule (sphere + service module) with a fabric airlock tube pointing left; origin = tube mouth
  const craft = (id) => `<g id="${id}">
      <rect x="380" y="-120" width="380" height="240" rx="40" fill="#8e99a8" stroke="${OL}" stroke-width="9"/>${[0, 1, 2].map((i) => `<path d="M${440 + i * 100} -120 L${440 + i * 100} 120" stroke="#6b7686" stroke-width="7"/>`).join("")}
      <circle cx="280" cy="0" r="170" fill="url(#gMetal)" stroke="${OL}" stroke-width="10"/><circle cx="300" cy="-60" r="34" fill="#1b2a44" stroke="${OL}" stroke-width="7"/>
      <path d="M140 -70 L0 -64 L0 64 L140 70Z" fill="#d8cba6" stroke="${OL}" stroke-width="8"/>${[0, 1, 2, 3].map((i) => `<path d="M${120 - i * 32} -66 L${120 - i * 32} 66" stroke="#a8996f" stroke-width="5"/>`).join("")}
      <ellipse cx="0" cy="0" rx="18" ry="64" fill="#0d0a12" stroke="${OL}" stroke-width="6"/></g>`;

  // S1 — March 18, 1965
  scene([6, 1, -0.05], { cam: [[1.0, 960, 540], [1.08, 1000, 540]] }, (id) => ({
    svg: `${space(151)}${earth(id + "e", 600, 1700, 1000)}<g transform="translate(900 430) rotate(-8)">${craft(id + "c")}</g>`,
    over: LF.stamp(id + "s", "MAR 18, 1965", "VOSKHOD 2 · EARTH ORBIT"),
    upd(lt, d, t) { earthLife(id + "e", t, 0.4); LF.stampLife(id + "s", lt, "MAR 18, 1965", "VOSKHOD 2 · EARTH ORBIT", 0.05); },
  }));

  // S2 — Leonov crawls through a fabric airlock, inflated like a tent
  scene([6, 2, -0.05], { cam: [[1.4, 1020, 520], [1.3, 980, 520]] }, (id) => ({
    svg: `${space(152)}<g transform="translate(800 520)">${craft(id + "c")}
        <path d="M140 -66 L0 -60 L0 60 L140 66Z" fill="#d8cba6" opacity=".35"/>
        <g transform="translate(70 0) rotate(90) scale(.28)"><g id="${id}l">${astro(id + "a", LS)}</g></g></g>
      ${big(id + "t", 960, 230, "AN INFLATABLE AIRLOCK", 64, "w")}`,
    upd(lt, d, t) { const k = sm(0.5, d - 0.5, lt); tf(id + "l", `translate(0 ${(-k * 420).toFixed(1)})`); pop(id + "t", t - Wd(6, 2, 7), 0); },
  }));

  // S3 — and he lets go
  scene([6, 3, -0.05], { cam: [[1.1, 840, 520], [1.0, 800, 520]] }, (id) => ({
    svg: `${space(153)}<g transform="translate(1100 520) rotate(-6)">${craft(id + "c")}</g>
      <path id="${id}teth" d="" stroke="#e8e2d0" stroke-width="6" fill="none"/>
      <g transform="translate(700 520)"><g id="${id}l"><g transform="scale(.42)">${astro(id + "a", LS)}</g></g></g>`,
    upd(lt) { const k = eo(clamp(lt / 2.5)); const x = 700 - k * 220, y = 520 - k * 40; tf(id + "l", `translate(${(-k * 220).toFixed(1)} ${(-k * 40).toFixed(1)}) rotate(${(-k * 25).toFixed(1)})`);
      set(id + "teth", "d", `M1100 520 Q${(900 - k * 100).toFixed(1)} ${(600 + k * 60).toFixed(1)} ${x.toFixed(1)} ${(y - 20).toFixed(1)}`); },
  }));

  // S4 — for the first time in history, a human floats free in space
  scene([6, 4, -0.05], { cam: [[1.6, 1180, 380], [1.0, 960, 540]], ease: eio }, (id) => ({
    svg: `${space(154)}${earth(id + "e", 960, 1650, 1150)}<g transform="translate(1180 380)"><g id="${id}l"><g transform="scale(.12)">${astro(id + "a", LS)}</g></g></g>
      ${big(id + "t", 960, 200, "FIRST HUMAN TO FLOAT FREE", 88, "w")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.3); tf(id + "l", `rotate(${(lt * 6).toFixed(1)})`); pop(id + "t", t - Wd(6, 4, 10), 0); },
  }));

  // S5 — so quiet he could hear his own heart beating
  scene([6, 5, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#020309"/>${LF.stars(155, 140)}
      <g transform="translate(960 470)"><g id="${id}h"><path d="M0 110 C-150 20 -170 -90 -90 -125 C-40 -145 0 -110 0 -80 C0 -110 40 -145 90 -125 C170 -90 150 20 0 110Z" fill="#ff4d6d" stroke="${OL}" stroke-width="10"/></g></g>
      ${mono(id + "q", 960, 760, "“SO QUIET HE COULD HEAR", 46, "#ffffff", "middle")}${mono(id + "q2", 960, 830, "HIS OWN HEART BEATING”", 46, "#ffffff", "middle")}`,
    upd(lt) { const p = (lt * 1.1) % 1; const b = 1 + 0.12 * Math.exp(-p * 14) + 0.07 * Math.exp(-Math.max(0, p - 0.2) * 14) * (p > 0.2 ? 1 : 0); tf(id + "h", `scale(${b.toFixed(3)})`); op(id + "q", sm(0.4, 1.0, lt)); op(id + "q2", sm(1.0, 1.6, lt)); },
  }));

  // S6 — but within minutes, something is wrong
  scene([6, 6, -0.05], { cam: [[1.0, 960, 540], [1.1, 960, 540]] }, (id) => ({
    svg: `${space(156, "#2a0508")}<g transform="translate(960 520)"><g id="${id}w"><path d="M0 -230 L230 170 L-230 170Z" fill="#ffcf3a" stroke="${OL}" stroke-width="14" stroke-linejoin="round"/><rect x="-18" y="-110" width="36" height="170" rx="12" fill="${OL}"/><circle cy="110" r="22" fill="${OL}"/></g></g>
      ${big(id + "t", 960, 950, "SOMETHING IS WRONG", 100, "r")}`,
    upd(lt) { pop(id + "w", lt, 0.1); op(id + "w", 0.6 + 0.4 * (Math.sin(lt * 9) > 0 ? 1 : 0)); pop(id + "t", lt, 0.6); },
  }));

  // S7 — his suit is inflating: pressurized inside, nothing outside, puffs up and goes stiff
  scene([6, 7, -0.05], { cam: [[1.0, 960, 560], [1.08, 960, 540]] }, (id) => {
    const arr = (n) => `<g id="${id}ar${n}"><path d="M0 0 L60 0" stroke="#ffcf3a" stroke-width="12" stroke-linecap="round"/><path d="M56 -18 L84 0 L56 18Z" fill="#ffcf3a"/></g>`;
    return {
      svg: `${space(157)}<g transform="translate(760 600)"><g id="${id}s">${astro(id + "a", LS)}</g>${[...Array(8)].map((_, i) => `<g transform="rotate(${i * 45}) translate(150 0)">${arr(i)}</g>`).join("")}</g>
        ${LF.card(1260, 250, 520, 200, "#0d1220", "#ffcf3a")}${mono(id + "i", 1300, 320, "INSIDE", 34, "#ffcf3a")}${big(id + "iv", 1300, 410, "PRESSURIZED", 70, "s", "start")}
        ${LF.card(1260, 500, 520, 200, "#0d1220")}${mono(id + "o", 1300, 570, "OUTSIDE", 34, "#22d3ee")}${big(id + "ov", 1300, 660, "NOTHING", 70, "c", "start")}
        ${big(id + "t", 1520, 880, "STIFF AS A BALLOON", 72, "w")}`,
      upd(lt, d, t) { const k = sm(Wd(6, 7, 3) - 0.3, Wd(6, 8, 16), t); tf(id + "s", `scale(${(1 + 0.28 * k).toFixed(3)} ${(1 + 0.14 * k).toFixed(3)})`);
        for (let i = 0; i < 8; i++) { const q = (lt * 0.9 + i * 0.13) % 1; tf(id + "ar" + i, `translate(${(q * 120 + k * 60).toFixed(1)} 0)`); op(id + "ar" + i, Math.sin(q * Math.PI) * sm(T(6, 8), T(6, 8) + 0.5, t)); }
        pop(id + "iv", t - Wd(6, 8, 1), 0); op(id + "i", sm(T(6, 8), T(6, 8) + 0.3, t)); pop(id + "ov", t - Wd(6, 8, 4), 0); op(id + "o", sm(Wd(6, 8, 3), Wd(6, 8, 4), t)); pop(id + "t", t - Wd(6, 8, 15), 0); },
    };
  });

  // S8 — fingers pull away from the glove tips; can't reach the camera switch on his leg
  scene([6, 9, -0.05], { cam: [[1.0, 960, 540], [1.04, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/>
      <g transform="translate(620 560)"><path d="M-170 300 L-160 40 C-230 10 -260 -90 -200 -120 C-160 -140 -120 -90 -110 -50 L-110 -270 C-110 -320 -40 -320 -40 -270 L-40 -90 L-20 -320 C-20 -370 50 -370 50 -320 L50 -90 L80 -300 C84 -350 150 -344 146 -296 L120 -70 L170 -230 C184 -276 240 -262 230 -214 L190 20 C170 140 140 200 130 300Z" fill="#ece6d6" stroke="${OL}" stroke-width="10"/>
        <g id="${id}hand" opacity=".9"><path d="M-110 260 L-100 60 C-140 40 -160 -30 -130 -50 C-110 -60 -90 -30 -80 -10 L-80 -150 C-80 -180 -40 -180 -40 -150 L-40 -40 L-26 -180 C-26 -210 16 -210 16 -180 L16 -40 L36 -160 C40 -190 80 -186 78 -156 L64 -30 L96 -120 C104 -146 136 -140 130 -110 L110 30 C100 100 80 160 74 260Z" fill="#22d3ee" fill-opacity=".3" stroke="#22d3ee" stroke-width="7"/></g>
        ${[[-75, -265], [5, -315], [113, -290], [196, -220]].map((p, i) => `<g id="${id}gap${i}" opacity="0"><path d="M${p[0]} ${p[1]} l0 70" stroke="#ff4d4d" stroke-width="6" stroke-dasharray="8 8"/></g>`).join("")}</g>
      <g transform="translate(1400 600)"><rect x="-120" y="-300" width="240" height="600" rx="80" fill="#ece6d6" stroke="${OL}" stroke-width="10"/><rect x="-70" y="-40" width="140" height="100" rx="10" fill="#4a5366" stroke="${OL}" stroke-width="7"/><circle cx="0" cy="10" r="24" fill="#ff4d4d" stroke="${OL}" stroke-width="5"/>
        <g id="${id}x" opacity="0"><path d="M-60 -50 L60 70 M60 -50 L-60 70" stroke="#ff3b3b" stroke-width="18" stroke-linecap="round"/></g></g>
      ${mono(id + "l1", 620, 1010, "FINGERS PULLED FROM THE TIPS", 34, "#22d3ee", "middle")}${mono(id + "l2", 1400, 1010, "CAMERA SWITCH: OUT OF REACH", 34, "#ff4d4d", "middle")}`,
    upd(lt, d, t) { const k = sm(Wd(6, 9, 1), Wd(6, 9, 6), t); tf(id + "hand", `translate(0 ${(k * 70).toFixed(1)})`); for (let i = 0; i < 4; i++) op(id + "gap" + i, k); op(id + "l1", k);
      op(id + "x", sm(Wd(6, 9, 13), Wd(6, 9, 14), t)); op(id + "l2", sm(Wd(6, 9, 15), Wd(6, 9, 16), t)); },
  }));

  // S9 — back at the airlock: he doesn't fit
  scene([6, 10, -0.05], { cam: [[1.0, 960, 540], [1.15, 900, 540]] }, (id) => ({
    svg: `${space(158)}<g transform="translate(560 540)"><path d="M0 -230 L-600 -220 L-600 220 L0 230Z" fill="#d8cba6" stroke="${OL}" stroke-width="10"/><ellipse cx="0" cy="0" rx="50" ry="200" fill="#0d0a12" stroke="${OL}" stroke-width="10"/>
        <path id="${id}w" d="M0 -200 L0 200" stroke="#7dffa6" stroke-width="8" stroke-dasharray="20 12" opacity="0"/></g>
      <g transform="translate(1060 600) rotate(-90)"><g id="${id}l"><g transform="scale(.95)">${astro(id + "a", LS)}</g></g></g>
      <path id="${id}bw" d="M1060 180 L1060 1020" stroke="#ff4d4d" stroke-width="8" stroke-dasharray="20 12" opacity="0"/>
      ${big(id + "t", 1420, 200, "HE DOESN'T FIT", 110, "r")}`,
    upd(lt, d, t) { tf(id + "l", `scale(1.26 1.12) translate(${Math.sin(lt * 4) * 6} 0)`); op(id + "w", sm(Wd(6, 10, 7), Wd(6, 10, 8), t)); op(id + "bw", sm(Wd(6, 10, 12), Wd(6, 10, 13), t)); pop(id + "t", t - Wd(6, 11, 1), 0); },
  }));

  // S10 — outside, too big to get back in, with the clock running
  scene([6, 12, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 540]] }, (id) => ({
    svg: `${space(159)}${earth(id + "e", 1500, 1300, 700)}<g transform="translate(620 540)"><g id="${id}l"><g transform="scale(.6)">${astro(id + "a", LS)}</g></g></g>
      <g transform="translate(1340 380)"><rect x="-300" y="-50" width="600" height="100" rx="20" fill="#0d1220" stroke="#ffcf3a" stroke-width="6"/><rect id="${id}bar" x="-284" y="-34" width="568" height="68" rx="12" fill="#ffcf3a"/></g>
      ${mono(id + "x", 1340, 520, "CLOCK RUNNING", 38, "#ffcf3a", "middle")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.4); const q = 1 - 0.7 * clamp(lt / d); set(id + "bar", "width", (568 * q).toFixed(1)); set(id + "bar", "fill", q < 0.5 ? "#ff4d4d" : "#ffcf3a"); tf(id + "l", `rotate(${Math.sin(lt * 2) * 6})`); op(id + "x", sm(Wd(6, 12, 15), Wd(6, 12, 16), t)); },
  }));

  // S11 — Leonov decides on his own, without telling anyone on the ground
  scene([6, 13, -0.05], { cam: [[1.08, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#120c1e"/>
      <g transform="translate(560 560)"><circle r="300" fill="#141a2e" stroke="#22d3ee" stroke-width="6"/><clipPath id="${id}pc"><circle r="294"/></clipPath><g clip-path="url(#${id}pc)"><g transform="translate(0 30) scale(.72)">${window.XR ? XR.person(id + "p", 1, { hairStyle: "short", hair: "#5a3a1a", shirt: "#ece6d6" }) : ""}</g></g></g>
      <g transform="translate(1340 520)"><rect x="-200" y="-140" width="400" height="280" rx="24" fill="#4a5366" stroke="${OL}" stroke-width="9"/><circle cx="-90" r="70" fill="#2b2f3a" stroke="${OL}" stroke-width="6"/><path d="M200 -140 L250 -260" stroke="${OL}" stroke-width="10"/>
        <rect x="10" y="-60" width="160" height="80" rx="8" fill="#0b1a24"/><path d="M20 -20 L160 -20" stroke="#22d3ee" stroke-width="5"/>
        <g id="${id}x" opacity="0"><path d="M-240 -180 L240 180" stroke="#ff3b3b" stroke-width="20" stroke-linecap="round"/></g></g>
      ${big(id + "t", 1340, 820, "TELLS NO ONE", 100, "w")}`,
    upd(lt, d, t) { if (window.XR) XR.personLife(id + "p", lt, { brow: -0.6, smile: -0.2, open: 0, gaze: [6, 0] }); op(id + "x", sm(Wd(6, 13, 8), Wd(6, 13, 9), t)); pop(id + "t", t - Wd(6, 13, 9), 0); },
  }));

  // S12 — he opens a valve and starts letting air out of his suit
  scene([6, 14, -0.05], { cam: [[1.0, 960, 540], [1.2, 900, 560]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#ece6d6"/><rect x="-200" y="-200" width="2400" height="1500" fill="#bfb59c" opacity=".35"/>
      ${[...Array(8)].map((_, i) => `<path d="M-200 ${i * 160} L2200 ${i * 160 + 40}" stroke="#a89c80" stroke-width="8"/>`).join("")}
      <g transform="translate(900 560)"><circle r="170" fill="#8e99a8" stroke="${OL}" stroke-width="12"/><circle r="110" fill="#5b6575" stroke="${OL}" stroke-width="8"/>
        <g id="${id}k"><rect x="-150" y="-26" width="300" height="52" rx="20" fill="#c0392b" stroke="${OL}" stroke-width="8"/><circle r="40" fill="#d94a3a" stroke="${OL}" stroke-width="8"/></g></g>
      <g id="${id}jet">${[0, 1, 2, 3, 4, 5].map((i) => `<ellipse id="${id}j${i}" cx="1100" cy="460" rx="40" ry="20" fill="#fff" opacity=".8"/>`).join("")}</g>
      ${big(id + "t", 960, 1000, "LETTING AIR OUT", 100, "r")}`,
    upd(lt, d, t) { const k = sm(Wd(6, 14, 1), Wd(6, 14, 3) + 0.5, t); tf(id + "k", `rotate(${(-k * 90).toFixed(1)})`); for (let i = 0; i < 6; i++) { const q = (lt * 2 + i / 6) % 1; tf(id + "j" + i, `translate(${q * 500} ${-q * 200}) scale(${(0.5 + q * 2).toFixed(2)})`); op(id + "j" + i, (1 - q) * k * 0.8); }
      pop(id + "t", t - Wd(6, 14, 6), 0); },
  }));

  // S13 — suit pressure drops from about 0.40 to about 0.27 of normal
  scene([6, 15, -0.05], { cam: [[1.0, 960, 540], [1.04, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#11161f"/>${LF.gauge(id + "g", 640, 560, 330, ["0", "0.25", "0.5", "0.75", "1"], "SUIT · ATMOSPHERES")}
      ${big(id + "a", 1380, 440, "40%", 170, "s")}${mono(id + "u", 1380, 520, "OF NORMAL AIR PRESSURE", 34, "#ffffff", "middle")}${big(id + "b", 1380, 760, "→ 27%", 170, "r")}`,
    upd(lt, d, t) { const k = eo(clamp((t - Wd(6, 15, 14)) / 2.2)); LF.gaugeSet(id + "g", lerp(0.4, 0.27, k)); pop(id + "a", t - Wd(6, 15, 8), 0); op(id + "u", sm(Wd(6, 15, 10), Wd(6, 15, 11), t)); pop(id + "b", t - Wd(6, 15, 17), 0); },
  }));

  // S14 — closer to the bends, the sickness that hits divers who come up too fast
  scene([6, 16, -0.05], { cam: [[1.0, 960, 700], [1.0, 960, 380]] }, (id) => ({
    svg: `<rect x="-200" y="-400" width="2400" height="1900" fill="#0d4c6e"/><rect x="-200" y="-400" width="2400" height="300" fill="#5cc4ea"/>
      <g opacity=".4">${[...Array(10)].map((_, i) => `<path d="M${-100 + i * 220} -100 L${0 + i * 220} 1400" stroke="#9fe8ff" stroke-width="40" opacity=".1"/>`).join("")}</g>
      <g transform="translate(960 900)"><g id="${id}d"><rect x="-40" y="-60" width="80" height="150" rx="30" fill="#ffcf3a" stroke="${OL}" stroke-width="6" transform="scale(.55)"/><g transform="scale(.55)">${you(id + "y")}</g></g></g>
      <g id="${id}bb">${LF.bubbles(id + "q", 24, 860, 300, 200, 700, 61, "#dff6ff")}</g>
      ${big(id + "t", 960, 200, "THE BENDS", 140, "r")}${mono(id + "s", 960, 1180, "COMING UP TOO FAST", 40, "#ffffff", "middle")}`,
    upd(lt, d, t) { tf(id + "d", `translate(0 ${(-lt * 70).toFixed(1)})`); LF.bubLife(id + "q", 24, lt, 1.2, 18, 61); pop(id + "t", t - Wd(6, 16, 10), 0); op(id + "s", sm(Wd(6, 16, 19), Wd(6, 16, 20), t)); },
  }));

  // S15 — nitrogen bubbles in the blood
  scene([6, 17, -0.05], { cam: [[1.1, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#120509"/>
      <path d="M-200 300 C500 360 1200 260 2200 330 L2200 760 C1200 700 500 800 -200 740Z" fill="#9a1f30" stroke="#ff8fa3" stroke-width="10"/>
      ${[...Array(9)].map((_, i) => `<g id="${id}n${i}"><circle r="${30 + (i % 3) * 12}" fill="#e8f6ff" fill-opacity=".85" stroke="#fff" stroke-width="5"/><text y="12" text-anchor="middle" font-family="Anton" font-size="32" fill="#2a4a6a">N₂</text></g>`).join("")}
      ${big(id + "t", 960, 200, "NITROGEN BUBBLES", 110, "w")}`,
    upd(lt) { for (let i = 0; i < 9; i++) { const x = ((i * 233 + lt * 140) % 2300) - 150, y = 530 + Math.sin(i * 1.7 + lt) * 110; const g = sm(0, 1.2, lt - i * 0.08); tf(id + "n" + i, `translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${g.toFixed(3)})`); } pop(id + "t", lt, 0.1); },
  }));

  // S16 — the suit shrinks enough; he squeezes in head first, the wrong way
  scene([6, 18, -0.05], { cam: [[1.0, 960, 540], [1.08, 980, 540]] }, (id) => ({
    svg: `${space(160)}<g transform="translate(560 540)"><path d="M0 -150 L1100 -140 L1100 140 L0 150Z" fill="#d8cba6" stroke="${OL}" stroke-width="10"/><ellipse cx="0" cy="0" rx="40" ry="146" fill="#2a2418" stroke="${OL}" stroke-width="8"/>
        ${[0, 1, 2, 3, 4].map((i) => `<path d="M${180 + i * 200} -144 L${180 + i * 200} 144" stroke="#a8996f" stroke-width="6"/>`).join("")}</g>
      <g transform="translate(260 540)"><g id="${id}l"><g transform="rotate(90) scale(.55)">${astro(id + "a", LS)}</g></g></g>
      ${big(id + "t", 960, 210, "HEAD FIRST", 120, "s")}${mono(id + "s", 960, 290, "THE WRONG WAY", 40, "#ffffff", "middle")}`,
    upd(lt, d, t) { const sh = sm(0, Wd(6, 18, 4) - T(6, 18), lt); const k = sm(Wd(6, 18, 5) - T(6, 18), d, lt); tf(id + "l", `translate(${(k * 560).toFixed(1)} 0) scale(${(1.25 - 0.25 * sh).toFixed(3)})`); pop(id + "t", t - Wd(6, 18, 8), 0); op(id + "s", sm(Wd(6, 18, 10), Wd(6, 18, 11), t)); },
  }));

  // S17 — he folds himself around inside the narrow tube to close the hatch
  scene([6, 19, -0.05], { cam: [[1.0, 960, 540], [1.12, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1a1712"/><circle cx="960" cy="540" r="380" fill="#d8cba6" stroke="${OL}" stroke-width="14"/><circle cx="960" cy="540" r="330" fill="#3a3326"/>
      <g transform="translate(960 560)"><g id="${id}l"><g transform="scale(.5)">${astro(id + "a", LS)}</g></g></g>
      <g transform="translate(960 540)"><path id="${id}h" d="" fill="#8e99a8" stroke="${OL}" stroke-width="8" opacity=".85"/></g>
      ${big(id + "t", 960, 1010, "CLOSE THE HATCH", 96, "w")}`,
    upd(lt, d, t) { const k = sm(0.2, d - 1.5, lt); tf(id + "l", `rotate(${(k * 180).toFixed(1)})`); const c = sm(Wd(6, 19, 13), Wd(6, 19, 16) + 0.6, t); const a = c * Math.PI * 2 - 1e-3;
      set(id + "h", "d", c > 0.01 ? `M0 0 L0 -330 A330 330 0 ${a > Math.PI ? 1 : 0} 1 ${(Math.sin(a) * 330).toFixed(1)} ${(-Math.cos(a) * 330).toFixed(1)}Z` : ""); pop(id + "t", t - Wd(6, 19, 13), 0); },
  }));

  // S18 — he made it. Exhausted. But he made it.
  scene([6, 20, -0.05], { cam: [[1.1, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `${space(161)}${earth(id + "e", 960, 1600, 1000)}<g transform="translate(1100 420) rotate(-4) scale(.8)">${craft(id + "c")}</g>
      ${big(id + "t", 960, 230, "HE MADE IT", 150, "g")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.3); pop(id + "t", t - Wd(6, 20, 1), 0); },
  }));

  // S19 — every week we X-ray one of these stories (subscribe line)
  scene([6, 21, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/><g opacity=".14">${[...Array(30)].map((_, i) => `<path d="M${i * 70} -100 L${i * 70} 1200" stroke="#22d3ee" stroke-width="2"/>`).join("")}</g>
      ${["1966", "1960", "1965", "2013", "1971", "?"].map((y, i) => `<g transform="translate(${360 + i * 240} 560)"><g id="${id}f${i}"><rect x="-100" y="-140" width="200" height="280" rx="12" fill="${i === 5 ? "#22d3ee" : "#0b2f3f"}" stroke="#22d3ee" stroke-width="5"/>
        <text y="20" text-anchor="middle" font-family="Anton" font-size="${i === 5 ? 130 : 64}" fill="${i === 5 ? OL : "#bff4ff"}">${y}</text></g></g>`).join("")}
      ${big(id + "t", 960, 220, "A NEW X-RAY EVERY WEEK", 96, "c")}`,
    upd(lt, d, t) { for (let i = 0; i < 6; i++) pop(id + "f" + i, lt, 0.2 + i * 0.25); pop(id + "t", lt, 0.3); tf(id + "f5", `scale(${(1 + 0.05 * Math.sin(lt * 4)).toFixed(3)})`); },
  }));

  // S20 — the next astronaut faced something more ordinary: water
  scene([6, 22, -0.05], { cam: [[1.0, 960, 540], [1.5, 960, 540]], ease: (k) => k * k }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#020309"/>
      <g transform="translate(960 540)"><g id="${id}d"><path d="M0 -120 C40 -60 90 0 90 50 C90 110 50 150 0 150 C-50 150 -90 110 -90 50 C-90 0 -40 -60 0 -120Z" fill="url(#gWater)" stroke="#bff4ff" stroke-width="6"/><path d="M-40 60 C-40 100 -10 120 20 116" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".7"/></g></g>
`,
    over: big(id + "t", 960, 900, "WATER.", 150, "c"),
    upd(lt, d, t) { tf(id + "d", `translate(0 ${Math.sin(lt * 1.5) * 10}) scale(${(1 + 0.04 * Math.sin(lt * 3)).toFixed(3)} ${(1 - 0.04 * Math.sin(lt * 3)).toFixed(3)})`); pop(id + "t", t - T(6, 23), 0); op(id + "d", sm(0.2, 1.0, lt)); },
  }));
})();
