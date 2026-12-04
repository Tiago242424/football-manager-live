// Records the results of finished matches in every started league, so tables move even when no manager is online.
// It opens the live game in settle-only mode: the game's own code works out each result, exactly as a manager's browser would.
import { chromium } from "playwright";
import { readFileSync } from "node:fs";

const SITE = process.env.SITE || "https://web-production-1de31b56.up.railway.app/";
const cfg = readFileSync(new URL("../config.js", import.meta.url), "utf8");
const url = cfg.match(/url:\s*"([^"]+)"/)[1], key = cfg.match(/key:\s*"([^"]+)"/)[1];

async function leagues() { if (process.env.CODES) return process.env.CODES.split(",");   // CODES: test or manual run on chosen leagues
  const res = await fetch(`${url}/rest/v1/fml_events?select=world&data->>type=eq.start&limit=1000`, { headers: { apikey: key, Authorization: `Bearer ${key}` } });
  if (!res.ok) throw new Error(`league list: HTTP ${res.status}`);
  return (await res.json()).map(r => r.world); }
const codes = [...new Set((await leagues()).filter(Boolean))];
console.log(`${codes.length} started league(s): ${codes.join(", ") || "none"}`);
if (!codes.length) process.exit(0);

const browser = await chromium.launch();
const page = await browser.newPage();
page.on("pageerror", e => console.log("page error:", e.message));
await page.goto(`${SITE}?settle=${codes.join(",")}`, { waitUntil: "load" });
await page.waitForFunction(() => window.__settle && window.__settle.done, null, { timeout: 45 * 60 * 1000, polling: 5000 });
const rep = await page.evaluate(() => window.__settle);
await browser.close();
let bad = 0;
for (const [c, r] of Object.entries(rep.leagues)) { console.log(`${c}: ${r.note || (r.left ? r.left + " still unsettled" : "up to date")}${r.errors ? `, ${r.errors} failed` : ""}${r.error ? `, error: ${r.error}` : ""} (${Math.round((r.ms || 0) / 1000)} s)`); if (r.error || r.errors || r.left) bad++; }
process.exit(bad ? 1 : 0);
