/* walkout2d.js: the teams come out, seen from above. The match's own dots leave the tunnel on the main stand side, stand in line, are named one by one, and go to their places for the kick-off.
   Drawing only: place() returns moved copies of the drawn dots and never touches the match.   make(pl, w, h) -> { DUR, place(t, pl), marks(t), n } */
export function make(pl, w, h) {
  const cx = w / 2, V = 5.6, side = [[], []], P = {}, S = x => (x = Math.max(0, Math.min(1, x)), x * x * (3 - 2 * x));
  pl.forEach((q, i) => { if (!q[6]) side[q[4] ? 1 : 0].push(i); });
  for (const s of [0, 1]) side[s].forEach((i, k) => { const d = s ? 1 : -1, x0 = cx + d * 1.7, xl = cx + d * (4 + (side[s].length - 1 - k) * 3.1), t0 = 2.2 + k * .62, a = 14, b = Math.abs(xl - x0); P[i] = { x0, xl, t0, a, b, y0: -6, yl: 8 }; });
  const n = Math.max(side[0].length, side[1].length), IN = Math.max(...Object.values(P).map(p => p.t0 + (p.a + p.b) / V)), EACH = .42, NM = IN + .5, OUT = NM + EACH * (side[0].length + side[1].length) + .4, DUR = OUT + 4.6, order = side[0].concat(side[1]);
  const at = (p, t) => { let d = Math.max(0, t - p.t0) * V; if (d < p.a) return [p.x0, p.y0 + d]; d = Math.min(p.b, d - p.a); return [p.x0 + Math.sign(p.xl - p.x0) * d, p.yl]; };
  return { DUR, n, IN, OUT, place(t, now) { return now.map((q, i) => { const p = P[i]; if (!p || q[6]) return q; const pos = u => { if (u < OUT) return at(p, u); const k = S((u - OUT - (i % 11) * .06) / 3.6); return [p.xl + (q[0] - p.xl) * k, p.yl + (q[1] - p.yl) * k]; }, a = pos(t), b = pos(t + .05), c = q.slice(); c[0] = a[0]; c[1] = a[1]; c[2] = (b[0] - a[0]) / .05; c[3] = (b[1] - a[1]) / .05; return c; }); },
    marks(t) { if (t < NM || t >= OUT - .4) return null; return order[Math.min(order.length - 1, Math.floor((t - NM) / EACH))]; } };
}
