// ECO2 (docs/research/economy-balance.md): sealed-bid wage windows, minimum fees, release clauses, levy, wage cap and the gate.
// Synthetic 8-club worlds replayed by engine/econ.js (the game's own econ() run headless).
const m = await import(new URL("../engine/econ.js", import.meta.url)); const R = []; const DAY = 864e5, H = 3600e3;
const ok = (n, c, x = "") => { R.push(!!c); console.log((c ? "PASS" : "FAIL") + " " + n + (x ? " " + x : "")); };
let seq = 0, W0 = "";
const ev = (uid, type, at, d = {}) => ({ id: ++seq, world: W0, created_at: new Date(at).toISOString(), data: Object.assign({ id: uid + "-" + seq.toString(36) + "-x", uid, type, at }, d) });
function base(code, T0, nHum = 3) { W0 = code; seq = 0; const r = [ev("u0", "create", T0, { seed: 777, size: 8 })];
  for (let i = 0; i < nHum; i++) r.push(ev("u" + i, "join", T0 + 1000 + i, { name: "M" + i }), ev("u" + i, "pick", T0 + 2000 + i, { club: i }));
  r.push(ev("u0", "start", T0 + 5000, { kickoffs: Array.from({ length: 14 }, (_, k) => T0 + 40 * DAY + k * DAY) })); return r; }
const run = async (rows, at) => (await m.replay(W0, rows, at)).E;
const T1 = Date.UTC(2026, 11, 22, 9, 0), CR = async () => (await m.replay("X", [], T1)).O;

// 1 clearing windows: 12:00 and 19:00 Lisbon, DST-aware
{ const r = base("TECO01", T1), E = await run(r, T1 + 6000), W = E.eco2.nextWin;
  ok("windows: 10:00 UTC in December clears at 12:00 UTC", W(Date.UTC(2026, 11, 22, 10, 0)) === Date.UTC(2026, 11, 22, 12, 0));
  ok("windows: 13:00 UTC clears at 19:00 UTC", W(Date.UTC(2026, 11, 22, 13, 0)) === Date.UTC(2026, 11, 22, 19, 0));
  ok("windows: in July (Lisbon UTC+1) 12:00 Lisbon is 11:00 UTC", W(Date.UTC(2027, 6, 1, 10, 0)) === Date.UTC(2027, 6, 1, 11, 0)); }
// 2 sealed second-price wage auction for a free agent
{ const r = base("TECO02", T1), t = T1 + H, E0 = await run(r, t), pid = +Object.keys(E0.owner).find(id => E0.owner[id] === -1 && E0.players[id]), w = E0.players[pid] ? null : null; void w;
  const G = await m.replay(W0, r, t), ask = G.O.econ(t) && Math.round(G.E.players[pid].a ? 0 : 0); void ask;
  const wage = E0.wage[pid];
  r.push(ev("u0", "bid", t + 10, { pid, amount: Math.round(wage * 1.5) }));
  const E1 = await run(r, t + 20), a = Object.values(E1.auctions).find(x => x.pid === pid);
  ok("sealed: the auction is sealed and clears at a window", a && a.sealed && a.ends === E1.eco2.nextWin(t + 10 + 2 * H), a ? new Date(a.ends).toISOString() : "none");
  r.push(ev("u1", "bid", t + 30, { aid: a.aid, pid, amount: Math.round(wage * 1.2) }), ev("u0", "bid", t + 40, { aid: a.aid, pid, amount: Math.round(wage * 1.1) }), ev("u2", "bid", t + 50, { aid: a.aid, pid, amount: Math.round(wage * 0.6) }));
  const E2 = await run(r, t + 60), a2 = E2.auctions[a.aid];
  ok("sealed: a lower re-bid and a bid below the asking wage are ignored", a2.bids.length === 2, JSON.stringify(a2.bids.map(b => [b.club, b.amount])));
  ok("sealed: no 5-minute extension (ends stay at the window)", a2.ends === a.ends);
  const E3 = await run(r, a.ends + 1000);
  ok("sealed: highest bidder wins and pays the second price", E3.owner[pid] === 0 && E3.wage[pid] === Math.round(wage * 1.2), "owner " + E3.owner[pid] + " wage " + E3.wage[pid] + " vs " + Math.round(wage * 1.2));
  ok("sealed: agent commission booked", (E3.ledger || []).some(x => x.club === 0 && /Agent commission/.test(x.why))); }
// 3 minimum fee between managers, and a release clause
{ const r = base("TECO03", T1), t = T1 + H, E0 = await run(r, t), pid = E0.squads[1].slice().sort((a, b) => b - a)[0];
  const O = (await m.replay(W0, r, t)).O, F = (O.scan && null) || null; void F;
  const fee = E0.eco2.minFee(pid);
  ok("min fee: a deal at half the market fee is refused between managers", /at least/.test(E0.integWhy(0, 1, pid, Math.round(fee * 0.6), t)), E0.integWhy(0, 1, pid, Math.round(fee * 0.6), t));
  ok("min fee: a deal at the minimum passes", E0.integWhy(0, 1, pid, fee, t) === "");
  const reps = [0, 1, 2, 3, 4, 5, 6, 7].map(c => E0.eco2.clauseOf(E0.squads[c][0]));
  ok("clause: lower clubs have clauses and the top clubs do not", reps.filter(x => x > 0).length >= 4 && reps.some(x => x === 0), reps.join());
  const low = [3, 4, 5, 6, 7].find(c => E0.eco2.clauseOf(E0.squads[c][0]) > 0), cp = E0.squads[low].slice().sort((a, b) => E0.eco2.clauseOf(a) - E0.eco2.clauseOf(b))[0], price = E0.eco2.clauseOf(cp), c0 = E0.cash[2], cs = E0.cash[low];
  r.push(ev("u2", "clause", t + 100, { pid: cp }), ev("u2", "clause", t + 200, { pid: E0.squads[low][1] }));
  const E1 = await run(r, t + 300);
  ok("clause: paid, player moves, 12% levy burned", E1.owner[cp] === 2 && E1.cash[2] === c0 - price && E1.cash[low] === cs + price - Math.round(price * 0.12), [price, E1.cash[2] - c0, E1.cash[low] - cs].join());
  ok("clause: one per buyer a week", E1.owner[E0.squads[low][1]] === low); }
// 4 the gate: before ECO2_T nothing changes (contract auctions stay open English auctions)
{ const T0 = Date.UTC(2026, 11, 19, 9, 0), r = base("TECO04", T0), t = T0 + H, E0 = await run(r, t), pid = +Object.keys(E0.owner).find(id => E0.owner[id] === -1 && E0.players[id]);
  r.push(ev("u0", "bid", t + 10, { pid, amount: E0.wage[pid] })); const E1 = await run(r, t + 20), a = Object.values(E1.auctions).find(x => x.pid === pid);
  ok("gate: a wage auction before ECO2_T is not sealed", a && !a.sealed); }
// 5 registered squad counts seniors only, and a wage cap exists
{ const r = base("TECO05", T1), E = await run(r, T1 + DAY + H); const c = 0, sen = E.squads[c].filter(id => E.players[id].age >= 22).length;
  ok("squad: registered count is seniors only", E.eco2.reg(c) === sen, sen + "/" + E.squads[c].length);
  ok("cap: the wage cap is above the current wage bill", E.eco2.cap(c) > E.eco2.ffp(c), Math.round(E.eco2.cap(c)) + " > " + Math.round(E.eco2.ffp(c))); }
void CR;
console.log(R.filter(Boolean).length + "/" + R.length + " passed"); process.exit(R.every(Boolean) ? 0 : 1);
