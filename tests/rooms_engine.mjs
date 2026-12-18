// ROOMS: the feature images as shops (index.html ROOMS). Every item is a replayed "econ" act {act:"room", k}, gated at ECO2_T.
const m = await import(new URL("../engine/econ.js", import.meta.url)); const R = []; const DAY = 864e5, H = 3600e3;
const ok = (n, c, x = "") => { R.push(!!c); console.log((c ? "PASS" : "FAIL") + " " + n + (x ? " " + x : "")); };
let seq = 0, W0 = "";
const ev = (uid, type, at, d = {}) => ({ id: ++seq, world: W0, created_at: new Date(at).toISOString(), data: Object.assign({ id: uid + "-" + seq.toString(36) + "-x", uid, type, at }, d) });
function base(code, T0, nHum = 3) { W0 = code; seq = 0; const r = [ev("u0", "create", T0, { seed: 777, size: 8 })];
  for (let i = 0; i < nHum; i++) r.push(ev("u" + i, "join", T0 + 1000 + i, { name: "M" + i }), ev("u" + i, "pick", T0 + 2000 + i, { club: i }));
  r.push(ev("u0", "start", T0 + 5000, { kickoffs: Array.from({ length: 14 }, (_, k) => T0 + 40 * DAY + k * DAY) })); return r; }
const run = async (rows, at) => (await m.replay(W0, rows, at)).E;
const room = (u, at, k, d = {}) => ev(u, "econ", at, Object.assign({ act: "room", k }, d));
const T1 = Date.UTC(2026, 11, 22, 9, 0), led = (E, c, re) => (E.ledger || []).filter(x => x.club === c && x.kind === "rooms" && re.test(x.why));
// 1 every item once, ledger lines and effects
{ const r = base("TROOM1", T1), t = T1 + H, E0 = await run(r, t), sq = E0.squads[0], p0 = sq[0], p1 = sq[1], other = E0.squads[4][0], free = +Object.keys(E0.owner).find(id => E0.owner[id] === -1 && E0.players[id]);
  const c0 = E0.cash[0], ROOMS = E0.RSHOP;
  r.push(room("u0", t + 5, "budget"), room("u0", t + 10, "weights", { pid: p0 }), room("u0", t + 20, "cryo", { pid: p0 }), room("u0", t + 30, "doctor"), room("u0", t + 40, "pool"), room("u0", t + 50, "region", { reg: "Brazil" }),
    room("u0", t + 60, "scout", { pid: other }), room("u0", t + 70, "press", { tone: "calm" }), room("u0", t + 80, "agent"), room("u0", t + 90, "trial", { pid: free }));
  const E = await run(r, t + 200), spent = ROOMS.weights.cost + ROOMS.cryo.cost + ROOMS.doctor.cost + ROOMS.pool.cost + ROOMS.region.cost + ROOMS.scout.cost / 2 + ROOMS.press.cost + ROOMS.agent.cost + ROOMS.trial.cost;
  ok("all items: cash down by the sum of costs (scout half price with a region)", E.cash[0] === c0 - spent, (c0 - E.cash[0]) + " vs " + spent);
  ok("all items: one ledger line each", (E.ledger || []).filter(x => x.club === 0 && x.kind === "rooms").length === 9);
  ok("weights: pace up a little", E.players[p0].a.pac > E0.players[p0].a.pac && E.players[p0].a.pac - E0.players[p0].a.pac <= 0.051, E0.players[p0].a.pac + " -> " + E.players[p0].a.pac);
  ok("scout report: target revealed for 7 days", E.rooms.seen(0, other) && !E.rooms.seen(1, other));
  ok("trialist revealed, region active", E.rooms.seen(0, free) && E.rooms.reg(0) && E.rooms.reg(0).reg === "Brazil");
  ok("agent hired, doctor's report on", E.rooms.agent(0) > 0 && E.rooms.doc(0));
  ok("budget: board approves with money and no loan", E.rooms.cap(0) > 0 && E.eco2.cap(0) > E0.eco2.cap(0) * 1.09, Math.round(E0.eco2.cap(0)) + " -> " + Math.round(E.eco2.cap(0)));
  // limits
  r.push(room("u0", t + 300, "pool"), room("u0", t + 310, "press", { tone: "fiery" }), room("u0", t + 320, "weights", { pid: p0 }), room("u0", t + 330, "doctor"));
  const E2 = await run(r, t + 400);
  ok("limits: second pool/press/weights/doctor in the period are ignored", E2.cash[0] === E.cash[0] && E2.rooms.why(0, { k: "pool" }) === "Used today." && E2.rooms.why(0, { k: "press", tone: "bold" }) === "Used this week.");
  ok("limits: next day the pool opens again", (await run(r, t + DAY + 10)).rooms.left(0, "pool") === 1);
  ok("refusal: physio needs an injured player", /injured/.test(E.rooms.why(0, { k: "physio", pid: p1 })));
  ok("refusal: unknown and prototype keys", E.rooms.why(0, { k: "constructor" }) === "Unknown item." && E.rooms.why(0, { k: "__proto__" }) === "Unknown item.");
  // museum income
  r.push(room("u1", t + 500, "museum")); const c1 = E.cash[1]; const E3 = await run(r, t + 3 * DAY);
  ok("museum: bought once, then daily ticket income", led(E3, 1, /Museum ticket desk/).length === 1 && led(E3, 1, /Museum tickets/).length >= 2, led(E3, 1, /Museum tickets/).length + " days");
  ok("museum: cannot be bought twice", E3.rooms.why(1, { k: "museum" }) === "The museum is already open."); void c1; }
