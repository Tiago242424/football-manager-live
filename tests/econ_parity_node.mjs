// prints {code: hash} for each world file given: the headless engine (engine/econ.js) replaying the production log
import { readFileSync } from "node:fs";
const m = await import(new URL("../engine/econ.js", import.meta.url)); const out = {};
for (const f of process.argv.slice(2)) { const rows = JSON.parse(readFileSync(f, "utf8")), at = Math.max(...rows.map(r => Date.parse(r.created_at)));
  const { E, world } = await m.replay(rows[0].world, rows, at); const s = m.summary(E, world, at); out[rows[0].world] = { hash: m.stateHash(s), cash: s.clubs.reduce((a, c) => a + c.cash, 0), tr: s.transfers.length, led: s.ledger.length }; }
console.log(JSON.stringify(out));
