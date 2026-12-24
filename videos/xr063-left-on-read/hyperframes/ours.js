/* xr063: every shot that is ours, on the film clock. OURS[id] = { t0, t1, k: "gap"|"rock", f(t) -> parameters for GAP.draw / ROCK.draw } */
(function () {
  const sm = (a, b, t) => { const u = Math.min(1, Math.max(0, (t - a) / (b - a))); return u * u * u * (u * (u * 6 - 15) + 10); }, mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  const fall = (d) => d < 0 ? Math.min(3.4, 9.81 * d * d) : d < .1 ? .08 * (d / .1) * (1 - d / .1) : 0, kick = (d) => d > 0 ? .012 * Math.exp(-d * 13) * Math.sin(d * 75) : 0, leave = (d) => d > 0 ? -Math.min(3.4, 9.81 * d * d) : 0;
  /* stones in turn: [text, lands at, falls out at] */
  const stones = (t, L) => { let r = { say: L[0][0], slab: 3.4, dust: -1, j: 0 }; for (const [say, hit, out] of L) if (t >= hit - .37) r = { say, slab: t < out ? fall(t - hit) : leave(t - out), dust: t - hit, j: kick(t - hit) }; return r; };
  const gap = (t, cam, aim, L, o = {}) => { const s = L ? stones(t, L) : { slab: 3.4, dust: -1, j: 0 }; return { cam: [cam[0], cam[1] + s.j, cam[2]], aim: [aim[0], aim[1] + s.j, aim[2]], fov: .80, slab: s.slab, say: s.say, dust: s.dust, t, ...o }; };
  const orbit = (az, r, y, aim, o) => ({ cam: [Math.sin(az) * r, y, Math.cos(az) * r], aim, fov: .62, scan: -.2, ...o });
  window.OURS = {
    s07: { t0: 10.05, t1: 11.30, k: "gap", f: (t) => { const k = sm(9.6, 11.9, t), m = t < 10.36 ? "ARE we okay?" : t < 10.70 ? "Are WE okay?" : "Are we OKAY?"; return gap(t, mix([-1.6, -.10, 6.3], [1.35, .62, 5.9], k), mix([.10, .70, 0], [.25, .72, 0], k), null, { msg: m }); } },
    s09: { t0: 13.20, t1: 16.55, k: "gap", f: (t) => { const k = sm(12.2, 17.4, t); return gap(t, mix([-1.25, -1.45, 7.4], [.55, -.35, 6.7], k), mix([.06, .18, 0], [.12, -.18, 0], k), [["No.", 14.25, 99]]); } },
    s12: { t0: 18.05, t1: 19.80, k: "rock", f: (t) => { const k = sm(17.0, 21.2, t); return orbit(-1.05 + .50 * k, 8.4 - 2.2 * k, .62 + .55 * k, [0, .95, 0], { seed: 3.7 }); } },
    s14: { t0: 21.65, t1: 24.15, k: "rock", f: (t) => ROCK.s14(t) },
    s15: { t0: 24.15, t1: 25.85, k: "rock", f: (t) => { const k = sm(23.4, 27.0, t), a = sm(24.2, 24.75, t) * .42 - sm(24.78, 24.98, t) * .10, b = sm(25.02, 25.5, t) * .34; return orbit(.30 - .42 * k, 5.6 - .9 * k, 1.45, [0, .82, 0], { seed: 9.1, fail: 1, scan: .05 + a + b }); } },
    s16: { t0: 25.85, t1: 28.45, k: "rock", f: (t) => { const k = sm(25.0, 29.6, t); return orbit(-.10 + .30 * k, 8.6 - 1.4 * k, 1.55, [.02, .92, 0], { split: .5, tight: sm(26, 29, t), seed: 0 }); } },
    s17: { t0: 28.45, t1: 30.35, k: "rock", f: (t) => { const k = sm(27.8, 30.6, t); return orbit(.34 - .52 * k, 3.5 - .75 * k, 1.42 - .05 * k, [.08, 1.10, .05], { scan: 1.3, tight: 1 + .5 * sm(28.4, 29.6, t) }); } },
    s18: { t0: 30.35, t1: 32.55, k: "rock", f: (t) => { const k = sm(29.6, 33.4, t), p = (t - 30.35) / .74, u = p - Math.floor(p); return orbit(-.55 + .55 * k, 5.4 - 1.5 * k, 1.30 + .12 * k, [0, .82, 0], { seed: 9.1, fail: 1, scan: .10 + (.55 + .10 * Math.floor(p)) * sm(0, .82, u) }); } },
    s19: { t0: 32.55, t1: 35.05, k: "rock", f: (t) => { const k = sm(31.8, 35.8, t); return orbit(.10 - .24 * k, 8.0 - .6 * k, 1.55, [.02, .92, 0], { split: .5 - .40 * sm(32.7, 34.7, t), tight: 1, seed: 0 }); } },
    s21: { t0: 38.20, t1: 43.25, k: "gap", f: (t) => { const k = sm(37.0, 44.4, t); return gap(t, mix([1.35, .75, 8.2], [-.30, -.75, 6.6], k), mix([.10, .30, 0], [.12, -.06, 0], k), [["50-50", 42.32, 99]]); } },
    s24: { t0: 43.25, t1: 46.45, k: "gap", f: (t) => { const k = sm(42.4, 47.6, t); return gap(t, mix([-.95, -.95, 6.8], [.75, -.30, 6.5], k), mix([.12, -.06, 0], [.12, -.16, 0], k), [["wrong person?", 43.90, 44.42], ["too much?", 44.92, 45.18], ["it's over", 45.66, 99]]); } },
    s23: { t0: 41.25, t1: 46.45, k: "gap", f: (t) => { const k = sm(39.6, 48.2, t); return gap(t, mix([-1.05, -.95, 7.0], [.80, -.28, 6.5], k), mix([.12, -.04, 0], [.12, -.15, 0], k), [["50-50", 42.32, 43.16], ["wrong person?", 43.90, 44.84], ["it's over", 45.62, 99]]); } },
    s28: { t0: 48.15, t1: 49.55, k: "gap", f: (t) => { const k = sm(47.2, 50.6, t); return gap(t, mix([.70, -.55, 6.4], [.15, -.85, 7.1], k), [.10, .02, 0], [["it's over", 40, 48.42]]); } },
    s30: { t0: 51.50, t1: 54.95, k: "gap", f: (t) => { const k = sm(50.4, 56.2, t); return gap(t, mix([-.50, -.80, 7.3], [.10, -.62, 6.35], k), mix([.08, .12, 0], [.12, -.10, 0], k), null); } },
  };
})();
