const test = require("node:test"), assert = require("node:assert");
const { createMatch, hash, PITCH, DT } = require("../engine/sim.js");
const full = seed => { const m = createMatch(seed); let n = 0; while (m.phase !== "full" && n++ < 400000) m.step(); return m; };
const W = PITCH.w, H = PITCH.h, CY = H / 2;
const live = m => { let n = 0; while (m.phase !== "play" && n++ < 2000) m.step(); return m; };       // get past kick-off
const freeze = m => m.players.forEach(p => { p.pace = 0; p.pace0 = 0; p.vx = p.vy = 0; p.x = 50 + p.id * 0.01; p.y = 2; });

test("same seed replays the same full match; another seed differs", () => {
  const a = full(7), b = full(7), c = full(8);
  assert.strictEqual(hash(a), hash(b)); assert.deepStrictEqual(a.events, b.events); assert.notStrictEqual(hash(a), hash(c));
});
test("22 players in two 4-3-3 shapes, kick-off with everyone in their own half", () => {
  const m = createMatch(1); assert.strictEqual(m.players.length, 22); assert.strictEqual(m.restart.type, "kickoff");
  for (const p of m.players) if (p.id !== m.restart.taker) assert.ok(p.team === 0 ? p.x <= W / 2 : p.x >= W / 2, p.role + " in own half");
});
test("a match has two halves, ends, and stays in bounds", () => {
  const m = createMatch(42); let halves = 0, n = 0;
  while (m.phase !== "full" && n++ < 400000) { m.step(); const b = m.ball;
    assert.ok(Number.isFinite(b.x + b.y + b.z) && b.x >= -1 && b.x <= W + 1 && b.y >= -1 && b.y <= H + 1 && b.z >= 0, "ball ok at " + n); }
  assert.strictEqual(m.phase, "full"); assert.strictEqual(m.half, 2);
  assert.strictEqual(m.events.filter(e => e.type === "half").length, 1);
  assert.ok(m.time >= 90 * 60 + 60 && m.time <= 90 * 60 + 361, "added time 1-6 min: " + m.time);
});
test("ball over the touchline: throw-in to the other team", () => {
  const m = live(createMatch(3)); freeze(m); m.lastTeam = 0; m.offs = m.shot = null;
  Object.assign(m.ball, { x: 40, y: 1, z: 0, vx: 0, vy: -12, vz: 0 }); for (let i = 0; i < 20 && m.phase === "play"; i++) m.step();
  assert.strictEqual(m.restart.type, "throw"); assert.strictEqual(m.restart.team, 1);
});
test("ball over the goal line: corner if a defender touched it, goal kick otherwise", () => {
  for (const [lastTeam, type, team] of [[1, "corner", 0], [0, "goalkick", 1]]) {
    const m = live(createMatch(3)); freeze(m); m.lastTeam = lastTeam; m.shot = null;
    Object.assign(m.ball, { x: W - 1, y: 10, z: 0, vx: 12, vy: 0, vz: 0 }); for (let i = 0; i < 20 && m.phase === "play"; i++) m.step();
    assert.strictEqual(m.restart.type, type); assert.strictEqual(m.restart.team, team);
  }
});
test("goal: score goes up and the conceding team kicks off", () => {
  const m = live(createMatch(3)); freeze(m); m.lastTeam = 0; m.lastTouch = 9; m.shot = null;
  Object.assign(m.ball, { x: W - 1, y: CY, z: 0.3, vx: 15, vy: 0, vz: 0 }); for (let i = 0; i < 20 && m.phase === "play"; i++) m.step();
  assert.deepStrictEqual(m.score, [1, 0]); assert.strictEqual(m.restart.type, "kickoff"); assert.strictEqual(m.restart.team, 1);
  assert.strictEqual(m.events.at(-1).type, "goal");
});
test("offside: beyond the second-last defender, in the opponent half, ahead of the ball", () => {
  const m = live(createMatch(3)); const t0 = m.players.filter(p => p.team === 0), t1 = m.players.filter(p => p.team === 1);
  t1.forEach((p, i) => { p.x = i === 0 ? 104 : 80; p.y = 5 + i * 5; });            // keeper on the line, defensive line at x=80
  t0.forEach((p, i) => { p.x = 40; p.y = 5 + i * 5; });
  const passer = t0[6], st = t0[9], lw = t0[8]; passer.x = 60; m.ball.x = 60; m.ball.y = passer.y;
  st.x = 85; lw.x = 79;                                                            // ST is off, LW is on
  assert.deepStrictEqual(m._.offsideIds(passer), [st.id]);
  st.x = 50; lw.x = 45; passer.x = 30; m.ball.x = 30; t1.forEach(p => { p.x = 60; });   // own half: never offside
  assert.deepStrictEqual(m._.offsideIds(passer), []);
});
test("offside player touching the ball gives an indirect free kick to the defenders", () => {
  const m = live(createMatch(3)); const st = m.players[9]; m.offs = { team: 0, ids: [st.id] }; m.shot = null;
  m._.receive(st); assert.strictEqual(m.restart.type, "freekick"); assert.strictEqual(m.restart.team, 1); assert.ok(m.restart.indirect);
  assert.strictEqual(m.stats.offsides[0], 1);
});
test("foul outside the box is a free kick; inside the offender's box is a penalty from the spot", () => {
  const m = live(createMatch(3)); m._.awardFoul(m.players[13], 50, 30);
  assert.strictEqual(m.restart.type, "freekick"); assert.strictEqual(m.restart.team, 0);
  const n = live(createMatch(3)); n._.awardFoul(n.players[13], W - 8, CY + 3);     // team 1 defends x=W in the first half
  assert.strictEqual(n.restart.type, "penalty"); assert.strictEqual(n.restart.team, 0);
  assert.ok(Math.abs(n.ball.x - (W - PITCH.spot)) < 1e-9 && n.ball.y === CY);
});
test("second yellow is a red: the player leaves and the team plays with ten", () => {
  let done = false;
  for (let seed = 1; seed < 400 && !done; seed++) { const m = live(createMatch(seed)); const p = m.players[14];
    for (let i = 0; i < 40 && !p.off; i++) m._.awardFoul(p, 50, 30);
    if (p.off) { done = true; assert.ok(p.yellow === 2 || m.stats.red[1] === 1);
      assert.strictEqual(m.events.at(-1).type, "red"); const x = p.x; for (let i = 0; i < 500; i++) m.step(); assert.strictEqual(p.x, x, "sent-off player no longer moves"); } }
  assert.ok(done);
});
test("stats are consistent and football-like across 30 matches", () => {
  let goals = 0, shots = 0, xg = 0, fouls = 0, cards = 0, offs = 0, corners = 0;
  for (let seed = 100; seed < 130; seed++) { const m = full(seed), s = m.stats;
    for (const t of [0, 1]) { assert.ok(s.shots[t] >= s.onTarget[t], "shots >= on target"); assert.ok(s.onTarget[t] >= m.events.filter(e => e.type === "goal" && e.team === t).length);
      assert.ok(s.passes[t] >= s.passesOk[t]); assert.ok(s.xg[t] >= 0 && s.xg[t] <= s.shots[t]); }
    assert.strictEqual(m.score[0] + m.score[1], m.events.filter(e => /goal/.test(e.type)).length);
    goals += m.score[0] + m.score[1]; shots += s.shots[0] + s.shots[1]; xg += s.xg[0] + s.xg[1]; fouls += s.fouls[0] + s.fouls[1];
    cards += s.yellow[0] + s.yellow[1]; offs += s.offsides[0] + s.offsides[1]; corners += s.corners[0] + s.corners[1]; }
  const avg = v => v / 30; console.log("per match: goals", avg(goals).toFixed(2), "shots", avg(shots).toFixed(1), "xG", avg(xg).toFixed(2), "fouls", avg(fouls).toFixed(1), "yellows", avg(cards).toFixed(1), "offsides", avg(offs).toFixed(1), "corners", avg(corners).toFixed(1));
  assert.ok(avg(goals) > 1.5 && avg(goals) < 4.5, "goals per match " + avg(goals));
  assert.ok(avg(shots) > 12 && avg(shots) < 40, "shots per match " + avg(shots));
  assert.ok(avg(fouls) > 10 && avg(fouls) < 40, "fouls per match " + avg(fouls));
});