// 2 refusal when broke, and the board refuses
{ const r = base("TROOM2", T1), t = T1 + H, E0 = await run(r, t), p = E0.squads[1][0];
  r.push(room("u1", t + 10, "museum"), room("u1", t + 20, "agent"), room("u1", t + 30, "region", { reg: "Africa" }), room("u1", t + 40, "pool"));
  const E = await run(r, t + 100), left = E.cash[1];
  ok("broke: bank below the cryo price", left < E0.RSHOP.cryo.cost + E0.RSHOP.weights.cost, "" + left);
  r.push(room("u1", t + 200, "weights", { pid: p }), room("u1", t + 210, "cryo", { pid: E0.squads[1][2] }));
  const E1 = await run(r, t + 300);
  ok("broke: refusal reason names the price", /Not enough money/.test(E1.rooms.why(1, { k: "cryo", pid: E0.squads[1][3] })), E1.rooms.why(1, { k: "cryo", pid: E0.squads[1][3] }));
  ok("broke: the unaffordable buy is not booked", led(E1, 1, /Cryo/).length === (left - E0.RSHOP.weights.cost >= E0.RSHOP.cryo.cost ? 1 : 0));
  r.push(room("u1", t + 400, "budget")); const E2 = await run(r, t + 500);
  ok("budget: the board refuses below €250k", !E2.rooms.cap(1) && E2.rooms.log.some(x => x.k === "budget" && !x.ok && /refuses/.test(x.note))); }
// 3 the gate: before ECO2_T the same events change nothing
{ const T0 = Date.UTC(2026, 11, 19, 9, 0), r = base("TROOM3", T0), t = T0 + H, E0 = await run(r, t), p = E0.squads[0][0];
  r.push(room("u0", t + 10, "weights", { pid: p }), room("u0", t + 20, "pool"), room("u0", t + 30, "museum"));
  const E1 = await run(r, t + 100), b = base("TROOM3", T0), Eb = await run(b, t + 100);
  ok("gate: nothing booked before ECO2_T", E1.cash[0] === Eb.cash[0] && E1.players[p].a.pac === Eb.players[p].a.pac && !(E1.ledger || []).some(x => x.kind === "rooms"));
  ok("gate: ledger identical to a replay without the events", JSON.stringify(E1.ledger) === JSON.stringify(Eb.ledger)); }
console.log(R.filter(Boolean).length + "/" + R.length + " passed"); process.exit(R.every(Boolean) ? 0 : 1);
