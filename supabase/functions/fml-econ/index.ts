// fml-econ: the server's copy of the economy. Replays a world's event log with the game's own code (the live index.html,
// run headless by econ_shim.js = engine/econ_shim.js) and stores cash, players, transfers and the ledger in Supabase.
// Called by pg_net (trigger on economy events, debounced) and pg_cron (every 5 minutes). Auth: x-fml-key must match private.fml_cfg.
import * as eng from "./econ_shim.js";
const URL_ = Deno.env.get("SUPABASE_URL")!, SRK = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const SITE = Deno.env.get("FML_SITE") || "https://web-production-1de31b56.up.railway.app/index.html";
const H = { apikey: SRK, Authorization: `Bearer ${SRK}`, "Content-Type": "application/json" };
let engine = { hash: "", at: 0 }, key = "";
async function rpc(fn: string, body: unknown) { const r = await fetch(`${URL_}/rest/v1/rpc/${fn}`, { method: "POST", headers: H, body: JSON.stringify(body) }); const t = await r.text(); if (!r.ok) throw new Error(`${fn}: ${r.status} ${t}`); return t ? JSON.parse(t) : null; }
async function ensureEngine() { if (engine.hash && Date.now() - engine.at < 5 * 60e3) return;   // the live page, re-read at most every 5 minutes
  const r = await fetch(SITE, { headers: { "Cache-Control": "no-cache" } }); if (!r.ok) throw new Error("site " + r.status); engine = { hash: eng.load(await r.text()), at: Date.now() }; }
async function rows(world: string) { const out: any[] = []; let after = 0;
  for (;;) { const r = await fetch(`${URL_}/rest/v1/fml_events?select=id,world,data,created_at&world=eq.${encodeURIComponent(world)}&id=gt.${after}&order=id&limit=1000`, { headers: H });
    if (!r.ok) throw new Error("events " + r.status); const d = await r.json(); out.push(...d); if (d.length < 1000) break; after = d[d.length - 1].id; } return out; }
// economy events the rules did not apply (audit only: every replay already ignores them the same way)
function audit(E: any, R: any[]) { const rej: any[] = [], A = Object.values(E.auctions || {}) as any[];
  for (const { data: e } of R) {
    if (e.type === "bid") { const a = A.find(a => a.pid === e.pid && a.at <= e.at && (a.end == null || a.end >= e.at - 1)) || A.find(a => a.aid === e.aid);
      const hit = a && (a.bids || []).some((b: any) => b.at === e.at && b.amount === Math.round(e.amount));
      if (!hit && !(a && a.proxy)) rej.push({ id: e.id, uid: e.uid, type: e.type, reason: a ? "bid not accepted (cash, own listing, increment, fair-value cap or closed)" : "bid on no open auction", data: e }); } }
  for (const D of Object.values((E.mk && E.mk.deals) || {}) as any[]) for (const h of D.hist || []) if (h.ok === false || ((D.status === "failed" || D.status === "invalid") && h === D.hist[D.hist.length - 1]))
    rej.push({ id: h.id || D.oid, uid: null, type: "deal", reason: "deal " + (D.status || "rejected") + (D.why ? ": " + D.why : ""), data: { pid: D.pid, buyer: D.buyer, seller: D.seller, terms: h.terms || D.terms } });
  return rej.filter(x => x.id); }
async function run(world: string) { const started = new Date().toISOString(), t0 = performance.now(); await ensureEngine(); const R = await rows(world); if (!R.length) return { world, skipped: true };
  const at = Date.now(), { E, world: W } = await eng.replay(world, R, at), s: any = eng.summary(E, W, at);
  s.hash = eng.stateHash(s); s.last = R[R.length - 1].id; s.engine = engine.hash; s.at = at; s.ms = Math.round(performance.now() - t0); s.started = started; s.rejected = audit(E, R); s.flags = ((E.safe && E.safe.alerts) || []).map((x: any) => ({ kind: x.kind, uids: ["world"], detail: JSON.stringify(x) }));
  await rpc("fml_econ_store", { p_world: world, p: s }); return { world, hash: s.hash, clubs: s.nC, transfers: s.transfers.length, ledger: s.ledger.length, rejected: s.rejected.length, ms: s.ms }; }
Deno.serve(async req => {
  try { if (!key) key = await rpc("fml_econ_key", {}); if (req.headers.get("x-fml-key") !== key) return new Response("forbidden", { status: 403 });
    const b = await req.json().catch(() => ({})), world = String(b.world || "").toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 8);
    if (world.length < 4) return new Response("world?", { status: 400 });
    return Response.json(await run(world));
  } catch (x) { return Response.json({ error: String((x as Error)?.message || x) }, { status: 500 }); } });