// ---- M3: tactics, substitutions, set pieces ----
const { FORMATIONS } = require("../engine/sim.js");
const fullWith = (seed, script) => { const m = createMatch(seed, script); let n = 0; while (m.phase !== "full" && n++ < 400000) m.step(); return m; };
test("same seed and the same manager inputs replay the same match; different inputs change it", () => {
  const a = createMatch(9); let n = 0;
  while (a.phase !== "full" && n++ < 400000) { if (a.tick === 20000) a.command(0, "formation", "4-4-2"); if (a.tick === 90000) a.command(0, "mentality", 1); if (a.tick === 150000) a.command(0, "sub", { out: 9, bench: 4 }); a.step(); }
  assert.strictEqual(a.inputs.length, 3);
  const b = fullWith(9, a.inputs); assert.strictEqual(hash(a), hash(b)); assert.deepStrictEqual(a.events, b.events);
  assert.notStrictEqual(hash(a), hash(full(9)));
});
test("formation change reshapes the team: 4-4-2 has two strikers and four midfielders", () => {
  const m = live(createMatch(4)); m.command(0, "formation", "4-4-2");
  const r = m.players.filter(p => p.team === 0).map(p => p.role);
  assert.strictEqual(r.filter(x => x === "ST").length, 2); assert.strictEqual(r.filter(x => /M$/.test(x)).length, 4);
  assert.deepStrictEqual(m.players.filter(p => p.team === 1).map(p => p.role), FORMATIONS["4-3-3"].map(f => f[0]), "the other team is untouched");
});
test("attacking mentality pushes the outfield line up, defensive drops it", () => {
  const avgX = ment => { const m = live(createMatch(4)); m.command(0, "mentality", ment); return m.players.filter(p => p.team === 0 && p.role !== "GK").reduce((s, p) => s + m._.home(p).x, 0) / 10; };
  assert.ok(avgX(1) > avgX(0) + 1.5 && avgX(0) > avgX(-1) + 1.5);
});
test("players tire, and tired players are slower", () => {
  const m = full(11); const out = m.players.filter(p => p.role !== "GK" && !p.off);
  for (const p of out) { assert.ok(p.stam < 0.85 && p.stam >= 0.2, "stamina " + p.stam); assert.ok(p.pace < p.pace0); }
});
test("substitution happens at the next stoppage, refreshes the slot, and five is the limit", () => {
  const m = live(createMatch(5)); for (let i = 0; i < 3000; i++) m.step();
  const p = m.players[9]; while (m.phase !== "play") m.step();
  m.command(0, "sub", { out: 9, bench: 4 }); assert.strictEqual(p.num, 10, "not yet: ball is in play");
  let n = 0; while (p.num === 10 && n++ < 60000) m.step();
  assert.strictEqual(p.num, 16); assert.strictEqual(p.stam, 1); assert.strictEqual(m.teams[0].subsLeft, 4); assert.ok(m.events.some(e => e.type === "sub" && e.team === 0));
  m.command(0, "sub", { out: 8, bench: 4 }); n = 0; while (n++ < 30000) m.step();
  assert.strictEqual(m.players[8].num, 9, "a used substitute cannot come on twice"); assert.strictEqual(m.teams[0].subsLeft, 4);
});
test("corner routine: runners go where the board says and the delivery aims at the chosen spot", () => {
  const m = live(createMatch(6)); m.command(0, "corner", { runs: [[4, -2], [6, 5], [12, 0], [9, -6]], aim: [6, 4] });
  m._.setRestart("corner", 0, W - 0.4, 0.4, 4);                                    // team 0 attacks x=W in the first half; corner from y=0
  const runners = m.players.filter(p => p.team === 0 && !p.off && p.id !== m.restart.taker && p.role !== "GK").slice(-4);
  const t0 = m._.target(runners[0]); assert.ok(Math.abs(t0.x - (W - 4)) < 1e-9 && Math.abs(t0.y - (CY - 2)) < 1e-9);
  const t1 = m._.target(runners[1]); assert.ok(Math.abs(t1.x - (W - 6)) < 1e-9 && Math.abs(t1.y - (CY + 5)) < 1e-9);
  let sx = 0, sy = 0, k = 0;
  for (let seed = 1; seed <= 40; seed++) { const c = live(createMatch(seed)); c.command(0, "corner", { runs: [[4, -2], [6, 5], [12, 0], [9, -6]], aim: [6, 4] });
    c._.setRestart("corner", 0, W - 0.4, 0.4, 0); const tk = c.players[c.restart.taker]; tk.x = c.ball.x; tk.y = c.ball.y; c.step();
    const b = c.ball, ang = Math.atan2(b.vy, b.vx), want = Math.atan2(CY + 4 - 0.4, W - 6 - (W - 0.4)); sx += Math.cos(ang - want); sy += Math.sin(ang - want); k++; }
  assert.ok(Math.abs(Math.atan2(sy, sx)) < 0.08, "mean delivery direction is on the aim point");
});

