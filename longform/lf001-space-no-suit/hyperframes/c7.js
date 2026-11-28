// Chapter 7 — DROWNING IN SPACE (Parmitano, 16 July 2013)
(function () {
  const { scene, T, Wd, sm, clamp, lerp, eo, eio, set, tf, op, txt, pop, big, mono, space, earth, earthLife, you, xbody, astro, OL } = LF;
  const P = (id, o) => (window.XR ? XR.person(id, 1, o) : "");
  const PL = (id, t, o) => window.XR && XR.personLife(id, t, o);
  const IT = `<g transform="scale(.9)"><rect x="-27" y="-14" width="18" height="28" fill="#2a9a4a"/><rect x="-9" y="-14" width="18" height="28" fill="#fff"/><rect x="9" y="-14" width="18" height="28" fill="#d93a3a"/><rect x="-27" y="-14" width="54" height="28" fill="none" stroke="${OL}" stroke-width="3"/></g>`;
  const AS = { suit: "#f2f4f8", suitD: "#c3cad6", visor: "#d9a441", flag: IT };
  const iss = (id) => `<g id="${id}"><rect x="-700" y="-14" width="1400" height="28" fill="#9aa6b6" stroke="${OL}" stroke-width="6"/>
      ${[-1, 1].map((s) => [0, 1].map((k) => `<g transform="translate(${s * (420 + k * 200)} 0)"><rect x="-70" y="-300" width="140" height="270" fill="#2a4a8a" stroke="${OL}" stroke-width="6"/><rect x="-70" y="30" width="140" height="270" fill="#2a4a8a" stroke="${OL}" stroke-width="6"/>
        ${[...Array(6)].map((_, j) => `<path d="M-70 ${-300 + j * 45} L70 ${-300 + j * 45} M-70 ${30 + j * 45} L70 ${30 + j * 45}" stroke="#6a8ad0" stroke-width="3"/>`).join("")}</g>`).join("")).join("")}
      <rect x="-200" y="-50" width="400" height="100" rx="40" fill="#e0e4ea" stroke="${OL}" stroke-width="7"/><rect x="-60" y="40" width="120" height="160" rx="40" fill="#e0e4ea" stroke="${OL}" stroke-width="7"/><rect x="200" y="-40" width="160" height="80" rx="30" fill="#d0d6de" stroke="${OL}" stroke-width="7"/></g>`;
  // helmet with a face inside (front), water level path id `${id}w`
  const helmetFace = (id) => `<g transform="translate(960 540)"><circle r="400" fill="#f2f4f8" stroke="${OL}" stroke-width="14"/>
      <clipPath id="${id}vc"><ellipse rx="310" ry="270"/></clipPath><ellipse rx="310" ry="270" fill="#14223a" stroke="${OL}" stroke-width="10"/>
      <g clip-path="url(#${id}vc)"><g transform="translate(0 70) scale(.8)">${P(id + "p", { hairStyle: "short", hair: "#2a1a10", shirt: "#e9eef5", beard: false })}</g><path id="${id}w" d="" fill="url(#gWater)"/></g>
      <path d="M-230 -190 C-140 -250 60 -260 180 -210" stroke="#cfe9ff" stroke-width="16" fill="none" opacity=".45" stroke-linecap="round"/></g>`;

  // S1 — July 16, 2013, the ISS
  scene([7, 1, -0.05], { cam: [[1.0, 960, 540], [1.1, 960, 520]] }, (id) => ({
    svg: `${space(171)}${earth(id + "e", 960, 2100, 1400)}<g transform="translate(960 460) rotate(-6) scale(.9)">${iss(id + "i")}</g>`,
    over: LF.stamp(id + "s", "JUL 16, 2013", "INTERNATIONAL SPACE STATION"),
    upd(lt, d, t) { earthLife(id + "e", t, 0.6); LF.stampLife(id + "s", lt, "JUL 16, 2013", "INTERNATIONAL SPACE STATION", 0.05); },
  }));

  // S2 — Luca Parmitano outside; first Italian spacewalk a week earlier
  scene([7, 2, -0.05], { cam: [[1.0, 960, 540], [1.08, 900, 560]] }, (id) => ({
    svg: `${space(172)}${earth(id + "e", 1600, 1500, 900)}<g transform="translate(960 300) scale(1.4)"><rect x="-1000" y="-20" width="2000" height="40" fill="#9aa6b6" stroke="${OL}" stroke-width="6"/>${[...Array(12)].map((_, i) => `<path d="M${-1000 + i * 170} -20 L${-915 + i * 170} 20 M${-915 + i * 170} -20 L${-1000 + i * 170} 20" stroke="#6b7686" stroke-width="4"/>`).join("")}</g>
      <g transform="translate(820 640)"><g id="${id}a">${astro(id + "a", AS)}</g></g>
      ${big(id + "n", 1440, 520, "LUCA PARMITANO", 92, "w")}${big(id + "f", 1440, 680, "FIRST ITALIAN", 80, "g")}${mono(id + "s", 1440, 750, "TO SPACEWALK · ONE WEEK EARLIER", 34, "#ffffff", "middle")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.6); tf(id + "a", `rotate(${Math.sin(lt * 0.8) * 3}) translate(0 ${Math.sin(lt) * 8})`); pop(id + "n", t - Wd(7, 2, 2), 0); pop(id + "f", t - Wd(7, 2, 16), 0); op(id + "s", sm(Wd(7, 2, 18), Wd(7, 2, 20), t)); },
  }));

  // S3 — about 44 minutes in, he reports something strange
  scene([7, 3, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0a0f1a"/>
      <g transform="translate(960 380)"><rect x="-420" y="-130" width="840" height="260" rx="24" fill="#05060d" stroke="#22d3ee" stroke-width="6"/>${big(id + "c", 0, 60, "00:44:00", 170, "c")}</g>
      ${mono(id + "l", 960, 580, "SPACEWALK ELAPSED TIME", 36, "#22d3ee", "middle")}
      <path id="${id}w" d="" stroke="#7dffa6" stroke-width="6" fill="none"/>${big(id + "t", 960, 960, "“SOMETHING STRANGE”", 80, "s")}`,
    upd(lt, d, t) { const s = 44 * 60 + Math.floor(lt); txt(id + "cT", `00:${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`);
      let dd = "M260 760"; for (let x = 0; x <= 1400; x += 10) dd += ` L${260 + x} ${(760 + Math.sin(x * 0.05 + lt * 14) * 40 * Math.sin(x * 0.004 + lt) * sm(Wd(7, 3, 5), Wd(7, 3, 6), t)).toFixed(1)}`; set(id + "w", "d", dd);
      pop(id + "t", t - Wd(7, 3, 6), 0); },
  }));

  // S4 — water on the back of his head, inside his helmet (rear x-ray)
  scene([7, 4, -0.05], { cam: [[1.0, 960, 540], [1.15, 960, 600]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/>
      <g transform="translate(960 560)"><circle r="380" fill="#22d3ee" fill-opacity=".06" stroke="#22d3ee" stroke-width="8"/>
        <ellipse cx="0" cy="-10" rx="190" ry="230" fill="#22d3ee" fill-opacity=".12" stroke="#22d3ee" stroke-width="6"/><path d="M-70 220 L-80 380 M70 220 L80 380" stroke="#22d3ee" stroke-width="6"/>
        <path d="M-180 -60 C-150 -230 150 -230 180 -60" stroke="#22d3ee" stroke-width="5" fill="none" opacity=".6"/>
        <g id="${id}d"><path d="M0 150 C40 180 70 200 70 230 C70 260 40 280 0 280 C-40 280 -70 260 -70 230 C-70 200 -40 180 0 150Z" fill="url(#gWater)" stroke="#bff4ff" stroke-width="5"/></g>
        <circle id="${id}ring" cx="0" cy="225" r="110" fill="none" stroke="#ff4d4d" stroke-width="8" opacity="0"/></g>
      ${big(id + "t", 960, 120, "WATER. INSIDE HIS HELMET.", 92, "c")}${mono(id + "s", 1500, 820, "BACK OF HIS HEAD", 34, "#ff4d4d", "middle")}`,
    upd(lt, d, t) { const k = sm(Wd(7, 4, 1), Wd(7, 4, 7), t); tf(id + "d", `translate(0 0) scale(${(0.3 + k * 0.9).toFixed(3)})`); op(id + "d", sm(Wd(7, 4, 1) - 0.2, Wd(7, 4, 1) + 0.2, t)); op(id + "ring", sm(Wd(7, 4, 4), Wd(7, 4, 5), t) * (0.6 + 0.4 * Math.sin(lt * 7))); op(id + "s", sm(Wd(7, 4, 4), Wd(7, 4, 5), t)); pop(id + "t", t - Wd(7, 4, 8), 0); },
  }));

  // S5 — nobody knows where it's coming from
  scene([7, 5, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0a1220"/><g transform="translate(960 600) scale(1.0)"><g opacity=".9">${astro(id + "a", { suit: "#1f4a5a", suitD: "#173a48", visor: "#06131c" })}</g></g>
      ${["?", "?", "?"].map((q, i) => `<g transform="translate(${640 + i * 320} ${260 + (i % 2) * 80})"><g id="${id}q${i}">${big(id + "qq" + i, 0, 0, q, 160, "s")}</g></g>`).join("")}`,
    upd(lt) { for (let i = 0; i < 3; i++) { pop(id + "q" + i, lt, 0.2 + i * 0.3); } },
  }));

  // S6 — on Earth water falls to the bottom; in space nothing falls
  scene([7, 6, -0.05], { cam: [[1.0, 960, 540], [1.04, 960, 540]] }, (id) => {
    const helm = (x, n) => `<g transform="translate(${x} 560)"><circle r="300" fill="#f2f4f8" stroke="${OL}" stroke-width="12"/><clipPath id="${id}c${n}"><ellipse rx="230" ry="200"/></clipPath><ellipse rx="230" ry="200" fill="#14223a" stroke="${OL}" stroke-width="8"/>
      <g clip-path="url(#${id}c${n})"><circle cy="20" r="110" fill="#ffb38a" stroke="${OL}" stroke-width="6"/><circle cx="-36" cy="0" r="10" fill="${OL}"/><circle cx="36" cy="0" r="10" fill="${OL}"/><path id="${id}w${n}" d="" fill="url(#gWater)"/></g></g>`;
    return {
      svg: `<rect x="-200" y="-200" width="1160" height="1500" fill="#6aa8d8"/><rect x="960" y="-200" width="1160" height="1500" fill="#05060d"/><g transform="translate(960 0)">${LF.stars(173, 100, 960, 1080, 0)}</g>
        <path d="M960 -200 L960 1300" stroke="#fff" stroke-width="10"/>${helm(480, 0)}${helm(1440, 1)}
        ${big(id + "a", 480, 170, "ON EARTH: IT FALLS", 76, "w")}${big(id + "b", 1440, 170, "IN SPACE: IT CLINGS", 76, "c")}`,
      upd(lt, d, t) { let d0 = "M-260 300 L-260 140"; for (let x = -260; x <= 260; x += 20) d0 += ` L${x} ${(140 + Math.sin(x * 0.04 + lt * 2) * 6).toFixed(1)}`; set(id + "w0", "d", d0 + " L260 300Z");
        const k = sm(Wd(7, 7, 11), Wd(7, 7, 14) + 1, t); let d1 = ""; const n = 18; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI * 2, r = 70 + 20 * Math.sin(a * 3 + lt * 2) + k * 40; d1 += `${i ? "L" : "M"}${(Math.cos(a) * r * 1.3 - 40).toFixed(1)} ${(Math.sin(a) * r + 40 + Math.sin(lt) * 10).toFixed(1)}`; }
        set(id + "w1", "d", d1 + "Z"); pop(id + "a", lt, 0.2); pop(id + "b", t - Wd(7, 7, 11), 0); },
    };
  });

  // S7 — water clings, spreads across surfaces, across your skin
  scene([7, 8, -0.05], { cam: [[1.0, 960, 540], [1.1, 960, 520]] }, (id) => ({
    svg: `${space(174)}${helmetFace(id)}${big(id + "t", 960, 1010, "IT SPREADS ACROSS YOUR SKIN", 80, "c")}`,
    upd(lt, d, t) { PL(id + "p", lt, { brow: 0.7, smile: -0.5, open: 0.05 }); const k = sm(0.3, d, lt); let dd = "M-320 300 L-320 " + (240 - k * 60).toFixed(1);
      for (let x = -320; x <= 320; x += 20) dd += ` L${x} ${(240 - k * 60 - Math.abs(x) * 0.25 * k + Math.sin(x * 0.05 + lt * 3) * 8).toFixed(1)}`; set(id + "w", "d", dd + " L320 300Z"); pop(id + "t", t - Wd(7, 8, 6), 0); },
  }));

  // S8 — it covers his ears; radio cuts out
  scene([7, 9, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 540]] }, (id) => ({
    svg: `${space(175)}<g transform="translate(-260 0)">${helmetFace(id)}</g>
      <g transform="translate(1460 480)"><rect x="-260" y="-180" width="520" height="360" rx="24" fill="#05060d" stroke="#22d3ee" stroke-width="6"/><g id="${id}st">${[...Array(40)].map((_, i) => `<rect id="${id}n${i}" x="${-240 + (i % 8) * 60}" y="${-160 + Math.floor(i / 8) * 64}" width="56" height="60" fill="#fff"/>`).join("")}</g></g>
      ${big(id + "t", 1460, 790, "RADIO: DEAD", 100, "r")}${mono(id + "s", 1460, 860, "CAN'T HEAR HIS PARTNER", 34, "#ffffff", "middle")}`,
    upd(lt, d, t) { PL(id + "p", lt, { brow: 0.8, smile: -0.6, open: 0.05 }); const k = sm(0, Wd(7, 9, 3) - T(7, 9), lt);
      let dd = "M-320 300 L-320 160"; for (let x = -320; x <= 320; x += 20) { const side = Math.abs(x) > 180 ? -140 * k : 0; dd += ` L${x} ${(160 + side - Math.abs(x) * 0.2 * k + Math.sin(x * 0.05 + lt * 3) * 8).toFixed(1)}`; } set(id + "w", "d", dd + " L320 300Z");
      const off = sm(Wd(7, 9, 5), Wd(7, 9, 6), t); const r = LF.rand(Math.floor(lt * 15) + 1); for (let i = 0; i < 40; i++) op(id + "n" + i, off * r() * 0.8); pop(id + "t", t - Wd(7, 9, 6), 0); op(id + "s", sm(Wd(7, 9, 9), Wd(7, 9, 10), t)); },
  }));

  // S9 — over his eyes, into his nose... toward his mouth
  scene([7, 10, -0.05], { cam: [[1.0, 960, 540], [1.3, 960, 600]], ease: (k) => k }, (id) => ({
    svg: `${space(176)}${helmetFace(id)}${big(id + "a", 300, 300, "EYES", 90, "c")}${big(id + "b", 1620, 300, "NOSE", 90, "c")}${big(id + "c", 960, 980, "MOUTH NEXT", 96, "r")}`,
    upd(lt, d, t) { const e = sm(Wd(7, 10, 3), Wd(7, 10, 4), t); PL(id + "p", lt, { brow: 0.9, smile: -0.7, open: 0, lid: e * 0.9 }); const k = sm(0, d, lt);
      let dd = "M-330 320 L-330 " + (-200).toFixed(1); for (let x = -330; x <= 330; x += 20) { const top = lerp(-60, -40, k) + Math.sin(x * 0.04 + lt * 3) * 10; dd += ` L${x} ${top.toFixed(1)}`; }
      dd += " L330 320Z"; const hole = lerp(90, 40, k); set(id + "w", "d", dd + ` M-${hole} ${(170 - hole * 0.2).toFixed(1)} a${hole} ${(hole * 0.55).toFixed(1)} 0 1 0 ${2 * hole} 0 a${hole} ${(hole * 0.55).toFixed(1)} 0 1 0 ${-2 * hole} 0Z`);
      LF.$(id + "w") && LF.$(id + "w").setAttribute("fill-rule", "evenodd"); op(id + "w", sm(0, 0.8, lt));
      pop(id + "a", t - Wd(7, 10, 4), 0); pop(id + "b", t - Wd(7, 10, 7), 0); pop(id + "c", t - Wd(7, 11, 5), 0); },
  }));

  // S10 — he can't wipe it away; you can't open a helmet in space
  scene([7, 12, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 540]] }, (id) => ({
    svg: `${space(177)}<g transform="translate(700 560) scale(.8)"><circle r="400" fill="#f2f4f8" stroke="${OL}" stroke-width="14"/><ellipse rx="310" ry="270" fill="url(#gWater)" stroke="${OL}" stroke-width="10"/>
        <g transform="translate(330 -60) scale(.55)"><circle r="100" fill="#f2f4f8" stroke="${OL}" stroke-width="12"/></g></g>
      <g transform="translate(1380 520)"><g id="${id}lk"><path d="M-90 -40 L-90 -120 C-90 -220 90 -220 90 -120 L90 -40" stroke="#c9cfd8" stroke-width="40" fill="none"/><rect x="-150" y="-50" width="300" height="240" rx="30" fill="#ffcf3a" stroke="${OL}" stroke-width="10"/><circle cy="50" r="30" fill="${OL}"/><rect x="-10" y="60" width="20" height="60" fill="${OL}"/></g></g>
      ${big(id + "t", 1380, 900, "NO WAY TO OPEN IT", 90, "w")}`,
    upd(lt, d, t) { pop(id + "lk", t - Wd(7, 12, 6), 0); pop(id + "t", t - Wd(7, 12, 7), 0); },
  }));

  // S11 — spacewalk called off; back to the airlock, half blind, mostly deaf
  scene([7, 13, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#060b18"/>
      <g opacity=".6" transform="translate(960 520) scale(.95)">${iss(id + "i")}</g>
      <path id="${id}r" d="M520 520 L700 520 L760 470 L900 470" stroke="#ffcf3a" stroke-width="12" fill="none" stroke-dasharray="1400" stroke-dashoffset="1400"/>
      <circle cx="520" cy="520" r="20" fill="#ff4d4d" stroke="${OL}" stroke-width="5"/><g transform="translate(900 470)"><circle r="26" fill="#7dffa6" stroke="${OL}" stroke-width="5"/></g>${mono(id + "al", 900, 420, "AIRLOCK", 32, "#7dffa6", "middle")}
      ${big(id + "a", 960, 160, "SPACEWALK ABORTED", 96, "r")}${big(id + "b", 960, 960, "HALF BLIND · MOSTLY DEAF", 84, "w")}`,
    upd(lt, d, t) { set(id + "r", "stroke-dashoffset", (1400 * (1 - sm(Wd(7, 13, 6), Wd(7, 13, 15), t))).toFixed(1)); pop(id + "a", t - Wd(7, 13, 2), 0); pop(id + "b", t - Wd(7, 13, 16), 0); op(id + "al", sm(Wd(7, 13, 14), Wd(7, 13, 15), t)); },
  }));

  // S12 — helmet off: between one and one-and-a-half liters of water
  scene([7, 14, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1d2430"/>
      <g transform="translate(680 560)"><path d="M-200 -300 L200 -300 L180 320 Q0 350 -180 320Z" fill="#bfe8ff" fill-opacity=".25" stroke="#e8f6ff" stroke-width="10"/>
        <clipPath id="${id}jc"><path d="M-196 -296 L196 -296 L176 316 Q0 346 -176 316Z"/></clipPath><g clip-path="url(#${id}jc)"><rect id="${id}lv" x="-220" y="320" width="440" height="0" fill="url(#gWater)"/></g>
        ${[0, 1, 2, 3].map((i) => `<path d="M100 ${320 - i * 180} l80 0" stroke="#e8f6ff" stroke-width="6"/><text x="-20" y="${330 - i * 180}" text-anchor="end" font-family="Anton" font-size="44" fill="#e8f6ff" opacity="${i ? 1 : 0}">${["", "0.5 L", "1 L", "1.5 L"][i]}</text>`).join("")}</g>
      ${big(id + "t", 1400, 480, "1 – 1.5 LITERS", 120, "c")}${mono(id + "s", 1400, 560, "FOUND INSIDE HIS HELMET", 36, "#ffffff", "middle")}`,
    upd(lt, d, t) { const k = sm(Wd(7, 14, 11), Wd(7, 14, 18), t); set(id + "lv", "y", (320 - 450 * k).toFixed(1)); set(id + "lv", "height", (450 * k).toFixed(1)); pop(id + "t", t - Wd(7, 14, 12), 0); op(id + "s", sm(Wd(7, 14, 18), Wd(7, 14, 19), t)); },
  }));

  // S13 — more than enough to drown in
  scene([7, 15, -0.05], { cam: [[1.1, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#031018"/><g id="${id}bb">${LF.bubbles(id + "q", 30, 300, 300, 1320, 600, 81, "#9fe8ff")}</g>
      ${big(id + "t", 960, 600, "ENOUGH TO DROWN", 170, "r")}`,
    upd(lt) { LF.bubLife(id + "q", 30, lt, 0.6, 30, 81); pop(id + "t", lt, 0.2); },
  }));

  // S14 — the suspected source: the suit's own cooling system (tubes in the underwear)
  scene([7, 16, -0.05], { cam: [[1.0, 960, 540], [1.08, 900, 560]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/>
      <g transform="translate(700 600) scale(1.2)"><path d="M-110 -150 C-120 -100 -124 0 -100 80 L-120 360 L-40 360 L0 120 L40 360 L120 360 L100 80 C124 0 120 -100 110 -150 C60 -170 -60 -170 -110 -150Z" fill="#22d3ee" fill-opacity=".08" stroke="#22d3ee" stroke-width="5"/>
        <path id="${id}tb" d="M-90 -130 C-60 -110 60 -110 90 -130 M-96 -90 C-50 -60 50 -60 96 -90 M-100 -40 C-50 -10 50 -10 100 -40 M-100 10 C-50 40 50 40 100 10 M-96 60 C-50 90 50 90 96 60 M-90 120 L-60 330 M90 120 L60 330 M-70 120 L-30 330 M70 120 L30 330" stroke="#22d3ee" stroke-width="8" fill="none" stroke-dasharray="18 14"/></g>
      ${big(id + "t", 1420, 380, "COOLING SYSTEM?", 100, "s")}${mono(id + "s", 1420, 470, "WATER TUBES IN THE UNDERWEAR", 34, "#ffffff", "middle")}${mono(id + "s2", 1420, 520, "WORN BENEATH THE SUIT", 34, "#ffffff", "middle")}
      ${mono(id + "s3", 1420, 700, "SUSPECTED SOURCE", 40, "#ff4d4d", "middle")}`,
    upd(lt, d, t) { set(id + "tb", "stroke-dashoffset", (-lt * 60).toFixed(1)); pop(id + "t", t - Wd(7, 16, 6), 0); op(id + "s", sm(Wd(7, 16, 12), Wd(7, 16, 13), t)); op(id + "s2", sm(Wd(7, 16, 18), Wd(7, 16, 19), t)); op(id + "s3", sm(Wd(7, 16, 1), Wd(7, 16, 2), t)); },
  }));

  // S15 — a suit that protects you from the vacuum nearly drowned a man with a liter of water
  scene([7, 17, -0.05], { cam: [[1.0, 960, 540], [2.2, 960, 560]], ease: eio }, (id) => ({
    svg: `${space(178)}${earth(id + "e", 1500, 1400, 800)}<g transform="translate(960 560)"><g transform="scale(.14)">${astro(id + "a", AS)}</g><circle cx="10" cy="-36" r="6" fill="url(#gWater)" stroke="#bff4ff" stroke-width="1.5"/></g>`,
    over: `${big(id + "t", 960, 200, "THE VACUUM OF SPACE", 96, "w")}${big(id + "t2", 960, 940, "VS. ONE LITER OF WATER", 90, "c")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.5); pop(id + "t", t - Wd(7, 17, 8), 0); op(id + "t", sm(Wd(7, 17, 8), Wd(7, 17, 9), t) * (1 - sm(Wd(7, 17, 11), Wd(7, 17, 12), t))); pop(id + "t2", t - Wd(7, 17, 17), 0); },
  }));

  // S16 — the last story: the one where nothing could save them
  scene([7, 18, -0.05], { cam: [[1.0, 960, 540], [1.1, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#020309"/>${LF.stars(179, 80)}<g transform="translate(960 600) scale(.6)" opacity=".85">${LF.soyuz(id + "s")}</g>
      ${big(id + "t", 960, 250, "THE LAST STORY", 110, "w")}`,
    upd(lt, d, t) { pop(id + "t", t - Wd(7, 18, 5), 0); },
  }));
})();
