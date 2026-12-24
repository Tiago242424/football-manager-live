// Football stadium architecture, generated in code: raked concrete, aisles, vomitories, boxes, roofs, floodlights and what is around the ground.
// Everything is in metres, y up, the pitch centre at 0,0; the long side runs along x. Presentation only: no match state is read or written here.
export const rngOf = s => () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const mul = (c, k) => [c[0] * k, c[1] * k, c[2] * k], mix = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
export { mul, mix };

// ---- a mesh builder: flat-shaded quads with colours, one of these per material ----
export class Geo {
  constructor() { this.p = []; this.n = []; this.c = []; this.t = []; this.i = []; this.k = 0; }
  quad(a, b, c, d, n, ca, cb, cc, cd, u) {          // corners in order round the quad; n decides which side is the front
    const P = this.p, N = this.n, K = this.c, U = this.t, k = this.k, x1 = b[0] - a[0], y1 = b[1] - a[1], z1 = b[2] - a[2], x2 = d[0] - a[0], y2 = d[1] - a[1], z2 = d[2] - a[2];
    P.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2], d[0], d[1], d[2]); for (let j = 0; j < 4; j++) N.push(n[0], n[1], n[2]);
    cb = cb || ca; cc = cc || cb; cd = cd || ca; K.push(ca[0], ca[1], ca[2], cb[0], cb[1], cb[2], cc[0], cc[1], cc[2], cd[0], cd[1], cd[2]);
    if (u) U.push(u[0], u[1], u[2], u[3], u[4], u[5], u[6], u[7]); else U.push(0, 0, 1, 0, 1, 1, 0, 1);
    const f = (y1 * z2 - z1 * y2) * n[0] + (z1 * x2 - x1 * z2) * n[1] + (x1 * y2 - y1 * x2) * n[2];
    if (f >= 0) this.i.push(k, k + 1, k + 2, k, k + 2, k + 3); else this.i.push(k, k + 2, k + 1, k, k + 3, k + 2); this.k += 4; }
  tri(a, b, c, n, col) { this.quad(a, b, c, c, n, col); }
  box(x, y, z, sx, sy, sz, yaw, col, o) {           // centre, size, turn about y; darker towards the foot (contact shade)
    const C = Math.cos(yaw || 0), S = Math.sin(yaw || 0), hx = sx / 2, hy = sy / 2, hz = sz / 2, at = (u, v, w) => [x + u * C + w * S, y + v, z - u * S + w * C], lo = mul(col, o && o.ao != null ? o.ao : 0.78), top = o && o.top || col;
    this.quad(at(-hx, -hy, hz), at(hx, -hy, hz), at(hx, hy, hz), at(-hx, hy, hz), [S, 0, C], lo, lo, col, col, [0, 0, sx, 0, sx, sy, 0, sy]);
    this.quad(at(-hx, -hy, -hz), at(hx, -hy, -hz), at(hx, hy, -hz), at(-hx, hy, -hz), [-S, 0, -C], lo, lo, col, col, [0, 0, sx, 0, sx, sy, 0, sy]);
    this.quad(at(hx, -hy, -hz), at(hx, -hy, hz), at(hx, hy, hz), at(hx, hy, -hz), [C, 0, -S], lo, lo, col, col, [0, 0, sz, 0, sz, sy, 0, sy]);
    this.quad(at(-hx, -hy, -hz), at(-hx, -hy, hz), at(-hx, hy, hz), at(-hx, hy, -hz), [-C, 0, S], lo, lo, col, col, [0, 0, sz, 0, sz, sy, 0, sy]);
    this.quad(at(-hx, hy, -hz), at(hx, hy, -hz), at(hx, hy, hz), at(-hx, hy, hz), [0, 1, 0], top, top, top, top, [0, 0, sx, 0, sx, sz, 0, sz]);
    if (o && o.under) this.quad(at(-hx, -hy, -hz), at(hx, -hy, -hz), at(hx, -hy, hz), at(-hx, -hy, hz), [0, -1, 0], lo, lo, lo, lo, [0, 0, sx, 0, sx, sz, 0, sz]); }
  beam(a, b, w, h, col) {                           // a square bar from a to b
    let dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2]; const L = Math.hypot(dx, dy, dz) || 1; dx /= L; dy /= L; dz /= L;
    let sx = -dz, sz = dx, sl = Math.hypot(sx, sz), sy = 0; if (sl < 0.02) { sx = 1; sz = 0; sl = 1; } sx /= sl; sz /= sl;
    const ux = sy * dz - sz * dy, uy = sz * dx - sx * dz, uz = sx * dy - sy * dx, W = w / 2, H = h / 2, lo = mul(col, 0.7);
    const c = (p, i, j) => [p[0] + sx * W * i + ux * H * j, p[1] + sy * W * i + uy * H * j, p[2] + sz * W * i + uz * H * j], u = [0, 0, L, 0, L, w, 0, w];
    this.quad(c(a, -1, 1), c(b, -1, 1), c(b, 1, 1), c(a, 1, 1), [ux, uy, uz], uy >= 0 ? col : lo, null, null, null, u); this.quad(c(a, -1, -1), c(b, -1, -1), c(b, 1, -1), c(a, 1, -1), [-ux, -uy, -uz], uy >= 0 ? lo : col, null, null, null, u);
    this.quad(c(a, 1, -1), c(b, 1, -1), c(b, 1, 1), c(a, 1, 1), [sx, sy, sz], col, null, null, null, u); this.quad(c(a, -1, -1), c(b, -1, -1), c(b, -1, 1), c(a, -1, 1), [-sx, -sy, -sz], col, null, null, null, u); }
  sweep(pieces, prof, cols, o) {                    // a profile [distance out, height] carried along the path; walking up or outwards shows the pitch side / the top
    o = o || {}; const acc = []; for (const q of pieces) { const n = q.t === "l" ? 1 : o.seg || 9, dir = [];
      for (let k = 0; k <= n; k++) dir.push(k / n);
      for (let j = 0; j < prof.length - 1; j++) { const [d0, y0] = prof[j], [d1, y1] = prof[j + 1], dd = d1 - d0, dy = y1 - y0, l = Math.hypot(dd, dy); if (l < 1e-5) continue;
        const no = -dy / l, nu = dd / l, ca = Array.isArray(cols[0]) && cols[0].length === 2 ? cols[j][0] : cols[j % cols.length], cb = Array.isArray(cols[0]) && cols[0].length === 2 ? cols[j][1] : ca, Lm = plen(q, (d0 + d1) / 2), run = acc[j] || 0; acc[j] = run + Lm;   // the pattern runs on from one piece to the next
        for (let k = 0; k < n; k++) { const u0 = dir[k], u1 = dir[k + 1], A = at(q, u0, d0), B = at(q, u1, d0), C = at(q, u1, d1), D = at(q, u0, d1), nn = nrm(q, (u0 + u1) / 2), us = o.us || 1, ut = o.ut || 1;
          this.quad([A[0], y0, A[1]], [B[0], y0, B[1]], [C[0], y1, C[1]], [D[0], y1, D[1]], [nn[0] * no, nu, nn[1] * no], ca, ca, cb, cb, [(run + u0 * Lm) * us, 0, (run + u1 * Lm) * us, 0, (run + u1 * Lm) * us, l * ut, (run + u0 * Lm) * us, l * ut]); } } } }
  get empty() { return !this.k; }
  build(T) { const g = new T.BufferGeometry(); g.setAttribute("position", new T.BufferAttribute(new Float32Array(this.p), 3)); g.setAttribute("normal", new T.BufferAttribute(new Float32Array(this.n), 3)); g.setAttribute("color", new T.BufferAttribute(new Float32Array(this.c), 3)); g.setAttribute("uv", new T.BufferAttribute(new Float32Array(this.t), 2));
    g.setIndex(new T.BufferAttribute(this.k > 65535 ? new Uint32Array(this.i) : new Uint16Array(this.i), 1)); this.p = this.n = this.c = this.t = this.i = null; return g; }
}