test("free-kick routine: runners take the drawn spots, the delivery goes to the aim point, 'shoot' shoots", () => {
  const R = { mode: "cross", runs: [[5, -3], [7, 4], [11, 0], [9, -7]], aim: [6, 4] };
  const m = live(createMatch(6)); m.command(0, "fk", R);
  m._.setRestart("freekick", 0, W - 25, 10, 4);                                      // team 0 attacks x=W; ball on the near (y<CY) side
  const runners = m.players.filter(p => p.team === 0 && !p.off && p.id !== m.restart.taker && p.role !== "GK").slice(-4);
  const t0 = m._.target(runners[0]); assert.ok(Math.abs(t0.x - (W - 5)) < 1e-9 && Math.abs(t0.y - (CY - 3)) < 1e-9);
  const t2 = m._.target(runners[2]); assert.ok(Math.abs(t2.x - (W - 11)) < 1e-9 && Math.abs(t2.y - CY) < 1e-9);
  let sx = 0, sy = 0;
  for (let seed = 1; seed <= 40; seed++) { const c = live(createMatch(seed)); c.command(0, "fk", R);
    c._.setRestart("freekick", 0, W - 25, 10, 0); const tk = c.players[c.restart.taker]; tk.x = c.ball.x; tk.y = c.ball.y; c.step();
    const b = c.ball, ang = Math.atan2(b.vy, b.vx), want = Math.atan2(CY + 4 - 10, W - 6 - (W - 25)); sx += Math.cos(ang - want); sy += Math.sin(ang - want); }
  assert.ok(Math.abs(Math.atan2(sy, sx)) < 0.1, "mean delivery direction is on the aim point");
  let shots = 0;
  for (let seed = 1; seed <= 20; seed++) { const c = live(createMatch(seed)); c.command(0, "fk", { mode: "shoot" });
    c._.setRestart("freekick", 0, W - 22, CY + 3, 0); const tk = c.players[c.restart.taker]; tk.x = c.ball.x; tk.y = c.ball.y; const before = c.stats.shots[0]; c.step(); if (c.stats.shots[0] > before) shots++; }
  assert.strictEqual(shots, 20, "every central free kick within range is shot at goal");
  const far = live(createMatch(3)); far.command(0, "fk", R); far._.setRestart("freekick", 0, 30, 20, 4);   // in the own half the routine does not apply
  const fr = far.players.filter(p => p.team === 0 && !p.off && p.id !== far.restart.taker && p.role !== "GK").slice(-4);
  assert.ok(Math.abs(far._.target(fr[0]).x - (W - 5)) > 10);
});

