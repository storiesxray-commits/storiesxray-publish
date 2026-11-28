// Chapter 2 — SECOND ZERO
(function () {
  const { scene, T, Wd, sm, clamp, lerp, eo, eio, set, tf, op, txt, pop, big, mono, space, you, xbody, OL } = LF;
  const P = (id, o) => (window.XR ? XR.person(id, 1, o) : "");
  const PL = (id, t, o) => window.XR && XR.personLife(id, t, o);

  // S1 — the airlock, outer door starts to open
  scene([2, 1, -0.05], { cam: [[1.0, 960, 540], [1.14, 960, 520]] }, (id) => {
    const open = Wd(2, 1, 12);
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1c212c"/>
        <path d="M-200 -200 L560 240 L560 840 L-200 1300Z" fill="#2c3342" stroke="${OL}" stroke-width="8"/>
        <path d="M2120 -200 L1360 240 L1360 840 L2120 1300Z" fill="#262c3a" stroke="${OL}" stroke-width="8"/>
        <path d="M-200 -200 L560 240 L1360 240 L2120 -200Z" fill="#323a4b"/><path d="M-200 1300 L560 840 L1360 840 L2120 1300Z" fill="#171b24"/>
        ${[0, 1, 2, 3].map((i) => `<path d="M${-60 + i * 150} ${-120 + i * 86} L${-60 + i * 150} ${1220 - i * 86}" stroke="#1a1f2a" stroke-width="10"/><path d="M${1980 - i * 150} ${-120 + i * 86} L${1980 - i * 150} ${1220 - i * 86}" stroke="#1a1f2a" stroke-width="10"/>`).join("")}
        <rect x="560" y="240" width="800" height="600" fill="#05060d"/>
        <g transform="translate(560 240)">${LF.stars(21, 90, 800, 600, 0)}</g>
        <g transform="translate(1180 760)"><circle r="260" fill="url(#gAtmo)" opacity=".5"/></g>
        <g id="${id}dl"><rect x="560" y="240" width="400" height="600" fill="#4a5366" stroke="${OL}" stroke-width="8"/><path d="M600 300 L920 300 M600 780 L920 780" stroke="#ffcf3a" stroke-width="16" stroke-dasharray="40 30"/></g>
        <g id="${id}dr"><rect x="960" y="240" width="400" height="600" fill="#465062" stroke="${OL}" stroke-width="8"/><path d="M1000 300 L1320 300 M1000 780 L1320 780" stroke="#ffcf3a" stroke-width="16" stroke-dasharray="40 30"/></g>
        <circle id="${id}lamp" cx="960" cy="190" r="34" fill="#ff3b3b" stroke="${OL}" stroke-width="6"/><circle id="${id}glow" cx="960" cy="190" r="420" fill="url(#gGlowR)"/>
        ${big(id + "t", 960, 990, "NO SUIT", 110, "r")}`,
      upd(lt, d, t) {
        const k = eio(clamp((t - open) / 3.0)) * 0.55; tf(id + "dl", `translate(${-400 * k} 0)`); tf(id + "dr", `translate(${400 * k} 0)`);
        const a = 0.3 + 0.7 * Math.max(0, Math.sin(lt * 5)); op(id + "glow", a * sm(open - 2, open, t)); op(id + "lamp", 0.4 + 0.6 * a);
        pop(id + "t", t - Wd(2, 1, 7), 0);
      },
    };
  });

  // S2 — every instinct: hold your breath (face close-up)
  scene([2, 2, -0.05], { cam: [[1.0, 960, 560], [1.12, 960, 520]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#1a1230"/><circle cx="960" cy="520" r="620" fill="url(#gGlowR)" opacity=".5"/>
      <g transform="translate(960 600) scale(1.35)">${P(id + "p", { hairStyle: "short", hair: "#3a2416", shirt: "#3a6fd6" })}
        <g id="${id}ch"><ellipse cx="-120" cy="110" rx="60" ry="46" fill="#f2c29b" stroke="${OL}" stroke-width="5"/><ellipse cx="120" cy="110" rx="60" ry="46" fill="#f2c29b" stroke="${OL}" stroke-width="5"/>
          <path d="M-30 128 Q0 136 30 128" stroke="${OL}" stroke-width="7" fill="none" stroke-linecap="round"/></g></g>
      ${big(id + "t", 960, 170, "HOLD YOUR BREATH?", 104, "w")}`,
    upd(lt, d, t) {
      const hold = sm(Wd(2, 2, 7) - 0.2, Wd(2, 2, 8) + 0.2, t);
      PL(id + "p", lt, { pupil: 0.8, brow: 0.9, open: 0.6 * (1 - hold), smile: -0.6, gaze: [0, -2] });
      op(id + "ch", hold); tf(id + "ch", `scale(${(0.8 + 0.2 * hold).toFixed(3)})`);
      op(id + "p-mouth", 1 - hold);
      pop(id + "t", t - Wd(2, 2, 7), 0);
    },
  }));

  // S3 — DON'T.
  scene([2, 3, -0.08], { cam: [[1.25, 960, 540], [1.0, 960, 540]], ease: LF.eo }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#2a0508"/><circle cx="960" cy="540" r="900" fill="url(#gGlowR)"/>
      ${big(id + "t", 960, 640, "DON'T.", 330, "r")}`,
    upd(lt) { pop(id + "t", lt, 0.02, 0.25, 2.2); },
  }));

  // S4 — lungs full at normal pressure; outside, almost nothing
  scene([2, 4, -0.05], { cam: [[1.0, 960, 540], [1.08, 900, 540]] }, (id) => {
    const arr = (x, y, a, c, n) => `<g transform="translate(${x} ${y}) rotate(${a})"><g id="${id}a${n}"><path d="M0 0 L90 0" stroke="${c}" stroke-width="16" stroke-linecap="round"/><path d="M90 -26 L130 0 L90 26Z" fill="${c}"/></g></g>`;
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#02080d"/>${LF.stars(31, 120)}
        <g transform="translate(700 600) scale(1.25)"><g id="${id}b">${xbody(id + "x")}</g></g>
        ${arr(640, 560, 180, "#ffcf3a", 0)}${arr(760, 560, 0, "#ffcf3a", 1)}${arr(700, 470, -90, "#ffcf3a", 2)}${arr(660, 650, 135, "#ffcf3a", 3)}${arr(740, 650, 45, "#ffcf3a", 4)}
        ${LF.card(1180, 230, 560, 250, "#0b1a24")}${mono(id + "m1", 1220, 300, "INSIDE YOUR LUNGS", 34, "#ffcf3a")}${big(id + "v1", 1220, 430, "1 ATM", 110, "s", "start")}
        ${LF.card(1180, 560, 560, 250, "#0b1a24")}${mono(id + "m2", 1220, 630, "OUTSIDE", 34, "#22d3ee")}${big(id + "v2", 1220, 760, "≈ 0", 110, "c", "start")}`,
      upd(lt, d, t) {
        const fill = 1 + 0.05 * Math.sin(lt * 2.2);
        tf(id + "xlungL", `translate(-58 -30) scale(${fill.toFixed(3)})`); tf(id + "xlungR", `translate(58 -30) scale(${fill.toFixed(3)})`);
        for (let i = 0; i < 5; i++) { const k = (lt * 0.9 + i * 0.2) % 1; tf(id + "a" + i, `translate(${(k * 60).toFixed(1)} 0)`); op(id + "a" + i, Math.sin(k * Math.PI) * sm(T(2, 5) - 0.3, T(2, 5) + 0.3, t)); }
        pop(id + "v1", lt, 0.6); op(id + "m1", sm(0.4, 0.8, lt)); pop(id + "v2", t - Wd(2, 5, 2), 0); op(id + "m2", sm(T(2, 5) - 0.2, T(2, 5) + 0.3, t));
      },
    };
  });

  // S5 — the air wants out: lungs swell like over-pumped balloons, then tear
  scene([2, 6, -0.05], { cam: [[1.0, 960, 560], [1.2, 960, 520]], shake: [0, 0, 0] }, (id) => {
    const tear = Wd(2, 7, 14);
    return {
      svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#070b14"/><circle cx="960" cy="520" r="700" fill="url(#gGlowC)" opacity=".35"/>
        <g transform="translate(960 640) scale(1.55)">${xbody(id + "x", { bones: false })}
          <g id="${id}cr" opacity="0" stroke="#ff3b3b" stroke-width="4" fill="none" stroke-linecap="round"><path d="M-80 -60 l14 18 l-10 14 l16 16"/><path d="M70 -50 l-12 20 l14 10 l-10 18"/><path d="M-50 20 l18 6 l-6 16"/></g></g>
        ${big(id + "t", 960, 160, "FAST.", 140, "s")}${big(id + "t2", 960, 1010, "YOUR LUNGS CAN TEAR", 90, "r")}`,
      upd(lt, d, t) {
        const sw = sm(T(2, 7) - 0.2, tear, t), s = 1 + sw * 0.55 + 0.02 * Math.sin(lt * 9) * sw;
        tf(id + "xlungL", `translate(-58 -30) scale(${s.toFixed(3)})`); tf(id + "xlungR", `translate(58 -30) scale(${s.toFixed(3)})`);
        op(id + "cr", sm(tear - 0.1, tear + 0.2, t)); pop(id + "t", t - Wd(2, 6, 5), 0); op(id + "t", 1 - sm(T(2, 7) + 0.5, T(2, 7) + 1.0, t)); pop(id + "t2", t - tear, 0);
        LF.tf(id + "cam", LF.$(id + "cam").getAttribute("transform") + (t > tear && t < tear + 0.5 ? ` translate(${Math.sin(lt * 60) * 10} ${Math.cos(lt * 53) * 8})` : ""));
      },
    };
  });

  // S6 — the opposite of underwater
  scene([2, 8, -0.05], { cam: [[1.0, 960, 540], [1.05, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="1160" height="1500" fill="#0d4c6e"/><rect x="960" y="-200" width="1160" height="1500" fill="#05060d"/>
      <g opacity=".5">${[...Array(8)].map((_, i) => `<path d="M${-100 + i * 140} -100 L${-40 + i * 140} 1200" stroke="#5cc4ea" stroke-width="30" opacity=".15"/>`).join("")}</g>
      <g transform="translate(960 0)">${LF.stars(41, 120, 960, 1080, 0)}</g>
      <path d="M960 -200 L960 1300" stroke="#fff" stroke-width="10"/>
      <g transform="translate(480 620) scale(.9)">${you(id + "ya")}<g id="${id}ub">${LF.bubbles(id + "q", 14, -60, -380, 120, 160, 9, "#dff6ff")}</g></g>
      <g transform="translate(1440 620) scale(.9)">${you(id + "yb")}<g id="${id}vap" opacity="0"><circle cx="30" cy="-160" r="22" fill="#e8f7ff"/><circle cx="70" cy="-150" r="32" fill="#e8f7ff" opacity=".7"/><circle cx="120" cy="-140" r="44" fill="#e8f7ff" opacity=".45"/></g></g>
      ${big(id + "l1", 480, 170, "UNDERWATER: HOLD", 84, "w")}${big(id + "l2", 1440, 170, "SPACE: LET GO", 84, "c")}`,
    upd(lt, d, t) { LF.bubLife(id + "q", 14, lt, 0.8, 14, 9); pop(id + "l1", lt, 0.3); pop(id + "l2", t - Wd(2, 8, 13), 0); op(id + "vap", sm(Wd(2, 8, 13), Wd(2, 8, 13) + 0.5, t)); tf(id + "vap", `translate(${(lt % 2) * 20} ${-(lt % 2) * 8})`); },
  }));

  // S7 — breathe out
  scene([2, 9, -0.05], { cam: [[1.1, 960, 520], [1.0, 960, 540]] }, (id) => ({
    svg: `${space(51)}<g transform="translate(700 640) scale(1.2)">${P(id + "p", { hairStyle: "short", hair: "#3a2416", shirt: "#3a6fd6" })}</g>
      <g id="${id}v">${[0, 1, 2, 3, 4, 5].map((i) => `<circle id="${id}v${i}" cx="700" cy="850" r="30" fill="#e8f7ff"/>`).join("")}</g>
      ${big(id + "t", 1380, 600, "EXHALE", 200, "c")}`,
    upd(lt) {
      PL(id + "p", lt, { open: 0.45, smile: -0.1, brow: 0.3, lid: 0.25 });
      for (let i = 0; i < 6; i++) { const k = ((lt * 0.7 + i / 6) % 1); set(id + "v" + i, "cx", (700 + k * 520).toFixed(1)); set(id + "v" + i, "cy", (850 - k * 160).toFixed(1)); set(id + "v" + i, "r", (20 + k * 60).toFixed(1)); op(id + "v" + i, (1 - k) * 0.6 * sm(0.1, 0.5, lt)); }
      pop(id + "t", lt, 0.2);
    },
  }));

  // S8 — you survived second zero
  scene([2, 10, -0.05], { cam: [[1.0, 960, 540], [1.06, 960, 540]] }, (id) => ({
    svg: `<rect x="-200" y="-200" width="2400" height="1500" fill="#0a1626"/>
      <g transform="translate(700 560)"><circle r="300" fill="#f4f1e6" stroke="${OL}" stroke-width="14"/><rect x="-40" y="-360" width="80" height="60" rx="10" fill="#c9cfd8" stroke="${OL}" stroke-width="8"/>
        ${[...Array(60)].map((_, i) => `<line x1="0" y1="-270" x2="0" y2="${i % 5 ? -255 : -235}" stroke="${OL}" stroke-width="${i % 5 ? 3 : 7}" transform="rotate(${i * 6})"/>`).join("")}
        <g id="${id}h"><path d="M-8 30 L0 -250 L8 30Z" fill="#d92b2b" stroke="${OL}" stroke-width="4"/></g><circle r="20" fill="${OL}"/></g>
      ${big(id + "n", 1340, 520, "0:01", 190, "w")}
      <g transform="translate(1340 760)"><g id="${id}ok"><circle r="80" fill="#2bb673" stroke="${OL}" stroke-width="8"/><path d="M-38 0 L-10 30 L42 -30" stroke="#fff" stroke-width="18" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g></g>`,
    upd(lt, d, t) { const k = eo(clamp((lt - 0.6) / 0.35)); tf(id + "h", `rotate(${(k * 6).toFixed(2)})`); txt(id + "nT", k > 0.5 ? "0:01" : "0:00"); pop(id + "n", lt, 0.1); pop(id + "ok", t - Wd(2, 10, 2), 0, 0.35, 0.2); },
  }));

  // S9 — now the strange part starts: push into the floating body
  scene([2, 11, -0.05], { cam: [[1.0, 960, 540], [2.6, 930, 420]], ease: (k) => k * k * k }, (id) => ({
    svg: `${space(61)}${LF.earth(id + "e", 1600, 1300, 700)}<g transform="translate(940 640)"><g id="${id}f">${you(id + "y")}</g></g>`,
    upd(lt, d, t) { LF.earthLife(id + "e", t); tf(id + "f", `rotate(${(-6 + lt * 3).toFixed(2)})`); },
  }));
})();