// ---- paths: straight pieces and corner arcs of the front row; d = metres behind the front row ----
export const nrm = (q, u) => { if (q.t === "l") return [q.nx, q.nz]; const a = q.a0 + (q.a1 - q.a0) * u; return [Math.cos(a), Math.sin(a)]; };
export const at = (q, u, d) => { if (q.t === "l") return [q.x0 + (q.x1 - q.x0) * u + q.nx * d, q.z0 + (q.z1 - q.z0) * u + q.nz * d]; const a = q.a0 + (q.a1 - q.a0) * u; return [q.cx + Math.cos(a) * (q.r + d), q.cz + Math.sin(a) * (q.r + d)]; };
export const plen = (q, d) => q.t === "l" ? q.len : (q.r + d) * Math.abs(q.a1 - q.a0);
const line = (side, x0, z0, x1, z1, nx, nz) => ({ t: "l", side, x0, z0, x1, z1, nx, nz, len: Math.hypot(x1 - x0, z1 - z0) });
const arc = (side, cx, cz, r, a0, a1) => ({ t: "a", side, cx, cz, r, a0, a1 });
export function ring(fx, fz, R) {                   // clockwise seen from above, starting at the far left
  const H = Math.PI / 2, x = fx - R, z = fz - R; return { N: line("N", -x, -fz, x, -fz, 0, -1), NE: arc("NE", x, -z, R, -H, 0), E: line("E", fx, -z, fx, z, 1, 0), SE: arc("SE", x, z, R, 0, H), S: line("S", x, fz, -x, fz, 0, 1), SW: arc("SW", -x, z, R, H, 2 * H), W: line("W", -fx, z, -fx, -z, -1, 0), NW: arc("NW", -x, -z, R, 2 * H, 3 * H) }; }