test("team plays: a drawn run pulls that player toward his zone once the attack passes the start line", () => {
  const to = [0.9, 0.15], m = live(createMatch(9)); m.command(0, "plays", [{ slot: 9, from: 0.55, to }]);
  const p = m.players[9], T = { x: (m._.right(0) ? to[0] : 1 - to[0]) * W, y: to[1] * H }; let n = 0, closer = 0;
  for (let i = 0; i < 20000 && n < 60; i++) { m.step(); const B = m.blk && m.blk[0], adv = m._.right(0) ? m.ball.x / W : 1 - m.ball.x / W;
    if (m.phase !== "play" || !B || !B.inPoss || adv < 0.65 || p.off) continue;
    p._ht = null; const h1 = m._.home(p), pl = m.teams[0].plays; m.teams[0].plays = null; p._ht = null; const h0 = m._.home(p); m.teams[0].plays = pl; p._ht = null;
    n++; if (Math.hypot(h1.x - T.x, h1.y - T.y) < Math.hypot(h0.x - T.x, h0.y - T.y) - 1) closer++; }
  assert.ok(n >= 20, "enough attacking moments to judge (" + n + ")"); assert.ok(closer / n > 0.9, closer + " of " + n);
});

// ---- attributes and overall ----
const { overall, makeAttrs, rng: mkRng, ATTRS } = require("../engine/sim.js");
const squad = (seed, level) => { const r = mkRng(seed), F433 = FORMATIONS["4-3-3"];
  return { players: F433.map((f, i) => ({ num: i + 1, name: "P" + i, a: makeAttrs(r, f[0], level) })), bench: ["GK", "CB", "CM", "LW", "ST"].map((role, i) => ({ role, num: 12 + i, a: makeAttrs(r, role, level - 1) })) }; };
