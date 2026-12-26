// ChanceCam: when the camera should lean in, and where it should look (presentation only).
// It reads the live situation the way a camera operator would: who has the ball, how much of the goal he sees, who stands in the way, where a pass
// is heading. It never looks at an outcome, at an event that has not happened or at the highlight list, so a zoom says "this is a chance", never "this is a goal".
// Nothing here writes to the match. The same reads run headless (tests/chancecam_test.js) and in both cameras (2D classic and the 3D stadium).
(function (root) {
  const PW = 105, CY = 34, clamp = (v, a, b) => v < a ? a : v > b ? b : v;
  const atk = (m, team) => (team === 0) === (m.half === 1) ? PW : 0;            // the goal line this team attacks in this half
  const see = (dx, dy) => Math.atan2(7.32 * dx, dx * dx + dy * dy - 13.4);       // how wide the goal looks from there, in radians
  const LV = { penalty: 1, oneonone: 1, box: 0.9, through: 0.8, cross: 0.75, freekick: 0.7, shot: 0.85, long: 0.45 };   // how far each kind leans in (1 = closest)
  // what counts, tuned over 12 scouted matches so every big chance (xG 0.25+) and most good ones are on camera, about ten looks a match, and hopeful shots stay wide:
  // one on one within oDx/oDy metres of the goal (and standing for inO seconds); a ball in behind to a man already running (tRun m/s) with nobody near (tNear); a strike whose chance was worth sq xG or more as it was hit
  const P0 = { oDx: 24, oDy: 11, tDx: 16, tDy: 7, tRun: 4, tNear: 4, inT: 0.5, inO: 0.3, gk: 1, sq: 0.15, bSee: 0.45, bBlk: 1, bT: 0.12, fk: 22 };
  // the situation on the pitch right now: null, or { k: kind, team, by: player id or -1, v: how close to go }
  function read(m, P = P0) {
    if (!m || !m.ball || m.phase === "full") return null; const b = m.ball, rs = m.restart, mk = (k, team, by) => ({ k, team, by: by == null ? -1 : by, v: LV[k] });
    if (m.phase === "dead") { if (!rs) return null; const dx = Math.abs(atk(m, rs.team) - b.x), dy = Math.abs(b.y - CY);
      if (rs.type === "penalty") return mk("penalty", rs.team, rs.taker);
      if (rs.type === "freekick" && !rs.indirect && dx < P.fk && dx > 6 && dy < 14 && (rs.timer == null || rs.timer < 3)) return mk("freekick", rs.team, rs.taker);
      return null; }
    const sh = m.shot;
    if (sh && sh.live && !m.owner && !m.held) { const p = m.players[sh.by], gx = atk(m, sh.team), x = sh.x != null ? sh.x : p ? p.x : b.x, y = sh.y != null ? sh.y : p ? p.y : b.y, d = Math.hypot(gx - x, CY - y);
      const R = mk(sh.pen ? "penalty" : d <= 22 ? "shot" : "long", sh.team, sh.by); R.q = sh.pen ? 1 : sh.e16 && sh.e16.xg != null ? sh.e16.xg : see(Math.abs(gx - x), y - CY) * 0.33; return R; }   // q: how good the chance was as it was struck (never what became of it)
    if (m.held) return null;
    const o = m.owner ? m.players[m.owner.id] : null;
    if (o && o.role !== "GK") { const gx = atk(m, o.team), dx = Math.abs(gx - o.x), dy = o.y - CY; if (dx > 34 || Math.abs(dy) > 24) return null;
      let block = 0, ahead = 0; for (const q of m.players) { if (q.off || q.team === o.team || q.role === "GK") continue; const qx = Math.abs(gx - q.x); if (qx > dx + 0.5) continue;
        const u = dx > 0.1 ? (dx - qx) / dx : 0, ly = o.y + (CY - o.y) * u; if (Math.abs(q.y - ly) < 1.2 + 1.2 * u) block++; if (Math.abs(q.y - ly) < 6) ahead++; }
      if (dx > 6 && dx < P.oDx && ahead === 0 && Math.abs(dy) < P.oDy) return mk("oneonone", o.team, o.id);
      if (dx < 17 && dx > 0.5 && see(dx, dy) > P.bSee && block <= P.bBlk) return mk("box", o.team, o.id);
      return null; }
    const pn = m.pending;
    if (pn && pn.to != null && m.players[pn.to]) { const r = m.players[pn.to], gx = atk(m, pn.team), tx = pn.tx != null ? pn.tx : r.x, ty = pn.ty != null ? pn.ty : r.y, dx = Math.abs(gx - tx);
      if (/cross|corner/.test(pn.kind || "")) { let n = 0; for (const q of m.players) if (!q.off && q.team === pn.team && q.id !== pn.from && Math.abs(gx - q.x) < 17 && Math.abs(q.y - CY) < 13) n++; return n >= (pn.kind === "corner" ? 5 : 4) && dx < 15 && Math.abs(ty - CY) < 11 ? mk("cross", pn.team, pn.to) : null; }
      if (dx < P.tDx && dx > 3 && Math.abs(ty - CY) < P.tDy && Math.hypot(r.vx || 0, r.vy || 0) >= P.tRun && Math.abs(gx - m.players[pn.from].x) > dx + 7) { let line = 0, near = 9; for (const q of m.players) { if (q.off || q.team === pn.team || q.role === "GK" && !P.gk) continue; if (q.role !== "GK" && Math.abs(gx - q.x) < dx - 0.5 && Math.abs(q.y - ty) < 14) line++; near = Math.min(near, Math.hypot(q.x - tx, q.y - ty)); }
        if (line === 0 && near > Math.max(P.tNear, Math.hypot(r.x - tx, r.y - ty) * 0.8)) return mk("through", pn.team, pn.to); } }
    return null; }
  const b0 = m => { const s = m.shot; return s && s.x != null ? s.x : m.ball.x; };
  const IN = 0.1, OUT = 0.9, AFTER = 1.7, GAP = 2.2, MAXON = 14;   // seconds: a chance must stand this long to count; the look survives this long a gap; it stays this long after a shot is decided; at least this long before the next look
  function create(P) { return { P: P || P0, m: null, on: false, k: "", team: -1, by: -1, v: 0, t: 0, since: 0, off: -1e9, last: -1e9, hold: 0, seen: 0, n: 0, log: [], shot: false }; }
  // one step of the operator: dt in seconds of viewing time. Returns the state (S.on, S.k, S.v, S.team, S.by).
  function step(S, m, dt) {
    if (S.m !== m) { const n = create(S.P); Object.assign(S, n); S.m = m; } S.t += dt; const r = read(m, S.P);
    if (r) { S.seen += dt; S.last = S.t; } else if (S.t - S.last > 0.25) S.seen = 0;
    const shot = !!(r && /shot|long|penalty/.test(r.k) && m.shot && m.shot.live);
    if (!S.on) { if (r && (S.seen >= (r.k === "through" ? S.P.inT : r.k === "oneonone" ? S.P.inO : r.k === "box" ? S.P.bT : IN) || shot) && !(/shot|long/.test(r.k) && r.q < S.P.sq) && (S.t - S.off > GAP || shot || r.k === "penalty")) { S.on = true; S.since = S.t; S.hold = S.t + OUT; S.k = r.k; S.v = r.v; S.team = r.team; S.by = r.by; S.shot = shot; S.n++; S.log.push({ t: m.time, k: r.k, team: r.team, shot }); } return S; }
    const L = S.log[S.log.length - 1]; if (r && r.team === S.team && /penalty|freekick/.test(r.k)) S.since = S.t;
    if (r && r.team === S.team) { if (!(S.shot && !shot)) { if (LV[r.k] > LV[S.k] || S.k === "long") S.k = r.k; } S.v = Math.max(S.v, r.v); if (r.by >= 0) S.by = r.by; if (shot) { S.shot = true; L.shot = true; } S.hold = S.t + (shot ? AFTER : OUT); }
    else if (r) { S.hold = Math.min(S.hold, S.t + 0.3); }                         // the other side has broken away: let go
    if (S.t > S.hold || S.t - S.since > MAXON && !shot) { S.on = false; S.off = S.t; S.seen = 0; L.end = m.time; L.dur = S.t - S.since; S.shot = false; }
    return S; }
  // ---- framing ----
  // The smallest box (in screen pixels of the unzoomed view) holding the ball, the man on it and the whole goal; the zoom that fits it inside the clear part of the screen.
  function frame(S, map, W, H, f, o) {
    const gx = o.gx != null ? o.gx : atk(S.m, S.team), side = gx ? 1 : -1, P = [[gx + side * 2.6, CY - 5], [gx + side * 2.6, CY + 5], [f.b[0], f.b[1]]], q = S.by >= 0 && f.pl[S.by]; if (q && !q[6] && Math.hypot(q[0] - f.b[0], q[1] - f.b[1]) < 28) P.push([q[0], q[1]]);
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const p of P) { const s = map(p[0], p[1]); x0 = Math.min(x0, s[0]); x1 = Math.max(x1, s[0]); y0 = Math.min(y0, s[1]); y1 = Math.max(y1, s[1]); }
    const pad = o.pad, uw = W - o.l - o.r, uh = H - o.t - o.b, z = clamp(Math.min(uw / (x1 - x0 + pad * 2), uh / (y1 - y0 + pad * 2), 1 + (o.max - 1) * S.v), 1, o.max);
    // the box's centre goes to the centre of the clear area, not of the screen
    return { z, x: (x0 + x1) / 2 - ((o.l - o.r) / 2) / z, y: (y0 + y1) / 2 - ((o.t - o.b) / 2) / z }; }
  // critically damped move with a speed limit (no jump in place or in speed, whatever the target does)
  function damp(c, k, target, T, vmax, dt) { const w = 2 / T, x = w * dt, e = 1 / (1 + x + 0.48 * x * x + 0.235 * x * x * x), v = "v" + k, d = clamp(c[k] - target, -vmax * T, vmax * T), tg = c[k] - d, tmp = (c[v] + w * d) * dt; c[v] = (c[v] - w * tmp) * e; c[k] = tg + (d + tmp) * e; }
  function camera() { return { x: 0, y: 0, l: 0, vx: 0, vy: 0, vl: 0, z: 1, init: false }; }   // l: log of the zoom, so leaning in and out feel the same
  function move(c, tgt, W, H, dt) {                  // tgt: { x, y, z } or null (the whole pitch)
    const t = tgt || { x: W / 2, y: H / 2, z: 1 }; if (!c.init) { c.x = W / 2; c.y = H / 2; c.init = true; } if (!tgt && c.l < 0.004 && Math.abs(c.vl) < 0.01) { c.x = W / 2; c.y = H / 2; c.l = c.vl = c.vx = c.vy = 0; c.z = 1; return c; }
    for (let n = Math.max(1, Math.ceil(dt / 0.02)), i = 0; i < n; i++) { const h = dt / n; const vm = W * 0.7 / Math.exp(c.l); damp(c, "x", t.x, 0.5, vm, h); damp(c, "y", t.y, 0.5, vm, h); damp(c, "l", Math.log(t.z), tgt ? 0.62 : 0.8, 1.3, h); }
    c.z = Math.exp(Math.max(0, c.l)); return c; }
  // the window that is shown: never past the edge of the picture, and as it closes in, no further past the pitch than a little (E: the pitch's edges on screen, [x0, y0, x1, y1])
  function view(c, W, H, E, free) { const w = W / c.z, h = H / c.z, k = clamp((c.z - 1) / 0.45, 0, 1), u = k * k * (3 - 2 * k), fit = (v, a, b, s) => b - a <= s ? (a + b) / 2 : clamp(v, a + s / 2, b - s / 2), e = E || [0, 0, W, H], L = (a, b) => a + (b - a) * u;
    return { z: c.z, x: fit(c.x, L(0, free ? e[0] : Math.max(0, e[0])), L(W, free ? e[2] : Math.min(W, e[2])), w), y: fit(c.y, L(0, free ? e[1] : Math.max(0, e[1])), L(H, free ? e[3] : Math.min(H, e[3])), h) }; }
  // ---- the clean move: one straight line in, one straight line out ----
  // The window shrinks toward a single fixed point (a homothety), so every spot on the pitch travels in a straight line on screen and one number, how close we are, drives
  // zoom and slide together: they can never drift apart. The window is always inside the whole picture, so nothing has to be clamped on the way.
  // Ideas read before writing it (no code copied): d3-interpolate's zoom (ISC), Phaser's camera dead zone, phantom-camera's framed mode, camera-controls and maath's smooth damp (MIT).
  // o: { h: metres of pitch to show across the short side of the play, min, max, l, r, t, b: clear edges in px, u: px per metre, gx, ball: [x, y] }
  function shot2(c, map, W, H, o) {
    const g = map(o.gx, CY), e = map(o.gx - (o.gx ? 10 : -10), CY), L = Math.hypot(e[0] - g[0], e[1] - g[1]) || 1, n = [(e[0] - g[0]) / L, (e[1] - g[1]) / L], a = [-n[1], n[0]];   // n: from the goal into the pitch; a: along the goal line
    const long = Math.abs(n[0]) > 0.5, z = clamp((long ? H : W) / (o.h * o.u), o.min, o.max), w = W / z, h = H / z, half = (Math.abs(n[0]) * w + Math.abs(n[1]) * h) / 2, side = (Math.abs(a[0]) * w + Math.abs(a[1]) * h) / 2;
    const edge = long ? (n[0] < 0 ? o.r : o.l) : (n[1] < 0 ? o.b : o.t), m = (o.back || 4) * o.u + edge / z, b = map(o.ball[0], o.ball[1]), off = (b[0] - g[0]) * a[0] + (b[1] - g[1]) * a[1];
    const room = Math.max(0, side - (long ? Math.max(o.t, o.b) : 14) / z - 6 * o.u), dz = side * 0.3;    // the goal always stays in; inside the dead zone the picture does not move at all
    if (c.side !== o.gx || c.want == null) { c.side = o.gx; c.want = clamp(off * 0.5, -room, room); c.lean = c.want; c.vlean = 0; }
    else if (Math.abs(off - c.want) > side - dz) c.want = clamp(off - Math.sign(off - c.want) * (side - dz), -room, room);
    const ox = long ? 0 : (o.r - o.l) / 2 / z, oy = long ? (o.b - o.t) / 2 / z : 0; return { z, x: g[0] + n[0] * (half - m) + a[0] * c.lean + ox, y: g[1] + n[1] * (half - m) + a[1] * c.lean + oy }; }
  function pushCam() { return { l: 0, vl: 0, z: 1, x: 0, y: 0, F: null, side: null, want: null, lean: 0, vlean: 0, T: 0, lt: 0 }; }
  // t: the framing from shot2 or null (whole pitch); style "push" glides, "cut" is already there and creeps
  function push(c, t, W, H, dt, style) {
    const hw = W / 2, hh = H / 2;
    if (t) { const w = W / t.z, h = H / t.z, tx = clamp(t.x, w / 2, W - w / 2), ty = clamp(t.y, h / 2, H - h / 2), k = 1 - 1 / t.z; const nf = [(tx - hw / t.z) / k, (ty - hh / t.z) / k], e = style === "wide" && c.F && c.l > 0.02 ? 1 - Math.exp(-dt * 4) : 1; c.F = c.F ? [c.F[0] + (nf[0] - c.F[0]) * e, c.F[1] + (nf[1] - c.F[1]) * e] : nf; c.lt = Math.log(t.z); if (c.want != null) damp(c, "lean", c.want, 0.7, 260, dt); }
    if (style === "cut") { if (t && !c.T) { c.T = 1; c.l = c.lt - 0.09; } else if (t) c.l = Math.min(c.lt, c.l + dt * 0.03); else { c.T = 0; c.l = 0; } c.vl = 0; }
    else for (let n = Math.max(1, Math.ceil(dt / 0.02)), i = 0; i < n; i++) { if (style !== "wide") { damp(c, "l", t ? c.lt : 0, t ? 0.62 : 0.95, 2.2, dt / n); continue; } const g = t ? c.lt : 0; c.gl = c.gl == null ? g : c.gl + (g - c.gl) * (1 - Math.exp(-dt / n * (t ? 7 : 4.5))); damp(c, "l", c.gl, t ? 0.7 : 1.05, 1.7, dt / n); }   // wide: the wish itself eases, so the camera starts as gently as it stops
    if (!t && c.l < 0.002) { c.l = c.vl = 0; c.gl = null; c.want = null; c.F = null; } c.z = Math.exp(Math.max(0, c.l)); const F = c.F || [hw, hh]; c.x = F[0] + (hw - F[0]) / c.z; c.y = F[1] + (hh - F[1]) / c.z; return c; }
  const api = { damp, read, create, step, frame, camera, move, view, atk, LV, shot2, pushCam, push };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.ChanceCam = api;
})(typeof window !== "undefined" ? window : globalThis);
