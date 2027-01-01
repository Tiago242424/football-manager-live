// Deterministic match simulation core (M2). No DOM, no Date, no Math.random.
// Same seed + same number of ticks => identical match.
const PITCH = { w: 105, h: 68, goal: 7.32, box: 16.5, boxH: 40.32, spot: 11 };
const DT = 1 / 50, HALF = 45 * 60;
const FORMATIONS = {
  "4-3-3": [["GK", 0.04, 0.50], ["LB", 0.22, 0.14], ["CB", 0.18, 0.37], ["CB", 0.18, 0.63], ["RB", 0.22, 0.86],
    ["CM", 0.42, 0.28], ["DM", 0.36, 0.50], ["CM", 0.42, 0.72], ["LW", 0.68, 0.14], ["ST", 0.74, 0.50], ["RW", 0.68, 0.86]],
  "4-4-2": [["GK", 0.04, 0.50], ["LB", 0.22, 0.14], ["CB", 0.18, 0.37], ["CB", 0.18, 0.63], ["RB", 0.22, 0.86],
    ["LM", 0.46, 0.14], ["CM", 0.40, 0.38], ["CM", 0.40, 0.62], ["RM", 0.46, 0.86], ["ST", 0.72, 0.38], ["ST", 0.72, 0.62]],
  "4-2-3-1": [["GK", 0.04, 0.50], ["LB", 0.22, 0.14], ["CB", 0.18, 0.37], ["CB", 0.18, 0.63], ["RB", 0.22, 0.86],
    ["DM", 0.34, 0.38], ["DM", 0.34, 0.62], ["LW", 0.62, 0.14], ["AM", 0.56, 0.50], ["RW", 0.62, 0.86], ["ST", 0.74, 0.50]],
  "3-4-3": [["GK", 0.04, 0.50], ["CB", 0.18, 0.28], ["CB", 0.16, 0.50], ["CB", 0.18, 0.72], ["LM", 0.44, 0.12],
    ["CM", 0.40, 0.38], ["CM", 0.40, 0.62], ["RM", 0.44, 0.88], ["LW", 0.68, 0.20], ["ST", 0.74, 0.50], ["RW", 0.68, 0.80]],
  "3-5-2": [["GK", 0.04, 0.50], ["CB", 0.18, 0.28], ["CB", 0.16, 0.50], ["CB", 0.18, 0.72], ["LWB", 0.36, 0.10],
    ["CM", 0.42, 0.32], ["DM", 0.34, 0.50], ["CM", 0.42, 0.68], ["RWB", 0.36, 0.90], ["ST", 0.72, 0.40], ["ST", 0.72, 0.60]],
};
const SHAPE = FORMATIONS["4-3-3"];
const M11 = 11.006;   // mean overall rating (1-20 scale) of the default level-11 squads the engine was tuned on
let PROG = 0.00025, KV = 0.1, DBG = null;   // engine 2: value of each metre a pass moves the ball forward; value of simply keeping the ball
const setKV = v => { KV = v; }; const setDbg = o => { DBG = o; };
const setProg = v => { PROG = v; };
const DEFAULT_CORNER = { runs: [[5, -3], [8, 2], [11, 0], [7, 6]], aim: [8, 1] };   // metres: [from goal line, across goal (+ = far post)]
// Attributes are 1-20. Overall weights what matters for the position.
const ATTRS = ["pac", "sho", "pas", "dri", "tac", "hea", "sta", "kee"];
const ATTR_NAMES = { pac: "Pace", sho: "Shooting", pas: "Passing", dri: "Dribbling", tac: "Tackling", hea: "Heading", sta: "Stamina", kee: "Goalkeeping" };
const group = role => role === "GK" ? "GK" : /B$/.test(role) ? "DEF" : /M$/.test(role) ? "MID" : "ATT";
const WEIGHTS = { GK: { kee: .7, pas: .1, pac: .1, hea: .1 }, DEF: { tac: .35, hea: .25, pac: .2, pas: .2 },
  MID: { pas: .35, tac: .2, dri: .2, sta: .15, sho: .1 }, ATT: { sho: .35, pac: .25, dri: .2, hea: .2 } };
function overall(role, a) { const w = WEIGHTS[group(role)]; let v = 0; for (const k in w) v += w[k] * a[k]; return Math.round(v * 10) / 10; }
function makeAttrs(rand, role, level) {             // level = typical key-attribute value for this squad
  const w = WEIGHTS[group(role)], a = {};
  for (const k of ATTRS) { const key = w[k] ? 1 : 0, base = k === "kee" ? (role === "GK" ? level : 3) : key ? level : level - 3.5;
    a[k] = Math.round(Math.max(1, Math.min(20, base + (rand() + rand() - 1) * 3.2)) * 5) / 5; }   // steps of 0.2 = one point on the 1–99 scale
  return a;
}
const F = v => (v - 10) / 10;
const WIDE = /^(LW|RW|LM|RM|LWB|RWB)$/;
// match rating from a player's own actions (6.0 is an ordinary game)
function rating(e, role) { e = e || {}; const g = group(role);
  const r = 6.6 + (e.g || 0) * 1.0 + (e.a || 0) * 0.6 + 0.55 * (((e.pc || 0) - 55) * 0.012 - ((e.pa || 0) - (e.pc || 0) - 7) * 0.04 + ((e.tk || 0) - 35) * 0.025 + ((e.dr || 0) - 26) * 0.02) + (e.cr || 0) * 0.05 + (e.sv || 0) * 0.35 + (e.sh || 0) * 0.05 + (g === "GK" ? 0.2 : 0);   // centred on this engine's per-player averages (≈56 passes, 35 tackles, 26 dribbles a game)
  return Math.round(clamp(r, 3, 10) * 10) / 10; }                       // attribute as a factor around an average of 10
function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const W = PITCH.w, H = PITCH.h, CY = H / 2;


// ---- team talks (FM-style): a tone, read against the score and each player's temperament, moves every player's mood ----
const TONES = ["Calm", "Encourage", "Demand more", "Praise", "Show faith", "Fire up"];
//                 lead 2+, lead 1, level, behind 1, behind 2+
const TALK = [[ .5,  .5,  0,  -.5, -1 ],    // Calm
              [ 0,   .5,  .5,  .5,  0 ],    // Encourage
              [-.5,  0,   .5,  .5,  .5],    // Demand more
              [ 1,   .5,  0,  -.5, -1 ],    // Praise
              [ 0,   0,   .5,  1,   .5],    // Show faith
              [-.5,  0,   .5,  .5,  1 ]];   // Fire up
const TEMPER = ["Steady", "Fiery", "Sensitive"];
const temperOf = name => { let h = 7; for (const ch of String(name)) h = (h * 31 + ch.charCodeAt(0)) >>> 0; return h % 3; };
function talkMood(name, tone, diff) { const col = diff >= 2 ? 0 : diff === 1 ? 1 : diff === 0 ? 2 : diff === -1 ? 3 : 4, t = temperOf(name); let v = TALK[tone][col];
  if (t === 0) v *= 0.5; else if (t === 1) v += tone === 5 || tone === 2 ? .5 : tone === 0 ? -.5 : 0; else v += tone === 4 || tone === 3 ? .5 : tone === 2 || tone === 5 ? -.5 : 0;
  return Math.max(-1, Math.min(1, Math.round(v * 2) / 2)); }
const MOODS = { "1": "Fired up", "0.5": "Motivated", "0": "Focused", "-0.5": "Nervous", "-1": "Angry" };
// Engine 1 (before 4 Dec 2026), kept byte-for-byte so older online results still replay to the same hash
function createMatchV1(seed, script, opts) {
  opts = opts || {}; const WX = { clear: [1, 1], rain: [0.8, 1.04], snow: [1.4, 1.1] }[opts.weather] || [1, 1];   // [ball rolling friction, stamina drain]
  script = (script || []).slice().sort((a, c) => a.tick - c.tick); let si = 0;
  const rand = rng(seed);
  const players = [];
  for (let team = 0; team < 2; team++) SHAPE.forEach(([role, fx, fy], i) => players.push({
    id: team * 11 + i, team, role, num: i + 1, fx, fy, x: 0, y: 0, vx: 0, vy: 0,
    pace: 0, pace0: 0, a: null, name: "", stam: 1, cool: 0, yellow: 0, off: false }));
  // Top Eleven-style form: condition (0.3-1) is how fresh a player arrives, morale (-1..1) lifts or drags every attribute a little
  const form = (p, src) => { if (src.cond != null) p.stam = Math.max(0.3, Math.min(1, +src.cond || 1)); const mo = Math.max(-1, Math.min(1, +src.mor || 0)), fit = p.stam < 0.6 ? (p.stam - 0.6) * 1.5 : 0;
    for (const k in p.e) if (k !== "sta") p.e[k] = Math.max(1, Math.min(20, p.e[k] + 0.4 * mo + fit)); };
  const given = t => opts.squads && opts.squads[t];
  players.forEach(p => { const g = given(p.team), src = g && g.players[p.id % 11];
    p.a = src ? Object.assign({}, src.a) : makeAttrs(rand, p.role, 11); if (src) { p.name = src.name || ""; p.hk = src.hk || ""; p.num = src.num || p.num; }
    p.e = Object.assign({}, p.a); if (p.team === (opts.home == null ? 0 : opts.home) && !opts.neutral) for (const k in p.e) if (k !== "sta") p.e[k] = Math.min(20, p.e[k] + 0.35);   if (src) form(p, src);   // attributes on the day: home advantage of about +2 rating points; p.a stays as given
    p.pace0 = 6.3 + p.e.pac * 0.07; p.pace = p.pace0; });
  const cfg = t => ({ formation: "4-3-3", mentality: 0, press: 1, tempo: 1, width: 1, ai: opts.ai ? !!opts.ai[t] : t === 1, subsLeft: 5, queue: [],
    corner: JSON.parse(JSON.stringify(DEFAULT_CORNER)),
    bench: [["GK", 12], ["CB", 13], ["CM", 14], ["LW", 15], ["ST", 16]].map(([role, num], i) => { const g = given(t), src = g && g.bench && g.bench[i];
      return src ? { role: src.role || role, num: src.num || num, name: src.name || "", a: Object.assign({}, src.a), used: false } : { role, num, name: "", a: makeAttrs(rand, role, 10.5), used: false }; }) });
  const z2 = () => [0, 0];
  const s = { seed, weather: opts.weather || "clear", tick: 0, time: 0, half: 1, phase: "dead", score: [0, 0], players, kicks: 0,
    teams: [cfg(0), cfg(1)], inputs: [], lastTouch: -1, lastTeam: -1, owner: null, restart: null, shot: null, offs: null, pending: null, held: null, stop: [0, 0],
    ball: { x: W / 2, y: CY, z: 0, vx: 0, vy: 0, vz: 0 }, ref: { x: W / 2 - 6, y: CY + 8 }, events: [],
    stats: { poss: z2(), shots: z2(), onTarget: z2(), xg: z2(), passes: z2(), passesOk: z2(), fouls: z2(),
      yellow: z2(), red: z2(), corners: z2(), offsides: z2(), saves: z2(), headers: z2(), crosses: z2(), dribbles: z2() }, ps: {}, assist: null };
  setRestart("kickoff", 0, W / 2, CY, 1.5);
  players.forEach(p => { const t = target(p); p.x = t.x; p.y = t.y; });
  const api = { step, offsideIds, awardFoul, setRestart, right, kick, receive, tackle, rand, home, target };
  Object.defineProperty(s, "command", { value: command, enumerable: false });
  Object.defineProperty(s, "step", { value: step, enumerable: false });
  Object.defineProperty(s, "schedule", { value: i => { let k = si; while (k < script.length && script[k].tick <= i.tick) k++; script.splice(k, 0, i); }, enumerable: false });   // a future input, for online play
  Object.defineProperty(s, "_", { value: api, enumerable: false });
  return s;

  function right(team) { return (team === 0) === (s.half === 1); }       // attacks toward x = W
  function goalX(team) { return right(team) ? W : 0; }                    // the goal this team attacks
  function log(type, team, num, name) { const e = { t: s.time, half: s.half, type, team, num }; if (name) e.name = name; s.events.push(e); }
  function P(p) { const k = p.name || p.team + "#" + p.num; return s.ps[k] || (s.ps[k] = { team: p.team, g: 0, a: 0, sh: 0, pa: 0, pc: 0, tk: 0, dr: 0, cr: 0, sv: 0 }); }
  function on(team) { return players.filter(p => p.team === team && !p.off); }

  function home(p) {
    const r = right(p.team), b = s.ball, bx = b.x / W, by = b.y / H, adv = (r ? bx : 1 - bx) - 0.5;
    const c = s.teams[p.team], gain = p.role === "GK" ? 0.04 : /B$/.test(p.role) ? 0.6 : /M$/.test(p.role) ? 0.75 : 0.38;   // back line holds, forwards run
    const inPoss = s.lastTeam === p.team, slot = p.id % 11, oop = !inPoss && c.oop && FORMATIONS[c.oop] ? FORMATIONS[c.oop][slot] : null;
    const bfx = oop ? oop[1] : p.fx, bfy = oop ? oop[2] : p.fy;   // out of possession, the team drops into its defensive shape
    let fx = p.role === "GK" ? bfx + adv * gain : clamp(bfx + adv * gain + c.mentality * 0.022, 0.06, 0.93);
    let fy = p.role === "GK" ? 0.5 + (by - 0.5) * 0.12 : 0.5 + (bfy - 0.5) * [0.78, 1, 1.14][c.width] + (by - 0.5) * 0.22;
    if (inPoss && adv > 0 && p.role !== "GK") {        // attacking support: midfielders arrive in the box, wingers come inside, full-backs overlap
      const g = group(p.role), run = adv * 2;           // 0 at halfway, 1 at the byline
      if (/^(CM|LM|RM)$/.test(p.role)) { fx = clamp(fx + 0.11 * run + 0.02 * (p.num % 3), 0.06, 0.9); fy = fy + (0.5 - fy) * 0.25 * run; }
      else if (p.role === "DM") fx = clamp(fx + 0.04 * run, 0.06, 0.8);
      else if (WIDE.test(p.role) && g === "ATT") fy = fy + (0.5 - fy) * 0.32 * run;
      else if (/^(LB|RB|LWB|RWB)$/.test(p.role)) fx = clamp(fx + 0.08 * run, 0.06, 0.85);
    }
    return { x: (r ? fx : 1 - fx) * W, y: clamp(fy, 0.03, 0.97) * H };
  }
  function target(p) {                                // where a player wants to stand right now
    const b = s.ball, rs = s.restart, t = home(p);
    if (s.phase !== "dead" || !rs) {                  // open play: without the ball, defenders and midfielders mark goal-side
      if (s.lastTeam === 1 - p.team && /B$|M$/.test(p.role)) {
        let q = null, qd = [11.5, 13, 16][s.teams[p.team].press]; const own = goalX(1 - p.team);
        if (p.role === "CB") {                           // the nearer centre-back picks up the centre-forward; the other covers
          let sd = 22; for (const o of players) { if (o.team === p.team || o.off || o.role !== "ST") continue; const d = Math.hypot(o.x - t.x, o.y - t.y); if (d < sd) { sd = d; q = o; } } }
        if (!q) for (const o of players) { if (o.team === p.team || o.off || o.role === "GK") continue; const d = Math.hypot(o.x - t.x, o.y - t.y); if (d < qd) { qd = d; q = o; } }
        if (q) { const tight = p.role === "CB" && Math.abs(q.x - own) < 35 ? 1.1 : 2.4, hx = t.x; t.x = q.x + (own === 0 ? -tight : tight); t.y = q.y + (CY - q.y) * 0.1; }
      }
      if (s.lastTeam === p.team && p.role !== "GK" && s.line) {      // runners without the ball stay level with the last defender
        const L = s.line[p.team], d = right(p.team) ? 1 : -1, bx = s.ball.x * d;
        const slip = ((Math.floor(s.tick / 200) + p.num * 7) % 4 === 0) ? 2.4 : 0;   // now and then a run is mistimed
        if (L !== null && t.x * d > L * d - 0.6 + slip && t.x * d > bx) t.x = Math.max(L * d - 0.6 + slip, bx) * d;
      }
      return t;
    }
    if (p.id === rs.taker) return { x: b.x, y: b.y };
    if (rs.type === "kickoff") { const r = right(p.team); t.x = r ? Math.min(t.x, W / 2 - 1) : Math.max(t.x, W / 2 + 1);
      if (p.team !== rs.team && Math.hypot(t.x - b.x, t.y - b.y) < 9.6) t.x = b.x + (r ? -9.6 : 9.6); return t; }
    if (rs.type === "penalty" && p.role !== "GK") { const gx = goalX(rs.team), d = gx === 0 ? 1 : -1;
      if (Math.abs(t.x - gx) < 22) t.x = gx + d * (22 + (p.num % 4) * 1.2); return t; }
    if (rs.type === "penalty" && p.team !== rs.team) return { x: goalX(rs.team) + (goalX(rs.team) === 0 ? 0.6 : -0.6), y: CY };
    if (p.team !== rs.team && rs.type !== "goalkick") {              // respect the distance
      const d = Math.hypot(t.x - b.x, t.y - b.y), need = rs.type === "throw" ? 2.5 : 9.6;
      if (d < need) { const a = d < 0.01 ? (right(p.team) ? Math.PI : 0) : Math.atan2(t.y - b.y, t.x - b.x);
        t.x = clamp(b.x + Math.cos(a) * need, 1, W - 1); t.y = clamp(b.y + Math.sin(a) * need, 1, H - 1); }
    }
    if (rs.type === "corner" && p.team === rs.team) {                   // runners follow the team's corner routine
      const runners = on(rs.team).filter(q => q.id !== rs.taker && q.role !== "GK").slice(-4), k = runners.indexOf(p);
      if (k >= 0) { const run = s.teams[rs.team].corner.runs[k], gx = goalX(rs.team), d = gx === 0 ? 1 : -1, far = b.y < CY ? 1 : -1;
        t.x = clamp(gx + d * run[0], 1, W - 1); t.y = clamp(CY + far * run[1], 1, H - 1); } }
    return t;
  }

  function setRestart(type, team, x, y, wait) {
    const b = s.ball; Object.assign(b, { x: clamp(x, 0, W), y: clamp(y, 0, H), z: 0, vx: 0, vy: 0, vz: 0 });
    s.phase = "dead"; s.shot = null; s.offs = null; s.pending = null; s.held = null; s.owner = null;
    flushSubs();
    const mine = on(team); let taker;
    if (type === "goalkick") taker = mine.find(p => p.role === "GK") || mine[0];
    else if (type === "penalty" || type === "kickoff") taker = mine.find(p => p.role === "ST") || mine[mine.length - 1];
    else taker = mine.filter(p => p.role !== "GK").sort((a, c) => dist(a, b) - dist(c, b))[0] || mine[0];
    s.restart = { type, team, taker: taker.id, timer: wait, indirect: false };
  }

  function flushSubs() {
    for (const t of [0, 1]) { const c = s.teams[t];
      for (const q of c.queue.splice(0)) { const p = players[q.out], bn = c.bench[q.bench];
        if (!p || p.team !== t || p.off || !bn || bn.used || c.subsLeft <= 0) continue;
        log("sub", t, bn.num, bn.name); p.num = bn.num; p.name = bn.name; p.hk = bn.hk || ""; p.a = Object.assign({}, bn.a); p.e = Object.assign({}, p.a); if (p.team === (opts.home == null ? 0 : opts.home) && !opts.neutral) for (const k in p.e) if (k !== "sta") p.e[k] = Math.min(20, p.e[k] + 0.35); p.stam = 1; form(p, bn); p.pace0 = 6.3 + p.e.pac * 0.07; p.yellow = 0; bn.used = true; c.subsLeft--; } }
  }
  function apply(i) {
    const c = s.teams[i.team]; if (!c) return;
    if (i.key === "oop") { c.oop = FORMATIONS[i.value] ? i.value : null; return; }
    if (i.key === "calm") { const p = players[i.value | 0]; if (p && p.team === i.team) p.calm = true; return; }
    if (i.key === "talk") { const tone = clamp(i.value | 0, 0, 5), diff = s.score[i.team] - s.score[1 - i.team], moods = [];
      for (const p of on(i.team)) { const d = (p.talk || 0) * 0.4, mood = talkMood(p.hk || p.name, tone, diff), nd = mood * 0.4;
        for (const k in p.e) if (k !== "sta") p.e[k] = Math.min(20, Math.max(1, p.e[k] - d + nd)); p.talk = mood; moods.push(mood); }
      const avg = moods.reduce((x, y) => x + y, 0) / (moods.length || 1); log("talk", i.team, TONES[tone], avg > .3 ? "the players respond" : avg < -.2 ? "it falls flat" : "a mixed reaction"); return; }
    if (i.key === "formation" && FORMATIONS[i.value]) { c.formation = i.value; on(i.team).concat(players.filter(p => p.team === i.team && p.off)).forEach(p => { const f = FORMATIONS[i.value][p.id % 11]; p.role = f[0]; p.fx = f[1]; p.fy = f[2]; }); }
    else if (i.key === "mentality") c.mentality = clamp(i.value | 0, -1, 1);
    else if (i.key === "press" || i.key === "tempo" || i.key === "width") c[i.key] = clamp(i.value | 0, 0, 2);
    else if (i.key === "corner") c.corner = { runs: i.value.runs.slice(0, 4).map(r => [clamp(+r[0], 1, 20), clamp(+r[1], -18, 18)]), aim: [clamp(+i.value.aim[0], 2, 18), clamp(+i.value.aim[1], -16, 16)] };
    else if (i.key === "sub") { c.queue.push({ out: i.value.out | 0, bench: i.value.bench | 0 }); if (s.phase === "dead") flushSubs(); }
  }
  function command(team, key, value) { const i = { tick: s.tick, team, key, value: JSON.parse(JSON.stringify(value)) }; s.inputs.push(i); apply(i); }

  function offsideIds(passer) {
    const d = right(passer.team) ? 1 : -1, b = s.ball;
    const opp = on(1 - passer.team).map(o => o.x * d).sort((a, c) => c - a);
    const second = opp.length > 1 ? opp[1] : -1e9, out = [];
    for (const q of on(passer.team)) {
      if (q === passer) continue; const qx = q.x * d;
      if (qx > b.x * d + 0.01 && qx > (W / 2) * d && qx > second + 0.01) out.push(q.id);
    }
    return out;
  }

  function awardFoul(offender, x, y) {
    const victim = 1 - offender.team; s.stats.fouls[offender.team]++;
    const r = rand(); let red = r < 0.002;
    if (!red && r < 0.17) { offender.yellow++; s.stats.yellow[offender.team]++; log("yellow", offender.team, offender.num); s.stop[s.half - 1] += 20; if (offender.yellow >= 2) red = true; }
    if (red) { offender.off = true; offender.vx = offender.vy = 0; s.stats.red[offender.team]++; log("red", offender.team, offender.num); s.stop[s.half - 1] += 30; }
    const gx = goalX(victim), inBox = Math.abs(x - gx) < PITCH.box && Math.abs(y - CY) < PITCH.boxH / 2;
    if (inBox) { log("penalty", victim, 0); setRestart("penalty", victim, gx + (gx === 0 ? PITCH.spot : -PITCH.spot), CY, 5); }
    else setRestart("freekick", victim, x, y, 3.5);
  }

  function xgOf(x, y, team) {
    const dx = Math.abs(goalX(team) - x), dy = Math.abs(y - CY), d = Math.hypot(dx, dy);
    const a = Math.atan2(PITCH.goal * dx, dx * dx + dy * dy - (PITCH.goal / 2) ** 2);
    return clamp(0.66 * Math.max(0, a) * Math.exp(-d / 14), 0.01, 0.95);
  }

  function kick(p, mode) {                            // mode: undefined (open play) or a restart type
    const b = s.ball, team = p.team, gx = goalX(team), d = right(team) ? 1 : -1;
    s.pending = null; s.offs = null;
    if (s.shot && s.shot.live) s.shot.live = false;                               // blocked or played on
    const dGoal = Math.hypot(gx - p.x, CY - p.y);
    let pressure = 1e9; for (const o of on(1 - team)) pressure = Math.min(pressure, dist(o, p));
    const grp = group(p.role), wide = WIDE.test(p.role);
    let best = null, bu = -1e9;
    for (const q of on(team)) {
      if (q === p) continue; const dd = dist(q, p);
      if (dd < 5 || dd > (mode === "goalkick" ? 60 : mode === "throw" ? 22 : 38)) continue;
      let open = 1e9; for (const o of on(1 - team)) open = Math.min(open, dist(o, q));
      const u = (q.x - p.x) * d * (mode === "kickoff" ? -0.5 : grp === "DEF" || grp === "GK" ? 0.35 : 0.55) + Math.min(open, 10) * 2.1 - dd * (grp === "DEF" ? 0.4 : 0.25) + rand() * 6;
      if (u > bu) { bu = u; best = q; }
    }
    const roleShot = p.role === "ST" ? 1.2 : grp === "ATT" ? 1.6 : grp === "MID" ? 0.8 : grp === "DEF" ? -2.5 : -60;
    const shootU = 18.5 - dGoal + rand() * 6 - (pressure < 1.6 ? 3 : 0) + s.teams[team].mentality * 0.7 + F(p.e.sho) * 0.9 + roleShot;
    // shoot when the chance is good enough for this player's role, unless a team-mate is in a much better spot
    const xgNow = dGoal < 34 ? xgOf(p.x, p.y, team) * (1 + 0.5 * F(p.e.sho)) * (pressure < 1.2 ? 0.6 : pressure < 2.2 ? 0.85 : 1) : 0;
    const thr = (p.role === "ST" ? 0.05 : grp === "ATT" ? 0.062 : grp === "MID" ? 0.066 : grp === "DEF" ? 0.15 : 9) - s.teams[team].mentality * 0.008 + rand() * 0.035;
    let shoot = !best || xgNow > thr || (!mode && s.forceShot);
    s.forceShot = false;
    if (shoot && best && !mode) { let open = 1e9; for (const o of on(1 - team)) open = Math.min(open, dist(o, best)); if (open > 3 && xgOf(best.x, best.y, team) > xgNow * 2.2) shoot = false; }
    // a long-range effort: midfielders and wide players with a good strike try their luck when given space
    if (!mode && !shoot && grp !== "DEF" && grp !== "GK" && dGoal > 14 && dGoal < 30 && pressure > 1.8 && rand() < 0.1 + 0.06 * F(p.e.sho) + (grp === "MID" ? 0.12 : 0)) shoot = true;
    // wide players near the byline cross into the box instead of shooting from a tight angle
    let cross = !mode && (wide || grp === "DEF" && /L|R/.test(p.role[0])) && Math.abs(p.x - gx) < 22 && Math.abs(p.y - CY) > 14 && shootU < 3 + rand() * 3 && rand() < (wide ? 0.3 : 0.12);
    if (cross) shoot = false;
    if (s.dbg && !mode) s.dbg.push({ role: p.role, d: dGoal, xg: xgNow, thr, shoot, cross, pressure });
    if (mode === "penalty") shoot = true;
    else if (mode === "freekick") shoot = !s.restart.indirect && dGoal < 27;
    else if (mode) shoot = false;
    if (!best && !shoot) { best = on(team).filter(q => q !== p)[0]; if (!best) shoot = true; }
    let tx, ty, power, loft = 0, noise = 0.24 * (1 - 0.6 * F(p.e.pas)) * [0.85, 1, 1.15][s.teams[team].tempo];
    if (mode === "corner") { const aim = s.teams[team].corner.aim; tx = gx - d * (aim[0] + (rand() - 0.5) * 3); ty = CY + (b.y < CY ? 1 : -1) * aim[1] + (rand() - 0.5) * 4; power = 22 + rand() * 3; loft = 7 + rand() * 2; noise = 0.08; shoot = false; }
    else if (cross) { let tgt = null, td = 1e9;
      for (const q of on(team)) { if (q === p) continue; const inBox = Math.abs(q.x - gx) < 17 && Math.abs(q.y - CY) < 16; const v = Math.hypot(q.x - (gx - d * 9), q.y - CY) - (q.e.hea - 10) * 0.4 + rand() * 4; if (inBox && v < td) { td = v; tgt = q; } }
      tx = tgt ? tgt.x + tgt.vx * 0.6 : gx - d * (6 + rand() * 6); ty = tgt ? tgt.y + tgt.vy * 0.6 : CY + (rand() - 0.5) * 10;
      const dd = Math.hypot(tx - p.x, ty - p.y); power = clamp(9 + dd * 0.5, 12, 24); loft = 5 + rand() * 1.6; noise = 0.24 * (1 - 0.35 * F(p.e.pas)); best = tgt; s.stats.crosses[team]++; P(p).cr++; }
    else if (shoot) { tx = gx; ty = CY + (rand() - 0.5) * PITCH.goal * (mode === "penalty" ? 0.9 : 3.1 - 0.5 * F(p.e.sho)); power = 22 + rand() * 6 + F(p.e.sho) * 1.2; loft = rand() * (3.6 - F(p.e.sho)); noise = (mode === "penalty" ? 0.07 : 0.34) * (1 - 0.3 * F(p.e.sho)); }
    else if (!mode && Math.abs(p.x - goalX(1 - team)) < 20 && pressure < 4) {      // clearance under pressure near own goal
      tx = p.x + d * 30; ty = p.y + (p.y > CY ? 1 : -1) * (6 + rand() * 20); power = 20 + rand() * 6; loft = 5 + rand() * 3; noise = 0.7; best = null; }
    else { const dd = dist(best, p); tx = best.x + best.vx * 0.5; ty = best.y + best.vy * 0.5;
      power = clamp(6 + dd * 0.55, 8, mode === "throw" ? 13 : 26); loft = mode === "throw" ? 2.5 : dd > 24 ? 4 + rand() * 2 : 0; }
    const a = Math.atan2(ty - p.y, tx - p.x) + (rand() - 0.5) * noise;
    b.vx = Math.cos(a) * power; b.vy = Math.sin(a) * power; b.vz = loft;
    p.cool = 0.45; s.kicks++; s.lastTouch = p.id; s.lastTeam = team;
    if (shoot) {
      const t = (gx - p.x) / b.vx, yg = p.y + b.vy * t, zg = loft * t - 4.905 * t * t;
      const onT = t > 0 && Math.abs(yg - CY) < PITCH.goal / 2 && zg < 2.44;
      const xg = mode === "penalty" ? 0.76 : xgOf(p.x, p.y, team);
      s.stats.shots[team]++; s.stats.xg[team] += xg; if (onT) s.stats.onTarget[team]++; P(p).sh++; log("shot", team, p.num, p.name); s.events[s.events.length - 1].onT = onT; s.events[s.events.length - 1].d = Math.round(dGoal);
      s.shot = { team, by: p.id, live: true, yg: clamp(yg, CY - 4.5, CY + 4.5), onT };
    } else {
      if (best) { s.stats.passes[team]++; s.pending = { team, from: p.id, to: best.id }; P(p).pa++; }
      if (!mode || mode === "freekick" || mode === "kickoff") { const ids = offsideIds(p); if (ids.length) s.offs = { team, ids }; }
    }
  }

  function receive(p) {                               // first touch: control the ball, then decide
    const team = p.team;
    if (s.offs && s.offs.team === team && s.offs.ids.includes(p.id)) {            // offside
      s.stats.offsides[team]++; log("offside", team, p.num); setRestart("freekick", 1 - team, p.x, p.y, 3); s.restart.indirect = true; return; }
    if (s.pending && s.pending.team === team && s.pending.from !== p.id) { s.stats.passesOk[team]++; P(players[s.pending.from]).pc++; s.assist = { id: s.pending.from, team, t: s.time }; }
    else if (!s.assist || s.assist.team !== team) s.assist = null;
    s.pending = null; s.offs = null; if (s.shot) s.shot.live = false;
    s.lastTouch = p.id; s.lastTeam = team;
    let pressure = 1e9; for (const o of on(1 - team)) pressure = Math.min(pressure, dist(o, p));
    const g0 = group(p.role), hold = g0 === "DEF" ? 0.55 : g0 === "GK" ? 0.6 : WIDE.test(p.role) ? 1.2 + 0.06 * (p.e.dri - 10) : g0 === "ATT" ? 1.05 + 0.04 * (p.e.dri - 10) : 0.85;
    s.owner = { id: p.id, t: (pressure < 2.5 ? 0.2 + rand() * 0.4 : 1.0 + rand() * 1.8) * Math.max(0.35, hold) * [1.5, 1.15, 0.7][s.teams[team].tempo], dr: false };
  }
  function tackle(o) {                                // defender challenges the player on the ball
    const pl = players[s.owner.id], r = rand();
    if (o.role !== "GK" && r < (o.calm ? 0.004 : 0.011)) { s.owner = null; awardFoul(o, pl.x, pl.y); }
    else if (r < clamp(0.5 + 0.1 * (F(o.role === "GK" ? o.e.kee : o.e.tac) - F(pl.e.dri)), 0.2, 0.8)) { s.owner = { id: o.id, t: 0.3 + rand() * 0.6 }; P(o).tk++; pl.cool = 1.2; s.lastTouch = o.id; s.lastTeam = o.team; }
    else { o.cool = 0.9; if (!s.owner.dr) { s.owner.dr = true; P(pl).dr++; s.stats.dribbles[pl.team]++; } }   // beaten by the dribble (counted once per carry)
  }

  function header(cands) {                            // aerial duel: best jump wins, then heads at goal, on to a team-mate, or clear
    let p = cands[0], bs = -1; for (const c of cands) { const v = c.e.hea + rand() * 8; if (v > bs) { bs = v; p = c; } }
    const b = s.ball, team = p.team, gx = goalX(team), d = right(team) ? 1 : -1;
    for (const c of cands) c.cool = 0.5;
    if (s.offs && s.offs.team === team && s.offs.ids.includes(p.id)) { s.stats.offsides[team]++; log("offside", team, p.num); setRestart("freekick", 1 - team, p.x, p.y, 3); s.restart.indirect = true; return; }
    if (s.pending && s.pending.team === team && s.pending.from !== p.id) { s.stats.passesOk[team]++; P(players[s.pending.from]).pc++; s.assist = { id: s.pending.from, team, t: s.time }; }
    s.pending = null; s.offs = null; if (s.shot) s.shot.live = false; s.lastTouch = p.id; s.lastTeam = team; s.stats.headers[team]++;
    const dGoal = Math.hypot(gx - p.x, CY - p.y), f = F(p.e.hea); let tx, ty, power, vz = 1.5;
    if (dGoal < 14) {                                 // header at goal
      tx = gx; ty = CY + (rand() - 0.5) * PITCH.goal * 1.3; power = 14 + f * 3 + rand() * 3;
      const a = Math.atan2(ty - p.y, tx - p.x) + (rand() - 0.5) * 0.42 * (1 - 0.5 * f); b.vx = Math.cos(a) * power; b.vy = Math.sin(a) * power; b.vz = -1 + rand() * 2; b.z = Math.min(b.z, 2.2);
      const t = (gx - p.x) / b.vx, yg = p.y + b.vy * t, onT = t > 0 && Math.abs(yg - CY) < PITCH.goal / 2;
      s.stats.shots[team]++; s.stats.xg[team] += xgOf(p.x, p.y, team) * 0.45; if (onT) s.stats.onTarget[team]++; P(p).sh++; log("header", team, p.num, p.name);
      s.shot = { team, by: p.id, live: true, yg: clamp(yg, CY - 4.5, CY + 4.5), onT }; return; }
    let best = null, bd = 1e9; for (const q of on(team)) { if (q === p) continue; const dd = dist(q, p), fw = (q.x - p.x) * d; if (dd > 4 && dd < 18 && dd - fw * 0.5 < bd) { bd = dd - fw * 0.5; best = q; } }
    if (best && Math.abs(p.x - goalX(1 - team)) > 22) { tx = best.x; ty = best.y; power = 7 + dist(best, p) * 0.5; s.stats.passes[team]++; s.pending = { team, from: p.id, to: best.id }; }
    else { tx = p.x + d * 20; ty = p.y + (p.y > CY ? 8 : -8); power = 13 + f * 2; vz = 4; }                 // defensive header away
    const a = Math.atan2(ty - p.y, tx - p.x) + (rand() - 0.5) * 0.5 * (1 - 0.5 * f); b.vx = Math.cos(a) * power; b.vy = Math.sin(a) * power; b.vz = vz;
  }

  function keeper(p) {                                // one save attempt per shot
    const b = s.ball, sh = s.shot; sh.live = false;
    const speed = Math.hypot(b.vx, b.vy), ps = clamp(1.19 - speed / 40 + 0.12 * F(p.e.kee), 0.3, 0.95);
    if (rand() >= ps) { p.cool = 1.5; return; }       // beaten
    if (sh.onT) { s.stats.saves[p.team]++; P(p).sv++; log("save", p.team, p.num, p.name); }
    s.lastTouch = p.id; s.lastTeam = p.team; s.pending = null; s.offs = null;
    if (rand() < 0.6) { b.vx = b.vy = b.vz = 0; b.z = 0; b.x = p.x; b.y = p.y; s.held = { id: p.id, t: 1.4 }; }
    else { b.vx = b.vx * (rand() < 0.5 ? -0.3 : 0.35); b.vy = (rand() < 0.5 ? -1 : 1) * (9 + rand() * 6); b.vz = 2 + rand() * 3; p.cool = 0.8; }   // parry back into play or behind
  }

  function step() {
    if (s.phase === "full") return;
    while (si < script.length && script[si].tick <= s.tick) { s.inputs.push(script[si]); apply(script[si++]); }
    if (s.tick % 5 === 0) { s.line = [0, 1].map(t => { const d = right(t) ? 1 : -1, xs = on(1 - t).map(o => o.x * d).sort((a, c) => c - a); return xs.length > 1 ? xs[1] * d : null; }); }
    const b = s.ball, dead = s.phase === "dead";
    if (dead) s.restart.timer -= DT;
    const chaser = [null, null], cd = [1e9, 1e9], second = [null, null], sd = [1e9, 1e9], aerial = [];
    if (!dead) for (const p of players) { if (p.off || p.role === "GK" || (s.pending && s.pending.from === p.id)) continue; const d = dist(p, b), t = p.team;
      if (d < cd[t]) { sd[t] = cd[t]; second[t] = chaser[t]; cd[t] = d; chaser[t] = p; } else if (d < sd[t]) { sd[t] = d; second[t] = p; } }
    for (const t of [0, 1]) { const c = s.teams[t];                                // the computer manager freshens tired legs
      if (c.ai && s.half === 2 && s.time > 60 * 60 && s.tick % 6000 === 0 && c.subsLeft > 2 && !c.queue.length) {
        const tired = on(t).filter(p => p.role !== "GK").sort((a, e) => a.stam - e.stam)[0], bi = c.bench.findIndex(x => !x.used && x.role !== "GK");
        if (tired && bi >= 0) c.queue.push({ out: tired.id, bench: bi }); } }
    for (const p of players) {
      if (p.off) continue; if (p.cool > 0) p.cool -= DT;
      { const c = s.teams[p.team], sp = p.pace0 ? Math.hypot(p.vx, p.vy) / p.pace0 : 0;
        p.stam = Math.max(0.2, p.stam - (0.00004 + 0.0001 * sp * (c.press === 2 ? 1.7 : c.press === 0 ? 0.8 : 1)) * (1 - 0.3 * F(p.e.sta)) * WX[1] * DT); p.pace = p.pace0 * (0.72 + 0.28 * p.stam); }
      const pressing = p === chaser[p.team] || (p === second[p.team] && s.teams[p.team].press === 2 && s.lastTeam !== p.team);
      let tx, ty, max = p.pace;
      const shotAtMe = !dead && p.role === "GK" && s.shot && s.shot.live && s.shot.team !== p.team;
      if (shotAtMe) { const gl = goalX(1 - p.team); tx = gl + (gl === 0 ? 1.2 : -1.2); ty = s.shot.yg; max *= 1.25; }
      else if (!dead && s.owner && s.owner.id === p.id) {                        // carry the ball: wingers down the line, forwards at goal, defenders step out
        const dd = right(p.team) ? 1 : -1, g1 = group(p.role), toGoal = Math.abs(goalX(p.team) - p.x);
        tx = p.x + dd * 9; ty = WIDE.test(p.role) && toGoal > 24 ? p.y + ((p.y < CY ? 6 : H - 6) - p.y) * 0.4 : p.y + (CY - p.y) * (g1 === "ATT" ? (WIDE.test(p.role) ? 0.5 : 0.22) : g1 === "MID" ? 0.3 : 0.15);
        max *= g1 === "DEF" ? 0.6 : 0.74 + 0.02 * (p.e.dri - 10); }
      else if (!dead && !s.held && (pressing || (s.pending && s.pending.to === p.id && !s.owner) || (p.role === "GK" && dist(p, b) < 12))) { tx = b.x + b.vx * 0.25; ty = b.y + b.vy * 0.25; }
      else { const t = target(p); tx = t.x; ty = t.y; max *= dead ? 0.85 : s.lastTeam === 1 - p.team ? 0.92 : 0.72; }
      const dx = tx - p.x, dy = ty - p.y, d = Math.hypot(dx, dy) || 1e-9, want = Math.min(max, d * 2.2);
      p.vx += (dx / d * want - p.vx) * 5 * DT; p.vy += (dy / d * want - p.vy) * 5 * DT;
      p.x = clamp(p.x + p.vx * DT, 0.3, W - 0.3); p.y = clamp(p.y + p.vy * DT, 0.3, H - 0.3);
      if (dead || s.held) continue;
      if (shotAtMe) { if (dist(p, b) < 1.9 && b.z < 2.4) keeper(p); continue; }
      if (s.owner) { const pl = players[s.owner.id]; if (p.team !== pl.team && p.cool <= 0 && dist(p, pl) < 1.1) tackle(p); }
      else if (p.cool <= 0 && b.z < 0.6 && dist(p, b) < (s.pending && s.pending.to === p.id ? 1.4 : 0.9)) receive(p);
      else if (p.cool <= 0 && p.role !== "GK" && b.z >= 1.4 && b.z < 2.7 && b.vz < 0 && dist(p, b) < 1.1) aerial.push(p);
      if (s.phase === "dead") break;
    }
    if (aerial.length && s.phase === "play" && !s.owner && !s.held) header(aerial);
    // referee follows play from a diagonal
    { const r = s.ref, tx = clamp(b.x - 7, 4, W - 4), ty = clamp(b.y + (b.y > CY ? -9 : 9), 4, H - 4);
      const dx = tx - r.x, dy = ty - r.y, d = Math.hypot(dx, dy) || 1e-9, v = Math.min(6.5, d * 1.5); r.x += dx / d * v * DT; r.y += dy / d * v * DT; }

    if (s.phase === "dead") {                         // take the restart when ready
      const rs = s.restart, t = players[rs.taker];
      if (rs.timer <= 0 && (dist(t, b) < 1.2 || rs.timer < -6)) {
        if (rs.timer < -6) { t.x = b.x; t.y = b.y; }
        if (rs.type === "kickoff") for (const p of players) { if (p.off || p === t) continue; const tg = target(p); if (dist(p, tg) > 3) { p.x = tg.x; p.y = tg.y; p.vx = p.vy = 0; } }
        s.phase = "play"; kick(t, rs.type); s.restart = null;
      }
    } else if (s.held) {                              // keeper holds, then distributes
      const g = players[s.held.id]; b.x = g.x; b.y = g.y; s.held.t -= DT;
      if (s.held.t <= 0) { s.held = null; kick(g, "goalkick"); }
    } else if (s.owner) {                             // ball at the feet
      const o = players[s.owner.id]; s.stats.poss[o.team]++;
      b.x = clamp(o.x + (right(o.team) ? 0.5 : -0.5), 0.1, W - 0.1); b.y = o.y; b.z = 0; b.vx = o.vx; b.vy = o.vy; b.vz = 0;
      s.owner.t -= DT;
      if (s.tick % 5 === 0 && o.role !== "GK" && o.role !== "ST" && group(o.role) !== "DEF") {      // a chance opens up while carrying: take it
        const gx = goalX(o.team), dG = Math.hypot(gx - o.x, CY - o.y);
        if (dG < 26) { let pr = 1e9; for (const q of on(1 - o.team)) pr = Math.min(pr, dist(q, o));
          const xg = xgOf(o.x, o.y, o.team) * (1 + 0.5 * F(o.e.sho)) * (pr < 1.2 ? 0.6 : pr < 2.2 ? 0.85 : 1), g = group(o.role);
          const want = (o.role === "ST" ? 0.06 : g === "ATT" ? 0.068 : 0.072) - s.teams[o.team].mentality * 0.008;
          if (xg > want && pr > 1.0) { s.forceShot = true; s.owner.t = 0; } } }
      if (s.owner.t <= 0) { s.owner = null; kick(o); }
    } else {
      if (s.pending && s.pending.team >= 0) s.stats.poss[s.pending.team]++;   // a pass in flight still belongs to the passer's side; loose balls count for nobody
      b.vz -= 9.81 * DT; b.z += b.vz * DT;
      if (b.z < 0) { b.z = 0; b.vz = Math.abs(b.vz) > 1.2 ? -b.vz * 0.55 : 0; }
      const k = Math.max(0, 1 - (b.z > 0.02 ? 0.25 : 1.15 * WX[0]) * DT); b.vx *= k; b.vy *= k;
      b.x += b.vx * DT; b.y += b.vy * DT;
      if (b.x < 0 || b.x > W) {
        const left = b.x < 0, attackers = goalX(0) === (left ? 0 : W) ? 0 : 1;      // team attacking this goal line
        if (Math.abs(b.y - CY) < PITCH.goal / 2 && b.z < 2.44) {
          s.score[attackers]++; const scorer = players[s.lastTouch], own = scorer && scorer.team !== attackers;
          log(own ? "owngoal" : "goal", attackers, scorer ? scorer.num : 0, scorer ? scorer.name : "");
          if (scorer && !own) { P(scorer).g++; const as = s.assist; if (as && as.team === attackers && as.id !== scorer.id && s.time - as.t < 15) { const ap = players[as.id]; P(ap).a++; s.events[s.events.length - 1].assist = ap.name; } }
          s.assist = null;
          if (s.shot && s.shot.team === attackers && !s.shot.onT) s.stats.onTarget[attackers]++;
          s.stop[s.half - 1] += 30; setRestart("kickoff", 1 - attackers, W / 2, CY, 6);
        } else if ((s.lastTeam === attackers || s.lastTeam < 0) && !(s.lastTeam === attackers && (players.some(q => !q.off && q.team !== attackers && dist(q, b) < 7) || s.events.some(ev => (ev.type === "save" || ev.type === "shot") && s.time - ev.t < 4)) && rand() < 0.7)) setRestart("goalkick", 1 - attackers, left ? 5.5 : W - 5.5, CY + (b.y > CY ? 5 : -5), 3.5);
        else { s.stats.corners[attackers]++; setRestart("corner", attackers, left ? 0.4 : W - 0.4, b.y > CY ? H - 0.4 : 0.4, 4); }
      } else if (b.y < 0 || b.y > H) setRestart("throw", s.lastTeam < 0 ? 0 : 1 - s.lastTeam, b.x, b.y < 0 ? 0.2 : H - 0.2, 2.5);
    }
    s.tick++; s.time += DT;
    const end = HALF * s.half + Math.min(360, 60 + s.stop[s.half - 1]);
    if (s.time >= end && !(s.shot && s.shot.live)) {
      if (s.half === 1) { log("half", -1, 0); s.half = 2; s.time = HALF; s.lastTeam = -1; setRestart("kickoff", 1, W / 2, CY, 2);
        for (const p of players) if (!p.off) { const t = target(p); p.x = t.x; p.y = t.y; p.vx = p.vy = 0; } }
      else { log("full", -1, 0); s.phase = "full"; s.restart = null; }
    }
  }
}
// Deterministic maths. Browsers may round Math.sin, cos, atan2 and exp differently in the last digit (the standard allows it),
// and one digit early in a match changes everything after it. These use only + - * / and sqrt, which every engine rounds the same way.
const DM = (() => { const M = Math, PIO2H = 1.5707963267341256, PIO2M = 6.077100506506192e-11, PIO2L = 2.0222662487959506e-21, LN2H = 0.6931471803691238, LN2L = 1.9082149292705877e-10;
  const P2 = new Float64Array(2100); { let v = 1; for (let k = 0; k <= 1023; k++) { P2[1050 + k] = v; v *= 2; } v = 1; for (let k = 0; k <= 1040; k++) { P2[1050 - k] = v; v *= 0.5; } }   // exact powers of two
  const S3 = -1 / 6, S5 = 1 / 120, S7 = -1 / 5040, S9 = 1 / 362880, S11 = -1 / 39916800, S13 = 1 / 6227020800, S15 = -1 / 1307674368000, S17 = 1 / 355687428096000;
  const C2 = -0.5, C4 = 1 / 24, C6 = -1 / 720, C8 = 1 / 40320, C10 = -1 / 3628800, C12 = 1 / 479001600, C14 = -1 / 87178291200, C16 = 1 / 20922789888000;
  const sinP = r => { const z = r * r; return r + r * z * (S3 + z * (S5 + z * (S7 + z * (S9 + z * (S11 + z * (S13 + z * (S15 + z * S17))))))); };
  const cosP = r => { const z = r * r; return 1 + z * (C2 + z * (C4 + z * (C6 + z * (C8 + z * (C10 + z * (C12 + z * (C14 + z * C16))))))); };
  const sin = x => { if (!(x - x === 0)) return NaN; const k = M.round(x / 1.5707963267948966), r = ((x - k * PIO2H) - k * PIO2M) - k * PIO2L, q = k & 3; return q === 0 ? sinP(r) : q === 1 ? cosP(r) : q === 2 ? -sinP(r) : -cosP(r); };
  const cos = x => { if (!(x - x === 0)) return NaN; const k = M.round(x / 1.5707963267948966), r = ((x - k * PIO2H) - k * PIO2M) - k * PIO2L, q = k & 3; return q === 0 ? cosP(r) : q === 1 ? -sinP(r) : q === 2 ? -cosP(r) : sinP(r); };
  const E2 = 1 / 2, E3 = 1 / 6, E4 = 1 / 24, E5 = 1 / 120, E6 = 1 / 720, E7 = 1 / 5040, E8 = 1 / 40320, E9 = 1 / 362880, E10 = 1 / 3628800, E11 = 1 / 39916800, E12 = 1 / 479001600, E13 = 1 / 6227020800;
  const exp = x => { if (x !== x) return NaN; if (x > 709.7) return Infinity; if (x < -708) return 0; const k = M.round(x / 0.6931471805599453), r = (x - k * LN2H) - k * LN2L;
    return (1 + r * (1 + r * (E2 + r * (E3 + r * (E4 + r * (E5 + r * (E6 + r * (E7 + r * (E8 + r * (E9 + r * (E10 + r * (E11 + r * (E12 + r * E13))))))))))))) * P2[1050 + k]; };
  const A1 = -1 / 3, A2 = 1 / 5, A3 = -1 / 7, A4 = 1 / 9, A5 = -1 / 11, A6 = 1 / 13, A7 = -1 / 15, A8 = 1 / 17, A9 = -1 / 19, A10 = 1 / 21, A11 = -1 / 23, A12 = 1 / 25;
  const atanS = z => { z = z / (1 + M.sqrt(1 + z * z)); z = z / (1 + M.sqrt(1 + z * z)); const w = z * z;   // two halvings: |z| <= tan(pi/16)
    return 4 * (z + z * w * (A1 + w * (A2 + w * (A3 + w * (A4 + w * (A5 + w * (A6 + w * (A7 + w * (A8 + w * (A9 + w * (A10 + w * (A11 + w * A12)))))))))))); };
  const atan = z => z !== z ? NaN : z > 1 ? 1.5707963267948966 - atanS(1 / z) : z < -1 ? -1.5707963267948966 - atanS(1 / z) : atanS(z);
  const atan2 = (y, x) => { if (y !== y || x !== x) return NaN; if (x > 0) return atan(y / x); if (x < 0) return y >= 0 ? atan(y / x) + 3.141592653589793 : atan(y / x) - 3.141592653589793; return y > 0 ? 1.5707963267948966 : y < 0 ? -1.5707963267948966 : 0; };
  return { sin, cos, exp, atan2, sqrt: M.sqrt, abs: M.abs, max: M.max, min: M.min, round: M.round, floor: M.floor, ceil: M.ceil, imul: M.imul, sign: M.sign, trunc: M.trunc, PI: M.PI }; })();
// engine 7: touchline shouts (response by score: lead 2+, lead 1, level, behind 1, behind 2+) and one-tap tweaks
const SHOUT7 = { encourage: [0, .5, .5, .5, .5], demand: [-.5, 0, .5, .5, .5], calm: [.5, .5, 0, -.5, -.5], focus: [.5, .5, .5, 0, -.5], praise: [1, .5, 0, -.5, -1], getstuck: [-.5, 0, .5, .5, .5] };   // lead 2+, lead 1, level, behind 1, behind 2+
const DUG7 = { swap: "they have switched their wingers' flanks", gkup: "their keeper is coming up for everything", urgent: "they are going for it: more urgency", long: "they are going longer with their passing", wide: "they are trying to stretch us down the flanks", ease: "they have eased off the press" };
// One-tap quick tweaks (client bundles of existing tactic inputs, so no engine change and every recorded match replays as before)
const QUICK = { higher: { name: "Push higher", hint: "High line, press up", set: { line: 2, press: 2 } }, deeper: { name: "Drop deeper", hint: "Low block, sit off", set: { line: 0, press: 0 } }, direct: { name: "More direct", hint: "Long and fast", set: { passing: 2, tempo: 2 } }, keep: { name: "Keep the ball", hint: "Short and patient", set: { passing: 0, tempo: 0 } } };
const SHOUTS = { encourage: "Encourage", demand: "Demand more", calm: "Calm down", focus: "Focus", praise: "Praise", getstuck: "Get stuck in" }, TWEAKS = { urgent: "More urgency", long: "Longer passing", wide: "Exploit the width", ease: "Ease off the press", swap: "Swap wingers' flanks", gkup: "Keeper joins attack" };
// FM-style player attributes (docs/ratings.md): 1-20 attributes in five groups, CA/PA 1-200, a FIFA-style overall 1-100 and card face stats.
// Pure and deterministic: the same seed gives the same player on every device and on the server. Engine 13 reads them through FMA.engine().
const FMA = (() => {
  const G = { tech: ["cor", "cro", "dri", "fin", "fir", "fre", "hea", "lon", "lth", "mar", "pas", "pen", "tck", "tec"], ment: ["agg", "ant", "bra", "cmp", "cnt", "dec", "det", "fla", "ldr", "otb", "pos", "tea", "vis", "wor"],
    phys: ["acc", "agi", "bal", "jum", "nat", "pac", "sta", "str"], gk: ["aer", "cmd", "com", "ecc", "han", "kic", "one", "ref", "tro", "pun", "thr"], hid: ["cons", "imp", "inj", "ver", "pro", "amb", "prs", "tem"] };
  const NAMES = { cor: "Corners", cro: "Crossing", dri: "Dribbling", fin: "Finishing", fir: "First Touch", fre: "Free Kick Taking", hea: "Heading", lon: "Long Shots", lth: "Long Throws", mar: "Marking", pas: "Passing", pen: "Penalty Taking", tck: "Tackling", tec: "Technique",
    agg: "Aggression", ant: "Anticipation", bra: "Bravery", cmp: "Composure", cnt: "Concentration", dec: "Decisions", det: "Determination", fla: "Flair", ldr: "Leadership", otb: "Off the Ball", pos: "Positioning", tea: "Teamwork", vis: "Vision", wor: "Work Rate",
    acc: "Acceleration", agi: "Agility", bal: "Balance", jum: "Jumping Reach", nat: "Natural Fitness", pac: "Pace", sta: "Stamina", str: "Strength",
    aer: "Aerial Reach", cmd: "Command of Area", com: "Communication", ecc: "Eccentricity", han: "Handling", kic: "Kicking", one: "One on Ones", ref: "Reflexes", tro: "Rushing Out", pun: "Punching (Tendency)", thr: "Throwing",
    cons: "Consistency", imp: "Important Matches", inj: "Injury Proneness", ver: "Versatility", pro: "Professionalism", amb: "Ambition", prs: "Pressure", tem: "Temperament" };
  const OUT = G.tech.concat(G.ment, G.phys), KEEP = G.gk.concat(["pas", "fir", "dec", "cmp", "cnt", "pos", "ant", "agi", "acc", "jum", "bra"]);
  // position families, and the game's position codes that belong to each
  const POS = { GK: "GK", CB: "CB", LB: "FB", RB: "FB", LWB: "FB", RWB: "FB", DM: "DM", CDM: "DM", CM: "CM", AM: "AM", CAM: "AM", LM: "W", RM: "W", LW: "W", RW: "W", ST: "ST", CF: "ST" };
  const fam = pos => POS[String(pos || "").toUpperCase()] || "CM";
  // roles: k = key attributes (the player's highest), s = secondary (above his average); weights per family for the overall (sum 1)
  const ROLES = {
    GK: [{ n: "Goalkeeper", k: ["ref", "han", "one", "aer", "cmd"], s: ["pos", "cnt", "com", "kic", "agi", "thr"] }, { n: "Sweeper keeper", k: ["ref", "one", "tro", "kic", "ant"], s: ["han", "cmp", "pas", "acc", "com", "thr"] }],
    CB: [{ n: "Central defender", k: ["mar", "tck", "hea", "pos", "jum"], s: ["str", "bra", "cnt", "ant", "dec"] }, { n: "Ball-playing defender", k: ["pas", "cmp", "mar", "tck", "pos"], s: ["hea", "jum", "vis", "fir", "dec", "cnt"] },
      { n: "Stopper", k: ["tck", "hea", "str", "bra", "agg"], s: ["mar", "jum", "pos", "ant"] }],
    FB: [{ n: "Full-back", k: ["tck", "mar", "pos", "sta", "ant"], s: ["cro", "cnt", "pac", "wor", "tea"] }, { n: "Wing-back", k: ["cro", "sta", "acc", "pac", "wor"], s: ["dri", "tck", "otb", "tea", "mar"] },
      { n: "Inverted wing-back", k: ["pas", "fir", "dec", "tec", "sta"], s: ["tck", "cmp", "vis", "pos", "wor"] }],
    DM: [{ n: "Anchor", k: ["pos", "tck", "mar", "ant", "cnt"], s: ["dec", "tea", "str", "pas", "cmp"] }, { n: "Deep-lying playmaker", k: ["pas", "vis", "cmp", "dec", "fir"], s: ["tec", "pos", "tea", "ant"] },
      { n: "Ball-winning midfielder", k: ["tck", "agg", "wor", "sta", "ant"], s: ["bra", "tea", "pos", "str"] }],
    CM: [{ n: "Box-to-box", k: ["sta", "wor", "pas", "tck", "otb"], s: ["dec", "tea", "nat", "lon", "fir"] }, { n: "Mezzala", k: ["dri", "pas", "tec", "otb", "vis"], s: ["dec", "fir", "acc", "lon", "wor"] },
      { n: "Central midfielder", k: ["pas", "dec", "fir", "tea", "tec"], s: ["tck", "vis", "cmp", "wor", "sta"] }],
    AM: [{ n: "Advanced playmaker", k: ["pas", "vis", "tec", "fir", "dec"], s: ["cmp", "otb", "fla", "dri", "agi"] }, { n: "Shadow striker", k: ["fin", "otb", "cmp", "ant", "fir"], s: ["dri", "acc", "dec", "tec", "wor"] },
      { n: "Attacking midfielder", k: ["fir", "dri", "pas", "lon", "fla"], s: ["tec", "vis", "otb", "dec", "agi"] }],
    W: [{ n: "Winger", k: ["cro", "dri", "pac", "acc", "tec"], s: ["agi", "fir", "otb", "fla", "wor"] }, { n: "Inside forward", k: ["dri", "fin", "acc", "otb", "cmp"], s: ["fir", "tec", "pac", "agi", "ant"] },
      { n: "Wide playmaker", k: ["pas", "vis", "fir", "tec", "dri"], s: ["dec", "cmp", "cro", "otb"] }],
    ST: [{ n: "Poacher", k: ["fin", "otb", "ant", "cmp", "acc"], s: ["fir", "hea", "pac", "dec"] }, { n: "Target man", k: ["hea", "str", "jum", "fin", "bra"], s: ["cmp", "otb", "fir", "bal", "tea"] },
      { n: "Advanced forward", k: ["fin", "pac", "acc", "otb", "dri"], s: ["fir", "cmp", "tec", "ant", "wor"] }, { n: "Complete forward", k: ["fin", "fir", "tec", "cmp", "hea"], s: ["dri", "pas", "otb", "str", "vis", "dec"] }] };
  const W = { GK: { ref: .2, han: .14, one: .12, aer: .1, cmd: .1, pos: .08, com: .06, kic: .06, cnt: .05, agi: .05, thr: .04 },
    CB: { mar: .17, tck: .17, hea: .13, pos: .15, jum: .09, str: .09, ant: .07, cnt: .05, pac: .04, pas: .04 },
    FB: { tck: .13, mar: .1, pos: .1, pac: .11, acc: .08, sta: .1, cro: .1, wor: .07, ant: .06, dri: .05, pas: .05, tea: .05 },
    DM: { tck: .15, pos: .14, pas: .13, ant: .1, mar: .09, dec: .09, cnt: .07, sta: .07, fir: .06, str: .05, tea: .05 },
    CM: { pas: .18, dec: .1, fir: .1, sta: .1, wor: .08, tck: .08, vis: .09, tec: .08, otb: .07, lon: .04, tea: .08 },
    AM: { pas: .15, vis: .13, fir: .12, tec: .12, dri: .12, dec: .09, otb: .09, fin: .07, lon: .05, agi: .06 },
    W: { dri: .16, pac: .14, acc: .13, cro: .12, tec: .1, fir: .08, otb: .08, fin: .07, agi: .07, pas: .05 },
    ST: { fin: .24, otb: .12, cmp: .1, acc: .1, pac: .08, fir: .09, hea: .09, ant: .07, str: .06, dri: .05 } };
  const FACE = { PAC: { pac: .55, acc: .45 }, SHO: { fin: .45, lon: .2, cmp: .2, tec: .1, pen: .05 }, PAS: { pas: .4, vis: .25, cro: .15, tec: .1, fre: .1 },
    DRI: { dri: .35, fir: .2, tec: .15, agi: .15, bal: .1, fla: .05 }, DEF: { tck: .3, mar: .3, pos: .2, ant: .1, hea: .1 }, PHY: { str: .35, sta: .3, jum: .15, bra: .1, agg: .1 } };
  const FACEGK = { DIV: { one: .4, agi: .3, ref: .3 }, HAN: { han: .8, cnt: .2 }, KIC: { kic: .7, thr: .3 }, REF: { ref: 1 }, SPD: { acc: .5, pac: .5 }, POS: { pos: .5, cmd: .3, com: .2 } };
  // the engine's eight attributes, from the FM ones (engine 13): finishing and composure for shooting, pace and acceleration for speed,
  // passing, vision and decisions for passing, positioning, anticipation and concentration with tackling and marking for defending
  const ENG = { pac: { pac: .5, acc: .5 }, sho: { fin: .55, cmp: .3, lon: .15 }, pas: { pas: .45, vis: .3, dec: .25 }, dri: { dri: .45, fir: .2, tec: .2, agi: .15 },
    tac: { tck: .3, mar: .2, pos: .2, ant: .15, cnt: .15 }, hea: { hea: .5, jum: .3, bra: .2 }, sta: { sta: .7, nat: .3 }, kee: { ref: .3, han: .2, one: .2, aer: .15, cmd: .15 } };
  const wmean = (a, w) => { let s = 0, n = 0; for (const k in w) { s += w[k] * (a[k] || 0); n += w[k]; } return n ? s / n : 0; };
  const to99 = v => clamp(Math.round(4.9 * v + 1), 1, 99);          // 20 -> 99, 10 -> 50, 1 -> 6
  const from99 = v => clamp(Math.round((v - 1) / 4.9), 1, 20);      // the inverse, per attribute (EA FC imports)
  const keysOf = pos => fam(pos) === "GK" ? KEEP : OUT;              // the attributes shown in the main panel (keepers: their own set)
  function seedOf(x) { let h = 2166136261; x = String(x); for (let i = 0; i < x.length; i++) h = Math.imul(h ^ x.charCodeAt(i), 16777619); return h >>> 0; }
  function overall(pos, a) { return to99(wmean(a, W[fam(pos)])); }
  function face(pos, a) { const F0 = fam(pos) === "GK" ? FACEGK : FACE, o = {}; for (const k in F0) o[k] = to99(wmean(a, F0[k])); return o; }
  function engine(a, pos) { const o = {}; for (const k in ENG) o[k] = Math.round(clamp(wmean(a, ENG[k]), 1, 20) * 5) / 5; if (fam(pos) !== "GK") o.kee = 3; return o; }   // outfielders keep the 3 the engine always gave them
  // age curves: pace and acceleration peak at 23-26, strength by 28, mental attributes grow until about 30
  const PHYQ = { pac: 1, acc: 1, agi: .8, bal: .4, sta: .5, nat: .3, jum: .5, str: 0 }, MENTQ = { ant: 1, cmp: 1, dec: 1, pos: 1, cnt: .8, vis: .7, ldr: 1, tea: .6, otb: .6, mar: .5, cmd: .6, com: .6 };
  function ageAdj(k, age) { if (k in PHYQ) { const q = PHYQ[k], st = k === "str" ? (age < 27 ? -(27 - age) * 0.35 : 0) : 0; return st + (age < 23 ? -(23 - age) * 0.3 * q : age > 27 ? -(age - 27) * 0.5 * q : 0); }
    if (k in MENTQ) return age < 30 ? -(30 - age) * 0.22 * MENTQ[k] : 0; return 0; }
  function roleOf(pos, i) { const R = ROLES[fam(pos)]; return R[((i % R.length) + R.length) % R.length]; }
  // a new player: seed, position, current ability (1-200), age; optional role index and potential
  function make(seed, pos, ca, age, ri, pa) {
    const r = rng(seedOf("fma:" + seed)), f = fam(pos), gk = f === "GK", role = roleOf(pos, ri == null ? Math.floor(r() * ROLES[f].length) : ri);
    age = age || 24; ca = clamp(Math.round(ca || 100), 1, 200);
    const target = (ca / 2 - 1) / 4.9, a = {}, K = new Set(role.k), S = new Set(role.s), wt = W[f], n = () => r() + r() - 1;
    for (const k of OUT.concat(G.gk)) { const isGK = G.gk.includes(k);
      let off = K.has(k) ? 2.6 + r() * 0.8 : S.has(k) ? 0.8 : wt[k] ? 0 : -2.4;
      if (isGK && !gk) off = -target + 1 + r() * 2; else if (gk && !isGK && !KEEP.includes(k)) off = -4.5;
      a[k] = target + off + n() * (K.has(k) ? 0.8 : 1.8) + ageAdj(k, age); }
    // scale to the ability: shift every attribute until the position-weighted mean hits the target
    for (let it = 0; it < 3; it++) { const d = target + 0.9 - wmean(a, wt); for (const k in a) if (gk || !G.gk.includes(k)) a[k] += d; }
    for (const k in a) a[k] = clamp(Math.round(a[k]), 1, 20);
    coherent(a, pos, role);
    for (const k of G.hid) a[k] = clamp(Math.round(10 + n() * 7), 1, 20);
    a.ca = ca; a.pa = clamp(Math.round(pa || ca + (age < 24 ? (24 - age) * (4 + r() * 9) : age < 28 ? r() * 8 : 0)), ca, 200);
    return { pos, fam: f, role: role.n, age, a, seed: String(seed) }; }
  // the rule Tiago set: key attributes are the player's highest; each is >= 2 above his average, nothing outside the role beats the best key by more than 1
  function coherent(a, pos, role) { const vis = keysOf(pos).filter(k => !role.k.includes(k)), K = role.k;
    for (let pass = 0; pass < 3; pass++) {
      const avg = keysOf(pos).reduce((s, k) => s + a[k], 0) / keysOf(pos).length;
      for (const k of K) if (a[k] < avg + 2) a[k] = clamp(Math.ceil(avg + 2), 1, 20);
      const ks = K.map(k => a[k]).sort((x, y) => y - x), cap = Math.max(1, ks[Math.min(4, ks.length - 1)] - 1);
      for (const k of vis) if (a[k] > cap) a[k] = cap; } return a; }
  function bestRole(pos, a) { const R = ROLES[fam(pos)]; let bi = 0, bv = -1e9; R.forEach((ro, i) => { const v = ro.k.reduce((s, k) => s + (a[k] || 0), 0) / ro.k.length; if (v > bv + 1e-9) { bv = v; bi = i; } }); return bi; }
  // FM attributes for a player who so far only has the engine's eight (every player in the league): the shape comes from his position and the role his
  // strengths fit, the level from his eight attributes, so FMA.engine() gives his eight back (to rounding). Training moves the eight; this follows.
  const FEED = (() => { const o = {}; for (const e in ENG) for (const k in ENG[e]) (o[k] = o[k] || []).push(e); return o; })();
  function ofPlayer(p) { const pos = p.pos || p.role || "CM", f = fam(pos), e = p.a || {}, ovr8 = Sim0overall(pos, e);
    const fit = {}; for (const k of OUT.concat(G.gk)) { const L = FEED[k]; fit[k] = L ? L.reduce((s, x) => s + (e[x] || 10), 0) / L.length : ovr8; }
    const R99 = v => clamp(Math.round(10 + v * 5), 1, 99), ri = bestRole(pos, fit), ca = clamp(2 * R99(ovr8), 1, 200);   // CA = 2 x the 1-99 rating, as FM imports read it
    const P = make(p.id != null ? "p" + p.id : p.name || "x", pos, ca, p.age || 24, ri, p.pot ? clamp(2 * R99(p.pot), ca, 200) : null), a = P.a;
    for (let it = 0; it < 6; it++) { const cur = engine(a, pos); for (const x in ENG) { if (x === "kee" && f !== "GK") continue; const d = (e[x] == null ? cur[x] : e[x]) - cur[x]; if (Math.abs(d) < 0.05) continue;
      const sh = k => ENG[x][k] * (G.ment.includes(k) ? 0.3 : 1), sw = Object.keys(ENG[x]).reduce((t, k) => t + ENG[x][k] * sh(k), 0), tw = Object.keys(ENG[x]).reduce((t, k) => t + ENG[x][k], 0);
      for (const k in ENG[x]) a[k] = clamp(a[k] + d * sh(k) * tw / sw, 1, 20); } }   // mental attributes feed several of the eight, so they move least
    for (const k of OUT.concat(G.gk)) a[k] = clamp(Math.round(a[k]), 1, 20);
    const role = roleOf(pos, ri), ks = role.k.map(k => a[k]), best = Math.max(...ks); for (const k of keysOf(pos)) if (!role.k.includes(k) && a[k] > best + 1) a[k] = best + 1;   // the literal rule; finer shape is kept
    return P; }
  const Sim0overall = (pos, e) => { const g = pos === "GK" ? "GK" : /B$/.test(pos) ? "DEF" : /M$/.test(pos) ? "MID" : "ATT", w = WEIGHTS[g]; let v = 0; for (const k in w) v += w[k] * (e[k] == null ? 10 : e[k]); return v; };
  // training on the 1-20 scale: a gain spread over the attributes his sessions work, capped at 20 and at what his PA allows
  function train(P, focus, pts) { const a = P.a, ks = (ENG[focus] ? Object.keys(ENG[focus]) : ROLES[P.fam].find(r => r.n === P.role).k).filter(k => a[k] < 20);
    const room = a.pa - a.ca; if (room <= 0 || !ks.length) return P; let left = Math.min(pts, room);
    for (const k of ks) { if (left <= 0) break; a[k] = Math.min(20, a[k] + 1); left -= 1; } a.ca = Math.min(a.pa, a.ca + Math.min(pts, room)); return P; }
  // imports: an FM view row keeps its 1-20 values; an EA FC row is turned back into 1-20 per attribute
  const FMCOL = { cor: ["cor", "corners"], cro: ["cro", "crossing"], dri: ["dri", "dribbling"], fin: ["fin", "finishing"], fir: ["fir", "first touch"], fre: ["fre", "free kick taking"], hea: ["hea", "heading"], lon: ["lon", "long shots"], lth: ["l th", "lth", "long throws"],
    mar: ["mar", "marking"], pas: ["pas", "passing"], pen: ["pen", "penalty taking"], tck: ["tck", "tackling"], tec: ["tec", "technique"], agg: ["agg", "aggression"], ant: ["ant", "anticipation"], bra: ["bra", "bravery"], cmp: ["cmp", "composure"],
    cnt: ["cnt", "concentration"], dec: ["dec", "decisions"], det: ["det", "determination"], fla: ["fla", "flair"], ldr: ["ldr", "leadership"], otb: ["otb", "off the ball"], pos: ["pos", "positioning"], tea: ["tea", "teamwork"], vis: ["vis", "vision"],
    wor: ["wor", "work rate"], acc: ["acc", "acceleration"], agi: ["agi", "agility"], bal: ["bal", "balance"], jum: ["jum", "jumping reach"], nat: ["nat", "natural fitness"], pac: ["pac", "pace"], sta: ["sta", "stamina"], str: ["str", "strength"],
    aer: ["aer", "aerial reach"], cmd: ["cmd", "command of area"], com: ["com", "communication"], ecc: ["ecc", "eccentricity"], han: ["han", "handling"], kic: ["kic", "kicking"], one: ["1v1", "one on ones"], ref: ["ref", "reflexes"], tro: ["tro", "rushing out", "rushing out (tendency)"],
    pun: ["pun", "punching (tendency)", "punching"], thr: ["thr", "throwing"], ca: ["ca", "current ability"], pa: ["pa", "potential ability"] };
  const EACOL = { cor: ["skill_curve"], cro: ["attacking_crossing"], dri: ["skill_dribbling"], fin: ["attacking_finishing"], fir: ["skill_ball_control"], fre: ["skill_fk_accuracy"], hea: ["attacking_heading_accuracy"], lon: ["power_long_shots"],
    lth: ["power_strength"], mar: ["defending_marking_awareness", "defending_marking"], pas: ["attacking_short_passing"], pen: ["mentality_penalties"], tck: ["defending_standing_tackle"], tec: ["skill_ball_control"], agg: ["mentality_aggression"],
    ant: ["mentality_interceptions"], bra: ["mentality_aggression"], cmp: ["mentality_composure"], cnt: ["defending_marking_awareness", "defending_marking"], dec: ["mentality_vision"], det: ["mentality_composure"], fla: ["skill_moves", "skill_curve"],
    ldr: ["mentality_composure"], otb: ["mentality_positioning"], pos: ["mentality_interceptions"], tea: ["attacking_short_passing"], vis: ["mentality_vision"], wor: ["power_stamina"], acc: ["movement_acceleration"], agi: ["movement_agility"],
    bal: ["movement_balance"], jum: ["power_jumping"], nat: ["power_stamina"], pac: ["movement_sprint_speed"], sta: ["power_stamina"], str: ["power_strength"], aer: ["goalkeeping_diving"], cmd: ["goalkeeping_positioning"], com: ["goalkeeping_positioning"],
    ecc: ["goalkeeping_speed"], han: ["goalkeeping_handling"], kic: ["goalkeeping_kicking"], one: ["goalkeeping_diving"], ref: ["goalkeeping_reflexes"], tro: ["goalkeeping_speed"], pun: ["goalkeeping_handling"], thr: ["goalkeeping_kicking"] };
  function fromRow(get, ea) { const a = {}; let n = 0; const T = ea ? EACOL : FMCOL;
    for (const k in T) { const raw = get(...T[k]); const v = raw == null || raw === "" ? NaN : parseFloat(String(raw).replace(",", ".").replace(/[^\d.\-]/g, "")); if (!Number.isFinite(v)) continue;
      a[k] = k === "ca" || k === "pa" ? clamp(Math.round(v), 1, 200) : ea ? from99(v) : clamp(Math.round(v), 1, 20); n++; }
    return n >= 8 ? a : null; }
  // What a player tries to do, from the shape of his own attributes against what is usual for his position: each number runs from -1 to 1 (0 = like most men there).
  // Engine 20 plays by it and the player page shows it, so what is written about him is what he does.
  const ST = { take: { dri: .4, pac: .2, acc: .2, fla: .1, agi: .1 }, hold: { str: .35, bal: .15, fir: .2, hea: .1, tea: .1, bra: .1 }, run: { otb: .3, pac: .35, acc: .25, ant: .1 }, create: { vis: .4, pas: .3, tec: .2, fla: .1 }, press: { wor: .3, agg: .25, sta: .25, tck: .2 },
      shoot: { lon: .4, fin: .3, cmp: .2, fla: .1 }, cross: { cro: .7, tec: .1, pac: .2 }, inside: { fin: .5, cmp: .3, dri: .2 }, up: { otb: .25, sta: .3, wor: .15, acc: .15, cro: .15 }, build: { pas: .35, cmp: .35, fir: .15, vis: .15 }, air: { hea: .4, jum: .35, str: .25 }, sweep: { tro: .5, acc: .2, ecc: .15, ant: .15 }, feet: { kic: .5, pas: .3, thr: .2 } },
    USUAL = { GK: { sweep: [-0.2, 1.9], feet: [1.2, 0.9] }, CB: { take: [-0.9, 0.6], hold: [0.7, 0.8], run: [-0.7, 0.6], create: [0.2, 1.1], press: [0.4, 0.8], shoot: [-0.8, 0.6], cross: [-0.7, 0.6], inside: [-0.7, 0.9], up: [-1.4, 0.4], build: [0.8, 1.9], air: [2.6, 1.1] },
      FB: { take: [0.9, 0.9], hold: [-0.9, 0.5], run: [0.9, 1.4], create: [0.4, 1.5], press: [2, 0.6], shoot: [-1.1, 0.5], cross: [2.1, 1.2], inside: [-0.6, 0.6], up: [2, 1.1], build: [0.4, 1.6], air: [-1.5, 0.5] }, DM: { take: [-1.4, 0.6], hold: [0.6, 0.4], run: [-1.4, 0.6], create: [0.6, 1.7], press: [1.6, 1.9], shoot: [-0.6, 0.6], cross: [-1.1, 0.6], inside: [-0.4, 0.8], up: [-0.2, 0.9], build: [1.5, 1.8], air: [-0.7, 0.5] },
      CM: { take: [-0.4, 1.4], hold: [-0.3, 0.6], run: [-0.2, 0.9], create: [2.7, 0.8], press: [1.7, 1.1], shoot: [0.2, 0.4], cross: [-0.7, 0.7], inside: [-0.6, 0.7], up: [1.5, 0.8], build: [1.9, 0.8], air: [-1.3, 0.5] }, AM: { take: [0.8, 0.8], hold: [-0.3, 0.4], run: [-0.2, 1], create: [2.5, 1.3], press: [-0.8, 0.5], shoot: [2, 0.6], cross: [-0.7, 0.7], inside: [2, 1.2], up: [-0.1, 0.7], build: [2.4, 0.7], air: [-1.4, 0.5] },
      W: { take: [2.8, 0.8], hold: [-0.7, 0.4], run: [1.9, 1.1], create: [1.5, 1.6], press: [-0.8, 0.6], shoot: [0.6, 0.9], cross: [2.5, 1.4], inside: [2.4, 1.4], up: [0.9, 0.7], build: [1.6, 1.4], air: [-1.3, 0.4] }, ST: { take: [1.3, 1.2], hold: [1.1, 1.1], run: [1.9, 1.4], create: [-0.3, 1.3], press: [-0.9, 0.6], shoot: [1.3, 0.5], cross: [-0.3, 0.7], inside: [3.3, 0.5], up: [0.4, 0.8], build: [0.9, 1.1], air: [1.5, 1.6] } };
  function style(pos, a) { const f = fam(pos), U = USUAL[f], ks = keysOf(pos), v = k => a[k] == null ? 10 : a[k], m = ks.reduce((s, k) => s + v(k), 0) / ks.length, o = {};
    for (const k in U) { let s = 0; for (const q in ST[k]) s += ST[k][q] * v(q); o[k] = clamp((s - m - U[k][0]) / (1.5 * Math.max(0.8, U[k][1])), -1, 1); } return o; }
  // the same in words, strongest first: [key, name, what you will see]
  const SAY = { GK: { sweep: [["Sweeper keeper", "Leaves his box to clear balls played behind the defence"], ["Stays on his line", "Rarely leaves his goal, whatever is behind the defence"]], feet: [["Good feet", "Starts attacks with his passing"], ["Plain distribution", "Better with his hands than his feet"]] },
    CB: { build: [["Plays out from the back", "Carries the ball forward and looks for the pass through midfield"], ["Clears his lines", "Keeps it simple on the ball"]], press: [["Front-foot defender", "Steps out to win the ball early"], ["Holds the line", "Lets others go to the ball and covers"]], air: [["Strong in the air", "Wins his headers in both boxes"], ["Weak in the air", "Can be beaten by high balls"]] },
    FB: { up: [["Overlaps", "Joins every attack and leaves space behind him"], ["Stays home", "Defends first and rarely goes past halfway"]], take: [["Runs with the ball", "Carries it up the wing past his man"], null], cross: [["Crosser", "Looks for the box from wide"], null], press: [["Tight on his winger", "Closes his man down early"], null] },
    DM: { press: [["Ball winner", "Hunts the ball and tackles hard"], ["Reads the game", "Holds his place in front of the defence"]], create: [["Deep playmaker", "The team plays through him, with long passes to both sides"], ["Short passer", "Wins it and gives it to the nearest shirt"]] },
    CM: { up: [["Box to box", "Arrives in the penalty area and still gets back"], ["Sits in midfield", "Holds his place and keeps the shape"]], create: [["Playmaker", "Looks for the pass that opens a defence"], ["Safe passer", "Keeps the ball moving, takes few risks"]], take: [["Carries the ball", "Drives at midfields with the ball at his feet"], null], press: [["Ball winner", "Hunts the ball and tackles hard"], null] },
    AM: { create: [["Playmaker", "Looks for the pass that opens a defence"], ["Direct", "Plays the simple ball and runs"]], inside: [["Second striker", "Runs into the box and finishes"], null], take: [["Dribbler", "Runs at defenders"], null], shoot: [["Shoots on sight", "Tries his luck from outside the box"], null] },
    W: { take: [["Dribbler", "Runs at his full-back again and again"], ["Passes and moves", "Gives it early instead of taking men on"]], cross: [["Hugs the touchline", "Goes outside and crosses"], null], inside: [["Cuts inside", "Comes in from the wing to shoot"], null], create: [["Wide playmaker", "Comes in to find the final pass"], null], run: [["Runs in behind", "Goes past the last defender without the ball"], null] },
    ST: { hold: [["Holds the ball up", "Takes it with his back to goal and brings others in"], ["Not a target man", "Gives you little with his back to goal"]], run: [["Runs in behind", "Plays on the last man's shoulder and goes"], ["Comes to the ball", "Prefers it to feet"]], take: [["Dribbler", "Runs at defenders"], null], air: [["Strong in the air", "A real target for crosses"], null], create: [["Drops deep", "Comes short to link the play"], null] } };
  function styleText(pos, a) { const S = style(pos, a), T = SAY[fam(pos)], L = []; for (const k in T) { const v = S[k], q = v > 0.35 ? T[k][0] : v < -0.5 ? T[k][1] : null; if (q) L.push({ k, v, name: q[0], text: q[1] }); } return L.sort((x, y) => Math.abs(y.v) - Math.abs(x.v)).slice(0, 3); }
  return { style, styleText, G, NAMES, ROLES, W, FACE, FACEGK, ENG, fam, to99, from99, keysOf, overall, face, engine, make, coherent, ofPlayer, train, fromRow, roleOf, seedOf };
})();
// Engine 16: what each on-pitch action reads, as weighted FM attributes (1-20). Every visible attribute feeds at least one of these.
const CTX16 = { spd: { pac: 1 }, acl: { acc: .8, agi: .2 }, trn: { agi: .7, bal: .3 }, psh: { pas: .6, tec: .25, fir: .15 }, plg: { pas: .45, vis: .3, tec: .25 }, pck: { dec: .6, tea: .2, cmp: .2 }, see: { vis: .7, fla: .15, ant: .15 },
  tch: { fir: .6, tec: .25, cmp: .15 }, tko: { dri: .45, agi: .2, acc: .15, bal: .1, fla: .1 }, car: { dri: .6, tec: .2, acc: .2 }, shd: { str: .6, bal: .4 }, tkl: { tck: .6, str: .15, bra: .15, agg: .1 }, rdg: { ant: .45, pos: .35, cnt: .2 },
  mrk: { mar: .55, cnt: .25, pos: .2 }, air: { hea: .4, jum: .35, str: .15, bra: .1 }, hdr: { hea: .7, tec: .15, cmp: .15 }, crs: { cro: .75, tec: .25 }, cor: { cor: .8, tec: .2 }, fkk: { fre: .7, tec: .15, lon: .15 }, pen: { pen: .65, cmp: .35 },
  thw: { lth: 1 }, run: { otb: .6, ant: .25, acc: .15 }, wrk: { wor: .7, det: .15, tea: .15 }, blk: { bra: .5, pos: .3, ant: .2 }, agg: { agg: 1 }, cmp: { cmp: 1 }, cnt: { cnt: .7, det: .3 }, sta: { sta: 1 }, nat: { nat: 1 }, fla: { fla: 1 }, tea: { tea: 1 }, det: { det: 1 },
  fin: { fin: 1 }, lon: { lon: 1 }, tec: { tec: 1 },
  gref: { ref: .75, agi: .25 }, gone: { one: .7, ant: .15, bra: .15 }, ghan: { han: 1 }, gaer: { aer: .6, jum: .4 }, gcmd: { cmd: .8, bra: .2 }, gcom: { com: 1 }, gkic: { kic: 1 }, gthr: { thr: 1 }, gtro: { tro: .7, acc: .3 }, gpun: { pun: 1 }, gecc: { ecc: 1 }, gpos: { pos: .7, cnt: .3 } };
// the engine attribute each context replaces: its match average keeps the level engine 15 was tuned at, so only who is better at what changes
const OLD16 = { spd: "pac", acl: "pac", trn: "dri", psh: "pas", plg: "pas", pck: "pas", see: "pas", tch: "dri", tko: "dri", car: "dri", tkl: "tac", rdg: "tac", mrk: "tac", air: "hea", hdr: "hea", crs: "pas", cor: "pas", fkk: "sho", pen: "sho", run: "pac", sta: "sta", fin: "sho", lon: "sho", tec: "dri" };
const SHOT16 = { open: "Open play", counter: "Counter-attack", long: "Long ball", cross: "Cross", corner: "Corner", fk: "Direct free kick", setpiece: "Set piece", rebound: "Rebound", pen: "Penalty" };
function createMatch(seed, script, opts) {
  opts = opts || {}; if (opts.engine === 1) return createMatchV1(seed, script, opts);
  const E3 = (opts.engine || 2) >= 3; const E5 = (opts.engine || 2) >= 5, KEE = +(opts.kee5 || 0.015), PASJ = opts.pasj5 != null ? +opts.pasj5 : 0, DRI = +(opts.dri5 || 0.008), HSV = +(opts.hsv5 || 0.86), HQ = +(opts.hq5 || 0.12), DEFH = +(opts.defh5 || 3), ZR = +(opts.zr5 || 6.5), HSP = +(opts.hsp5 || 1.3), DR = +(opts.dr5 || 1.7);   // engine 5: attribute values matched to published measurements of what each is worth
  const E6 = (opts.engine || 2) >= 6, SA6 = +(opts.sa6 || 0.5), GKD6 = +(opts.gkd6 || 2.2), DV6 = +(opts.dv6 || ((opts.engine || 2) >= 8 ? 13 : 7)), RT6 = opts.rt6 != null ? +opts.rt6 : ((opts.engine || 2) >= 8 ? 0.02 : 0.05), SVM6 = opts.svm6 != null ? +opts.svm6 : ((opts.engine || 2) >= 8 ? 0.95 : 0.9), PM6 = +(opts.pm6 || 0.93), HSV6 = +(opts.hsv6 || 0.7), PRN6 = +(opts.prn6 || 1.6), PRD6 = +(opts.prd6 || 2), FQ6 = opts.fq6 != null ? +opts.fq6 : 0.1, GKU6 = opts.gku6 != null ? +opts.gku6 : 1, WIN6 = +(opts.win6 || 0.17), PBX6 = opts.pbx6 != null ? +opts.pbx6 : 0.2, PKS6 = +(opts.pks6 || 0.22), THS6 = +(opts.ths6 || 0.14), THW6 = +(opts.thw6 || 0.15), LS6 = opts.ls6 != null ? +opts.ls6 : 3, SQ6 = opts.sq6 != null ? +opts.sq6 : 1.2, CST6 = opts.cst6 != null ? +opts.cst6 : 7, CH6 = opts.ch6 != null ? +opts.ch6 : 1;   // engine 6: shots are aimed inside a post with an error in the angle; the keeper covers the angle and saves by reach and reaction time, so central chances are worth most
  const E7 = (opts.engine || 2) >= 7, EFN7 = opts.efn7 != null ? +opts.efn7 : 1.2, CB7 = opts.cb7 != null ? +opts.cb7 : 0.15, SPR7 = opts.spr7 != null ? +opts.spr7 : 0.2, PC7 = opts.pc7 != null ? +opts.pc7 : 0.3, BD7 = opts.bd7 != null ? +opts.bd7 : 0.00003, TC7 = opts.tc7 != null ? +opts.tc7 : 0.5, HSV7 = opts.hsv7 != null ? +opts.hsv7 : 0.66, REC7 = opts.rec7 != null ? +opts.rec7 : 0.000015, DEC7 = opts.dec7 != null ? +opts.dec7 : 0.9972;   // engine 7: shouts, one-tap tweaks, box runs, fatigue from repeated sprints, the dugout, tactical effectiveness
  const E8 = (opts.engine || 2) >= 8, ACC8 = opts.acc8 != null ? +opts.acc8 : 6.5, LOB8 = opts.lob8 != null ? +opts.lob8 : 0.014, SUP8 = opts.sup8 != null ? +opts.sup8 : 1, X8 = opts.x8 != null ? +opts.x8 : 31;
  const E9 = (opts.engine || 2) >= 9, K9 = (k, v) => opts[k] != null ? +opts[k] : v, RT9 = K9("rt9", 0.11), DV9 = K9("dv9", 8.2), RCH9 = K9("rch9", (opts.engine || 2) >= 23 ? 1.37 : (opts.engine || 2) >= 20 ? 1.31 : 1.15), LS9 = K9("ls9", 0.5), TH9 = K9("th9", 0.9), PN9 = K9("pn9", 1.15), RK9 = K9("rk9", 0.8), FT9 = K9("ft9", 0.65), TK9 = K9("tk9", 0.75), IC9 = K9("ic9", 1.2), HRT9 = K9("hrt9", 0.1), STB9 = K9("stb9", 0.25), PG9 = K9("pg9", 1.6), DU9 = K9("du9", 0.008), DO9 = K9("do9", 0.12), FO9 = K9("fo9", 1.6), WM9 = K9("wm9", 0.3), SN9 = K9("sn9", 1.2), SA9 = K9("sa9", 1.75), STN9 = K9("stn9", 1), BL9 = K9("bl9", 0.8), GKD9 = K9("gkd9", 3.4);
  const E14 = (opts.engine || 2) >= 14, TH14 = K9("th14", (opts.engine || 2) >= 19 ? 0.4 : 0.62), LS14 = K9("ls14", (opts.engine || 2) >= 19 ? 2.15 : 1.9), BH14 = K9("bh14", (opts.engine || 2) >= 19 ? 0.8 : 0.6), CN14 = K9("cn14", (opts.engine || 2) >= 19 ? 1.7 : 0.9), DV14 = K9("dv14", 1);   // engine 14 (19 Dec): shots, corners and so goals nearer league averages (docs/research/match-benchmarks.md): a lower bar to shoot, more efforts from range, more saves pushed behind, more deflected corners
  const E15 = (opts.engine || 2) >= 15, LS15 = K9("ls15", 1), PW15 = K9("pw15", 4), PL15 = K9("pl15", 3), DC15 = K9("dc15", 1.9), SF15 = K9("sf15", 2.5), SC15 = K9("sc15", 0.07), XGK15 = K9("xgk15", 1.3), AC15 = K9("ac15", 1), HX15 = K9("hx15", 0.9);   // engine 15 (19 Dec 2026 18:00): shooting from the FM attributes (finishing close in, long shots from range, technique, composure); a keeper's dive covers a limited distance, he shuffles first when there is time and reads a screened shot late (docs/research/eng15-results.md)
  const E19 = (opts.engine || 2) >= 19, CROWD19 = E19 ? (opts.crowd == null ? 0.7 : +opts.crowd > 1 ? 1 : +opts.crowd > 0 ? +opts.crowd : 0) : 0, HB19 = K9("hb19", 0.05) + K9("hc19", 0.6) * CROWD19, PS19 = K9("ps19", 1.5), FL19 = K9("fl19", 0.3), OS19 = K9("os19", 0.03), OD19 = K9("od19", 1.7), OF19 = K9("of19", 0.05), OR19 = K9("or19", 0.7), BX19 = K9("bx19", 0.13), RB19 = K9("rb19", (opts.engine || 2) >= 20 ? 1 : 2), TB19 = K9("tb19", (opts.engine || 2) >= 20 ? 0.012 : 0.03), BK19 = K9("bk19", 2), SP19 = K9("sp19", (opts.engine || 2) >= 20 ? 1.4 : 2.3), NT19 = K9("nt19", 0.12), BL19 = K9("bl19", 1), PB19 = K9("pb19", (opts.engine || 2) >= 20 ? 0.04 : 0.16), KC19 = K9("kc19", 0.15), CG19 = K9("cg19", (opts.engine || 2) >= 20 ? 0.06 : 0.14), UP19 = K9("up19", 0.06), LN19 = K9("ln19", 0.35), LG19 = K9("lg19", 0.12), brave = t => { const c = s.teams[t]; return 0.5 * (c.line - 1) + 0.3 * (prs(c) - 1) + 0.35 * c.mentality; };   /* how much a side risks (-1.3 to 1.5): what it leaves behind when it goes for it, and what it keeps when it sits deep */   // engine 19: a full ground lifts the home side and an empty one does not (opts.crowd 0-1), quick men are quicker, more shots and corners (docs/audit/fm27-engine-audit.md)
  const E20 = (opts.engine || 2) >= 20, LD20 = K9("ld20", 33.5), LS20 = K9("ls20", (opts.engine || 2) >= 21 ? 0.64 : 0.6), DR20 = K9("dr20", 3), FB20 = K9("fb20", 0.085), WF20 = K9("wf20", 0.5), WN20 = K9("wn20", 0.95), HO20 = K9("ho20", (opts.engine || 2) >= 21 ? 8.5 : 6.5), VA20 = K9("va20", 0.5), VB20 = K9("vb20", (opts.engine || 2) >= 21 ? 0.26 : 0.36), AC20 = K9("ac20", 3.4), SD20 = K9("sd20", 17), NS20 = K9("ns20", 3), LB20 = K9("lb20", 0), LC20 = K9("lc20", 1.6), LE20 = K9("le20", 1.7), SW20 = K9("sw20", 1), GD20 = K9("gd20", 18), CP20 = K9("cp20", 5), TH20 = K9("th20", 1), CR20 = K9("cr20", 0.016), SP20 = K9("sp20", 0.02), SB20 = K9("sb20", (opts.engine || 2) >= 21 ? 0.05 : 0.02), HT20 = K9("ht20", 0.64), LM20 = K9("lm20", 0.55), OF20 = K9("of20", 2.1), BD20 = K9("bd20", 1), PV20 = K9("pv20", (opts.engine || 2) >= 21 ? 0.7 : 0.55), LA20 = K9("la20", 5.5), LT20 = K9("lt20", 0.34), LK20 = K9("lk20", 5), LX20 = K9("lx20", (opts.engine || 2) >= 21 ? 0.6 : 1.35), NO20 = K9("no20", (opts.engine || 2) >= 21 ? 1.35 : 1.6), PN20 = K9("pn20", 0.5), IC20 = K9("ic20", (opts.engine || 2) >= 21 ? -0.1 : 0.4), TC20 = K9("tc20", 4.5), OT20 = K9("ot20", 0.28), SL20 = K9("sl20", (opts.engine || 2) >= 21 ? 20 : 16), DW20 = K9("dw20", 2.4), VC20 = K9("vc20", (opts.engine || 2) >= 21 ? 4.2 : 4.9), FM20 = K9("fm20", 1.8), LS21 = K9("ls21", 0.35), TH21 = K9("th21", 3.1), AT20 = K9("at20", 0.22), LO20 = K9("lo20", (opts.engine || 2) >= 21 ? 0.3 : 0.45), LP20 = K9("lp20", 0.8), XB20 = K9("xb20", 0.045), CH20 = K9("ch20", 0.85), GW20 = K9("gw20", 0.02), GA20 = K9("ga20", 44), GV20 = K9("gv20", 1.22), HU20 = K9("hu20", 0.009), HD20 = K9("hd20", 6), LO21 = K9("lo21", 0.009), PM20 = K9("pm20", 0.007), WD20 = K9("wd20", 0.03), RV20 = K9("rv20", (opts.engine || 2) >= 21 ? 1.25 : 1.5), PG20 = K9("pg20", 1), FH20 = K9("fh20", (opts.engine || 2) >= 21 ? 5 : 4), TD20 = K9("td20", 19), TM20 = K9("tm20", 0.34), UA20 = K9("ua20", 0.64), UR20 = K9("ur20", 1), LC21 = K9("lc21", 0);
  const E21 = (opts.engine || 2) >= 21, SG21 = K9("sg21", 2.2), SW21 = K9("sw21", 0.13), BX21 = K9("bx21", 1), OT21 = K9("ot21", 0.48), OV21 = K9("ov21", 0.02), RK21 = K9("rk21", 1), MK21 = K9("mk21", 9), DP21 = K9("dp21", 0.45), WI21 = K9("wi21", 0.14), ST21 = K9("st21", 1), UC21 = K9("uc21", 43), RB21 = K9("rb21", 1.45), HB21 = K9("hb21", 1.5), MB21 = K9("mb21", 1), IB21 = K9("ib21", 0.7), SQ21 = K9("sq21", 0.36), NB21 = K9("nb21", 0.5), FM21 = K9("fm21", 1.7), MR21 = K9("mr21", 18), MG21 = K9("mg21", 1.4), LG21 = K9("lg21", 1), XB21 = K9("xb21", 0.09), WB21 = K9("wb21", 0.012), BM21 = K9("bm21", 19), TK21 = K9("tk21", 0.35), TA21 = K9("ta21", 0.85), CD21 = K9("cd21", 0.15), CC21 = K9("cc21", 0.0016), CL21 = K9("cl21", 2), TT21 = K9("tt21", 1), DD21 = K9("dd21", 0.6), DV21 = K9("dv21", 0.02);   // engine 21: attacks belong to the team. Runs outlive a pass, four places in the box have one man each, one-twos, the switch when one side is crowded; and nobody chases for ever after losing the ball
  const LAY21 = K9("ly21", 0.05), THM21 = K9("th21c", 0.3), OLP21 = K9("ol21", 0.035), LNK21 = K9("lk21", 0.035), CRV21 = K9("cv21", 1), CSH21 = K9("cs21", 0.7), CP21c = K9("cp21c", 0.6), KRD21 = K9("kr21", 0.95), CM21 = K9("cm21", 0.08);
  // engine 21: spin. The ball turns through th radians on its way to (dist) and arrives where it was aimed: it starts off to one side and comes back. Returns the new heading
  function bend21(b, a, th, L, v, air) { const k = air ? 0.22 : 0.55 * WX[0], z = 1 - L * k / v; if (z < 0.25 || L < 6) { b.w = 0; return a; } const T = nlog20(z) / k, e = Math.exp(-k * T), tm = 1 / k - T * e / (1 - e); b.w = th / T; b.wt = T; b.wk = s.kicks + 1; b.wx = null; return a - b.w * (tm + DT / 2); }
  function pred21(tau) { const b = s.ball; if (!E21 || !b.w || !(b.wt > 0)) return [b.vx, b.vy]; const q = b.w * (tau <= b.wt ? tau / 2 : b.wt - b.wt * b.wt / 2 / tau), c = Math.cos(q), n = Math.sin(q); return [b.vx * c - b.vy * n, b.vx * n + b.vy * c]; }   // the straight line that leads to where a bending ball will be
  const lk21 = (q, p) => { const r = s.runs && s.runs[q.id]; return !!r && (r.ot === p.id || r.th === p.id || r.ov === p.id); };
  const AH21 = K9("ah21", 0.04), AT21c = K9("at21c", 9), LV21 = K9("lv21", 1), XE21 = K9("xe21", 0.025), WR21 = K9("wr21", 0.35);
  // how good a target he is for a high ball: his heading, his leap and strength, and every centimetre over 1.82
  const air21 = q => clamp(0.55 * f16(q, "air") + 0.55 * f16(q, "hdr") + 0.045 * ((q.hgt || 182) - 182), -0.8, 1.6);
  const DU21 = K9("du21", 3);   // the defender faces the ball and has the inside position
  const jump21 = q => 2.52 + 0.012 * ((q.hgt || 182) - 182) + 0.22 * clamp(f16(q, "air"), -1, 1);   // how high his forehead gets
  const big21 = team => { const o = s.big21 || (s.big21 = [null, null]), t = Math.floor(s.time / 60); if (!o[team] || o[team].t !== t) { let a = -0.8; for (const q of on(team)) if (/ST|CF/.test(q.role)) a = Math.max(a, air21(q)); o[team] = { t, a }; } return o[team].a; };
  // how much a side combines right now. Nothing is fixed: short passers and quick thinkers look for it, a direct side does not, tight marking invites the wall pass, a side chasing the game tries more, one that protects a lead tries less, and each one that comes off (or is read) changes how willing they are to try again
  function link21(team, a, b, near) { if (!LV21) return 1; const c = s.teams[team], q = 0.5 * (f16(a, "tch") + (b ? f16(b, "tch") : 0)) + 0.4 * (f16(a, "tea") + (b ? f16(b, "tea") : 0)) + 0.3 * f16(a, "see"), lead = s.score[team] - s.score[1 - team], late = clamp((s.time - 3300) / 1800, 0, 1);
    return clamp((c.passing === 0 ? 1.5 : c.passing === 2 ? 0.5 : 1) * [0.8, 1, 1.2][c.tempo] * clamp(1 + 1.1 * q, 0.15, 2.4) * (near < 3 ? 1.45 : near < 5 ? 1.15 : 0.75) * (1 + 0.3 * late * clamp(-lead, -1.5, 1.5)) * (s.lm21 ? s.lm21[team] : 1), 0.05, 2.6); }
  const E23 = (opts.engine || 2) >= 23, HA23 = K9("ha23", 2), HD23 = K9("hd23", 0.13), DL23 = K9("dl23", 0.6), LS23 = K9("lose23", 0.58), SPD23 = K9("spd23", 12.3);   // engine 23: calmer shooting, corners defended, headers under pressure are less exact, squaring it past the keeper
  const E22 = (opts.engine || 2) >= 22, FTS22 = K9("fts22", E23 ? 0.6 : 0.85), FTN22 = K9("ftn22", 1.18), FTK22 = K9("ftk22", 0.05), OO22 = K9("oo22", 1), CO22 = K9("co22", 1), ROB22 = K9("rob22", 0.35), CHP22 = K9("chp22", E23 ? 0.4 : 0.22), SPR22 = K9("spr22", E23 ? -0.78 : 0.05), SYN22 = K9("syn22", 0.55), JR22 = K9("jr22", E23 ? 0.4 : 0.7), MKS22 = K9("mks22", 1), FLK22 = K9("flk22", 0.6), SLN22 = K9("sln22", 0.8), WD22 = K9("wd22", E23 ? 4.8 : 2.6), HC22 = K9("hc22", 2.35), RR22 = K9("rr22", 1.4);
  // engine 22: how well a side knows its set pieces, 0.25 (never worked on) to 1: it comes from the club's training
  const drill22 = team => clamp(Math.max(0.25, +((opts.drill || [])[team]) || +(((opts.squads || [])[team] || {}).sp) || 0), 0.25, 1);
  // engine 22: is the man on the ball clean through? Nobody but the keeper between him and the goal
  function thr22(o) { if (o.role === "GK") return null; const d = right(o.team) ? 1 : -1, gx = goalX(o.team), dg = hyp(gx - o.x, CY - o.y); if (dg > 32 || dg < 3 || Math.abs(o.y - CY) > 3 + 0.55 * Math.abs(gx - o.x)) return null;
    let gk = null, chase = 1e9; for (const q of on(1 - o.team)) { if (q.role === "GK") { gk = q; continue; } const ux = (gx - o.x) / dg, uy = (CY - o.y) / dg, al = (q.x - o.x) * ux + (q.y - o.y) * uy, cr = Math.abs((q.y - o.y) * ux - (q.x - o.x) * uy); if (al > -0.6 && al < dg + 1 && cr < WD22 + 0.5 * al) return null; chase = Math.min(chase, dist(q, o)); }
    return gk ? { gk, dg, chase, kd: dist(gk, o), out: Math.abs(gk.x - gx) } : null; }
  // engine 22: what he does when he is clean through: runs at goal, then slots it, lifts it over the keeper, goes round him or squares it. True when the decision is taken here
  function duel22(o) { const T = thr22(o); if (!T) return false; const d = right(o.team) ? 1 : -1, gx = goalX(o.team), w = s.owner, g = T.gk, A = sh15(o), cmp = F(A.cmp), b = s.ball;
    if (!s.oo22 || s.oo22.id !== o.id || s.time - s.oo22.t > 1.5) { s.oo22 = { id: o.id, team: o.team, t: s.time, t0: s.time, at: 9.5 + 4 * rand() - 1.5 * cmp }; } s.oo22.t = s.time; if (!s.oo22.c && T.dg < 21) { s.oo22.c = 1; s.x22.oo[o.team]++; log("oneonone", o.team, o.num, o.name); }
    const past = (o.x - g.x) * d > -0.4 || (w.rd22 && s.time > w.rd22), near = T.kd < 5.5, hurry = T.chase < 1.5 && T.dg < 19;
    if (dist(o, b) >= 1) return true;
    if (w.rd22 && !past && T.dg > 4) { w.t = 0.05; return true; }
    if (!past && !near && !hurry && T.dg > s.oo22.at) { w.dir = { x: gx - d * 5.5, y: CY + (o.y - CY) * 0.3, sp: 9 }; w.t = 0.1; return true; }
    if (!past && !w.sq22) { w.sq22 = 1; let pk = null; if (!E23) pk = choose(o);
      else { let bv = 0.8 * xgOf(o.x, o.y, o.team); for (const q of on(o.team)) { const L = dist(q, o); if (q === o || q.role === "GK" || L < 3.5 || L > 20 || (q.x - o.x) * d > 0.3) continue; const tx = q.x + q.vx * 0.5, ty = q.y + q.vy * 0.5, v = xgOf(tx, ty, o.team); if (v <= bv) continue; let cl = true; for (const e of on(1 - o.team)) { const u = clamp(((e.x - o.x) * (tx - o.x) + (e.y - o.y) * (ty - o.y)) / (L * L), 0, 1); if (hyp(o.x + (tx - o.x) * u - e.x, o.y + (ty - o.y) * u - e.y) < 1.5) { cl = false; break; } } if (cl) { bv = v; pk = { kind: "pass", q, tx, ty, L, ps: 0.88, u: 0, speed: 10 + L * 0.45, lofted: false }; } }
        if (pk && rand() < clamp(0.45 + 0.6 * f16(o, "tea"), 0.1, 0.9)) { s.x22.sq[o.team]++; s.owner = null; kick(o, undefined, pk); return true; } pk = null; }
      if (pk && pk.q && pk.ps > 0.8 && !pk.lofted && xgOf(pk.tx, pk.ty, o.team) > 1.7 * xgOf(o.x, o.y, o.team) && rand() < 0.45 + 0.6 * f16(o, "tea")) { s.x22.sq[o.team]++; s.owner = null; kick(o, undefined, pk); return true; } }
    if (!past && !w.rd22 && T.kd < 7.5 && T.kd > 1.6 && T.chase > 2.2 && T.dg > 7 && rand() < clamp(ROB22 * (0.7 + 1.6 * f16(o, "tko") + 0.5 * cmp), 0.03, 0.6)) {   // round him: a dribble against the keeper's timing
      if (rand() < clamp(0.56 + 0.35 * f16(o, "tko") + 0.15 * cmp - 0.035 * (k16(g, "gone") - MK16), 0.15, 0.85)) { const sd = (o.y - g.y) * 1 >= 0 ? 1 : -1; g.cool = 1.6; g.vx *= 0.2; g.vy = -sd * 1.5; g.dn22 = s.time + 1.3; w.rd22 = s.time + 0.9; w.dir = { x: clamp(g.x + d * 2.5, 1, W - 1), y: g.y + sd * 3.2, sp: 9 }; w.t = 0.05; s.x22.rd[o.team]++; s.oo22.how = "round"; if (!w.dr) { w.dr = true; P(o).dr++; s.stats.dribbles[o.team]++; } return true; }
      s.owner = null; o.cool = 1; b.vx = b.vy = b.vz = 0; b.z = 0; b.x = g.x; b.y = g.y; s.held = { id: g.id, t: GH10 }; s.lastTouch = g.id; s.lastTeam = g.team; s.pending = null; s.runs = {}; s.support = {}; s.x22.sm[g.team]++; log("smother", g.team, g.num, g.name); return true; }
    const chip = !past && T.out > 3.5 && T.kd > 3.2 && T.kd < 13 && T.dg - T.kd > 3 && rand() < clamp(CHP22 * (0.7 + 1.2 * F(A.tec) + 0.5 * f16(o, "fla")) + 0.03 * (T.out - 5), 0.02, 0.5);
    s.oo22.how = past ? "open" : chip ? "chip" : "slot"; s.x22[chip ? "ch" : "sl"][o.team]++; s.owner = null; kick(o, undefined, { kind: "shoot", u: 0, h22: s.oo22.how, kd: T.kd, L: T.dg }); return true; }
  // engine 22: hit it first time? From a cross, a cut-back, a lay-off or a loose ball, by his finishing, technique and the picture in front of him
  function first22(p, fr, vol) { const team = p.team, gx = goalX(team), dG = hyp(gx - p.x, CY - p.y); if (p.role === "GK" || dG > 24) return false; const xg = xgOf(p.x, p.y, team), b = s.ball, edge = s.spRun && s.spRun.edge === p.id && s.time < s.spRun.until + 1; if (xg < 0.05 && !edge) return false;
    if (s.offs && s.offs.team === team && s.offs.ids.includes(p.id)) return false; const T = thr22(p); if (T && T.dg > 13 && T.chase > 2.5 && !vol) return false;
    let bl = 0; for (const o of on(1 - team)) { if (o.role === "GK") continue; const u = ((o.x - p.x) * (gx - p.x) + (o.y - p.y) * (CY - p.y)) / (dG * dG); if (u > 0 && u < 1 && hyp(p.x + (gx - p.x) * u - o.x, p.y + (CY - p.y) * u - o.y) < 1.6) bl++; }
    const A = sh15(p), q = 0.5 * F(A.fin) + 0.3 * F(A.tec) + 0.2 * F(A.cmp), pr = pressureOn(p), sp = hyp(b.vx - p.vx, b.vy - p.vy), k = s.pending && s.pending.kind;
    return rand() < FTS22 * clamp((edge ? 0.75 : 0.02) + 1.9 * xg + 0.45 * q + (pr < 2.5 ? 0.14 : 0) + (k === "cross" ? 0.12 : 0) - 0.02 * Math.max(0, sp - 15) - (vol ? 0.1 : 0) - 0.2 * bl, 0, edge ? 0.95 : 0.85); }
  function strike22(p, vol) { const fr = s.pending && s.pending.team === p.team && s.pending.from !== p.id ? players[s.pending.from] : null;
    if (fr) { s.stats.passesOk[p.team]++; P(fr).pc++; s.assist = { id: fr.id, team: p.team, t: s.time }; if (group(fr.role) === "MID") s.x8.mpc[p.team]++; s.lp16 = { team: p.team, kind: s.pending.kind, lofted: s.pending.lofted, L: s.pending.L || 0, t: s.time }; } else if (!s.assist || s.assist.team !== p.team) s.assist = null;
    if (s.lastTeam !== p.team) { s.wonAt = s.time; s.wonTeam = p.team; s.wx16 = p.x; won7(p.team, p); }
    if (s.shot) s.shot.live = false; s.lastTouch = p.id; s.lastTeam = p.team; const v = hyp(s.ball.vx - p.vx, s.ball.vy - p.vy); s.x22.ft[p.team]++; s.owner = null; kick(p, undefined, { kind: "shoot", u: 0, h22: vol ? "volley" : "first", v }); }
  // engine 22: a corner or a crossed free kick is a rehearsed move: a routine, starting places, and every run timed to meet the ball
  const ROUT22 = { near: { runs: [[6, -4.6], [6.5, 1.5], [8.5, 4.5], [11.5, -1.5]], aim: [6.3, -4.8] }, far: { runs: [[6.5, 6], [6, -2], [9, 2.5], [11.5, 0]], aim: [6.5, 5.6] }, spot: { runs: [[9, 0.5], [5.5, -3.5], [6.5, 4], [12, 3]], aim: [9, 0.5] }, edge: { runs: [[5.5, -3.5], [6.5, 2], [8, 5.5], [17, 0]], aim: [17, 0] }, short: { runs: [[6.5, 5], [6, -1.5], [9, 2], [12, 0]], aim: [7.5, 3] } };
  function plan22(type, team) { const c = s.teams[team], cor = type === "corner", R0 = cor ? c.corner : fkPlan(team); s.sp22 = null; if (!R0 || (!cor && R0.mode !== "cross")) return; let kind = R0.kind || (cor && JSON.stringify(R0.runs) === DC22 && JSON.stringify(R0.aim) === DA22 ? "mix" : "own");
    if (kind === "mix") { const r = rand(); kind = r < 0.34 ? "near" : r < 0.66 ? "far" : r < 0.8 ? "spot" : r < 0.9 || !cor ? "edge" : "short"; } const R = E23 && kind === "spot" ? { runs: [[SPD23, 0.5], [5.5, -3.5], [6.5, 4], [14.5, 4]], aim: [SPD23, 0.5] } : E23 && kind === "far" ? { runs: [[7.8, 5.4], [6, -2], [9.5, 2], [12, 0]], aim: [7.8, 5.2] } : ROUT22[kind] || R0, tk = s.restart.taker, men = setRunners(team, R).slice(0, 4); let edge = null, sh = null;
    if (kind === "edge") { const L = on(team).filter(q => q.role !== "GK" && q.id !== tk && !men.slice(0, 3).includes(q)).sort((x, y) => F(sh15(y).lon) - F(sh15(x).lon) || x.id - y.id); if (L[0]) { men[3] = L[0]; edge = L[0].id; } }
    if (kind === "short") { const L = on(team).filter(q => !/^(GK|CB)$/.test(q.role) && q.id !== tk && !men.includes(q)).sort((x, y) => dist(x, s.ball) - dist(y, s.ball) || x.id - y.id); if (L[0]) sh = L[0].id; }
    const gx = goalX(team), d = gx === 0 ? 1 : -1, far = s.ball.y < CY ? 1 : -1, F0 = drill22(team), M = men.filter(Boolean);
    const mk = MKS22 ? on(1 - team).filter(q => q.role !== "GK" && !zonal(1 - team).includes(q)).sort((x, y) => f16(y, "mrk") - f16(x, "mrk") || x.id - y.id).slice(0, 4) : [];
    s.sp22 = { team, kind, ids: M.map(q => q.id), edge, sh, aim: R.aim, d, gx, far, drill: E23 ? 0.25 + (F0 - 0.25) * DL23 : F0, mk: mk.map(q => q.id),
      end: M.map((q, i) => { const r = R.runs[men.indexOf(q)] || [9, 0]; return { x: gx + d * r[0], y: CY + far * r[1] }; }),
      start: M.map((q, i) => { const r = R.runs[men.indexOf(q)] || [9, 0]; return q.id === edge ? { x: gx + d * 21, y: CY + far * 2 } : { x: gx + d * (12.2 + 0.9 * (i % 2) + (r[0] > 10 ? 2 : 0)), y: CY + far * (r[1] * 0.45 + (i - 1.5) * 1.5) }; }), go: null }; s.x22.sp[team]++; }
  function short22(p) { const q = players[s.sp22.sh], L = dist(q, p); s.sp22.go = null; s.sp22.sh = null; return { kind: "pass", q, tx: q.x, ty: q.y, L, ps: 0.95, u: 0, speed: 8 + L * 0.5, lofted: false }; }
  const DC22 = JSON.stringify(DEFAULT_CORNER.runs), DA22 = JSON.stringify(DEFAULT_CORNER.aim);
  // the time the ball needs to come down to a height, and how hard to hit it so that it is there on time
  const ft22 = (loft, h) => (loft + Math.sqrt(Math.max(0, loft * loft - 19.62 * h))) / 9.81, pw22 = (dd, th) => clamp(dd / (th * (1 - 0.11 * th)), 8, 29);
  function go22(land, th) { const S = s.sp22; if (!S) return; let bi = 0, bd = 1e9; S.ids.forEach((id, i) => { const k = hyp(S.end[i].x - land.x, S.end[i].y - land.y); if (k < bd) { bd = k; bi = i; } }); S.end[bi] = land; S.best = S.ids[bi]; S.t0 = s.time; S.th = th;
    S.go = S.ids.map((id, i) => { const q = players[id], need = run20(hyp(S.end[i].x - q.x, S.end[i].y - q.y), (q.pace || 7.5) * 0.92); return s.time + Math.max(0, th - need - 0.05) + (rand() - 0.35) * SYN22 * (1.25 - S.drill) * clamp(1 - 0.6 * f16(q, "run"), 0.5, 1.6); }); }
  const OVR22 = K9("ovr22", 0.013), TS22 = K9("ts22", E23 ? 2.1 : 1.35), DS22 = K9("ds22", E23 ? 2.2 : 1), OVB22 = K9("ovb22", 0.55), WB22 = K9("wb22", 1), WBU22 = K9("wbu22", 0.075), WBH22 = K9("wbh22", 0.05), CPR22 = K9("cpr22", 5), PRF22 = K9("prf22", 0.05), LTE22 = K9("lte22", 1);
  const n22 = (k, team) => { const o = s.r22 || (s.r22 = {}); (o[k] || (o[k] = [0, 0]))[team]++; };   // how often each rule was followed (for the reports; it changes nothing)
  const FBK = /^(LB|RB|LWB|RWB)$/;
  // rule 3-5: which full-back goes and who covers for him: the one on the ball side goes, a midfielder drops into his place
  function wing22(team) { const o = s.wg22 || (s.wg22 = [null, null]), t = Math.floor(s.tick / 25); if (o[team] && o[team].k === t) return o[team]; const c = s.teams[team], b = s.ball, adv = right(team) ? b.x / W : 1 - b.x / W, was = o[team], out = { k: t, up: null, side: 0, cover: null, amt: 0 };
    if (WB22 && s.lastTeam === team && adv > 0.42 && Math.abs(b.y - CY) > 5) { const sd = b.y > CY ? 1 : -1; let f = null; for (const q of on(team)) if (FBK.test(q.role) && ((FORMATIONS[c.formation] || SHAPE)[q.id % 11][2] - 0.5) * sd > 0) f = q;
      if (f) { out.up = f.id; out.side = sd; out.amt = clamp((adv - 0.42) / 0.18, 0, 1) * [0.15, 0.55, 1, 1.2, 1.4][c.mentality + 2] * (c.counter ? 0.6 : 1) * clamp(1 + 0.6 * sty(f, "up"), 0.3, 1.7); let m = null, mv = 1e9; for (const q of on(team)) if (/^(DM|CM)$/.test(q.role)) { const v = (q.role === "DM" ? -12 : 0) + Math.abs(q.y - f.y) * 0.3; if (v < mv) { mv = v; m = q; } } if (m) out.cover = m.id;
        const hi = (right(team) ? f.x : W - f.x) > W * 0.62, w0 = s.wc22 || (s.wc22 = [0, 0]); if (hi && s.time - w0[team] > 12) { n22("wingback", team); if (m && Math.abs(m.x - goalX(1 - team)) < Math.abs(f.x - goalX(1 - team)) - 8) n22("cover", team); } if (hi) w0[team] = s.time; } }
    return (o[team] = out); }
  // rule 20: chasing the game in the last minutes, the best header at the back goes up as a target
  const late22 = team => LTE22 && s.half === 2 && s.time > 80 * 60 ? s.score[team] - s.score[1 - team] : 0;
  function push22(team) { if (!(s.time > 85 * 60) || late22(team) >= 0 || late22(team) < -2 || s.teams[team].mentality < 0) return null; const o = s.pu22 || (s.pu22 = [null, null]); if (o[team] == null) { let m = null, v = -9; for (const q of on(team)) if (q.role === "CB" && air21(q) > v) { v = air21(q); m = q; } o[team] = m ? m.id : -1; if (m) { n22("cbup", team); log("pushup", team, m.num, m.name); } } return o[team]; }
  const ten22 = team => on(team).length < on(1 - team).length;
  // rule 1: the ball over the top. Where it must land for a man running behind the last line, and who gets there first
  function over22(p, q, d) { const team = p.team, Ln = s.line && s.line[team]; if (Ln == null || p.role === "GK" && pressureOn(p) < 3) return null; const own = (goalX(team) - Ln) * d; if (own < 17 || pressureOn(p) < 2.2) return null; const rn = s.runs && s.runs[q.id], gap = (Ln - q.x) * d; if (gap < -0.2 || gap > (rn ? 9 : 4)) return null;
    const deep = clamp(own * 0.36, 8, 15), tx = Ln + d * deep, ty = clamp(q.y + (CY - q.y) * 0.18 + q.vy * 0.5, 5, H - 5), L = hyp(tx - p.x, ty - p.y); if (L < 24 || L > 56) return null; const loft = clamp(6.6 + L * 0.085, 8.4, 11.2), th = ft22(loft, 0.2), tm = (dd, w) => run20(dd, (w.pace || 7.5)); const v0 = Math.max(0, q.vx * d), mine = tm(Math.max(0, hyp(tx - q.x, ty - q.y) - v0 * 0.9), q);
    let race = 1e9, gt = 1e9; for (const e of on(1 - team)) { const t = tm(hyp(e.x - tx, e.y - ty), e); if (e.role === "GK") gt = t + 0.25; else race = Math.min(race, t + 0.35); }
    const late = Math.max(mine, th); return { tx, ty, L, loft, th, ps: clamp(0.86 - 0.006 * (L - 24) + 0.16 * f16(p, "plg"), 0.4, 0.95) / (1 + Math.exp((late - race) * 2.6)) / (1 + Math.exp((late - gt) * 2.6)) / (1 + Math.exp((mine - th - 1) * 2.5)) }; }
  const own21 = team => { const r = {}; for (const k in s.runs || {}) if (players[k] && players[k].team === team && s.runs[k].until > s.time) r[k] = s.runs[k]; return r; };
  const nlog20 = z => { const w = (1 - z) / (1 + z), q = w * w; return 2 * w * (1 + q * (1 / 3 + q * (1 / 5 + q * (1 / 7 + q * (1 / 9 + q / 11))))); };   // -ln z with plain arithmetic, so every machine agrees
  const run20 = (d, v) => { const da = v * v / (2 * LA20); return d < da ? Math.sqrt(2 * d / LA20) : v / LA20 + (d - da) / v; };   // engine 20: seconds to cover d metres from a standing start   // engine 20: where 22 men stand and how they move, fitted to open tracking data of real matches (SkillCorner, MIT): docs/research/eng20-tracking.md
  const E16 = (opts.engine || 2) >= 16, GI16 = K9("gi16", 1), GT16 = K9("gt16", 0.6), GK16 = K9("gk16", 1), BL16 = K9("bl16", 2), AC16 = K9("ac16", 1.1), FT16 = K9("ft16", 3), DR16 = K9("dr16", (opts.engine || 2) >= 20 ? 1.1 : 1.25), DE16 = K9("de16", 0.012), CL16 = K9("cl16", 1), DC16 = K9("dc16", E20 ? 0.74 : (opts.engine || 2) >= 19 ? 0.52 : 0.7), TH16 = K9("th16", 1.05), LS16 = K9("ls16", 0.95), PA16 = K9("pa16", 0.7), IC16 = K9("ic16", -0.08), CR16 = K9("cr16", 0.01), FO16 = K9("fo16", 1), XA16 = K9("xa16", E20 ? 0.68 : 0.98),
    XG16 = { open: K9("xgo16", 1), counter: K9("xgc16", 1), long: K9("xgl16", 1), cross: K9("xgx16", 1), corner: K9("xgn16", 0.5), fk: K9("xgf16", 1), setpiece: K9("xgs16", 1), rebound: K9("xgr16", 0.65), head: K9("xgh16", 0.9) };   // engine 16 (22 Dec 2026 18:00): every FM attribute acts on the pitch through the contexts in CTX16, fatigue and form tell, keepers claim crosses, shots carry a type and their own xG (docs/research/eng16-attr-influence.md)
  const MQ16 = {}, MO16 = {}, TA16 = [{}, {}], LD16 = [0, 0]; let MK16 = 13;
  const f16 = (p, c) => (p.q16[c] + p.d16 - MQ16[c]) * 0.1 * GI16 + MO16[c] + TA16[p.team][c], k16 = (p, c) => MK16 + GK16 * (p.q16[c] + p.d16 - MQ16[c]);   // engine 16: a context on the F() scale (outfield), or on the old keeper scale
  const E13 = (opts.engine || 2) >= 13;   // engine 13: a player who carries FM attributes (fm, 1-20) plays on the eight FMA.engine() derives from them
  const E12 = (opts.engine || 2) >= 12, RL12 = K9("rl12", 0.28), LV12 = K9("lv12", 0.02), TR12 = [K9("tr12a", 0.8), K9("tr12b", 2.5), K9("tr12c", 4.2)], UP12 = [K9("up12a", 1.4), K9("up12b", 2), K9("up12c", 2.8)], SH12 = K9("sh12", 0.35);   // engine 12: Law 11 offside (deflections and saves keep it alive, shots and headers count, a margin for VAR), attackers read the line late, the trap by line height
  const E11 = (opts.engine || 2) >= 11, HOLD11 = K9("hold11", 4.5), WALK11 = K9("walk11", 1.2), JOG11 = K9("jog11", 3.0), XGK11 = K9("xgk11", 1.44);   // shown xG matched to how often this engine scores (40-match calibration: 2.0 raw xG for 2.88 goals)   // engine 11: off-ball players hold, walk and jog like real players instead of jogging all match
  const E10 = (opts.engine || 2) >= 10, X10 = E10 ? K9("x10", 127) : 0, I2 = !!(X10 & 1), I3 = !!(X10 & 2), I4 = !!(X10 & 4), I5 = !!(X10 & 8), I6 = !!(X10 & 16), I7 = !!(X10 & 32), I8 = !!(X10 & 64);
  const TH10 = K9("th10", 0.06), SQ10 = K9("sq10", 1.6), MT10 = K9("mt10", 1.5), LS10 = K9("ls10", 1.0), PN10 = K9("pn10", 1.4), CM10 = K9("cm10", 0.0006), DB10 = K9("db10", 0.0003), DO10 = K9("do10", 0.04), PG10 = K9("pg10", 1.45), KV10 = K9("kv10", 0.84), LB10 = K9("lb10", 0.6), TO10 = K9("to10", 5), AT10 = K9("at10", 0.03), FT10 = K9("fte10", 0.6), FC10 = K9("fc10", 0.25), MS10 = K9("ms10", 0.75), RT10 = K9("rt10", 0.11), OM10 = K9("om10", 0.25), PA10 = K9("pa10", 0.75), DV10 = K9("dv10", 0.78), TB10 = K9("tb10", 1.5), LRB10 = K9("lrb10", 1.5), TK10 = K9("tk10", 0.3), FM10 = K9("fm10", 2.6), SET10 = K9("set10", 0.5), YS10 = K9("ys10", 0.09), RS10 = K9("rs10", 1.5), ST10 = K9("st10", 1.5), GH10 = K9("gh10", 5), WRT10 = K9("wrt10", 0.1), TR10 = K9("tr10", 2.5), TF10 = K9("tf10", 0.12), LR10 = K9("lr10", 0.3), CR10 = K9("cr10", 0.06), SU10 = K9("su10", 1), SV10 = K9("sv10", 0), SA10 = K9("sa10", 0.8), C4 = K9("c4", 3), HD10 = K9("hd10", 2.5), PR10 = K9("pr10", 1.5), KG10 = K9("kg10", 1);
  // engine 10: every option priced by position on one scale (no role multipliers), close -> contain -> challenge with a set timer, one chaser per side from an intercept estimate, a named late runner from midfield, longer restarts, a free-kick wall, the back line as one unit with an offside trap that can fail
  // engine 9: saves by reach (set position, reaction time, dive speed), blocked shots, efforts from the edge of the box, riskier forward passing, a first touch, dribbling in discrete touches, take-ons as duels
  // engine 8: smoother acceleration and turning, a compact block, support angles, fewer hopeful long balls, short goalkeeper distribution, height (cm) and strength (1-20) per player
  const E4 = (opts.engine || 2) >= 4, AIM = E4 ? +(opts.aim || 3.9) : 2.6, SN = E4 ? +(opts.sn || 1.15) : 0.8, XGK = E4 ? +(opts.xgk || 0.2) : 1, REACH = E4 ? +(opts.reach || 2.65) : 2.6; const Math = E4 ? DM : globalThis.Math;   // engine 4: shots less often on target, so about 2.7 goals a game   // engine 3: attributes count for more (pace, shooting, heading) and defenders are harder to rob in their own half
  const hyp = (x, y) => Math.sqrt(x * x + y * y), dist = (a, c) => hyp(a.x - c.x, a.y - c.y); const WX = { clear: [1, 1], rain: [0.8, 1.04], snow: [1.4, 1.1] }[opts.weather] || [1, 1];   // [ball rolling friction, stamina drain]
  script = (script || []).slice().sort((a, c) => a.tick - c.tick); let si = 0;
  const rand = rng(seed);
  const players = [];
  for (let team = 0; team < 2; team++) SHAPE.forEach(([role, fx, fy], i) => players.push({
    id: team * 11 + i, team, role, num: i + 1, fx, fy, x: 0, y: 0, vx: 0, vy: 0,
    pace: 0, pace0: 0, a: null, name: "", stam: 1, cool: 0, yellow: 0, off: false }));
  // Top Eleven-style form: condition (0.3-1) is how fresh a player arrives, morale (-1..1) lifts or drags every attribute a little
  const form = (p, src) => { if (src.cond != null) p.stam = Math.max(0.3, Math.min(1, +src.cond || 1)); const mo = Math.max(-1, Math.min(1, +src.mor || 0)), fit = p.stam < 0.6 ? (p.stam - 0.6) * 1.5 : 0;
    for (const k in p.e) if (k !== "sta") p.e[k] = Math.max(1, Math.min(20, p.e[k] + 0.4 * mo + fit)); };
  const given = t => opts.squads && opts.squads[t];
  function phys8(p, src) {                         // engine 8: height and strength from the player data, or derived from name/slot and role so every device agrees
    let h = 2166136261; const key = (src && (src.hk || src.name)) || ("#" + p.id); for (let i = 0; i < key.length; i++) h = Math.imul(h ^ key.charCodeAt(i), 16777619) >>> 0;
    const u1 = (h % 1000) / 1000, u2 = ((h >>> 10) % 1000) / 1000, g = p.role === "GK" ? 188 : p.role === "CB" ? 186 : p.role === "ST" ? 182 : /^(LB|RB|LWB|RWB)$/.test(p.role) ? 177 : /^(LW|RW|LM|RM)$/.test(p.role) ? 174 : 178;
    p.hgt = src && src.hgt != null ? +src.hgt : Math.round(g + (p.a.hea - 11) * 0.9 + (u1 - 0.5) * 10);
    p.str = src && src.str != null ? +src.str : Math.max(1, Math.min(20, Math.round(11 + (p.role === "CB" ? 2 : p.role === "ST" ? 1 : /^(LW|RW)$/.test(p.role) ? -1 : 0) + (p.hgt - 180) * 0.15 + (u2 - 0.5) * 8))); }
  players.forEach(p => { const g = given(p.team), src = g && g.players[p.id % 11];
    p.a = src ? (E13 && src.fm ? FMA.engine(src.fm, p.role) : Object.assign({}, src.a)) : makeAttrs(rand, p.role, 11); if (src) { p.name = src.name || ""; p.hk = src.hk || ""; p.num = src.num || p.num; } if (E15) p.fm15 = src && src.fm ? src.fm : null; if (E16 && !p.fm15) p.fm15 = fm16(src, p.role, p.a, p.id);
    p.e = Object.assign({}, p.a); if (p.team === (opts.home == null ? 0 : opts.home) && !opts.neutral) for (const k in p.e) if (k !== "sta") p.e[k] = Math.min(20, p.e[k] + (E19 ? HB19 : (opts.engine || 2) >= 5 ? +(opts.hb5 || 0.35) : 0.35));   if (src) form(p, src);   // attributes on the day: home advantage of about +2 rating points; p.a stays as given
    p.pace0 = 6.3 + p.e.pac * 0.07; p.pace = p.pace0; if (E8) phys8(p, src); });
  // skill effects are relative to the level of this match: two strong sides play the same football as two average ones, only differences between players count
  const BASE = (() => { let sum = 0; for (const p of players) sum += overall(p.role, p.a); return 10 + sum / players.length - M11; })(), F = v => (v - BASE) / 10;
  if (E16) init16();
  const paceOf = p => E16 ? 7 + (E19 ? PS19 : 1.15) * f16(p, "spd") : E3 ? 7 + (p.e.pac - BASE) * 0.115 : 6.3 + (p.e.pac - BASE + 10) * 0.07; players.forEach(p => { p.pace0 = paceOf(p); p.pace = p.pace0; });
  const cfg = t => ({ formation: "4-3-3", mentality: 0, press: 1, tempo: 1, width: 1, passing: 1, focus: 0, counter: 0, line: 1, marking: 0, tackling: 1, roles: null, takers: null, ai: opts.ai ? !!opts.ai[t] : t === 1, subsLeft: 5, queue: [],
    corner: JSON.parse(JSON.stringify(DEFAULT_CORNER)),
    bench: [["GK", 12], ["CB", 13], ["CM", 14], ["LW", 15], ["ST", 16]].map(([role, num], i) => { const g = given(t), src = g && g.bench && g.bench[i];
      return src ? { role: src.role || role, num: src.num || num, name: src.name || "", a: E13 && src.fm ? FMA.engine(src.fm, src.role || role) : Object.assign({}, src.a), used: false, fm15: E15 && src.fm ? src.fm : undefined } : { role, num, name: "", a: makeAttrs(rand, role, 10.5), used: false }; }) });
  const z2 = () => [0, 0];
  const s = { seed, weather: opts.weather || "clear", tick: 0, time: 0, half: 1, phase: "dead", score: [0, 0], players, kicks: 0,
    teams: [cfg(0), cfg(1)], inputs: [], lastTouch: -1, lastTeam: -1, owner: null, restart: null, shot: null, offs: null, pending: null, held: null, stop: [0, 0],
    ball: { x: W / 2, y: CY, z: 0, vx: 0, vy: 0, vz: 0 }, ref: { x: W / 2 - 6, y: CY + 8 }, events: [],
    stats: { poss: z2(), shots: z2(), onTarget: z2(), xg: z2(), passes: z2(), passesOk: z2(), fouls: z2(),
      yellow: z2(), red: z2(), corners: z2(), offsides: z2(), saves: z2(), headers: z2(), crosses: z2(), dribbles: z2() }, ps: {}, assist: null };
  if (E7) { s.teams.forEach((c, t) => { c.tw = {}; c.eff = opts.eff && opts.eff[t] != null ? clamp(+opts.eff[t] || 1, 0.6, 1.1) : 1; c.br = null; c.shoutAt = -1e9; c.adv7 = {}; });
    players.forEach(fresh7); s.x7 = { longP: [0, 0], hiRec: [0, 0], turn: [0, 0], cut: [0, 0], gkFwd: [0, 0], shouts: [0, 0] }; s.bl7 = [null, null]; }
  if (E8) s.x8 = { prog: [0, 0], mpa: [0, 0], mpc: [0, 0], lof: [0, 0], back: [0, 0], tb: [0, 0], aer: [0, 0], claim: [0, 0] };   // engine 8: counters for the match report and calibration
  if (E15) s.x15 = { bigCh: [0, 0], keyP: [0, 0], km: [0, 0] };
  if (E16) s.x16 = { wood: [0, 0], blocked: [0, 0], claims: [0, 0], punches: [0, 0], spills: [0, 0], longThrows: [0, 0] };   // engine 16: shots against the woodwork, shots blocked (by the shooting side), crosses claimed and punched, saves spilled, long throws   // engine 15: big chances (xG 0.3+), key passes (the pass before a shot), distance covered (km)
  if (E9) s.x9 = { drA: [0, 0], drW: [0, 0], bft: [0, 0], ft: [0, 0], int: [0, 0], blk: [0, 0], far: [0, 0] };   // engine 9: take-ons attempted/won, bad first touches, first touches, interceptions, blocked shots, shots from distance
  if (E21) { s.x22 = { oo: z2(), sl: z2(), ch: z2(), rd: z2(), sq: z2(), sm: z2(), ft: z2(), sp: z2(), fl: z2() }; s.x21 = { ot: z2(), th: z2(), ov: z2(), lay: z2(), cs: z2(), cp: z2() }; s.bx21 = [null, null]; }
  if (E10) { s.x10 = { tkA: z2(), chE: z2(), chC: z2(), wall: z2(), fkS: z2(), trap: z2(), trapF: z2(), late: z2() }; s.atk10 = [null, null]; s.upT10 = [-9, -9]; s.lt10 = -1; }   // engine 10 counters: challenges made, challenge commitments / of which reached the man, wall blocks, direct free kicks, traps sprung / failed, late runs
  setRestart("kickoff", 0, W / 2, CY, 1.5);
  players.forEach(p => { const t = target(p); p.x = t.x; p.y = t.y; });
  const api = { step, pressPlan, blockOf, choose, offsideIds, block9, save9, header, keeper, awardFoul, setRestart, right, kick, receive, tackle, rand, home, target, options: (p, m) => options(p, m), threat: (x, y, t) => threat(x, y, t) };
  Object.defineProperty(s, "command", { value: command, enumerable: false });
  Object.defineProperty(s, "step", { value: step, enumerable: false });
  Object.defineProperty(s, "schedule", { value: i => { let k = si; while (k < script.length && script[k].tick <= i.tick) k++; script.splice(k, 0, i); }, enumerable: false });   // a future input, for online play
  Object.defineProperty(s, "_", { value: api, enumerable: false });
  Object.defineProperty(s, "engine", { value: opts.engine || 2, enumerable: false });
  return s;

  function right(team) { return (team === 0) === (s.half === 1); }       // attacks toward x = W
  function goalX(team) { return right(team) ? W : 0; }                    // the goal this team attacks
  function log(type, team, num, name) { const e = { t: s.time, half: s.half, type, team, num }; if (name) e.name = name; s.events.push(e); }
  function P(p) { const k = p.name || p.team + "#" + p.num; return s.ps[k] || (s.ps[k] = { team: p.team, g: 0, a: 0, sh: 0, pa: 0, pc: 0, tk: 0, dr: 0, cr: 0, sv: 0 }); }
  function on(team) { return players.filter(p => p.team === team && !p.off); }
  // ---- engine 7 helpers ----
  function fresh7(p) { p.mor7 = 0; p.cmp7 = 0; p.agg7 = 0; p.spr = 0; p.tmp7 = temperOf(p.hk || p.name || "#" + p.id); }   // morale (drive), composure, aggression; recent sprint load; temperament
  function stam7(p, c, sp) {                         // engine 7: repeated sprints drain more and leave less to recover; low stamina tells late on
    if (sp > 0.85) p.spr = Math.min(3, p.spr + DT / 20); p.spr *= 1 - DT / 60;
    const pr = prs(c), fs = E16 ? f16(p, "sta") : F(p.e.sta), late = s.time > 60 * 60 ? 1 : 0;
    let dr = (BD7 + 0.0001 * sp * (pr === 2 ? (E19 ? SP19 : 1.7) : pr === 0 ? (E19 ? 0.65 : c.tw.ease ? 0.7 : 0.8) : 1) * (1 + 0.2 * c.mentality) * (1 + SPR7 * p.spr) * (1 + 0.1 * Math.max(0, p.mor7))) * (1 - 0.4 * fs) * (1 + 0.3 * late * Math.max(0, -fs)) * WX[1];
    if (E16) dr *= DR16; if (sp < 0.3 && p.stam < 0.95) dr -= REC7 * (E16 ? clamp(1 + 1.5 * f16(p, "nat"), 0.3, 2.2) : 1) * Math.max(0, 1 - p.spr);
    p.stam = clamp(p.stam - dr * DT, 0.2, 1); p.pace = p.pace0 * (0.72 + 0.28 * p.stam - PC7 * Math.max(0, 0.6 - p.stam)) * (E19 && p.role !== "GK" && s.wonAt != null && s.wonTeam !== p.team && s.time - s.wonAt < 5 ? 1 - CG19 * clamp(brave(p.team), 0, 1.2) : 1); }   /* engine 19: committed men are caught up the pitch for a few seconds */ // past 60% condition every bit of tiredness costs more pace
  function won7(team, p) { if (s.lastTeam >= 0) s.x7.turn[1 - team]++; if ((right(team) ? p.x / W : 1 - p.x / W) > 0.55) s.x7.hiRec[team]++; }   // ball won back; 'high' = in the opponents' half
  function prs(c) { return E7 && c.tw.ease ? 0 : c.press; }                        // 'ease off the press' plays as the lowest pressing setting
  function gkUp(team) { const c = s.teams[team]; return E7 && c.tw.gkup && s.score[team] < s.score[1 - team] && s.time >= 80 * 60; }   // the keeper goes up only late and only when chasing
  function netEmpty(team) { if (!E7) return false; const g = on(team).find(q => q.role === "GK"); return !g || Math.abs(g.x - goalX(1 - team)) > 22; }   // team's own goal unguarded
  function read7(p) { return clamp(0.5 + (E16 ? f16(p, "run") : F(0.4 * p.e.sho + 0.3 * p.e.dri + 0.3 * p.e.pas)) * 0.9, 0.05, 1); }   // off-the-ball read: how well a player times a run (from finishing, dribbling and passing)
  function blT(team) { const b = s.ball, gx = goalX(team), on7 = s.lastTeam === team && Math.abs(b.x - gx) < 16 && Math.abs(b.y - CY) > 9;   // the moment the ball reaches the byline wide: late runners go
    if (!on7) s.bl7[team] = null; else if (s.bl7[team] == null) s.bl7[team] = s.time; return s.bl7[team] == null ? -1 : s.time - s.bl7[team]; }
  function shout(team, k) { const c = s.teams[team], tab = SHOUT7[k]; if (!tab || s.time - c.shoutAt < 300) return; c.shoutAt = s.time; s.x7.shouts[team]++;
    const diff = s.score[team] - s.score[1 - team], col = diff >= 2 ? 0 : diff === 1 ? 1 : diff === 0 ? 2 : diff === -1 ? 3 : 4, min = s.time / 60; let tot = 0, n = 0;
    for (const p of on(team)) { let v = tab[col];
      if (min >= 75) v += (k === "calm" || k === "focus") && diff > 0 ? .5 : k === "demand" && diff < 0 ? .5 : k === "praise" && diff === 1 ? -.5 : 0; else if (min < 20) v += k === "demand" || k === "getstuck" ? -.5 : 0;   // the clock matters: a late lead wants calm heads, an early rocket feels like panic
      if (p.tmp7 === 0) v *= 0.5; else if (p.tmp7 === 1) v += k === "demand" || k === "getstuck" ? .5 : k === "calm" ? -.5 : 0; else v += k === "encourage" || k === "praise" ? .5 : k === "demand" || k === "getstuck" ? -.5 : 0;   // steady, fiery, sensitive
      v = clamp(v, -1, 1); tot += v; n++;
      const dm = { encourage: .5 * v, demand: .6 * v, calm: -.15, focus: .1 * v, praise: .5 * v, getstuck: .3 * v }[k], dc = { encourage: .25 * v, demand: v < 0 ? -.3 : 0, calm: .6 * v, focus: .5 * v, praise: .3 * v, getstuck: -.15 }[k], da = { calm: -.4, getstuck: v >= 0 ? .4 + .3 * v : .2 }[k] || 0;
      p.mor7 = clamp(p.mor7 + dm, -1, 1); p.cmp7 = clamp(p.cmp7 + dc, -1, 1); p.agg7 = clamp(p.agg7 + da, -1, 1); }
    const avg = tot / (n || 1); log("shout", team, k, avg > .25 ? "the players respond well" : avg < -.15 ? "some heads drop" : "a mixed reaction"); }
  function dug(i) { if (!E7 || s.tick === 0) return; const v = i.value; let t = null;   // the opposing manager's change, as the other bench sees it
    if (i.key === "mentality") t = v >= 1 ? "they have gone more attacking" : v <= -1 ? "they are sitting deeper" : "they are back to a balanced approach";
    else if (i.key === "formation") t = "they have changed shape to " + v; else if (i.key === "sub") t = "they are getting a substitute ready";
    else if (i.key === "tweak" && v && v.on && DUG7[v.k]) t = DUG7[v.k]; else if (i.key === "press") t = v >= 2 ? "they are pressing higher" : v <= 0 ? "they have dropped off" : null;
    if (t) log("dug", i.team, i.key, t); }
  function advise() {                                  // the assistant's suggestion, once each, at sensible moments; a computer manager just does it
    for (const t of [0, 1]) { const c = s.teams[t], diff = s.score[t] - s.score[1 - t], min = s.time / 60; let k = null;
      if (diff === -1 && min >= 87 && !c.tw.gkup) k = "gkup"; else if (diff < 0 && min >= 70 && !c.tw.urgent) k = "urgent"; else if (diff > 0 && min >= 75 && !c.tw.ease && c.press >= 1) k = "ease";
      else if (diff <= 0 && min >= 30 && s.teams[1 - t].mentality <= -1 && !c.tw.wide) k = "wide";
      else if (c.subsLeft > 0 && min >= 55 && on(t).filter(p => p.role !== "GK").reduce((x, p) => x + p.stam, 0) / Math.max(1, on(t).length - 1) < 0.5) k = "subs";
      if (!k || c.adv7[k]) continue; c.adv7[k] = 1;
      if (c.ai) { if (k !== "subs" && k !== "wide") { c.tw[k] = true; dug({ team: t, key: "tweak", value: { k, on: true } }); } } else log("advice", t, 0, k); } }

  // ---- Engine 2: the team moves as one block. Lines hold, the block slides to the ball, pressers press, the rest mark and cover ----
  function blockOf(team) {                            // recomputed every 5 ticks: line height, length, width and slide for each team
    const c = s.teams[team], r = right(team), b = s.ball, bx = r ? b.x / W : 1 - b.x / W, by = b.y / H, inPoss = s.lastTeam === team;
    const lineMax = [0.30, 0.38, 0.47][c.line] + 0.022 * c.mentality, lineMin = [0.09, 0.12, 0.15][c.line];
    let line, len, wid, slide, up10 = false;
    if (E22) { const B20 = block20(team, c, inPoss, (r ? b.x : W - b.x) - W / 2, by); if (!inPoss && ten22(team)) { B20.line = Math.max(0.1, B20.line - 0.04); B20.len *= 0.93; B20.wid *= 0.94; if (!s.tn22) { s.tn22 = 1; n22("tenmen", team); } } return B20; }
    if (E20) return block20(team, c, inPoss, (r ? b.x : W - b.x) - W / 2, by);
    if (inPoss) { line = clamp(0.07 + bx * 0.55 + 0.028 * c.mentality, lineMin + 0.04, lineMax + 0.1); len = clamp(0.44 + 0.028 * c.mentality + [-0.04, 0, 0.05][c.passing], 0.36, 0.56); wid = [0.78, 0.92, 1.06][c.width]; slide = (by - 0.5) * 0.18; }
    else { line = clamp(bx - [0.36, 0.3, 0.24][prs(c)] - 0.02, lineMin, lineMax); len = Math.min([0.27, 0.31, 0.35][prs(c)] + 0.025 * c.mentality, 0.17 + bx * 0.28 + 0.02 * c.mentality); wid = [0.6, 0.66, 0.72][c.width]; slide = (by - 0.5) * 0.42; }
    if (E7) { if (inPoss && c.tw.wide) wid += 0.1; if (!inPoss) len *= 1 + 0.35 * (1 - c.eff); }   // engine 7: stretch the pitch; a side that executes badly is less compact
    if (E8 && X8 & 1) { if (inPoss) { len = clamp(len, 0.4, 0.52); wid += 0.05; } else { len *= 0.72; wid -= 0.07; slide *= 1.15; } }
    if (E9 && !inPoss && s.owner && players[s.owner.id].team !== team) { const pr9 = pressureOn(players[s.owner.id]); line = clamp(line + (I8 ? (pr9 < (E12 ? UP12[c.line] : 2) ? (E12 ? TR12[c.line] : TR10) / W : -6 / W * clamp((pr9 - 2) / 4, 0, 1)) : pr9 > 5 ? -0.03 : pr9 < 2 ? 0.015 : 0), lineMin, lineMax + 0.015); if (I8 && pr9 < (E12 ? UP12[c.line] : 2)) up10 = true; }   // engine 9: the line drops off a carrier with time on the ball and steps up when he is pressed   // engine 8: compact without the ball (about 28-32 m deep), stretched with it
    if (I8) return { line, len, wid, slide, inPoss, up: up10 };   // engine 10: the line drops up to 6 m off a carrier with time and steps up (the trap) when he is pressed
    return { line, len, wid, slide, inPoss };
  }
  function block20(team, c, inPoss, a, by) {          // engine 20: a = how far the ball is past halfway for this side, in metres. Lines, depth and width follow the ball the way they do in the tracking data; the tactics move them from there
    if (inPoss) { const cb = clamp(-12 + 0.66 * a + 2.3 * c.mentality + [-2, 0, 2][c.line], -46, 14), st = Math.min(47, Math.max(17 + 0.6 * a, E21 && ST21 ? 5 + 0.12 * a : -99) + 2 * c.mentality) + [-3, 0, 4][c.passing];
      return { line: (W / 2 + cb) / W, len: clamp((st - cb) / W, 0.2, 0.42), wid: (50 - 0.3 * Math.max(0, a + 5)) / 49 * (E21 ? 1 + WI21 * clamp((8 - a) / 25, 0, 1) : 1) * ([0.86, 1, 1.1][c.width] + (c.tw.wide ? 0.08 : 0)), slide: (by - 0.5) * 0.36, inPoss, up: false }; }
    const d0 = LD20 + LS20 * a, fd = clamp((d0 - 10) / 20, 0, 1); let dl = d0 + ([-2.2, 0, 1.6][c.line] + 1.0 * c.mentality) * fd, up = false; const fr = 57.5 + 0.72 * a + [-5, 0, 3][prs(c)] + 1.2 * c.mentality;
    const fr2 = fr + [-3.5, 0, 2.5][c.line] * (0.4 + 0.6 * fd);          // the block moves as one: a deep line brings the forwards back with it, so it stays compact
    if (s.owner && players[s.owner.id].team !== team) { const pr = pressureOn(players[s.owner.id]); if (pr < UP12[c.line] && a > -22) { dl += [1.2, 1.75, 1.9][c.line]; up = true; } else if (dl > 16) dl -= DR20 * clamp((pr - 4) / 6, 0, 1); }   // step up when he is pressed, drop off when he has time to look up
    if (a < -12) dl -= (E21 ? (c.line === 0 ? CD21 : DP21) : 0.1) * (-12 - a); dl = clamp(dl, 5.5, E21 ? UC21 : 49); return { line: dl / W, len: clamp((fr2 - dl) / W, 0.1, 0.36) * (1 + 0.35 * (1 - c.eff)), wid: (36 - 0.14 * Math.max(0, -a)) / 49 * [0.93, 1, 1.07][c.width], slide: (by - 0.5) * 0.42, inPoss, up }; }
  function sty(p, k) { return E20 && p.st20 ? CH20 * (p.st20[k] || 0) : 0; }   // engine 20: what kind of player he is, -1 to 1 (FMA.style)
  var HAB;
  function ord(p, k) { const v = ord0(p, k); if (!E20 || v || !p.st20 || ord0(p, k === k.toUpperCase() ? k.toLowerCase() : k.toUpperCase())) return v; const h = (HAB || (HAB = { D: ["take", 1], d: ["take", -1], S: ["shoot", 1], s: ["shoot", -1], R: ["create", 1], r: ["create", -1], C: ["press", 1], c: ["press", -1], F: ["up", 1], f: ["up", -1] }))[k]; if (!h) return 0; let q = sty(p, k === "F" || k === "f" ? (group(p.role) === "ATT" ? "run" : "up") : (k === "R" || k === "r") && p.role === "CB" ? "build" : h[0]); if (k === "D" || k === "d") { if (p.role === "CB") q = Math.min(q, 0.7 * sty(p, "build")); } return Math.max(0, q * h[1]) * (k === "D" ? 0.55 : k === "d" ? 0.7 : 0.8); }
  function ord0(p, k) { const o = E19 && s.teams[p.team].orders; return o && o[p.id % 11] && o[p.id % 11].includes(k) ? 1 : 0; }   // engine 19: one player's own instructions: S/s shoot more or less, D/d run at men or keep it simple, F/f get forward or hold, R/r riskier or safer passes, C/c close down more or less
  function roleOf(p) { const r = s.teams[p.team].roles; return r ? r[p.id % 11] || "" : ""; }   // individual role of the player in this slot ("" = the default for his position)
  function home(p) {                                // cached for 5 ticks: the block only moves when it is recomputed
    if (p._ht === s.tick || (s.phase === "play" && p._ht != null && s.tick - p._ht < 5 && p._hp === s.lastTeam)) return { x: p._hx, y: p._hy };
    const h = home0(p); p._ht = s.tick; p._hp = s.lastTeam; p._hx = h.x; p._hy = h.y; return h;
  }
  function fkPlan(team) { const c = s.teams[team], rs = s.restart; if (!c.fk || c.fk.mode === "auto" || !rs) return null; return Math.abs(goalX(team) - s.ball.x) < 36 ? c.fk : null; }   // the team's free-kick routine, for free kicks in the attacking third
  function home0(p) {
    const r = right(p.team), c = s.teams[p.team], B = s.blk ? s.blk[p.team] : blockOf(p.team), b = s.ball;
    const slot = p.id % 11, oop = !B.inPoss && c.oop && FORMATIONS[c.oop] ? FORMATIONS[c.oop][slot] : null, bfx = oop ? oop[1] : p.fx, bfy0 = oop ? oop[2] : p.fy, bfy = E7 && c.tw.swap && /^(LW|RW|LM|RM)$/.test(p.role) ? 1 - bfy0 : bfy0;
    if (p.role === "GK") { if (E7 && B.inPoss && gkUp(p.team)) { const adv = r ? b.x / W : 1 - b.x / W, fg = 0.5 + 0.28 * clamp((adv - 0.45) * 2.5, 0, 1); return { x: (r ? fg : 1 - fg) * W, y: CY + (b.y - CY) * 0.3 }; }   /* engine 7: keeper joins the attack */ const fx = E20 ? clamp(11.5 + 0.28 * ((r ? b.x : W - b.x) - W / 2) + [-2, 0, 2][c.line] + (Math.abs((r ? b.x : W - b.x)) > 40 ? 4 * sty(p, "sweep") : 0), 2.5, 24) / W : clamp(B.line * 0.32, 0.015, 0.15);
      if (E6) { const ox = r ? 0 : W, L = hyp(b.x - ox, b.y - CY); if (E22 && CO22 && s.oo22 && s.oo22.team !== p.team && s.time - s.oo22.t < 0.4 && s.owner && L < 34) { const o = players[s.oo22.id], k = clamp(Math.min(L - 3.2, clamp(8.6 + 0.35 * (k16(p, "gtro") - MK16) + 0.25 * (k16(p, "gone") - MK16), 5, 13) * clamp((30 - L) / 12, 0.35, 1)), 1.5, 14) / L; return { x: ox + (b.x - ox) * k, y: CY + (b.y - CY) * k, rush: 1 }; }   /* engine 22: he comes out to make the goal small */
        if (L < 30 && L > 0.5) { const k = Math.min(E9 ? GKD9 : GKD6, L * 0.3) / L; return { x: ox + (b.x - ox) * k, y: CY + (b.y - CY) * k }; } }   // engine 6: near his goal the keeper stands on the line from the ball to the middle of the goal
      return { x: (r ? fx : 1 - fx) * W, y: CY + (b.y - CY) * 0.14 }; }
    let fx = B.line + (bfx - 0.18) / 0.56 * B.len, fy = 0.5 + (bfy - 0.5) * B.wid + B.slide;
    if (E21 && !B.inPoss && c.counter && (p.role === "ST" || p.role === "LW" || p.role === "RW")) fx += (p.role === "ST" ? CL21 : CL21 * 0.6) / W;   // engine 21: a side that waits to counter keeps its fast men high enough to be found
    if (E19 && !B.inPoss && p.role === "ST" && brave(p.team) < 0) fx += UP19 * Math.min(1.2, -brave(p.team)) * 1.3;   // engine 19: a side that sits deep leaves its forwards up as an outlet
    if (B.inPoss) {                                   // shape with the ball: wingers hold the width, full-backs push on, midfielders arrive late in the box
      const adv = (r ? b.x / W : 1 - b.x / W), run = clamp((adv - 0.5) * 2, 0, 1), g = group(p.role);
      if (E20 && WIDE.test(p.role) && g === "ATT") fy = 0.5 + (bfy - 0.5) * B.wid * ((b.y / H - 0.5) * (bfy - 0.5) >= -0.02 ? WN20 + 0.12 * sty(p, "cross") - 0.22 * Math.max(0, sty(p, "inside")) : WF20 - 0.12 * sty(p, "inside")) + B.slide;   // the near winger holds the width, the far one tucks in
      else if (WIDE.test(p.role) && g === "ATT") fy = bfy < 0.5 ? Math.min(fy, 0.06 + 0.1 * (1 - [0.3, 0.7, 1][c.width])) : Math.max(fy, 0.94 - 0.1 * (1 - [0.3, 0.7, 1][c.width]));
      if (E20) { if (/^(LB|RB|LWB|RWB)$/.test(p.role)) fx += (c.counter ? (E21 ? 0.9 : 0.4) : 1) * FB20 * [0.4, 0.7, 1, 1.25, 1.5][c.mentality + 2] * (1 + 0.75 * sty(p, "up")); }
      else if (/^(LB|RB|LWB|RWB)$/.test(p.role) && c.mentality >= 0 && !c.counter) { fx += 0.07 * run + 0.03 * c.mentality; fy = bfy < 0.5 ? Math.min(fy, 0.08) : Math.max(fy, 0.92); }
      if (/^(CM|AM)$/.test(p.role)) { fx += (E20 ? 0.05 : 0.12) * run * (1 + 0.5 * c.mentality); fy += (0.5 - fy) * 0.25 * run; }
      if (WIDE.test(p.role) && g === "ATT" && adv > 0.7) { if (Math.abs(b.y / H - bfy) > 0.35) { fy = bfy < 0.5 ? (E6 ? 0.5 - WIN6 : 0.38) : (E6 ? 0.5 + WIN6 : 0.62); fx += 0.06; } else if (Math.abs(b.y / H - bfy) > 0.15) { fy = bfy < 0.5 ? (E6 ? 0.39 - WIN6 : 0.27) : (E6 ? 0.61 + WIN6 : 0.73); fx += 0.04; } }   // in the final third the wingers come inside: far post when the ball is on the other flank, the channel when it is central
      if (p.role === "ST" && adv > 0.75 && Math.abs(b.y / H - 0.5) > 0.2) fy += (b.y / H < 0.5 ? -0.07 : 0.07);
      if (E7 && c.tw.wide && (WIDE.test(p.role) || /^(LB|RB)$/.test(p.role))) fy = bfy < 0.5 ? Math.min(fy, 0.04) : Math.max(fy, 0.96);   // exploit the width: hug the touchline   // the centre-forward attacks the near post and leaves the middle for runners   // ball on the far side: the winger comes in at the far post
      if (E19) fx += OF19 * run * (ord(p, "F") - 1.3 * ord(p, "f"));
      if (E22 && WB22) { const V = wing22(p.team); if (V.up != null) { if (p.id === V.up) { fx += WBU22 * V.amt; fy += ((V.side > 0 ? 0.93 : 0.07) - fy) * 0.7 * Math.min(1, V.amt); } else if (FBK.test(p.role)) { fx -= WBH22 * Math.min(1, V.amt); fy += (0.5 - fy) * 0.22 * Math.min(1, V.amt); }
          else if (p.id === V.cover) { fx -= 0.06 * Math.min(1, V.amt); fy += (0.5 + V.side * 0.2 - fy) * 0.45 * Math.min(1, V.amt); } else if (WIDE.test(p.role) && g === "ATT" && (bfy - 0.5) * V.side > 0 && V.amt > 0.5 && players[V.up].x * (r ? 1 : -1) > p.x * (r ? 1 : -1) - 9) fy += (0.5 + V.side * 0.2 - fy) * 0.5; } if (push22(p.team) === p.id) { fx = Math.max(fx, 0.8); fy = 0.53; } }
      const rl = roleOf(p);
      if (rl === "ob") { fx += 0.05 * run + 0.02; fy = bfy < 0.5 ? 0.06 : 0.94; } else if (rl === "ib") { fy = bfy < 0.5 ? 0.36 : 0.64; fx += 0.03 * run; } else if (rl === "db") fx -= 0.07 * run + Math.max(0, 0.03 * c.mentality);
      else if (rl === "dlp") fx -= 0.1 * run * (1 + 0.5 * c.mentality) + 0.02; else if (rl === "aps") fx += 0.05 * run; else if (rl === "w") { if (adv > 0.7) fy = bfy < 0.5 ? 0.08 : 0.92; }
      else if (rl === "tm") fx -= 0.03; else if (rl === "f9") fx -= 0.08; else if (rl === "poa") { fy += (0.5 - fy) * 0.6; fx += 0.02; }
      if (c.focus === 1 && g !== "DEF") fy += (fy < 0.5 ? -0.06 : 0.06); else if (c.focus === 2 && g !== "DEF") fy += (0.5 - fy) * 0.25;
      if (c.plays) for (const pl of c.plays) if (pl.slot === slot && adv > pl.from) { const w = clamp(0.45 + (adv - pl.from) * 1.6, 0, 0.92); fx += (pl.to[0] - fx) * w; fy += (pl.to[1] - fy) * w; }   // the manager's drawn run: once the ball is past where it starts, he heads for the zone drawn on the board
      p._br7 = null;
      if (E7 && c.br && c.br[slot] && (c.br[slot].post || c.br[slot].tm) && g !== "DEF" && adv > 0.66) {   // engine 7 box runs: near/far post or centre; attack the six-yard line early, or wait at the edge and arrive late
        const R7 = c.br[slot], side = b.y < CY ? -1 : 1, q = read7(p), since = blT(p.team), py = R7.post === 1 ? side * 3.2 : R7.post === 2 ? -side * 4.2 : R7.post === 3 ? 0 : null; let k = null;
        if (R7.tm === 2) { if (adv > 0.7 + (1 - q) * 0.08) k = 7; }                          // a poor reader of the game sets off late
        else if (R7.tm === 1) k = since >= 0.25 + (1 - q) * 1.3 ? 11 : 17;                       // late run: go when the ball is at the byline; the better the read, the sooner
        else if (adv > 0.75) k = 8;
        if (k != null) { fx = 1 - k / W; fy = (CY + (py != null ? py * (k > 12 ? 0.5 : 1) : (fy * H - CY) * (k > 12 ? 0.3 : 0.6))) / H; if (k < 12) p._br7 = s.time; } }
    }
    if (E20 && BD20) { const g20 = group(p.role), a20 = (r ? b.x : W - b.x) - W / 2;
      if (!B.inPoss && a20 < (E21 ? -BM21 : -24) && (g20 === "MID" || p.role === "LW" || p.role === "RW")) { const k = clamp((-a20 - (c.line === 0 ? 17 : c.line === 2 ? 27 : 24) + (E21 ? 24 - BM21 : 0)) / 14, 0, 1) * clamp((g20 === "MID" ? 0.75 : 0.3) + (c.line === 0 ? 0.15 : 0) - 0.08 * c.mentality, 0, 0.95) * BD20; fx += (13.5 / W - fx) * (fx * W > 13.5 ? k : 0); fy += (0.5 + (b.y / H - 0.5) * 0.35 + (bfy - 0.5) * 0.45 - fy) * k * 0.7; }          // midfield drops onto the edge of the box
      if (B.inPoss && a20 > 20 && p.role !== "ST" && g20 === "ATT" && (b.y / H - 0.5) * (bfy - 0.5) < 0.05) { const k = clamp((a20 - 20) / 12, 0, 1) * BD20; fx += (1 - 8 / W - fx) * k; fy += (0.5 + (bfy < 0.5 ? -0.09 : 0.09) - fy) * k; }
      if (B.inPoss && a20 > 26 && /^(CM|AM)$/.test(p.role) && (p.role === "AM" || (b.y / H - 0.5) * (bfy - 0.5) < 0.01) && c.mentality > -2) { const k = clamp((a20 - 26) / 12, 0, 1) * BD20 * (0.75 + 0.1 * c.mentality); fx += (1 - 13 / W - fx) * k; fy += (0.5 - fy) * k * 0.6; } }   // and the far midfielder arrives at the penalty spot   // the far winger attacks the back post
    let X = clamp(r ? fx : 1 - fx, 0.01, 0.99) * W;    // stay onside: nobody waits beyond the opponents' last line unless the ball is there
    if (E12 && s.line && s.line[p.team] !== null) { const d = r ? 1 : -1, L = line12(p); if (L !== null) { const sh12 = E20 ? OF20 * clamp(1 - 0.5 * f16(p, "run"), 0.4, 1.6) : SH12, lim = Math.max(L * d - sh12, b.x * d); if (X * d > lim) X = lim * d;
      if (B.inPoss && group(p.role) === "ATT" && roleOf(p) !== "f9" && (r ? b.x / W : 1 - b.x / W) > 0.35) { let dp = E20 && p.role === "ST" ? HD20 * clamp(Math.max(sty(p, "hold") - 0.5 * sty(p, "run"), 0.8 * sty(p, "create")), 0, 1) * clamp((L * d - b.x * d) / 14, 0, 1) : 0; if (E21 && dp) dp *= (r ? b.x / W : 1 - b.x / W) > 0.64 && Math.abs(b.y - CY) > 11 ? 0.1 : 1; X = Math.max(X * d - dp, Math.min(L * d - sh12 - dp, b.x * d + 30)) * d; if (dp > 1) fy += (b.y / H - fy) * 0.25 * dp / HD20; } } }   // engine 12: forwards hold the line and sit on the shoulder, reading it a moment late
    else if (s.line && s.line[p.team] !== null) { const d = r ? 1 : -1, lim = Math.max(s.line[p.team] * d - (I8 ? OM10 : 0.8), b.x * d); if (X * d > lim) X = lim * d;
      if (E9 && B.inPoss && p.role === "ST" && roleOf(p) !== "f9" && roleOf(p) !== "tm" && (r ? b.x / W : 1 - b.x / W) > 0.35) X = Math.max(X * d, Math.min(s.line[p.team] * d - (I8 ? OM10 : 1), b.x * d + 30)) * d; }   // engine 9: the centre-forward plays on the shoulder of the last defender and pins the centre-backs
    return { x: X, y: clamp(fy, 0.04, 0.96) * H };
  }
  function lane(fx, fy, tx, ty, team, speed) {        // chance an opponent cuts out a ball played from (fx,fy) to (tx,ty)
    const dx = tx - fx, dy = ty - fy, L = hyp(dx, dy) || 1e-6; let risk = 0;
    for (const o of on(1 - team)) {
      const u = clamp(((o.x - fx) * dx + (o.y - fy) * dy) / (L * L), 0.05, 1), px = fx + dx * u, py = fy + dy * u;
      if (E20) { const kb = 0.55 * WX[0], v0 = speed, z = 1 - kb * L * u / v0, tb = z > 0.05 ? nlog20(z) / kb : 6, ox = o.x + o.vx * 0.35, oy = o.y + o.vy * 0.35, od = hyp(o.x - fx, o.y - fy), cs = ((o.x - fx) * dx + (o.y - fy) * dy) / (od * L || 1);   // engine 20: the ball slows as it rolls, a defender has to read it and get going: what a pass is worth is what these players can really cut out
        let r = 1 / (1 + Math.exp((LT20 + run20(Math.max(0, hyp(ox - px, oy - py) - LX20), (o.pace || 7.5) * 0.95) - tb) * LK20)); if (od < 1.7 && cs > 0.64) r = Math.max(r, 0.75); else if (od < 3.4 && cs > 0.9) r = Math.max(r, 0.35); if (r > risk) risk = r; continue; }
      const tb = (L * u) / speed, to = 0.32 + Math.max(0, hyp(o.x - px, o.y - py) - 1.0) / (o.pace || 7.5);
      let r = 1 / (1 + Math.exp((to - tb) * 4.5));
      const od = hyp(o.x - fx, o.y - fy); if (od < 1.7 && ((o.x - fx) * dx + (o.y - fy) * dy) / (od * L || 1) > 0.64) r = Math.max(r, 0.85);   // a man right in front blocks it
      else if (I3 && od < 3.4 && ((o.x - fx) * dx + (o.y - fy) * dy) / (od * L || 1) > 0.86) r = Math.max(r, LB10);   // engine 10: a man set two or three metres in front closes the lane behind him
      if (r > risk) risk = r; }
    return E19 ? Math.min(0.97, risk * (1 + LN19 * Math.max(0, -brave(1 - team)))) : risk;
  }
  function threat(x, y, team) {                       // how dangerous it is to have the ball at (x, y): grows near goal and in the centre
    const gx = goalX(team), dx = Math.abs(gx - x), dy = Math.abs(y - CY);
    if (E20) return 0.012 + TM20 * Math.exp(-hyp(dx, dy * 1.2) / TD20) + 0.05 * (1 - dx / W);   // engine 20: the last thirty metres are worth reaching, not only the six-yard box
    return 0.012 + 0.42 * Math.exp(-hyp(dx, dy * 1.35) / 13) + 0.05 * (1 - dx / W);
  }
  function lw15(lon) { const x = Math.max(0, lon - 3) / 11; return x * Math.sqrt(x); }   // engine 15: how readily he tries from range (14 = 1)
  function sh15(p) { const f = p.fm15, dd = E16 ? p.d16 : p.e.sho - p.a.sho, ta = c => E16 ? 10 * TA16[p.team][c] : 0;   // engine 15: finishing, long shots, technique, composure on the day (engine 16: his whole day, tired legs included)
    return f ? { fin: clamp(f.fin + dd + ta("fin"), 1, 20), lon: clamp((f.lon || f.fin) + dd + ta("lon"), 1, 20), tec: clamp((f.tec || 10) + dd + ta("tec"), 1, 20), cmp: clamp((f.cmp || 10) + dd + ta("cmp"), 1, 20) } : { fin: p.e.sho, lon: p.e.sho, tec: p.e.dri, cmp: 10 }; }
  // ---- engine 16 helpers ----
  function fm16(src, role, a, id) { return FMA.ofPlayer({ pos: (src && src.role) || role, a, name: (src && (src.hk || src.name)) || "#" + id, age: src && src.age }).a; }   // a player given only his eight attributes gets the FM set the player screen shows
  function set16(p) { const f = p.fm15, q = p.q16 = {}, h = k => f[k] == null ? 10 : f[k]; for (const c in CTX16) { const w = CTX16[c]; let v = 0, n = 0; for (const k in w) { v += w[k] * h(k); n += w[k]; } q[c] = v / n; }
    if (E20) p.st20 = FMA.style(p.role, f);
    p.dy16 = (rand() - 0.5) * (20 - h("cons")) * 0.12 + (opts.big ? (h("imp") - 10) * 0.08 : 0); p.tem16 = h("tem"); p.inj16 = h("inj"); p.prs16 = h("prs"); p.d16 = 0; }   // consistency: how far his day can be from his level; important matches (opts.big)
  function init16() { for (const p of players) set16(p); const of = players.filter(p => p.role !== "GK"), gk = players.filter(p => p.role === "GK"), avg = (L, f) => L.reduce((x, p) => x + f(p), 0) / (L.length || 1);
    for (const c in CTX16) { const G = c.length === 4 && c[0] === "g", L = G ? gk : of; MQ16[c] = avg(L, p => p.q16[c]); MO16[c] = !G && OLD16[c] ? (avg(L, p => p.a[OLD16[c]]) - BASE) / 10 : 0;
      for (const t of [0, 1]) TA16[t][c] = G || /^(spd|acl|sta|nat)$/.test(c) ? 0 : (GT16 - 1) * (avg(L.filter(p => p.team === t), p => p.q16[c]) - MQ16[c]) / 10; }
    MK16 = avg(gk, p => p.a.kee);
    for (const t of [0, 1]) LD16[t] = clamp((Math.max(...players.filter(p => p.team === t).map(p => p.fm15.ldr == null ? 10 : p.fm15.ldr)) - BASE - 1) * 0.15, -0.3, 0.6);   // the captain: the best leader on the pitch lifts the side a little, more when behind
    for (const p of players) upd16(p, true); }
  function upd16(p, pre) { const diff = pre ? 0 : s.score[p.team] - s.score[1 - p.team];   // his level right now: home/morale/talks (already in p.e), his day, the captain, determination when behind, tired legs and heads, nerve late in a tight game
    p.d16 = clamp(p.e.pas - p.a.pas, -3, 3) + p.dy16 + LD16[p.team] * (diff < 0 ? 1 : 0.5) + (diff < 0 ? (p.q16.det - MQ16.det) * 0.12 : 0) + 0.5 * (p.mor7 || 0) - FT16 * Math.max(0, 0.8 - p.stam) + (!pre && s.time > 4500 && Math.abs(diff) <= 1 ? (p.prs16 - 10) * 0.04 : 0); }
  function com16(team) { const g = on(team).find(q => q.role === "GK"); return g ? (g.q16.gcom + g.d16 - MQ16.gcom) * 0.1 : 0; }   // a keeper who talks keeps his back line awake
  function ref16(team) { const R = opts.ref || {}, hm = opts.neutral ? -1 : opts.home == null ? 0 : opts.home; return clamp(1 + 0.25 * clamp(+R.strict || 0, -1, 1) + (hm < 0 ? 0 : (team === hm ? -0.15 : 0.15) * clamp(+R.home || 0, 0, 1)), 0.5, 1.6); }   // the referee (opts.ref): strict: -1 lets it go .. 1 whistles everything; home: 0..1 how far the crowd sways him
  function claim16(p) { const b = s.ball; let crowd = 0; for (const q of on(1 - p.team)) if (dist(q, p) < 2.2) crowd++;   // catch it or punch it: handling, his punching habit, bodies around him
    s.x16.claims[p.team]++; s.pending = null; s.offs = null; if (s.shot) s.shot.live = false; s.lastTouch = p.id; s.lastTeam = p.team; s.spRun = null;
    if (rand() < clamp(0.78 + 0.04 * (k16(p, "ghan") - MK16) - 0.02 * (p.q16.gpun - MQ16.gpun) - 0.12 * crowd, 0.15, 0.97)) { b.vx = b.vy = b.vz = 0; b.z = 0; b.x = p.x; b.y = p.y; s.held = { id: p.id, t: I6 ? GH10 : 1.4 }; }
    else { const d = right(p.team) ? 1 : -1, a = (rand() - 0.5) * 1.6, v = 11 + rand() * 6; b.vx = d * Math.cos(a) * v; b.vy = Math.sin(a) * v; b.vz = 5 + rand() * 3; p.cool = 0.9; s.x16.punches[p.team]++; } }
  function blk16(p) { const gx = goalX(p.team), dG = hyp(gx - p.x, CY - p.y) || 1; let n = 0; for (const o of on(1 - p.team)) { if (o.role === "GK") continue; const u = ((o.x - p.x) * (gx - p.x) + (o.y - p.y) * (CY - p.y)) / (dG * dG); if (u > 0 && u < 1 && hyp(p.x + (gx - p.x) * u - o.x, p.y + (CY - p.y) * u - o.y) < 1.7) n++; } return n; }   // defenders standing in the line of a shot
  function type16(p, mode) { const team = p.team, o = s.o16, lp = s.lp16;   // where a shot came from, as the match centre lists it
    if (mode === "penalty") return "pen"; if (mode === "freekick") return "fk";
    if (s.rb16 && s.rb16.team === team && s.time - s.rb16.t < 3) return "rebound";
    if (o && o.team === team && o.k === "corner" && s.time - o.t < 10) return "corner"; if (o && o.team === team && o.k === "freekick" && s.time - o.t < 8) return "setpiece";
    if (lp && lp.team === team && s.time - lp.t < 5 && lp.kind === "cross") return "cross"; if (lp && lp.team === team && s.time - lp.t < 6 && lp.lofted && lp.L > 30) return "long";
    if (s.wonTeam === team && s.wonAt != null && s.time - s.wonAt < 18 && s.wx16 != null && (right(team) ? s.wx16 / W : 1 - s.wx16 / W) < 0.58 && (!o || o.t < s.wonAt)) return "counter"; return "open"; }
  function shot16(p, mode, head, xg0, onT, yg, zg) { const team = p.team, ty = type16(p, mode), pr = pressureOn(p), ev = s.events[s.events.length - 1];   // the shot's own xG: place, kind of chance, the man on him, bodies in the way
    const xg = mode === "penalty" ? 0.76 : clamp(xg0 * XGK15 * XA16 * XG16[ty] * (head ? XG16.head : 1) * (pr < 1.2 ? 0.75 : pr < 2.2 ? 0.87 : pr < 3.5 ? 0.95 : 1) * (1 - 0.22 * Math.min(3, blk16(p))), 0.01, 0.95);
    s.stats.xg[team] += xg; ev.st = ty; ev.xg = Math.round(xg * 100) / 100; ev.out = onT ? "on" : "off";
    if (!onT && yg != null && ((Math.abs(yg - CY) < PITCH.goal / 2 + 0.14 && (zg == null || zg < 2.58)) && (Math.abs(yg - CY) >= PITCH.goal / 2 || zg >= 2.44))) { ev.out = "post"; s.x16.wood[team]++; }
    st15(team, xg); return ev; }
  function pressureOn(p) { let m = 1e9; for (const o of on(1 - p.team)) { const d = dist(o, p); if (d < m) m = d; } return m; }
  function assignMarks(team) {                        // every 5 ticks: each outfield player not pressing picks one opponent near his zone, greedy, no doubling up
    const mine = on(team).filter(p => p.role !== "GK"), opp = on(1 - team).filter(o => o.role !== "GK"), taken = new Set(), c = s.teams[team];
    const pairs = [];
    for (const p of mine) { const h = home(p); for (const o of opp) { const d = hyp(o.x - h.x, o.y - h.y) + (c.marking ? hyp(o.x - p.x, o.y - p.y) * 0.4 : 0); if (d < (c.marking ? 22 : 13)) pairs.push([d, p.id, o.id]); } }
    pairs.sort((a, e) => a[0] - e[0] || a[1] - e[1]); const out = {};
    for (const o of opp) { if (o.role !== "ST") continue; let cb = null, cd = 1e9; for (const p of mine) { if (p.role !== "CB" || out[p.id] != null) continue; const d = dist(p, o); if (d < cd) { cd = d; cb = p; } } if (cb && cd < 30) { out[cb.id] = o.id; taken.add(o.id); } }   // a centre-back always has the centre-forward
    if (E21 && MB21) { const own = goalX(1 - team), old = s.mb21 && s.mb21[team] || {}, now = {}, pr = s.press && s.press[team] ? s.press[team].ids : [];   // engine 21: in front of his own goal a defender guards a man, not a space. The most dangerous first, the nearest free defender takes him, keeps him, or passes him on when another is closer
      if (Math.abs(s.ball.x - own) < 42 && s.lastTeam !== team) { const dg = opp.filter(o => !(s.owner && s.owner.id === o.id) && Math.abs(o.x + o.vx * 0.5 - own) < MR21 && Math.abs(o.y - CY) < 19).sort((a, e) => hyp(a.x - own, a.y - CY) - hyp(e.x - own, e.y - CY) || a.id - e.id), used = {};
        for (const o of dg) { let b1 = null, v1 = 1e9; for (const p of mine) { if (used[p.id] || pr[0] === p.id || p.role === "ST") continue; const v = dist(p, o) + (Math.abs(p.x - own) > Math.abs(o.x - own) + 1 ? 3 : 0) - (old[p.id] === o.id ? 2.5 : 0) - (/B$/.test(p.role) ? 1.5 : 0); if (v < v1) { v1 = v; b1 = p; } }
          if (b1 && v1 < 14) { used[b1.id] = 1; now[b1.id] = o.id; if (out[b1.id] != null) taken.delete(out[b1.id]); for (const k in out) if (out[k] === o.id) delete out[k]; out[b1.id] = o.id; taken.add(o.id); } } }
      s.mb21 = s.mb21 || [{}, {}]; s.mb21[team] = now; }
    for (const [d, pid, oid] of pairs) { if (out[pid] != null || taken.has(oid)) continue; out[pid] = oid; taken.add(oid); }
    return out;
  }
  var ZONES = [[5.5, -2.5], [6, 2.5], [9.5, 0]];   // engine 5: where the defending side's best headers stand for a corner or crossed free kick (metres from the goal line, across)
  function zonal(defTeam) { const gx = goalX(1 - defTeam); return on(defTeam).filter(q => q.role !== "GK" && q.id !== (s.restart && s.restart.taker)).sort((x, y) => y.e.hea - x.e.hea || x.id - y.id).slice(0, DEFH); }
  function setRunners(team, R) {                  // who goes up for a set piece: engine 5 sends the best headers (centre-backs included); the best of them takes the run nearest the delivery
    const rest = on(team).filter(q => q.id !== s.restart.taker && (q.role !== "GK" || gkUp(team)));
    if (!E5) return rest.slice(-4);
    const top = rest.slice().sort((a, c) => c.e.hea - a.e.hea || a.id - c.id).slice(0, 4), spot = R.runs.map((r, k) => [hyp(r[0] - R.aim[0], r[1] - R.aim[1]), k]).sort((a, c) => a[0] - c[0]).map(x => x[1]), out = [];
    top.forEach((q, i) => { out[spot[i]] = q; }); return out; }
  function target(p) {                                // where a player wants to stand right now
    const b = s.ball, rs = s.restart, t = home(p);
    if (E22 && s.sp22 && s.sp22.go && s.phase === "play" && s.spRun && s.time < s.spRun.until && !s.owner) { const S = s.sp22, k = S.ids.indexOf(p.id);
      if (k >= 0) { if (s.time < S.go[k]) return { x: p.x + (S.start[k].x - p.x) * 0.3, y: p.y + (S.start[k].y - p.y) * 0.3 }; if (p.id === s.spRun.best && s.time > S.t0 + 0.25) { const hh = p.id === S.edge ? 0.4 : HC22, tt = Math.max(0, (b.vz + Math.sqrt(Math.max(0, b.vz * b.vz + 2 * 9.81 * (b.z - hh)))) / 9.81), V = pred21(tt); return { x: b.x + V[0] * tt, y: b.y + V[1] * tt }; } return S.end[k]; }
      const m = S.mk.indexOf(p.id); if (E23 && m >= 0 && S.ids[m] === s.spRun.best && S.ids[m] !== S.edge && s.time > S.t0 + 0.3 + 0.3 * (1 - clamp(0.5 + f16(p, "mrk"), 0, 1))) { const e = S.end[S.ids.indexOf(s.spRun.best)]; return { x: e.x - S.d * 0.3, y: e.y }; } if (m >= 0 && S.ids[m] != null) { const q = players[S.ids[m]], lag = clamp(0.32 + 0.35 * f16(p, "mrk"), 0.1, 0.6); return { x: q.x + q.vx * lag - S.d * 0.7, y: q.y + q.vy * lag }; } }   // engine 22: the runs are timed, and the markers go with their men
    if (E5 && s.spRun && s.phase === "play" && s.time < s.spRun.until && s.spRun.team !== p.team && s.spRun.dids.includes(p.id) && !s.owner) { const k = s.spRun.dids.indexOf(p.id), tt = Math.max(0, (b.vz + Math.sqrt(Math.max(0, b.vz * b.vz + 2 * 9.81 * (b.z - 1.9)))) / 9.81);
      const V = pred21(tt), lx = b.x + V[0] * tt, ly = b.y + V[1] * tt, gx = goalX(s.spRun.team), d = gx === 0 ? 1 : -1, z = (ZONES || [[5.5, -2.5], [6, 2.5], [9.5, 0]])[k] || [6, 0], zx = gx + d * z[0], zy = CY + (ly < CY ? -1 : 1) * z[1];
      return hyp(lx - zx, ly - zy) < ZR ? { x: lx, y: ly } : { x: zx, y: zy }; }   // zonal: hold the zone, attack the ball only if it drops into it
    if (E5 && s.spRun && s.phase === "play" && s.time < s.spRun.until && s.spRun.team === p.team && s.spRun.ids.includes(p.id) && !s.owner) {   // engine 5: attack the ball in flight: run to where it will come down to head height
      const k = s.spRun.ids.indexOf(p.id), hh = b.vz * b.vz + 2 * 9.81 * (b.z - 1.9) >= 0 ? 1.9 : 0.4, tt = Math.max(0, (b.vz + Math.sqrt(Math.max(0, b.vz * b.vz + 2 * 9.81 * (b.z - hh)))) / 9.81);   // when the ball comes down to head height
      const V = pred21(tt), lx = b.x + V[0] * tt, ly = b.y + V[1] * tt; if (p.id === s.spRun.best) return { x: lx, y: ly };   // the best header goes for the ball; the others attack their own zone and close in only if it drops near them
      const t2 = home(p); const rs0 = s.teams[p.team], R0 = rs0.corner; const run = R0.runs[k] || R0.runs[0], gx = goalX(p.team), d = gx === 0 ? 1 : -1, zx = gx + d * run[0], zy = CY + (ly < CY ? -1 : 1) * run[1] * -1;
      return hyp(lx - p.x, ly - p.y) < 4 ? { x: lx + (k - 1.5) * 0.6, y: ly } : { x: zx * 0.7 + lx * 0.3, y: zy * 0.7 + ly * 0.3 }; }
    if (s.phase !== "dead" || !rs) {
      const B = s.blk ? s.blk[p.team] : null, own = goalX(1 - p.team), dd = right(p.team) ? 1 : -1;
      if (B && !B.inPoss && p.role !== "GK") {        // without the ball: mark goal-side, or screen the lane to the ball
        if (E21 && MB21 && s.mb21 && s.mb21[p.team][p.id] != null) { const o = players[s.mb21[p.team][p.id]]; if (o && !o.off) { const ox = o.x + o.vx * 0.3, oy = o.y + o.vy * 0.3, gx = own - ox, gy = CY - oy, gl = hyp(gx, gy) || 1, bl = hyp(b.x - ox, b.y - oy) || 1; return { x: clamp(ox + gx / gl * MG21 + (b.x - ox) / bl * 0.35, 1, W - 1), y: oy + gy / gl * MG21 + (b.y - oy) / bl * 0.35, mk: o }; } }
        const oid = s.marks && s.marks[p.team] ? s.marks[p.team][p.id] : null, o = oid != null ? players[oid] : null;
        if (o && !o.off) { const gs = Math.abs(o.x - own) < 24 || (o.role === "ST" && Math.abs(o.x - own) < 45) ? 1.0 : 2.6, k = Math.abs(o.x - own) < 24 || (o.role === "ST" && p.role === "CB") ? 0.95 : /B$/.test(p.role) ? 0.9 : 0.65;
          const mx = o.x - dd * gs + (b.x - o.x) * 0.12, my = o.y + (b.y - o.y) * 0.12 + (CY - o.y) * 0.08;
          const km = E16 ? clamp(k + 0.3 * f16(p, "mrk"), 0.3, 1) : k; t.x = t.x + (mx - t.x) * km; t.y = t.y + (my - t.y) * km; }
        if (E20 && /B$/.test(p.role)) { let l8 = (right(p.team) ? B.line : 1 - B.line) * W - dd * (p.lag10 > s.time ? 2.5 : 0); if ((b.x - l8) * dd < 0) l8 = b.x - dd * 1.5; l8 = clamp(l8, 3, W - 3); const mk = o && !o.off && Math.abs(o.x - own) < Math.abs(l8 - own) + 1 ? o.x - dd * 0.8 : null; t.x = mk != null ? ((mk - l8) * dd < 0 ? Math.max(mk * dd, l8 * dd - 6) * dd : l8) : l8; }   // engine 20: the line follows the ball, not the forward; only a man running beyond it pulls a defender deeper
        else if (/B$/.test(p.role) && !(o && Math.abs(o.x - own) < 25)) { const lx = (right(p.team) ? B.line : 1 - B.line) * W; if (I8) { let l8 = lx - dd * (p.lag10 > s.time ? 2.5 : 0); if ((b.x - l8) * dd < 0) l8 = b.x - dd * 1.5; t.x = clamp(l8, 1, W - 1); } else t.x = t.x * 0.35 + lx * 0.65; }   // engine 10: one line, one depth; a man caught out by the step-up plays them onside; the line drops with a ball played behind it   // the back four stay in one line
        return t;
      }
      if (I5 && B && B.inPoss && p.role !== "GK" && s.atk10[p.team]) { const A = s.atk10[p.team]; if (lateRun(p)) return { x: A.x, y: A.y };
        if (A.hold === p.id) { const sp = (s.support && s.support[p.id]) || t, lim = b.x * dd - 5; return { x: sp.x * dd > lim ? clamp(lim * dd, 2, W - 2) : sp.x, y: sp.y + (CY - sp.y) * 0.25 }; } }   // the holding midfielder stays behind the ball
      if (B && B.inPoss && p.role !== "GK" && s.runs && s.runs[p.id]) { const rn = s.runs[p.id]; return { x: rn.x, y: rn.y }; }
      if (B && B.inPoss && p.role !== "GK" && s.support && s.support[p.id]) { const sp = s.support[p.id]; return { x: sp.x, y: sp.y }; }
      return t;
    }
    if (p.id === rs.taker) return { x: b.x, y: b.y };
    if (E22 && s.sp22) { const S = s.sp22, k = S.ids.indexOf(p.id); if (k >= 0) return S.start[k]; if (p.id === S.sh) return { x: S.gx + S.d * 5, y: b.y + S.far * 7.5 }; const m = S.mk.indexOf(p.id); if (m >= 0 && S.ids[m] != null) { const q = players[S.ids[m]]; return { x: q.x - S.d * 1.1, y: q.y + (CY - q.y) * 0.05 }; } }
    if (I7 && rs.type === "freekick" && p.team !== rs.team) { const Wl = rs.wall === undefined ? (rs.wall = wall10(rs)) : rs.wall;
      if (Wl) { const k = Wl.ids.indexOf(p.id); if (k >= 0) return Wl.pts[k]; if (p.role === "GK") return { x: goalX(rs.team) + (goalX(rs.team) === 0 ? 1 : -1), y: Wl.gkY }; } }
    if (rs.type === "kickoff") { const r = right(p.team); t.x = r ? Math.min(t.x, W / 2 - 1) : Math.max(t.x, W / 2 + 1);
      if (p.team !== rs.team && hyp(t.x - b.x, t.y - b.y) < 9.6) t.x = b.x + (r ? -9.6 : 9.6); return t; }
    if (rs.type === "penalty" && p.role !== "GK") { const gx = goalX(rs.team), d = gx === 0 ? 1 : -1;
      if (Math.abs(t.x - gx) < 22) t.x = gx + d * (22 + (p.num % 4) * 1.2); return t; }
    if (rs.type === "penalty" && p.team !== rs.team) return { x: goalX(rs.team) + (goalX(rs.team) === 0 ? 0.6 : -0.6), y: CY };
    if (p.team !== rs.team && rs.type !== "goalkick") {              // respect the distance
      const d = hyp(t.x - b.x, t.y - b.y), need = rs.type === "throw" ? 2.5 : 9.6;
      if (d < need) { const a = d < 0.01 ? (right(p.team) ? Math.PI : 0) : Math.atan2(t.y - b.y, t.x - b.x);
        t.x = clamp(b.x + Math.cos(a) * need, 1, W - 1); t.y = clamp(b.y + Math.sin(a) * need, 1, H - 1); }
    }
    if (E5 && p.team !== rs.team && (rs.type === "corner" || (rs.type === "freekick" && fkPlan(rs.team) && fkPlan(rs.team).mode === "cross"))) { const zs = zonal(p.team), k = zs.indexOf(p);
      if (k >= 0) { const gx = goalX(rs.team), d = gx === 0 ? 1 : -1, z = (ZONES || [[5.5, -2.5], [6, 2.5], [9.5, 0]])[k]; return { x: gx + d * z[0], y: CY + (b.y < CY ? -1 : 1) * z[1] }; } }
    const fkr = rs.type === "freekick" && p.team === rs.team ? fkPlan(rs.team) : null;
    if (fkr && fkr.mode === "cross") {                                   // runners follow the team's crossed free-kick routine
      const runners = setRunners(rs.team, fkr), k = runners.indexOf(p);
      if (k >= 0) { const run = fkr.runs[k], gx = goalX(rs.team), d = gx === 0 ? 1 : -1, far = b.y < CY ? 1 : -1;
        t.x = clamp(gx + d * run[0], 1, W - 1); t.y = clamp(CY + far * run[1], 1, H - 1); } }
    if (rs.type === "corner" && p.team === rs.team) {                   // runners follow the team's corner routine
      const runners = setRunners(rs.team, s.teams[rs.team].corner), k = runners.indexOf(p);
      if (k >= 0) { const run = s.teams[rs.team].corner.runs[k], gx = goalX(rs.team), d = gx === 0 ? 1 : -1, far = b.y < CY ? 1 : -1;
        t.x = clamp(gx + d * run[0], 1, W - 1); t.y = clamp(CY + far * run[1], 1, H - 1); } }
    return t;
  }

  function setRestart(type, team, x, y, wait) { if (E20 && type !== "kickoff" && type !== "penalty") wait *= DW20;
    const b = s.ball; Object.assign(b, { x: clamp(x, 0, W), y: clamp(y, 0, H), z: 0, vx: 0, vy: 0, vz: 0 });
    s.phase = "dead"; s.shot = null; s.offs = null; s.pending = null; s.held = null; s.owner = null;
    if (I6 && s.tick > 0) wait = RS10 * ({ goalkick: 28, corner: 32, throw: 13, freekick: 24, penalty: 60, kickoff: wait >= 6 ? 55 : wait / RS10 }[type] || wait);   // engine 10: restarts take as long as they do on a pitch
    flushSubs();
    const mine = on(team); let taker;
    const tk = s.teams[team].takers, named = k => { const p = tk && tk[k] >= 0 ? players[team * 11 + tk[k]] : null; return p && !p.off && p.role !== "GK" ? p : null; };   // the manager's chosen taker, if he is on the pitch
    if (type === "goalkick") taker = mine.find(p => p.role === "GK") || mine[0];
    else if (type === "kickoff") taker = mine.find(p => p.role === "ST") || mine[mine.length - 1];
    else if (type === "penalty") taker = named("pen") || mine.filter(p => p.role !== "GK").sort((a, c) => (E16 ? c.q16.pen - a.q16.pen : c.e.sho - a.e.sho) || a.id - c.id)[0] || mine[mine.length - 1];
    else if (type === "corner" && named("cor")) taker = named("cor");
    else if (type === "freekick" && named("fk") && Math.abs(goalX(team) - x) < 34) taker = named("fk");
    else if (E16 && type === "corner") taker = mine.filter(p => !/^(GK|CB|ST)$/.test(p.role)).sort((a, c) => c.q16.cor - a.q16.cor || a.id - c.id)[0] || mine[0];   // engine 16: the best corner and free-kick takers take them
    else if (E16 && type === "freekick" && hyp(goalX(team) - x, CY - y) < 30) taker = mine.filter(p => !/^(GK|CB)$/.test(p.role)).sort((a, c) => c.q16.fkk - a.q16.fkk || a.id - c.id)[0] || mine[0];
    else taker = mine.filter(p => p.role !== "GK").sort((a, c) => dist(a, b) - dist(c, b))[0] || mine[0];
    if (E22 && type !== "kickoff" && type !== "penalty") { const l = late22(team); if (l > 0) { wait *= 1.3; n22("slow", team); } else if (l < 0) wait *= 0.7; }
    s.restart = { type, team, taker: taker.id, timer: wait, indirect: false }; if (E22) { s.sp22 = null; if (type === "corner") plan22(type, team); }
  }

  function flushSubs() {
    for (const t of [0, 1]) { const c = s.teams[t];
      for (const q of c.queue.splice(0)) { const p = players[q.out], bn = c.bench[q.bench];
        if (!p || p.team !== t || p.off || !bn || bn.used || c.subsLeft <= 0) continue;
        log("sub", t, bn.num, bn.name); p.num = bn.num; p.name = bn.name; p.hk = bn.hk || ""; p.a = Object.assign({}, bn.a); if (E15) p.fm15 = bn.fm15 || null; if (E16 && !p.fm15) p.fm15 = fm16(bn, p.role, p.a, p.id); p.e = Object.assign({}, p.a); if (p.team === (opts.home == null ? 0 : opts.home) && !opts.neutral) for (const k in p.e) if (k !== "sta") p.e[k] = Math.min(20, p.e[k] + (E19 ? HB19 : (opts.engine || 2) >= 5 ? +(opts.hb5 || 0.35) : 0.35)); p.stam = 1; form(p, bn); if (E7) fresh7(p); if (E16) { set16(p); upd16(p); } p.pace0 = paceOf(p); p.yellow = 0; bn.used = true; c.subsLeft--; } }
  }
  function apply(i) {
    const c = s.teams[i.team]; if (!c) return;
    if (i.key === "oop") { c.oop = FORMATIONS[i.value] ? i.value : null; return; }
    if (E8 && i.key === "gkdist") { c.gkd8 = ["cb", "fb", "long"].includes(i.value) ? i.value : null; return; }   // engine 8: what the keeper does with the ball (short to centre-backs, to full-backs, long); null = his own judgement
    if (i.key === "calm") { const p = players[i.value | 0]; if (p && p.team === i.team) p.calm = true; return; }
    if (E7 && i.key === "shout") return shout(i.team, String(i.value));
    if (E7 && i.key === "tweak") { const v = i.value || {}; if (DUG7[v.k]) { c.tw[v.k] = !!v.on; dug(i); } return; }
    if (E7 && i.key === "eff") { c.eff = clamp(+i.value || 1, 0.6, 1.1); return; }
    if (E7 && i.key === "boxruns") { c.br = Array.isArray(i.value) ? i.value.slice(0, 11).map(x => { const w = String(x || "").split("-"); return { post: w.includes("near") ? 1 : w.includes("far") ? 2 : w.includes("centre") ? 3 : 0, tm: w.includes("late") ? 1 : w.includes("line") ? 2 : 0 }; }) : null; return; }
    if (E7 && ["mentality", "formation", "sub", "press"].includes(i.key)) dug(i);
    if (i.key === "talk") { const tone = clamp(i.value | 0, 0, 5), diff = s.score[i.team] - s.score[1 - i.team], moods = [];
      for (const p of on(i.team)) { const d = (p.talk || 0) * 0.4, mood = talkMood(p.hk || p.name, tone, diff), nd = mood * 0.4;
        for (const k in p.e) if (k !== "sta") p.e[k] = Math.min(20, Math.max(1, p.e[k] - d + nd)); p.talk = mood; moods.push(mood); }
      const avg = moods.reduce((x, y) => x + y, 0) / (moods.length || 1); log("talk", i.team, TONES[tone], avg > .3 ? "the players respond" : avg < -.2 ? "it falls flat" : "a mixed reaction"); return; }
    if (i.key === "formation" && FORMATIONS[i.value]) { c.formation = i.value; on(i.team).concat(players.filter(p => p.team === i.team && p.off)).forEach(p => { const f = FORMATIONS[i.value][p.id % 11]; p.role = f[0]; p.fx = f[1]; p.fy = f[2]; }); }
    else if (i.key === "mentality") c.mentality = clamp(i.value | 0, -2, 2);
    else if (["press", "tempo", "width", "passing", "line", "tackling"].includes(i.key)) c[i.key] = clamp(i.value | 0, 0, 2);
    else if (i.key === "focus") c.focus = clamp(i.value | 0, 0, 4);
    else if (i.key === "takers") { const v = i.value || {}, n = x => clamp(x == null ? -1 : x | 0, -1, 10); c.takers = { pen: n(v.pen), fk: n(v.fk), cor: n(v.cor) }; }
    else if (E19 && i.key === "orders") c.orders = Array.isArray(i.value) ? i.value.slice(0, 11).map(x => String(x || "").replace(/[^SsDdFfRrCc]/g, "").slice(0, 5)) : null;
    else if (i.key === "roles") c.roles = Array.isArray(i.value) ? i.value.slice(0, 11).map(x => String(x || "").slice(0, 4)) : null;
    else if (i.key === "counter" || i.key === "marking") c[i.key] = i.value ? 1 : 0;
    else if (i.key === "fk") { const v = i.value || {}; c.fk = { mode: ["cross", "shoot", "auto"].includes(v.mode) ? v.mode : "auto", runs: (Array.isArray(v.runs) ? v.runs : DEFAULT_CORNER.runs).slice(0, 4).map(r => [clamp(+r[0] || 8, 1, 20), clamp(+r[1] || 0, -18, 18)]), aim: [clamp(+(v.aim || [])[0] || 8, 2, 18), clamp(+(v.aim || [])[1] || 0, -16, 16)] };
      while (c.fk.runs.length < 4) c.fk.runs.push(DEFAULT_CORNER.runs[c.fk.runs.length]); }
    else if (i.key === "plays") c.plays = (Array.isArray(i.value) ? i.value : []).slice(0, 3).map(q => ({ slot: clamp(q.slot | 0, 1, 10), from: clamp(+q.from || 0.5, 0.3, 0.9), to: [clamp(+(q.to || [])[0] || 0.8, 0.3, 0.98), clamp(+(q.to || [])[1] || 0.5, 0.03, 0.97)] }));
    else if (i.key === "corner") c.corner = { runs: i.value.runs.slice(0, 4).map(r => [clamp(+r[0], 1, 20), clamp(+r[1], -18, 18)]), aim: [clamp(+i.value.aim[0], 2, 18), clamp(+i.value.aim[1], -16, 16)] }; if (E22 && i.key === "corner" && ["near", "far", "spot", "edge", "short", "mix"].includes(i.value.kind)) c.corner.kind = i.value.kind;
    else if (i.key === "sub") { c.queue.push({ out: i.value.out | 0, bench: i.value.bench | 0 }); if (s.phase === "dead") flushSubs(); }
  }
  function command(team, key, value) { const i = { tick: s.tick, team, key, value: JSON.parse(JSON.stringify(value)) }; s.inputs.push(i); apply(i); }

  function offsideIds(passer) {
    const d = right(passer.team) ? 1 : -1, b = s.ball;
    const opp = on(1 - passer.team).map(o => o.x * d).sort((a, c) => c - a);
    const second = opp.length > 1 ? opp[1] : -1e9, out = []; out.m = {};
    for (const q of on(passer.team)) {
      if (q === passer) continue; const qx = q.x * d;
      if (E12) { const mg = qx - Math.max(b.x * d, (W / 2) * d, second); if (mg > LV12) { out.push(q.id); out.m[q.id] = Math.round(mg * 100) / 100; } continue; }   // engine 12: Law 11.1: nearer the goal line than both the ball and the second-last opponent, in their half; level (within 2 cm) is onside
      if (qx > b.x * d + 0.01 && qx > (W / 2) * d && qx > second + 0.01) out.push(q.id);
    }
    if (E12) out.lx = second * d;
    return out;
  }

  function awardFoul(offender, x, y, sev) {
    const victim = 1 - offender.team; s.stats.fouls[offender.team]++;
    const r = rand(); let red = r < 0.002;
    if (!red && r < (E9 ? (offender.yellow ? 0.05 + 0.1 * (sev || 0) : 0.12 + (sev || 0)) * (E16 ? clamp(1 + (10 - offender.tem16) * 0.04, 0.6, 1.5) * (1 + 0.3 * clamp(+(opts.ref || {}).strict || 0, -1, 1)) : 1) : 0.17)) { offender.yellow++; s.stats.yellow[offender.team]++; log("yellow", offender.team, offender.num); s.stop[s.half - 1] += 20; if (offender.yellow >= 2) red = true; }
    if (red) { offender.off = true; offender.vx = offender.vy = 0; s.stats.red[offender.team]++; log("red", offender.team, offender.num); s.stop[s.half - 1] += 30; }
    const gx = goalX(victim), inBox = Math.abs(x - gx) < PITCH.box && Math.abs(y - CY) < PITCH.boxH / 2;
    if (inBox) { log("penalty", victim, 0); setRestart("penalty", victim, gx + (gx === 0 ? PITCH.spot : -PITCH.spot), CY, 5); }
    else setRestart("freekick", victim, x, y, 3.5);
  }

  function xgOf(x, y, team) {
    const dx = Math.abs(goalX(team) - x), dy = Math.abs(y - CY), d = hyp(dx, dy);
    const a = Math.atan2(PITCH.goal * dx, dx * dx + dy * dy - (PITCH.goal / 2) ** 2);
    return clamp(0.66 * Math.max(0, a) * Math.exp(-d / 14), 0.01, 0.95);
  }

  function options(p, mode) {                         // every ball the player could play now, each with a value: what we gain if it works minus what we risk if it doesn't
    const team = p.team, c = s.teams[team], d = right(team) ? 1 : -1, risk = (E23 && c.mentality === -2 ? ((s.wonAt != null && s.time - s.wonAt < 9 && s.wonTeam === team) || (right(team) ? p.x : W - p.x) > W * 0.6 ? 1.2 : 1.6) : [1.7, 1.5, 1.3, 1.12, 0.95][c.mentality + 2]) * (E9 ? RK9 : 1) * (E19 ? 1 - (1 - OR19) * ord(p, "R") + 0.45 * ord(p, "r") : 1), out = [];
    const maxLen = mode === "goalkick" ? 62 : mode === "throw" ? (E16 ? clamp(24 + 22 * f16(p, "thw"), 16, 36) : 24) : (E20 ? [36, 52, 64] : [30, 40, 54])[c.passing] + (E7 && c.tw.long && !mode ? 12 : 0), here = threat(p.x, p.y, team);
    let ex21 = 0; if (E21 && !mode && (c.counter || s.wonTeam === team)) { let n = 0; for (const o of on(1 - team)) if (o.role !== "GK" && (o.x - p.x) * d > 1) n++; ex21 = clamp((7 - n) / 3, 0, 1); }   // engine 21: a counter is on when few of them are behind the ball, and only a ball that arrives is worth playing
    let cr21 = 0; const dF21 = (goalX(team) - p.x) * d; if (E21 && !mode) for (const o of on(1 - team)) if (hyp(o.x - p.x, o.y - p.y) < 15) cr21++;
    const myRole = roleOf(p), fwdB = (myRole === "bpd" || myRole === "dlp" ? 0.0006 : myRole === "nn" ? -0.0004 : 0) + (E19 ? 0.0006 * (ord(p, "R") - ord(p, "r")) : 0), urg = urgency(team), myPr = pressureOn(p), K = keepVal(c), counter = (c.counter || E19 && (brave(team) < -0.25 || brave(1 - team) > 0.45)) && s.wonAt != null && s.time - s.wonAt < 6 && s.wonTeam === team;
    for (const q of on(team)) {
      if (q === p || (s.offs && false)) continue; const dd = dist(q, p); if (dd < 4.5 || dd > maxLen) continue;
      const fwd = (q.x - p.x) * d; if (mode === "kickoff" && fwd > 1) continue;
      const offs = fwd > 0 && s.line && s.line[team] !== null && q.x * d > Math.max(s.line[team] * d, p.x * d) + (E20 ? -0.25 : 0.3);   // would be offside
      if (offs && mode !== "throw" && mode !== "goalkick") continue;
      if (E22 && !mode && OVR22 && fwd > 4 && (group(q.role) === "ATT" || q.role === "AM" || (s.runs && s.runs[q.id]))) { const O = over22(p, q, d); if (O) { const u = O.ps * (threat(O.tx, O.ty, team) * 1.1 + K + OVR22 * (1 + 1.2 * brave(1 - team)) * (c.passing === 2 ? 1.5 : c.passing === 0 ? 0.7 : 1) * clamp(1 + 0.5 * f16(p, "see"), 0.6, 1.5)) - (1 - O.ps) * (threat(O.tx, O.ty, 1 - team) * 0.6 + K) * risk * 0.85; out.push({ q, tx: O.tx, ty: O.ty, L: O.L, ps: O.ps, u, kind: "over", lofted: true, loft: O.loft, th: O.th, speed: 15 }); } }   // rule 1
      for (const through of (group(q.role) !== "DEF" && fwd > 4 && !mode ? [false, true] : [false])) {
        const rn = (s.runs && s.runs[q.id]) || (I5 ? lateRun(q) : null);
        let tx = q.x + q.vx * 0.45, ty = q.y + q.vy * 0.45;
        if (through) { const ax = rn ? rn.x : q.x + d * 9, ay = rn ? rn.y : q.y + (CY - q.y) * 0.15, k = 7 / (hyp(ax - q.x, ay - q.y) || 1); tx = clamp(q.x + (ax - q.x) * Math.min(1, k), 2, W - 2); ty = clamp(q.y + (ay - q.y) * Math.min(1, k), 2, H - 2); }
        const L = hyp(tx - p.x, ty - p.y);
        for (const lofted of (L > 34 ? [true] : L > 20 ? [false, true] : [false])) { const speed = lofted ? 15 : E20 ? clamp(PV20 * L * WX[0] + 8, 10, 24) : E9 ? clamp(0.45 * L * WX[0] + 8, 9, 22) : clamp(0.55 * L * WX[0] + 7, 9, 27);
        let ps = 1 - (lofted ? lane(p.x + (tx - p.x) * 0.75, p.y + (ty - p.y) * 0.75, tx, ty, team, 11) : lane(p.x, p.y, tx, ty, team, E20 ? speed : (speed + 7) / 2));
        if (through) { let race = 1e9; for (const o of on(1 - team)) race = Math.min(race, hyp(o.x - tx, o.y - ty) / (o.pace || 7.5)); const mine = hyp(q.x - tx, q.y - ty) / (q.pace || 7.5) + 0.2; ps *= 1 / (1 + Math.exp((mine - race) * 3)); }
        let pr = 1e9; for (const o of on(1 - team)) pr = Math.min(pr, hyp(o.x - tx, o.y - ty)); ps *= (pr < 1.2 ? 0.72 : pr < 2.5 ? 0.88 : 1) * (myPr < 1.3 ? 0.85 : myPr < 2.2 ? 0.94 : 1);
        ps *= (lofted ? (E20 ? LP20 : 0.74) : 1) - (lofted ? 0.14 : 0.04) * (1 - (E5 ? PASJ : 0.6) * F(p.e.pas)) * (L / 30);   // engine 5: good passers no longer overrate their long balls
        let u = ps * (threat(tx, ty, team) * (through ? (E10 ? TB10 * (E16 ? clamp(1 + 0.3 * f16(p, "see"), 0.7, 1.4) : 1) : 1.12) : 1) + K) - (1 - ps) * (threat(tx, ty, 1 - team) + K) * risk + (E19 && through ? TB19 * brave(1 - team) : 0);
        if (c.passing === 0) u += L < 17 ? 0.006 : L > 28 ? -0.012 : 0; else if (c.passing === 2) u += L > 24 ? 0.008 : 0;
        if (c.focus === 1) u += Math.abs(ty - CY) > 18 ? 0.006 : 0; else if (c.focus === 2) u += Math.abs(ty - CY) < 14 ? 0.006 : 0; else if (c.focus === 3) u += ty < CY ? 0.006 : 0; else if (c.focus === 4) u += ty > CY ? 0.006 : 0;
        u += (tx - p.x) * d * (PROG * (E9 ? PG9 : 1) * (E10 ? PG10 : 1) * (E20 ? PG20 : 1) * (1 + 0.15 * c.mentality) + 0.0025 * urg + fwdB);
        if (E20 && !mode) u += SP20 * ps * clamp((pr - 2) / 6, 0, 1) - SB20 * clamp((SL20 - L) / 8, 0, 1);   // engine 20: the free man is worth finding; a five-metre pass moves nobody
        if (E21 && !mode && WB21 && dF21 < 45 && Math.abs(ty - CY) > 17 && WIDE.test(q.role) + /B$/.test(q.role) && (tx - p.x) * d > -4) u += WB21 * clamp(1.25 + 1.1 * big21(team), 0.5, 2.8) * ps * clamp((pr - 1.5) / 4, 0, 1);   // engine 21: get it wide where there is room, for the cross or the cut-back
        if (E21 && !mode && L > 24) u += SW21 * (E22 ? 0.85 : 1) * ps * clamp((pr - 3) / 6, 0, 1) * clamp((cr21 - 1) / 3, 0, 1) * (0.5 + 0.5 * clamp((Math.abs(ty - p.y) - 12) / 18, 0, 1)) * (1 + 0.4 * f16(p, "see"));   // engine 21: they are all on this side; the free man is on the other
        if (E21 && !mode && lk21(q, p)) u += LNK21 * ps * (LV21 ? clamp(0.6 + 0.4 * link21(team, p, q, myPr), 0.6, 1.5) : 1);                      // the return ball of a one-two, the third man, the overlap
        if (E21 && !mode && !lofted && s.rc21 && s.rc21.id === p.id && s.time - s.rc21.t < 1.6 && myPr < 4 && L > 4 && L < 17 && (tx - p.x) * d < 2 && pr > 3) u += LAY21 * ps * clamp((pr - 2) / 4, 0, 1);   // the lay-off: back to goal, set it first time for a man who faces it
        if (E9 && !mode) { const x9 = xgOf(tx, ty, team); if (x9 > 0.07) u += (E21 ? SQ21 : 1) * STB9 * ps * x9 * (I2 ? SQ10 * (I5 && lateRun(q) ? LRB10 : 1) : q.role === "ST" ? 1.6 : 1); }   // engine 9: the final ball to a man in a scoring position, the centre-forward first                 // urgency: every metre forward counts a little
        if (counter) u += Math.max(0, (tx - p.x) * d) * (E21 ? CC21 * ps * ps * ex21 : 0.0011);
        if (E20 && !mode && !through) { if (q.role === "ST") { const h = Math.max(0, sty(q, "hold")); u += HU20 * h * clamp((q.x - p.x) * d / 14, 0, 1) * (lofted ? 1.25 : 1) + (pr < 2.5 ? 0.007 * h : 0); } else if (group(q.role) === "MID" || q.role === "CB") u += PM20 * sty(q, q.role === "CB" ? "build" : "create") * ps;   // look for the target man, and for the man who makes the team play
          if (p.hu20 && s.time - p.hu20 < 5 && L < 20 && (group(q.role) === "MID" || WIDE.test(q.role))) u += LO21 * (1 + clamp(q.vx * d / 4, 0, 1)); }   // the lay-off to a man coming on to it
        if (E16 && mode === "throw" && L > 22) u += 0.03 * ps * (threat(tx, ty, team) > 0.08 ? 1 : 0.15);   // engine 16: a long throw into the box is a weapon for the man who has one
        if (mode === "goalkick" && p.role === "GK") u += c.passing === 2 ? (L > 35 ? 0.02 : 0) : c.passing === 0 ? (L < 25 ? 0.02 : 0) : 0;
        let cut = false; if (E7) { const gx = goalX(team);
          if (c.tw.urgent) u += 0.15 * (1 - ps) * (threat(tx, ty, 1 - team) + K) * risk + (tx - p.x) * d * PROG * 0.8;   // more urgency: risk matters less, every metre forward more
          if (c.tw.long) u += L > 26 ? 0.008 + (lofted ? 0.004 : 0) + (mode === "goalkick" ? 0.02 : 0) : -0.003;
          if (c.tw.wide) u += Math.abs(ty - CY) > 18 ? 0.006 : 0;
          if (!mode && !lofted && c.br && c.br[q.id % 11] && c.br[q.id % 11].tm === 1 && Math.abs(p.x - gx) < 12 && Math.abs(p.y - CY) > 7 && (tx - p.x) * d < 0 && Math.abs(tx - gx) > 5 && Math.abs(tx - gx) < 18 && Math.abs(ty - CY) < 10) { u += CB7 * xgOf(tx, ty, team); cut = true; } }   // cut-back from the byline to a man told to arrive late
        if (E8 && X8 & 2) { if (lofted || through) ps = clamp(ps * (1 + (E16 ? 0.2 * f16(p, "see") : 0.12 * F(p.e.pas))), 0, 1);   // engine 8: a good passer lands his long and through balls
          if (lofted && !through && !mode) u -= (E20 ? LB20 : 1) * LOB8 * clamp((L - 22) / 18, 0, 1) * (1 - 0.5 * clamp((E16 ? f16(p, "see") : F(p.e.pas)) + 0.5, 0, 1)) * (threat(tx, ty, team) > 0.08 ? 0.4 : 1);   // no hopeful long balls unless it reaches a dangerous place
          if (!E20 && !lofted && L > 7 && L < 22) u += 0.0015 * ps;                                           // short, safe combinations
          if (!lofted && Math.abs(ty - p.y) > 4 && Math.abs(tx - p.x) > 3) u += 0.001 * ps;        // diagonal over flat or straight balls
          if (mode === "goalkick" && p.role === "GK") { const g8 = c.gkd8, cbq = q.role === "CB", fbq = /^(LB|RB|LWB|RWB)$/.test(q.role);
            if (g8 === "long") u += lofted && L > 35 && group(q.role) !== "DEF" ? 0.03 : 0;
            else if (g8 === "cb" || g8 === "fb") u += !lofted && (g8 === "cb" ? cbq : fbq) ? 0.03 * ps : 0;
            else if (c.passing !== 2 && !lofted && group(q.role) === "DEF" && ps > 0.8 && !(E7 && c.tw.long)) u += 0.012 + 0.0015 * F(p.e.pas) * 10; } }   // the keeper plays out short when it is on, or as instructed   // the keeper plays out short when it is on
        out.push({ kind: through ? "through" : "pass", q, tx, ty, L, lofted, speed, ps, u, cut });
      } }
    }
    return out;
  }
  function urgency(team) {                           // sterile possession at the back makes a team impatient: after ~10 s without crossing halfway, forward balls get more attractive
    const adv = right(team) ? s.ball.x / W : 1 - s.ball.x / W; s.prog = s.prog || [0, 0]; if (adv > (E20 ? UA20 : 0.5) || s.lastTeam !== team) s.prog[team] = s.time; return clamp((s.time - s.prog[team] - 10) / 15, 0, 1); }
  function space19(team) { const b = brave(1 - team), own = brave(team); return Math.max(0.45, 1 + RB19 * b) * (s.wonTeam === team && s.wonAt != null && s.time - s.wonAt < 8 ? 1 + BK19 * Math.max(0, -own) + 0.5 * Math.max(0, b) : 1); }   // engine 19: a high line, a high press and an attacking plan leave grass behind them, most of all in the seconds after the ball is lost; a side that sits deep breaks into it
  function keepVal(c) { return (E22 && late22(s.teams.indexOf(c)) > 0 ? 1.3 : 1) * KV * (E10 ? KV10 : 1) * (E19 ? [1.1, 1, 1, 0.9, 0.8] : [1.25, 1.12, 1, 0.9, 0.8])[c.mentality + 2] * [1.15, 1, 0.85][c.tempo] * (E7 && c.tw.urgent ? 0.8 : 1) * (E19 && s.wonAt != null && s.time - s.wonAt < 7 && s.wonTeam === s.teams.indexOf(c) ? 1 - KC19 * clamp(Math.max(-brave(s.wonTeam), brave(1 - s.wonTeam)), 0, 1) : 1); }   // what simply keeping the ball is worth: patient, careful teams value it more
  function choose(p, mode) {
    const team = p.team, c = s.teams[team], gx = goalX(team), d = right(team) ? 1 : -1, grp = group(p.role), pressure = pressureOn(p), dGoal = hyp(gx - p.x, CY - p.y);
    const opts = options(p, mode); let best = null; if (E16) { const de = DE16 * clamp(1 - 1.5 * f16(p, "pck"), 0.25, 2.5) * (1 + 2 * (1 - c.eff)); for (const o of opts) o.u += (rand() - 0.5) * de; }   // engine 16: decisions: a poor decision-maker misjudges every ball he could play
    for (const o of opts) if (!best || o.u > best.u) best = o;
    if (best) best.u += rand() * 0.012 * (1 - 0.5 * (E16 ? f16(p, "pck") : F(p.e.pas))) * (E7 ? (1 + 2 * (1 - c.eff)) * (1 - 0.3 * p.cmp7) : 1);                // a little human error in picking
    if (!mode || mode === "freekick") {
      if ((dGoal < 32 || (E7 && !mode && dGoal < 50 && netEmpty(1 - team))) && !(mode === "freekick" && s.restart && s.restart.indirect)) {
        const xg = xgOf(p.x, p.y, team) * (E7 && netEmpty(1 - team) ? 3 : 1) * (1 + 0.5 * F(p.e.sho)) * (E9 ? (pressure < 1.2 ? 0.72 : pressure < 2.2 ? 0.85 : pressure < 3.5 ? 0.93 : 1) : pressure < 1.2 ? 0.5 : pressure < 2.2 ? 0.7 : pressure < 3.5 ? 0.85 : 1);
        let block = 0; for (const o of on(1 - team)) { if (o.role === "GK") continue; const u = ((o.x - p.x) * (gx - p.x) + (o.y - p.y) * (CY - p.y)) / (dGoal * dGoal); if (u > 0 && u < 1 && hyp(p.x + (gx - p.x) * u - o.x, p.y + (CY - p.y) * u - o.y) < 1.7 + 0.4 * Math.max(0, -s.teams[1 - team].mentality)) block += 0.3; }
        const su = -(1 - xg) * keepVal(c) * 0.75 + xg * (1 - Math.min(0.7, block)) * (1 + 0.05 * c.mentality) * (I2 ? SU10 : p.role === "ST" ? 1.15 : grp === "DEF" ? 0.55 : 1) + (s.forceShot ? 0.05 : 0) + (mode === "freekick" ? (dGoal < 27 ? 0.02 : -1) : 0);
        if (s.dbg) s.dbg.push({ via: s.via, car: s.owner ? +s.owner.carried.toFixed(1) : -1, d: Math.round(dGoal), xg: +xg.toFixed(3), su: +su.toFixed(3), bu: best ? +best.u.toFixed(3) : null, n: opts.length, pr: +pressure.toFixed(1), blk: block, raw: xgOf(p.x, p.y, team), mode: mode || "" });
        const thr = (p.role === "ST" ? (E6 ? THS6 : 0.14) : grp === "ATT" ? (E6 ? THW6 : 0.11) : grp === "MID" ? 0.105 : 0.17) - 0.005 * c.mentality - (E7 && c.tw.urgent ? 0.012 : 0) + ({ "if": -0.015, poa: -0.03, dlp: 0.03, f9: 0.02, w: 0.012, aps: -0.012, tm: 0.01 }[roleOf(p)] || 0) + (s.owner && s.owner.id === p.id ? s.owner.rs : rand()) * 0.035 + (mode === "freekick" ? -0.05 : 0);
        if (E9) { const xe = xg * (1 - Math.min(0.7, block)), rs9 = s.owner && s.owner.id === p.id ? s.owner.rs : rand(), st9 = p.role === "ST";
          const t9 = (I2 ? (E22 ? TS22 : 1) * TH10 * (E14 ? TH14 : 1) * (E20 ? TH21 : 1) * (E16 ? TH16 * clamp(1 + 0.3 * f16(p, "pck"), 0.7, 1.3) : 1) : (st9 ? 0.07 : grp === "ATT" ? 0.125 : grp === "MID" ? 0.085 : 0.16) * TH9) - 0.005 * c.mentality - (c.tw.urgent ? 0.012 : 0) + ({ "if": -0.015, poa: -0.02, dlp: 0.03, f9: 0.02, w: 0.012, aps: -0.012, tm: 0.01 }[roleOf(p)] || 0) + rs9 * 0.03 + (mode === "freekick" ? -0.03 : 0) + (E19 ? OS19 * (1.4 * ord(p, "s") - ord(p, "S")) : 0);
          let mate = 0, ms = 0, mo = null; for (const o of opts) if (!o.lofted && o.ps > 0.6) { const v = o.ps * xgOf(o.tx, o.ty, team); mate = Math.max(mate, v * (!I2 && o.q.role === "ST" ? 1.2 : 1)); if ((I2 || o.q.role === "ST") && v > ms) { ms = v; mo = o; } }
          if (!mode && mo && (I2 ? ms > MS10 * (E16 ? clamp(1 - 0.4 * f16(p, "tea"), 0.6, 1.5) : 1) * xe && ms > 0.06 : !st9 && grp === "ATT" && ms > WM9 * xe && ms > 0.06)) return mo;   // a winger squares it when the centre-forward is free in front of goal   // a team-mate in a clearly better place gets the ball instead
          if (!mode && (I2 || grp !== "DEF") && dGoal > 15 && dGoal < 29 && Math.abs(p.y - CY) < 15 && pressure > 1.2 && block < 0.6 && mate < 0.12 && s.owner && s.owner.id === p.id && rs9 < LS9 * (I2 ? LS10 * (E14 ? LS14 : 1) * (E20 ? LS21 : 1) : st9 ? 0.55 : grp === "MID" ? 1.3 : 0.6) * (E15 ? LS15 * (E16 ? LS16 * clamp(1 + 0.3 * f16(p, "fla"), 0.6, 1.4) : 1) * lw15(sh15(p).lon) * (E19 ? 1 + 0.9 * ord(p, "S") - 0.75 * ord(p, "s") : 1) : 1 + 0.5 * F(p.e.sho))) { s.x9.far[team]++; return { kind: "shoot", u: su }; }   // an effort from the edge of the box when there is room
          if (!best || (xe > t9 && mate < xe * (I2 ? MT10 : st9 ? 1.7 : 1.15))) return { kind: "shoot", u: su }; }
        else if (!mode && best && grp !== "DEF" && p.role !== "ST" && dGoal > 11 && dGoal < (E6 && grp === "MID" ? 30 : 27) && pressure > (E6 && grp === "MID" ? 1.9 : 2.2) && block < 0.3 && s.owner && s.owner.id === p.id && s.owner.rs < (0.04 + 0.04 * F(p.e.sho)) * (E6 && grp === "MID" ? LS6 : 1)) return { kind: "shoot", u: su };   // a go from distance when given room
        if (!E9 && (!best || (xg * (1 - Math.min(0.7, block)) > thr && su > best.u * (E6 && p.role !== "ST" ? SQ6 : 0.8)))) return { kind: "shoot", u: su };
      }
      const am21 = E21 ? big21(team) : 0, wideNow = Math.abs(p.y - CY) > 14 && Math.abs(p.x - gx) < 24 + (E21 ? 3 + 8 * clamp(am21, 0, 1) : 0);   // engine 21: with a big man in the middle he crosses from deeper too
      if (!mode && wideNow) { let n = 0, hea = 0, hi21 = -0.6; for (const q of on(team)) if (q !== p && !(E21 && s.line && s.line[team] != null && q.x * (gx > W / 2 ? 1 : -1) > Math.max(s.line[team] * (gx > W / 2 ? 1 : -1), p.x * (gx > W / 2 ? 1 : -1)) + 0.4) && Math.abs(q.x - gx) < (E21 ? 19 : 16) && Math.abs(q.y - CY) < 14) { n++; hea = Math.max(hea, q.e.hea); if (E21) hi21 = Math.max(hi21, air21(q)); }
        const cu = Math.min(0.075, 0.019 * n) * (1 + 0.25 * F(hea)) * (1 + (E16 ? 0.35 * f16(p, "crs") : (E5 ? 0 : 0.3) * F(p.e.pas))) + (c.focus === 1 ? 0.01 : 0) + (roleOf(p) === "w" || roleOf(p) === "ob" ? 0.02 : 0) + keepVal(c) * 0.3 + (E7 && c.tw.wide ? 0.012 : 0) + (E10 ? CR10 : 0) + (E16 ? CR16 : 0) + (E21 ? XB21 + XE21 + AH21 * hi21 : 0) + (E20 ? XB20 + WD20 * (WIDE.test(p.role) || /B$/.test(p.role) ? sty(p, "cross") - 0.6 * Math.max(0, sty(p, "inside")) : 0) : 0);
        if (s.dbgC) s.dbgC.push([n, +cu.toFixed(3), best ? +best.u.toFixed(3) : null, +pressure.toFixed(1), best ? best.kind : "", best && best.q ? best.q.role : ""]); if (n && (!best || cu > best.u)) return { kind: "cross", u: cu }; }
      if (!mode && Math.abs(p.x - goalX(1 - team)) < 22 && pressure < 2.6 && (!best || best.u < 0)) return { kind: "clear", u: 0 };
    }
    return best || { kind: "clear", u: -1 };
  }
  function carryDir(p) {                              // the best direction to run with the ball: space ahead, towards danger
    const team = p.team, d = right(team) ? 1 : -1; let bd = null, bu = -1e9;
    for (let k = -3; k <= 3; k++) { const a = (d > 0 ? 0 : Math.PI) + k * 0.42, tx = clamp(p.x + Math.cos(a) * 7, 1, W - 1), ty = clamp(p.y + Math.sin(a) * 7, 1, H - 1);
      let sp = 1e9; for (const o of on(1 - team)) sp = Math.min(sp, hyp(o.x - tx, o.y - ty));
      const u = threat(tx, ty, team) * 1.4 + Math.min(sp, 8) * 0.012 - (sp < 2.2 ? 0.05 : 0) - Math.abs(k) * 0.002 + (WIDE.test(p.role) && Math.abs(ty - CY) > 18 ? (E20 ? 0.008 + 0.016 * sty(p, "cross") : 0.008) : 0) + (E20 && WIDE.test(p.role) && group(p.role) === "ATT" && Math.abs(ty - CY) < Math.abs(p.y - CY) ? 0.022 * Math.max(0, sty(p, "inside")) : 0) + (E7 && s.teams[team].tw.swap && /^(LW|RW|LM|RM)$/.test(p.role) && Math.abs(ty - CY) < Math.abs(p.y - CY) ? 0.01 : 0);
      if (u > bu) { bu = u; bd = { x: tx, y: ty, u, sp }; } }
    return bd;
  }
  function kick(p, mode, pick) {                      // mode: undefined (open play) or a restart type
    const b = s.ball, team = p.team, c = s.teams[team], gx = goalX(team), d = right(team) ? 1 : -1;
    s.pending = null; s.offs = null;
    if (s.shot && s.shot.live) s.shot.live = false;
    const dGoal = hyp(gx - p.x, CY - p.y);
    const fkp = mode === "freekick" && s.restart && p.id === s.restart.taker ? fkPlan(team) : null;
    const o = mode === "penalty" ? { kind: "shoot" } : mode === "corner" ? (E22 && s.sp22 && s.sp22.sh != null && dist(players[s.sp22.sh], b) < 11 ? short22(p) : { kind: "corner" }) : fkp && fkp.mode === "cross" ? { kind: "fkcross" } : fkp && fkp.mode === "shoot" && !s.restart.indirect && dGoal < 32 ? { kind: "shoot" } : (pick || choose(p, mode));
    s.forceShot = false;
    let tx, ty, power, loft = 0, noise = 0.2 * (1 - 0.6 * (E16 ? f16(p, p.role === "GK" ? (o.lofted ? "gkic" : "gthr") : o.lofted || o.kind === "through" ? "plg" : "psh") : F(p.e.pas))) * (E19 ? [0.85 - NT19, 1, 1.15 + NT19][c.tempo] : [0.85, 1, 1.15][c.tempo]) * (pressureOn(p) < 1.4 ? (E16 ? clamp(1.5 - 0.5 * f16(p, "cmp"), 1.1, 2) : 1.5) : 1) * (E16 ? PA16 : 1), best = o.q || null, shoot = o.kind === "shoot";
    if (E5 && (o.kind === "fkcross" || o.kind === "corner") && s.restart) { const R = o.kind === "corner" ? c.corner : fkp; const rn = E22 && s.sp22 ? s.sp22.ids.map(i => players[i]) : setRunners(team, R).filter(Boolean); const dfd = zonal(1 - team);
      s.spRun = { team, ids: rn.map(q => q.id), best: rn.slice().sort((x, y) => y.e.hea - x.e.hea || x.id - y.id)[0].id, dids: dfd.map(q => q.id), until: s.time + 2.6 }; }   // the defenders' best headers attack it too   // engine 5: the runners attack the delivery while it is in the air
    if (o.kind === "fkcross") { const aim = fkp.aim; tx = gx - d * (aim[0] + (rand() - 0.5) * 3); ty = CY + (b.y < CY ? 1 : -1) * aim[1] + (rand() - 0.5) * 4;
      const L = hyp(tx - b.x, ty - b.y); power = clamp(12 + L * 0.45, 14, 28) + rand() * 2; loft = 6 + L * 0.06 + rand() * 1.5; noise = 0.12 * (1 - (E16 ? 0.4 * (f16(p, "fkk") + f16(p, "crs")) : 0.5 * F(p.e.pas))); best = null; }
    else if (o.kind === "corner") { const aim = c.corner.aim; tx = gx - d * (aim[0] + (rand() - 0.5) * 3); ty = CY + (b.y < CY ? 1 : -1) * aim[1] + (rand() - 0.5) * 4; power = 22 + rand() * 3; loft = 7 + rand() * 2; noise = 0.11 * (1 - (E16 ? 0.8 * f16(p, "cor") : 0.5 * F(p.e.pas))); best = null; }
    else if (o.kind === "cross") { let tgt = null, td = 1e9;
      for (const q of on(team)) { if (q === p || E21 && s.line && s.line[team] != null && q.x * d > Math.max(s.line[team] * d, p.x * d) + 0.4) continue; const inBox = Math.abs(q.x - gx) < (E21 ? 20 : 17) && Math.abs(q.y - CY) < 16; const v = (E21 ? 0.6 : 1) * hyp(q.x - (gx - d * 9), q.y - CY) - (E21 ? AT21c * air21(q) : 0) - (F(q.e.hea) * 10) * 0.4 - (E8 ? (q.hgt - 180) * 0.25 : 0) + rand() * 4 - (E6 && !I2 && q.role === "ST" ? CST6 : 0); if (inBox && v < td) { td = v; tgt = q; } }
      tx = tgt ? tgt.x + tgt.vx * 0.6 : gx - d * (6 + rand() * 6); ty = tgt ? tgt.y + tgt.vy * 0.6 : CY + (rand() - 0.5) * 10;
      const dd = hyp(tx - p.x, ty - p.y); power = clamp(9 + dd * 0.5, 12, 24); loft = 5 + rand() * 1.6; noise = 0.22 * (1 - (E16 ? 0.6 * f16(p, "crs") : 0.35 * F(p.e.pas))); best = tgt; s.stats.crosses[team]++; P(p).cr++;
      if (E6 && CH6 && dd > 9) { loft = 6.6 + rand() * 1.4; const th = (loft + Math.sqrt(loft * loft - 2 * 9.81 * 1.85)) / 9.81; power = clamp(dd / (th * (1 - 0.11 * th)), 8, 26); } }   // engine 6: a cross is hung up to arrive at head height, not at the feet
    else if (shoot && E6) { const pen = mode === "penalty", f = E16 && pen ? f16(p, "pen") : F(p.e.sho), gk = on(1 - team).find(q => q.role === "GK"), m = 1 - 0.45 * f, ya = CY - PITCH.goal / 2 + m, yb = CY + PITCH.goal / 2 - m;   // engine 6: pick the side of the goal the keeper leaves open and aim inside that post
      const gap = y => { const lx = gx - p.x, ly = y - p.y; return gk ? Math.abs((gk.x - p.x) * ly - (gk.y - p.y) * lx) / (hyp(lx, ly) || 1) : 0; }, r0 = rand();
      tx = gx; ty = pen ? (r0 < 0.5 ? ya : yb) : (gap(ya) + (r0 - 0.5) * 0.8 > gap(yb) ? ya : yb); power = 22 + rand() * 6 + f * 2; loft = rand() * (3.4 - 1.5 * f);
      let q15 = f, w15 = 0; if (E15 && !pen) { const A = sh15(p); w15 = clamp((dGoal - 14) / 8, 0, 1); q15 = (1 - w15) * F(A.fin) + w15 * F(A.lon) + 0.25 * F(A.tec); power = 22 + rand() * 5 + PW15 * q15 + w15 * (PL15 + 2 * F(A.lon)); loft = rand() * (3.4 - 1.5 * q15) + w15 * 0.6; s.cmp15 = F(A.cmp); if (E16 && mode === "freekick") q15 = 0.3 * q15 + 0.9 * f16(p, "fkk"); }   // engine 15: struck harder from range by a good long-shot taker; the finishing, long-shots and technique mix sets the accuracy
      noise = pen ? 0.16 * (1 - 0.55 * f) : SA6 * (E9 ? SA9 * (p.role === "ST" ? STN9 : 1) : 1) * (1 - 0.55 * (E15 ? clamp(q15, -0.9, 0.95) : f)) * (pressureOn(p) < PRD6 ? (I2 ? PN10 : E9 && p.role === "ST" ? SN9 : PRN6) * (E15 ? 1 - 0.25 * s.cmp15 : 1) : 1) * (I2 ? SA10 : 1) * (E15 ? AC15 : 1) * (E16 ? AC16 : 1) * (E20 ? 1.1 : 1); if (I7 && mode === "freekick" && s.restart && s.restart.wall) loft = 5.5 + rand() * 1.3; }
    else if (shoot) { tx = gx; ty = CY + (rand() - 0.5) * PITCH.goal * (mode === "penalty" ? 0.9 : AIM - (E3 ? 0.95 : 0.5) * F(p.e.sho)); power = 22 + rand() * 6 + F(p.e.sho) * (E3 ? 2 : 1.2); loft = rand() * (3.4 - (E3 ? 1.5 : 1) * F(p.e.sho)); noise = (mode === "penalty" ? 0.07 : SN) * (1 - (E3 ? 0.55 : 0.3) * F(p.e.sho)) * (pressureOn(p) < 1.5 ? 1.3 : 1); }
    else if (o.kind === "clear" || !best) { tx = p.x + d * 32; ty = p.y + (p.y > CY ? 1 : -1) * (6 + rand() * 18); power = 21 + rand() * 6; loft = 6 + rand() * 3; noise = 0.6; best = null; }
    else { tx = o.tx; ty = o.ty; const L = o.L; noise *= E9 ? (E10 ? PA10 : 1) * (o.lofted ? 0.9 : 0.6) * PN9 * (pressureOn(p) < 2.5 ? (E16 ? clamp(1.5 - 0.5 * f16(p, "cmp"), 1.1, 2) : 1.5) : 1) : o.lofted ? 0.6 : 0.35; if (mode === "throw") { if (E16 && L > 22) { power = clamp(7 + L * 0.42, 11, 21); loft = clamp(3 + L * 0.1, 4, 6.5); if (L > 26) s.x16.longThrows[team]++; } else { power = clamp(6 + L * 0.5, 8, 13); loft = 2.5; } } else if (o.lofted) { power = clamp(7 + L * 0.42, 11, 25); loft = clamp(3 + L * 0.1, 4, 8.5); } else power = o.speed; }
    if (E22 && s.sp22 && s.sp22.kind !== "short" && (o.kind === "corner" || o.kind === "fkcross")) { const S = s.sp22, sk = o.kind === "corner" ? f16(p, "cor") : 0.5 * (f16(p, "fkk") + f16(p, "crs")), e = clamp(1.25 - 0.45 * S.drill - 0.6 * sk, 0.35, 1.8), edge = S.edge != null, hh = edge ? 0.4 : HC22;   // engine 22: the ball is hit to a place and a time the runners know
      tx = S.gx + S.d * clamp(S.aim[0] + (rand() - 0.5) * 3.2 * e, 1.5, 22); ty = CY + S.far * S.aim[1] + (rand() - 0.5) * 3.6 * e; const dd = hyp(tx - b.x, ty - b.y); loft = edge ? 5.6 + rand() : clamp(6.9 + dd * 0.065, 7.4, 10) + rand() * 0.6; const th = ft22(loft, hh); power = pw22(dd, th) * (1 + (rand() - 0.5) * 0.05 * e); noise = 0.045 * e; go22({ x: tx, y: ty }, th); s.spRun.best = S.best; s.spRun.edge = S.edge; s.spRun.until = s.time + th + 0.9; if (edge) { best = players[S.edge]; o.L = dd; o.lofted = true; o.ps = 0.6; o.kind = "cross"; o.sp22 = 1; } }
    if (E22 && shoot && o.h22) { const A = sh15(p), q = 0.6 * F(A.fin) + 0.4 * F(A.tec), cm = F(A.cmp);
      if (o.h22 === "first" || o.h22 === "volley") noise *= FTN22 * clamp(1 + 0.012 * ((o.v || 10) - 12) + (o.h22 === "volley" ? 0.18 : 0) - 0.3 * q, 0.7, 1.7);
      else if (o.h22 === "slot") { noise *= SLN22 * clamp(1 - 0.35 * cm, 0.6, 1.4); power = 19 + rand() * 4 + 2 * q; loft = rand() * 1.8; }
      else if (o.h22 === "open") { noise *= 0.6; power = 15 + rand() * 3; loft = rand() * 0.8; ty = CY + (ty - CY) * 0.45; }
      else if (o.h22 === "chip") { const L = hyp(gx - p.x, CY - p.y); let T = 0.9, z; for (let i = 0; i < 12; i++) { z = (0.9 + 4.905 * T * T) / T; const tk = T * clamp(o.kd / L, 0, 1); if (z * tk - 4.905 * tk * tk > 2.75) break; T += 0.08; } loft = z * (1 + (rand() - 0.5) * 0.2 * clamp(1 - 0.6 * F(A.tec), 0.35, 1.6)); power = L / (T * (1 - 0.11 * T)); ty = CY + (ty - CY) * 0.35; noise *= 0.7; } }
    if (E22 && o.kind === "over") { loft = o.loft; power = pw22(o.L, o.th) * (1 + (rand() - 0.5) * 0.08 * clamp(1 - 0.5 * f16(p, "plg"), 0.5, 1.5)); noise *= 0.85; }
    if (E20 && best && !shoot && (o.kind === "pass" || o.kind === "through") && mode !== "throw") noise *= (E21 && hyp(goalX(team) - tx, CY - ty) < 20 ? 1 + NB21 : 1) * (o.lofted ? LO20 : NO20 * (0.75 + 0.02 * o.L) * (1 + PN20 * clamp((4.5 - pressureOn(p)) / 3, 0, 1)));   // engine 20: longer balls on the ground stray more
    if (E7) { noise *= (1 - 0.1 * p.cmp7) * (1 + 0.4 * Math.max(0, 0.6 - p.stam)); if (!shoot && o.kind !== "corner" && o.kind !== "fkcross") noise *= 1 + EFN7 * (1 - c.eff); }   // engine 7: composure, tired legs and how well the plan is executed
    let a = Math.atan2(ty - p.y, tx - p.x) + (rand() - 0.5) * noise;
    if (E9 && !mode) { const k9 = dist(p, b); if (k9 > 0.6) { b.x = p.x + (b.x - p.x) / k9 * 0.6; b.y = p.y + (b.y - p.y) / k9 * 0.6; } }
    let a1 = a; if (E21) { b.w = 0; if (CRV21) { const tc = f16(p, "tec"), LL = hyp(tx - p.x, ty - p.y); let th = 0;
      if (shoot && mode !== "penalty" && dGoal > 11 && !(E22 && (o.h22 === "chip" || o.h22 === "slot"))) { const fk = mode === "freekick", fs = ty > CY ? 1 : -1, off = Math.abs(p.y - CY); if (fk || rand() < CSH21 * clamp(0.75 + 1.1 * tc + (off > 5 && (p.y - CY) * fs < 0 ? 0.35 : 0) - (dGoal > 26 ? 0.3 : 0), 0.05, 1)) { th = -fs * d * (0.38 + 0.26 * rand() + (fk ? 0.12 : 0)) * clamp(1 + 0.5 * (fk ? f16(p, "fkk") : tc), 0.6, 1.5); s.x21.cs[team]++; a += (rand() - 0.5) * CM21 * (1 - 0.4 * tc); a1 = a; } }   // bent round the keeper, starting outside the post and coming back in
      else if (o.kind === "corner" || o.kind === "fkcross" || o.sp22) th = (o.sp22 ? 0.6 : 1) * (p.id % 2 ? 1 : -1) * (0.38 + 0.2 * rand());                         // in or out, by the foot he takes it with
      else if (o.kind === "cross") th = (p.y > CY ? -1 : 1) * d * (0.24 + 0.2 * rand()) * clamp(1 + 0.6 * f16(p, "crs"), 0.5, 1.6);      // whipped away from the keeper
      else if (best && !shoot && mode !== "throw" && LL > 11) { let nq = null, nk = 2.6; const ca = Math.cos(a), sa = Math.sin(a); for (const q of on(1 - team)) { const al = (q.x - p.x) * ca + (q.y - p.y) * sa, cr = (q.y - p.y) * ca - (q.x - p.x) * sa; if (al > 3 && al < LL - 3 && Math.abs(cr) < nk) { nk = Math.abs(cr); nq = cr; } }
        if ((nq != null || o.lofted) && rand() < CP21c * clamp(0.75 + tc, 0.1, 1)) { th = (nq != null ? (nq > 0 ? 1 : -1) : rand() < 0.5 ? 1 : -1) * (0.22 + 0.2 * rand()) * clamp(1 + 0.6 * tc, 0.6, 1.5); s.x21.cp[team]++; } }   // bent round the man in the way
      if (th) a1 = bend21(b, a, th, LL, power, loft > 1.2); if (E22 && o.kind === "corner") for (let i = 0; i < 5 && Math.cos(a1) * d > -0.02; i++) { th *= 0.55; a1 = bend21(b, a, th, LL, power, true); } } }
    b.vx = Math.cos(a1) * power; b.vy = Math.sin(a1) * power; b.vz = loft;
    if (E7 && best && !shoot) { if (o.L > 30) s.x7.longP[team]++; if (o.cut) s.x7.cut[team]++; }
    if (E19 && o.kind === "cross" && !o.sp22) { let q9 = null, k9 = 3; for (const q of on(1 - team)) if (q.role !== "GK") { const k = dist(q, p); if (k < k9) { k9 = k; q9 = q; } }   // engine 19: a full-back close to the crosser gets a foot in and the ball runs behind
      if (q9 && rand() < BX19 * clamp(1 + 0.6 * f16(q9, "rdg") - 0.5 * f16(p, "crs"), 0.4, 1.8)) { const out = right(team) ? 1 : -1; b.vx = out * (9 + rand() * 5); b.vy = (p.y > CY ? 1 : -1) * rand() * 3; b.vz = 1 + rand() * 3; s.pending = null; p.cool = 0.6; q9.cool = 0.5; s.kicks++; s.lastTouch = q9.id; s.lastTeam = 1 - team; s.runs = {}; P(q9).tk = (P(q9).tk || 0); s.blk19 = (s.blk19 || 0) + 1; return; } }
    for (const q of on(1 - team)) { const k = dist(q, p); if (k < 1.8 && ((q.x - p.x) * Math.cos(a) + (q.y - p.y) * Math.sin(a)) / (k || 1) < 0.64) q.cool = Math.max(q.cool, 0.25); }   // a man beside or behind cannot react in time
    p.cool = 0.45; s.kicks++; s.lastTouch = p.id; s.lastTeam = team; if (E21 && RK21) { s.runs = own21(team); delete s.runs[p.id]; } else s.runs = {};
    if (shoot) { if (E22 && o.h22 === "chip") b.w = 0; if (E12) offs12(p);   // engine 12: a shot is a play by a team-mate: a man offside who scores the rebound off the keeper or the post is caught
      const t = (gx - p.x) / (E21 ? Math.cos(a) * power : b.vx), yg = p.y + (E21 ? Math.sin(a) * power : b.vy) * t, zg = loft * t - 4.905 * t * t;
      const onT = t > 0 && Math.abs(yg - CY) < PITCH.goal / 2 && zg < 2.44;
      const xg = mode === "penalty" ? 0.76 : xgOf(p.x, p.y, team);
      s.stats.shots[team]++; if (!E16) s.stats.xg[team] += xg * (mode === "penalty" ? 1 : E15 ? XGK15 : E11 ? XGK11 : XGK); if (onT) s.stats.onTarget[team]++; P(p).sh++; log("shot", team, p.num, p.name); s.events[s.events.length - 1].onT = onT; s.events[s.events.length - 1].d = Math.round(dGoal); if (E15 && !E16) st15(team, mode === "penalty" ? 0.76 : xg);
      s.shot = { team, by: p.id, live: true, yg: clamp(yg, CY - 4.5, CY + 4.5), onT }; if (E22) { const h = o.h22, ev = s.events[s.events.length - 1]; if (h) { s.shot.h22 = h; ev.how = h; } } if (E21) { s.shot.bend = b.w ? Math.abs(b.w * b.wt) : 0; s.events[s.events.length - 1].bend = s.shot.bend > 0.2 ? 1 : 0; } if (E16) s.shot.e16 = shot16(p, mode, false, xg, onT, yg, zg); if (E8) { s.shot.t0 = s.time; s.shot.zg = zg; } if (E6) { s.shot.d = dGoal; s.shot.x = p.x; s.shot.y = p.y; s.shot.pen = mode === "penalty"; s.shot.q = E16 && mode === "penalty" ? f16(p, "pen") : F(p.e.sho); }
      if (I7 && mode === "freekick" && s.restart && s.restart.wall) { const Wl = s.restart.wall, ca = Math.cos(a1), sa = Math.sin(a1); let hit = null, hd = 0.5; s.x10.fkS[team]++; s.shot.wallIds = Wl.ids;
        Wl.ids.forEach(id => { const q = players[id], k = Math.abs((q.x - p.x) * sa - (q.y - p.y) * ca); if (!q.off && k < hd && dist(q, p) < 12) { hd = k; hit = q; } });   // does the shot go through the wall or round it?
        if (hit) { const wm = Wl.ids.map(id => players[id]), av = f => wm.reduce((x, q) => x + f(q), 0) / wm.length;
          if (rand() < wallBlock10(0.65 + 0.5 * av(q => F(q.e.tac)), 0.65 + 0.03 * (av(q => q.str || 11) - 11) + 0.1 * av(q => q.mor7 || 0), 0.35 - 0.5 * F(p.e.sho), Wl.band)) s.shot.wall = { id: hit.id, at: dist(hit, p) - 0.3 }; } }
    } else {
      if (E20 && p.hu20 && best && s.time - p.hu20 < 5) { P(p).hu = (P(p).hu || 0) + 1; p.hu20 = 0; }
      if (E21 && best && !mode && lk21(best, p)) s.lp21 = { team, from: p.id };
      if (E21 && best && !mode && !o.lofted && o.L < 20 && group(p.role) !== "GK" && p.role !== "CB" && (tx - p.x) * (right(team) ? 1 : -1) > -4 && (right(team) ? p.x : W - p.x) > W * 0.42 && !(s.runs && s.runs[p.id])) { const d1 = right(team) ? 1 : -1; let m1 = 1e9; for (const e of on(1 - team)) if ((e.x - p.x) * d1 > -1) m1 = Math.min(m1, dist(e, p));
        if (m1 < 9 && rand() < OT21 * clamp(1 + 0.8 * f16(p, "run"), 0.4, 1.8) * link21(team, p, best, m1)) { const L1 = s.line && s.line[team] != null ? s.line[team] * d1 : 1e9, side = ty > p.y ? -1 : 1, gy = p.y + side * 3 + (CY - p.y) * 0.12; s.runs = s.runs || {}; s.runs[p.id] = { x: clamp(Math.min((p.x + d1 * 13) * d1, L1 + 9) * d1, 3, W - 3), y: clamp(gy, 3, H - 3), until: s.time + 2.8, ot: best.id }; s.x21.ot[team]++; } }
      if (E21 && best && !mode && (tx - p.x) * d > 5 && o.L < 28 && /ST|AM|CM|LW|RW/.test(best.role) && (right(team) ? tx : W - tx) > W * 0.5 && rand() < THM21 * link21(team, p, best, pressureOn(best))) { let c3 = null, v3 = 1e9; const L3 = s.line && s.line[team] != null ? s.line[team] * d : 1e9;   // the third man: while the ball is on its way into a forward, someone else is already going beyond him
        for (const q of on(team)) { if (q === p || q === best || q.role === "GK" || q.role === "CB" || s.runs[q.id]) continue; const back = (tx - q.x) * d, v = hyp(q.x - tx, q.y - ty) - 5 * f16(q, "run") - (group(q.role) === "MID" ? 2 : 0); if (back > -3 && back < 14 && v < 19 && v < v3) { v3 = v; c3 = q; } }
        if (c3) { const sd = c3.y > ty ? 1 : -1; s.runs[c3.id] = { x: clamp(Math.min((tx + d * 11) * d, L3 + 8) * d, 3, W - 3), y: clamp(ty + sd * (5 + 2 * rand()), 3, H - 3), until: s.time + 3.2, th: best.id }; s.x21.th[team]++; } }
      if (best) { s.stats.passes[team]++; s.pending = { t0: s.time, team, from: p.id, to: best.id, tx, ty, ps: o.ps, kind: o.kind, lofted: o.lofted, L: o.L }; P(p).pa++; b.bk22 = 0; if (E22) { if (o.kind === "over") { b.bk22 = s.kicks; s.runs[best.id] = { x: clamp(tx + d * 3, 3, W - 3), y: ty, until: s.time + 4 }; n22("over", team); log("over", team, p.num, p.name); } else if (!mode && o.L > 24 && Math.abs(ty - p.y) > 26) n22("switch", team); if (o.cut) n22("cutback", team); if (o.kind === "cross" && !o.sp22) { let n = 0; for (const q of on(team)) if (q !== p && Math.abs(q.x - gx) < 17 && Math.abs(q.y - CY) < 20) n++; if (n >= 3) n22("crash", team); } }
        if (E8) { const fw = (tx - p.x) * d; if (fw > 10 && !(mode === "goalkick" && p.role === "GK")) s.x8.prog[team]++; if (fw < 1) s.x8.back[team]++; if (o.lofted) s.x8.lof[team]++; if (o.kind === "through") s.x8.tb[team]++; if (group(p.role) === "MID") s.x8.mpa[team]++; } }
      if (E12 ? (mode !== "goalkick" || s.hand12) && mode !== "throw" && mode !== "corner" : (!mode || mode === "freekick" || mode === "kickoff")) offs12(p);
    }
  }

  function line12(p) {                               // engine 12: where a forward thinks the line is: as it was a reaction time ago (0.2-0.45 s by player, quicker for sharper forwards)
    const h = s.lh12; if (!h || !h.length) return s.line[p.team]; const rt = RL12 * (1 + 0.35 * (((p.id * 7919 + s.seed) % 13) / 13 - 0.5)) * (1 - (E16 ? 0.4 * f16(p, "run") : 0.3 * F(p.e.pac))), k = clamp(Math.round(rt / (5 * DT)), 0, h.length - 1);
    const v = h[h.length - 1 - k][p.team]; return v == null ? s.line[p.team] : v; }
  function offs12(p) { const ids = offsideIds(p); if (ids.length) s.offs = E12 ? { team: p.team, ids, m: ids.m, lx: ids.lx, t: s.time } : { team: p.team, ids }; }
  function receive(p) {                               // first touch: control the ball, then decide
    if (E22 && s.phase === "play" && (s.lastTeam === p.team || s.rb16 && s.rb16.team === p.team && s.time - s.rb16.t < 2) && s.lastTouch !== p.id && first22(p, null, false)) return strike22(p, s.ball.z > 0.3);
    const team = p.team;
    if (s.offs && s.offs.team === team && s.offs.ids.includes(p.id)) {            // offside
      s.stats.offsides[team]++; log("offside", team, p.num); if (E12) { const ev = s.events[s.events.length - 1]; ev.m = s.offs.m[p.id]; ev.lx = s.offs.lx; ev.x = Math.round(p.x * 10) / 10; ev.y = Math.round(p.y * 10) / 10; ev.dt = Math.round((s.time - s.offs.t) * 10) / 10; } setRestart("freekick", 1 - team, p.x, p.y, 3); s.restart.indirect = true; return; }
    if (s.pending && s.pending.team === team && s.pending.from !== p.id) { s.stats.passesOk[team]++; P(players[s.pending.from]).pc++; s.assist = { id: s.pending.from, team, t: s.time }; if (E8 && group(players[s.pending.from].role) === "MID") s.x8.mpc[team]++; }
    else if (!s.assist || s.assist.team !== team) s.assist = null;
    if (s.dbgP && s.pending) { const fr = players[s.pending.from], q = players[s.pending.to]; s.dbgP.push([s.pending.ps, s.pending.team === team ? 1 : 0, s.pending.kind, s.pending.lofted ? 1 : 0, Math.round(s.pending.L || 0), s.pending.to === p.id ? 1 : 0, +dist(p, fr).toFixed(1), +hyp(p.x - s.pending.tx, p.y - s.pending.ty).toFixed(1), +dist(q, p).toFixed(1), +(s.time - s.pending.t0).toFixed(2), p.role]); }
    s.via = s.pending ? (s.pending.team === team ? s.pending.kind + (s.pending.lofted ? 'L' : '') : 'intercept') : s.lastTeam === team ? 'loose-own' : 'loose-opp';
    if (E7 && s.lastTeam !== team) won7(team, p);
    if (s.lastTeam !== team) { s.wonAt = s.time; s.wonTeam = team; if (E16) s.wx16 = p.x; }
    if (E16) s.lp16 = s.pending && s.pending.team === team && s.pending.from !== p.id ? { team, kind: s.pending.kind, lofted: s.pending.lofted, L: s.pending.L || 0, t: s.time } : s.lp16 && s.lp16.team === team ? s.lp16 : null;
    s.pending = null; s.offs = null; if (s.shot) s.shot.live = false;
    const icp9 = E9 && s.via === 'intercept'; if (icp9) s.x9.int[team]++;
    s.lastTouch = p.id; s.lastTeam = team; if (E21 && RK21) { s.runs = own21(team); delete s.runs[p.id]; } else s.runs = {}; s.support = {};
    if (E21 && s.lp21) { const l = s.lp21, m = s.lm21 || (s.lm21 = [1, 1]); if (p.id !== l.from) { m[l.team] = clamp(m[l.team] + (team === l.team ? 0.09 : -0.13), 0.4, 1.9); s.lp21 = null; } }   // it came off, or it was read
    if (E21) { const pe = s.pending, fr = pe && pe.team === team ? players[pe.from] : null, d1 = right(team) ? 1 : -1; s.rc21 = fr && fr.id !== p.id && /ST|AM|LW|RW|CF/.test(p.role) && (p.x - fr.x) * d1 > 5 ? { id: p.id, t: s.time } : null; }   // a forward has it with his back to goal
    const pressure = pressureOn(p), c = s.teams[team], touch = 1 - 0.25 * (E16 ? f16(p, "tch") : F(p.e.dri));
    if (E9) { const b = s.ball, sp = hyp(b.vx - p.vx, b.vy - p.vy), bs = hyp(b.vx, b.vy) || 1, side = Math.abs(b.vx * p.vx + b.vy * p.vy) / (bs * (hyp(p.vx, p.vy) || 1));   // engine 9: the first touch. Pace on the ball, a man tight, a bouncing ball and taking it across the body all make it harder; technique makes it easier
      const bad = clamp(FT9 * (0.035 + 0.012 * Math.max(0, sp - 10) + (pressure < 1.5 ? 0.1 : pressure < 3 ? 0.04 : 0) + (b.z > 0.25 ? 0.06 : 0) + (icp9 ? 0.14 : 0) + (hyp(p.vx, p.vy) > 3 ? 0.05 * (1 - side) : 0) - (E16 ? 0.14 * f16(p, "tch") + (pressure < 1.5 ? 0.05 * f16(p, "shd") : 0) : 0.11 * F(p.e.dri))), 0.01, 0.7); s.x9.ft[team]++;
      if (rand() < bad) { s.x9.bft[team]++; const a = Math.atan2(b.vy, b.vx) + (rand() - 0.5) * 2.6, v = 2.5 + rand() * 3.5; b.vx = Math.cos(a) * v; b.vy = Math.sin(a) * v; b.vz = rand() * 1.5; p.cool = 0.3 + rand() * 0.25; return; }   // a heavy touch: it bounces 1-3 m off him and can be nicked
      b.vx = p.vx; b.vy = p.vy; b.vz = 0; b.z = 0; }
    s.owner = { rs: rand(), id: p.id, t: (pressure < 2.5 ? 0.4 + rand() * 0.3 : pressure < 6 ? 0.9 + rand() * 0.7 : 1.4 + rand() * 1.0) * touch * [1.4, 1, 0.7][c.tempo], dr: false, carried: 0, dir: null }; if (I6) s.owner.t = Math.max(0.3, s.owner.t * ST10); if (E20) { s.owner.t = Math.max(0.25, s.owner.t * HT20); if (E21 && pressure > 6 && Math.abs(p.x - goalX(1 - team)) < 40 && !(s.wonTeam === team && s.time - s.wonAt < 6)) s.owner.t *= HB21; if (p.role === "ST" && Math.abs(goalX(team) - p.x) > 17 && pressure < 4.5) { const h = Math.max(0, sty(p, "hold")); p.hu20 = h > 0.1 || pressure < 2.2 ? s.time : 0; if (h > 0.1) s.owner.t = Math.max(s.owner.t, 0.55 + 0.9 * h); s.owner.hu = pressure < 3.2; if (s.owner.hu) P(p).hr = (P(p).hr || 0) + 1; } else p.hu20 = 0;   // back to goal: he keeps it until help comes
      if (!(p.hu20 && sty(p, "hold") > 0.1) && rand() < (E21 ? OT20 * TT21 + (s.runs && Object.keys(s.runs).some(k => s.runs[k].ot === p.id || s.runs[k].th === p.id) ? 0.4 : 0) + (s.rc21 && s.rc21.id === p.id && s.rc21.t === s.time && pressure < 4 ? 0.35 : 0) : OT20) * clamp(1 + 0.8 * f16(p, "tch") + (pressure < 4 ? 0.4 : -0.3), 0.2, 2)) s.owner.t = 0.06; } if (E7 && c.tw.urgent) s.owner.t *= 0.8;
    { const gx = goalX(team), dG = hyp(gx - p.x, CY - p.y); if (dG < 14 && xgOf(p.x, p.y, team) > 0.24) s.owner.t = Math.min(s.owner.t, 0.1 + 0.12 * (1 - F(p.e.sho))); }   // a real chance: finish first time instead of taking a touch
  }
  function duel9(o, open) {                           // engine 9: a take-on is a duel. Dribbling, pace and agility against tackling and position; the ball off the feet between touches is there to be won
    const pl = players[s.owner.id], r = rand(), hard = s.teams[o.team].tackling, b = s.ball, to = s.owner.dir != null, dd = right(o.team) ? 1 : -1, rush = I3 ? rush10(o, pl) : 0, gs10 = (o.x - pl.x) * dd < 0.3;
    if (I3) { s.x10.tkA[o.team]++; if (o.ch10 != null) { s.x10.chC[o.team]++; o.ch10 = null; } }
        if (o.role !== "GK" && r < (I3 ? FM10 * (E20 ? FM20 * (E21 ? FM21 : 1) : 1) * (1 + 0.8 * rush) * (gs10 ? 1 : 1.5) : 1) * (E22 && o.yellow ? 0.5 : 1) * (o.calm ? 0.015 : [0.03, 0.05, 0.08][hard]) * FO9 * (E16 ? FO16 * ref16(o.team) * clamp(1 - 0.5 * f16(o, "tkl") + 0.5 * f16(o, "agg"), 0.4, 1.9) : clamp(1 - 0.6 * F(o.e.tac), 0.5, 1.5)) * (open ? 0.6 : 1) * (Math.abs(pl.x - goalX(pl.team)) < PITCH.box && Math.abs(pl.y - CY) < PITCH.boxH / 2 ? PBX6 : 1) * (1 + 0.8 * Math.max(0, o.agg7) - 0.3 * Math.max(0, o.cmp7))) { s.owner = null; const hurt = rand() < [0.012, 0.022, 0.045][hard] * (E16 ? clamp(1 + (pl.inj16 - 10) * 0.06, 0.4, 1.6) : 1), days = 1 + Math.floor(rand() * 4); awardFoul(o, pl.x, pl.y, I3 ? YS10 + 0.1 * rush + (gs10 ? 0 : 0.05) : 0);
      if (hurt && !pl.hurt) { pl.hurt = true; pl.pace0 *= 0.8; log("injury", pl.team, pl.num, pl.name); s.events[s.events.length - 1].days = days; s.stop[s.half - 1] += 25;
        const c = s.teams[pl.team], bi = c.bench.findIndex(x => !x.used && x.role !== "GK"); if (c.ai && c.subsLeft > 0 && bi >= 0) c.queue.push({ out: pl.id, bench: bi }); } return; }
    const att = E16 ? 0.8 * f16(pl, "tko") + 0.2 * f16(pl, "acl") - 0.004 * ((pl.hgt || 180) - 180) : 0.5 * F(pl.e.dri) + 0.3 * F(pl.e.pac) + 0.2 * (F(pl.e.dri) - 0.02 * ((pl.hgt || 180) - 180)), goalside = (o.x - pl.x) * dd < 0.3, lunge = hyp(o.vx, o.vy) > 5.5, tk9 = to && goalside; if (tk9) s.x9.drA[pl.team]++;
    const pw = (E19 ? clamp(1 - PB19 * 2 * brave(o.team), 0.55, 1.35) : 1) * (1 - 0.4 * rush) * clamp((I3 ? TK10 : 0.5 * TK9) + 0.04 * Math.max(0, -s.teams[o.team].mentality) + [-0.05, 0, 0.05][hard] + (E16 ? 0.2 * ((o.role === "GK" ? (k16(o, "gone") - BASE) / 10 : 0.75 * f16(o, "tkl") + 0.25 * f16(o, "rdg")) - att) : 0.12 * (F(o.role === "GK" ? o.e.kee : o.e.tac) - att)) + (open ? 0.2 : 0) + (goalside ? 0.05 : I3 ? -0.25 : -0.14) - (lunge && !I3 ? 0.08 : 0) + Math.min(0.2, 0.1 * players.filter(q => !q.off && q !== o && q.team === o.team && dist(q, pl) < 3.2).length) - ((group(pl.role) === "DEF" || pl.role === "GK") && Math.abs(pl.x - goalX(pl.team)) > W / 2 ? 0.15 : 0) + 0.03 * o.mor7 + 0.03 * o.agg7 - 0.08 * Math.max(0, 0.55 - o.stam) + 0.05 * Math.max(0, 0.55 - pl.stam) + (E16 ? (o.role === "GK" ? 0 : 0.2 * (f16(o, "shd") - f16(pl, "shd"))) : 0.02 * (o.str - pl.str)), 0.12, 0.9);
    if (r < pw * (E20 && pl.hu20 && s.time - pl.hu20 < 2.5 ? 1 - 0.55 * Math.max(0, sty(pl, "hold")) + 0.2 * Math.max(0, -sty(pl, "hold")) : 1)) { won7(o.team, o); P(o).tk++; s.wonAt = s.time; s.wonTeam = o.team; if (E16) { s.wx16 = o.x; s.lp16 = null; } s.lastTouch = o.id; s.lastTeam = o.team; s.runs = {}; s.support = {}; pl.cool = 0.9;
      if (rand() < 0.55 + (E16 ? 0.15 * f16(o, "tkl") : 0.1 * F(o.e.tac))) { s.owner = { rs: rand(), id: o.id, t: 0.5 + rand() * 0.5, dr: false, carried: 0, dir: null }; b.vx = o.vx; b.vy = o.vy; }   // won cleanly
      else { s.owner = null; const a = rand() * 6.283, v = 4 + rand() * 5; b.vx = Math.cos(a) * v; b.vy = Math.sin(a) * v; b.vz = rand() * 2; o.cool = 0.35; } }   // a foot in: the ball runs loose
    else { o.cool = 1.4 * (1 + TC7 * Math.max(0, 0.6 - o.stam)); s.owner.t = Math.min(s.owner.t, 0.3); if (tk9) s.x9.drW[pl.team]++; if (!s.owner.dr) { s.owner.dr = true; P(pl).dr++; s.stats.dribbles[pl.team]++; } }   // beaten
  }
  function rush10(o, pl) {                            // engine 10: how much a challenger is still diving in, 0..1: his closing speed above the carrier's as a share of his top speed, fading to nothing once he has been set at the man for half a second
    const tx = pl.x - o.x, ty = pl.y - o.y, L = hyp(tx, ty); if (L < 1e-4) return 0;   // adapted from open-football duel.rs rush_of (Apache-2.0), modified
    const closing = (o.vx * tx + o.vy * ty) / L, excess = clamp((closing - hyp(pl.vx, pl.vy)) / Math.max(o.pace, 1e-3), 0, 1), set = clamp((o.set10 || 0) / SET10, 0, 1);
    return excess * (1 - set); }
  function close10(p, o, engage) {                    // engine 10: the first man closes, then contains goal-side until he is set, then picks his moment to challenge
    const b = s.ball, own = goalX(1 - p.team), gx0 = own - o.x, gy0 = CY - o.y, gl = hyp(gx0, gy0) || 1, ux = gx0 / gl, uy = gy0 / gl, gap = dist(p, o), osp = hyp(o.vx, o.vy), c = s.teams[p.team];
    const goalside = (p.x - o.x) * ux + (p.y - o.y) * uy > -0.3;
    p.st10 = s.tick; if (gap < HD10 + 1.7 && goalside) p.set10 = Math.min(1, (p.set10 || 0) + DT); else if (gap > HD10 + 2.6 || !goalside) p.set10 = 0;
    if (p.ch10 != null) return { x: b.x + b.vx * 0.1, y: b.y + b.vy * 0.1, u: true };                       // committed: step in and win it
    if (gap > HD10 + 1.4 || !goalside) { const k = Math.min(HD10, gap * 0.35); return { x: o.x + o.vx * 0.3 + ux * k, y: o.y + o.vy * 0.3 + uy * k, u: gap > HD10 + 2.2 }; }   // close him down
    const danger = gl < 17 ? 3 : gl < 26 ? 2 : 1, open = dist(o, b) > 0.9, hold = engage ? HD10 : 3.4;
    if (p.cool <= 0 && rand() < CM10 * (E20 ? TC20 : 1) * (0.3 * (1 - 0.5 * (E16 ? f16(p, "rdg") : F(p.e.tac))) + 0.7 * Math.min(1, p.set10 / SET10)) * [0.7, 1, 1.35][c.tackling] * (1 + 0.5 * p.agg7) * (E16 ? clamp(1 + 0.6 * f16(p, "agg"), 0.5, 1.8) : 1) * (engage ? 1 : 0.35) * (open ? 2.5 : 1) * danger * (s.owner.dir && osp > 2 && gap < 3 && (o.vx * (p.x - o.x) + o.vy * (p.y - o.y)) / (osp * gap || 1) > 0.7 ? TO10 : 1)) { p.ch10 = s.time; s.x10.chE[p.team]++; s.chT10 = s.time; s.chO10 = o.id; }
    if (AT10 && s.owner.dir && p.cool <= 0 && gap < hold + 0.8 && rand() < AT10 * (E20 ? AT20 * (E21 ? TA21 / (1 + 2.5 * (s.owner.tn21 || 0)) : 1) : 1) * (E16 ? clamp(1 + f16(o, "tko") + (E19 ? 1 : 0.5) * f16(o, "fla") - f16(p, "rdg"), 0.3, E20 ? 1.7 : E19 ? 2.8 : 2.2) * (E19 ? 1 + (OD19 - 1) * ord(o, "D") - 0.7 * ord(o, "d") : 1) : 1 + F(o.e.dri) - F(p.e.tac)) * (gl < 30 ? 2 : 1)) { const pl = players[s.owner.id], ag = E16 ? f16(pl, "tko") + 0.2 * f16(pl, "trn") + (E19 ? FL19 * f16(pl, "fla") : 0) : 0.5 * F(pl.e.dri) + 0.25 * F(pl.e.pac) + 0.25 * F(pl.e.dri) - 0.02 * ((pl.hgt || 180) - 180), df = E16 ? 0.5 * f16(p, "tkl") + 0.3 * f16(p, "rdg") + 0.2 * f16(p, "trn") : 0.7 * F(p.e.tac) + 0.3 * F(p.e.pac);   // engine 10: a feint or a turn: dribbling, agility and pace against tackling and positioning
      if (rand() < clamp(FT10 + (E21 ? 0.2 : E16 ? 0.4 : 0.25) * (ag - df) - 0.15 * Math.min(1, p.set10 / SET10), E21 ? 0.25 : 0.1, E21 ? 0.66 : 0.8)) { if (E21) s.owner.tn21 = (s.owner.tn21 || 0) + 1; p.cool = 0.9; p.set10 = 0; if (!s.owner.dr) { s.owner.dr = true; P(pl).dr++; s.stats.dribbles[pl.team]++; } if (E20) { P(pl).ta = (P(pl).ta || 0) + 1; P(pl).tw = (P(pl).tw || 0) + 1; } s.x9.drA[pl.team]++; s.x9.drW[pl.team]++; s.owner.t = Math.min(s.owner.t, 0.4); }   // beaten: off balance, he has to turn and chase
      else { s.x9.drA[pl.team]++; if (E20) P(pl).ta = (P(pl).ta || 0) + 1; if (rand() < FC10) { p.ch10 = s.time; s.x10.chE[p.team]++; } } return { x: o.x + ux * hold, y: o.y + uy * hold, u: false }; }   // read it: he steps in
    return { x: o.x + o.vx * 0.25 + ux * hold, y: o.y + o.vy * 0.25 + uy * hold, u: false, max: Math.max(osp + 1.2, 2.5) }; }   // contain: stay goal-side at his pace
  function hold20(p, o, first) {                      // engine 20: how far off the man on the ball to stay; 0 = go and close him, 99 = leave him and keep the shape
    const c = s.teams[p.team], b = s.ball, a = (right(o.team) ? o.x : W - o.x) - W / 2, pc = a > 2 ? Math.min(1, prs(c)) : prs(c), gl = hyp(goalX(o.team) - o.x, CY - o.y), gap = dist(p, o), loe = [12, -12, -34][prs(c)] - 3 * c.mentality;
    if (gl < GD20 || p.ch10 != null) return 0; if (!first) return gl < 26 || (pc === 2 && a > loe && gap < 13) ? 0 : 99; if (pc === 2 && a > loe && gap < 18) return 0;
    if (s.wonAt != null && s.wonTeam === o.team && s.time - s.wonAt < (E21 ? [0.8, SG21, 4.5][pc] : [2, CP20, 6][pc]) && gap < (E21 ? 7 : 9)) return 0;                                   // just lost it: swarm him before he settles
    const deep = c.line === 0 ? 1 : 0, back = (o.vx * (right(o.team) ? 1 : -1)) < -1.2, loose = dist(o, b) > 2.2, line = Math.abs(o.y - CY) > H / 2 - 7;
    if (a > loe && gap < 13 && (E21 ? (back && gap < 8) || loose || (line && gap < 5) || gap < 1.6 : back || loose || line || gap < 2.2)) return 0;                                                       // triggers: a backward run, a loose touch, the touchline
    if (gl < 32 + 4 * deep) return FH20 * [1.1, 1, 0.75][pc] * (deep ? 0.75 : 1);                                                                                       // round the box: stay on your feet, block the way
    return a > loe - 14 ? HO20 * [1.35, 1, 0.75][pc] * (a > 17 ? 0.75 : a < loe ? 1.4 : 1) : 99; }
  function cover10(p, o, engage) {                    // engine 10: the second man goes to the dribbler's path or the dangerous passing lane, not to the ball (idea from RoboCup block behaviours; our own code)
    const own = goalX(1 - p.team), dir = s.owner.dir, gl = hyp(own - o.x, CY - o.y) || 1, gxu = (own - o.x) / gl, gyu = (CY - o.y) / gl;
    if (dir) { const L = hyp(dir.x - o.x, dir.y - o.y) || 1, ux = (dir.x - o.x) / L * 0.7 + gxu * 0.3, uy = (dir.y - o.y) / L * 0.7 + gyu * 0.3, vd = Math.max(3.5, hyp(o.vx, o.vy));
      for (let k = 4; k <= 8; k++) { const x = clamp(o.x + ux * k * 1.5, 1, W - 1), y = clamp(o.y + uy * k * 1.5, 1, H - 1); if (hyp(x - p.x, y - p.y) / (p.pace || 7) + 0.2 < k * 1.5 / vd) return { x, y, u: false }; }
      return { x: clamp(o.x + ux * 12, 1, W - 1), y: clamp(o.y + uy * 12, 1, H - 1), u: false }; }
    if (gl < 30) { const sd = o.y < CY ? 1 : -1; return { x: o.x + gxu * 3.6 - gyu * sd * 2 * (gxu > 0 ? 1 : -1) * 0, y: clamp(o.y + gyu * 3.6 + sd * 2.2, 2, H - 2), u: dist(p, o) > 6 }; }                          // near goal: cover behind the first man, on the inside
    let m = null, mv = -1; for (const q of on(o.team)) { if (q === o || q.role === "GK") continue; const k = dist(q, o); if (k > 24) continue; const v = threat(q.x, q.y, o.team) - k * 0.002; if (v > mv) { mv = v; m = q; } }
    if (m) return { x: o.x + (m.x - o.x) * 0.6, y: o.y + (m.y - o.y) * 0.6, u: false }; const t = target(p); return { x: t.x, y: t.y, u: false }; }
  function icept10() {                                // engine 10: one chaser per side: the man who can be on the ball's path first, from standing start and reaction (idea: intercept tables in RoboCup-style agents; our own code)
    const b = s.ball, k = b.z > 0.02 ? 0.22 : 0.55 * WX[0], out = { t: s.tick, ids: [null, null], pts: [null, null] }, mg = [-1e9, -1e9];
    for (let i = 0; i <= 15 && (out.ids[0] == null || out.ids[1] == null); i++) { const tau = i * 0.2, f = (1 - Math.exp(-k * tau)) / k, V = pred21(tau), x = clamp(b.x + V[0] * f, 0.3, W - 0.3), y = clamp(b.y + V[1] * f, 0.3, H - 0.3);
      if (b.z + b.vz * tau - 4.905 * tau * tau > 2.4) continue;
      for (const p of players) { if (p.off || p.role === "GK" || out.pts[p.team] && out.pts[p.team].i < i || (s.pending && s.pending.from === p.id) || p.cool > tau + 0.2) continue;
        const v = hyp(p.vx, p.vy), m = (p.pace || 7) * Math.max(0, tau - (E16 ? clamp(0.15 - 0.12 * f16(p, "rdg"), 0.05, 0.3) : 0.15) - 0.3 * (1 - Math.min(1, v / (p.pace || 7)))) + 0.9 - hyp(x - p.x, y - p.y);
        if (m >= 0 && m > mg[p.team]) { mg[p.team] = m; out.ids[p.team] = p.id; out.pts[p.team] = { x, y, i }; } } }
    if (E20 && SW20) { out.gk = [null, null]; for (const g of players) { if (g.off || g.role !== "GK" || (s.pending && s.pending.from === g.id) || (s.shot && s.shot.live)) continue; const own = goalX(1 - g.team), riv = out.pts[1 - g.team], mate = out.pts[g.team];   // engine 20: the keeper sweeps up behind a high line when he is there first
      for (let i = 0; i <= 15; i++) { const tau = i * 0.2, f = (1 - Math.exp(-k * tau)) / k, V = pred21(tau), x = b.x + V[0] * f, y = b.y + V[1] * f; if (x < 1 || x > W - 1 || y < 1 || y > H - 1 || Math.abs(x - own) > 25 + 14 * sty(g, "sweep")) continue; if (b.z + b.vz * tau - 4.905 * tau * tau > 1.6) continue;
        if ((g.pace || 6.5) * Math.max(0, tau - 0.3) + 0.8 >= hyp(x - g.x, y - g.y)) { if ((!riv || i < riv.i) && (!mate || i < mate.i)) out.gk[g.team] = { x, y, i }; break; } } } }
    return out; }
  function late10(o, team, d, L) {                    // engine 10: one named midfielder arrives late in the box for each attack; another holds behind the ball; the rest show for it
    const b = s.ball, gx = goalX(team), adv = d > 0 ? b.x / W : 1 - b.x / W; let A = s.atk10[team];
    if (!A) { if (adv < 0.5) return; const ms = on(team).filter(q => group(q.role) === "MID" && !WIDE.test(q.role)); if (ms.length < 2) return;
      const hold = ms.slice().sort((a, e) => E20 ? (a.role === "DM" ? -0.6 : 0) + sty(a, "up") - (e.role === "DM" ? -0.6 : 0) - sty(e, "up") || a.id - e.id : (a.role === "DM" ? 0 : 1) - (e.role === "DM" ? 0 : 1) || a.x * d - e.x * d || a.id - e.id)[0], cands = ms.filter(q => q !== hold && q !== o); if (!cands.length) return;
      const run = cands.sort((a, e) => E20 ? (a.role === "AM" ? -0.5 : 0) - sty(a, "up") - (e.role === "AM" ? -0.5 : 0) + sty(e, "up") || a.id - e.id : (a.role === "AM" ? 0 : 1) - (e.role === "AM" ? 0 : 1) || e.x * d - a.x * d || a.id - e.id)[0];
      A = s.atk10[team] = { run: run.id, hold: hold.id, go: null, x: 0, y: 0, until: 0, done: false }; }
    if (A.done) return; if (A.go != null) { if (s.time > A.until) A.done = true; return; }
    const q = players[A.run]; if (q.off || q === o) return; const dq = Math.abs(q.x - gx);
    if (adv > 0.7 && dq > 13 && dq < 42 && (adv > 0.82 || blT(team) >= 0 || rand() < LR10 * (0.5 + read7(q)))) {    // late: he goes when the ball is deep in the final third, sooner the better he reads the game
      const side = b.y < CY ? 1 : -1, k = 8 + rand() * 4.5; let x = gx - d * k; if (L !== null) { const lim = Math.max(L * d + 9, b.x * d - 1); if (x * d > lim) x = lim * d; }
      A.go = s.time; A.x = clamp(x, 2, W - 2); A.y = CY + side * (0.5 + rand() * 4.5); A.until = s.time + 4.2; s.x10.late[team]++; } }
  function lateRun(p) { const A = I5 && s.atk10 ? s.atk10[p.team] : null; return A && A.run === p.id && A.go != null && !A.done && s.lastTeam === p.team ? A : null; }
  function wallBlock10(pos, brav, err, band) {        // engine 10: chance the wall stops a direct free kick, by distance band, moved by the wall's positioning and bravery and the taker's error
    const base = [0.26, 0.22, 0.16, 0.06][band], ORD = 0.65;   // adapted from open-football set_pieces.rs wall_block_prob (Apache-2.0), modified
    return clamp(base + (clamp(pos, 0, 1) - ORD) * 0.20 + (clamp(brav, 0, 1) - ORD) * 0.12 + (clamp(err, 0, 1) - (1 - ORD)) * 0.24, 0.04, 0.34); }
  function wall10(rs) {                               // engine 10: the wall for a direct free kick: outer man on the line from the ball to the near post, the rest inside him, the keeper covering the far side
    const b = s.ball, team = rs.team, gx = goalX(team), dG = hyp(gx - b.x, CY - b.y); if (rs.indirect || dG > 34 || dG < 13) return null;
    const fp = fkPlan(team); if (fp && fp.mode === "cross") return null;
    const wide = Math.abs(b.y - CY) > 0.18 * H, band = dG <= 20 ? 0 : dG <= 25 ? 1 : dG <= 32 ? 2 : 3, n = Math.max(2, [6, 5, 4, 2][band] - (wide && band < 3 ? 1 : 0));   // adapted from open-football set_pieces.rs wall_size_for (Apache-2.0), modified (metres)
    const side = b.y < CY ? -1 : 1, npy = CY + side * PITCH.goal / 2, L = hyp(gx - b.x, npy - b.y) || 1, ux = (gx - b.x) / L, uy = (npy - b.y) / L, sg = (-side) * (ux >= 0 ? 1 : -1) >= 0 ? 1 : -1, px = -uy * sg, py = ux * sg;   // (px, py): along the wall, from the near-post man towards the far post
    const men = on(1 - team).filter(q => q.role !== "GK").sort((a, e) => (e.hgt || 180) - (a.hgt || 180) || a.id - e.id).slice(0, n);
    return { ids: men.map(q => q.id), pts: men.map((q, k) => ({ x: clamp(b.x + ux * 9.15 + px * 0.62 * k, 0.5, W - 0.5), y: clamp(b.y + uy * 9.15 + py * 0.62 * k, 0.5, H - 0.5) })), side, band, n, gkY: CY - side * 1.2 }; }
  function block9(p) {                                // engine 9: a defender gets his body in the way of a shot
    const b = s.ball, sh = s.shot; sh.live = false; if (sh.onT) { s.stats.onTarget[sh.team]--; sh.onT = false; } s.x9.blk[p.team]++; log("block", p.team, p.num, p.name); if (E16) { if (sh.e16) { sh.e16.out = "blocked"; sh.e16.onT = false; } s.x16.blocked[sh.team]++; s.rb16 = { team: sh.team, t: s.time }; }
    const sp = hyp(b.vx, b.vy), a = Math.atan2(b.vy, b.vx) + (rand() < 0.6 ? Math.PI : 0) + (rand() - 0.5) * 2.2, v = sp * (0.2 + rand() * 0.3); b.vx = Math.cos(a) * v; b.vy = Math.sin(a) * v; b.vz = 1 + rand() * 3;
    s.lastTouch = p.id; s.lastTeam = p.team; s.pending = null; if (!E12) s.offs = null; p.cool = 0.5; }   // engine 12: a block is a deflection, not a deliberate play
  function save9(p, frac) {                           // engine 9: the hands got there. Held when it is close to the body and not too hot, otherwise pushed away and still live
    const b = s.ball, sh = s.shot; sh.live = false; if (sh.onT) { s.stats.saves[p.team]++; P(p).sv++; log("save", p.team, p.num, p.name); if (E16 && sh.e16) sh.e16.out = "saved"; } if (E16) s.rb16 = { team: sh.team, t: s.time };
    s.lastTouch = p.id; s.lastTeam = p.team; s.pending = null; if (!E12) s.offs = null; const sp = hyp(b.vx, b.vy), gl = goalX(1 - p.team);
    if (rand() < clamp(1.5 - frac - 0.02 * Math.max(0, sp - 16) + (E16 ? 0.05 * (k16(p, "ghan") - 11) - 0.012 * (p.q16.gpun - MQ16.gpun) - 0.14 : 0.02 * (p.e.kee - 11)), 0.1, 0.95)) { b.vx = b.vy = b.vz = 0; b.z = 0; b.x = p.x; b.y = p.y; s.held = { id: p.id, t: I6 ? GH10 : 1.4 }; }
    else { if (E16) s.x16.spills[p.team]++; const out = gl === 0 ? 1 : -1, side = b.y >= p.y ? 1 : -1, behind = rand() < (E14 ? BH14 : 0.35); b.vx = behind ? -out * (1 + rand() * 2) : out * (4 + rand() * 5); b.vy = side * (9 + rand() * 6); b.vz = 2 + rand() * 3; p.cool = 0.8; if (s.dive) s.dive.parry = true; }
  }
  function tackle(o, open) {                          // defender challenges the player on the ball
    if (E9) return duel9(o, open);
    const pl = players[s.owner.id], r = rand(), hard = s.teams[o.team].tackling;
    if (o.role !== "GK" && r < (o.calm ? 0.015 : [0.03, 0.05, 0.08][hard]) * (E8 ? clamp(1 - 0.6 * F(o.e.tac), 0.5, 1.5) : 1) * (E6 && Math.abs(pl.x - goalX(pl.team)) < PITCH.box && Math.abs(pl.y - CY) < PITCH.boxH / 2 ? PBX6 : 1) * (E7 ? 1 + 0.8 * Math.max(0, o.agg7) - 0.3 * Math.max(0, o.cmp7) : 1)) { s.owner = null; const hurt = rand() < [0.012, 0.022, 0.045][hard], days = 1 + Math.floor(rand() * 4); awardFoul(o, pl.x, pl.y);
      if (hurt && !pl.hurt) { pl.hurt = true; pl.pace0 *= 0.8; log("injury", pl.team, pl.num, pl.name); s.events[s.events.length - 1].days = days; s.stop[s.half - 1] += 25;   // he plays on at 80% pace; the computer manager takes him off
        const c = s.teams[pl.team], bi = c.bench.findIndex(x => !x.used && x.role !== "GK"); if (c.ai && c.subsLeft > 0 && bi >= 0) c.queue.push({ out: pl.id, bench: bi }); } }
    else if (r < clamp(0.63 + 0.04 * Math.max(0, -s.teams[o.team].mentality) + [-0.06, 0, 0.06][hard] + 0.1 * (F(o.role === "GK" ? o.e.kee : o.e.tac) - F(pl.e.dri)) + Math.min(0.24, 0.12 * players.filter(q => !q.off && q !== o && q.team === o.team && dist(q, pl) < 3.2).length) - (E3 && (group(pl.role) === "DEF" || pl.role === "GK") && Math.abs(pl.x - goalX(pl.team)) > W / 2 ? 0.2 : 0) + (E7 ? 0.03 * o.mor7 + 0.03 * o.agg7 - 0.08 * Math.max(0, 0.55 - o.stam) + 0.05 * Math.max(0, 0.55 - pl.stam) : 0) + (E8 ? 0.012 * (o.str - pl.str) : 0), 0.2, 0.9)) { if (E7) won7(o.team, o); if (DBG) DBG[group(pl.role)] = (DBG[group(pl.role)] || 0) + 1; s.owner = { id: o.id, t: 0.35 + rand() * 0.5, dr: false, carried: 0, dir: null }; s.wonAt = s.time; s.wonTeam = o.team; P(o).tk++; pl.cool = 1.2; s.lastTouch = o.id; s.lastTeam = o.team; s.runs = {}; s.support = {}; }
    else { o.cool = 1.6 * (E7 ? 1 + TC7 * Math.max(0, 0.6 - o.stam) : 1); s.owner.t = Math.min(s.owner.t, 0.25); if (!s.owner.dr) { s.owner.dr = true; P(pl).dr++; s.stats.dribbles[pl.team]++; } }   // beaten by the dribble (counted once per carry)
  }

  function header(cands) {                            // aerial duel: best jump wins, then heads at goal, on to a team-mate, or clear
    let p = cands[0], bs = -1; for (const c of cands) { const v = (E16 ? BASE + 10 * f16(c, "air") + (c.hgt - 180) * 0.12 + 2.5 * f16(c, c.team === s.lastTeam ? "run" : "mrk") + (E21 && c.team !== s.lastTeam ? DU21 + (E22 && s.sp22 && s.sp22.go ? DS22 * (0.6 + 0.8 * drill22(c.team)) : 0) : 0) + (E22 && s.sp22 && s.sp22.go && s.sp22.ids.includes(c.id) ? JR22 * clamp((hyp(c.vx, c.vy) - 2) / 4, 0, 1) : 0) : c.e.hea + (E8 ? (c.hgt - 180) * 0.12 + (c.str - 11) * 0.06 : 0)) + rand() * (E3 ? 4.5 : 8); if (v > bs) { bs = v; p = c; } }
    const b = s.ball, team = p.team, gx = goalX(team), d = right(team) ? 1 : -1;
    for (const c of cands) c.cool = 0.5;
    if (s.offs && s.offs.team === team && s.offs.ids.includes(p.id)) { s.stats.offsides[team]++; log("offside", team, p.num); if (E12) { const ev = s.events[s.events.length - 1]; ev.m = s.offs.m[p.id]; ev.lx = s.offs.lx; ev.x = Math.round(p.x * 10) / 10; ev.y = Math.round(p.y * 10) / 10; ev.dt = Math.round((s.time - s.offs.t) * 10) / 10; } setRestart("freekick", 1 - team, p.x, p.y, 3); s.restart.indirect = true; return; }
    if (s.pending && s.pending.team === team && s.pending.from !== p.id) { s.stats.passesOk[team]++; P(players[s.pending.from]).pc++; s.assist = { id: s.pending.from, team, t: s.time }; }
    if (E16) s.lp16 = s.pending && s.pending.team === team && s.pending.from !== p.id ? { team, kind: s.pending.kind, lofted: s.pending.lofted, L: s.pending.L || 0, t: s.time } : s.lp16 && s.lp16.team === team ? s.lp16 : null;
    s.pending = null; s.offs = null; if (s.shot) s.shot.live = false; s.lastTouch = p.id; s.lastTeam = team; s.stats.headers[team]++; if (E12) offs12(p);   // engine 12: a header on is a new play
    const dGoal = hyp(gx - p.x, CY - p.y), f = E16 ? f16(p, "hdr") : F(p.e.hea); let tx, ty, power, vz = 1.5;
    if (E22 && s.spRun && s.sp22 && s.sp22.kind === "near" && s.sp22.go && !s.sp22.fl && s.sp22.ids.includes(p.id) && (p.y - CY) * s.sp22.far < -1.2 && rand() < FLK22) { const S = s.sp22, m = S.ids.map(i => players[i]).filter(q => q !== p && (q.y - CY) * S.far > -1 && !q.off).sort((x, y) => (y.y - x.y) * S.far)[0];   // engine 22: the flick-on
      if (m) { S.fl = true; s.x22.fl[team]++; s.stats.passes[team]++; tx = gx + S.d * (4 + 2 * rand()); ty = CY + S.far * (2.6 + 2.2 * rand()); const L = hyp(tx - b.x, ty - b.y), v = 9 + L * 0.35, a = Math.atan2(ty - b.y, tx - b.x) + (rand() - 0.5) * 0.4 * (1 - 0.5 * f); b.vx = Math.cos(a) * v; b.vy = Math.sin(a) * v; b.vz = 9.81 * (L / v) / 2 - 0.3; s.pending = { team, from: p.id, to: m.id, tx, ty, t0: s.time, kind: "flick", lofted: true, L }; s.spRun.best = m.id; s.spRun.until = s.time + 1.5; S.go = S.ids.map(() => s.time); s.kicks++; log("flick", team, p.num, p.name); return; } }
    if (E23 && dGoal < 14 && s.sp22 && s.sp22.go) { let nr = 9; for (const q of on(1 - team)) if (q.role !== "GK") nr = Math.min(nr, dist(q, p)); if (rand() < clamp(LS23 - 0.35 * f16(p, "hdr"), 0.15, 0.8) * (nr < 1.6 ? 1.15 : nr < 2.6 ? 0.9 : 0.5)) { const a = rand() * 6.283, v = 4 + 5 * rand(); b.vx = Math.cos(a) * v; b.vy = Math.sin(a) * v; b.vz = 1 + 2.5 * rand(); s.pending = null; return; } }   // jostled: the ball drops loose in the box
    if (dGoal < 14) {                                 // header at goal
      tx = gx; ty = CY + (rand() - 0.5) * PITCH.goal * (E5 ? HSP : 1.3); power = 14 + f * 3 + rand() * 3;
      const a = Math.atan2(ty - p.y, tx - p.x) + (rand() - 0.5) * 0.42 * (E23 ? HA23 : 1) * (1 - (E3 ? 0.85 : 0.5) * f); b.vx = Math.cos(a) * power; b.vy = Math.sin(a) * power; b.vz = -1 + rand() * 2; b.z = Math.min(b.z, 2.2);
      const t = (gx - p.x) / b.vx, yg = p.y + b.vy * t, onT = t > 0 && Math.abs(yg - CY) < PITCH.goal / 2;
      s.stats.shots[team]++; if (!E16) s.stats.xg[team] += xgOf(p.x, p.y, team) * (E15 ? HX15 : 0.45) * (E15 ? XGK15 : E11 ? XGK11 : XGK); if (onT) s.stats.onTarget[team]++; P(p).sh++; log("header", team, p.num, p.name); if (E15 && !E16) st15(team, xgOf(p.x, p.y, team) * HX15);
      s.shot = { team, by: p.id, live: true, yg: clamp(yg, CY - 4.5, CY + 4.5), onT, head: true }; if (E16) { s.shot.e16 = shot16(p, undefined, true, xgOf(p.x, p.y, team), onT, yg, null); s.shot.e16.onT = onT; } if (E8) s.shot.t0 = s.time; return; }
    let best = null, bd = 1e9; for (const q of on(team)) { if (q === p) continue; const dd = dist(q, p), fw = (q.x - p.x) * d; if (dd > 4 && dd < 18 && dd - fw * 0.5 < bd) { bd = dd - fw * 0.5; best = q; } }
    if (best && Math.abs(p.x - goalX(1 - team)) > 22) { tx = best.x; ty = best.y; power = 7 + dist(best, p) * 0.5; s.stats.passes[team]++; s.pending = { team, from: p.id, to: best.id }; }
    else { tx = p.x + d * 20; ty = p.y + (p.y > CY ? 8 : -8); power = 13 + f * 2; vz = 4; }                 // defensive header away
    const a = Math.atan2(ty - p.y, tx - p.x) + (rand() - 0.5) * 0.5 * (1 - 0.5 * f); b.vx = Math.cos(a) * power; b.vy = Math.sin(a) * power; b.vz = vz;
  }

  function headSave(k, sh) {                       // engine 5: a header is not saved like a slow shot; the keeper's reach, the header's quality and its placement decide
    const by = players[sh.by], q = by ? (E16 ? f16(by, "hdr") : F(by.e.hea)) : 0, wide = Math.abs(sh.yg - k.y);
    return clamp((E7 ? HSV7 : E6 ? HSV6 : HSV) + 0.025 * ((E16 ? k16(k, "gref") : k.e.kee) - 13) - HQ * q - (wide > 2.2 ? 0.16 : wide > 1.2 ? 0.07 : 0), 0.25, 0.96); }
  function keeper(p) {                                // one save attempt per shot
    const b = s.ball, sh = s.shot; sh.live = false;
    if (E6 && !sh.head) { const speed = hyp(b.vx, b.vy) || 1, off = Math.abs((p.x - b.x) * b.vy - (p.y - b.y) * b.vx) / speed, t = (sh.x != null ? hyp(sh.x - p.x, sh.y - p.y) : 10) / speed;   // engine 6: how far the ball passes from him against how far he can get in the time the shot gives him
      const cover = Math.max(0, t - RT6) * DV6 * (1 + 0.04 * (p.e.kee - 13)), ps = sh.pen ? clamp(PKS6 + 0.02 * ((E16 ? 0.5 * (k16(p, "gone") + k16(p, "gref")) : p.e.kee) - 13) - (E16 ? 0.25 : 0.1) * (sh.q || 0), 0.05, 0.6) : clamp(1 / (1 + Math.exp((off - cover - SVM6) / 0.35)), 0.02, 1) * clamp(PM6 + KEE * (p.e.kee - 13) - FQ6 * (sh.q || 0), 0.3, 0.97);
      if (rand() >= ps) { p.cool = 1.5; return; }
      if (sh.onT) { s.stats.saves[p.team]++; P(p).sv++; log("save", p.team, p.num, p.name); if (E16 && sh.e16) sh.e16.out = "saved"; }
      s.lastTouch = p.id; s.lastTeam = p.team; s.pending = null; if (!E12) s.offs = null;   // engine 12: a save does not reset offside
      if (rand() < 0.6) { b.vx = b.vy = b.vz = 0; b.z = 0; b.x = p.x; b.y = p.y; s.held = { id: p.id, t: 1.4 }; }
      else { b.vx = b.vx * (rand() < 0.5 ? -0.3 : 0.35); b.vy = (rand() < 0.5 ? -1 : 1) * (9 + rand() * 6); b.vz = 2 + rand() * 3; p.cool = 0.8; }
      return; }
    const speed = hyp(b.vx, b.vy), ps0 = clamp(1.8 + 0.04 * Math.max(0, -s.teams[p.team].mentality) - speed / 40 + 0.12 * F(p.e.kee), 0.45, 0.95), ps = !E5 ? ps0 : sh.head ? headSave(p, sh) : clamp(ps0 + KEE * (p.e.kee - 13), 0.4, 0.985);   // engine 5: the keeper's skill decides how many he stops (it never counted while the chance was capped)
    if (rand() >= ps) { p.cool = 1.5; return; }       // beaten
    if (sh.onT) { s.stats.saves[p.team]++; P(p).sv++; log("save", p.team, p.num, p.name); }
    s.lastTouch = p.id; s.lastTeam = p.team; s.pending = null; if (!E12) s.offs = null;
    if (rand() < 0.6) { b.vx = b.vy = b.vz = 0; b.z = 0; b.x = p.x; b.y = p.y; s.held = { id: p.id, t: 1.4 }; }
    else { b.vx = b.vx * (rand() < 0.5 ? -0.3 : 0.35); b.vy = (rand() < 0.5 ? -1 : 1) * (9 + rand() * 6); b.vz = 2 + rand() * 3; p.cool = 0.8; }   // parry back into play or behind
  }

  function think() {                                  // every 10 ticks with the ball at someone's feet: team-mates find space and time runs in behind
    const o = players[s.owner.id], team = o.team, c = s.teams[team], d = right(team) ? 1 : -1, L = s.line ? s.line[team] : null;
    s.runs = s.runs || {}; s.support = s.support || {}; const dl21 = E21 ? (c.counter && s.wonTeam === team && s.time - s.wonAt < 9 ? 1.5 : DD21) : 1;
    for (const k in s.runs) if (s.runs[k].until < s.time) delete s.runs[k];
    const mates = on(team).filter(q => q !== o && q.role !== "GK"), pr = pressureOn(o);
    if (pr > 2.4 && L !== null && group(o.role) !== "GK") for (const q of mates) {                 // runs in behind the defence
      if (s.runs[q.id]) continue; const g = group(q.role); if (g === "DEF" && !(c.mentality >= 1 && /^(LB|RB|LWB|RWB)$/.test(q.role))) continue;
      const gap = L * d - q.x * d; if (gap < -0.5 || gap > 12 || (q.x - o.x) * d < -4) continue;
      const pr2 = dl21 * (E20 ? 0.7 : 1) * (g === "ATT" ? 0.09 : 0.035) * (1 + 0.15 * c.mentality) * (1 + (E16 ? clamp(0.9 * f16(q, "run"), -0.7, 1) : 0.4 * F(q.e.pac))) * (c.passing === 2 ? 1.3 : 1) * (E19 ? 1 + 0.7 * ord(q, "F") - 0.7 * ord(q, "f") : 1) * ({ af: 1.4, poa: 1.2, f9: 0.4, tm: 0.5, aps: 1.5, dlp: 0.3 }[roleOf(q)] || 1) * (c.counter && s.wonAt != null && s.time - s.wonAt < 6 ? 1.8 : 1) * (E19 ? space19(team) : 1);
      if (rand() < pr2) s.runs[q.id] = { x: clamp(L + d * (10 + rand() * 6), 3, W - 3), y: clamp(q.y + (CY - q.y) * (WIDE.test(q.role) ? 0.15 : 0.35) + (rand() - 0.5) * 6, 4, H - 4), until: s.time + 3.2 }; }
    const near = mates.filter(q => !s.runs[q.id]).sort((a, e) => dist(a, o) - dist(e, o) || a.id - e.id).slice(0, E20 ? NS20 : 4); s.support = {};
    const st = mates.filter(q => !s.runs[q.id] && group(q.role) === "ATT" && !near.includes(q) && (q.x - o.x) * d > 26).sort((a, e) => Math.abs(a.y - o.y) - Math.abs(e.y - o.y) || a.id - e.id)[0];
    if (st) near.push(st);                                // a forward comes short when the gap to the ball is too big
    for (const q of near) { const h = home(q); if ((h.x - o.x) * d > 24) { h.x = o.x + d * 20; h.y = h.y + (o.y - h.y) * 0.3; } let bs = null, bu = -1e9;                          // offer an angle: open lane, sensible distance, not on top of a team-mate
      for (let k = -1; k < 10; k++) { const a = k * Math.PI / 5, rr = k < 0 ? 0 : k % 2 ? 4 : 7.5, x = clamp(h.x + Math.cos(a) * rr, 2, W - 2), y = clamp(h.y + Math.sin(a) * rr, 2, H - 2);
        if (L !== null && x * d > Math.max(L * d - 0.5, o.x * d)) continue;
        const dd = hyp(x - o.x, y - o.y); let crowd = 0; for (const m of mates) if (m !== q && hyp(m.x - x, m.y - y) < 6) crowd++;
        let mk = 1e9; for (const e of on(1 - team)) mk = Math.min(mk, hyp(e.x - x, e.y - y));
        const u = (1 - lane(o.x, o.y, x, y, team, 14)) * 0.9 + (E21 ? Math.min(mk, MK21) * 0.05 : Math.min(mk, 6) * 0.05) + threat(x, y, team) * 1.5 - Math.abs(dd - (E20 ? SD20 : E8 ? 11 : 13)) * 0.012 - crowd * 0.06 - rr * 0.004 + (E8 && X8 & 4 ? SUP8 * (Math.min(Math.abs(y - o.y), 9) * 0.006 + (Math.abs(x - o.x) > 3 ? 0.02 : 0)) : 0);   // engine 8: offer a diagonal, not a flat line
        if (u > bu) { bu = u; bs = { x, y }; } }
      if (bs) s.support[q.id] = bs; }
    if (E21 && OLP21 && WIDE.test(o.role) && Math.abs(o.y - CY) > 14 && (right(team) ? o.x : W - o.x) > W * 0.5) { const sd = o.y > CY ? 1 : -1; let f1 = null; for (const q of mates) if (/^(LB|RB|LWB|RWB)$/.test(q.role) && (q.y - CY) * sd > 3 && (o.x - q.x) * d > -2 && (o.x - q.x) * d < 26) f1 = q;   // the full-back goes round the outside of his winger
      if (f1 && !s.runs[f1.id] && rand() < OLP21 * (E22 ? 1.3 : 1) * link21(team, o, f1, 4) * (E7 ? [0.4, 0.8, 1, 1.3, 1.5][c.mentality + 2] : 1) * clamp(1 + 0.8 * sty(f1, "up"), 0.3, 2)) { s.runs[f1.id] = { x: clamp(o.x + d * 12, 3, W - 3), y: CY + sd * (H / 2 - 3), until: s.time + 4, ov: o.id }; s.x21.ov[team]++; if (E22) { n22("overlap", team); if (!s.owner.dir) { s.owner.dir = { x: clamp(o.x + d * 5, 2, W - 2), y: o.y - sd * 5, sp: 5 }; n22("inside", team); } } } }
    if (I5) late10(o, team, d, L); if (E21 && BX21) box21(o, team, d, L, mates);
  }
  function box21(o, team, d, L, mates) {               // engine 21: the box has four places worth attacking and each belongs to one man. He waits off his marker and goes when the ball is about to come, not before
    const gx = goalX(team), dx = (gx - o.x) * d, wide = Math.abs(o.y - CY), B = s.bx21 || (s.bx21 = [null, null]); if (dx > 34 || (wide < 9 && dx > 22)) { B[team] = null; return; }
    const sd = o.y < CY ? -1 : 1, go = wide > 11 && dx < 24 && (s.owner.t < 0.45 || dx < 15), slots = [[7, 3.6 * sd, "near"], [10.5, -0.6 * sd, "spot"], [8, -5.6 * sd, "far"], [16.5, 2.5 * sd, "edge"]], had = B[team] && B[team].id || {}, used = {}, id = {};
    const cs = mates.filter(q => group(q.role) !== "DEF" && !(s.atk10 && s.atk10[team] && s.atk10[team].hold === q.id) && Math.abs(q.x - gx) < 45);
    for (const n of [1, 0, 2, 3]) { const [sx, sy, nm] = slots[n], X = gx - d * sx, Y = CY + sy; let bq = null, bv = 1e9; for (const q of cs) { if (used[q.id]) continue; const isF = q.role === "ST", v = hyp(q.x - X, q.y - Y) - (had[nm] === q.id ? 5 : 0) - (isF && n < 3 ? 6 : 0) + (isF && n === 3 ? 9 : 0) - (WIDE.test(q.role) && n === 2 && (q.y - CY) * sd < 0 ? 5 : 0) - (n === 1 ? 3 * f16(q, "run") + 9 * Math.max(0, air21(q)) : 0); if (v < bv) { bv = v; bq = q; } }
      if (!bq || bv > 30) continue; used[bq.id] = 1; id[nm] = bq.id; if (s.runs[bq.id] && !s.runs[bq.id].box) continue;
      let x = X, y = Y; if (!go) { x = X - d * (n === 3 ? 3 : 5); y = Y - sd * (n === 0 ? 3.5 : 1); } const lim = Math.max(L !== null ? L * d - 0.4 : -1e9, o.x * d - 0.3); if (!go && x * d > lim) x = lim * d; else if (go && x * d > Math.max(lim, o.x * d)) x = lim * d + d * 0.2;
      if (go) { s.runs[bq.id] = { x, y, until: s.time + 1.6, box: 1 }; delete s.support[bq.id]; } else { if (s.runs[bq.id] && s.runs[bq.id].box) delete s.runs[bq.id]; s.support[bq.id] = { x, y }; } }
    B[team] = { id }; }
  function st15(team, xg) { if (xg >= 0.3) s.x15.bigCh[team]++; if (s.assist && s.assist.team === team && s.time - s.assist.t < 4) s.x15.keyP[team]++; }
  function scr15(k, sh) { if (sh.x == null) return 0; const gl = goalX(1 - k.team), lx = gl - sh.x, ly = sh.yg - sh.y, L = hyp(lx, ly) || 1; let n = 0;   // engine 15: bodies across the line of the shot hide it from the keeper
    for (const q of players) { if (q.off || q.role === "GK" || q.id === sh.by) continue; const u = ((q.x - sh.x) * lx + (q.y - sh.y) * ly) / (L * L); if (u > 0.15 && u < 0.9 && Math.abs((q.x - sh.x) * ly - (q.y - sh.y) * lx) / L < 0.9) n++; }
    return SC15 * Math.min(2, n); }
  function seg9(p) { const b = s.ball, ax = b.x - b.vx * DT, ay = b.y - b.vy * DT, dx = b.x - ax, dy = b.y - ay, L2 = dx * dx + dy * dy, u = L2 > 0 ? clamp(((p.x - ax) * dx + (p.y - ay) * dy) / L2, 0, 1) : 0; return hyp(ax + dx * u - p.x, ay + dy * u - p.y); }   // how close the ball came to a player during this tick
  function pressPlan(team) {                          // who closes the ball down this tick, and whether they engage or just jockey
    const c = s.teams[team], b = s.ball, att = 1 - team, adv = right(att) ? b.x / W : 1 - b.x / W;   // how far up the pitch the attackers are
    const cp22 = E22 && s.wonTeam === att && s.wonAt != null && s.time - s.wonAt < CPR22 && adv < 0.62 && c.mentality > -2 && !c.tw.ease && c.press > 0 && !ten22(team) && !c.counter; if (cp22 && s.cp22 !== s.wonAt) { s.cp22 = s.wonAt; n22("counterpress", team); }
    const pc = cp22 ? 2 : prs(c), n = cp22 && c.press === 2 ? 3 : E7 && c.tw.ease ? 1 : pc === 2 || adv > 0.68 ? 2 : pc === 1 && adv > 0.55 ? 2 : 1, touch = Math.abs(b.y - CY) > H * 0.36, engage = pc === 2 ? true : pc === 1 ? adv > 0.36 - 0.03 * c.mentality || touch : adv > 0.55 - 0.03 * c.mentality || (touch && adv > 0.4);   // the touchline is a trap: press there
    const own = goalX(team), sc = p => dist(p, b) + (Math.abs(p.x - own) > Math.abs(b.x - own) + 0.5 ? 7 : 0) - (roleOf(p) === "bwm" ? 5 : 0) - (E19 ? 5 * ord(p, "C") - 5 * ord(p, "c") : 0);   // prefer men goal-side of the ball; a beaten man chasing from behind counts for less
    const cand = on(team).filter(p => p.role !== "GK").sort((a, e) => sc(a) - sc(e) || a.id - e.id);
    return { ids: cand.slice(0, n).map(p => p.id), engage };
  }
  function step() {
    if (s.phase === "full") return;
    while (si < script.length && script[si].tick <= s.tick) { s.inputs.push(script[si]); apply(script[si++]); }
    if (s.tick % 5 === 0) { s.line = [0, 1].map(t => { const d = right(t) ? 1 : -1, xs = on(1 - t).map(o => o.x * d).sort((a, c) => c - a); return xs.length > 1 ? xs[1] * d : null; }); if (E12) { (s.lh12 = s.lh12 || []).push(s.line); if (s.lh12.length > 12) s.lh12.shift(); }
      s.blk = [blockOf(0), blockOf(1)]; s.marks = [assignMarks(0), assignMarks(1)];
      if (I8) for (const t of [0, 1]) { const up = !!s.blk[t].up; if (up) { const fresh = s.time - (s.upT10[t] || -9) > 3; s.upT10[t] = s.time; if (!fresh) continue; s.x10.trap[t]++; for (const p of on(t)) if (/B$/.test(p.role) && rand() < clamp(TF10 - (E16 ? 0.1 * f16(p, "rdg") + 0.1 * f16(p, "cnt") * (s.time > 4200 ? 1.6 : 1) + 0.08 * com16(p.team) : 0.1 * F(p.e.tac)) + 0.2 * Math.max(0, 0.55 - p.stam), 0.02, 0.4)) { p.lag10 = s.time + 1.6; s.x10.trapF[t]++; } } } }   // engine 10: the trap is sprung; a defender who reads it late is left behind the line
    if (E7 && s.tick % 50 === 0) { for (const p of players) { p.mor7 *= DEC7; p.cmp7 *= DEC7; p.agg7 *= DEC7; if (E16 && !p.off) upd16(p); } advise();   // engine 7: shouts wear off; the assistant looks at the game
      for (const t of [0, 1]) { const g = on(t).find(q => q.role === "GK"); if (g && Math.abs(g.x - goalX(1 - t)) > W / 2) s.x7.gkFwd[t]++; } }
    if (E10 && s.lastTeam !== s.lt10) { s.lt10 = s.lastTeam; s.atk10 = [null, null]; }   // engine 10: a new possession is a new attack
    if (E9 && s.owner && s.phase === "play" && dist(players[s.owner.id], s.ball) > 4.2) s.owner = null;   // engine 9: a touch that got away from him is a loose ball
    if (E22 && s.sp22 && s.phase === "play" && (!s.sp22.go || !s.spRun || s.time >= s.spRun.until)) s.sp22 = null;   // the move is over
    if (s.tick % 15 === 0 && s.owner && s.phase === "play") think();
    const b = s.ball, dead = s.phase === "dead";
    if (dead) s.restart.timer -= DT;
    const chaser = [null, null], cd = [1e9, 1e9], second = [null, null], sd = [1e9, 1e9], aerial = [];
    if (!dead) for (const p of players) { if (p.off || p.role === "GK" || (s.pending && s.pending.from === p.id)) continue; const d = dist(p, b), t = p.team;
      if (d < cd[t]) { sd[t] = cd[t]; second[t] = chaser[t]; cd[t] = d; chaser[t] = p; } else if (d < sd[t]) { sd[t] = d; second[t] = p; } }
    let ic10 = null; if (I4 && C4 & 1 && !dead && !s.owner && !s.held) { if (!s.ic10 || s.tick - s.ic10.t >= 3 || s.tick < s.ic10.t) s.ic10 = icept10(); ic10 = s.ic10; for (const t of [0, 1]) if (ic10.ids[t] != null && !players[ic10.ids[t]].off) chaser[t] = players[ic10.ids[t]]; }
    for (const t of [0, 1]) { const c = s.teams[t];                                // the computer manager freshens tired legs
      if (c.ai && s.half === 2 && s.time > 60 * 60 && s.tick % 6000 === 0 && c.subsLeft > 2 && !c.queue.length) {
        const tired = on(t).filter(p => p.role !== "GK").sort((a, e) => a.stam - e.stam)[0], bi = c.bench.findIndex(x => !x.used && x.role !== "GK");
        if (tired && bi >= 0) c.queue.push({ out: tired.id, bench: bi }); } }
    if (s.tick % 4 === 0 || !s.press) s.press = [pressPlan(0), pressPlan(1)]; const press = s.press;
    for (const p of players) {
      if (p.off) continue; if (p.cool > 0) p.cool -= DT; if (E15) s.x15.km[p.team] += hyp(p.vx, p.vy) * DT / 1000;
      if (I3) { if (p.ch10 != null && (!s.owner || players[s.owner.id].team === p.team || s.time - p.ch10 > 1.3)) { if (s.owner && players[s.owner.id].team !== p.team) p.cool = Math.max(p.cool, 0.4); p.ch10 = null; } if (p.set10 && s.tick - p.st10 > 2) p.set10 = 0; }
      if (E7) stam7(p, s.teams[p.team], p.pace0 ? hyp(p.vx, p.vy) / p.pace0 : 0); else { const c = s.teams[p.team], sp = p.pace0 ? hyp(p.vx, p.vy) / p.pace0 : 0;
        p.stam = Math.max(0.2, p.stam - (0.00004 + 0.0001 * sp * (c.press === 2 ? 1.7 : c.press === 0 ? 0.8 : 1) * (1 + 0.2 * c.mentality)) * (1 - 0.3 * F(p.e.sta)) * WX[1] * DT); p.pace = p.pace0 * (0.72 + 0.28 * p.stam); }
      let tx, ty, max = p.pace, urgent = false; p.rn20 = false;
      const shotAtMe = !dead && p.role === "GK" && s.shot && s.shot.live && s.shot.team !== p.team, own = goalX(1 - p.team), dd = right(p.team) ? 1 : -1;
      const loose = !dead && !s.owner && !s.held && !(s.pending && s.pending.team !== p.team && false);
      if (shotAtMe && E8) { const gl = goalX(1 - p.team), sh = s.shot, rt = E9 ? (sh.rt9 != null ? sh.rt9 : (sh.rt9 = clamp(RT9 - 0.007 * ((E16 ? k16(p, "gref") : p.e.kee) - 11) + rand() * 0.07 + (sh.head ? HRT9 : 0) + (sh.wallIds ? WRT10 : 0) + (E22 && (sh.h22 === "first" || sh.h22 === "volley") ? FTK22 : 0) + (E10 ? RT10 : 0) + (E15 ? scr15(p, sh) : 0) + (E16 && rand() < clamp(0.03 + 0.012 * (p.q16.gecc - MQ16.gecc), 0.005, 0.15) ? 0.12 : 0), 0.1, E15 ? 0.6 : 0.5))) : clamp(0.04 - 0.002 * (p.e.kee - 11), 0.02, 0.06);   // engine 8: the keeper sets, reacts after his reaction time, then dives across at a speed set by his agility and height
        const tl20 = E20 ? Math.abs(p.x - b.x) / Math.max(4, Math.abs(b.vx)) : 9;
        if (E20 && !sh.dive && sh.side20 == null) { const y1 = E21 && b.w ? sh.yg : b.vx !== 0 ? b.y + b.vy * Math.max(0, (p.x - b.x) / b.vx) : sh.yg, off = y1 - p.y, d0 = sh.d || 12; sh.side20 = Math.abs(off) < 0.45 ? 0 : (off > 0 ? 1 : -1) * (rand() < clamp((sh.pen ? (E21 ? WR21 : 0.42) : (E21 ? 0.01 : GW20 + (d0 < 9 ? 0.03 : 0))) - 0.008 * (k16(p, "gref") - MK16), 0.01, 0.5) ? -1 : 1); }   // engine 20: the side he goes; now and then a feint or a deflection sends him the wrong way, and a penalty is close to a guess
        if (s.time - sh.t0 < (E20 ? Math.max(0.07, Math.min(rt, s.time - sh.t0 + tl20 - 0.36)) : rt)) { tx = p.x; ty = p.y; if (E20) { p.vx *= 0.9; p.vy *= 0.86; } }
        else { let by = b.vx !== 0 ? b.y + b.vy * Math.max(0, (p.x - b.x) / b.vx) : sh.yg; if (E21 && b.w) by += (sh.yg - by) * clamp(KRD21 + 0.03 * (k16(p, "gref") - MK16), 0.5, 1); tx = p.x + (gl + (gl === 0 ? 0.8 : -0.8) - p.x) * 0.3; ty = clamp(by, CY - 4, CY + 4); max = (E9 ? DV9 * (E10 ? DV10 : 1) * (E14 ? DV14 : 1) + 0.14 * ((E16 ? k16(p, "gref") : p.e.kee) - 11) : 6 + 0.12 * (p.e.kee - 11)) + 0.04 * ((p.hgt || 186) - 186); urgent = true;
          if (E20) { max *= GV20; if (sh.side20 && (ty - p.y) * sh.side20 < 0 && (!sh.dive || (sh.dive.dir || 0) === sh.side20)) { ty = (sh.dive ? sh.dive.y : p.y) + sh.side20 * 1.5; } }
          if (!sh.dive) { sh.dive = { id: p.id, dir: E20 ? sh.side20 || 0 : ty > p.y ? 1 : -1, t0: s.time, x: p.x, y: p.y, z: sh.zg != null ? clamp(sh.zg, 0, 2.4) : 0.5 }; s.dive = sh.dive; if (E15) { const v = hyp(b.vx, b.vy) || 1, tl = Math.abs(gl - b.x) / Math.max(1, Math.abs(b.vx)); sh.cap15 = DC15 * (E16 ? DC16 : 1) + 0.06 * ((E16 ? k16(p, "gpos") : p.e.kee) - 11) + SF15 * Math.max(0, tl - 0.45); } }
          if (E15 && sh.cap15 != null) ty = clamp(ty, sh.dive.y - sh.cap15, sh.dive.y + sh.cap15); } }   // engine 15: one dive moves him so far; with time in hand he shuffles across first
      else if (shotAtMe) { const gl = goalX(1 - p.team); tx = gl + (gl === 0 ? 1.2 : -1.2); ty = s.shot.yg; max *= 1.25; }
      else if (!dead && s.owner && s.owner.id === p.id) {                        // on the ball: shield on the first touch, then run into the chosen space
        const dir = s.owner.dir; if (dir) { tx = dir.x; ty = dir.y; max *= (group(p.role) === "DEF" ? 0.72 : 0.84) + (E5 ? DRI : 0.02) * ((E16 ? f16(p, "car") : F(p.e.dri)) * 10);  let gs = 1e9, wall = false; const hx = tx - p.x, hy = ty - p.y, hl = hyp(hx, hy) || 1;
          for (const q of players) { if (q.off || q.team === p.team) continue; const k = dist(q, p); if ((q.x - p.x) * dd > 0) gs = Math.min(gs, k); if (k < 2.2 && ((q.x - p.x) * hx + (q.y - p.y) * hy) / (hl * (k || 1)) > 0.45) wall = true; }
          if (wall) { max *= E16 ? clamp(0.24 + 0.25 * f16(p, "shd"), 0.1, 0.45) : E8 ? clamp(0.22 + 0.02 * (p.str - 11), 0.1, 0.4) : 0.22; s.owner.t = Math.min(s.owner.t, 0.25); } else if (gs < 2.8) max *= 0.55 + (E5 ? 2 * DRI : 0.04) * ((E16 ? f16(p, "car") : F(p.e.dri)) * 10); }
        else { tx = p.x + dd * 1.5; ty = p.y; max *= 0.35; }
        if (E9) { const k9 = dist(p, b), v9 = hyp(p.vx, p.vy); if (dir && k9 > 1) { tx = b.x + b.vx * 0.15; ty = b.y + b.vy * 0.15; }
          if (v9 > 1) { const cs = ((tx - p.x) * p.vx + (ty - p.y) * p.vy) / ((hyp(tx - p.x, ty - p.y) || 1) * v9); max *= 1 - 0.4 * clamp((1 - cs) / 2, 0, 1) * (1 - (E16 ? 0.5 * f16(p, "trn") : 0.3 * F(p.e.dri))); } } }   // turning with the ball costs speed
      else if (E22 && !dead && !s.held && s.pending && s.pending.kind === "over" && s.pending.to === p.id && !s.owner && (b.z > 1.2 || b.bk22)) { tx = s.pending.tx; ty = s.pending.ty; urgent = true; }   // he runs onto it, looking over his shoulder
      else if (!dead && !s.held && s.pending && s.pending.to === p.id && !s.owner) { const ax = s.pending.tx != null ? s.pending.tx : b.x, ay = s.pending.ty != null ? s.pending.ty : b.y;   // meet the pass
        const tb = hyp(b.vx, b.vy) > 1 ? Math.min(1, hyp(ax - b.x, ay - b.y) / hyp(b.vx, b.vy)) : 0; tx = b.x + (ax - b.x) * 0.6 + b.vx * 0.15 * tb; ty = b.y + (ay - b.y) * 0.6 + b.vy * 0.15 * tb; urgent = true; }
      else if (!dead && !s.held && !s.owner && (p === chaser[p.team] || (E20 && ic10 && ic10.gk && ic10.gk[p.team] && p.role === "GK") || (p.role === "GK" && dist(p, b) < (E16 ? (b.z > 1.2 ? 11 + clamp(1.2 * (k16(p, "gcmd") - MK16), -5, 6) : 14 + clamp(0.9 * (k16(p, "gtro") - MK16), -5, 6)) : 14) && Math.abs(b.x - own) < 18)) && !(E5 && s.spRun && s.time < s.spRun.until && s.spRun.team === p.team && s.spRun.ids.includes(p.id) && (E22 && s.sp22 && s.sp22.go || p.id !== s.spRun.best))) { const q10 = E20 && p.role === "GK" && ic10 && ic10.gk && ic10.gk[p.team] ? ic10.gk[p.team] : ic10 && ic10.ids[p.team] === p.id && b.z < 1 ? ic10.pts[p.team] : null; if (q10) { tx = q10.x; ty = q10.y; } else { tx = b.x + b.vx * 0.3; ty = b.y + b.vy * 0.3; } urgent = true; }
      else if (!dead && !s.held && s.owner && players[s.owner.id].team !== p.team && press[p.team].ids.includes(p.id)) {   // close down: engage, or show him wide from 3 m
        const o = players[s.owner.id], first = press[p.team].ids[0] === p.id;
        const h20 = E20 ? hold20(p, o, first) : 0;
        if (h20 > 0) { if (h20 > 20) { const t = target(p); tx = t.x; ty = t.y; max = Math.min(max, VA20 + VB20 * hyp(tx - p.x, ty - p.y)); } else { const ux = own - o.x, uy = CY - o.y, ul = hyp(ux, uy) || 1; tx = o.x + ux / ul * h20 + o.vx * 0.3; ty = o.y + uy / ul * h20 + o.vy * 0.3; const g = hyp(tx - p.x, ty - p.y); max = Math.min(max, Math.max(hyp(o.vx, o.vy) + 0.4, VA20 + 0.6 * g)); } }   // engine 20: hold him up at a distance until there is a reason to go
        else if ((I3 && first) || (I4 && C4 & 2 && !first)) { const m10 = first ? close10(p, o, press[p.team].engage) : cover10(p, o, press[p.team].engage); tx = m10.x; ty = m10.y; urgent = m10.u; if (m10.max != null) max = Math.min(max, m10.max); }
        else if (first && press[p.team].engage) { const gap = dist(p, o); tx = o.x + o.vx * 0.25 + (own - o.x) / (Math.abs(own - o.x) || 1) * Math.min(0.9, gap * 0.2); ty = o.y + o.vy * 0.25; urgent = gap > 3; if (!urgent) max = Math.max(hyp(o.vx, o.vy) + 0.6, 2); }
        else if (first) { tx = o.x + (own - o.x) / (Math.abs(own - o.x) || 1) * 3.2; ty = o.y + (CY - o.y) * 0.08; max *= 0.85; }
        else if (press[p.team].engage && Math.abs(o.x - own) < 30) { tx = o.x + (own - o.x) / (Math.abs(own - o.x) || 1) * 1.2; ty = o.y + (CY - o.y) * 0.15; urgent = dist(p, o) > 3; }   // near goal the second man doubles up
        else { let m = null, md = 1e9; for (const q of on(o.team)) { if (q === o || q.role === "GK") continue; const k = dist(q, o); if (k < md) { md = k; m = q; } }   // second man cuts the easy pass
          if (m) { tx = o.x + (m.x - o.x) * 0.55; ty = o.y + (m.y - o.y) * 0.55; } else { const t = target(p); tx = t.x; ty = t.y; } } }
      else { const t = target(p); tx = t.x; ty = t.y; const atk = E5 && !dead && s.spRun && s.time < s.spRun.until && (s.spRun.ids.includes(p.id) && !(E22 && s.sp22 && s.sp22.go && s.time < s.sp22.go[s.sp22.ids.indexOf(p.id)]) || E22 && s.sp22 && s.sp22.mk.includes(p.id) || (s.spRun.dids.includes(p.id) && hyp(tx - p.x, ty - p.y) > 0.5)) && !s.owner;   // engine 5: a set-piece runner attacks the ball flat out
        if (atk) urgent = true;
        if (!dead && !atk) for (const q of players) { if (q === p || q.off || q.team !== p.team) continue; const sx = tx - q.x, sy = ty - q.y, sd = hyp(sx, sy); if (sd < 4.5 && sd > 0.01) { tx += sx / sd * (4.5 - sd) * 0.6; ty += sy / sd * (4.5 - sd) * 0.6; } }
        const far = hyp(tx - p.x, ty - p.y), run = (s.runs && s.runs[p.id]) || atk || (I5 && !dead && lateRun(p)) || (E7 && ((p._br7 != null && s.time - p._br7 < 0.3) || (p.role === "GK" && gkUp(p.team)))) || (E6 && GKU6 && p.role === "GK" && !dead && hyp(b.x - own, b.y - CY) < 30);
        max *= dead ? (E5 && s.restart && (s.restart.type === "corner" || s.restart.type === "freekick") && s.restart.team === p.team && hyp(tx - p.x, ty - p.y) > 8 ? 0.85 : 0.6) : run ? 1 : far > 10 ? 0.95 * (E16 && s.lastTeam === 1 - p.team ? clamp(1 + 0.15 * f16(p, "wrk"), 0.88, 1.05) : 1) : s.lastTeam === 1 - p.team ? 0.78 * (E16 ? clamp(1 + 0.2 * f16(p, "wrk"), 0.85, 1.15) : 1) : 0.62;
        p.rn20 = E20 && !dead && (!!run || p.role === "GK");
        if (E22 && !dead && p.role === "GK" && p.dn22 > s.time) { max = 0.6; } else if (E22 && !dead && t.rush) max = Math.min(max, 1.2 + 2 * far); else if (E20 && !dead && p.role === "GK") max = Math.min(max, 1 + 0.9 * far); else if (E20 && !dead && !run) max = Math.min(max, (far < 16 ? Math.min(VC20, VA20 + VB20 * far) : VC20 + (far - 16) * 0.25) * (s.lastTeam === 1 - p.team ? (Math.abs(tx - own) < Math.abs(p.x - own) - 1.5 ? (E21 && t.mk ? 4 : E21 && Math.abs(b.x - own) < 60 && group(p.role) !== "ATT" && Math.abs(b.x - own) < Math.abs(p.x - own) + 14 ? RB21 : RV20) : E21 && t.mk ? 2.4 : 1.05) : 1)), E21 && t.mk && (max = Math.max(max, Math.min((p.pace || 7.5) * 0.9, hyp(t.mk.vx, t.mk.vy) + 0.5 + 0.8 * far)));   // engine 20: walk near your place, jog when it moves, sprint only when it is far away
        else if (E11 && !dead && !run) { const ours = s.owner && players[s.owner.id].team === p.team, hold = ours ? HOLD11 * 0.75 : HOLD11; if (far < hold) { tx = p.x; ty = p.y; } else max = Math.min(max, far < 6 ? WALK11 + 0.25 * far : far < 14 ? JOG11 : max); } }
      if (E7 && !dead) { if (s.owner && players[s.owner.id].team !== p.team && press[p.team].ids.includes(p.id)) max *= (0.85 + 0.15 * s.teams[p.team].eff) * (E16 ? clamp(1 + 0.12 * f16(p, "wrk"), 0.9, 1.1) : 1); if (p.role !== "GK") max *= 1 + 0.03 * p.mor7; }   // engine 7: pressing as well as the plan is executed; motivated legs work harder
      const dx = tx - p.x, dy = ty - p.y, d = hyp(dx, dy) || 1e-9, want = urgent ? max : Math.min(max, d * 1.6);
      if (E8 && X8 & 8) { const w8 = d < 0.3 && !urgent ? 0 : urgent ? max : Math.min(max, d * (E20 && !p.rn20 && !(s.owner && s.owner.id === p.id) ? 0.9 : 1.6)), ax = dx / d * w8 - p.vx, ay = dy / d * w8 - p.vy, al = hyp(ax, ay) || 1e-9;   // engine 8: speed up and turn at a human rate, brake into position instead of zig-zagging
        const cap = (shotAtMe ? ACC8 * 3 : urgent ? ACC8 * (E20 ? 1 : 1.35) : E20 && !p.rn20 && !(s.owner && s.owner.id === p.id) ? AC20 : ACC8) * (0.85 + (E16 ? 0.06 + 0.45 * f16(p, "acl") : 0.03 * (p.e.pac - 11)) + 0.15 * p.stam) * DT, k8 = shotAtMe ? Math.min(1, ((E20 ? GA20 : 24) + 0.8 * ((E16 ? k16(p, "gref") : p.e.kee) - 11)) * DT / al) : Math.min(4 * DT, cap / al); p.vx += ax * k8; p.vy += ay * k8; }
      else { p.vx += (dx / d * want - p.vx) * 4 * DT; p.vy += (dy / d * want - p.vy) * 4 * DT; }
      p.x = clamp(p.x + p.vx * DT, 0.3, W - 0.3); p.y = clamp(p.y + p.vy * DT, 0.3, H - 0.3);
      if (dead || s.held) continue;
      if (shotAtMe) { if (E22 && p.dn22 > s.time) continue; if (E9 && !s.shot.pen) { const R = RCH9 + (E23 && s.shot.head ? HD23 * clamp(hyp(p.x - players[s.shot.by].x, p.y - players[s.shot.by].y) - 2, 0, 9) : 0) + (E22 && s.shot.h22 === "slot" ? SPR22 + 0.01 * (k16(p, "gone") - MK16) : 0) + 0.012 * ((p.hgt || 186) - 186) + 0.012 * ((E16 ? k16(p, s.shot.d < 12 ? "gone" : "gref") : p.e.kee) - 11), k9 = seg9(p); if (k9 < R && b.z < 2.35 + 0.012 * ((p.hgt || 186) - 186) + (E16 ? 0.03 * (k16(p, "gaer") - MK16) : 0)) save9(p, k9 / R); } else if (dist(p, b) < REACH && b.z < 2.4) keeper(p); continue; }
      if (E22 && s.owner && s.tick % 5 === 0 && s.wonAt != null && s.time - s.wonAt < 8 && p.role !== "GK" && !p.yellow && s.wonTeam === 1 - p.team && players[s.owner.id].team !== p.team) { const pl = players[s.owner.id], av = Math.abs(pl.x - own) / W; if (av > 0.25 && av < 0.65 && dist(p, pl) < 1.7 && hyp(pl.vx, pl.vy) > 4) { let nb = 0; for (const q of on(p.team)) if (q !== p && q.role !== "GK" && Math.abs(q.x - own) < Math.abs(pl.x - own) - 1) nb++; if (nb <= 3 && rand() < PRF22 * clamp(1 + 0.5 * f16(p, "agg"), 0.3, 2)) { n22("proffoul", p.team); s.owner = null; log("proffoul", p.team, p.num, p.name); awardFoul(p, pl.x, pl.y, 0.6); return; } } }
      if (s.owner && E9) { const pl = players[s.owner.id]; if (p.team !== pl.team && p.cool <= 0) { const kb = dist(p, b), off = dist(pl, b), open = off > 0.9 && kb < off; if ((kb < 1 || (dist(p, pl) < 1.1 && off < 1.2)) && (I3 && p.ch10 != null ? true : rand() < (open ? (I3 ? DO10 : DO9) : I3 ? DB10 : DU9) * (1 + 0.5 * p.agg7))) tackle(p, open); } }
      else if (s.owner) { const pl = players[s.owner.id]; if (p.team !== pl.team && p.cool <= 0 && dist(p, pl) < 1.25 && rand() < 0.035 * (E7 ? 1 + 0.5 * p.agg7 : 1)) tackle(p); }
      else if (E9 && s.shot && s.shot.live && p.team !== s.shot.team && p.role !== "GK") { if (p.cool <= 0 && b.z < 1.7 && seg9(p) < BL9 * (E16 ? BL16 * clamp(1 + 0.5 * f16(p, "blk"), 0.6, 1.5) : 1) * (E19 ? 1 + BL19 * clamp(-brave(p.team), -0.6, 1.3) : 1) && !(s.shot.wallIds && s.shot.wallIds.includes(p.id))) block9(p); }
      else if (E22 && p.cool <= 0 && b.z >= 0.6 && b.z < 1.35 && p.role !== "GK" && s.lastTeam === p.team && s.lastTouch !== p.id && dist(p, b) < 1.15 && (p.v22 == null || s.time - p.v22 > 1) && (p.v22 = s.time, first22(p, null, true))) strike22(p, true);   // engine 22: a volley
      else if (p.cool <= 0 && b.z < 0.6 && dist(p, b) < (s.pending && s.pending.to === p.id ? 1.4 : E9 && s.pending && s.pending.team !== p.team ? IC9 + (E20 ? IC20 : 0) + (E21 && Math.abs(p.x - goalX(1 - p.team)) < 26 ? IB21 : 0) + (E16 ? IC16 + 0.3 * f16(p, "rdg") : 0.02 * (p.e.tac - 11)) : 0.9)) receive(p);
      else if (E16 && CL16 && p.role === "GK" && p.cool <= 0 && s.lastTeam !== p.team && b.z >= 1.4 && b.z < 3.1 && b.vz < 0 && Math.abs(b.x - own) < 12 && Math.abs(b.y - CY) < 14 && dist(p, b) < 2.1 + 0.08 * (k16(p, "gaer") - MK16)) claim16(p);   // engine 16: the keeper comes for a high ball in his area
      else if (p.cool <= 0 && (p.role !== "GK" || (E7 && gkUp(p.team) && Math.abs(p.x - own) > 30)) && b.z >= 1.4 && b.z < (E21 ? jump21(p) : 2.7) && b.vz < 0 && dist(p, b) < (E5 && s.spRun && s.time < s.spRun.until && p.team !== s.spRun.team ? DR : E22 && s.sp22 && s.sp22.go && s.time < (s.spRun ? s.spRun.until : 0) && s.sp22.ids.includes(p.id) ? RR22 : E22 && s.sp22 && s.sp22.go && s.sp22.mk.includes(p.id) ? DR : 1.1)) aerial.push(p);   // engine 5: goal-side defenders meet a set-piece delivery from a little further
      if (s.phase === "dead") break;
    }
    if (E21 && aerial.length && s.pending && s.pending.kind === "cross") for (const q of players) if (!q.off && q.role !== "GK" && q.cool <= 0 && !aerial.includes(q) && dist(q, b) < 2.4 && jump21(q) > b.z - 0.05) aerial.push(q);   // engine 21: a cross is fought for: everyone near it goes up, and the best leap wins it
    if (aerial.length && s.phase === "play" && !s.owner && !s.held) header(aerial);
    // referee follows play from a diagonal
    { const r = s.ref, tx = clamp(b.x - 7, 4, W - 4), ty = clamp(b.y + (b.y > CY ? -9 : 9), 4, H - 4);
      const dx = tx - r.x, dy = ty - r.y, d = hyp(dx, dy) || 1e-9, v = Math.min(6.5, d * 1.5); r.x += dx / d * v * DT; r.y += dy / d * v * DT; }

    if (s.phase === "dead") {                         // take the restart when ready
      const rs = s.restart, t = players[rs.taker];
      const waitRun = E5 && rs.timer > -12 && (rs.type === "corner" || (rs.type === "freekick" && fkPlan(rs.team) && fkPlan(rs.team).mode === "cross")) && (E22 && s.sp22 ? s.sp22.ids.concat(s.sp22.sh != null ? [s.sp22.sh] : []).map(i => players[i]) : setRunners(rs.team, rs.type === "corner" ? s.teams[rs.team].corner : fkPlan(rs.team))).some(q => q && dist(q, target(q)) > 3);   // engine 5: the taker waits for the runners to arrive
      if (E22 && rs.type === "freekick" && rs.pl22 == null) { rs.pl22 = 1; plan22(rs.type, rs.team); }
      if (rs.timer <= 0 && !waitRun && (dist(t, b) < 1.2 || rs.timer < -6)) {
        if (rs.timer < -6) { t.x = b.x; t.y = b.y; }
        if (rs.type === "kickoff") for (const p of players) { if (p.off || p === t) continue; const tg = target(p); if (dist(p, tg) > 3) { p.x = tg.x; p.y = tg.y; p.vx = p.vy = 0; } }
        s.phase = "play"; if (E16) s.o16 = { k: rs.type, team: rs.team, t: s.time }; kick(t, rs.type); s.restart = null;
      }
    } else if (s.held) {                              // keeper holds, then distributes
      const g = players[s.held.id]; b.x = g.x; b.y = g.y; s.held.t -= DT;
      if (s.held.t <= 0) { s.held = null; s.hand12 = E12; kick(g, "goalkick"); s.hand12 = false; }   // engine 12: from the keeper's hands is open play for offside (only a real goal kick is exempt)
    } else if (s.owner) {                             // ball at the feet
      const o = players[s.owner.id]; s.stats.poss[o.team]++;
      if (E21) b.w = 0; if (E9) { const ow = s.owner, kx = b.x - o.x, ky = b.y - o.y, kb = hyp(kx, ky), sp = hyp(o.vx, o.vy); b.z = 0; b.vz = 0;   // engine 9: the ball is pushed ahead in touches and rolls free between them; standing, it sits at his feet
        if (ow.dir && sp > 1.2) { const k = Math.max(0, 1 - 0.9 * WX[0] * DT); b.vx *= k; b.vy *= k; b.x = clamp(b.x + b.vx * DT, 0.3, W - 0.3); b.y = clamp(b.y + b.vy * DT, 0.3, H - 0.3);
          if (kb < 0.75 && (ow.tc9 == null || s.time - ow.tc9 > 0.16)) { const hx = ow.dir.x - o.x, hy = ow.dir.y - o.y, f = F(o.e.dri), dd2 = right(o.team) ? 1 : -1; let gs = 1e9; for (const q of players) if (!q.off && q.team !== o.team && ((q.x - o.x) * hx + (q.y - o.y) * hy) > 0) gs = Math.min(gs, dist(q, o));
            const close = gs < 3.5, Lt = close ? 0.8 + 0.35 * (1 - f) : clamp(1 + sp * 0.33, 1.4, 3.4), a = Math.atan2(hy, hx) + (rand() - 0.5) * (close ? 0.45 : 0.25) * (1 - 0.6 * f), v = sp + 2 * Lt; b.vx = Math.cos(a) * v; b.vy = Math.sin(a) * v; ow.tc9 = s.time; ow.n9 = (ow.n9 || 0) + 1; } }
        else { const ux = sp > 0.4 ? o.vx / sp : (right(o.team) ? 1 : -1), uy = sp > 0.4 ? o.vy / sp : 0, gx9 = o.x + ux * 0.45 - b.x, gy9 = o.y + uy * 0.45 - b.y, g9 = hyp(gx9, gy9), st9 = Math.min(g9, 7 * DT + sp * DT); if (g9 > 1e-6) { b.x += gx9 / g9 * st9; b.y += gy9 / g9 * st9; } b.vx = o.vx; b.vy = o.vy; } }
      else { b.x = clamp(o.x + (right(o.team) ? 0.5 : -0.5), 0.1, W - 0.1); b.y = o.y; b.z = 0; b.vx = o.vx; b.vy = o.vy; b.vz = 0; }
      s.owner.t -= DT;
      if (s.tick % 5 === 0 && ((s.owner.dir && hyp(goalX(o.team) - o.x, CY - o.y) < 24) || !(E20 && o.hu20 && s.time - o.hu20 < 1.6 && sty(o, "hold") > 0.1) && (I3 ? pressureOn(o) < (hyp(goalX(o.team) - o.x, CY - o.y) < 42 ? 3.3 : PR10) || (s.chO10 === o.id && s.time - s.chT10 < 1.3 && pressureOn(o) < 3) : pressureOn(o) < 2.2))) s.owner.t = Math.min(s.owner.t, 0.15 + 0.1 * F(o.e.dri));   // a man closing in: move it on   // near goal, look up more often
      if (s.owner.dir) s.owner.carried += DT;
      if (E22 && OO22 && s.tick % 5 === 0 && hyp(goalX(o.team) - o.x, CY - o.y) < 36 && duel22(o)) { /* clean through: decided there */ }
      else if (s.owner.t <= 0 && (!E9 || dist(o, b) < 1) && !(E23 && s.oo22 && s.oo22.id === o.id && s.time - s.oo22.t < 0.13)) { const pick = choose(o), cd = pick.kind === "shoot" ? null : carryDir(o);
        gsd = (() => { let m = 1e9; const dd2 = right(o.team) ? 1 : -1; for (const q of on(1 - o.team)) if ((q.x - o.x) * dd2 > -0.5) m = Math.min(m, dist(q, o)); return m; })(),
          keep = cd ? (cd.sp > 7 ? 0.995 : cd.sp > 4.5 ? 0.93 : cd.sp > 3 ? 0.7 : 0.4) * (I3 && KG10 ? (gsd < 1.4 ? 0.55 : gsd < 2.1 ? 0.8 : gsd < 3.5 ? 0.94 : 1) : gsd < 2 ? 0.55 : gsd < 3.5 ? 0.78 : gsd < 5 ? 0.92 : 1) * (1 + (E16 ? 0.12 * f16(o, "tko") : 0.08 * F(o.e.dri))) : 0, K = keepVal(s.teams[o.team]), cu = cd ? keep * (threat(cd.x, cd.y, o.team) + K) - (1 - keep) * (threat(cd.x, cd.y, 1 - o.team) + K) * [1.4, 1.2, 1, 0.88, 0.76][s.teams[o.team].mentality + 2] * (E23 && s.teams[o.team].mentality === -2 && (right(o.team) ? o.x : W - o.x) > W * 0.45 ? 0.75 : 1) + (cd.x - o.x) * (right(o.team) ? 1 : -1) * (PROG * 1.5 + 0.004 * urgency(o.team)) : -1;
        const limit = (WIDE.test(o.role) ? 5 : group(o.role) === "ATT" ? 4 : group(o.role) === "DEF" ? 2.2 : 3) * [1.3, 1, 0.75][s.teams[o.team].tempo] * (E19 ? 1 + 0.6 * ord(o, "D") - 0.4 * ord(o, "d") : 1);
        if (s.dbgO) s.dbgO.push([o.role, Math.round(o.x), pick.kind, pick.q ? pick.q.role : '', +(pick.u || 0).toFixed(3), +cu.toFixed(3), cd ? +cd.sp.toFixed(1) : -1, +s.owner.carried.toFixed(1)]);
        if (cd && s.owner.carried < (E20 ? limit * LM20 * (cd.sp > 7.5 ? 1.5 : 1) : limit) && cu > (E20 ? CR20 * (1 - sty(o, "take") * (E21 ? TK21 : 0.7)) - (WIDE.test(o.role) && group(o.role) === "ATT" ? 0.004 * Math.max(0, sty(o, "take")) : 0) : 0) + (pick.u || 0) + [0, 0.004, 0.009][s.teams[o.team].tempo] - (cd.sp > 7 ? 0.01 : 0) - (E19 ? 0.006 * ord(o, "D") - 0.01 * ord(o, "d") : 0)) { s.owner.dir = cd; s.owner.t = 0.35; }
        else { s.owner = null; kick(o, undefined, pick); } }
    } else {
      if (s.pending && s.pending.team >= 0) s.stats.poss[s.pending.team]++;   // a pass in flight still belongs to the passer's side; loose balls count for nobody
      if (E21 && b.w) { if (b.wk !== s.kicks || b.wt <= 0 || hyp(b.vx, b.vy) < 2 || (b.wx != null && hyp(b.vx - b.wx, b.vy - b.wy) > 1.5)) b.w = 0; else { const c1 = Math.cos(b.w * DT), n1 = Math.sin(b.w * DT), vx = b.vx; b.vx = vx * c1 - b.vy * n1; b.vy = vx * n1 + b.vy * c1; b.wt -= DT; const k1 = Math.max(0, 1 - (b.z > 0.02 ? 0.22 : 0.55 * WX[0]) * DT); b.wx = b.vx * k1; b.wy = b.vy * k1; } }   // the spin turns the ball as it flies
      b.vz -= 9.81 * DT; b.z += b.vz * DT;
      if (b.z < 0) { if (E22 && b.bk22 && b.bk22 === s.kicks && b.vz < -3) { b.bk22 = 0; b.vx *= OVB22; b.vy *= OVB22; } b.z = 0; b.vz = Math.abs(b.vz) > 1.2 ? -b.vz * 0.55 : 0; }
      const k = Math.max(0, 1 - (b.z > 0.02 ? 0.22 : 0.55 * WX[0]) * DT); b.vx *= k; b.vy *= k;
      b.x += b.vx * DT; b.y += b.vy * DT;
      if (I7 && s.shot && s.shot.live && s.shot.wall && hyp(b.x - s.shot.x, b.y - s.shot.y) >= s.shot.wall.at) { const wm = players[s.shot.wall.id]; s.shot.wall = null; log("wall", wm.team, wm.num, wm.name); s.x10.wall[wm.team]++; block9(wm); }   // engine 10: the wall does its job
      if (b.x < 0 || b.x > W) {
        const left = b.x < 0, attackers = goalX(0) === (left ? 0 : W) ? 0 : 1;      // team attacking this goal line
        if (Math.abs(b.y - CY) < PITCH.goal / 2 && b.z < 2.44) {
          s.score[attackers]++; const scorer = players[s.lastTouch], own = scorer && scorer.team !== attackers;
          log(own ? "owngoal" : "goal", attackers, scorer ? scorer.num : 0, scorer ? scorer.name : "");
          if (scorer && !own) { P(scorer).g++; if (s.shot && s.shot.head && s.shot.by === scorer.id) P(scorer).hg = (P(scorer).hg || 0) + 1; const as = s.assist; if (as && as.team === attackers && as.id !== scorer.id && s.time - as.t < 15) { const ap = players[as.id]; P(ap).a++; s.events[s.events.length - 1].assist = ap.name; } }
          s.assist = null;
          if (s.shot && s.shot.team === attackers && !s.shot.onT) s.stats.onTarget[attackers]++; if (E16 && s.shot && s.shot.team === attackers && s.shot.e16 && !own) { s.shot.e16.out = "goal"; s.shot.e16.onT = true; }
          s.stop[s.half - 1] += 30; setRestart("kickoff", 1 - attackers, W / 2, CY, 6);
        } else if ((s.lastTeam === attackers || s.lastTeam < 0) && !(s.lastTeam === attackers && (players.some(q => !q.off && q.team !== attackers && dist(q, b) < 7) || s.events.some(ev => (ev.type === "save" || ev.type === "shot") && s.time - ev.t < 4)) && rand() < (E14 ? CN14 : 0.7))) setRestart("goalkick", 1 - attackers, left ? 5.5 : W - 5.5, CY + (b.y > CY ? 5 : -5), 3.5);
        else { s.stats.corners[attackers]++; setRestart("corner", attackers, left ? 0.4 : W - 0.4, b.y > CY ? H - 0.4 : 0.4, 4); }
      } else if (b.y < 0 || b.y > H) setRestart("throw", s.lastTeam < 0 ? 0 : 1 - s.lastTeam, b.x, b.y < 0 ? 0.2 : H - 0.2, 2.5);
    }
    s.tick++; s.time += DT;
    const end = HALF * s.half + Math.min(360, 60 + s.stop[s.half - 1]);
    if (s.time >= end && !(s.shot && s.shot.live)) {
      if (s.half === 1) { log("half", -1, 0); s.half = 2; s.time = HALF; s.lastTeam = -1; setRestart("kickoff", 1, W / 2, CY, 2);
        for (const p of players) if (!p.off) { const t = target(p); p.x = t.x; p.y = t.y; p.vx = p.vy = 0; } }
      else { log("full", -1, 0); s.phase = "full"; s.restart = null; }
    }
  }
}

function hash(s) {
  let h = 2166136261 >>> 0;
  const add = v => { const n = Math.round(v * 1e6) | 0; h = Math.imul(h ^ (n & 0xffff), 16777619) >>> 0; h = Math.imul(h ^ (n >>> 16), 16777619) >>> 0; };
  add(s.tick); add(s.score[0]); add(s.score[1]); add(s.kicks); add(s.half); add(s.events.length);
  const b = s.ball; [b.x, b.y, b.z, b.vx, b.vy, b.vz].forEach(add);
  for (const p of s.players) [p.x, p.y, p.vx, p.vy, p.yellow, p.off ? 1 : 0, p.stam, p.num].forEach(add);
  for (const k in s.stats) { add(s.stats[k][0]); add(s.stats[k][1]); }
  return h;
}
const Sim = { QUICK, SHOUTS, TWEAKS, DUG7, setProg, setKV, setDbg, TONES, TEMPER, MOODS, temperOf, talkMood, PITCH, DT, HALF, SHAPE, FORMATIONS, DEFAULT_CORNER, ATTRS, ATTR_NAMES, WEIGHTS, group, overall, makeAttrs, rng, rating, createMatch, hash, DM, FMA, CTX16, SHOT16 };
if (typeof module !== "undefined") module.exports = Sim;
