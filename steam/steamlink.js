// The only file that talks to Steam. Without a running Steam client, or before the game has its own app number, every call quietly does nothing and the game plays the same.
"use strict";
const fs = require("fs"), path = require("path");
function appId() { for (const f of [path.join(path.dirname(process.execPath), "steam_appid.txt"), path.join(__dirname, "steam_appid.txt")]) try { const n = parseInt(fs.readFileSync(f, "utf8"), 10); if (n > 0) return n; } catch (e) {} const n = parseInt(process.env.SteamAppId || "", 10); return n > 0 ? n : 0; }
function connect(log) {
  const none = { on: false, name: "", achieve() {}, status() {}, keyboard() {}, workshop: () => [], publish: async () => { throw new Error("Steam is not running"); }, relaunch: false }, id = appId(); if (!id) return none;
  let S, c; try { S = require("steamworks.js"); } catch (e) { log("steam library: " + e.message); return none; }
  try { if (!process.env.SteamAppId && !fs.existsSync(path.join(path.dirname(process.execPath), "steam_appid.txt")) && S.restartAppIfNecessary(id)) return Object.assign(none, { relaunch: true }); } catch (e) {}   // started outside Steam: Steam starts it again
  try { c = S.init(id); } catch (e) { log("steam not available: " + (e.message || e)); return none; }
  try { S.electronEnableSteamOverlay(); } catch (e) { log("overlay: " + e.message); }
  const safe = f => (...a) => { try { return f(...a); } catch (e) { log("steam call: " + (e.message || e)); } };
  return { on: true, relaunch: false, name: safe(() => c.localplayer.getName())() || "",
    achieve: safe(n => { if (!c.achievement.isActivated(n)) c.achievement.activate(n); }), status: safe(t => c.localplayer.setRichPresence("status", t || undefined)),
    keyboard: safe(r => c.utils.showFloatingGamepadTextInput(0, Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height))),
    workshop: () => { const out = []; try { for (const it of c.workshop.getSubscribedItems()) { const i = c.workshop.installInfo(it); if (i && i.folder) out.push(i.folder); else c.workshop.download(it, true); } } catch (e) { log("workshop: " + e.message); } return out; },
    // a new item starts hidden from others until its files are up; after that the player sets who sees it on its Steam page (steamworks.js 0.4.0: workshop.createItem / updateItemWithCallback)
    publish: async (d, step) => { let item = d.item ? BigInt(d.item) : null, agree = false; if (item == null) { const r = await c.workshop.createItem(id); item = r.itemId; agree = !!r.needsToAcceptAgreement; } const up = { title: d.title.slice(0, 128), description: d.description.slice(0, 7900), changeNote: d.note, contentPath: d.folder, tags: ["Mod"] }; if (d.cover) up.previewPath = d.cover; if (!d.item) up.visibility = 0;
      await new Promise((ok, no) => c.workshop.updateItemWithCallback(item, up, id, r => { agree = agree || !!r.needsToAcceptAgreement; ok(); }, e => no(new Error("Steam refused the upload: " + (e && e.message || e))), p => { try { step({ status: Number(p.status), at: Number(p.progress), of: Number(p.total) }); } catch (x) {} }, 400)); return { id: String(item), agree }; } };
}
module.exports = { connect };
