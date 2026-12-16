// Player attributes (docs/agents/07-player-attributes.md): node tests/attrs_test.js [simPath]
// 2,000 generated players: role-key attributes on top, overall vs CA (r >= 0.9), position spread, determinism, engine mapping and imports.
const S = require(process.argv[2] || "../engine/sim.js"), F = S.FMA;
let fail = 0; const ok = (c, m) => { console.log((c ? "passed: " : "FAIL: ") + m); if (!c) fail++; };
const POS = ["GK", "CB", "LB", "RB", "DM", "CM", "AM", "LW", "RW", "ST", "LWB", "RWB", "LM", "RM"], N = 2000, R = S.rng(77), P = [];
for (let i = 0; i < N; i++) P.push(F.make(i, POS[i % POS.length], 40 + Math.floor(R() * 150), 17 + Math.floor(R() * 18)));
let top5 = 0, keyAvg = 0, beat = 0; const xs = [], ys = [], byFam = {};
for (const p of P) { const role = F.ROLES[p.fam].find(r => r.n === p.role), vis = F.keysOf(p.pos), a = p.a;
  const sorted = vis.slice().sort((x, y) => a[y] - a[x] || role.k.includes(y) - role.k.includes(x)), t5 = sorted.slice(0, 5);
  if (t5.every(k => role.k.includes(k))) top5++;
  const avg = vis.reduce((s, k) => s + a[k], 0) / vis.length; if (role.k.every(k => a[k] >= avg + 2 - 1e-9)) keyAvg++;
  const best = Math.max(...role.k.map(k => a[k])); if (vis.some(k => !role.k.includes(k) && a[k] > best + 1)) beat++;
  xs.push(a.ca); ys.push(F.overall(p.pos, a)); (byFam[p.fam] = byFam[p.fam] || []).push(F.face(p.pos, a)); }
ok(top5 === N, `top 5 attributes are role-key attributes for ${top5}/${N}`);
ok(keyAvg >= N * 0.98, `role-key attributes >= average + 2 for ${keyAvg}/${N} (the rest are capped at 20)`);
ok(beat === 0, `nothing outside the role beats the best key attribute by more than 1 (${beat} breaches)`);
const mean = v => v.reduce((s, x) => s + x, 0) / v.length, mx = mean(xs), my = mean(ys);
const r = xs.reduce((s, x, i) => s + (x - mx) * (ys[i] - my), 0) / Math.sqrt(xs.reduce((s, x) => s + (x - mx) ** 2, 0) * ys.reduce((s, y) => s + (y - my) ** 2, 0));
ok(r >= 0.9, `overall correlates with CA: r = ${r.toFixed(3)}`);
const fm = (f, k) => mean(byFam[f].map(o => o[k]));
ok(fm("ST", "SHO") > fm("CB", "SHO") + 10 && fm("CB", "DEF") > fm("ST", "DEF") + 10 && fm("W", "PAC") > fm("CB", "PAC") && fm("AM", "PAS") > fm("CB", "PAS"), `position spread: ST SHO ${fm("ST", "SHO").toFixed(0)} vs CB ${fm("CB", "SHO").toFixed(0)}; CB DEF ${fm("CB", "DEF").toFixed(0)} vs ST ${fm("ST", "DEF").toFixed(0)}; W PAC ${fm("W", "PAC").toFixed(0)} vs CB ${fm("CB", "PAC").toFixed(0)}`);
const a150 = F.make(1, "ST", 150, 25, 0).a, b150 = F.make(1, "CB", 150, 25, 0).a; ok(a150.fin - b150.fin >= 5 && b150.mar - a150.mar >= 5, "two 150-CA players at different positions have different shapes");
ok(JSON.stringify(F.make("abc", "CM", 120, 22)) === JSON.stringify(F.make("abc", "CM", 120, 22)), "determinism: same seed, same player");
const young = mean(P.filter(p => p.age <= 19 && p.fam !== "GK").map(p => p.a.dec - p.a.pac)), old = mean(P.filter(p => p.age >= 32 && p.fam !== "GK").map(p => p.a.dec - p.a.pac));
ok(old > young + 2, `age: decisions minus pace grows with age (${young.toFixed(1)} at 17-19, ${old.toFixed(1)} at 32+)`);
// players who only have the engine's eight: FMA.engine gives the eight back
let err = 0, n8 = 0; for (let i = 0; i < 300; i++) { const pos = POS[i % POS.length], e = S.makeAttrs(S.rng(i), pos === "LM" ? "LM" : pos, 9 + (i % 8)), Q = F.ofPlayer({ id: i, pos, age: 20 + i % 14, a: e }), b = F.engine(Q.a, pos);
  for (const k of ["pac", "sho", "pas", "dri", "tac", "hea", "sta"].concat(pos === "GK" ? ["kee"] : [])) { err += Math.abs(b[k] - e[k]); n8++; } }
ok(err / n8 < 0.6, `ofPlayer round trip: mean |engine(fm) - a| = ${(err / n8).toFixed(2)} on the 1-20 scale`);
const imp = F.fromRow((...ks) => ({ fin: "17", cmp: "15", pac: "14", acc: "16", pas: "12", vis: "11", dec: "13", tck: "5", mar: "4", pos: "6", ant: "14", cnt: "10", hea: "12", ca: "155" })[ks[0]], false);
ok(imp && imp.fin === 17 && imp.ca === 155, "FM view import keeps its 1-20 values");
const ea = F.fromRow((...ks) => ({ attacking_finishing: "89", movement_sprint_speed: "50", movement_acceleration: "99", mentality_composure: "70", attacking_short_passing: "60", skill_dribbling: "80", defending_standing_tackle: "30", power_stamina: "75" })[ks[0]], true);
ok(ea && ea.fin === 18 && ea.pac === 10 && ea.acc === 20 && F.to99(ea.fin) >= 87 && F.to99(ea.fin) <= 91, "EA FC import: inverse mapping per attribute (89 -> 18 -> 89)");
// engine 13 reads fm; engine 12 ignores it, so recorded matches replay identically
const sq = fmx => ({ players: S.SHAPE.map(([role], k) => { const Q = F.make(k + 9, role, 120, 26); return Object.assign({ num: k + 1, name: "P" + k, a: S.makeAttrs(S.rng(k), role, 11) }, fmx ? { fm: Q.a } : {}); }), bench: [] });
const run = (E, fmx) => { const m = S.createMatch(4242, [], { engine: E, neutral: true, ai: [true, true], squads: [sq(fmx), sq(false)] }); let t = 0; while (m.phase !== "full" && t++ < 4e5) m.step(); return JSON.stringify([m.score, m.stats.shots, m.stats.poss]); };
ok(run(12, true) === run(12, false), "engine 12 ignores fm: replay unchanged");
const m13 = S.createMatch(1, [], { engine: 13, squads: [sq(true), sq(false)] }); ok(Math.abs(m13.players[9].a.sho - F.engine(F.make(18, "ST", 120, 26).a, "ST").sho) < 1e-9, "engine 13 derives the eight attributes from fm");
console.log(fail ? fail + " FAILED" : "all passed"); process.exit(fail ? 1 : 0);
