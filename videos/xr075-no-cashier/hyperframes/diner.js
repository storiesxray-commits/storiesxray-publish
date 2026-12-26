/* xr075: burger physics and props. Every value is a pure function of t (seconds). Sprites: engine/diner (path-traced), window.SPR = {name:{w,h,ox,oy,px}} */
(() => {
  const X = window.XR, sm = X.sm, cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), T = window.TIMING_FULL ? TIMING_FULL.sentences : [];
  const w = (i, j = 0) => T[i - 1].words[j].s, we = (i) => { const q = T[i - 1].words; return q[q.length - 1].e; };
  const el = (p, cls, html = "", tag = "div") => { const e = document.createElement(tag); if (cls) e.className = cls; e.innerHTML = html; p.appendChild(e); return e; };
  const C13 = Math.cos(13 * Math.PI / 180), H = { bun_bottom: .30, patty: .27, patty2: .27, cheese: .05, cheese2: .05, lettuce: .09, tomato: .14, bacon: .12, bacon2: .12, onion: .08, pickles: .07, bun_top: .5 };
  const LIFT = { bun_bottom: .15, patty: .14, patty2: .14, cheese: .02, cheese2: .02, lettuce: .05, tomato: .07, bacon: .06, bacon2: .06, onion: .05, pickles: .03, bun_top: .08 };
  const back = (k, s = 1.4) => { k = cl(k) - 1; return k * k * ((s + 1) * k + s) + 1; };
  /* spring: impulse response, starts at t0 */
  const ring = (t, t0, f = 5.2, d = 6.5) => t <= t0 ? 0 : Math.sin(2 * Math.PI * f * (t - t0)) * Math.exp(-d * (t - t0));
  class Spr {
    constructor(p, name, o = {}) { const S = SPR[name], im = el(p, "spr", "", "img"); im.src = `assets/${name}${o.x ? "_x" : ""}.png`; im.style.width = S.w + "px"; im.style.height = S.h + "px"; im.style.transformOrigin = `${S.ox}px ${S.oy}px`; if (o.x) im.style.mixBlendMode = "screen"; this.S = S; this.im = im; }
    put(x, y, U, { r = 0, sx = 1, sy = 1, o = 1, f = "" } = {}) { const k = U / this.S.px; this.im.style.opacity = o; this.im.style.transform = `translate(${(x - this.S.ox).toFixed(2)}px,${(y - this.S.oy).toFixed(2)}px) rotate(${r.toFixed(3)}deg) scale(${(k * sx).toFixed(4)},${(k * sy).toFixed(4)})`; if (f !== this.f) this.im.style.filter = this.f = f; }
  }
  /* layers bottom to top: [name, {at, from:"right|left|top", out, dir, r, dx}] ; at = landing time (undefined: already there); out = the layer flies off */
  class Burger {
    constructor(p, layers, o = {}) {
      this.o = { x: 745, y: 1265, U: 235, wob: 1, hop: [], ...o }; this.g = el(p, "bg"); this.gr = el(this.g, "contact");
      this.L = layers.map(([n, a = {}], i) => { const sh = i === 0 ? null : el(this.g, "sh"); return { n, i, sh, s: new Spr(this.g, n, { x: 0 }), dx: ((i * 37) % 11 - 5) * 1.6, ...a }; });
    }
    render(t, m = {}) {
      const O = { ...this.o, ...m }, U = O.U, L = this.L, ts = t + (O.ph || 0); let y = 0; const hits = L.filter((l) => l.at != null).map((l) => l.at).concat(O.hits || []);
      const comp = (O.squash ?? 1) * (1 - hits.reduce((a, h) => a + .075 * ring(t, h, 4.6, 7.5), 0));
      const pres = L.map((l) => (l.at == null ? 1 : sm(l.at - .20, l.at - .04, t)) * (l.out == null ? 1 : 1 - sm(l.out, l.out + .16, t))), tot = L.reduce((a, l, i) => a + H[l.n] * pres[i], 0);
      const base = O.y; let top = base;
      if (this.gr) { const f = L[0].at; this.gr.style.opacity = f == null ? 1 : sm(f - .12, f, t); } if (this.gr) this.gr.style.transform = `translate(${O.x}px,${base + .02 * U}px) scale(${U / 235},${U / 235})`;
      L.forEach((l, i) => {
        const h = H[l.n], c = l.n === "bun_top" ? 1 : comp, bun = l.n === "bun_top" ? 1 : 0; let yy = y + (LIFT[l.n] - (bun ? 0 : 0)) * comp, k = y / 3;
        const sway = O.wob * U * (.020 * Math.sin(2.1 * ts + .3) * k * k + .012 * Math.sin(5.3 * ts - i * .35) * k) + hits.reduce((a, q) => a + U * .05 * k * ring(t, q, 3.1, 5) * (l.i % 2 ? 1 : .8), 0);
        let x = O.x + (l.dx * U / 235) + sway, r = O.wob * (.5 * Math.sin(2.1 * ts + .3) * k + .5 * Math.sin(4.7 * ts + i)) * k + (l.r || 0), op = 1, lift = 0, sy = c, sx = 1 + (1 - comp) * .35;
        if (bun) { (O.hop || []).forEach(([a, b, hh = .5]) => { const q = (t - a) / (b - a); if (q > 0 && q < 1) { lift += 4 * q * (1 - q) * hh; r += 9 * Math.sin(q * Math.PI * 2) * hh; } if (q >= 1) { sy *= 1 - .12 * ring(t, b, 5, 7); } }); }
        if (l.at != null && t < l.at) { const q = cl((t - (l.at - .30)) / .30); if (l.from === "top") { const g = 1 - q * q; lift += 3.4 * g; r += 10 * g; } else { const d = l.from === "left" ? -1 : 1, g = 1 - Math.sin(q * Math.PI / 2); x += d * 780 * g; lift += .30 * g; r += d * 14 * g; } if (q <= 0) op = 0; }
        if (l.out != null && t > l.out) { const q = t - l.out, d = l.dir || 1; x += d * 1500 * q; lift += 2.6 * q - 6.5 * q * q; r += d * 260 * q; if (q > 1.1) op = 0; }
        if (O.fly) { const f = O.fly(i, t); lift += f; r += f * 5.5 * Math.sin(1.3 * ts + i * 1.9); x += f * 20 * Math.sin(1.7 * ts + i * 2.3); }
        const Y = base - (yy + lift) * U * C13; l.s.put(x, Y, U, { r, sx, sy, o: op * (O.op ?? 1), f: O.f || "" });
        if (l.sh) { l.sh.style.opacity = op * .62 * (O.op ?? 1) * Math.exp(-lift * 3) * pres[i]; l.sh.style.transform = `translate(${x}px,${base - y * comp * U * C13}px) scale(${U / 235 * (l.n === "lettuce" ? 1.05 : 1)},${U / 235})`; }
        y += h * comp * pres[i]; top = Y;
      });
      this.top = top; return this;
    }
  }
  const GHOST = [["bun_bottom"], ["lettuce"], ["patty"], ["cheese"], ["bacon"], ["patty2"], ["cheese2"], ["bacon2"], ["tomato"], ["patty"], ["cheese"], ["bacon"], ["bun_top"]];
  const TRIPLE = [["bun_bottom"], ["lettuce"], ["patty"], ["cheese"], ["bacon"], ["pickles"], ["patty2"], ["cheese2"], ["bacon2"], ["tomato"], ["patty"], ["cheese"], ["bacon"], ["onion"], ["bun_top"]];
  const SMALL = [["bun_bottom"], ["patty"], ["cheese"], ["bun_top"]];
  const tag = (L, f) => L.map(([n, a], i) => [n, { ...(a || {}), ...(f(i, n) || {}) }]);
  window.D = { X, sm, cl, w, we, el, back, ring, Spr, Burger, H, GHOST, TRIPLE, SMALL, tag };
})();
