// node tools/eng15_merge.js shard1.json shard2.json ...  -> the summary of all shards (from RAW=1 runs of eng15_batch.js)
const fs = require("fs"), sh = process.argv.slice(2).map(f => JSON.parse(fs.readFileSync(f, "utf8").trim().split("\n").pop()));
const T = {}, B = {}, LS = {};
for (const s of sh) { for (const k in s.T) T[k] = (T[k] || 0) + s.T[k]; for (const k in s.B) { B[k] = B[k] || {}; for (const j in s.B[k]) B[k][j] = (B[k][j] || 0) + s.B[k][j]; } for (const k in s.LS) LS[k] = (LS[k] || 0) + s.LS[k]; }
T.E = sh[0].E;
const src = fs.readFileSync(__dirname + "/eng15_batch.js", "utf8"), body = src.slice(src.indexOf("function summary"), src.lastIndexOf("module.exports"));
new Function("T", "B", "LS", body + "\nsummary(T, B, LS);")(T, B, LS);
