// The only file that talks to Steam. Without a running Steam client, or before the game has its own app number, every call quietly does nothing and the game plays the same.
"use strict";
const fs = require("fs"), path = require("path");
function appId() { for (const f of [path.join(path.dirname(process.execPath), "steam_appid.txt"), path.join(__dirname, "steam_appid.txt")]) try { const n = parseInt(fs.readFileSync(f, "utf8"), 10); if (n > 0) return n; } catch (e) {} const n = parseInt(process.env.SteamAppId || "", 10); return n > 0 ? n : 0; }
function connect(log) {
  const none = { on: false, name: "", achieve() {}, status() {}, keyboard() {}, workshop: () => [], relaunch: false }, id = appId(); if (!id) return none;
  let S, c; try { S = require("steamworks.js"); } catch (e) { log("steam library: " + e.message); return none; }
  try { if (!process.env.SteamAppId && !fs.existsSync(path.join(path.dirname(process.execPath), "steam_appid.txt")) && S.restartAppIfNecessary(id)) return Object.assign(none, { relaunch: true }); } catch (e) {}   // started outside Steam: Steam starts it again
  try { c = S.init(id); } catch (e) { log("steam not available: " + (e.message || e)); return none; }
  try { S.electronEnableSteamOverlay(); } catch (e) { log("overlay: " + e.message); }
  const safe = f => (...a) => { try { return f(...a); } catch (e) { log("steam call: " + (e.message || e)); } };
  return { on: true, relaunch: false, name: safe(() => c.localplayer.getName())() || "",
    achieve: safe(n => { if (!c.achievement.isActivated(n)) c.achievement.activate(n); }), status: safe(t => c.localplayer.setRichPresence("status", t || undefined)),
    keyboard: safe(r => c.utils.showFloatingGamepadTextInput(0, Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height))),
    workshop: () => { const out = []; try { for (const it of c.workshop.getSubscribedItems()) { const i = c.workshop.installInfo(it); if (i && i.folder) out.push(i.folder); else c.workshop.download(it, true); } } catch (e) { log("workshop: " + e.message); } return out; } };
}
module.exports = { connect };