test("overall weights the attributes that matter for the position", () => {
  const a = { pac: 10, sho: 18, pas: 10, dri: 10, tac: 4, hea: 10, sta: 10, kee: 2 };
  assert.ok(overall("ST", a) > overall("CB", a) + 2, "a finisher rates higher up front than at the back");
  assert.strictEqual(overall("GK", { ...a, kee: 20 }), 17); assert.ok(overall("GK", a) < 6);
  for (const k of ATTRS) assert.ok(Number.isFinite(makeAttrs(mkRng(1), "CM", 12)[k]));
});
test("the better squad wins more: quality decides results over a run of matches", () => {
  let strong = 0, weak = 0, gf = 0, ga = 0; const N = 24;
  for (let seed = 300; seed < 300 + N; seed++) { const m = createMatch(seed, [], { squads: [squad(seed, 15), squad(seed + 999, 9)] }); let n = 0; while (m.phase !== "full" && n++ < 400000) m.step();
    gf += m.score[0]; ga += m.score[1]; if (m.score[0] > m.score[1]) strong++; else if (m.score[1] > m.score[0]) weak++; }
  console.log("strong v weak over", N, ": wins", strong, "losses", weak, "goals", gf, "-", ga);
  assert.ok(strong >= weak * 2.5 && strong >= N * 0.55, "strong side wins clearly more: " + strong + " v " + weak); assert.ok(gf > ga * 1.6);
});
test("headers happen and squads passed in are the ones that play", () => {
  const sq = [squad(1, 12), squad(2, 12)]; const m = createMatch(77, [], { squads: sq }); let n = 0; while (m.phase !== "full" && n++ < 400000) m.step();
  assert.ok(m.stats.headers[0] + m.stats.headers[1] > 5, "headers: " + m.stats.headers);
  const k = createMatch(77, [], { squads: sq }); assert.deepStrictEqual(k.players[9].a, sq[0].players[9].a); assert.strictEqual(k.players[9].name, "P9");
});

// ---- roles: positions play differently ----
test("roles: strikers score most, wingers cross and dribble, defenders shoot least", () => {
  const G = { ST: 0, W: 0, MID: 0, DEF: 0 }, SH = { ST: 0, W: 0, MID: 0, DEF: 0 }, DR = { W: 0, CB: 0 }, N = 12; let crosses = 0, assists = 0, goals = 0;
  for (let seed = 500; seed < 500 + N; seed++) { const m = full(seed);
    for (const p of m.players) { const e = m.ps[p.name || p.team + "#" + p.num]; if (!e) continue;
      const k = p.role === "ST" ? "ST" : /W$/.test(p.role) ? "W" : /M$/.test(p.role) ? "MID" : /B$/.test(p.role) ? "DEF" : null;
      if (k) { G[k] += e.g; SH[k] += e.sh; } if (/W$/.test(p.role)) DR.W += e.dr; if (p.role === "CB") DR.CB += e.dr; assists += e.a; }
    crosses += m.stats.crosses[0] + m.stats.crosses[1]; goals += m.score[0] + m.score[1]; }
  const per = (v, n) => (v / N / n).toFixed(2);
  console.log("goals per player per match: ST", per(G.ST, 2), "W", per(G.W, 4), "MID", per(G.MID, 6), "DEF", per(G.DEF, 8), "| shots ST", per(SH.ST, 2), "DEF", per(SH.DEF, 8), "| dribbles W", per(DR.W, 4), "CB", per(DR.CB, 4), "| crosses/match", (crosses / N).toFixed(1), "| assisted share", (assists / goals).toFixed(2));
  assert.ok(G.ST / 2 > G.W / 4 && G.W / 4 > G.DEF / 8 && G.ST / 2 > G.MID / 6, "strikers score most per player, defenders least");
  assert.ok(SH.ST / 2 > 2 * (SH.DEF / 8), "strikers shoot far more than defenders");
  assert.ok(DR.W / 4 > 2 * (DR.CB / 4), "wingers beat men more than centre-backs");
  assert.ok(crosses / N > 6, "crosses happen"); assert.ok(assists > goals * 0.3 && assists <= goals, "most goals are assisted, never more assists than goals");
});
test("ratings: 6 for an ordinary game, goals push it up, bounded", () => {
  const { rating } = require("../engine/sim.js");
  assert.strictEqual(rating({}, "CM"), 6); assert.ok(rating({ g: 2, sh: 4 }, "ST") > 7.9); assert.ok(rating({ g: 9 }, "ST") <= 10);
});
