// Chapter 5 — THE 90-SECOND CLOCK
(function () {
  const { scene, T, Wd, sm, clamp, lerp, eo, eio, set, tf, op, txt, pop, big, mono, space, earth, earthLife, you, xbody, astro, OL } = LF;

  // S1 — unconscious, not dead: the heart still beats
  scene([5, 1, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `${space(131)}${earth(id + "e", 1700, 1250, 640)}<g transform="translate(700 520)"><g id="${id}f">${you(id + "y")}</g></g>
      <rect x="1080" y="140" width="700" height="240" rx="20" fill="#05140c" stroke="#7dffa6" stroke-width="5"/><path id="${id}ecg" d="" stroke="#7dffa6" stroke-width="6" fill="none"/>
      ${big(id + "t", 1430, 560, "NOT DEAD", 140, "g")}`,
    upd(lt, d, t) { earthLife(id + "e", t, 0.4); tf(id + "f", `rotate(${(80 + lt * 2).toFixed(1)})`); set(id + "ecg", "d", LF.ecg(lt, 70, 1100, 660, 280, 80)); pop(id + "t", t - Wd(5, 1, 4), 0); },
  }));

  // S2 — paralysis, convulsions, paralysis
  scene([5, 2, -0.05], { cam: [[1.0, 960, 540], [1.04, 960, 540]] }, (id) => {
    const W = [6, 8, 10], L = ["PARALYSIS", "CONVULSIONS", "PARALYSIS"];
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0d1220"/>${[0, 1, 2].map((i) => `<g transform="translate(${400 + i * 560} 520)"><g id="${id}c${i}">
          <rect x="-230" y="-260" width="460" height="520" rx="26" fill="#141a2e" stroke="${i === 1 ? "#ffcf3a" : "#22d3ee"}" stroke-width="7"/>
          <g transform="translate(0 -30) scale(.55)"><g id="${id}y${i}">${you(id + "y" + i)}</g></g>
          <text y="210" text-anchor="middle" font-family="Anton" font-size="58" fill="#fff">${L[i]}</text></g></g>${i < 2 ? `<path d="M${640 + i * 560} 520 l40 0" stroke="#fff" stroke-width="10"/><path d="M${676 + i * 560} 500 l24 20 l-24 20Z" fill="#fff"/>` : ""}`).join("")}`,
      upd(lt, d, t) { for (let i = 0; i < 3; i++) pop(id + "c" + i, t - Wd(5, 2, W[i]), 0); tf(id + "y1", `translate(${Math.sin(lt * 40) * 8} ${Math.cos(lt * 37) * 6}) rotate(${Math.sin(lt * 31) * 6})`); },
    };
  });

  // S3 — it looks terrible, but if pressure comes back in time, it reverses
  scene([5, 3, -0.05], { cam: [[1.0, 960, 540], [1.08, 960, 520]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0a1a14"/><circle cx="960" cy="520" r="520" fill="url(#gGlowC)" opacity=".4"/>
      <g transform="translate(960 520)"><g id="${id}r"><path d="M260 0 A260 260 0 1 1 180 -188" stroke="#7dffa6" stroke-width="40" fill="none" stroke-linecap="round"/><path d="M130 -250 L250 -230 L200 -120Z" fill="#7dffa6"/></g>
        <g transform="scale(.75)">${you(id + "y")}</g></g>${big(id + "t", 960, 1000, "IT REVERSES", 110, "g")}${mono(id + "s", 960, 120, "IF PRESSURE COMES BACK IN TIME", 40, "#ffffff", "middle")}`,
    upd(lt, d, t) { tf(id + "r", `rotate(${(-lt * 70).toFixed(1)})`); op(id + "r", sm(Wd(5, 3, 3), Wd(5, 3, 5), t)); op(id + "s", sm(Wd(5, 3, 4), Wd(5, 3, 6), t)); pop(id + "t", t - Wd(5, 3, 11), 0); },
  }));

  // S4 — how much time is "in time"?
  scene([5, 4, -0.05], { cam: [[1.15, 960, 540], [1.0, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#120c1e"/>
      <g transform="translate(620 540)"><circle r="300" fill="#f4f1e6" stroke="${OL}" stroke-width="14"/>${[...Array(12)].map((_, i) => `<line x1="0" y1="-270" x2="0" y2="-225" stroke="${OL}" stroke-width="8" transform="rotate(${i * 30})"/>`).join("")}
        <g id="${id}h"><path d="M-8 30 L0 -250 L8 30Z" fill="#d92b2b"/></g><circle r="18" fill="${OL}"/></g>
      ${big(id + "t", 1360, 600, "“IN TIME”?", 180, "s")}`,
    upd(lt) { tf(id + "h", `rotate(${(lt * 90) % 360})`); pop(id + "t", lt, 0.4); },
  }));

  // S5 — 1950s–60s research (archival look, no animals shown)
  scene([5, 5, -0.05], { cam: [[1.0, 960, 540], [1.1, 1000, 560]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#d9c9a6"/><rect x="-200" y="-200" width="2400" height="1500" fill="#6b4a2a" opacity=".25"/>
      <g transform="translate(620 560)"><rect x="-360" y="-300" width="720" height="600" rx="80" fill="#8a7a62" stroke="#3a2a1a" stroke-width="10"/><circle r="140" fill="#3a3024" stroke="#3a2a1a" stroke-width="12"/><circle r="110" fill="#5a4c3a"/>
        ${[...Array(10)].map((_, i) => `<circle cx="${Math.cos(i * 0.628) * 175}" cy="${Math.sin(i * 0.628) * 175}" r="10" fill="#3a2a1a"/>`).join("")}<rect x="-300" y="320" width="600" height="60" fill="#5a4a32" stroke="#3a2a1a" stroke-width="8"/></g>
      <g transform="translate(1380 560) rotate(4)"><rect x="-250" y="-330" width="500" height="660" fill="#f5efe0" stroke="#3a2a1a" stroke-width="8"/><rect x="-80" y="-360" width="160" height="60" rx="10" fill="#8a7a62" stroke="#3a2a1a" stroke-width="7"/>
        ${[...Array(10)].map((_, i) => `<path d="M-200 ${-220 + i * 50} L${120 + (i * 37) % 80} ${-220 + i * 50}" stroke="#7a6a52" stroke-width="8"/>`).join("")}
        <text y="-260" text-anchor="middle" font-family="PlexMono" font-weight="700" font-size="34" fill="#3a2a1a">DECOMPRESSION TESTS</text></g>
      <rect x="-200" y="-200" width="2400" height="1500" fill="url(#gGlowW)" opacity=".2"/>${big(id + "t", 960, 150, "1950s–60s RESEARCH", 96, "w")}
      ${mono(id + "s", 960, 1010, "EXPERIMENTS NOBODY WOULD REPEAT TODAY", 38, "#3a2a1a", "middle")}`,
    upd(lt, d, t) { pop(id + "t", t - Wd(5, 5, 2), 0); op(id + "s", sm(Wd(5, 5, 11), Wd(5, 5, 12), t)); },
  }));

  // S6 — 90 seconds, still a heartbeat: barely, ~10 beats a minute
  scene([5, 6, -0.05], { cam: [[1.0, 960, 540], [1.04, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#030a06"/><g opacity=".2">${[...Array(30)].map((_, i) => `<path d="M${i * 70} -100 L${i * 70} 1200" stroke="#7dffa6" stroke-width="2"/>`).join("")}</g>
      <path id="${id}ecg" d="" stroke="#7dffa6" stroke-width="8" fill="none" filter="url(#glow)"/>
      ${big(id + "a", 480, 220, "90 SECONDS", 110, "w")}${big(id + "b", 1440, 220, "~10 BPM", 130, "g")}${mono(id + "c", 1440, 300, "BEATS PER MINUTE", 34, "#ffffff", "middle")}`,
    upd(lt, d, t) { const slow = sm(Wd(5, 6, 10), Wd(5, 6, 13), t); set(id + "ecg", "d", LF.ecg(lt, lerp(70, 10, slow), 0, 1920, 640, 220, 300)); pop(id + "a", t - Wd(5, 6, 5), 0); pop(id + "b", t - Wd(5, 6, 13), 0); op(id + "c", sm(Wd(5, 6, 14), Wd(5, 6, 15), t)); },
  }));

  // S7 — the survival timeline: past 2 min most didn't make it; some chimps recovered after 3.5 min
  scene([5, 7, -0.05], { cam: [[1.0, 960, 540], [1.0, 960, 540]] }, (id) => {
    const X0 = 200, X1 = 1720, xs = (m) => X0 + (X1 - X0) * m / 4;
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0d1220"/>
        <rect x="${X0}" y="500" width="${xs(1.5) - X0}" height="80" fill="#2bb673"/><rect x="${xs(1.5)}" y="500" width="${xs(2) - xs(1.5)}" height="80" fill="#ffcf3a"/><rect x="${xs(2)}" y="500" width="${X1 - xs(2)}" height="80" fill="#d92b2b"/>
        <rect x="${X0}" y="500" width="${X1 - X0}" height="80" fill="none" stroke="#fff" stroke-width="6"/>
        ${[0, 1, 2, 3, 4].map((m) => `<path d="M${xs(m)} 580 l0 30" stroke="#fff" stroke-width="6"/><text x="${xs(m)}" y="660" text-anchor="middle" font-family="Anton" font-size="48" fill="#fff">${m} MIN</text>`).join("")}
        <g id="${id}cur"><path d="M0 470 L0 610" stroke="#fff" stroke-width="8"/><path d="M-20 450 L20 450 L0 480Z" fill="#fff"/></g>
        ${big(id + "a", xs(2.6), 400, "MOST DIDN'T SURVIVE", 70, "r")}
        <g id="${id}m"><path d="M${xs(3.5)} 470 L${xs(3.5)} 780" stroke="#7dffa6" stroke-width="8" stroke-dasharray="16 10"/><circle cx="${xs(3.5)}" cy="540" r="22" fill="#7dffa6" stroke="${OL}" stroke-width="5"/></g>
        ${big(id + "b", xs(3.1), 860, "3.5 MIN: SOME CHIMPS RECOVERED", 62, "g")}`,
      upd(lt, d, t) { const k = sm(0, T(5, 8) - T(5, 7, -0.05), lt); tf(id + "cur", `translate(${lerp(X0, xs(2.3), k).toFixed(1)} 0)`); pop(id + "a", t - Wd(5, 7, 3), 0);
        op(id + "m", sm(Wd(5, 8, 8), Wd(5, 8, 9), t)); pop(id + "b", t - Wd(5, 8, 6), 0); },
    };
  });

  // S8 — for humans: a quarter of normal pressure within 60–90 s, and they usually recover
  scene([5, 9, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0a1626"/>${LF.gauge(id + "g", 560, 560, 300, ["0", "¼", "½", "¾", "1"], "ATMOSPHERES")}
      ${big(id + "a", 1380, 330, "¼ PRESSURE", 120, "c")}${big(id + "b", 1380, 560, "IN 60–90 S", 140, "s")}${big(id + "c", 1380, 790, "USUALLY RECOVER", 96, "g")}`,
    upd(lt, d, t) { LF.gaugeSet(id + "g", 0.02 + 0.23 * sm(Wd(5, 10, 5), Wd(5, 10, 9), t)); pop(id + "a", t - Wd(5, 10, 6), 0); pop(id + "b", t - Wd(5, 10, 11), 0); pop(id + "c", t - Wd(5, 10, 17), 0); },
  }));

  // S9 — astronaut Chris Hadfield: under ~30 s with luck fine; past 90 s probably fatal
  scene([5, 11, -0.05], { cam: [[1.0, 960, 540], [1.06, 980, 540]] }, (id) => ({
    svg: `${space(141)}<g transform="translate(470 640) scale(.9)">${astro(id + "a", { suit: "#f2f4f8", suitD: "#c3cad6", visor: "#d9a441" })}</g>
      ${LF.card(900, 220, 900, 640, "#0d1220")}${mono(id + "n", 950, 300, "ASTRONAUT CHRIS HADFIELD", 36, "#22d3ee")}
      <path d="M950 330 L1750 330" stroke="#22d3ee" stroke-width="3"/>
      ${big(id + "a1", 950, 470, "UNDER ~30 S:", 80, "g", "start")}${big(id + "a2", 950, 570, "WITH LUCK, FINE", 80, "w", "start")}
      ${big(id + "b1", 950, 710, "PAST 90 S:", 80, "r", "start")}${big(id + "b2", 950, 810, "PROBABLY FATAL", 80, "w", "start")}`,
    upd(lt, d, t) { op(id + "n", sm(0.2, 0.6, lt)); pop(id + "a1", t - Wd(5, 11, 6), 0, 0.3, 0.8); pop(id + "a2", t - Wd(5, 11, 10), 0, 0.3, 0.8); pop(id + "b1", t - Wd(5, 11, 17), 0, 0.3, 0.8); pop(id + "b2", t - Wd(5, 11, 20), 0, 0.3, 0.8); tf(id + "a", `rotate(${Math.sin(lt) * 3})`); },
  }));

  // S10 — 15 seconds to act, 90 for someone to save you
  scene([5, 12, -0.05], { cam: [[1.0, 960, 540], [1.08, 960, 540]] }, (id) => {
    const clock = (x, col, n) => `<g transform="translate(${x} 470)"><circle r="230" fill="#0d1220" stroke="${col}" stroke-width="16"/><path id="${id}arc${n}" d="" stroke="${col}" stroke-width="30" fill="none"/></g>`;
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#05060d"/>${clock(560, "#ffcf3a", 0)}${clock(1360, "#22d3ee", 1)}
        ${big(id + "a", 560, 510, "15 S", 140, "s")}${big(id + "b", 1360, 510, "90 S", 140, "c")}${mono(id + "c", 560, 830, "TO ACT", 50, "#ffffff", "middle")}${mono(id + "d", 1360, 830, "TO BE SAVED", 50, "#ffffff", "middle")}`,
      upd(lt, d, t) { const arc = (k) => { const a = k * 2 * Math.PI - 1e-3; return `M0 -190 A190 190 0 ${a > Math.PI ? 1 : 0} 1 ${(Math.sin(a) * 190).toFixed(1)} ${(-Math.cos(a) * 190).toFixed(1)}`; };
        set(id + "arc0", "d", arc(sm(0, 2, lt))); set(id + "arc1", "d", arc(sm(Wd(5, 12, 4) - T(5, 12), Wd(5, 12, 4) - T(5, 12) + 2.5, lt)));
        pop(id + "a", lt, 0.05); op(id + "c", sm(0.5, 0.9, lt)); pop(id + "b", t - Wd(5, 12, 4), 0); op(id + "d", sm(Wd(5, 12, 6), Wd(5, 12, 8), t)); },
    };
  });

  // S11 — the obvious answer: wear a suit
  scene([5, 13, -0.05], { cam: [[1.0, 960, 560], [1.05, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1d2a3a"/><rect x="-200" y="860" width="2400" height="500" fill="#121a24"/>
      <path d="M760 150 L1160 150" stroke="#8a979e" stroke-width="16"/><path d="M960 150 L960 230" stroke="#8a979e" stroke-width="10"/>
      <g transform="translate(960 600) scale(.95)">${astro(id + "a", { suit: "#f2f4f8", suitD: "#c3cad6" })}</g>
      <g transform="translate(1460 520)"><g id="${id}ok"><circle r="110" fill="#2bb673" stroke="${OL}" stroke-width="10"/><path d="M-50 0 L-14 40 L56 -40" stroke="#fff" stroke-width="24" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></g>
      ${big(id + "t", 960, 1010, "WEAR A SUIT", 110, "w")}`,
    upd(lt, d, t) { pop(id + "t", t - Wd(5, 13, 6), 0); pop(id + "ok", t - Wd(5, 13, 8), 0, 0.35, 0.2); },
  }));

  // S12 — except the suit can try to kill you too
  scene([5, 14, -0.05], { cam: [[1.0, 960, 560], [1.25, 960, 480]], ease: (k) => k * k }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#14060a"/><circle id="${id}g" cx="960" cy="400" r="700" fill="url(#gGlowR)"/>
      <g transform="translate(960 600) scale(.95)">${astro(id + "a", { suit: "#c9c3b8", suitD: "#8f897e", visor: "#2a0508" })}</g>
      
      ${big(id + "t", 960, 1010, "IT CAN KILL YOU TOO", 104, "r")}`,
    upd(lt, d, t) { op(id + "g", 0.4 + 0.3 * Math.sin(lt * 3)); pop(id + "t", t - Wd(5, 14, 15), 0); },
  }));
})();
