// Match statistics for the audit (tests/audit_test.py): replays the sampled league/friendly matches (/tmp/audit/jobs-*.json, the
// exact seed/script/opts the browser settled) with engine/sim.js and prints goals, shots, xG and long-range shooting per match.
// Usage: node tools/audit_stats.mjs /tmp/audit/jobs-4-*.json  -> JSON on stdout
import { createRequire } from "module"; import fs from "fs";
const require = createRequire(import.meta.url); const Sim = require("../engine/sim.js");
const out = [];
for (const f of process.argv.slice(2)) for (const J of JSON.parse(fs.readFileSync(f, "utf8"))) {
  const m = Sim.createMatch(J.seed, J.script, J.opts); let n = 0; while (m.phase !== "full" && n++ < 400000) m.step();
  const lon = {}; J.opts.squads.forEach((sq, t) => (sq.players || []).concat(sq.bench || []).forEach(p => { const v = (p.fm && p.fm.lon != null) ? p.fm.lon : (p.a && p.a.lon != null) ? p.a.lon : (p.a && p.a.sho != null) ? p.a.sho : null; lon[p.name] = { t, lon: v, src: p.fm && p.fm.lon != null ? 'fm.lon' : p.a && p.a.lon != null ? 'a.lon' : 'a.sho' }; }));
  const shots = m.events.filter(e => e.type === "shot"), goals = m.events.filter(e => e.type === "goal");
  const far = shots.filter(e => e.d >= 20), farGoals = goals.filter(g => { const s = shots.filter(e => e.name === g.name && e.t <= g.t && g.t - e.t < 4).pop(); return s && s.d >= 20; });
  // the three best long-shot takers on the pitch (FM 'long shots' when the squad carries FM attributes)
  const best = Object.entries(lon).filter(([, v]) => v.lon != null).sort((a, b) => b[1].lon - a[1].lon).slice(0, 3).map(([nm, v]) => ({ nm, lon: v.lon, src: v.src, shots: shots.filter(e => e.name === nm).length, far: far.filter(e => e.name === nm).length }));
  out.push({ f, mid: J.mid, score: m.score, shots: m.stats.shots, xg: m.stats.xg.map(x => +x.toFixed(2)), far: far.length, farGoals: farGoals.length, best });
}
console.log(JSON.stringify(out));