// ---- the plan of a ground: which stands, how high, what roof. The same club always gets the same ground ----
// level 1: village, twosheds, railway, newstand, enclosure. level 2: town, tribune, horseshoe, archibald (an old gabled pair), park
// level 3 and up: english (four separate stands), oldmain (a bowl on three sides and a gabled main stand), kop (one huge end), openbowl, wedge (three roofed sides, one open end), bowl (one concrete bowl), arena (steep, closed, masted roof), cauldron (three steep decks, no gaps), twintier (tall sides, low ends), ringroof (membrane ring)
export function plan(sp, lv) {
  const r = rngOf((sp.seed ^ 0x57AD) >>> 0), v = (a, b) => a + (b - a) * r(), pick = a => a[Math.floor(r() * a.length)];
  const fam = pick([["village", "twosheds", "railway", "newstand", "enclosure"], ["town", "tribune", "horseshoe", "archibald", "park"], ["english", "kop", "oldmain", "openbowl", "wedge"], ["english4", "oldmain", "bowl", "arena", "kop", "twintier"], ["ringroof", "arena", "bowl", "cauldron", "twintier"]][lv - 1]);
  const out = { fam, lv, runs: [], mow: sp.mow, brick: r() < 0.5, sun: v(-0.5, 0.5), masts: [], fx: 61, fz: 41.6, R: 0, sd: Math.floor(r() * 1e9), church: r() < 0.7 };
  const tier = (rows, rise, d0, y0, o) => Object.assign({ rows, rise, rowD: 0.8, d0, y0, depth: rows * 0.8, top: y0 + rows * rise }, o || {});
  const stack = (list, o) => { const T = []; let d = 0, y = 0.95; list.forEach(([rows, rise, gap, over, x], i) => { if (i) { d = T[i - 1].d0 + T[i - 1].depth + 1.1 - (over || 0); y = T[i - 1].top + (gap || 2.6); } T.push(tier(rows, rise, i ? d : 0, y, Object.assign({}, o, x))); }); return T; };
  const run = (pieces, tiers, roof, o) => { const t = tiers[tiers.length - 1]; out.runs.push(Object.assign({ pieces, tiers, roof, back: t.d0 + t.depth + 1.6, top: t.top }, o || {})); };
  if (lv === 1) { out.fx = 57.4; out.fz = 38.6; const P = ring(57.4, 38.6, 0), cut = (q, a, b) => { const A = at(q, a, 0), B = at(q, b, 0); return line(q.side, A[0], A[1], B[0], B[1], q.nx, q.nz); };
    const steps = (q, a, b, n, roof, name) => run([cut(q, a, b)], [tier(n, 0.25, 0.7, 0.12, { kind: "terrace" })], roof || null, { name: name || "terrace" }), shed = { type: "shed", front: 1.2 };
    if (fam === "twosheds") { run([cut(P.N, 0.12, 0.4)], [tier(6, 0.4, 1.2, 0.9, { kind: "bench" })], { type: "timber", front: 0.6 }, { name: "main" }); run([cut(P.N, 0.56, 0.9)], [tier(5, 0.27, 1.2, 0.12, { kind: "terrace" })], shed, { name: "shed" }); steps(P.S, 0.3, 0.7, 3); steps(P.E, 0.2, 0.8, 4); }
    else if (fam === "railway") { run([cut(P.W, 0.04, 0.96)], [tier(10, 0.29, 0.8, 0.12, { kind: "terrace" })], shed, { name: "home" }); run([cut(P.N, 0.5, 0.82)], [tier(6, 0.42, 1.4, 1.0, { kind: "bench" })], { type: "timber", front: 0.6 }, { name: "main" }); steps(P.S, 0.08, 0.92, 3); }
    else if (fam === "newstand") { run([cut(P.N, 0.22, 0.78)], [tier(8, 0.42, 1.0, 1.1)], { type: "cantilever", front: 1.6, rise: 0.9 }, { name: "main" }); steps(P.S, 0.1, 0.44, 3); steps(P.S, 0.56, 0.9, 3); steps(P.W, 0.2, 0.8, 3); }
    else if (fam === "enclosure") { run([cut(P.N, 0.3, 0.7)], [tier(6, 0.42, 1.2, 1.0, { kind: "bench" })], { type: "timber", front: 0.6 }, { name: "main" }); run([cut(P.S, 0.3, 0.7)], [tier(6, 0.27, 1.0, 0.12, { kind: "terrace" })], shed, { name: "south" }); steps(P.W, 0.1, 0.9, 4); steps(P.E, 0.1, 0.9, 4); steps(P.S, 0.04, 0.24, 3); }
    else { run([cut(P.N, 0.34, 0.66)], [tier(7, 0.42, 1.4, 1.0, { kind: "bench" })], { type: "timber", front: 0.6 }, { name: "main" });
    run([cut(P.S, 0.24, 0.8)], [tier(4, 0.24, 0.6, 0.12, { kind: "terrace" })], null, { name: "terrace" });
    run([cut(P.W, 0.15, 0.85)], [tier(5, 0.26, 0.8, 0.12, { kind: "terrace" })], r() < 0.6 ? { type: "shed", front: 1.2 } : null, { name: "end" }); }
    out.masts = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [a * 44, b * 43, 15]).concat([[0, 46, 15]]); out.village = true; return out; }
  if (lv === 2) { const P = ring(60, 40.4, 0), cut = (q, a, b) => { const A = at(q, a, 0), B = at(q, b, 0); return line(q.side, A[0], A[1], B[0], B[1], q.nx, q.nz); };
    const terr = { kind: "terrace" }, shed = { type: "shed", front: 2 };
    if (fam === "tribune") { run([cut(P.N, 0.04, 0.96)], [tier(17, 0.44, 0, 1.3)], { type: "cantilever", front: 4, rise: 2 }, { name: "main" }); run([cut(P.S, 0.04, 0.96)], [tier(8, 0.3, 0, 0.5, terr)], null, { name: "south" }); run([cut(P.W, 0.08, 0.92)], [tier(7, 0.27, 0, 0.5, terr)], null, { name: "home" }); run([cut(P.E, 0.08, 0.92)], [tier(7, 0.27, 0, 0.5, terr)], null, { name: "away" }); }
    else if (fam === "horseshoe") { const Q = ring(61, 41.4, 14); run([Q.E, Q.SE, Q.S, Q.SW, Q.W], [tier(9, 0.3, 0, 0.8)], null, { name: "bowl", open: true }); run([cut(Q.N, 0, 1)], [tier(12, 0.42, 0, 1.3)], { type: "gable", front: 3.5 }, { name: "main", brick: true }); }
    else if (fam === "archibald") { run([cut(P.N, 0.1, 0.9)], [tier(12, 0.42, 0, 1.3)], { type: "gable", front: 3.2 }, { name: "main", brick: true }); run([cut(P.S, 0.14, 0.86)], [tier(11, 0.42, 0, 1.2)], { type: "gable", front: 3.2 }, { name: "south", brick: true }); run([cut(P.W, 0.02, 0.98)], [tier(9, 0.27, 0, 0.5, terr)], null, { name: "home" }); run([cut(P.E, 0.02, 0.98)], [tier(9, 0.27, 0, 0.5, terr)], shed, { name: "away" }); }
    else if (fam === "park") { run([cut(P.N, 0.06, 0.94)], [tier(11, 0.42, 0, 1.1)], { type: "cantilever", front: 2.6, rise: 1.2 }, { name: "main" }); run([cut(P.S, 0.06, 0.94)], [tier(11, 0.42, 0, 1.1)], { type: "cantilever", front: 2.6, rise: 1.2 }, { name: "south" }); run([cut(P.W, 0.06, 0.94)], [tier(9, 0.38, 0, 0.9)], { type: "cantilever", front: 2.2, rise: 0.9 }, { name: "home" }); run([cut(P.E, 0.06, 0.94)], [tier(9, 0.38, 0, 0.9)], { type: "cantilever", front: 2.2, rise: 0.9 }, { name: "away" }); }
    else {
    run([cut(P.N, 0.12, 0.88)], [tier(13, 0.42, 0, 1.3)], { type: "gable", front: 3.5 }, { name: "main", brick: true });
    run([cut(P.S, 0.1, 0.9)], [tier(9, 0.36, 0, 0.9)], { type: "cantilever", front: 2.4, rise: 1 }, { name: "south" });
    run([cut(P.W, 0.1, 0.9)], [tier(11, 0.27, 0, 0.5, { kind: "terrace" })], { type: "shed", front: 2 }, { name: "home" });
    run([cut(P.E, 0.1, 0.9)], [tier(7, 0.27, 0, 0.5, { kind: "terrace" })], null, { name: "away" });
    }
    out.masts = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [a * 65, b * 49, 27]); return out; }
  const big = lv >= 4, R = ["english", "english4", "kop", "wedge", "twintier"].includes(fam) ? 0 : fam === "cauldron" ? 12.5 : lv === 5 ? 24 : fam === "arena" ? 9 : 19; out.R = R; if (R > 12) { out.fx = 62; out.fz = 43; }
  const P = ring(out.fx, out.fz, R), all = [P.N, P.NE, P.E, P.SE, P.S, P.SW, P.W, P.NW], roofline = sp.floodlights === "roofline" || lv >= 4;
  const cut = (q, a) => { const A = at(q, a, 0), B = at(q, 1 - a, 0); return line(q.side, A[0], A[1], B[0], B[1], q.nx, q.nz); };
  if (fam === "english" || fam === "english4") { const c = big ? 0.0 : 0.03;
    run([cut(P.N, c)], big ? stack([[18, 0.34], [14, 0.5, 3.4, 2.4, { boxes: true }]]) : stack([[14, 0.33], [9, 0.46, 3, 1.6, { boxes: true }]]), { type: "cantilever", front: big ? 7 : 5, rise: 2.2, truss: true }, { name: "main" });
    run([cut(P.S, c)], big ? stack([[20, 0.36], [12, 0.5, 2.6, 2.2]]) : stack([[18, 0.38]]), { type: "cantilever", front: big ? 7 : 4.5, rise: 1.4, truss: big }, { name: "south" });
    run([cut(P.W, c)], big ? stack([[30, 0.42]]) : stack([[20, 0.4]]), { type: r() < 0.5 ? "goalpost" : "cantilever", front: 5, rise: 1.6 }, { name: "home" });
    run([cut(P.E, c)], big ? stack([[17, 0.35], [10, 0.5, 2.6, 2]]) : stack([[13, 0.35]]), { type: "cantilever", front: 4, rise: 1.2 }, { name: "away" }); out.corners = big ? null : r() < 0.5 ? "quadrant" : "open"; if (big) for (const [q, a, b] of [[P.NE, -1.5708, 0], [P.SE, 0, 1.5708], [P.SW, 1.5708, 3.1416], [P.NW, 3.1416, 4.7124]]) run([arc(q.side, q.cx, q.cz, 0, a + 0.012, b - 0.012)], [tier(17, 0.36, 2.2, 0.95)], null, { name: "corner", open: true, wall: true });
    if (!roofline) out.masts = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => [a * (out.fx + 13), b * (out.fz + 13), 40]); }
  else if (fam === "oldmain") { const bowl = [P.NE, P.E, P.SE, P.S, P.SW, P.W, P.NW]; run(bowl, big ? stack([[24, 0.35], [21, 0.5, 2.8, 2.2]]) : stack([[20, 0.37]]), { type: "cantilever", front: big ? 7 : 5, rise: 1.8, truss: true }, { name: "bowl", open: true });
    run([cut(P.N, 0.0)], stack([[big ? 16 : 13, 0.36], [9, 0.5, 3, 1.6, { boxes: true }]]), { type: "gable", front: 5 }, { name: "main", brick: true }); if (!roofline) out.masts = [[-1, 1], [1, 1], [-1, -1], [1, -1]].map(([a, b]) => [a * 82, b * 62, 42]); }
  else if (fam === "openbowl") { run([P.NE, P.E, P.SE, P.S, P.SW, P.W, P.NW], stack([[21, 0.33]]), null, { name: "bowl", open: true, wall: true }); run([cut(P.N, 0)], stack([[13, 0.35], [10, 0.48, 3, 1.6, { boxes: true }]]), { type: "cantilever", front: 5, rise: 2.4, truss: true }, { name: "main" });
    out.masts = [[-1, 1], [1, 1], [-1, -1], [1, -1]].map(([a, b]) => [a * 80, b * 60, 44]); }
  else if (fam === "kop") { run([cut(P.W, 0)], big ? stack([[44, 0.44]]) : stack([[30, 0.41]]), { type: "goalpost", front: 6, rise: 2.4 }, { name: "home" });   // one huge single deck behind the goal, the other three keep low
    run([cut(P.N, big ? 0 : 0.03)], big ? stack([[16, 0.35], [14, 0.5, 3.2, 2.2, { boxes: true }]]) : stack([[17, 0.37]]), big ? { type: "cantilever", front: 6, rise: 2, truss: true } : { type: "gable", front: 4.5 }, { name: "main", brick: true }); run([cut(P.S, big ? 0 : 0.03)], big ? stack([[24, 0.38]]) : stack([[14, 0.35]]), { type: "cantilever", front: 5, rise: 1.4 }, { name: "south" }); run([cut(P.E, big ? 0 : 0.03)], big ? stack([[20, 0.36]]) : stack([[11, 0.34]]), { type: "cantilever", front: 4, rise: 1.2 }, { name: "away" });
    if (!roofline) out.masts = [[1, -1], [1, 1], [-1, -1], [-1, 1]].map(([a, b]) => [a * (out.fx + 15), b * (out.fz + 15), 42]); out.corners = big ? null : "open"; }
  else if (fam === "wedge") { run([cut(P.N, 0)], stack([[15, 0.34], [10, 0.48, 3, 1.8, { boxes: true }]]), { type: "cantilever", front: 5, rise: 3.4, truss: true }, { name: "main" }); run([cut(P.S, 0)], stack([[22, 0.4]]), { type: "cantilever", front: 5, rise: 3.4, truss: true }, { name: "south" }); run([cut(P.W, 0)], stack([[22, 0.4]]), { type: "cantilever", front: 5, rise: 2.4 }, { name: "home" }); run([cut(P.E, 0.03)], [tier(12, 0.28, 0, 0.5, { kind: "terrace" })], null, { name: "away" });
    if (!roofline) out.masts = [[1, -1], [1, 1], [-1, -1], [-1, 1]].map(([a, b]) => [a * (out.fx + 15), b * (out.fz + 15), 42]); out.corners = "open"; }
  else if (fam === "twintier") { const h = lv === 5, side = h ? stack([[24, 0.34], [24, 0.52, 4, 3, { boxes: true }], [12, 0.62, 2.8, 2]]) : stack([[20, 0.35], [20, 0.5, 3.6, 2.6, { boxes: true }]]), end = h ? stack([[30, 0.4], [14, 0.54, 3, 2.2]]) : stack([[28, 0.4]]);   // two tall sides look down on two lower ends
    run([cut(P.N, 0)], side, { type: "mast", front: h ? 9 : 7, rise: 3 }, { name: "main" }); run([cut(P.S, 0)], side.map(t => Object.assign({}, t)), { type: "mast", front: h ? 9 : 7, rise: 3 }, { name: "south" }); run([cut(P.W, 0)], end, { type: "cantilever", front: 6, rise: 1.6, truss: true }, { name: "home" }); run([cut(P.E, 0)], end.map(t => Object.assign({}, t)), { type: "cantilever", front: 6, rise: 1.6, truss: true }, { name: "away" }); }
  else if (fam === "cauldron") run(all, stack([[24, 0.38], [22, 0.55, 3.8, 3.4, { boxes: true }], [18, 0.66, 2.8, 2.6]]), { type: "cantilever", front: 10, rise: 1.2, truss: true }, { name: "bowl", closed: true });
  else if (fam === "bowl") run(all, lv === 5 ? stack([[26, 0.34], [24, 0.5, 4.2, 3.2, { boxes: true }], [10, 0.6, 2.6, 2]]) : stack([[24, 0.34], [21, 0.5, 3.6, 2.6, { boxes: true }]]), { type: "cantilever", front: lv === 5 ? 12 : 8, rise: 2, truss: true }, { name: "bowl", closed: true });
  else if (fam === "arena") run(all, lv === 5 ? stack([[27, 0.36], [22, 0.54, 4, 3, { boxes: true }], [11, 0.62, 2.6, 2]]) : stack([[26, 0.36], [19, 0.54, 3.6, 2.6, { boxes: true }]]), { type: "mast", front: lv === 5 ? 11 : 8, rise: 3 }, { name: "bowl", closed: true });
  else run(all, stack([[28, 0.33], [26, 0.52, 4.4, 3.4, { boxes: true }]]), { type: "ring", front: 11, rise: 1.5 }, { name: "bowl", closed: true });
  return out;
}

