/* xr063: every shot that is ours, on the film clock. OURS[id] = { t0, t1, k: "gap"|"rock", f(t) -> parameters for GAP.draw / ROCK.draw } */
(function () {
  const sm = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * u * (u * (u * 6 - 15) + 10); }, mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  const fall = (d) => d < 0 ? Math.min(3.4, 9.81 * d * d) : d < .1 ? .08 * (d / .1) * (1 - d / .1) : 0, kick = (d) => d > 0 ? .012 * Math.exp(-d * 13) * Math.sin(d * 75) : 0, leave = (d) => d > 0 ? -Math.min(3.4, 9.81 * d * d) : 0;
  /* stones in turn: [text, lands at, falls out at] */
  const stones = (t, L) => { let r = { say: L[0][0], slab: 3.4, dust: -1, j: 0 }; for (const [say, hit, out] of L) if (t >= hit - .37) r = { say, slab: t < out ? fall(t - hit) : leave(t - out), dust: t - hit, j: kick(t - hit) }; return r; };
  const gap = (t, cam, aim, L, o = {}) => { const s = L ? stones(t, L) : { slab: 3.4, dust: -1, j: 0 }; return { cam: [cam[0], cam[1] + s.j, cam[2]], aim: [aim[0], aim[1] + s.j, aim[2]], fov: .80, slab: s.slab, say: s.say, dust: s.dust, t, ...o }; };
  const orbit = (az, r, y, aim, o) => ({ cam: [Math.sin(az) * r, y, Math.cos(az) * r], aim, fov: .62, scan: -.2, ...o });
  /* a guess falls, jams askew half way (it does not fit), shakes, comes loose and drops through. a = starts to fall, it catches at a + .36 */
  const tryIn = (t, a, out, sg = 1) => { const H0 = .34, d = t - a - .36, o = t - out; if (d < 0) return { slab: Math.min(3.4, H0 + 9.81 * d * d * 2.2), tilt: 0 }; if (o > 0) return { slab: Math.max(-3.4, H0 - 9.81 * o * o), tilt: sg * (.085 * Math.max(0, 1 - o / .22)) };
    const c = 1 - Math.exp(-d * 11) * Math.cos(d * 24); return { slab: H0 - .05 * Math.exp(-d * 9) * Math.sin(d * 26) + .004 * Math.sin(d * 31), tilt: sg * (.085 * c + .006 * Math.sin(d * 23)) }; };
  const w3 = (t) => sm(9.9, 11.2, t);   // the camera reads her sentence word by word
  window.OURS = {
    /* ---- 25/12 re-edit, on the FILM clock: one idea, the reply-shaped hole under her message. A guess drops in and out, hours cross it, a "No." fits and it is over, nothing else fits */
    g1: { t0: 2.70, t1: 4.84, k: "gap", f: (t) => { const k = sm(2.2, 3.9, t), q = tryIn(t, 3.44, 4.44, -1); return { ...gap(t, mix([.05, .30, 5.9], [.55, -.72, 6.6], k), mix([.17, .30, 0], [.13, .0, 0], k), null), ...q, say: "busy", low: 1 }; } },   // the bubble of her phone, one cut later: same words, same 'Seen', and under it the place of the answer
    g2: { t0: 6.05, t1: 7.64, k: "gap", f: (t) => { const u = (t - 6.05) / 1.55, k = sm(5.4, 8.6, t), w = 1.25 * Math.sin(-Math.PI / 2 + u * Math.PI * 2.0); return gap(t, mix([-.45, -.75, 7.2], [.10, -.95, 6.1], k), mix([.13, .02, 0], [.13, -.12, 0], k), null, { lk: [Math.sin(w) * 4.4, 1.0 + 2.6 * Math.cos(w), 3.3], warm: .30 + 1.35 * Math.pow(Math.max(0, Math.cos(w * 1.1)), .8) }); } },
    g3: { t0: 10.0, t1: 11.46, k: "gap", f: (t) => { const k = sm(9.4, 12.2, t), j = kick(t - 10.80); return { ...gap(t, mix([-1.25, .05, 4.5], [.55, .25, 4.7], w3(t)), mix([-.42, .50, 0], [.74, .50, 0], w3(t)), null, { msg: t < 10.33 ? "Are we okay?" : t < 10.52 ? "ARE we okay?" : t < 10.76 ? "Are WE okay?" : "Are we OKAY?", warm: .55 }) }; } },
    g4: { t0: 13.4, t1: 16.36, k: "gap", f: (t) => { const k = sm(12.6, 17.4, t); return gap(t, mix([-1.10, -1.15, 7.0], [.20, -.66, 6.35], k), mix([.12, .14, 0], [.13, -.06, 0], k), [["No.", 14.19, 99]], { warm: 1 + .45 * sm(14.6, 16.2, t) }); } },
    g5: { t0: 52.16, t1: 54.63, k: "gap", f: (t) => { const k = sm(51.2, 55.8, t), a = t < 53.40, q = a ? tryIn(t, 52.24, 53.02, 1) : tryIn(t, 53.42, 99, -1); return { ...gap(t, mix([1.95, -1.35, 6.9], [1.15, -1.05, 6.3], k), [.12, -.02, 0], null), ...q, say: a ? "asleep?" : "mad at me?", low: 1, warm: .85 }; } },
    g8: { t0: 46.437, t1: 47.88, k: "gap", f: (t) => { const k = sm(45.6, 48.8, t); return { ...gap(t, mix([-1.7, -.95, 6.8], [-1.0, -.80, 6.4], k), [.13, .0, 0], null), ...tryIn(t, 46.62, 99, 1), say: "why?", low: 1, warm: .9 }; } },
    g6: { t0: 64.837, t1: 68.63, k: "gap", f: (t) => { const k = sm(64.6, 66.5, t), n = t < 67.70 ? 0 : 1, q = n ? tryIn(t, 67.74, 99, -1) : tryIn(t, 66.40, 67.30, 1); return { ...gap(t, mix([.10, -.10, 6.3], [-.55, -.62, 6.8], k), mix([.17, .05, 0], [.13, .03, 0], k), null), ...q, say: n ? "over" : "fine", low: 1, warm: .9 }; } },
    /* the doubt rock: two still views from the same camera (closed, seen through); doubt_rock.py wipes the line between them */
    g7: { t0: 68.587, t1: 71.05, k: "gap", f: (t) => { const k = sm(67.6, 72.4, t); return { ...gap(t, mix([-2.9, -1.75, 4.9], [-2.2, -1.45, 4.9], k), mix([.10, -.02, 0], [.12, -.04, 0], k), null), ...tryIn(t, 69.24, 99, 1), say: "fine|over", low: 1, warm: .95 }; } },   // closer, on "That's your 50-50"
    dr0: { t0: 0, t1: 0, k: "rock", f: () => orbit(.10, 6.0, 1.55, [0, 1.50, 0], { seed: 3.7, scan: -.4 }) },
    dr1: { t0: 0, t1: 0, k: "rock", f: () => orbit(.10, 6.0, 1.55, [0, 1.50, 0], { seed: 3.7, scan: 1.4 }) },
    s14: { t0: 21.50, t1: 24.35, k: "rock", f: (t) => { const k = sm(21.0, 25.6, t), az = -.46 + .46 * k, r = 6.1 - 1.7 * k; return { cam: [Math.sin(az) * r, 1.50 + .16 * k, Math.cos(az) * r], aim: [0, .80 + .06 * k, 0], fov: .62, scan: -.03 + 1.07 * sm(21.95, 23.75, t), tight: sm(22, 25, t) }; } },
    s10: { t0: 24.35, t1: 26.95, k: "rock", f: (t) => { const k = sm(23.8, 27.8, t), az = .55 - .42 * k, r = 4.3 - 1.0 * k; return { cam: [Math.sin(az) * r, 1.62 - .10 * k, Math.cos(az) * r], aim: [.02, .92, 0], fov: .62, scan: 1.3, tight: 1 + .4 * k, zap: t < 25.95 ? 0 : Math.min(1, (t - 25.95) / .95) }; } },
    s11k: { t0: 28.75, t1: 31.90, k: "rock", f: (t) => { const k = sm(28.0, 33.0, t); return orbit(-.78 + .50 * k, 6.4 - 1.5 * k, 1.75 - .25 * k, [0, .82, 0], { scan: -.03 + 1.07 * sm(28.95, 30.15, t), tight: sm(29, 32, t) }); } },
    s15: { t0: 31.45, t1: 34.20, k: "rock", f: (t) => { const k = sm(30.6, 35.6, t); return orbit(.30 - .34 * k, 6.0 - .8 * k, 1.45, [0, .82, 0], { seed: 3.7, scan: -.03 + .53 * sm(31.65, 33.10, t) + .008 * Math.sin(Math.max(0, t - 33.1) * 5), tight: sm(32, 35, t) }); } },   // the line stops exactly in the middle: 50-50
    s16: { t0: 34.60, t1: 37.30, k: "rock", f: (t) => { const k = sm(33.8, 38.4, t); return orbit(-.10 + .30 * k, 8.6 - 1.4 * k, 1.55, [.02, .92, 0], { split: .5, tight: sm(35, 38, t), seed: 0 }); } },
    s17: { t0: 37.30, t1: 38.70, k: "rock", f: (t) => { const k = sm(36.7, 39.4, t); return orbit(.34 - .40 * k, 3.5 - .65 * k, 1.42 - .05 * k, [.08, 1.10, .05], { scan: 1.3, tight: 1 + .5 * sm(37.2, 38.4, t) }); } },
    s18: { t0: 38.25, t1: 40.65, k: "rock", f: (t) => { const k = sm(37.4, 41.8, t); return orbit(-.34 + .30 * k, 4.9 - 1.0 * k, 1.38, [0, .86, 0], { seed: 3.7, scan: .5 + .035 * Math.sin((t - 38.25) * 3.1), tight: sm(38, 41, t) }); } },
    s19: { t0: 42.95, t1: 45.20, k: "rock", f: (t) => { const k = sm(42.2, 46.0, t); return orbit(.10 - .24 * k, 8.0 - .6 * k, 1.55, [.02, .92, 0], { split: .5 + .32 * sm(43.0, 44.5, t), tight: 1, seed: 0 }); } },
    r1: { t0: 0, t1: 3.0, k: "rock", f: (t) => orbit(-.62 + .16 * t / 3, 6.3, 1.2, [0, .84, 0], { seed: 3.7 }) },
    r2: { t0: 0, t1: 3.0, k: "rock", f: (t) => orbit(.40 + .16 * t / 3, 6.3, 1.2, [0, .84, 0], { seed: 9.1 }) },
    q0: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(-0.5, 6.6, 1.25, [0, .84, 0], { seed: 3.7 }) },
    q1: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(0.35, 6.6, 1.25, [0, .84, 0], { seed: 9.1 }) },
    q2: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(-0.1, 6.6, 1.25, [0, .84, 0], { seed: 14.3 }) },
    q3: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(0.7, 6.6, 1.25, [0, .84, 0], { seed: 21.9 }) },
    q4: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(-0.9, 6.6, 1.25, [0, .84, 0], { seed: 33.1 }) },
    q5: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(0.1, 6.6, 1.25, [0, .84, 0], { seed: 47.7 }) },
    s23: { t0: 73.037, t1: 76.28, k: "gap", f: (t) => { const k = sm(71.6, 78.0, t), n = t < 74.18 ? 0 : t < 75.28 ? 1 : 2, q = [tryIn(t, 73.12, 73.86, 1), tryIn(t, 74.20, 74.96, -1), tryIn(t, 75.30, 76.10, 1)][n]; return { ...gap(t, mix([-1.05, -.95, 7.0], [.80, -.38, 6.5], k), mix([.12, -.04, 0], [.13, -.12, 0], k), null), ...q, say: ["too much?", "wrong person?", "it's over"][n], low: 1 }; } },
    s30: { t0: 81.817, t1: 85.24, k: "gap", f: (t) => { const k = sm(80.8, 86.8, t); return gap(t, mix([-.62, -.80, 7.4], [.10, -.60, 6.1], k), mix([.10, .12, 0], [.13, -.16, 0], k), [["No.", 50, 82.767]]); } },
  };
})();
