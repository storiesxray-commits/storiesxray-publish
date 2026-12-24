/* xr063: every shot that is ours, on the film clock. OURS[id] = { t0, t1, k: "gap"|"rock", f(t) -> parameters for GAP.draw / ROCK.draw } */
(function () {
  const sm = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * u * (u * (u * 6 - 15) + 10); }, mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  const fall = (d) => d < 0 ? Math.min(3.4, 9.81 * d * d) : d < .1 ? .08 * (d / .1) * (1 - d / .1) : 0, kick = (d) => d > 0 ? .012 * Math.exp(-d * 13) * Math.sin(d * 75) : 0, leave = (d) => d > 0 ? -Math.min(3.4, 9.81 * d * d) : 0;
  /* stones in turn: [text, lands at, falls out at] */
  const stones = (t, L) => { let r = { say: L[0][0], slab: 3.4, dust: -1, j: 0 }; for (const [say, hit, out] of L) if (t >= hit - .37) r = { say, slab: t < out ? fall(t - hit) : leave(t - out), dust: t - hit, j: kick(t - hit) }; return r; };
  const gap = (t, cam, aim, L, o = {}) => { const s = L ? stones(t, L) : { slab: 3.4, dust: -1, j: 0 }; return { cam: [cam[0], cam[1] + s.j, cam[2]], aim: [aim[0], aim[1] + s.j, aim[2]], fov: .80, slab: s.slab, say: s.say, dust: s.dust, t, ...o }; };
  const orbit = (az, r, y, aim, o) => ({ cam: [Math.sin(az) * r, y, Math.cos(az) * r], aim, fov: .62, scan: -.2, ...o });
  window.OURS = {
    s14: { t0: 21.50, t1: 24.35, k: "rock", f: (t) => { const k = sm(21.0, 25.6, t), az = -.46 + .46 * k, r = 6.1 - 1.7 * k; return { cam: [Math.sin(az) * r, 1.50 + .16 * k, Math.cos(az) * r], aim: [0, .80 + .06 * k, 0], fov: .62, scan: -.03 + 1.07 * sm(21.95, 23.75, t), tight: sm(22, 25, t) }; } },
    s10: { t0: 24.35, t1: 26.95, k: "rock", f: (t) => { const k = sm(23.8, 27.8, t), az = .55 - .42 * k, r = 4.3 - 1.0 * k; return { cam: [Math.sin(az) * r, 1.62 - .10 * k, Math.cos(az) * r], aim: [.02, .92, 0], fov: .62, scan: 1.3, tight: 1 + .4 * k, zap: t < 25.95 ? 0 : Math.min(1, (t - 25.95) / .95) }; } },
    s11k: { t0: 28.75, t1: 31.90, k: "rock", f: (t) => { const k = sm(28.0, 33.0, t); return orbit(-.78 + .50 * k, 6.4 - 1.5 * k, 1.75 - .25 * k, [0, .82, 0], { scan: -.03 + 1.07 * sm(28.95, 30.15, t), tight: sm(29, 32, t) }); } },
    s15: { t0: 31.90, t1: 34.60, k: "rock", f: (t) => { const k = sm(31.0, 35.8, t), a = sm(32.05, 32.75, t) * .42 - sm(32.80, 33.05, t) * .10, b = sm(33.15, 33.75, t) * .34; return orbit(.34 - .46 * k, 5.8 - 1.0 * k, 1.45, [0, .82, 0], { seed: 9.1, fail: 1, scan: .05 + a + b }); } },
    s16: { t0: 34.60, t1: 37.30, k: "rock", f: (t) => { const k = sm(33.8, 38.4, t); return orbit(-.10 + .30 * k, 8.6 - 1.4 * k, 1.55, [.02, .92, 0], { split: .5, tight: sm(35, 38, t), seed: 0 }); } },
    s17: { t0: 37.30, t1: 38.70, k: "rock", f: (t) => { const k = sm(36.7, 39.4, t); return orbit(.34 - .40 * k, 3.5 - .65 * k, 1.42 - .05 * k, [.08, 1.10, .05], { scan: 1.3, tight: 1 + .5 * sm(37.2, 38.4, t) }); } },
    s18: { t0: 38.70, t1: 40.65, k: "rock", f: (t) => { const k = sm(38.0, 41.6, t), p = (t - 38.70) / .74, u = p - Math.floor(p); return orbit(-.55 + .55 * k, 5.4 - 1.5 * k, 1.30 + .12 * k, [0, .82, 0], { seed: 9.1, fail: 1, scan: .10 + (.55 + .10 * Math.floor(p)) * sm(0, .82, u) }); } },
    s19: { t0: 42.95, t1: 45.20, k: "rock", f: (t) => { const k = sm(42.2, 46.0, t); return orbit(.10 - .24 * k, 8.0 - .6 * k, 1.55, [.02, .92, 0], { split: .5 + .32 * sm(43.0, 44.5, t), tight: 1, seed: 0 }); } },
    r1: { t0: 0, t1: 3.0, k: "rock", f: (t) => orbit(-.62 + .16 * t / 3, 6.3, 1.2, [0, .84, 0], { seed: 3.7 }) },
    r2: { t0: 0, t1: 3.0, k: "rock", f: (t) => orbit(.40 + .16 * t / 3, 6.3, 1.2, [0, .84, 0], { seed: 9.1 }) },
    q0: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(-0.5, 6.6, 1.25, [0, .84, 0], { seed: 3.7 }) },
    q1: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(0.35, 6.6, 1.25, [0, .84, 0], { seed: 9.1 }) },
    q2: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(-0.1, 6.6, 1.25, [0, .84, 0], { seed: 14.3 }) },
    q3: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(0.7, 6.6, 1.25, [0, .84, 0], { seed: 21.9 }) },
    q4: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(-0.9, 6.6, 1.25, [0, .84, 0], { seed: 33.1 }) },
    q5: { t0: 0, t1: 1, k: "rock", f: (t) => orbit(0.1, 6.6, 1.25, [0, .84, 0], { seed: 47.7 }) },
    s23: { t0: 56.00, t1: 59.45, k: "gap", f: (t) => { const k = sm(54.6, 61.0, t); return gap(t, mix([-1.05, -.95, 7.0], [.80, -.28, 6.5], k), mix([.12, -.04, 0], [.12, -.15, 0], k), [["too much?", 56.75, 57.24], ["wrong person?", 58.00, 58.22], ["it's over", 58.98, 99]]); } },
    s30: { t0: 65.00, t1: 68.55, k: "gap", f: (t) => { const k = sm(64.0, 70.0, t); return gap(t, mix([-.62, -.80, 7.4], [.10, -.60, 6.0], k), mix([.08, .12, 0], [.12, -.18, 0], k), [["No.", 50, 65.95]]); } },
  };
})();
