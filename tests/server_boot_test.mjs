// The server economy (Supabase fml-econ) runs index.html's own script with no page and no other file. It broke on 19 December because a new helper file was needed while the script loaded.
// This loads index.html exactly as the server does, with the copy of the shim that is deployed, and replays a small world. Run before every push: node tests/server_boot_test.mjs [index.html]
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), ".."), tmp = path.join(R, "tests", ".shim_tmp.mjs"); fs.copyFileSync(path.join(R, "supabase/functions/fml-econ/econ_shim.js"), tmp); let bad = 0;
try { const e = await import(tmp); e.load(fs.readFileSync(process.argv[2] || path.join(R, "index.html"), "utf8")); const { G } = await e.boot([], () => Date.UTC(2026, 11, 22, 12), "TEST01"); const ok = !!(G.__online && G.__online.econ); console.log(ok ? "PASS" : "FAIL", "index.html loads on the server and offers the economy"); bad += !ok; }
catch (x) { bad++; console.log("FAIL index.html does not load on the server:", x.message); } finally { fs.unlinkSync(tmp); }
process.exit(bad ? 1 : 0);
