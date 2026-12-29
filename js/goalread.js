// GoalRead: how a shot was struck and how a goal went in, read from the engine's own events and ball (presentation only).
// Every caption, commentary line, banner tag, highlight label, keeper reaction and ball flourish about a shot reads from here,
// so no screen can say "over the bar" about a ball that went in, or call a 25-metre strike a tap-in.
// It never writes to the match: it reads m (events, ball, players, m.shot) after each engine step and keeps its notes in a WeakMap.
// Works on every engine: engine 16 adds shot types (e.st), xG and outcomes (e.out); engine 17 adds through balls, cut-backs and
// big chances (e.st "through"/"cutback", e.big). Missing fields fall back to what the ball and players show.
(function (root) {
  const PW = 105, CY = 34, GH = 7.32 / 2, BAR = 2.44;
  const ST = { open: "Open play", counter: "Counter-attack", long: "Long ball", cross: "Cross", corner: "Corner", fk: "Direct free kick", setpiece: "Set piece", rebound: "Rebound", pen: "Penalty", through: "Through ball", cutback: "Cut-back" };
  const KINDS = {   // tag: the banner word; cap: the short caption
    penalty: { tag: "Penalty", cap: "Penalty" }, freekick: { tag: "Free kick!", cap: "Direct free kick" }, header: { tag: "Header!", cap: "Header" },
    volley: { tag: "Volley!", cap: "Volley" }, curler: { tag: "What a curler!", cap: "Curled in" }, screamer: { tag: "Long range!", cap: "Long-range strike" },
    chip: { tag: "The chip!", cap: "Chipped over the keeper" }, oneonone: { tag: "One on one", cap: "One on one" }, cutback: { tag: "Cut-back", cap: "Cut-back finish" },
    rebound: { tag: "Rebound", cap: "Rebound" }, tapin: { tag: "Tap-in", cap: "Tap-in" }, drive: { tag: "Low drive", cap: "Low drive" }, rocket: { tag: "Top corner!", cap: "Top corner" },
    finish: { tag: "Goal", cap: "Finish" }, placed: { tag: "Placed", cap: "Placed finish" }, offpost: { tag: "In off the post!", cap: "In off the post" }, crossin: { tag: "Straight in!", cap: "Cross goes straight in" }, deflection: { tag: "Deflected in", cap: "Deflection" }, owngoal: { tag: "Own goal", cap: "Own goal" }, scramble: { tag: "Scrambled in", cap: "Goalmouth scramble" } };
  const hsh = (...a) => { let h = 2166136261 >>> 0; for (const c of a.join("|")) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; return h; };
  const pickH = (arr, ...k) => arr[hsh(...k) % arr.length];
  const sur = n => String(n || "").replace(/^\S+\s/, "");
  const W = new WeakMap();
  function st(m) { let S = W.get(m); if (!S) { S = { n: 0, info: new WeakMap(), cur: null, pb: null, lb: null, list: [], zr: [] }; W.set(m, S); } return S; }
  const gxOf = (m, team) => { const g = m.players.find(p => p.team === 1 - team && p.role === "GK" && !p.off); const own = g ? (g.x < PW / 2 ? 0 : PW) : null; return own != null ? own : (m.ball.x < PW / 2 ? 0 : PW); };
  // the strike, read when the engine logs it: where from, how high the ball was met, the keeper, the men in between, the aim
  function snapShot(m, e, S) {
    const sh = m.shot && m.shot.team === e.team ? m.shot : null, by = sh && sh.by != null ? m.players[sh.by] : m.players.find(p => p.team === e.team && p.num === e.num) || null, b = m.ball;
    const x = sh && sh.x != null ? sh.x : by ? by.x : b.x, y = sh && sh.y != null ? sh.y : by ? by.y : b.y;
    let gx = gxOf(m, e.team); if (Math.abs(gx - x) > 60) gx = PW - gx;   // the goal he is shooting at is the near end
    const gk = m.players.find(p => p.team === 1 - e.team && p.role === "GK" && !p.off), d = e.d != null ? e.d : Math.round(Math.hypot(gx - x, CY - y));
    let between = 0; for (const p of m.players) { if (p.off || p.team === e.team || p.role === "GK") continue; const vx = gx - x, vy = CY - y, L2 = vx * vx + vy * vy || 1, u = ((p.x - x) * vx + (p.y - y) * vy) / L2; if (u > 0 && u < 1 && Math.hypot(x + vx * u - p.x, y + vy * u - p.y) < 3) between++; }
    const head = e.type === "header", stt = e.st || (sh && sh.pen ? "pen" : null), z0 = S.zr.length > 1 ? Math.max(...S.zr.slice(-14, -1)) : 0, gkOff = gk ? Math.abs(gk.x - gx) : 0;   // z0: how high the ball was in the moments before he hit it (a first-time strike of a ball arriving in the air is a volley)
    const one = !head && stt !== "pen" && stt !== "fk" && d >= 7 && d <= 19 && between === 0 && Math.abs(y - CY) < 14 && (stt === "through" || gkOff >= 3);
    let shape = "strike";
    if (head) shape = "header"; else if (stt === "pen") shape = "pen"; else if (stt === "fk") shape = "fk";
    else if (z0 >= 0.6 && d < 24) shape = "volley";
    else if (d >= 23) shape = "long";
    else if (d >= 12 && Math.abs(y - CY) >= 5 && sh && sh.yg != null && Math.sign(sh.yg - CY) !== Math.sign(y - CY) && Math.abs(sh.yg - CY) >= 1.4) shape = "curl";
    if (sh && sh.bend != null && (shape === "curl" || shape === "strike" || shape === "long")) { if (sh.bend > 0.33 && d >= 12) shape = "curl"; else if (shape === "curl") shape = "strike"; }   // engine 21: the ball really bends, so only a ball that did is called a curler
    return { e, team: e.team, out0: e.out, t: e.t, by: by ? by.name || "" : e.name || "", x, y, gx, d, st: stt, head, z0, gk: gk ? { x: gk.x, y: gk.y, id: gk.id, off: gkOff } : null, between, one, shape,
      dive: stt === "pen" ? (hsh(e.t, e.team, e.num, "pen") % 2 ? 1 : -1) : gk && sh && sh.yg != null ? Math.sign(sh.yg - gk.y) || 1 : 0,   // the side the keeper goes: the engine's dive once it has one, a coin for a penalty, else the aim
      yg: sh ? sh.yg : null, zg: sh ? sh.zg : null, xg: e.xg, big: !!e.big, apex: b.z || 0, res: null, line: null };
  }
  function lineOf(S, n) { const L = S.lb; if (!L) return null; let y = L.y, z = L.z; const tx = n.gx - L.x; if (Math.abs(L.vx || 0) > 0.5) { const tt = tx / L.vx; if (tt > 0 && tt < 0.3) { y += (L.vy || 0) * tt; z = Math.max(0, z + (L.vz || 0) * tt - 4.9 * tt * tt); } } return { y, z }; }
  // how the goal went in: decided once, from the strike and the ball on the line
  function classify(m, g, n, line, S) {
    const own = g.type === "owngoal", info = { e: g, own, team: g.team, scorer: g.name || "", assist: g.assist || "", d: n ? n.d : null, st: n ? n.st : null, xg: n && n.xg != null ? n.xg : null, shot: n ? n.e : null, shape: n ? n.shape : "", line: line || null, by: n ? n.by : "" };
    let k;
    const pp = S.pp, cr = !n && pp && pp.team === g.team && /cross|corner/.test(pp.kind || "");   // no shot: a cross (or corner) still in flight when it went in
    if (own) k = "owngoal"; else if (!n) k = cr ? "crossin" : "scramble"; else if (n.by && g.name && n.by !== g.name) k = "deflection";
    else if (n.st === "pen") k = "penalty"; else if (n.st === "fk") k = "freekick"; else if (n.head) k = "header"; else if (n.one && n.gk && n.gk.off >= 3 && n.apex >= 1.2) k = "chip"; else if (n.out0 === "post") k = "offpost";
    else if (n.st === "rebound" && n.d <= 12) k = "rebound"; else if (n.shape === "long") k = "screamer"; else if (n.shape === "curl") k = "curler";
    else if (n.st === "cutback" && n.d <= 16) k = "cutback"; else if (n.shape === "volley") k = "volley"; else if (n.d <= 6) k = "tapin"; else if (n.one) k = "oneonone";
    else if (line && line.z >= 1.6) k = "rocket"; else if (line && line.z < 0.6 && n.d >= 13) k = "drive"; else if (n.d < 13) k = "placed"; else k = "finish";
    info.kind = k; Object.assign(info, KINDS[k]);
    // where it went in, from the ball on the line
    if (line) { const dy = line.y - CY, hi = line.z >= 1.6 ? "top" : line.z < 0.6 ? "bottom" : "mid", sideN = n && Math.abs(n.y - CY) > 2.5 && Math.abs(dy) > 1 ? (Math.sign(dy) === Math.sign(n.y - CY) ? "near" : "far") : "";
      info.where = Math.abs(dy) < 1.1 ? (hi === "top" ? "into the roof of the net" : hi === "bottom" ? "low through the middle" : "straight down the middle") : (hi === "top" ? "into the top " : hi === "bottom" ? "into the bottom " : "inside the ") + (sideN ? sideN + " " : "") + (hi === "mid" ? "post" : "corner");
      info.hi = hi; info.side = Math.sign(dy) || 1; }
    else info.where = "into the net";
    // the keeper (drawn only): penalties go the wrong way about half the time, close range leaves him rooted, the rest beat him at full stretch
        const ks = n && n.gk && line ? Math.sign(line.y - n.gk.y) : 0, wrong = n && n.dive && ks && n.dive !== ks && Math.abs(line.y - n.gk.y) > 0.6;
    info.dive = n ? n.dive : 0; info.keeper = k === "penalty" ? (wrong ? "wrong" : "stretch") : /tapin|rebound|deflection|scramble|owngoal/.test(k) ? "rooted" : k === "chip" ? "off" : k === "crossin" ? "rooted" : k === "oneonone" ? "spread" : k === "header" && n && n.d <= 6 ? "rooted" : wrong ? "wrong" : "stretch";
    if (k === "screamer" || k === "freekick" || k === "rocket" || k === "curler") info.big = true;
    if (n && n.st) info.from = ST[n.st] || "";
    return info;
  }
  function tick(m) {
    if (!m || !m.events) return; const S = st(m), b = m.ball;
    while (S.n < m.events.length) { const e = m.events[S.n++], ty = e.type;
      if (ty === "shot" || ty === "header") { if (S.cur && !S.cur.res) S.cur.res = resOf(S.cur); const n = snapShot(m, e, S); S.cur = n; S.info.set(e, n); S.list.push(n); }
      else if (ty === "goal" || ty === "owngoal") { const n = S.cur && !S.cur.res && S.cur.team === e.team && e.t - S.cur.t < 9 ? S.cur : null; const line = n ? lineOf(S, n) : S.lb ? { y: S.lb.y, z: S.lb.z } : null; const info = classify(m, e, n, line, S); S.info.set(e, info); if (n) { n.res = "goal"; n.goal = info; n.line = line; } S.cur = null; }
      else if (ty === "save" && S.cur && !S.cur.res) S.cur.res = "saved";
      else if (ty === "block" && S.cur && !S.cur.res) S.cur.res = "blocked";
      else if (ty === "wall" && S.cur && !S.cur.res) S.cur.res = "blocked"; }
    const C = S.cur; if (C && !C.res) { if (m.phase === "dead") { const out = m.restart && /goalkick|corner/.test(m.restart.type); C.line = out ? lineOf(S, C) : null; C.res = out ? resOf(C) : "loose"; S.cur = null; } else if (m.owner || m.held) { C.res = m.held ? "saved" : resOf(C, true); S.cur = null; } else { C.apex = Math.max(C.apex, b.z || 0); if (m.shot && m.shot.dive && m.shot.dive.dir && C.st !== "pen") C.dive = m.shot.dive.dir; } }
    if (m.phase === "play") S.lb = { x: b.x, y: b.y, z: b.z || 0, vx: b.vx, vy: b.vy, vz: b.vz };
    S.pp = m.pending ? { team: m.pending.team, kind: m.pending.kind } : m.phase === "play" ? S.pp : S.pp; if (m.owner || m.held) S.pp = null;
    S.pb = { x: b.x, y: b.y, z: b.z || 0 }; S.zr.push(m.phase === "play" ? b.z || 0 : 0); if (S.zr.length > 20) S.zr.shift(); }
  function resOf(n, kept) { const o = n.e.out; if (o === "goal" || o === "saved" || o === "blocked") return o; if (o === "post") return "post"; if (kept) return "loose";   // picked up by an outfield player, or play stopped: nothing to call
    const L = n.line; if (L && Math.abs(L.y - CY) <= GH + 0.25) return "over"; if (L) return "wide"; return o === "on" ? "saved" : "wide"; }
  // public reads
  const info = (m, e) => { const S = m && W.get(m); return S ? S.info.get(e) || null : null; };
  const res = (m, e) => { const n = info(m, e); return n ? n.res : null; };   // null while the ball is still on its way
  // the strike, said at the moment it is hit: never its outcome
  function strike(n, who) { if (!n) return [`${who} shoots!`]; const d = n.d, k = n.t;
    const A = n.shape === "header" ? [`${who} rises to meet it...`, `Header from ${who}...`, `${who} gets his head to it...`]
      : n.shape === "pen" ? [`${who} steps up... runs in...`, `${who} places the ball on the spot... here it comes...`]
      : n.shape === "fk" ? [`${who} goes for goal from the free kick...`, `${who} steps up to strike the free kick...`]
      : n.shape === "long" ? [`${who} lets fly from ${d} metres...`, `${who} tries his luck from ${d} metres...`]
      : n.shape === "curl" ? [`${who} tries to bend one in...`, `${who} goes for the far corner...`]
      : n.shape === "chip" ? [`${who} is through... he tries the chip...`, `${who} sees the keeper off his line... the chip...`]
      : n.shape === "volley" ? [`${who} meets it on the volley...`, `${who} hits it first time in the air...`]
      : n.one ? [`${who} is clean through...`, `${who} one on one with the keeper...`]
      : n.st === "cutback" ? [`${who} meets the cut-back...`] : n.st === "rebound" ? [`It falls for ${who}...`, `${who} follows up...`]
      : [`${who} shoots from ${d} metres...`, `${who} pulls the trigger...`, `${who} has a go...`];
    return [pickH(A, k, who)]; }
  // the outcome, said once the engine has decided it
  function outcome(n, who, keeper) { const r = n && n.res; if (!r) return null; const k = n.t;
    if (r === "post") return pickH([`Off the post! ${who} so nearly scored.`, `${who} hits the woodwork!`], k);
    if (r === "over") return pickH(n.d <= 11 ? [`${who} blazes it over from close range!`, `Over the bar! ${who} should have done better.`] : [`Over the crossbar from ${who}.`, `${who} sends it over the bar.`], k);
    if (r === "wide") return pickH(n.d <= 11 ? [`Wide! How has ${who} missed that?`, `${who} drags it wide from ${n.d} metres!`] : [`Wide of the post from ${who}.`, `${who} drags it wide.`], k);
    if (r === "off") return pickH([`${who}'s effort goes off target.`], k);
    if (r === "saved") return pickH([`Saved${keeper ? " by " + keeper : ""}!`, `${keeper || "The keeper"} keeps it out!`], k);
    if (r === "blocked") return pickH([`Blocked!`, `It's charged down.`], k);
    return null; }
  // the goal: one line naming the kind of finish (scorer, distance and where it went in come from the engine)
  function goalLines(I, who, team, opp) { const d = I.d, w = I.where, as = I.assist ? sur(I.assist) : "";
    switch (I.kind) {
      case "owngoal": return [`Own goal! It goes in off ${who || "a defender"}. Disaster for ${opp}.`, `An own goal! ${opp} will want to forget that.`];
      case "crossin": return [`GOAL! ${who}'s cross evades everyone and goes straight in!`, `GOAL! ${who} whips it in and nobody touches it. In it goes!`];
      case "offpost": return [`GOAL! ${who} from ${d} metres, in off the post!`, `GOAL! ${who} hits the post and it goes in!`];
      case "placed": return [`GOAL! ${who} side-foots it ${w}!`, `GOAL! ${who} picks his spot from ${d} metres, ${w}!`];
      case "scramble": return [`GOAL! ${who} bundles it in after a scramble!`, `GOAL! ${who} forces it over the line!`];
      case "deflection": return [`GOAL! ${sur(I.by)}'s shot takes a touch off ${who} and goes in!`, `GOAL! ${who} diverts ${sur(I.by)}'s effort ${w}!`];
      case "penalty": return [`GOAL! ${who} sends it ${w}${I.keeper === "wrong" ? " and the keeper the wrong way" : ""}! Penalty converted.`, `Penalty scored! ${who} puts it ${w}.`];
      case "freekick": return [`FREE KICK! ${who} curls it over the wall ${w}!`, `GOAL! ${who} from the free kick, ${d} metres, ${w}!`];
      case "header": return [`HEADER! ${who} rises ${I.st === "corner" ? "from the corner" : I.st === "cross" ? "to meet the cross" : "highest"} and heads it ${w}!`, `GOAL! ${who} with the header${I.st === "corner" ? " from the corner" : ""}, ${w}!`];
      case "chip": return [`The chip! ${who} lifts it over the keeper and in!`, `GOAL! ${who} dinks it over the advancing keeper!`];
      case "volley": return [`GOAL! ${who} meets it on the volley, ${w}!`, `${who} hits it first time out of the air. GOAL!`];
      case "oneonone": return [`GOAL! ${who} is one on one and slots it ${w}!`, `${who} keeps his cool one on one. GOAL!`];
      case "cutback": return [`GOAL! ${as ? as + " cuts it back and " : ""}${who} side-foots it ${w}!`, `GOAL! ${who} meets the cut-back first time!`];
      case "rebound": return [`GOAL! The keeper can only parry and ${who} follows up!`, `GOAL! ${who} pounces on the rebound!`];
      case "screamer": return [`WHAT A STRIKE! ${who} from ${d} metres, ${w}!`, `GOAL! A screamer from ${who}, ${d} metres out!`];
      case "curler": return [`GOAL! ${who} curls it ${w}!`, `What a curler from ${who}! ${d} metres, ${w}!`];
      case "tapin": return [`GOAL! ${who} taps it in from close range!`, `GOAL! ${who} can't miss from ${d} metres!`];
      case "rocket": return [`GOAL! ${who} lashes it ${w}!`, `GOAL! ${who} smashes it ${w} from ${d} metres!`];
      case "drive": return [`GOAL! ${who} drills it ${w}!`, `GOAL! A low drive from ${who}, ${w}!`];
      default: return [`GOAL! ${who} scores for ${team}, ${w}!`, `GOAL! ${who} finishes from ${d} metres!`]; } }
  // the banner's second word: "Header · from 25 m" style
  function tagOf(I) { if (!I) return "Goal"; if (I.kind === "screamer" || I.kind === "freekick" || I.kind === "curler" || I.kind === "rocket") return I.tag + (I.d ? " · " + I.d + " m" : ""); return I.tag; }
  // drawn flourish (presentation): the ball bends or loops on its way and lands where the engine put it. Returns [dx, dy, dz] for the ball now.
  function flourish(m) { const S = m && W.get(m); const C = S && S.cur; if (!C || C.res || m.owner || m.held || m.phase !== "play") return null;
    const b = m.ball, tx = C.gx, ty = C.yg != null ? C.yg : CY, Lx = tx - C.x, Ly = ty - C.y, L = Math.hypot(Lx, Ly) || 1, u = Math.max(0, Math.min(1, ((b.x - C.x) * Lx + (b.y - C.y) * Ly) / (L * L))), s = Math.sin(Math.PI * u);
    if ((C.shape === "curl" || C.shape === "fk") && m.shot && m.shot.bend != null) return null;   // engine 21 bends it for real
    if (C.shape === "curl" || C.shape === "fk") { let nx = -Ly / L, ny = Lx / L; const mx = C.x + Lx / 2, my = C.y + Ly / 2; if ((mx + nx - tx) ** 2 + (my + ny - CY) ** 2 < (mx - nx - tx) ** 2 + (my - ny - CY) ** 2) { nx = -nx; ny = -ny; } const a = Math.min(2.2, 0.07 * L) * s; return [nx * a, ny * a, 0]; }
    if (C.shape === "chip") return [0, 0, 1.4 * s];
    if (C.shape === "long") return [0, 0, 0.7 * s];
    return null; }
  const api = { tick, info, res, strike, outcome, goalLines, tagOf, flourish, KINDS, ST, classify, sur, list: m => { const S = m && W.get(m); return S ? S.list : []; } };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.GoalRead = api;
})(typeof window !== "undefined" ? window : globalThis);
