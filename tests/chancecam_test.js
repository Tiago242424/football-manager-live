// ChanceCam, headless: how often the camera leans in, that misses get it as well as goals, that it never writes to the match (same hash with and without it).
// node tests/chancecam_test.js [matches=12] [engine=16]
const path = require("path"), S = require(path.join(__dirname, "../engine/sim.js")), CC = require("../js/chancecam.js"), GR = require("../js/goalread.js");
const N = +(process.argv[2] || 12), eng = +(process.argv[3] || 16), POS = ["GK", "LB", "CB", "CB", "RB", "CM", "DM", "CM", "LW", "ST", "RW"], FMA = S.FMA;
const sq = (t, s) => ({ players: POS.map((p, k) => { const P = FMA.make(s * 31 + t.length + k, p, 110 + (s % 5) * 8, 26, k % 3); return { num: k + 1, name: t + " P" + k, role: p, fm: P.a, a: FMA.engine(P.a, p) }; }), bench: [] });
const mk = sd => S.createMatch(sd, [], { engine: eng, ai: [true, true], home: 0, squads: [sq("Home", sd), sq("Away", sd + 7)] });
let R = 0, bad = 0; const ok = (n, c, x) => { console.log(c ? "PASS" : "FAIL", n, x == null ? "" : x); c ? R++ : bad++; };
const T = { zooms: 0, shots: 0, good: 0, goodIn: 0, big: 0, bigIn: 0, goals: 0, goalsIn: 0, zGoal: 0, zShot: 0, time: 0, kinds: {}, dry: {}, lead: [], dur: [], per: [], same: true };
for (let sd = 1; sd <= N; sd++) { const a = mk(sd), b = sd <= 2 ? mk(sd) : null, C = CC.create(); let n = 0;
  while (a.phase !== "full" && n++ < 400000) { a.step(); GR.tick(a); CC.step(C, a, S.DT); if (b) b.step(); }
  if (b && (S.hash(a) !== S.hash(b) || JSON.stringify(a.events) !== JSON.stringify(b.events))) T.same = false;
  const L = C.log; for (const z of L) if (z.end < z.t) z.end = z.t + (z.dur || 0);   // half-time puts the clock back to 45:00 in the middle of a look
  T.zooms += L.length; T.per.push(L.length); for (const z of L) { T.kinds[z.k] = (T.kinds[z.k] || 0) + 1; T.dur.push(z.dur || 0); T.time += z.dur || 0; const g = a.events.some(e => /goal/.test(e.type) && e.t >= z.t - 0.1 && e.t <= (z.end || 1e9)); if (g) T.zGoal++; if (z.shot) T.zShot++; else T.dry[z.k] = (T.dry[z.k] || 0) + 1; }
  const inZ = t => L.find(z => z.t - 0.15 <= t && t <= (z.end || 1e9)); 
  for (const e of a.events) { if (e.type === "shot" || e.type === "header") { T.shots++; const real = (e.xg || 0) >= 0.1; if (real) { T.good++; const z = inZ(e.t); if (e.xg >= 0.25) { T.big++; if (z) T.bigIn++; } if (z) { T.goodIn++; T.lead.push(e.t - z.t); } } } if (/goal/.test(e.type)) { T.goals++; if (inZ(e.t)) T.goalsIn++; } } }
const med = a => a.slice().sort((x, y) => x - y)[a.length >> 1];
console.log(JSON.stringify({ eng, N, zoomsPerMatch: +(T.zooms / N).toFixed(1), shotsPerMatch: +(T.shots / N).toFixed(1), chancesPerMatch: +(T.good / N).toFixed(1), goals: T.goals, kinds: T.kinds, noShot: T.dry, medLead: med(T.lead), medDur: med(T.dur), maxDur: Math.max(...T.dur), minPerMatch: +(T.time / N / 60).toFixed(2), per: T.per.join(" ") }));
ok("the match is byte-identical with the camera watching", T.same);
ok("every big chance (xG 0.25 or more) is on camera", T.big > 0 && T.bigIn === T.big, T.bigIn + "/" + T.big);
ok("most good chances (xG 0.10 or more) are on camera", T.goodIn >= T.good * 0.7, T.goodIn + "/" + T.good);
console.log("INFO goals on camera before they go in", T.goalsIn + "/" + T.goals);
ok("a zoom does not mean a goal", T.zGoal / T.zooms < 0.35, Math.round(100 * T.zGoal / T.zooms) + "% end in a goal");
ok("kept for real chances: 5 to 14 looks a match", T.zooms / N >= 5 && T.zooms / N <= 14, (T.zooms / N).toFixed(1) + " a match");
console.log(R + " passed, " + bad + " failed"); process.exit(bad ? 1 : 0);
