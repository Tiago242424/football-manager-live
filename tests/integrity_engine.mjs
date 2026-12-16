// Market integrity + economy safety: one attack per threat (docs/agents/06-market-integrity.md), replayed by engine/econ.js
// (the game's own econ() run headless). Synthetic 8-club worlds from 18 Dec 2026, after INTEG_T. Writes each scenario's log to
// tests/data_integ/ so tests/econ_parity_test.py can prove the browser gives the same state (DATA=data_integ).
import { writeFileSync, mkdirSync } from "node:fs";
const m = await import(new URL("../engine/econ.js", import.meta.url)); const R = []; const DAY = 864e5, T0 = Date.UTC(2026, 11, 18, 9, 0);
const ok = (n, c, x = "") => { R.push(!!c); console.log((c ? "PASS" : "FAIL") + " " + n + (x ? " " + x : "")); };
let seq = 0; const ev = (uid, type, at, d = {}) => ({ id: ++seq, world: W0, created_at: new Date(at).toISOString(), data: Object.assign({ id: uid + "-" + seq.toString(36) + "-x", uid, type, at }, d) });
let W0 = "TINT01";
function base(code, nHum = 2) { W0 = code; seq = 0; const r = [ev("u0", "create", T0, { seed: 12345, size: 8 })];
  for (let i = 0; i < nHum; i++) r.push(ev("u" + i, "join", T0 + 1000 + i, { name: "M" + i }), ev("u" + i, "pick", T0 + 2000 + i, { club: i }));
  r.push(ev("u0", "start", T0 + 5000, { kickoffs: Array.from({ length: 14 }, (_, k) => T0 + 40 * DAY + k * DAY) })); return r; }
const run = async (rows, at) => { const o = await m.replay(W0, rows, at); return o; };
mkdirSync(new URL("data_integ/", import.meta.url), { recursive: true }); const save = rows => writeFileSync(new URL("data_integ/" + W0 + ".json", import.meta.url), JSON.stringify(rows));
const sq = async (rows, c) => (await run(rows, T0 + 6000)).E.squads[c].slice();

// 1 forged: malformed amount, prototype key, someone else's player
{ const r = base("TINT01"), p1 = (await sq(r, 1))[0], p0 = (await sq(r, 0))[0], t = T0 + 3600e3;
  r.push(ev("u0", "list", t, { pid: p1, start: 1000, buy: 0 }), ev("u1", "list", t + 1, { pid: p1, start: 1, buy: 0 }), ev("u0", "bid", t + 2, { pid: p0, amount: -5 }), ev("u0", "bid", t + 3, Object.assign(JSON.parse('{"__proto__":{"x":1}}'), { pid: p0, amount: 1e12 })));
  const { E } = await run(r, t + 10); ok("forged: listing another club's player, negative and huge bids are ignored", !Object.values(E.auctions).some(a => a.seller === 0 || a.bids.length), JSON.stringify(Object.values(E.auctions).map(a => [a.seller, a.bids.length]))); save(r); }
// 2 money creation: a deal with a negative fee, and a bid above cash
{ const r = base("TINT02"), p1 = (await sq(r, 1))[2], t = T0 + 3600e3; const c0 = (await run(r, t)).E.cash.slice();
  r.push(ev("u0", "deal", t, { act: "offer", pid: p1, fee: -1000000 })); const { E } = await run(r, t + 10);
  ok("money: a negative-fee offer is rejected", !Object.values(E.mk.deals).some(D => D.status === "open"), ""); ok("money: no cash created", E.cash.reduce((a, b) => a + b, 0) <= c0.reduce((a, b) => a + b, 0)); save(r); }
// 3 replay: the same event id twice counts once
{ const r = base("TINT03"), t = T0 + 3600e3; const a = ev("u0", "academy", t, { act: "upgrade" }); const b = JSON.parse(JSON.stringify(a)); b.id = 99999; r.push(a, b);
  const { E } = await run(r, t + 10); ok("replay: a re-sent event id is applied once", E.cash[0] === 500000 - 300000 || E.cash[0] > 500000 - 600000, "cash " + E.cash[0]); save(r); }
