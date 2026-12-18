// Stories X-Ray — brand sting (owner 18/12/2026: "mostrar el loguito justo antes de la mejor parte, la X súper animada").
// The channel logo (the X: left half solid silver, right half x-rayed in mint with a red dot) appears for ~1.3 s right
// before the payoff, NEVER in the first seconds (SYSTEM_3 §3: no logo/intro on the first frame). tools/hf_build.py injects
// it automatically from videos/<id>/xr3.json (macroloop close) or meta.json "brand_sting": {"at": s} / false.
// Lockup (owner 18/12): "STORIES" Space Grotesk wide-tracked + "X-RAY" big in Anton, thick and readable on a phone.
// Animation: the two bars fly in and crash into an X (impact ring + shake), a mint scan line sweeps right-to-left and
// x-rays the right half, the red dot pops and pulses, data runs along the x-ray tubes, the wordmark is scanned in,
// then the X leaves (zoom through camera or spin away). Entry/exit variants are chosen per video so it never looks stamped.
// Everything is a pure function of t (HyperFrames renders frame by frame). No flashes (CERO DESTELLOS): only a smooth dim.
(function () {
  const XR = window.XR;
  const sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
  const cl = (x) => Math.min(1, Math.max(0, x));
  const back = (x) => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  const outC = (x) => 1 - Math.pow(1 - x, 3);
  const inOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const MINT = "#5CE6EE", MINT2 = "#9FF6EE";

  const bar = (kind, id) => {
    // local axis +x; rounded bar 520 x 124
    if (kind === "silver")
      return `<g id="${id}"><g transform="rotate(${id.includes("b1") ? 45 : -45})">
        <rect x="-260" y="-62" width="520" height="124" rx="62" fill="url(#xst-sil)"/>
        <rect x="-232" y="-50" width="464" height="22" rx="11" fill="#ffffff" opacity=".55"/>
        <rect x="-260" y="-62" width="520" height="124" rx="62" fill="none" stroke="#7d7f7b" stroke-width="3" opacity=".7"/></g></g>`;
    const b1 = id.includes("b1");
    const end = b1
      ? `<circle cx="196" cy="0" r="17" fill="#06161b" stroke="${MINT2}" stroke-width="4.5"/>`
      : `<g id="xst-dotg" transform="translate(196 0)"><circle id="xst-dotring" r="18" fill="none" stroke="#ff3b3b" stroke-width="4" opacity="0"/>
           <g id="xst-dot"><circle r="19" fill="#ff2b2b" filter="url(#xst-glow)"/><circle r="19" fill="#ff3434" stroke="#ffd9d9" stroke-width="3.5"/><circle cx="-6" cy="-6" r="5" fill="#fff" opacity=".8"/></g></g>`;
    return `<g id="${id}"><g transform="rotate(${b1 ? 45 : -45})">
      <rect x="-260" y="-62" width="520" height="124" rx="62" fill="#0a2a33" fill-opacity=".62"/>
      <rect x="-260" y="-62" width="520" height="124" rx="62" fill="none" stroke="${MINT}" stroke-width="7" filter="url(#xst-glow)"/>
      <rect x="-244" y="-46" width="488" height="92" rx="46" fill="none" stroke="${MINT}" stroke-width="2" opacity=".45"/>
      <path d="M-30 -24 H170 M-30 24 H170" stroke="${MINT2}" stroke-width="3" opacity=".7"/>
      <path d="M0 0 H178" stroke="${MINT2}" stroke-width="3.5"/>
      <path class="xst-data" d="M-30 0 H178" stroke="#ffffff" stroke-width="5" stroke-linecap="round" stroke-dasharray="26 380" opacity=".9"/>
      ${end}</g></g>`;
  };

  XR.sting = (o) => {
    if (window.XR_CLEAN) return;                      // clean frames (thumbnails) never show it
    const at = +o.at, D = +(o.dur || 1.3), entry = o.entry | 0, exit = o.exit | 0;
    const CX = 520, CY = 950, S = 1.3;               // safe zone (x 90-930, y > 288); lockup above the X so the subtitles (top 1290, z 32) stay clear
    // pace (owner 18/12: "un poquito más lento"): the build-up is stretched by k, the X holds alive while the narrator
    // says the brand line, and the exit always takes the last 0.3*k s
    const k = Math.min(1.45, Math.max(1, D / 1.3));
    const root = document.getElementById("root");
    const div = document.createElement("div");
    div.id = "xrsting";
    div.innerHTML = `<svg viewBox="0 0 1080 1920" width="1080" height="1920" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="xst-sil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbfbf8"/><stop offset=".55" stop-color="#dcdcd6"/><stop offset="1" stop-color="#a5a6a1"/></linearGradient>
        <radialGradient id="xst-bg" cx="48%" cy="45%" r="75%"><stop offset="0" stop-color="#0b2b35" stop-opacity=".80"/><stop offset=".6" stop-color="#050b10" stop-opacity=".90"/><stop offset="1" stop-color="#020406" stop-opacity=".96"/></radialGradient>
        <filter id="xst-glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
        <filter id="xst-soft" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="16"/></filter>
        <clipPath id="xst-cl" clipPathUnits="userSpaceOnUse"><rect id="xst-clL" x="-700" y="-700" width="1000" height="1400"/></clipPath>
        <clipPath id="xst-cr" clipPathUnits="userSpaceOnUse"><rect id="xst-clR" x="300" y="-700" width="400" height="1400"/></clipPath>
        <clipPath id="xst-cw" clipPathUnits="userSpaceOnUse"><rect id="xst-clW" x="90" y="282" width="0" height="90"/></clipPath>
        <filter id="xst-tsh" x="-20%" y="-40%" width="140%" height="180%"><feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#000" flood-opacity=".75"/></filter>
      </defs>
      <rect id="xst-dim" width="1080" height="1920" fill="url(#xst-bg)"/>
      <g transform="translate(${CX} ${CY})"><g id="xst-rings" fill="none" stroke="${MINT}">
        <circle r="350" stroke-width="3" opacity=".35"/><circle r="410" stroke-width="2" opacity=".18"/>
        <circle r="372" stroke-width="10" stroke-dasharray="3 34" opacity=".35"/>
        <path d="M-350 0 A350 350 0 0 1 0 -350" stroke-width="6" opacity=".8" filter="url(#xst-glow)"/></g>
        <circle id="xst-wave" r="120" fill="none" stroke="${MINT2}" stroke-width="10" opacity="0"/></g>
      <g transform="translate(${CX} ${CY})"><g id="xst-x">
        <ellipse cx="0" cy="250" rx="230" ry="26" fill="#000" opacity=".45" filter="url(#xst-soft)"/>
        <g clip-path="url(#xst-cl)">${bar("silver", "xst-b2s")}${bar("silver", "xst-b1s")}</g>
        <g clip-path="url(#xst-cr)">${bar("xray", "xst-b2x")}${bar("xray", "xst-b1x")}</g>
        <g id="xst-scan" opacity="0"><rect x="-34" y="-330" width="68" height="660" fill="${MINT}" opacity=".28" filter="url(#xst-soft)"/>
          <rect x="-3.5" y="-330" width="7" height="660" fill="${MINT2}"/><rect x="-1.5" y="-330" width="3" height="660" fill="#fff"/></g>
      </g></g>
      <g id="xst-wordg">
        <g clip-path="url(#xst-cw)"><text x="${CX}" y="354" text-anchor="middle" font-family="XRSG, 'Space Grotesk', sans-serif" font-weight="700" font-size="60" letter-spacing="24" fill="#ffffff" filter="url(#xst-tsh)">STORIES</text></g>
        <rect id="xst-cur" x="90" y="294" width="6" height="74" fill="${MINT2}" opacity="0"/>
        <rect id="xst-rl" x="0" y="331" width="0" height="5" rx="2.5" fill="${MINT}"/><rect id="xst-rr" x="0" y="331" width="0" height="5" rx="2.5" fill="${MINT}"/>
        <g transform="translate(${CX} 520)"><g id="xst-xr" opacity="0"><text x="0" y="0" text-anchor="middle" font-family="XRAN, Anton, Impact, sans-serif" font-size="176" letter-spacing="6" fill="${MINT}" stroke="#03141a" stroke-width="12" paint-order="stroke fill" stroke-linejoin="round" filter="url(#xst-tsh)">X-RAY</text></g></g></g>
    </svg>`;
    root.insertBefore(div, document.getElementById("subs"));
    const $ = (id) => document.getElementById(id);
    const E = {}; for (const id of ["xst-dim", "xst-rings", "xst-wave", "xst-x", "xst-b1s", "xst-b1x", "xst-b2s", "xst-b2x", "xst-clL", "xst-clR",
      "xst-scan", "xst-dot", "xst-dotring", "xst-clW", "xst-cur", "xst-rl", "xst-rr", "xst-xr", "xst-wordg"]) E[id] = $(id);
    const data = div.querySelectorAll(".xst-data");
    const R2 = Math.SQRT1_2;

    XR.life((t) => {
      const U = t - at;
      if (U < 0 || U > D) { div.style.visibility = "hidden"; return; }
      div.style.visibility = "visible";
      const u = U / k;                                  // build-up clock (slower by k)
      const fadeOut = 1 - sm(D - 0.22 * k, D, U);
      E["xst-dim"].setAttribute("opacity", sm(0, 0.14, u) * fadeOut);
      E["xst-rings"].setAttribute("transform", `rotate(${-30 + u * 70}) scale(${0.72 + 0.28 * outC(cl(u / 0.4)) + 0.05 * u})`);
      E["xst-rings"].setAttribute("opacity", sm(0.04, 0.3, u) * fadeOut);

      // 1) entry: bars crash into an X (impact at 0.24 s)
      const e = cl(u / 0.24), kb = back(e);
      let d1 = 0, d2 = 0, sc = 1, rot = 0;
      if (entry === 0) { d1 = (1 - kb) * -1150; d2 = (1 - kb) * -1150; }          // from top-left and bottom-left
      else if (entry === 1) { d1 = (1 - kb) * 1150; d2 = (1 - kb) * -1150; }      // from bottom-right and bottom-left
      else { sc = 0.12 + 0.88 * kb; rot = (1 - outC(e)) * -220; }               // spinning in from the center
      const tr1 = `translate(${d1 * R2} ${d1 * R2})`, tr2 = `translate(${d2 * R2} ${-d2 * R2})`;
      E["xst-b1s"].setAttribute("transform", tr1); E["xst-b1x"].setAttribute("transform", tr1);
      E["xst-b2s"].setAttribute("transform", tr2); E["xst-b2x"].setAttribute("transform", tr2);
      const hit = u - 0.24, shk = hit > 0 ? Math.exp(-hit * 22) : 0;
      const sx = shk * 16 * Math.sin(hit * 95), sy = shk * 10 * Math.cos(hit * 83);
      E["xst-wave"].setAttribute("r", 120 + 520 * outC(cl(hit / 0.42)));
      E["xst-wave"].setAttribute("opacity", hit > 0 ? 0.85 * (1 - cl(hit / 0.42)) : 0);
      E["xst-wave"].setAttribute("stroke-width", 12 * (1 - cl(hit / 0.42)) + 1);

      // 2) scan: mint line sweeps right-to-left and x-rays the right half
      const sp = inOut(cl((u - 0.3) / 0.3)), cut = 330 * (1 - sp);
      E["xst-clL"].setAttribute("width", 700 + cut);
      E["xst-clR"].setAttribute("x", cut);
      E["xst-scan"].setAttribute("transform", `translate(${cut} 0)`);
      E["xst-scan"].setAttribute("opacity", sm(0.27, 0.32, u) * (1 - sm(0.6, 0.7, u)));
      for (const p of data) p.setAttribute("stroke-dashoffset", 380 - ((u * 700) % 406));

      // 3) red dot pops, then pulses
      const dp = cl((u - 0.58) / 0.16);
      E["xst-dot"].setAttribute("transform", `scale(${u < 0.58 ? 0 : back(dp)})`);
      const ph = u > 0.62 ? ((u - 0.62) / 0.34) % 1 : 0;
      E["xst-dotring"].setAttribute("r", 18 + 46 * ph);
      E["xst-dotring"].setAttribute("opacity", u > 0.62 ? 0.9 * (1 - ph) : 0);

      // 4) lockup: STORIES scanned in (wide tracking), mint rules draw outward, X-RAY punches in (Anton)
      const wp = outC(cl((u - 0.46) / 0.28));
      E["xst-clW"].setAttribute("width", 840 * wp);
      E["xst-cur"].setAttribute("x", 90 + 840 * wp);
      E["xst-cur"].setAttribute("opacity", sm(0.44, 0.48, u) * (1 - sm(0.72, 0.8, u)));
      const rw = 150 * outC(cl((u - 0.62) / 0.3));
      E["xst-rl"].setAttribute("x", 300 - rw); E["xst-rl"].setAttribute("width", rw);
      E["xst-rr"].setAttribute("x", 740); E["xst-rr"].setAttribute("width", rw);
      const xp = cl((u - 0.6) / 0.2);
      E["xst-xr"].setAttribute("opacity", sm(0, 0.35, xp));
      E["xst-xr"].setAttribute("transform", `scale(${u < 0.6 ? 1.45 : 1.45 - 0.45 * back(xp)})`);

      // 5) idle life + exit (zoom through the camera, or spin away)
      const x = cl((U - (D - 0.3 * k)) / (0.3 * k)), x2 = x * x;
      let esc = 1, erot = 0, eop = 1;
      if (exit === 0) { esc = 1 + x2 * 5.5; eop = 1 - sm(0.15, 0.8, x); }
      else { esc = 1 - 0.85 * x2; erot = x2 * 200; eop = 1 - sm(0.5, 1, x); }
      const breathe = 1 + 0.025 * Math.sin(Math.max(0, u - 0.3) * 9), wob = 2.5 * Math.sin(Math.max(0, u - 0.3) * 6);
      E["xst-x"].setAttribute("transform", `translate(${sx} ${sy}) rotate(${rot + wob * (1 - x) + erot}) scale(${S * sc * breathe * esc})`);
      E["xst-x"].setAttribute("opacity", eop);
      E["xst-wordg"].setAttribute("opacity", 1 - sm(0, 0.6, x));
      E["xst-wordg"].setAttribute("transform", `translate(0 ${-x2 * 40})`);
    });
  };
})();