// ---- the stands: terraces, seats, aisles, vomitories, parapets, boxes, roofs. Seats and people get their places from here ----
export function buildStands(A, pl, G, col, seats, info, breathe) {
  const { conc, steel, roof, club, clubB, dark, white } = col, SW = 0.5;
  const place = (x, y, z, yaw, side, u, row, tier, blk, sh, kind) => { seats.push(x, y, z, yaw, side, u, row, tier, blk, sh, kind); };
  const sideId = s => s === "W" ? 1 : s === "E" ? 2 : 0;
  function endWalls(run, q, u, sgn, colr) {        // the closed end of a stand: the raked profile down to the ground
    const an = q.t === "a" ? q.a0 + (q.a1 - q.a0) * u : 0, nx = (q.t === "l" ? (q.x1 - q.x0) / q.len : -Math.sin(an)) * sgn, nz = (q.t === "l" ? (q.z1 - q.z0) / q.len : Math.cos(an)) * sgn, n = [nx, 0, nz], p = (d, y) => { const a = at(q, u, d); return [a[0] + nx * 0.02, y, a[1] + nz * 0.02]; };
    run.tiers.forEach((t, ti) => { const y0 = ti ? t.y0 - 1.5 : 0; for (let k = 0; k < t.rows; k++) { const d = t.d0 + k * t.rowD, y = t.y0 + (k + 1) * t.rise + 0.9, lo = ti ? y0 + k * t.rise : 0; G.paint.quad(p(d, lo), p(d + t.rowD, lo), p(d + t.rowD, y), p(d, y - t.rise), n, mul(colr, 0.62), null, colr, colr); } });
    G.paint.quad(p(run.back - 1.7, 0), p(run.back, 0), p(run.back, run.top + 1), p(run.back - 1.7, run.top + 1), n, mul(colr, 0.62), null, colr, colr); }
  return (async () => { let blkN = 0;
    for (const run of pl.runs) { const back = run.back, L0 = run.pieces.reduce((s, q) => { q.s0 = s; return s + plen(q, 0); }, 0), lit = run.lit;
      const wallC = run.brick ? col.brick : run.name === "bowl" ? col.panel : col.cladding;
      for (let ti = 0; ti < run.tiers.length; ti++) { const t = run.tiers[ti], up = ti > 0, terr = t.kind === "terrace", bench = t.kind === "bench", cT = terr ? mul(conc, 0.92) : bench ? col.wood : col.seatTint ? mix(conc, col.seatTint[0], col.seatTint[1]) : conc;
        // front wall (club colour) and its coping, then the rake
        if (!up) { G.paint.sweep(run.pieces, [[t.d0 - 0.18, 0], [t.d0 - 0.18, t.y0 + (terr ? 0.1 : 0.55)]], [[mul(club, 0.42), club]]); G.paint.sweep(run.pieces, [[t.d0 - 0.18, t.y0 + (terr ? 0.1 : 0.55)], [t.d0 + 0.02, t.y0 + (terr ? 0.1 : 0.55)]], [white]); G.paint.sweep(run.pieces, [[t.d0 + 0.02, t.y0 + 0.55], [t.d0 + 0.02, t.y0]], [mul(club, 0.5)]); }
        else { G.conc.sweep(run.pieces, [[t.d0 + t.depth, t.y0 + t.rows * t.rise - 1.2], [t.d0 - 0.2, t.y0 - 1.5]], [mul(conc, 0.32)]); G.paint.sweep(run.pieces, [[t.d0 - 0.2, t.y0 - 1.5], [t.d0 - 0.2, t.y0 - 0.55]], [mul(conc, 0.8)]); info.fascia.push({ run, d: t.d0 - 0.24, y0: t.y0 - 0.5, y1: t.y0 + 0.5 }); G.paint.sweep(run.pieces, [[t.d0 - 0.2, t.y0 + 0.62], [t.d0, t.y0 + 0.62]], [mul(white, 0.85)]); }
        // glass balustrade / rail
        G.steel.sweep(run.pieces, [[t.d0 - 0.1, t.y0 + 1.02], [t.d0 - 0.1, t.y0 + 1.08], [t.d0 - 0.02, t.y0 + 1.08]], [steel]);
        const prof = [], cols = []; for (let k = 0; k < t.rows; k++) { const d = t.d0 + k * t.rowD, y = t.y0 + k * t.rise, sh = shade(run, d); prof.push([d, y], [d + t.rowD, y]); cols.push([mul(cT, sh * 0.98), mul(cT, sh * 0.6)]); cols.push([mul(cT, sh * 0.5), mul(cT, sh * 0.72)]); }
        prof.push([t.d0 + t.depth, t.y0 + t.rows * t.rise]); G.conc.sweep(run.pieces, prof, cols, { us: 0.35, ut: 0.6 });
        const walk = [t.d0 + t.depth, t.y0 + (t.rows - 1) * t.rise + t.rise]; G.conc.sweep(run.pieces, [walk, [walk[0] + (ti === run.tiers.length - 1 ? 1.5 : 1.1), walk[1]]], [mul(conc, 0.55)]);
        if (ti === run.tiers.length - 1) G.paint.sweep(run.pieces, [[walk[0] + 1.5, walk[1]], [walk[0] + 1.5, walk[1] + 1.1]], [mul(wallC, 0.7)]);
        else { const nx = run.tiers[ti + 1], y0 = walk[1], y1 = nx.y0 + 1.6 * nx.rise; if (nx.boxes) { G.glassBox.sweep(run.pieces, [[walk[0] + 1.1, y0 + 0.7], [walk[0] + 1.1, Math.max(y0 + 2.9, y1 - 1.3)]], [[1, 1, 1]], { us: 1 / 12, ut: 1 / 2.4 }); G.paint.sweep(run.pieces, [[walk[0] + 1.1, y0], [walk[0] + 1.1, y0 + 0.7]], [mul(col.panel, 0.55)]); info.boxes = true; } else G.paint.sweep(run.pieces, [[walk[0] + 1.1, y0], [walk[0] + 1.1, y1]], [mul(conc, 0.3)]); }
        // blocks between aisles; every second aisle opens into a vomitory
        for (let qi = 0; qi < run.pieces.length; qi++) { const q = run.pieces[qi]; await breathe(); const Lm = plen(q, t.d0 + t.depth / 2), nb = Math.max(1, Math.round(Lm / (terr ? 12 : 13.5))), ais = []; for (let b = 0; b <= nb; b++) { if (q.t === "l" && (b === 0 || b === nb) && !run.closed && !run.open) continue; ais.push(b / nb); }
          const v0 = t.rows > 12 ? Math.floor(t.rows * (up ? 0.18 : 0.42)) : -9, vom = ais.filter((_, i) => (i + qi) % 2 === 1 || nb < 3 && i === 0);
          for (const u of ais) for (let k = 0; k < t.rows; k++) { const d = t.d0 + (k + 0.27) * t.rowD, y = t.y0 + k * t.rise; if (v0 > 0 && vom.includes(u) && k >= v0 - 1 && k < v0 + 4) continue; const a = at(q, u, d + 0.2), n = nrm(q, u), yaw = Math.atan2(n[0], n[1]), s2 = shade(run, d) * 0.95; if (k) { G.conc.box(a[0], y - t.rise * 0.25, a[1], 1.15, t.rise * 0.5, 0.42, yaw, mul(conc, s2 * 1.1), { ao: 0.6 }); const e = at(q, u, d - 0.02); G.paint.box(e[0], y + 0.005, e[1], 1.15, 0.012, 0.06, yaw, mul(col.nosing, s2)); } }
          if (v0 > 0) for (const u of vom) { const n = nrm(q, u), yaw = Math.atan2(n[0], n[1]), yv = t.y0 + (v0 - 1) * t.rise, dA = t.d0 + (v0 - 0.6) * t.rowD, dB = t.d0 + (v0 + 3.6) * t.rowD, md = (dA + dB) / 2, tx = n[1], tz = -n[0];
            const B = (off, d, y, sx, sy, sz, c, o) => { const a = at(q, u, d); G.paint.box(a[0] + tx * off, y, a[1] + tz * off, sx, sy, sz, yaw, c, o); };
            B(0, md, yv + 0.46 + 1.35 * t.rise, 2.3, 0.02, dB - dA - 0.3, [0.006, 0.007, 0.009]);   // the dark way down
            const h = 1.05, y2 = yv + 3.6 * t.rise; for (const s of [-1, 1]) B(s * 1.28, md, yv + (h + 3.6 * t.rise) / 2, 0.22, h + 3.6 * t.rise, dB - dA, mul(conc, 0.82)); B(0, dB, y2 + h / 2 - 0.3, 2.78, h + 0.6, 0.22, mul(conc, 0.82)); B(0, dB - 0.14, y2 + 0.25, 1.1, 0.42, 0.04, col.exit); }
          // seats and standing places
          const SD = sideId(q.side), rowsV = k => v0 > 0 && k >= v0 - 1 && k < v0 + 4, lenS = plen(q, 0);
          for (let k = 0; k < t.rows; k++) { const d = t.d0 + (k + 0.62) * t.rowD, y = t.y0 + k * t.rise, L = plen(q, d), pitch = terr ? 0.62 : SW, n = Math.floor((L - 0.6) / pitch), sh = shade(run, d); let ai = 0;
            for (let c = 0; c < n; c++) { const s = (L - n * pitch) / 2 + (c + 0.5) * pitch, u = s / L; while (ai < ais.length && ais[ai] * L < s - 1.4) ai++; const da = ai < ais.length ? Math.abs(ais[ai] * L - s) : 9; if (da < 0.82) continue; if (rowsV(k) && da < 1.7 && vom.includes(ais[ai])) continue;
              const a = at(q, u, d), nn = q.t === "l" ? [q.nx, q.nz] : nrm(q, u); place(a[0], y, a[1], Math.atan2(-nn[0], -nn[1]), SD, (q.s0 + u * lenS) / L0, k / t.rows, ti, blkN + qi * 40 + Math.floor(u * nb), sh, terr ? 1 : bench ? 2 : 0); } } } blkN += 400;
        if (terr) run.pieces.forEach(q => { const Lm = plen(q, 0); for (const kf of [0.33, 0.7]) { const k = Math.max(1, Math.floor(t.rows * kf)), d = t.d0 + k * t.rowD + 0.12, y = t.y0 + k * t.rise; for (let s = 3 + (kf > 0.5 ? 3 : 0); s < Lm - 3; s += 7) { const a = at(q, s / Lm, d), b = at(q, (s + 2.6) / Lm, d); G.steel.beam([a[0], y + 1.1, a[1]], [b[0], y + 1.1, b[1]], 0.06, 0.06, col.barrier); for (const p of [a, b]) G.steel.beam([p[0], y, p[1]], [p[0], y + 1.1, p[1]], 0.06, 0.06, col.barrier); } } });
        await breathe(); }
      await breathe(); // ends, back wall, outside
      const q0 = run.pieces[0], q1 = run.pieces[run.pieces.length - 1]; if (!run.closed && run.name !== "terrace") { endWalls(run, q0, 0, -1, wallC); endWalls(run, q1, 1, 1, wallC); }
      if (run.name !== "terrace") facade(run, wallC); if (run.roof) roofOf(run); await breathe(); }
    if (pl.corners) cornersOf(); })();
  function shade(run, d) { const nt = pl.night ? 1 - 0.55 * Math.min(1, d / Math.max(16, run.back)) : 1; if (!run.roof) return nt; const f = run.roof.front, k = (d - f - 2) / Math.max(6, run.back - f); return nt * (1 - 0.5 * Math.max(0, Math.min(1, k))); }   // the back rows sit in the shadow of the roof
  function facade(run, wallC) { const b = run.back, top = run.top + 1.1, H = top, lv = pl.lv, base = Math.min(H * 0.4, 4.2);
    if (lv < 3) { G.brick.sweep(run.pieces, [[b, top], [b, 0]], [[wallC, mul(wallC, 0.6)]], { us: 0.5, ut: 0.5 }); return; }
    G.brick.sweep(run.pieces, [[b, base], [b, 0]], [[col.brick, mul(col.brick, 0.55)]], { us: 0.5, ut: 0.5 }); G.paint.sweep(run.pieces, [[b + 0.25, base + 0.5], [b + 0.25, base]], [mul(club, 0.8)]); G.paint.sweep(run.pieces, [[b, base + 0.5], [b + 0.25, base + 0.5]], [club]);
    G.glassOut.sweep(run.pieces, [[b, base + 3.4], [b, base + 0.5]], [[1, 1, 1]], { us: 1 / 12, ut: 1 / 2.9 }); G.roof.sweep(run.pieces, [[b + 0.05, top], [b + 0.05, base + 3.4]], [[wallC, mul(wallC, 0.7)]], { us: 0.4, ut: 0.4 });
    for (const q of run.pieces) { const L = plen(q, b), n = Math.max(1, Math.round(L / 7.5)); for (let k = 0; k <= n; k++) { if (q.t === "a" && k === n) continue; const u = k / n, a = at(q, u, b + 0.35), nn = nrm(q, u); G.conc.box(a[0], (top + 0.4) / 2, a[1], 0.55, top + 0.4, 0.9, Math.atan2(nn[0], nn[1]), mul(conc, 0.8), { ao: 0.6 }); } } }
  function roofOf(run) { const R = run.roof, b = run.back + 0.9, h0 = run.top + (pl.lv >= 4 ? 5.4 : pl.lv >= 3 ? 4.4 : 3.2), f = R.front, h1 = h0 + (R.rise || 0), W = b - f, rc = roof, isBig = pl.lv >= 3; run.h0 = h0; run.h1 = h1;
    if (isBig) { G.roof.sweep(run.pieces, [[run.back + 0.12, h0 - 1.1], [run.back + 0.12, run.top + 1.1]], [mul(col.panel, 0.5)], { us: 0.4, ut: 0.4 }); G.paint.sweep(run.pieces, [[run.back - 0.1, run.top + 1.1], [run.back - 0.1, h0 - 1.1]], [mul(col.panel, 0.16)]); }   // louvres close the gap between the back row and the roof
    const every = (step, fn) => { for (const q of run.pieces) { const L = plen(q, (f + b) / 2), n = Math.max(1, Math.round(L / step)); for (let k = 0; k <= n; k++) { if (q.t === "a" && (k === n || k === 0)) continue; const u = k / n; fn(q, q.t === "l" ? Math.min(1 - 0.3 / q.len, Math.max(0.3 / q.len, u)) : u, k); } } }, pt = (q, u, d, y) => { const a = at(q, u, d); return [a[0], y, a[1]]; }, hy = d => h0 + (h1 - h0) * (b - d) / W;
    if (R.type === "gable" || R.type === "timber") { const mid = f + W * 0.42, ry = h0 + (R.type === "timber" ? 1.6 : 3.2), thin = 0.16, wood = R.type === "timber", tc = wood ? col.slate : col.slate;
      G.roof.sweep(run.pieces, [[f - 0.4, h0], [mid, ry], [b + 0.4, h0 - 0.4]], [tc, mul(tc, 0.9)], { us: 0.4, ut: 0.4 }); G.paint.sweep(run.pieces, [[b + 0.4, h0 - 0.4 - thin], [mid, ry - thin], [f - 0.4, h0 - thin]], [mul(col.woodDark, 0.5)]);
      G.paint.sweep(run.pieces, [[f - 0.42, h0 - (wood ? 0.35 : 1.15)], [f - 0.42, h0 + 0.05]], [wood ? white : club]); if (!wood) G.paint.sweep(run.pieces, [[f - 0.45, h0 - 1.2], [f - 0.45, h0 - 1.08]], [clubB]);
      for (const [q, u, s] of [[run.pieces[0], 0, -1], [run.pieces[run.pieces.length - 1], 1, 1]]) { const n = [(q.x1 - q.x0) / q.len * s, 0, (q.z1 - q.z0) / q.len * s]; G.paint.tri(pt(q, u, f - 0.4, h0), pt(q, u, b + 0.4, h0 - 0.4), pt(q, u, mid, ry), n, wood ? white : col.cladding); }
      every(wood ? 5.5 : 9, (q, u) => { G.steel.beam(pt(q, u, f + 0.3, 0.9), pt(q, u, f + 0.3, h0 - 0.1), wood ? 0.16 : 0.24, wood ? 0.16 : 0.24, wood ? white : col.barrier); G.steel.beam(pt(q, u, f, h0 - 0.35), pt(q, u, b, h0 - 0.55), 0.14, 0.28, mul(steel, 0.6)); G.steel.beam(pt(q, u, f + 0.3, h0 - 1.4), pt(q, u, f + 1.9, h0 - 0.3), 0.1, 0.1, col.barrier); });
      // the central gable with the club's name board: the mark of an old main stand
      if (!wood) { const q = run.pieces[0], g = 6.5, u0 = 0.5 - g / q.len, u1 = 0.5 + g / q.len, gy = h0 + 4.4, n = [-q.nx, 0, -q.nz]; G.paint.tri(pt(q, u0, f - 0.5, h0 - 0.2), pt(q, u1, f - 0.5, h0 - 0.2), pt(q, 0.5, f - 0.5, gy), n, white); G.paint.tri(pt(q, u0 + 0.012, f - 0.53, h0 + 0.1), pt(q, u1 - 0.012, f - 0.53, h0 + 0.1), pt(q, 0.5, f - 0.53, gy - 0.5), n, club);
        for (const [ua, s] of [[u0, -1], [u1, 1]]) { const nn = [(q.x1 - q.x0) / q.len * s * 0.55, 0.83, (q.z1 - q.z0) / q.len * s * 0.55]; G.roof.quad(pt(q, ua, f - 0.7, h0), pt(q, 0.5, f - 0.7, gy + 0.2), pt(q, 0.5, mid + 1.5, gy + 0.2), pt(q, ua, mid - 0.4, h0 + 1.5), nn, tc, null, null, null, [0, 0, 3, 0, 3, 3, 0, 3]); } info.crest = { p: pt(q, 0.5, f - 0.58, h0 + 1.7), yaw: Math.atan2(-q.nx, -q.nz), s: 2.2 }; }
      if (wood) return; }
    else if (R.type === "shed") { G.roof.sweep(run.pieces, [[f, h0 + 0.7], [b, h0 - 0.3]], [mul(col.sheet, 1)], { us: 0.5, ut: 0.5 }); G.paint.sweep(run.pieces, [[b, h0 - 0.45], [f, h0 + 0.55]], [mul(steel, 0.22)]); G.paint.sweep(run.pieces, [[f - 0.02, h0 - 0.1], [f - 0.02, h0 + 0.75]], [club]); every(6, (q, u) => { G.steel.beam(pt(q, u, f + 0.25, 0.3), pt(q, u, f + 0.25, h0 + 0.5), 0.14, 0.14, col.barrier); G.steel.beam(pt(q, u, f, h0 + 0.35), pt(q, u, b, h0 - 0.6), 0.1, 0.22, mul(steel, 0.5)); }); }
    else if (R.type === "ring") { const m = f + W * 0.4, seg = { seg: 12, us: 0.3, ut: 0.1 }; G.roof.sweep(run.pieces, [[m, h0 + 2.6], [b + 1.5, h0 + 0.6]], [[mul(white, 0.92), mul(white, 0.75)]], seg); G.paint.sweep(run.pieces, [[b + 1.5, h0], [m, h0 + 2.2]], [[mul(steel, 0.16), mul(steel, 0.3)]], seg); G.poly.sweep(run.pieces, [[f, h0 + 1.1], [m, h0 + 2.6]], [[1, 1, 1]], { seg: 12, us: 0.12, ut: 0.12 });
      G.roof.sweep(run.pieces, [[b + 1.5, h0 + 0.6], [b + 2.6, h0 - 1.2], [b + 2.2, h0 - 4.5], [run.back + 0.2, h0 - 9]], [mul(white, 0.85), mul(white, 0.8), mul(white, 0.66)], seg); G.steel.sweep(run.pieces, [[f - 0.35, h0 + 0.3], [f - 0.35, h0 + 1.15], [f + 0.35, h0 + 1.15]], [steel], seg);
      every(8, (q, u) => { G.steel.beam(pt(q, u, b, h0 + 1), pt(q, u, m, h0 + 3), 0.4, 0.7, steel); G.steel.beam(pt(q, u, m, h0 + 3), pt(q, u, f, h0 + 1.3), 0.16, 0.16, steel); G.steel.beam(pt(q, u, b, h0 - 0.6), pt(q, u, f, h0 + 0.2), 0.12, 0.12, mul(steel, 0.8)); G.steel.beam(pt(q, u, b, h0 - 0.6), pt(q, u, b, h0 + 1.4), 0.35, 0.35, steel); }); }
    else { const pv = Math.min(5.2, W * 0.24), m = f + pv; G.roof.sweep(run.pieces, [[m, hy(m) + 0.25], [b, h0 + 0.25]], [[mul(rc, 1), mul(rc, 0.88)]], { us: 0.32, ut: 0.1 }); G.poly.sweep(run.pieces, [[f, h1 + 0.25], [m, hy(m) + 0.25]], [[1, 1, 1]], { us: 0.2, ut: 0.2 });
      G.paint.sweep(run.pieces, [[b, h0 - 0.05], [m, hy(m) - 0.05]], [[mul(steel, 0.1), mul(steel, 0.24)]]); G.paint.sweep(run.pieces, [[f - 0.05, h1 - 0.75], [f - 0.05, h1 + 0.35]], [club]); G.paint.sweep(run.pieces, [[f - 0.05, h1 + 0.35], [f + 0.25, h1 + 0.35], [f + 0.25, h1 - 0.7]], [mul(white, 0.9), mul(club, 0.5)]); G.roof.sweep(run.pieces, [[b, h0 + 0.3], [b, h0 - 0.7]], [mul(rc, 0.7)]);
      for (const d of [f + pv * 0.5, m, m + (b - m) * 0.33, m + (b - m) * 0.66]) G.steel.sweep(run.pieces, [[d, hy(d) - 0.42], [d, hy(d) - 0.08]], [mul(steel, 0.45)]);
      const above = R.truss || R.type === "mast"; every(R.type === "mast" ? 15 : 7.5, (q, u, k) => {
        G.steel.beam(pt(q, u, b, h0 - 0.7), pt(q, u, f + 0.3, h1 - 0.5), 0.28, 0.75, mul(steel, 0.42));
        if (R.type === "mast") { const my = h0 + 12, bm = b + 1.2; G.steel.beam(pt(q, u, bm, 0), pt(q, u, bm - 1.8, my), 0.75, 0.75, steel); for (const d of [f + 2, f + W * 0.45]) G.steel.beam(pt(q, u, bm - 1.7, my - 0.4), pt(q, u, d, hy(d) + 0.2), 0.16, 0.16, mul(steel, 1.05)); G.steel.beam(pt(q, u, bm - 1.7, my - 0.4), pt(q, u, bm + 5, 0), 0.18, 0.18, steel); }
        else if (above) { const d1 = f + pv + 0.6, top = d => hy(d) + 0.35 + 1.9 * Math.min(1, (d - d1) / (W * 0.45)); let pd = d1; for (let j = 1; j <= 6; j++) { const d = d1 + (b - 0.3 - d1) * j / 6; G.steel.beam(pt(q, u, pd, top(pd)), pt(q, u, d, top(d)), 0.2, 0.2, steel); G.steel.beam(pt(q, u, d, hy(d) + 0.2), pt(q, u, d, top(d)), 0.12, 0.12, steel); G.steel.beam(pt(q, u, pd, hy(pd) + 0.2), pt(q, u, d, top(d)), 0.1, 0.1, steel); pd = d; } }
        if (R.type === "goalpost" && k % 4 === 0) G.steel.beam(pt(q, u, b, 0), pt(q, u, b, h0 + 3), 0.6, 0.6, steel); });
      if (R.type === "goalpost") { const q = run.pieces[0], d = f + 1.6; const y = h1 + 3.2; for (const u of [0.01, 0.99]) G.steel.beam(pt(q, u, d, 0), pt(q, u, d, y), 1, 1, white); for (const s of [0, 1]) { G.steel.beam(pt(q, 0.01, d - 0.6 + s * 1.2, y), pt(q, 0.99, d - 0.6 + s * 1.2, y), 0.35, 0.35, white); G.steel.beam(pt(q, 0.01, d - 0.6 + s * 1.2, y - 2.4), pt(q, 0.99, d - 0.6 + s * 1.2, y - 2.4), 0.35, 0.35, white); const n = Math.round(q.len / 3); for (let k = 0; k < n; k++) G.steel.beam(pt(q, 0.01 + 0.98 * k / n, d - 0.6 + s * 1.2, y - (k % 2 ? 0 : 2.4)), pt(q, 0.01 + 0.98 * (k + 1) / n, d - 0.6 + s * 1.2, y - (k % 2 ? 2.4 : 0)), 0.18, 0.18, white); } } }
    // roof clutter: a gantry with ducts and hatches, so the top is not a blank sheet
    if (isBig && R.type !== "gable") every(22, (q, u) => { const d = f + W * 0.72, a = at(q, u, d), n = nrm(q, u); G.paint.box(a[0], hy(d) + 0.75, a[1], 3.4, 1, 1.7, Math.atan2(n[0], n[1]), mul(steel, 0.75)); });
    // lights along the front edge of the roof
    if (!pl.masts.length || R.type === "ring") every(R.type === "ring" ? 6 : 5, (q, u, k) => { const d = f + (R.type === "ring" ? 0 : 0.5), a = at(q, u, d), n = nrm(q, u), y = (R.type === "ring" ? h0 + 1.75 : h1 + 0.95), yaw = Math.atan2(-n[0], -n[1]); G.steel.box(a[0] + n[0] * 0.14, y, a[1] + n[1] * 0.14, 3.6, 0.75, 0.2, yaw, mul(steel, 0.25)); for (let j = 0; j < 5; j++) { const o = (j - 2) * 0.7; G.lamp.box(a[0] + n[1] * o, y, a[1] - n[0] * o, 0.5, 0.5, 0.1, yaw, [1, 1, 1]); } if (k % 2 === 0) info.lamps.push([a[0], y, a[1], -n[0], -n[1], 1]); }); }
  function cornersOf() { const P = pl.runs.map(r => r); for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const N = P.find(r => r.pieces[0].side === (sz < 0 ? "N" : "S")), E = P.find(r => r.pieces[0].side === (sx < 0 ? "W" : "E")), x0 = pl.fx + 0.4, z0 = pl.fz + 0.4;
      { const w = 7; G.brick.box(sx * (x0 + 6.4), 2.4, sz * (z0 + 6.4), 9, 4.8, 9, 0, col.brick, { top: col.gravel }); G.paint.box(sx * (x0 + 6.4), 5, sz * (z0 + 6.4), 9.3, 0.35, 9.3, 0, mul(white, 0.7), { top: mul(col.slate, 0.9) }); G.paint.box(sx * (x0 + 1.7), 1.3, sz * (z0 + 4), 0.2, 2.6, w, 0, club); } } }
}