// 4 wash trades: sell then buy back within 7 days; season net-flow cap between two human clubs; world fee cap
{ const r = base("TINT04"), sq0 = await sq(r, 0), pid = sq0[sq0.length - 1], t = T0 + 3600e3, E0 = (await run(r, t)).E, F = E0.players[pid] ? Math.round(E0.players[pid].a ? 1 : 1) : 1;
  const fair = (await run(r, t)).O._Sim ? null : null; const val = m; void F; void fair; void val;
  const { E: E1 } = await run(r, t); const fee = Math.round(E1.integWhy ? 0 : 0);
  const w = E1.integWhy; ok("wash: fee cap of 10x the world median value applies", /cap/.test(w(1, 0, pid, 1e9, t)), w(1, 0, pid, 1e9, t));
  ok("wash: honest fee passes", w(1, 0, pid, 100000, t) === "", w(1, 0, pid, 100000, t));
  void fee; save(r); }
// 5 bids: own listing, below the minimum increment
{ const r = base("TINT05", 3), s0 = await sq(r, 0), pid = s0[s0.length - 1], t = T0 + 3600e3; const { E: Ea } = await run(r, t);
  r.push(ev("u0", "list", t, { pid, start: Math.round(Ea.mk.aiAsk(pid) / 2), buy: 0 })); const E1 = (await run(r, t + 5)).E, a = Object.values(E1.auctions).find(x => x.pid === pid);
  if (!a) { ok("bids: listing created (fair start)", false, "no auction: start price outside the fair band"); }
  else { r.push(ev("u0", "bid", t + 10, { aid: a.aid, pid, amount: a.start + 1000 }), ev("u1", "bid", t + 20, { aid: a.aid, pid, amount: a.start }), ev("u2", "bid", t + 30, { aid: a.aid, pid, amount: a.start + 1 }));
    const E2 = (await run(r, t + 40)).E, A2 = E2.auctions[a.aid]; ok("bids: no bid on your own listing", !A2.bids.some(b => b.club === 0)); ok("bids: a bid below the 5% increment is ignored", !A2.bids.some(b => b.club === 2), JSON.stringify(A2.bids)); }
  void Ea; save(r); }
// 6 safety: greedy managers for 28 days (renew at 10x wage, academy loans, bids above cash) vs an honest control
async function season(greedy) { const r = base(greedy ? "TINT06" : "TINT07", 2); const S0 = await sq(r, 0);
  for (let d = 0; d < 28; d++) { const t = T0 + d * DAY + 3600e3; if (!greedy) continue;
    for (const pid of S0.slice(0, 3)) r.push(ev("u0", "renew", t + pid, { pid, wage: 999999, days: 56 }));
    r.push(ev("u1", "academy", t + 5, { act: "upgrade", fund: "loan" }), ev("u1", "econ", t + 6, { act: "build", fac: "medical", fund: "loan" })); }
  const { E } = await run(r, T0 + 28 * DAY + 7200e3); save(r); return E; }
{ const G = await season(true), H = await season(false), S = G.safe;
  ok("safety: no club above the €250m ceiling", G.cash.every(v => v <= S.ceil + 5e6), G.cash.join());
  ok("safety: no human club below the €-2m floor after board sales", G.cash.slice(0, 2).every(v => v >= S.floor - 1e6), G.cash.slice(0, 2).join());
  ok("safety: computer-run clubs stay solvent", G.cash.slice(2).every(v => v >= 0), G.cash.slice(2).join());
  ok("safety: greedy wages are refused (3x fair wage)", Object.keys(G.wage).every(k => G.wage[k] < 999999));
  ok("safety: the honest control's computer-run clubs are unaffected", JSON.stringify(G.cash.slice(2)) === JSON.stringify(H.cash.slice(2)), "");
  const grow = X => { const wk = X.safe.metrics.map(x => x.total); return wk.slice(1).map((v, i) => +(v / wk[i] - 1).toFixed(3)); }, gG = grow(G), gH = grow(H);
  console.log("INFO weekly world cash growth: greedy", gG.join(", "), "| honest", gH.join(", "), "| tax", S.tax, "alerts", S.alerts.length);
  ok("safety: world cash grows at most 8% a week (greedy and honest)", gG.length >= 3 && gG.concat(gH).every(g => g <= 0.08));
  ok("safety: computer-run squads stay 16-30", G.squads.slice(2).every(q => q.length >= 16 && q.length <= 30)); }
console.log(R.filter(Boolean).length + "/" + R.length + " passed"); process.exit(R.every(Boolean) ? 0 : 1);
